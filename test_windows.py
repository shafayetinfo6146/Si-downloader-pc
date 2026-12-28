"""Real windows: progress for each kind of download, connection details, two queues at once."""
import functools, os, tempfile, threading, time, tkinter as tk
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import ImageGrab
import engine, manager, progress

# every connection is reported
data = os.urandom(6 * 1048576)


class Slow(BaseHTTPRequestHandler):
    def do_GET(self):
        a, b = 0, len(data)
        part = self.headers.get("Range")
        if part:
            first, last = part.split("=")[1].split("-")
            a, b = int(first), int(last) + 1 if last else len(data)
        self.send_response(206 if part else 200)
        self.send_header("Content-Length", str(b - a))
        if part:
            self.send_header("Content-Range", f"bytes {a}-{b - 1}/{len(data)}")
        self.end_headers()
        try:
            for i in range(a, b, 65536):
                self.wfile.write(data[i:min(i + 65536, b)])
                time.sleep(0.15)
        except OSError:
            pass

    def log_message(self, *a): pass


web = ThreadingHTTPServer(("127.0.0.1", 8011), Slow)
threading.Thread(target=web.serve_forever, daemon=True).start()
reports = []
out = engine.download("http://127.0.0.1:8011/big.bin", tempfile.mkdtemp(), lambda *a: None, lambda: False,
                      detail=reports.append)
assert open(out, "rb").read() == data
assert any(sum(1 for row in r if row[2] > 0) > 1 for r in reports), "only one connection reported"
assert all(len(r) == engine.PARTS for r in reports)

# two queues run side by side, each with its own limit
started = []
m = manager.Manager(os.path.join(tempfile.mkdtemp(), "l.json"), lambda r, i, c: started.append(r), lambda r: None)
m.queues = {manager.MAIN: 1, "Night": 2}
main = [m.add(f"http://x/{n}.zip", "file", later=True) for n in range(2)]
night = [m.add(f"http://x/n{n}.zip", "file", later=True, queue="Night") for n in range(3)]
m.start_queue(manager.MAIN)
m.start_queue("Night")
m.tick()
assert len(started) == 3 and sum(1 for i in night if i["run"]) == 2
assert manager.matches(night[0], "q:Night") and not manager.matches(night[0], "q:" + manager.MAIN)
m.stop_queue("Night")
assert main[0]["run"] and not any(i["run"] for i in night) and list(m.on) == [manager.MAIN]
m.delete_queue("Night")
assert all(manager.queue_of(i) == manager.MAIN and not i["queued"] for i in night)

# the windows themselves
root = tk.Tk()
root.withdraw()
samples = {
    "file": {"connections": reports[len(reports) // 2]},
    "video": {"streams": [("video.f137.mp4", 3145728, 9437184, 524288, 12, "3/20")]},
    "torrent": {"files": [("pack/a.bin", 2097152, 1048576)], "peers": [("10.0.0.2:6881", "client", 0.5, 2048, 0)],
                "trackers": [("udp://tracker.example:80", "OK")], "pieces": [True] * 500 + [False] * 700},
}
for n, (kind, detail) in enumerate(samples.items()):
    item = {"id": kind, "kind": kind, "name": f"sample {kind}", "url": "http://example.com/" + kind,
            "status": "Downloading", "progress": "50%", "size": 9437184, "rate": "1.0 MB/s", "eta": "0:08", "run": "r"}
    window = progress.Window(root, item, lambda k: None, lambda k: None, lambda k: None)
    window.show(item, "50%", detail)
    window.show(item, "50%", detail)  # updating rows in place
    assert all(table.get_children() for table in window.tables.values()), kind
    window.top.geometry(f"600x420+{n * 200}+{n * 130}")
    window.top.attributes("-topmost", True)
for _ in range(10):
    root.update()
    time.sleep(0.2)
# right-to-left flips packed and gridded windows without upsetting Tk
import lang, rtl
from tkinter import ttk
lang.current[0] = "ar"
mirrored = progress.Window(root, {**item, "kind": "torrent"}, lambda k: None, lambda k: None, lambda k: None)
mirrored.show(item, "50%", samples["torrent"])
form = tk.Toplevel(root)
label, box = ttk.Label(form, text="a"), ttk.Entry(form)
label.grid(row=0, column=0, sticky="w")
box.grid(row=0, column=1, columnspan=2)
centred = ttk.Label(form, text="c")
centred.grid(row=1, column=0)
rtl.mirror(form)
assert int(label.grid_info()["column"]) == 2 and int(box.grid_info()["column"]) == 0
assert str(label.grid_info()["sticky"]) == "e"
root.update()
mirrored.top.destroy()
form.destroy()
lang.current[0] = "en"
if os.path.isdir("out"):
    ImageGrab.grab().save("out/progress.png")
root.destroy()
web.shutdown()
print("windows ok")
