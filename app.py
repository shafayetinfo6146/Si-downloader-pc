import datetime, json, os, queue, re, subprocess, sys, tempfile, threading, time, tkinter as tk
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from tkinter import filedialog, messagebox, simpledialog, ttk
import yt_dlp
import engine, vault

HERE = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
os.environ["PATH"] = HERE + os.pathsep + os.environ.get("PATH", "")  # ffmpeg, deno
PORT = 47615
QUALITY = ["Best", "1080", "720", "480", "360", "240", "144", "MP3"]
LANGS = ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"]  # "" = the video's own audio
EXT_DIR = os.path.join(os.path.expanduser("~"), "SI Downloader Extension")
HISTORY = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "SI Downloader", "history.json")
lock, active = threading.Lock(), set()
speed = [0]  # bytes per second, 0 = no limit
FILE_LINK = re.compile(r"\.(zip|rar|7z|exe|msi|iso|apk|pdf|docx?|xlsx?|pptx?|mp4|mkv|webm|mp3|m4a|jpe?g|png|gz)($|\?)", re.I)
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


def moved(old, new):
    """Keeps a moved file counted as downloaded."""
    for key, path in load_history().items():
        if path == old:
            remember(key, new)


def start_time(text, now=None):
    """Seconds since the epoch for the next HH:MM, or None when left empty."""
    if not text.strip():
        return None
    t = datetime.datetime.strptime(text.strip(), "%H:%M")
    now = now or datetime.datetime.now()
    at = now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
    return (at if at > now else at + datetime.timedelta(days=1)).timestamp()


def cookie_file(cookies):
    """Writes the browser's cookies for one site to a temporary Netscape file."""
    lines = ["# Netscape HTTP Cookie File"]
    for c in cookies:
        domain = str(c["domain"])
        row = [("#HttpOnly_" if c.get("httpOnly") else "") + domain,
               "TRUE" if domain.startswith(".") else "FALSE", str(c.get("path", "/")),
               "TRUE" if c.get("secure") else "FALSE", str(int(c.get("expirationDate", 0))),
               str(c["name"]), str(c["value"])]
        if not any(ch in field for field in row for ch in "\t\r\n"):
            lines.append("\t".join(row))
    fd, path = tempfile.mkstemp(suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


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


def worker(key, url, quality, playlist, target, lang="", cookies=None, at=None):
    def hook(d):
        if key in cancelled:
            raise yt_dlp.utils.DownloadCancelled()
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        pct = f"{d.get('downloaded_bytes', 0) * 100 / total:.0f}%" if total else "..."
        speed = f"{(d.get('speed') or 0) / 1048576:.1f} MB/s"
        name = os.path.basename(d.get("filename", ""))
        jobs.put(("update", key, name, f"{pct}  {speed}"))
    while at and time.time() < at and key not in cancelled:
        time.sleep(1)
    with slots:
        jar = None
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
                    jobs.put(("file", key, path))

            o = options(quality, playlist, target, hook, lang)
            if speed[0]:
                o["ratelimit"] = speed[0]
            o["match_filter"], o["post_hooks"] = skip_duplicates, [finished]
            if cookies:
                o["cookiefile"] = jar = cookie_file(cookies)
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
        finally:
            if jar and os.path.exists(jar):
                os.remove(jar)


def file_worker(key, url, referer, target, at=None):
    def progress(got, size, rate):
        pct = f"{got * 100 / size:.0f}%" if size else f"{got / 1048576:.1f} MB"
        jobs.put(("update", key, None, f"{pct}  {rate / 1048576:.1f} MB/s"))
    while at and time.time() < at and key not in cancelled:
        time.sleep(1)
    k = "file " + url
    with slots:
        with lock:
            busy = k in active
            active.add(k)
        try:
            old = load_history().get(k)
            if busy or (old and os.path.exists(old)):
                state = "ডুপ্লিকেট: এটা আগেই নামানো হয়েছে"
            else:
                path = engine.download(url, target, progress, lambda: key in cancelled,
                                       lambda: speed[0], referer)
                remember(k, path)
                jobs.put(("file", key, path))
                jobs.put(("update", key, os.path.basename(path), "Done"))
                return
        except engine.Cancelled:
            state = "Cancelled"
        except Exception as e:
            state = "Failed: " + str(e)[:150]
        finally:
            if not busy:
                with lock:
                    active.discard(k)
        jobs.put(("update", key, None, state))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        # only our browser extension may add downloads, never a web page
        origin = self.headers.get("Origin", "")
        ok = origin.startswith(("chrome-extension://", "moz-extension://")) and \
            self.headers.get("Host") == f"127.0.0.1:{PORT}"
        if ok:
            try:
                size = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(min(size, 500000)))
                url, q = str(data["url"]), data.get("quality", "Best")
                lang = data.get("lang", "")
                ok = url.startswith(("http://", "https://")) and q in QUALITY and lang in LANGS
                if ok and data.get("file"):
                    # refuse unless we can really fetch it, so the browser keeps its own download
                    referer = str(data.get("referer", ""))
                    engine.probe(url, referer)
                    jobs.put(("addfile", url, referer))
                elif ok:
                    jobs.put(("add", url, q, bool(data.get("playlist")), lang,
                              data.get("cookies") or None))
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
    root.geometry("980x460")
    top = ttk.Frame(root, padding=8)
    top.pack(fill="x")
    second = ttk.Frame(root, padding=(8, 0, 8, 8))
    second.pack(fill="x")
    ttk.Label(second, text="Start at (HH:MM, empty = now)").pack(side="left")
    when = ttk.Entry(second, width=7)
    when.pack(side="left", padx=6)
    ttk.Label(second, text="Limit KB/s").pack(side="left")
    cap = ttk.Entry(second, width=7)
    cap.pack(side="left", padx=6)
    shut = tk.BooleanVar()
    ttk.Checkbutton(second, text="Shut down when finished", variable=shut).pack(side="left")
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

    files = {}  # row -> finished file

    def add(url, q, pl, lang="", cookies=None):
        try:
            at = start_time(when.get())
        except ValueError:
            at = None
            messagebox.showwarning("SI Downloader", "Time must look like 23:30. Starting now.")
        state = "Scheduled " + when.get().strip() if at else "Waiting"
        key = table.insert("", 0, values=(url, state))
        os.makedirs(folder, exist_ok=True)
        threading.Thread(target=worker, args=(key, url, q, pl, folder, lang, cookies, at), daemon=True).start()

    def add_file(url, referer=""):
        try:
            at = start_time(when.get())
        except ValueError:
            at = None
        key = table.insert("", 0, values=(url, "Scheduled " + when.get().strip() if at else "Waiting"))
        threading.Thread(target=file_worker, args=(key, url, referer, folder, at), daemon=True).start()

    def manual():
        url = link.get().strip()
        if url.startswith(("http://", "https://")):
            if FILE_LINK.search(url):
                add_file(url)
            else:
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

    def play(_=None):
        for row in table.selection():
            if os.path.exists(files.get(row, "")) and hasattr(os, "startfile"):
                os.startfile(files[row])

    table.bind("<Double-1>", play)

    def ask_password():
        new = not vault.exists()
        pw = simpledialog.askstring("Vault", "New password (if forgotten, files are lost):" if new
                                    else "Vault password:", show="*", parent=root)
        if not pw:
            return None
        if new and pw != simpledialog.askstring("Vault", "Type it again:", show="*", parent=root):
            messagebox.showerror("Vault", "Passwords do not match")
            return None
        if not vault.unlock(pw):
            messagebox.showerror("Vault", "Wrong password")
            return None
        return pw

    def in_background(work, done):
        result = []

        def run():
            try:
                result.append((work(), None))
            except Exception as e:
                result.append((None, str(e) or type(e).__name__))

        def check():
            if not result:
                root.after(300, check)
            elif result[0][1]:
                messagebox.showerror("Vault", result[0][1])
            else:
                done(result[0][0])

        threading.Thread(target=run, daemon=True).start()
        check()

    def lock_files():
        rows = [r for r in table.selection() if os.path.exists(files.get(r, ""))]
        if not rows:
            messagebox.showinfo("Vault", "Select finished downloads first")
            return
        pw = ask_password()
        if not pw:
            return
        for row in rows:
            old = files.pop(row)

            def locked(new, row=row, old=old):
                moved(old, new)
                table.set(row, "state", "In vault")

            in_background(lambda old=old: vault.add(old, pw), locked)

    def open_vault():
        pw = ask_password()
        if not pw:
            return
        win = tk.Toplevel(root)
        win.title("Vault")
        win.geometry("520x300")
        names = tk.Listbox(win, selectmode="extended")
        names.pack(fill="both", expand=True, padx=8, pady=8)
        paths = []
        for path in vault.files():
            try:
                names.insert("end", vault.name_of(path, pw))
                paths.append(path)
            except Exception:
                pass

        def take_out():
            for i in reversed(names.curselection()):
                path = paths.pop(i)
                names.delete(i)
                in_background(lambda path=path: vault.restore(path, pw, folder),
                              lambda out, path=path: moved(path, out))

        ttk.Button(win, text="Move back to downloads", command=take_out).pack(pady=(0, 8))

    style = ttk.Style(root)
    style.theme_use("clam")
    settings = os.path.join(os.path.dirname(HISTORY), "settings.json")
    try:
        with open(settings, encoding="utf-8") as f:
            dark = bool(json.load(f).get("dark"))
    except (OSError, ValueError, AttributeError):
        dark = False

    def paint():
        bg, fg, field = ("#1e1e2e", "#eeeeee", "#2b2b3c") if dark else ("#f4f4f7", "#111111", "#ffffff")
        root.configure(bg=bg)
        style.configure(".", background=bg, foreground=fg, fieldbackground=field)
        style.configure("Treeview", background=field, foreground=fg, fieldbackground=field)
        style.configure("Treeview.Heading", background=bg, foreground=fg)
        style.configure("TButton", background=field)
        style.map("TButton", background=[("active", "#6d28d9")], foreground=[("active", "#ffffff")])
        style.map("TCombobox", fieldbackground=[("readonly", field)])

    def toggle_theme():
        nonlocal dark
        dark = not dark
        paint()
        os.makedirs(os.path.dirname(settings), exist_ok=True)
        with open(settings, "w", encoding="utf-8") as f:
            json.dump({"dark": dark}, f)

    paint()
    for text, cmd in [("Play", play), ("Move to vault", lock_files), ("Vault", open_vault),
                      ("Dark / Light", toggle_theme)]:
        ttk.Button(second, text=text, command=cmd).pack(side="left", padx=4)

    def add_extension():
        root.clipboard_clear()
        root.clipboard_append(EXT_DIR)  # paste it into the browser's folder picker
        if hasattr(os, "startfile"):
            os.startfile(os.path.join(HERE, "help.html"))

    for text, cmd in [("Add to browser", add_extension),
                      ("Cancel selected", lambda: cancelled.update(table.selection())),
                      ("Open folder", show_folder), ("Change folder", choose), ("Quit", root.destroy)]:
        ttk.Button(bottom, text=text, command=cmd).pack(side="left", padx=4)

    worked = [False]

    def poll():
        text = str(cap.get()).strip()
        speed[0] = int(text) * 1024 if text.isdigit() else 0
        states = [str(table.set(r, "state")) for r in table.get_children()]
        running = any(s == "Waiting" or s.startswith("Scheduled") or "/s" in s or "..." in s for s in states)
        if running:
            worked[0] = True
        elif worked[0]:
            worked[0] = False
            if shut.get() and sys.platform == "win32":
                subprocess.Popen(["shutdown", "/s", "/t", "60"])
                if messagebox.askyesno("SI Downloader", "PC shuts down in 60 seconds. Cancel it?"):
                    subprocess.Popen(["shutdown", "/a"])
        while not jobs.empty():
            job = jobs.get()
            if job[0] == "add":
                add(*job[1:])
            elif job[0] == "addfile":
                add_file(*job[1:])
            elif job[0] == "file":
                files[job[1]] = job[2]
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
