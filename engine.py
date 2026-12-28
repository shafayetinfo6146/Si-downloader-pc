"""Multi-connection file downloader with resume."""
import json, os, re, threading, time, urllib.parse, urllib.request

PARTS, BLOCK, MIN_SPLIT = 8, 1 << 16, 1 << 20
AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SIDownloader"


class Cancelled(Exception):
    pass


def _open(url, start=None, end=None, referer=""):
    headers = {"User-Agent": AGENT, "Accept-Encoding": "identity"}
    if referer.startswith(("http://", "https://")):
        headers["Referer"] = referer
    if start is not None:
        headers["Range"] = f"bytes={start}-{'' if end is None else end - 1}"
    return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30)


def safe_name(name):
    name = os.path.basename(name.replace("\\", "/"))
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", name):
        name = "_" + name
    stem, ext = os.path.splitext(name)
    return stem[:150] + ext[:20] or "download"


def probe(url, referer=""):
    """(name, size, resumable). Raises when the link is not a downloadable file."""
    with _open(url, 0, referer=referer) as r:
        h = r.headers
        if h.get_content_type() == "text/html" and h.get_content_disposition() != "attachment":
            raise ValueError("This link is a web page, not a file")
        name = h.get_filename() or urllib.parse.unquote(urllib.parse.urlsplit(r.url).path.rsplit("/", 1)[-1])
        ranged = r.status == 206
        total = h.get("Content-Range", "").rsplit("/", 1)[-1] if ranged else h.get("Content-Length", "")
        size = int(total) if total.isdigit() else 0
        return safe_name(name), size, ranged and size > 0


def download(url, folder, progress, stopped, limit=lambda: 0, referer="",
             detail=lambda rows: None):
    """Saves url into folder and returns the path. limit() is bytes per second, 0 = none."""
    name, size, ranged = probe(url, referer)
    os.makedirs(folder, exist_ok=True)
    part, state = os.path.join(folder, name + ".sipart"), os.path.join(folder, name + ".sistate")
    todo = None
    if ranged and os.path.exists(part):
        try:
            with open(state, encoding="utf-8") as f:
                saved = json.load(f)
            if saved["url"] == url and saved["size"] == size:
                todo = saved["todo"]
        except (OSError, ValueError, KeyError):
            pass
    if todo is None:
        step = max(size // PARTS, 1)
        todo = [[i * step, size if i == PARTS - 1 else (i + 1) * step] for i in range(PARTS)] \
            if ranged and size >= MIN_SPLIT else [[0, size]]
        with open(part, "wb") as f:
            f.truncate(size)
    lock, errors, busy = threading.Lock(), [], []
    got = [size - sum(b - a for a, b in todo) if ranged else 0]
    waiting = [p for p in todo if not size or p[0] < p[1]]
    began, fresh = time.time(), [0]
    count = PARTS if ranged else 1
    lines = [{"got": 0, "piece": None, "mark": 0, "when": began} for _ in range(count)]

    def report():
        now, rows = time.time(), []
        with lock:
            for n, line in enumerate(lines, 1):
                speed = (line["got"] - line["mark"]) / max(now - line["when"], 0.1)
                line["mark"], line["when"] = line["got"], now
                piece = line["piece"]
                left = max(piece[1] - piece[0], 0) if piece and size else 0
                rows.append((n, line["got"], speed, left / speed if left and speed else None))
        detail(rows)

    def take():
        with lock:
            if waiting:
                piece = waiting.pop(0)
            else:  # split the largest unfinished piece and help with its second half
                big = max(busy, key=lambda p: p[1] - p[0], default=None)
                if not ranged or not big or big[1] - big[0] < 2 * MIN_SPLIT:
                    return None
                middle = (big[0] + big[1]) // 2
                piece, big[1] = [middle, big[1]], middle
            busy.append(piece)
            return piece

    def fetch(piece, line):
        with _open(url, piece[0] if ranged else None, piece[1] if ranged else None, referer) as r, \
                open(part, "r+b", buffering=0) as f:
            if ranged and r.status != 206:
                raise OSError("Server stopped allowing parts")
            f.seek(piece[0])
            while not errors and not stopped():
                data = r.read(BLOCK)
                if not data:
                    return
                with lock:
                    if ranged:  # another worker may have taken our tail
                        data = data[:max(piece[1] - piece[0], 0)]
                    f.write(data)
                    piece[0] += len(data)
                    got[0] += len(data)
                    fresh[0] += len(data)
                    line["got"] += len(data)
                if ranged and piece[0] >= piece[1]:
                    return
                if limit():
                    time.sleep(max(0, min(fresh[0] / limit() - (time.time() - began), 2)))

    def work(line):
        while not errors and not stopped():
            piece = take()
            if piece is None:
                return
            line["piece"] = piece
            for attempt in range(4):
                before = piece[0]
                try:
                    fetch(piece, line)
                    if (ranged or size) and piece[0] < piece[1] and not (errors or stopped()):
                        raise OSError("Connection closed early")
                    break
                except Exception as e:
                    if attempt == 3 or not ranged:
                        errors.append(e)
                        break
                    time.sleep(1 + attempt)
                    piece[0] = max(piece[0], before)
            with lock:
                line["piece"] = None
                if not size or piece[0] >= piece[1]:
                    busy.remove(piece)

    def save():
        with lock:
            left = [list(p) for p in busy + waiting if p[0] < p[1]]
        with open(state, "w", encoding="utf-8") as f:
            json.dump({"url": url, "size": size, "todo": left}, f)

    threads = [threading.Thread(target=work, args=(line,), daemon=True) for line in lines]
    for t in threads:
        t.start()
    while any(t.is_alive() for t in threads):
        progress(got[0], size, fresh[0] / max(time.time() - began, 0.1))
        report()
        if ranged:
            save()
        # one short wait in all, not one per connection, so the numbers stay fresh
        next((t for t in threads if t.is_alive()), threads[0]).join(0.3)
    if errors or stopped():
        if ranged:
            save()
        if stopped():
            raise Cancelled()
        raise errors[0]
    stem, ext = os.path.splitext(name)
    out, n = os.path.join(folder, name), 1
    while os.path.exists(out):
        out, n = os.path.join(folder, f"{stem} ({n}){ext}"), n + 1
    os.replace(part, out)
    if os.path.exists(state):
        os.remove(state)
    return out
