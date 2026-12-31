"""The download list, its categories and the main queue (no GUI code here)."""
import json, os, re, time

CATEGORIES = {
    "Video": "mp4 mkv webm mov avi flv m4v ts",
    "Music": "mp3 m4a wav flac ogg opus aac",
    "Programs": "exe msi apk msix appx deb dmg",
    "Compressed": "zip rar 7z tar gz bz2 xz iso",
    "Documents": "pdf doc docx xls xlsx ppt pptx txt epub csv",
}
FILTERS = ["All downloads", *CATEGORIES, "Torrents", "Other", "Unfinished", "Finished"]
MAIN = "Main queue"
ACTIVE = ("Waiting", "Scheduled", "Downloading")


def category(item):
    if item["kind"] == "torrent":
        return "Torrents"
    name = item.get("name") or item["url"].split("?")[0]
    ext = os.path.splitext(name)[1].lower().lstrip(".")
    for label, exts in CATEGORIES.items():
        if ext in exts.split():
            return label
    if item["kind"] == "video":
        return "Music" if item.get("quality") == "MP3" else "Video"
    return "Other"


def queue_of(item):
    return item.get("queue") or MAIN


def matches(item, view):
    if view == "All downloads":
        return True
    if view == "Unfinished":
        return item["status"] not in ("Done", "In vault", "Duplicate")
    if view == "Finished":
        return item["status"] in ("Done", "In vault")
    if view.startswith("q:"):
        return item["queued"] and queue_of(item) == view[2:]
    return category(item) == view


class Manager:
    def __init__(self, store, start, stop):
        """start(run, item, cookies) begins a download, stop(run) cancels it."""
        self.store, self._start, self._stop = store, start, stop
        self.items, self.runs, self.cookies = [], {}, {}
        self.count, self.details = 0, {}
        self.queues = {MAIN: 1}  # name -> files at once
        self.on = {}  # running queue -> has it downloaded anything yet
        self.finished = []  # queues that ran out of work by themselves
        try:
            with open(store, encoding="utf-8") as f:
                self.items = json.load(f)
        except (OSError, ValueError):
            pass
        for item in self.items:
            item["run"], item["rate"], item["eta"] = None, "", ""
            if item["status"] in ACTIVE:  # the app was closed while it ran
                item["status"] = "Stopped"

    def save(self):
        os.makedirs(os.path.dirname(self.store), exist_ok=True)
        with open(self.store + ".tmp", "w", encoding="utf-8") as f:
            json.dump(self.items, f)
        os.replace(self.store + ".tmp", self.store)

    def get(self, key):
        return next((i for i in self.items if i["id"] == key), None)

    def add(self, url, kind="video", later=False, cookies=None, **extra):
        self.count += 1
        item = {"id": f"{time.time_ns()}-{self.count}", "url": url, "kind": kind, "name": "", "path": "",
                "status": "Queued" if later else "Waiting", "queued": later, "size": 0, "progress": "",
                "rate": "", "eta": "", "note": "", "run": None, "added": time.strftime("%d %b %H:%M"),
                "quality": "1080", "playlist": False, "lang": "", "referer": "", "queue": MAIN, **extra}
        self.items.append(item)
        if cookies:
            self.cookies[item["id"]] = cookies  # kept in memory only, never saved
        if not later:
            self.start(item["id"])
        self.save()
        return item

    def start(self, key):
        item = self.get(key)
        if not item or item["run"] or item["status"] in ("Done", "In vault"):
            return
        self.count += 1
        item["run"] = run = f"{key}#{self.count}"  # a fresh key, so an old cancel cannot hit it
        item.update(status="Waiting", note="", last=time.strftime("%d %b %H:%M"))
        self.details.pop(key, None)
        self.runs[run] = item
        self._start(run, item, self.cookies.get(key))

    def stop(self, key):
        item = self.get(key)
        if not item:
            return
        if item["run"]:
            self._stop(item["run"])
            self.runs.pop(item["run"], None)
            item["run"] = None
        if item["path"] and "Seeding" in str(item["progress"]):  # complete: only the sharing stops
            item.update(status="Done", progress="100%", rate="", eta="", queued=False)
        elif item["status"] in (*ACTIVE, "Queued"):
            item.update(status="Stopped", rate="", eta="")
        # stopping the last one is not "the queue finished": no shut down, no sleep
        name = queue_of(item)
        if item["queued"] and name in self.on and not any(
                queue_of(i) == name and i["queued"] and (i["run"] or i["status"] == "Queued") for i in self.items):
            self.on.pop(name)
        self.save()

    def stop_all(self):
        self.on.clear()
        self.finished.clear()
        for item in self.items:
            if item["status"] in ACTIVE:
                self.stop(item["id"])

    def remove(self, key):
        self.stop(key)
        self.items = [i for i in self.items if i["id"] != key]
        self.cookies.pop(key, None)
        self.details.pop(key, None)
        self.save()

    def enqueue(self, key, on=True, name=None):
        item = self.get(key)
        if item and item["status"] not in ("Done", "In vault"):
            item["queued"], item["queue"] = on, name or queue_of(item)
            if on and not item["run"]:
                item["status"] = "Queued"
            elif not on and item["status"] == "Queued":
                item["status"] = "Stopped"
            self.save()

    def start_queue(self, name):
        for item in self.items:
            if item["queued"] and queue_of(item) == name and item["status"] in ("Stopped", "Failed"):
                item["status"] = "Queued"
        self.on[name] = False
        if name in self.finished:
            self.finished.remove(name)

    def stop_queue(self, name):
        self.on.pop(name, None)
        for item in list(self.items):
            if item["queued"] and queue_of(item) == name and item["run"]:
                self.stop(item["id"])
                self.enqueue(item["id"])

    def delete_queue(self, name):
        if name == MAIN:
            return
        self.stop_queue(name)
        for item in self.items:
            if queue_of(item) == name:
                if item["queued"] and item["status"] == "Queued":
                    item["status"] = "Stopped"
                item["queued"], item["queue"] = False, MAIN
        self.queues.pop(name, None)
        self.save()

    def move(self, key, step):
        i = next((n for n, x in enumerate(self.items) if x["id"] == key), None)
        if i is not None and 0 <= i + step < len(self.items):
            self.items[i], self.items[i + step] = self.items[i + step], self.items[i]
            self.save()

    def tick(self):
        """Starts the next downloads of every running queue."""
        for name in list(self.on):
            mine = [i for i in self.items if i["queued"] and queue_of(i) == name]
            running = sum(1 for i in mine if i["run"])
            for item in mine:
                if running >= self.queues.get(name, 1):
                    break
                if not item["run"] and item["status"] == "Queued":
                    self.start(item["id"])
                    self.on[name] = True
                    running += 1
            if not running and self.on.pop(name):
                self.finished.append(name)

    def named(self, run, name):
        item = self.runs.get(run)
        if item and not item["path"]:
            item["name"] = name

    def detail(self, run, data):
        item = self.runs.get(run)
        if item:
            self.details[item["id"]] = data

    def meta(self, run, size, eta):
        item = self.runs.get(run)
        if item:
            item["size"] = size or item["size"]
            item["eta"] = f"{int(eta) // 60}:{int(eta) % 60:02d}" if eta else ""

    def finished_file(self, run, path):
        item = self.runs.get(run)
        if item:
            item.update(path=path, name=os.path.basename(path))
            if os.path.exists(path):
                item["size"] = os.path.getsize(path)

    def found(self, run, path):
        """The file this download would have made is on the computer already."""
        item = self.runs.get(run)
        if item:
            item.update(existing=path, name=item["name"] or os.path.basename(path), size=os.path.getsize(path))

    def update(self, run, name, state):
        item = self.runs.get(run)
        if not item:  # a stopped or removed download reporting late
            return
        if name and not item["path"]:
            item["name"] = name
        if state.startswith("Done"):
            self.details.pop(item["id"], None)
            item.update(status="Done", note=state[5:], progress="100%", queued=False)
        elif state.startswith("ডুপ্লিকেট"):
            item.update(status="Duplicate", note=state, queued=False)
        elif state.startswith("Failed"):
            item.update(status="Failed", note=state[8:], queued=False)
        elif state == "Cancelled":
            item["status"] = "Stopped"
        elif state.startswith("Retrying"):
            item.update(status="Downloading", progress=state, rate="")
            return
        elif state.startswith("Scheduled"):
            item.update(status="Scheduled", note=state)
            return
        else:
            item["status"] = "Downloading"
            parts = re.split(r"\s{2,}", state)
            item["progress"], item["rate"] = parts[0], parts[1] if len(parts) > 1 else ""
            return
        item.update(rate="", eta="", run=None)
        self.runs.pop(run)
        self.save()

    def busy(self):
        return any(i["status"] in ACTIVE for i in self.items)
