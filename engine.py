"""Multi-connection file downloader with resume (HTTP, HTTPS, FTP, FTPS)."""
import ftplib, json, os, re, ssl, threading, time, urllib.parse, urllib.request

PARTS, BLOCK, MIN_SPLIT = 8, 1 << 16, 1 << 20
AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SIDownloader"


class Cancelled(Exception):
    pass


def is_ftp(url):
    return url.lower().startswith(("ftp://", "ftps://"))


def _login(url):
    """A logged in FTP connection and the file's path on that server."""
    p = urllib.parse.urlsplit(url)
    if p.scheme.lower() == "ftps":
        ftp = ftplib.FTP_TLS(context=ssl.create_default_context())  # checks the certificate
    else:
        ftp = ftplib.FTP()
    ftp.connect(p.hostname, p.port or 21, timeout=30)
    ftp.login(urllib.parse.unquote(p.username or "anonymous"), urllib.parse.unquote(p.password or "anonymous@"))
    if isinstance(ftp, ftplib.FTP_TLS):
        ftp.prot_p()
    ftp.voidcmd("TYPE I")
    return ftp, urllib.parse.unquote(p.path).lstrip("/")


class _FtpBody:
    """An FTP transfer that reads like an HTTP reply."""

    def __init__(self, url, start):
        self.ftp, path = _login(url)
        try:
            self.sock = self.ftp.transfercmd("RETR " + path, rest=start)
        except Exception:
            self.ftp.close()
            raise
        self.file = self.sock.makefile("rb")
        self.status = 200 if start is None else 206

    def read(self, n):
        return self.file.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *a):  # dropping the connection is how a part is cut short
        self.file.close()
        self.sock.close()
        self.ftp.close()


def _open(url, start=None, end=None, referer=""):
    if is_ftp(url):
        return _FtpBody(url, start)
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
    if is_ftp(url):
        ftp, path = _login(url)
        try:
            size = ftp.size(path) or 0  # fails for folders and missing files
            try:
                ranged = ftp.sendcmd("REST 1").startswith("350")
                ftp.sendcmd("REST 0")
            except ftplib.Error:
                ranged = False
        finally:
            ftp.close()
        return safe_name(path.rsplit("/", 1)[-1]), size, ranged and size > 0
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
             detail=lambda rows: None, filename="", named=lambda name: None):
    """Saves url into folder and returns the path. limit() is bytes per second, 0 = none."""
    name, size, ranged = probe(url, referer)
    if filename:
        name = safe_name(filename)
    named(name)
    parts = min(PARTS, 4) if is_ftp(url) else PARTS  # FTP servers allow few connections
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
        step = max(size // parts, 1)
        todo = [[i * step, size if i == parts - 1 else (i + 1) * step] for i in range(parts)] \
            if ranged and size >= MIN_SPLIT else [[0, size]]
        with open(part, "wb") as f:
            f.truncate(size)
    lock, errors, busy = threading.Lock(), [], []
    got = [size - sum(b - a for a, b in todo) if ranged else 0]
    waiting = [p for p in todo if not size or p[0] < p[1]]
    began, fresh = time.time(), [0]
    pace = [0, began, 0]  # the limit in force, since when, and the bytes before that
    count = parts if ranged else 1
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
                most = limit()
                if most != pace[0]:  # changed while running: measure from now
                    pace[:] = [most, time.time(), fresh[0]]
                if most:
                    time.sleep(max(0, min((fresh[0] - pace[2]) / most - (time.time() - pace[1]), 2)))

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
                        with lock:
                            spare = is_ftp(url) and ranged and len(busy) > 1
                            if spare:  # this server allows fewer connections: leave it to the others
                                busy.remove(piece)
                                waiting.append(piece)
                                line["piece"] = None
                        if spare:
                            return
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
    if ranged and not (errors or stopped()) and any(p[0] < p[1] for p in busy + waiting):
        errors.append(OSError("Download incomplete"))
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
