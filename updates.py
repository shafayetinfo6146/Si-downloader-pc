"""Newer copies of the video engine (yt-dlp) and of the app itself, checked against published SHA-256."""
import hashlib, importlib, json, os, re, sys, tempfile, time, urllib.request
import paths

FOLDER = os.path.join(paths.DATA, "engine")
STATE = os.path.join(FOLDER, "current.json")
PYPI = "https://pypi.org/pypi/{}/json"
RELEASE = "https://api.github.com/repos/shafayetinfo6146/Si-downloader-pc/releases/latest"
SETUP = "SI-Downloader-Setup.exe"


def _state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def version_tuple(text):
    return tuple(int(n) for n in re.findall(r"\d+", text))


def load_engine():
    """Imports yt-dlp, preferring the copy downloaded for this build."""
    state = _state()
    added = []
    if state.get("build") == paths.BUILD:  # a newer build of the app ships a newer engine itself
        added = [os.path.join(FOLDER, str(n)) for n in state.get("files", [])]
        if not all(os.path.isfile(p) for p in added):
            added = []
    sys.path[:0] = added
    try:
        return importlib.import_module("yt_dlp")
    except Exception:
        if not added:
            raise
        for p in added:  # a broken download must not stop the app
            sys.path.remove(p)
        for name in [n for n in sys.modules if n.split(".")[0] in ("yt_dlp", "yt_dlp_ejs")]:
            del sys.modules[name]
        return importlib.import_module("yt_dlp")


def _get(url, timeout=60):
    request = urllib.request.Request(url, headers={"User-Agent": "SIDownloader"})
    with urllib.request.urlopen(request, timeout=timeout) as r:
        return r.read()


def _wheel(info):
    """(file name, address, sha256) of the pure-Python wheel in PyPI's answer."""
    for f in info["urls"]:
        if f["filename"].endswith("py3-none-any.whl"):
            return f["filename"], f["url"], f["digests"]["sha256"]
    raise ValueError("No wheel")


def _save(folder, name, url, digest):
    data = _get(url, 300)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("The download does not match its checksum")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, os.path.basename(name))
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)
    return path


def fetch(force=False):
    """Downloads a newer video engine. Returns its version, or "" when there is nothing newer."""
    import yt_dlp
    info = json.loads(_get(PYPI.format("yt-dlp")))
    version = info["info"]["version"]
    os.makedirs(FOLDER, exist_ok=True)
    state = {**_state(), "checked": time.time()}
    newer = force or version_tuple(version) > version_tuple(yt_dlp.version.__version__)
    if newer:
        wheels = [_wheel(info)]
        for need in info["info"].get("requires_dist") or []:  # the matching YouTube script solver
            found = re.match(r"yt-dlp-ejs==([\d.]+)", need)
            if found:
                wheels.append(_wheel(json.loads(_get(PYPI.format(f"yt-dlp-ejs/{found.group(1)}")))))
                break
        state.update(build=paths.BUILD, version=version,
                     files=[os.path.basename(_save(FOLDER, *w)) for w in wheels])
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f)
    return version if newer else ""


def due(days=7):
    return time.time() - _state().get("checked", 0) > days * 86400


def installer(answer):
    """Downloads the release's installer and returns its path, only when its checksum matches."""
    for asset in answer.get("assets", []):
        digest = str(asset.get("digest") or "")
        if asset.get("name") == SETUP and digest.startswith("sha256:") \
                and str(asset.get("browser_download_url", "")).startswith("https://github.com/shafayetinfo6146/"):
            return _save(tempfile.mkdtemp(), SETUP, asset["browser_download_url"], digest[7:])
    return ""
