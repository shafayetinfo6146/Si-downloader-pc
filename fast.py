"""The video engine's plain web files, fetched over several connections like any other file."""
import os
import engine

CHUNK = 10 << 20  # video sites slow down a request for more than this


def suits(info, name, subtitle, test):
    """A whole file at one address; streams in pieces and cut-outs stay with the video engine."""
    return not (subtitle or test or name == "-" or info.get("fragments") or info.get("is_live")
                or info.get("section_start") or info.get("section_end")) \
        and info.get("protocol") in ("http", "https") \
        and str(info.get("url", "")).startswith(("http://", "https://"))


def speed_up(y, report, stopped, limit, detail, cancelled_error):
    """Replaces the way one YoutubeDL object saves a file."""
    original = getattr(y, "dl", None)
    if original is None:
        return

    def dl(name, info, subtitle=False, test=False):
        if not suits(info, name, subtitle, test) or os.path.exists(name):
            return original(name, info, subtitle, test)
        url = info["url"]
        headers = dict(info.get("http_headers") or {})
        jar = getattr(y, "cookiejar", None)
        cookie = jar.get_cookie_header(url) if hasattr(jar, "get_cookie_header") else ""

        def progress(got, size, rate):
            if not stopped():
                report({"status": "downloading", "filename": name, "downloaded_bytes": got, "total_bytes": size,
                        "speed": rate, "eta": (size - got) / rate if size and rate else None})

        identity = " ".join(str(info.get(k) or "") for k in ("extractor_key", "webpage_url", "id", "format_id"))
        try:
            path = engine.download(url, os.path.dirname(name) or ".", progress, stopped, limit,
                                   headers.get("Referer", ""), detail, os.path.basename(name), cookie=cookie or "",
                                   headers=headers, chunk=CHUNK, identity=identity)
        except engine.Cancelled:
            raise cancelled_error()
        except Exception as e:
            if engine.transient(e):
                raise  # the half done file stays, and the download is tried again
            for leftover in (name + ".sipart", name + ".sistate"):
                if os.path.exists(leftover):
                    os.remove(leftover)
            return original(name, info, subtitle, test)
        if path != name:
            os.replace(path, name)  # the video engine looks for exactly this name
        return True, True

    y.dl = dl


LEVELS = (2160, 1440, 1080, 720, 480, 360, 240, 144)


def choices(info):
    """The qualities this video really has, best first: [{quality, label, ext, size}]."""
    formats = info.get("formats") or []
    size = lambda f: f.get("filesize") or f.get("filesize_approx") or 0
    sounds = [f for f in formats if f.get("vcodec") == "none" and f.get("acodec") not in (None, "none")]
    sound = max(sounds, key=lambda f: (f.get("ext") == "m4a", f.get("abr") or 0), default={})
    found = {}
    for f in formats:
        height, width = f.get("height"), f.get("width")
        if f.get("vcodec") == "none" or not height:
            continue
        # the app picks by height; a tall phone video is named after its narrow side
        value = min((v for v in LEVELS if v >= height), default=LEVELS[0])
        rank = (height, str(f.get("vcodec", "")).startswith("avc"), f.get("tbr") or 0)
        if value not in found or rank > found[value][0]:
            total = size(f) and size(f) + (size(sound) if f.get("acodec") == "none" else 0)
            found[value] = rank, {"quality": str(value), "label": min(height, width or height), "ext": "MP4",
                                  "size": int(total)}
    rows = [found[v][1] for v in LEVELS if v in found]
    if rows:
        rows.append({"quality": "MP3", "label": 0, "ext": "MP3", "size": int(size(sound))})
    return rows
