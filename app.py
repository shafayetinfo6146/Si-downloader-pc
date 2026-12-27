import json, os, queue, sys, threading, tkinter as tk
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from tkinter import filedialog, ttk
import yt_dlp

HERE = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
os.environ["PATH"] = HERE + os.pathsep + os.environ.get("PATH", "")  # ffmpeg, deno
PORT = 47615
QUALITY = ["Best", "1080", "720", "480", "360", "240", "144", "MP3"]
LANGS = ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"]  # "" = the video's own audio
EXT_DIR = os.path.join(os.path.expanduser("~"), "SI Downloader Extension")
HISTORY = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "SI Downloader", "history.json")
lock, active = threading.Lock(), set()
jobs, slots, cancelled = queue.Queue(), threading.Semaphore(3), set()
folder = os.path.join(os.path.expanduser("~"), "Downloads", "SI Downloader")


class Quiet:
    def debug(self, m): pass
    def warning(self, m): pass
    def error(self, m): pass


def load_history():
    try:
        with open(HISTORY, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def remember(key, path):
    with lock:
        data = load_history()
        data[key] = path
        os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
        with open(HISTORY + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(HISTORY + ".tmp", HISTORY)


def video_key(info, audio):
    site, vid = info.get("extractor_key") or info.get("ie_key") or "", str(info.get("id") or "")
    if site in ("", "Generic"):  # generic ids repeat across sites, so use the link
        vid = f"{info.get('webpage_url') or info.get('url')} {vid}"
    return f"{'audio' if audio else 'video'} {site} {vid}"


def on_disk(info, audio, target):
    """True when this video's finished file is still on the computer."""
    path = load_history().get(video_key(info, audio))
    if path and os.path.exists(path):
        return True
    site, vid = info.get("extractor_key") or info.get("ie_key") or "", info.get("id")
    if not vid or site in ("", "Generic") or not os.path.isdir(target):
        return False
    exts = (".mp3",) if audio else (".mp4", ".mkv", ".webm")
    for name in os.listdir(target):
        stem, ext = os.path.splitext(name)
        if ext.lower() in exts and stem.endswith(f"[{vid}]"):
            return True
    return False


def options(quality, playlist, target, hook, lang=""):
    o = {"outtmpl": os.path.join(target, "%(title).80s [%(id)s].%(ext)s"), "noplaylist": not playlist,
         "progress_hooks": [hook], "logger": Quiet(), "concurrent_fragment_downloads": 8,
         "continuedl": True, "windowsfilenames": True}
    want = f"[language^={lang}]" if lang else ""
    if quality == "MP3":
        o["format"] = f"ba{want}/ba/b" if lang else "ba/b"
        o["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"}]
    else:
        h = "" if quality == "Best" else f"[height<={quality}]"
        o["format"] = f"bv*{h}+ba/b{h}/b"
        if lang:  # fall back to the normal audio when that language is missing
            o["format"] = f"bv*{h}+ba{want}/b{h}{want}/" + o["format"]
        o["merge_output_format"] = "mp4"
        o["format_sort"] = ["res", "vcodec:h264", "acodec:m4a"]
    return o


def worker(key, url, quality, playlist, target, lang=""):
    def hook(d):
        if key in cancelled:
            raise yt_dlp.utils.DownloadCancelled()
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        pct = f"{d.get('downloaded_bytes', 0) * 100 / total:.0f}%" if total else "..."
        speed = f"{(d.get('speed') or 0) / 1048576:.1f} MB/s"
        name = os.path.basename(d.get("filename", ""))
        jobs.put(("update", key, name, f"{pct}  {speed}"))
    with slots:
        try:
            if key in cancelled:
                raise yt_dlp.utils.DownloadCancelled()
            audio = quality == "MP3"
            current, claimed, done, skipped = [None], set(), [], []

            def skip_duplicates(info, incomplete=False):
                if incomplete:  # playlist entry not fully read yet
                    return None
                k = video_key(info, audio)
                with lock:
                    busy = k in active and k not in claimed
                if busy or on_disk(info, audio, target):
                    skipped.append(k)
                    return "duplicate"
                with lock:
                    active.add(k)
                claimed.add(k)
                current[0] = k

            def finished(path):
                if current[0]:
                    remember(current[0], path)
                    done.append(path)

            o = options(quality, playlist, target, hook, lang)
            o["match_filter"], o["post_hooks"] = skip_duplicates, [finished]
            try:
                with yt_dlp.YoutubeDL(o) as y:
                    y.download([url])
            finally:
                with lock:
                    active.difference_update(claimed)
            if skipped and not done:
                state = "ডুপ্লিকেট: এটা আগেই নামানো হয়েছে"
            elif skipped:
                state = f"Done ({len(skipped)} duplicate skipped)"
            else:
                state = "Done"
            jobs.put(("update", key, None, state))
        except yt_dlp.utils.DownloadCancelled:
            jobs.put(("update", key, None, "Cancelled"))
        except Exception as e:
            jobs.put(("update", key, None, "Failed: " + str(e)[:150]))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        # only our browser extension may add downloads, never a web page
        origin = self.headers.get("Origin", "")
        ok = origin.startswith(("chrome-extension://", "moz-extension://")) and \
            self.headers.get("Host") == f"127.0.0.1:{PORT}"
        if ok:
            try:
                size = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(min(size, 10000)))
                url, q = str(data["url"]), data.get("quality", "Best")
                lang = data.get("lang", "")
                ok = url.startswith(("http://", "https://")) and q in QUALITY and lang in LANGS
                if ok:
                    jobs.put(("add", url, q, bool(data.get("playlist")), lang))
            except Exception:
                ok = False
        self.send_response(200 if ok else 403)
        self.end_headers()

    def log_message(self, *a): pass


def main():
    global folder
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        return  # already running
    threading.Thread(target=server.serve_forever, daemon=True).start()
    root = tk.Tk()
    root.title("SI Downloader")
    root.geometry("760x420")
    top = ttk.Frame(root, padding=8)
    top.pack(fill="x")
    link = ttk.Entry(top)
    link.pack(side="left", fill="x", expand=True)
    quality = ttk.Combobox(top, values=QUALITY, state="readonly", width=7)
    quality.set("1080")
    quality.pack(side="left", padx=6)
    playlist = tk.BooleanVar()
    ttk.Checkbutton(top, text="Playlist", variable=playlist).pack(side="left")
    ttk.Label(top, text="Audio").pack(side="left", padx=(6, 2))
    language = ttk.Combobox(top, values=LANGS, state="readonly", width=4)
    language.pack(side="left")
    table = ttk.Treeview(root, columns=("name", "state"), show="headings")
    table.heading("name", text="File")
    table.heading("state", text="Status")
    table.column("name", width=480)

    def add(url, q, pl, lang=""):
        key = table.insert("", 0, values=(url, "Waiting"))
        os.makedirs(folder, exist_ok=True)
        threading.Thread(target=worker, args=(key, url, q, pl, folder, lang), daemon=True).start()

    def manual():
        url = link.get().strip()
        if url.startswith(("http://", "https://")):
            add(url, quality.get(), playlist.get(), language.get())
            link.delete(0, "end")

    def choose():
        global folder
        folder = filedialog.askdirectory(initialdir=folder) or folder

    ttk.Button(top, text="Download", command=manual).pack(side="left", padx=6)
    table.pack(fill="both", expand=True, padx=8)
    bottom = ttk.Frame(root, padding=8)
    bottom.pack(fill="x")

    def show_folder():
        os.makedirs(folder, exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(folder)

    def add_extension():
        root.clipboard_clear()
        root.clipboard_append(EXT_DIR)  # paste it into the browser's folder picker
        if hasattr(os, "startfile"):
            os.startfile(os.path.join(HERE, "help.html"))

    for text, cmd in [("Add to browser", add_extension),
                      ("Cancel selected", lambda: cancelled.update(table.selection())),
                      ("Open folder", show_folder), ("Change folder", choose), ("Quit", root.destroy)]:
        ttk.Button(bottom, text=text, command=cmd).pack(side="left", padx=4)

    def poll():
        while not jobs.empty():
            job = jobs.get()
            if job[0] == "add":
                add(*job[1:])
            else:
                _, key, name, state = job
                if name:
                    table.set(key, "name", name)
                table.set(key, "state", state)
        root.after(300, poll)

    root.protocol("WM_DELETE_WINDOW", root.iconify)  # keep running for the extension
    if "--hidden" in sys.argv:
        root.iconify()
    poll()
    root.mainloop()


if __name__ == "__main__":
    main()
