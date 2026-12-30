"""Problems found by checking the whole app, kept from coming back."""
import functools, os, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import app, engine, manager

box = tempfile.mkdtemp()
app.HISTORY = os.path.join(box, "history.json")
app.RETRY_WAIT = 0.1
files = {"/a/same.bin": os.urandom(3 * 1048576), "/b/same.bin": os.urandom(3 * 1048576),
         "/%E0%A6%97%E0%A6%BE%E0%A6%A8%20one.bin": b"x" * 5000, "/flaky.bin": b"y" * 5000}
fails = {"/flaky.bin": 2}


class Web(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if fails.get(path):
            fails[path] -= 1
            return self.send_error(503)
        data = files.get(path)
        if data is None:
            return self.send_error(404)
        first, last = 0, len(data) - 1
        if self.headers.get("Range"):
            a, b = self.headers["Range"][6:].split("-")
            first, last = int(a), int(b or last)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {first}-{last}/{len(data)}")
        else:
            self.send_response(200)
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        for i in range(first, last + 1, 65536):
            self.wfile.write(data[i:min(i + 65536, last + 1)])
            time.sleep(0.005)

    def log_message(self, *a): pass


web = ThreadingHTTPServer(("127.0.0.1", 0), Web)
threading.Thread(target=web.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{web.server_port}"
nothing = lambda *a: None

# two different files with one name, at the same time
out, results = os.path.join(box, "out"), {}
threads = [threading.Thread(target=lambda p=p: results.__setitem__(p, engine.download(base + p, out, nothing, lambda: False)))
           for p in ("/a/same.bin", "/b/same.bin")]
for t in threads:
    t.start()
for t in threads:
    t.join()
assert len(set(results.values())) == 2, results
for p, path in results.items():
    assert open(path, "rb").read() == files[p], p

# spaces and Bangla letters in a link
path = engine.download(base + "/গান one.bin", out, nothing, lambda: False)
assert os.path.getsize(path) == 5000


def run(url, key, page=""):
    """One file download through the app; returns the last state it reported."""
    app.file_worker(key, url, "", os.path.join(box, "app"), page=page)
    states = []
    while not app.jobs.empty():
        job = app.jobs.get()
        if job[0] == "update":
            states.append(job[3])
    return states


states = run(base + "/flaky.bin", "1#1")
assert states[-1] == "Done" and any(s.startswith("Retrying") for s in states), states
# a renewed signature is the same file; another id is not
assert run(base + "/a/same.bin?token=1", "2#1")[-1] == "Done"
assert run(base + "/a/same.bin?token=2", "3#1")[-1].startswith("ডুপ্লিকেট")
assert run(base + "/a/same.bin?id=2", "4#1")[-1] == "Done"
assert app.place_key(base + "/p.mp4?id=1", "u") != app.place_key(base + "/p.mp4?id=2", "u")
assert app.place_key(base + "/p.mp4?id=1&sig=a", "u") == app.place_key(base + "/p.mp4?id=1&sig=b", "u")
# a stopped download that is still letting go must not look like a duplicate
assert app.claim("x", "old#1")
app.cancelled.add("old#1")
threading.Timer(0.5, app.release, ["old#1"]).start()
assert app.claim("x", "new#2")
app.release("new#2")
# the overall limit is shared
app.speed[0], _ = 1000, app.running.update({"a", "b"})
assert app.cap("a") == 500
app.speed[0] = 0
app.running.clear()

# stopping the last download of a running queue is not "queue finished"
m = manager.Manager(os.path.join(box, "list.json"), nothing, nothing)
item = m.add("http://x/a.zip", "file", later=True)
m.start_queue(manager.MAIN)
m.tick()
m.stop(item["id"])
m.tick()
assert not m.finished and not m.on
# stopping while a finished torrent only shares leaves it done
item = m.add("magnet:?x", "torrent")
m.finished_file(item["run"], results["/a/same.bin"])
m.update(item["run"], None, "100% Seeding  0.1 MB/s")
m.stop(item["id"])
assert item["status"] == "Done"

# a backup address takes over when the first one is gone
import extras
base = f"http://127.0.0.1:{web.server_port}"
app.file_worker("m", base + "/gone.bin", "", os.path.join(box, "mirror"), mirrors=(base + "/flaky.bin",))
assert open(os.path.join(box, "mirror", "flaky.bin"), "rb").read() == b"y" * 5000
# a kind of file nobody listed, added as if it were a video page
files["/thing.xyz"] = b"z" * 5000
app.worker("u", base + "/thing.xyz", "Best", False, os.path.join(box, "any"))
assert open(os.path.join(box, "any", "thing.xyz"), "rb").read() == b"z" * 5000
assert app.is_file(base + "/app.ipa") and app.is_file(base + "/x.dmg?t=1")
# a part of a video, and a damaged ZIP
assert extras.section("1:00-2:30") == (60, 150) and extras.section("") is None
for wrong in ("5", "2:00-1:00", "a-b"):
    try:
        extras.section(wrong)
    except ValueError:
        continue
    raise AssertionError(wrong)
import zipfile
whole = os.path.join(box, "ok.zip")
with zipfile.ZipFile(whole, "w") as z:
    z.writestr("a.txt", "hello" * 100)
assert not extras.zip_damaged(whole)
open(os.path.join(box, "cut.zip"), "wb").write(open(whole, "rb").read()[:40])
assert extras.zip_damaged(os.path.join(box, "cut.zip"))
# each kind of file has its own folder; an unknown kind stays at the top
app.by_type[0], keep = True, app.folder
app.folder = os.path.join(box, "typed")
for name, sub_ in [("a.zip", "Compressed"), ("a.iso", "Compressed"), ("a.exe", "Programs"), ("a.pdf", "Documents"),
                   ("a.mp3", "Music"), ("a.mkv", "Video")]:
    assert app.sorted_folder(app.folder, name) == os.path.join(app.folder, sub_), name
assert app.sorted_folder(app.folder, "a.xyz") == app.folder
assert app.sorted_folder(app.folder, "", "video", "MP3").endswith("Music")
assert app.sorted_folder("elsewhere", "a.zip") == "elsewhere"
os.makedirs(app.folder)
open(os.path.join(app.folder, "half.zip.sistate"), "w").write("{}")
assert app.sorted_folder(app.folder, "half.zip") == app.folder
app.by_type[0], app.folder = False, keep
import extras
open(os.path.join(box, "map.bin.sistate"), "w").write('{"size": 10, "todo": [[5, 10]]}')
assert extras.segments([box], "map.bin") == (10, [(5, 10)]) and extras.segments([box], "no") is None
app.make_folders(os.path.join(box, "made"))
assert sorted(os.listdir(os.path.join(box, "made"))) == ["Compressed", "Documents", "Music", "Programs", "Video"]
import paths
assert os.path.basename(paths.DOWNLOADS) != "SI Downloader"
# asking for a saved file again says where it is
while not app.jobs.empty():
    app.jobs.get()
for _ in range(2):
    app.file_worker("again", base + "/flaky.bin", "", os.path.join(box, "twice"))
told = []
while not app.jobs.empty():
    told.append(app.jobs.get())
saved = [j[2] for j in told if j[0] == "found"]
assert saved and os.path.isfile(saved[-1]), told
# copied links, site rules, watched folder, feeds, numbers, a renewed address
assert extras.clipboard_link(" https://youtu.be/abc ", app.is_file, app.torrent.is_torrent)
assert extras.clipboard_link("https://x.org/a.zip", app.is_file, app.torrent.is_torrent)
assert not extras.clipboard_link("https://x.org/page", app.is_file, app.torrent.is_torrent)
assert not extras.clipboard_link("see https://x.org/a.zip", app.is_file, app.torrent.is_torrent)
rules = "example.com | D:/x | 50\nother.org||"
assert extras.site_rule(rules, "https://dl.example.com/a") == ("D:/x", 50)
assert extras.site_rule(rules, "https://notexample.com/a") == ("", 0)
feed = lambda *names: ("<rss><channel>" + "".join(
    f'<item><title>{n}</title><enclosure url="http://h/{n}.torrent"/></item>' for n in names)
    + "</channel></rss>").encode()
store = os.path.join(box, "feeds.json")
assert extras.new_from_feeds("http://h/rss linux", store, lambda url: feed("linux-1")) == []
assert extras.new_from_feeds("http://h/rss linux", store, lambda url: feed("linux-1", "linux-2", "other")) \
    == ["http://h/linux-2.torrent"]
assert extras.new_from_feeds("http://h/rss linux", store, lambda url: feed("linux-1", "linux-2", "other")) == []
assert extras.feed_links(b'<rss><channel><item><link>magnet:?xt=urn:btih:abc</link></item></channel></rss>')
extras.count(store + "n", "Video", 10)
extras.count(store + "n", "Video", 5)
assert list(extras.totals(store + "n").values()) == [{"Video": [2, 15]}]
open(os.path.join(box, "r.bin.sistate"), "w").write('{"url": "old", "size": 1, "todo": []}')
assert extras.renew([box], "r.bin", "old", "new") and '"new"' in open(os.path.join(box, "r.bin.sistate")).read()
# the video engine's files come over several connections, a chunk at a time
import fast
asked = []
get = Web.do_GET
def counting(self):
    asked.append((self.headers.get("Range"), self.headers.get("X-Probe")))
    get(self)
Web.do_GET = counting
files["/big.mp4"] = os.urandom(5 * 1048576)
fast.CHUNK = 1 << 20
given = []
class Engine:
    cookiejar = None
    def dl(self, name, info, subtitle=False, test=False):
        given.append(name)
        return True, True
y, steps = Engine(), []
fast.speed_up(y, steps.append, lambda: False, lambda: 0, lambda rows: None, KeyboardInterrupt)
target = os.path.join(box, "fast", "Title [x].f137.mp4")
os.makedirs(os.path.dirname(target))
info = {"url": base + "/big.mp4", "protocol": "http", "http_headers": {"X-Probe": "1"}, "id": "x", "format_id": "137"}
assert y.dl(target, info) == (True, True) and not given
assert open(target, "rb").read() == files["/big.mp4"] and steps[-1]["filename"] == target
assert len(asked) > 8 and all(header == "1" for _, header in asked), asked
assert not os.path.exists(target + ".sipart")
y.dl(os.path.join(box, "s.vtt"), info, subtitle=True)
y.dl(os.path.join(box, "s.m3u8"), {**info, "protocol": "m3u8_native"})
assert len(given) == 2
# and the real video engine really goes through it
if hasattr(app.yt_dlp, "YoutubeDL"):
    fetched, plain_download = [], engine.download
    engine.download = lambda *a, **k: fetched.append(a[0]) or plain_download(*a, **k)
    app.worker("real", base + "/big.mp4", "Best", False, os.path.join(box, "real"), referer=base + "/page")
    engine.download = plain_download
    assert fetched and any(open(os.path.join(box, "real", n), "rb").read() == files["/big.mp4"]
                           for n in os.listdir(os.path.join(box, "real"))), fetched
# the menu lists what the video really has
formats = [{"vcodec": "none", "acodec": "mp4a", "ext": "m4a", "abr": 128, "filesize": 10},
           {"vcodec": "vp9", "acodec": "none", "height": 2160, "width": 3840, "filesize": 400},
           {"vcodec": "avc1", "acodec": "none", "height": 1080, "width": 1920, "filesize": 100},
           {"vcodec": "vp9", "acodec": "none", "height": 1080, "width": 1920, "filesize": 90},
           {"vcodec": "avc1", "acodec": "mp4a", "height": 360, "width": 640, "filesize": 20}]
got = fast.choices({"formats": formats})
assert [(c["quality"], c["label"], c["size"]) for c in got] == \
    [("2160", 2160, 410), ("1080", 1080, 110), ("360", 360, 20), ("MP3", 0, 10)], got
tall = fast.choices({"formats": [{"vcodec": "avc1", "height": 1920, "width": 1080}]})
assert (tall[0]["quality"], tall[0]["label"]) == ("2160", 1080), tall
assert all(c["quality"] in app.QUALITY for c in got) and fast.choices({}) == []
web.shutdown()
print("fixes ok")
