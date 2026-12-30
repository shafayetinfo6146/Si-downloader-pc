"""Multi-connection file downloader with resume (HTTP, HTTPS, FTP, FTPS)."""
import base64, ftplib, json, os, re, ssl, sys, threading, time, urllib.error, urllib.parse, urllib.request

PARTS, BLOCK, MIN_SPLIT = 8, 1 << 16, 1 << 20
AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SIDownloader"


PROXY = [""]  # "" = whatever the system uses
_names, _name_lock = set(), threading.Lock()  # part files being written right now


class Cancelled(Exception):
    pass


def transient(e):
    """True for a failure that may well go away by itself."""
    if isinstance(e, urllib.error.HTTPError):
        return e.code in (408, 429, 500, 502, 503, 504)
    if isinstance(e, (urllib.error.URLError, TimeoutError, ConnectionError)):
        return True
    return str(e) in ("Connection closed early", "Download incomplete")


def web_address(url):
    """(address the server accepts, "Basic ..." or ""): spaces and non-Latin letters are encoded."""
    p = urllib.parse.urlsplit(url)
    host, auth = p.netloc, ""
    if "@" in host:
        user, host = host.rsplit("@", 1)
        name, _, password = user.partition(":")
        pair = f"{urllib.parse.unquote(name)}:{urllib.parse.unquote(password)}"
        auth = "Basic " + base64.b64encode(pair.encode()).decode()
    if not host.isascii():
        name, colon, port = host.partition(":")
        host = name.encode("idna").decode() + colon + port
    safe = "/:?#[]@!$&'()*+,;=%~"
    return urllib.parse.urlunsplit((p.scheme, host, urllib.parse.quote(p.path, safe=safe),
                                    urllib.parse.quote(p.query, safe=safe), "")), auth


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


def _open(url, start=None, end=None, referer="", cookie="", extra=None):
    if is_ftp(url):
        return _FtpBody(url, start)
    headers = {"User-Agent": AGENT, **(extra or {}), "Accept-Encoding": "identity"}
    if referer.startswith(("http://", "https://")):
        headers["Referer"] = referer
    if start is not None:
        headers["Range"] = f"bytes={start}-{'' if end is None else end - 1}"
    address, auth = web_address(url)
    request = urllib.request.Request(address, headers=headers)
    # "unredirected": a password or cookie is never passed on to another address
    if auth:
        request.add_unredirected_header("Authorization", auth)
    if cookie:
        request.add_unredirected_header("Cookie", cookie)
    handlers = [urllib.request.ProxyHandler({"http": PROXY[0], "https": PROXY[0]})] if PROXY[0] else []
    return urllib.request.build_opener(*handlers).open(request, timeout=30)


def safe_name(name):
    name = os.path.basename(name.replace("\\", "/"))
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    if re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", name):
        name = "_" + name
    stem, ext = os.path.splitext(name)
    return stem[:150] + ext[:20] or "download"


def probe(url, referer="", cookie="", tag=None, headers=None):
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
    with _open(url, 0, referer=referer, cookie=cookie, extra=headers) as r:
        h = r.headers
        if tag is not None:  # changes when the file on the server is replaced
            tag.append((h.get("ETag") or "") + (h.get("Last-Modified") or ""))
        if h.get_content_type() == "text/html" and h.get_content_disposition() != "attachment":
            raise ValueError("This link is a web page, not a file")
        name = h.get_filename() or urllib.parse.unquote(urllib.parse.urlsplit(r.url).path.rsplit("/", 1)[-1])
        ranged = r.status == 206
        total = h.get("Content-Range", "").rsplit("/", 1)[-1] if ranged else h.get("Content-Length", "")
        size = int(total) if total.isdigit() else 0
        return safe_name(name), size, ranged and size > 0


def download(url, folder, progress, stopped, limit=lambda: 0, referer="",
             detail=lambda rows: None, filename="", named=lambda name: None, cookie="", place=None,
             headers=None, chunk=0, identity=""):
    """Saves url into folder and returns the path. limit() is bytes per second, 0 = none.

    chunk: the most to ask for in one request, for servers that slow down long ones.
    identity: what a half done file is known by, when its address changes every time."""
    tag = []
    name, size, ranged = probe(url, referer, cookie, tag, headers)
    tag = tag[0] if tag else ""
    if filename:
        name = safe_name(filename)
    if place:
        folder = place(name)
    os.makedirs(folder, exist_ok=True)
    name, held = _claim(folder, name, identity or url)
    try:
        named(name)
        return _fetch(url, folder, name, size, ranged, tag, progress, stopped, limit, referer, detail, cookie,
                      headers, chunk, identity or url)
    finally:
        with _name_lock:
            _names.discard(held)


def _claim(folder, name, url):
    """A part-file name that no other download is writing or keeping a half-done file under."""
    stem, ext = os.path.splitext(name)
    n = 0
    while True:
        candidate = f"{stem} ({n}){ext}" if n else name
        base = os.path.join(folder, candidate)
        with _name_lock:
            if base.lower() not in _names:
                try:
                    with open(base + ".sistate", encoding="utf-8") as f:
                        owner = json.load(f)["url"]
                except (OSError, ValueError, KeyError, TypeError):
                    owner = url
                if owner == url or not os.path.exists(base + ".sipart"):
                    _names.add(base.lower())
                    return candidate, base.lower()
        n += 1


def _mark_from_internet(path):
    """What browsers do, so Windows still warns before running a downloaded program."""
    if sys.platform == "win32":
        try:
            with open(path + ":Zone.Identifier", "w") as f:
                f.write("[ZoneTransfer]\r\nZoneId=3\r\n")
        except OSError:
            pass  # drives such as FAT32 cannot hold the mark


def _fetch(url, folder, name, size, ranged, tag, progress, stopped, limit, referer, detail, cookie,
           headers, chunk, identity):
    parts = min(PARTS, 4) if is_ftp(url) else PARTS  # FTP servers allow few connections
    part, state = os.path.join(folder, name + ".sipart"), os.path.join(folder, name + ".sistate")
    todo = None
    if ranged and os.path.exists(part):
        try:
            with open(state, encoding="utf-8") as f:
                saved = json.load(f)
            if saved["url"] == identity and saved["size"] == size and saved.get("tag", tag) in (tag, ""):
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
        while True:
            end = min(piece[1], piece[0] + chunk) if chunk and ranged else piece[1]
            request(piece, line, end)
            # the next request of this piece, unless it is complete or the server cut this one short
            if not (chunk and ranged) or errors or stopped() or piece[0] >= piece[1] or piece[0] < end:
                return

    def request(piece, line, end):
        with _open(url, piece[0] if ranged else None, end if ranged else None, referer, cookie, headers) as r, \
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
            json.dump({"url": identity, "size": size, "todo": left, "tag": tag}, f)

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
    if not is_ftp(url):
        _mark_from_internet(out)
    return out
