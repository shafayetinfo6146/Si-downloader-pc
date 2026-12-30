"""Small helpers without any window: clipboard links, site rules, watched folder, feeds, numbers."""
import json, os, re, shutil, time, urllib.parse, zipfile
import xml.etree.ElementTree as ET

VIDEO_PAGE = re.compile(
    r"^https?://([\w-]+\.)*(youtube\.com/(watch\?|shorts/)|youtu\.be/|facebook\.com/(watch|reel|.+/videos/)|"
    r"fb\.watch/|instagram\.com/(p|reel|tv)/|tiktok\.com/.+/video/|vimeo\.com/\d|dailymotion\.com/video/|"
    r"(x|twitter)\.com/.+/status/)", re.I)


def clipboard_link(text, is_file, is_torrent):
    """The one link worth offering to download, or ""."""
    text = (text or "").strip()
    if len(text) > 2000 or len(text.split()) != 1:
        return ""
    if text.startswith("magnet:?"):
        return text
    if not text.lower().startswith(("http://", "https://", "ftp://", "ftps://")):
        return ""
    return text if is_file(text) or is_torrent(text) or VIDEO_PAGE.match(text) else ""


def site_rule(rules, url):
    """rules: lines of "example.com | folder | KB/s". Returns (folder, limit) for the link."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    for line in (rules or "").splitlines():
        domain, folder, limit = ([p.strip() for p in line.split("|")] + ["", ""])[:3]
        domain = domain.lower()
        if domain and (host == domain or host.endswith("." + domain)):
            return folder, int(limit) if limit.isdigit() else 0
    return "", 0


def watched_torrents(folder, keep):
    """Takes new .torrent files out of the watched folder, into keep."""
    found = []
    try:
        names = os.listdir(folder) if folder else []
    except OSError:
        return found
    for name in sorted(names):
        path = os.path.join(folder, name)
        try:
            if not name.lower().endswith(".torrent") or not os.path.isfile(path) \
                    or time.time() - os.path.getmtime(path) < 2:  # still being written
                continue
            os.makedirs(keep, exist_ok=True)
            stem, n = name[:-8], 0
            out = os.path.join(keep, name)
            while os.path.exists(out):
                n += 1
                out = os.path.join(keep, f"{stem} ({n}).torrent")
            shutil.move(path, out)
            found.append(out)
        except OSError:
            pass
    return found


def feed_links(data):
    """(title, torrent or magnet link) for every entry of an RSS or Atom feed."""
    if b"<!ENTITY" in data:
        raise ValueError("This feed is not accepted")
    out = []
    for entry in ET.fromstring(data).iter():
        if entry.tag.split("}")[-1] not in ("item", "entry"):
            continue
        title, links = "", []
        for part in entry:
            tag, text = part.tag.split("}")[-1], (part.text or "").strip()
            if tag == "title":
                title = text
            elif tag in ("enclosure", "link"):
                links.append(part.get("url") or part.get("href") or text)
            elif tag.lower() in ("magneturi", "guid"):
                links.append(text)
        for link in links:
            if link.startswith("magnet:?") or (link.startswith(("http://", "https://"))
                                               and link.split("?")[0].lower().endswith(".torrent")):
                out.append((title, link))
                break
    return out


def new_from_feeds(feeds, store, read):
    """feeds: lines of "address words that must be in the title". read(url) returns the bytes.

    The first look at a feed only remembers what is there, so old entries are not downloaded.
    """
    try:
        with open(store, encoding="utf-8") as f:
            seen = json.load(f)
    except (OSError, ValueError):
        seen = {}
    new = []
    for line in (feeds or "").splitlines():
        if not line.strip():
            continue
        url, *words = line.split()
        try:
            entries = feed_links(read(url))
        except Exception:
            continue  # tried again next time
        first = url not in seen
        known = set(seen.get(url, []))
        for title, link in entries:
            if link not in known and not first and all(w.lower() in title.lower() for w in words):
                new.append(link)
        seen[url] = [link for _, link in entries] + [x for x in seen.get(url, [])
                                                     if x not in {l for _, l in entries}][:500]
    os.makedirs(os.path.dirname(store), exist_ok=True)
    with open(store, "w", encoding="utf-8") as f:
        json.dump(seen, f)
    return new


def count(store, category, size):
    """Adds one finished download to this month's numbers."""
    data = totals(store)
    entry = data.setdefault(time.strftime("%Y-%m"), {}).setdefault(category, [0, 0])
    entry[0] += 1
    entry[1] += int(size or 0)
    os.makedirs(os.path.dirname(store), exist_ok=True)
    with open(store, "w", encoding="utf-8") as f:
        json.dump(data, f)


def totals(store):
    try:
        with open(store, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def renew(folders, name, old, new):
    """Lets a half-done file continue from a new address for the same file."""
    for folder in folders:
        state = os.path.join(folder, name + ".sistate")
        try:
            with open(state, encoding="utf-8") as f:
                saved = json.load(f)
            if saved.get("url") != old:
                continue
            saved["url"] = new
            with open(state, "w", encoding="utf-8") as f:
                json.dump(saved, f)
            return True
        except (OSError, ValueError, AttributeError):
            pass
    return False


def section(text):
    """"1:00-2:30" -> (60, 150), "" -> None; anything else is an error."""
    text = (text or "").strip()
    if not text:
        return None

    def seconds(part):
        fields = part.strip().split(":")
        if len(fields) > 3 or not all(f.isdigit() for f in fields):
            raise ValueError("Write the part like 1:00-2:30")
        total = 0
        for f in fields:
            total = total * 60 + int(f)
        return total
    start, sep, end = text.partition("-")
    if not sep or seconds(end) <= seconds(start):
        raise ValueError("Write the part like 1:00-2:30")
    return seconds(start), seconds(end)


def zip_damaged(path):
    """True when a downloaded ZIP cannot be read back. Password protected files are left alone."""
    if not path.lower().endswith(".zip"):
        return False
    try:
        with zipfile.ZipFile(path) as z:
            if any(i.flag_bits & 1 for i in z.infolist()):
                return False
            return z.testzip() is not None
    except NotImplementedError:  # a packing method Python does not know
        return False
    except Exception:
        return True


def segments(folders, name):
    """(size, stretches still missing) of a half done file, or None."""
    for folder in folders:
        try:
            with open(os.path.join(folder, name + ".sistate"), encoding="utf-8") as f:
                saved = json.load(f)
            return int(saved["size"]), [(int(a), int(b)) for a, b in saved["todo"]]
        except (OSError, ValueError, KeyError, TypeError):
            pass
    return None
