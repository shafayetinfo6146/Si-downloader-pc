import datetime, hashlib, hmac, json, os, queue, re, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import yt_dlp
import engine, paths, torrent, vault
vault.DIR = paths.VAULT

HERE = paths.HERE
os.environ["PATH"] = HERE + os.pathsep + os.environ.get("PATH", "")  # ffmpeg, deno
if sys.platform == "darwin":  # programs started from Finder do not see Homebrew's folders
    os.environ["PATH"] += os.pathsep + "/opt/homebrew/bin" + os.pathsep + "/usr/local/bin"
PORT = paths.PORT
QUALITY = ["Best", "1080", "720", "480", "360", "240", "144", "MP3"]
LANGS = ["", "bn", "en", "hi", "ur", "ar", "es", "fr", "ja", "ko"]  # "" = the video's own audio
EXT_DIR = paths.EXTENSION
HISTORY = os.path.join(paths.DATA, "history.json")
lock, active = threading.Lock(), set()
speed = [0]  # bytes per second, 0 = no limit
limits = {}  # download id -> its own bytes per second
seeding = [0]  # minutes to keep sharing a finished torrent
watching = set()  # ids of downloads whose progress window is open
FILE_LINK = re.compile(r"\.(zip|rar|7z|exe|msi|iso|apk|pdf|docx?|xlsx?|pptx?|mp4|mkv|webm|mp3|m4a|jpe?g|png|gz)($|\?)", re.I)
STREAM = re.compile(r"\.(m3u8|mpd)($|\?|#)", re.I)
MEDIA = re.compile(r"\.(mp4|webm|mkv|mov|m4v|ogv)$", re.I)
jobs, slots, cancelled = queue.Queue(), threading.Semaphore(8), set()
folder = paths.DOWNLOADS


class Quiet:
    def debug(self, m): pass
    def warning(self, m): pass
    def error(self, m): pass


def cap(key):
    """The tighter of the overall limit and this download's own; 0 = none."""
    return min((v for v in (speed[0], limits.get(key.split("#")[0], 0)) if v), default=0)


def watched(key):
    return key.split("#")[0] in watching


def tell(key, data):
    """Sends details to the progress window, when one is open."""
    if watched(key):
        jobs.put(("detail", key, data))


def is_file(url):
    """A plain file rather than a video page."""
    return engine.is_ftp(url) or bool(FILE_LINK.search(url))


def switches(args):
    """IDM-style command line:  /d URL [/p folder] [/f name] [/a] [/n] [/q]  and  /s

    Returns the requests to hand to the window, or [] when there are no switches.
    """
    found, value, rest = {}, {"/d": "url", "/p": "folder", "/f": "filename"}, list(args)
    while rest:
        word = rest.pop(0)
        low = word.lower()
        if low in value and rest:
            found[value[low]] = rest.pop(0)
        elif low in ("/a", "/n", "/q", "/s", "/h"):  # /h (hang up a dial-up line) does nothing
            found[low[1]] = True
    requests = []
    if "url" in found:
        url = found["url"]
        if url.lower().endswith(".torrent") and os.path.isfile(url):
            url = os.path.abspath(url)
        folder_ = os.path.abspath(found["folder"]) if found.get("folder") else ""
        requests.append({"action": "add", "url": url, "folder": folder_, "filename": found.get("filename", ""),
                         "later": "a" in found, "silent": "n" in found, "popup": "n" not in found,
                         "quit": "q" in found})
    if "s" in found:
        requests.append({"action": "queue"})
    return requests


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


def place_key(url, page):
    """The same stream or media file on the same page, even when its signature changes."""
    return f"at {page.split('#')[0]} {urlsplit(url).path}"


def video_key(info, audio):
    site, vid = info.get("extractor_key") or info.get("ie_key") or "", str(info.get("id") or "")
    if site in ("", "Generic"):  # generic ids repeat across sites, so use the link
        vid = f"{info.get('webpage_url') or info.get('url')} {vid}"
    return f"{'audio' if audio else 'video'} {site} {vid}"


def still_there(path, target):
    """A saved file still exists; a portable copy may have moved to another drive letter."""
    return bool(path) and (os.path.exists(path) or
                           paths.PORTABLE and os.path.exists(os.path.join(target, os.path.basename(path))))


def on_disk(info, audio, target, key=""):
    """True when this video's finished file is still on the computer."""
    path = load_history().get(key or video_key(info, audio))
    if still_there(path, target):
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


def options(quality, playlist, target, hook, lang="", filename=""):
    o = {"outtmpl": os.path.join(target, "%(title).80s [%(id)s].%(ext)s"), "noplaylist": not playlist,
         "progress_hooks": [hook], "logger": Quiet(), "concurrent_fragment_downloads": 8,
         "continuedl": True, "windowsfilenames": True}
    if filename and not playlist:  # keep our extension: the real one is known only later
        stem, ext = os.path.splitext(engine.safe_name(filename))
        if ext[1:].lower() not in ("mp4", "mkv", "webm", "mp3", "m4a"):
            stem += ext
        o["outtmpl"] = os.path.join(target, stem.replace("%", "%%") + ".%(ext)s")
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


def worker(key, url, quality, playlist, target, lang="", cookies=None, at=None, filename="", referer=""):
    streams = {}  # video and sound arrive as separate files
    live = {}  # the running yt-dlp's settings, so a new limit applies at once

    def hook(d):
        if key in cancelled:
            raise yt_dlp.utils.DownloadCancelled()
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        pct = f"{d.get('downloaded_bytes', 0) * 100 / total:.0f}%" if total else "..."
        speed = f"{(d.get('speed') or 0) / 1048576:.1f} MB/s"
        name = os.path.basename(d.get("filename", ""))
        jobs.put(("meta", key, total, d.get("eta")))
        jobs.put(("update", key, name, f"{pct}  {speed}"))
        parts = f"{d['fragment_index']}/{d['fragment_count']}" if d.get("fragment_count") else ""
        streams[name] = (name, d.get("downloaded_bytes") or 0, total or 0, d.get("speed") or 0, d.get("eta"), parts)
        tell(key, {"streams": list(streams.values())[-50:]})
        if "params" in live:
            live["params"]["ratelimit"] = cap(key) or None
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
                k = place_key(url, referer) + (" audio" if audio else "") if referer else video_key(info, audio)
                with lock:
                    busy = k in active and k not in claimed
                if busy or on_disk(info, audio, target, k):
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

            o = options(quality, playlist, target, hook, lang, filename)
            if cap(key):
                o["ratelimit"] = cap(key)
            o["match_filter"], o["post_hooks"] = skip_duplicates, [finished]
            if referer:
                o["http_headers"] = {"Referer": referer}
            if cookies:
                o["cookiefile"] = jar = cookie_file(cookies)
            try:
                with yt_dlp.YoutubeDL(o) as y:
                    live["params"] = getattr(y, "params", {})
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


def file_worker(key, url, referer, target, at=None, filename="", page=""):
    def progress(got, size, rate):
        pct = f"{got * 100 / size:.0f}%" if size else f"{got / 1048576:.1f} MB"
        jobs.put(("meta", key, size, (size - got) / rate if size and rate else None))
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
            here = place_key(url, page) if page and MEDIA.search(urlsplit(url).path) else ""
            if here and not still_there(old, target):
                old = load_history().get(here)
            if busy or still_there(old, target):
                state = "ডুপ্লিকেট: এটা আগেই নামানো হয়েছে"
            else:
                path = engine.download(url, target, progress, lambda: key in cancelled,
                                       lambda: cap(key), referer,
                                       lambda rows: tell(key, {"connections": rows}), filename,
                                       lambda name: jobs.put(("name", key, name)))
                remember(k, path)
                if here:
                    remember(here, path)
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


def torrent_worker(key, source, target, ask=True):
    def progress(got, size, rate, note):
        pct = f"{got * 100 / size:.0f}%" if size else note
        jobs.put(("meta", key, size, (size - got) / rate if size and rate and note != "Seeding" else None))
        label = f"{pct} {note}" if size else note
        jobs.put(("update", key, None, f"{label}  {rate / 1048576:.1f} MB/s"))

    def choose(names):
        answer, ready = [], threading.Event()
        jobs.put(("choose", names, answer, ready))
        while not ready.wait(0.5):
            if key in cancelled:
                return None
        return answer[0]

    claimed = []

    def seen(info_hash):
        k = "torrent " + info_hash
        with lock:
            if k in active:
                return True
            active.add(k)
        claimed.append(k)
        old = load_history().get(k)
        return still_there(old, target)

    with slots:
        try:
            if key in cancelled:
                raise engine.Cancelled()
            info_hash, path = torrent.download(source, target, progress, lambda: key in cancelled,
                                               lambda: cap(key), choose if ask else None, seen, seeding[0],
                                               lambda data: tell(key, data), lambda: watched(key))
            if path is None:
                state = "ডুপ্লিকেট: এটা আগেই নামানো হয়েছে"
            else:
                remember("torrent " + info_hash, path)
                jobs.put(("file", key, path))
                state = "Done"
        except engine.Cancelled:
            state = "Cancelled"
        except Exception as e:
            state = "Failed: " + str(e)[:150]
        finally:
            with lock:
                active.difference_update(claimed)
        jobs.put(("update", key, None, state))


class Server(ThreadingHTTPServer):
    # Windows would let a second copy bind the same port with address reuse on
    allow_reuse_address = False


def opened_link(args):
    """The magnet link or .torrent file Windows asked us to open, if any."""
    for arg in args:
        if arg.startswith("magnet:?"):
            return arg
        if arg.lower().endswith(".torrent") and os.path.isfile(arg):
            return os.path.abspath(arg)
    return None


def show_running(link=None):
    """Hands a link to the copy that is already open, or just shows its window."""
    import cli
    try:
        cli.call({"action": "add", "url": link, "popup": True} if link else {"action": "show"})
    except (RuntimeError, OSError, ValueError):
        pass


class Handler(BaseHTTPRequestHandler):
    def api(self):
        """Local programs (si-cli, AI assistants) prove who they are with the token file."""
        status, result = 403, {}
        sent = self.headers.get("X-SI-Token", "")
        if hmac.compare_digest(sent.encode(), paths.token().encode()) and \
                self.headers.get("Host") == f"127.0.0.1:{PORT}":
            try:
                size = int(self.headers.get("Content-Length", 0))
                request = json.loads(self.rfile.read(min(size, 10000)))
                reply, ready = [], threading.Event()
                jobs.put(("api", request, reply, ready))  # the window's thread owns the list
                status = 200 if ready.wait(15) else 503
                result = reply[0] if reply else {}
            except Exception:
                status = 400
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api":
            return self.api()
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
                ok = url.startswith(("http://", "https://", "ftp://", "ftps://", "magnet:?")) and q in QUALITY and lang in LANGS
                if ok and torrent.is_torrent(url):
                    torrent.lib()  # refuse when torrents cannot work here
                    jobs.put(("addtorrent", url))
                elif ok and data.get("file"):
                    # refuse unless we can really fetch it, so the browser keeps its own download
                    referer = str(data.get("referer", ""))
                    engine.probe(url, referer)
                    jobs.put(("addfile", url, referer, str(data.get("name", ""))[:150],
                              str(data.get("page", ""))))
                elif ok:
                    extra = {}
                    page, name = str(data.get("page", "")), str(data.get("name", ""))[:80]
                    if page.startswith(("http://", "https://")) and STREAM.search(url):
                        # a stream the browser saw on that page: named after it, and still unique
                        mark = hashlib.sha1(urlsplit(url).path.encode()).hexdigest()[:6]
                        extra = {"referer": page, "filename": f"{name or 'video'} [{mark}]"}
                    jobs.put(("add", url, q, bool(data.get("playlist")), lang,
                              data.get("cookies") or None, extra))
            except Exception:
                ok = False
        self.send_response(200 if ok else 403)
        self.end_headers()

    def log_message(self, *a): pass


def main():
    if "--check-torrent" in sys.argv:
        torrent.session()
        return
    if "--check-tray" in sys.argv:
        import ui
        sys.exit(0 if ui.tray_available() else 1)
    asked = switches(sys.argv[1:])
    link = None if asked else opened_link(sys.argv[1:])
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:  # already running
        if asked:
            import cli
            for request in asked:
                try:
                    cli.call(request)
                except (RuntimeError, OSError, ValueError):
                    pass
        elif "--hidden" not in sys.argv:
            show_running(link)
        return
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if link:
        jobs.put(("addtorrent", link))
    for request in asked:
        jobs.put(("api", request, [], threading.Event()))
    import ui
    ui.run(sys.modules[__name__])


if __name__ == "__main__":
    main()
