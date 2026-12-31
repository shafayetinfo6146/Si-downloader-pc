"""Real windows: the main window and its dialogs, progress for each kind of download, two queues at once."""
import os, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QTreeWidgetItemIterator
import app as core, engine, lang, manager, progress, ui, vault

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
application = ui.application()


def settle(seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        application.processEvents()
        time.sleep(0.02)


def shot(widget, name):
    settle()
    picture = widget.grab()
    assert not picture.isNull()
    if os.path.isdir("out"):
        picture.save(f"out/{name}.png")


samples = {
    "file": {"connections": reports[len(reports) // 2]},
    "video": {"connections": reports[len(reports) // 2], "streams": [("video.f137.mp4", 3145728, 9437184, 524288, 12, "3/20")]},
    "torrent": {"files": [("pack/a.bin", 2097152, 1048576)], "peers": [("10.0.0.2:6881", "client", 0.5, 2048, 0)],
                "trackers": [("udp://tracker.example:80", "OK")], "pieces": [True] * 500 + [False] * 700},
}
for kind, detail in samples.items():
    item = {"id": kind, "kind": kind, "name": f"sample {kind}", "url": "http://example.com/" + kind,
            "status": "Downloading", "progress": "50%", "size": 9437184, "rate": "1.0 MB/s", "eta": "0:08", "run": "r"}
    window = progress.Window(item, lambda k: None, lambda k: None, lambda k: None)
    for rate in ("0.4 MB/s", "1.2 MB/s", "0.9 MB/s", "1.0 MB/s"):
        window.show_item({**item, "rate": rate}, "50%", detail)  # updating rows in place
    window.show()
    assert all(t.topLevelItemCount() for t in window.tables.values()), kind
    assert window.bar.value() == 50 and window.graph.values[-1] == 1.0
    if kind == "file":
        shot(window, "progress")
    window.close()

# the main window, with its own empty data folder
box = tempfile.mkdtemp()
core.HISTORY, core.folder = os.path.join(box, "history.json"), os.path.join(box, "downloads")
vault.DIR = os.path.join(box, "vault")
main = ui.MainWindow(core)
main.settings.update(language="en", show_complete=True)
main.show()
settle()
add = main.add_url("")
add.link.setText("http://127.0.0.1:9/setup.exe")
assert add.add(True)["kind"] == "file"
for url in ("http://127.0.0.1:9/film.mp4", "http://127.0.0.1:9/notes.pdf", "http://127.0.0.1:9/song.mp3"):
    main.downloads.add(url, "file", later=True)
first, second, third, fourth = main.downloads.items
first.update(name="setup.exe", status="Done", size=52428800, progress="100%", queued=False)
second.update(name="film.mp4", status="Downloading", size=734003200, progress="45%  3.1 MB/s", rate="3.1 MB/s",
              eta="2:11")
third.update(name="notes.pdf", size=1048576)
fourth.update(name="song.mp3", status="Failed", note="HTTP Error 404", queued=False)
main.announce_finished()
main.refresh()
table = main.table
assert table.topLevelItemCount() == 4
assert [table.topLevelItem(n).text(0) for n in range(4)] == ["setup.exe", "film.mp4", "notes.pdf", "song.mp3"]
assert table.topLevelItem(1).data(3, ui.PERCENT) == 45
# screen readers: every part has a name
assert table.accessibleName() and main.side.accessibleName() and main.search.accessibleName()
assert all(main.toolbar.widgetForAction(main.acts[n]).accessibleName() for n in ("add", "resume", "stop", "delete"))
shot(main, "ui")
main.set_theme("Dark")
shot(main, "ui-dark")
main.set_theme("Light")
# search, categories, sorting
def pick(key):
    rows = QTreeWidgetItemIterator(main.side)
    while rows.value():
        if rows.value().data(0, ui.KEY) == key:
            main.side.setCurrentItem(rows.value())
            return
        rows += 1
    raise AssertionError(key)


main.search.setText("film")
assert table.topLevelItemCount() == 1
main.search.setText("")
pick("Music")
assert [table.topLevelItem(n).text(0) for n in range(table.topLevelItemCount())] == ["song.mp3"]
main.side.setCurrentItem(main.side.topLevelItem(0))
table.sortByColumn(2, Qt.AscendingOrder)
main.refresh()
assert table.topLevelItem(0).text(0) == "song.mp3" and table.topLevelItem(3).text(0) == "film.mp4"
table.sortByColumn(-1, Qt.AscendingOrder)
# queues
main.new_queue("Night")
table.clearSelection()
next(table.topLevelItem(n) for n in range(4) if table.topLevelItem(n).text(0) == "notes.pdf").setSelected(True)
main.queue_selected(True, "Night")
assert third["queue"] == "Night" and third["queued"]
scheduler = ui.SchedulerDialog(main, "Night")
scheduler.on.setChecked(True)
scheduler.entries["start"].setText("02:30")
scheduler.show()
shot(scheduler, "scheduler")
assert scheduler.apply() and main.queue_named("Night")["schedule"]["start"] == "02:30"
pick("q:Night")
main.delete_queue(sure=True)
assert [q["name"] for q in main.settings["queues"]] == [manager.MAIN] and not third["queued"]
# options, properties, choose files, countdown
options = ui.OptionsDialog(main)
options.entries["limit"].setText("500")
options.show()
shot(options, "options")
assert options.apply() and core.speed[0] == 512000
properties = ui.PropertiesDialog(main, third)
properties.address.setText("http://127.0.0.1:9/new.pdf")
properties.apply()
assert third["url"] == "http://127.0.0.1:9/new.pdf"
answer, ready = [], threading.Event()
choose = ui.ChooseDialog(main, ["a.bin", "b.bin"], answer, ready)
choose.list.item(1).setCheckState(Qt.Unchecked)
choose.accept()
assert ready.is_set() and answer == [[0]]
answer, ready = [], threading.Event()
choose = ui.ChooseDialog(main, ["a.bin", "b.bin"], answer, ready)
choose.list.setCurrentRow(1)
choose.mark()
choose.accept()
assert answer == [[0, 1], [1]]
kept = os.path.join(box, "before.txt")
open(kept, "w").write("x")
old_one = main.downloads.add("http://127.0.0.1:9/before.txt", "file", True)
old_one.update(status="Done", path=kept, name="before.txt")
renaming = ui.PropertiesDialog(main, old_one)
renaming.rename.setText("after.txt")
renaming.apply()
assert old_one["name"] == "after.txt" and os.path.exists(os.path.join(box, "after.txt"))
main.downloads.remove(old_one["id"])
part = ui.AddDialog(main, "http://127.0.0.1:9/watch")
part.part.setText("1:00-2:30")
made = part.add(True)
assert made["section"] == "1:00-2:30"
main.downloads.remove(made["id"])
countdown = ui.Countdown(main, "exit")
countdown.reject()
# the command line and the browser reach the same list
reply, done = [], threading.Event()
main.handle(("api", {"action": "list"}, reply, done))
assert done.is_set() and len(reply[0]["downloads"]) == 4
# progress window from the list, then closed again
assert main.open_progress(second["id"])
main.windows[second["id"]].close()
settle()
assert not main.windows and not core.watching
# deleting with the file
path = os.path.join(box, "old.bin")
open(path, "w").write("x")
first["path"] = path
main.remove_keys([first["id"]], delete_files=True)
assert not os.path.exists(path) and len(main.downloads.items) == 3
assert ui.newer_build({"tag_name": "build-30"}, 29) == 30 and not ui.newer_build({"tag_name": "build-30"}, 30)
# many links, a numbered pattern, and a list that goes out and comes back
assert ui.expand("see http://a/f[08-10].zip http://a/x.zip text") == \
    ["http://a/f08.zip", "http://a/f09.zip", "http://a/f10.zip", "http://a/x.zip"]
many = ui.ManyDialog(main)
many.text.setPlainText("http://127.0.0.1:9/p[1-3].zip")
assert many.add(True) == 3 and len(main.downloads.items) == 6
exported = os.path.join(box, "list-export.json")
main.export_list(exported)
for item in list(main.downloads.items):
    if item["name"] == "" and "/p" in item["url"]:
        main.downloads.remove(item["id"])
assert main.import_list(exported) == 3
# ZIP contents, chosen files only, and its checksum
import zipfile
archive = os.path.join(box, "pack.zip")
with zipfile.ZipFile(archive, "w") as z:
    z.writestr("one.txt", "1")
    z.writestr("two.txt", "2")
ui.open_path = lambda path: None
main.extract_files(archive, ["two.txt"])
wanted = os.path.join(box, "pack", "two.txt")
end = time.time() + 10
while not os.path.exists(wanted) and time.time() < end:
    settle(0.1)
assert os.path.exists(wanted) and not os.path.exists(os.path.join(box, "pack", "one.txt"))
assert len(ui.sha256_of(archive)) == 64
# deleting also removes the half-finished pieces
left = [os.path.join(box, "half.bin" + end) for end in (".sipart", ".sistate")]
for path in left:
    open(path, "w").write("x")
ui.delete_download(box, {"name": "half.bin", "path": "", "kind": "file"})
assert not any(os.path.exists(path) for path in left)
# a new address for an expired one, numbers, and the new options
gone = main.downloads.add("http://127.0.0.1:9/old/film.zip?key=1", "file", True)
main.table.clearSelection()
main.refresh()
for n in range(main.table.topLevelItemCount()):
    if main.table.topLevelItem(n).data(0, ui.KEY) == gone["id"]:
        main.table.setCurrentItem(main.table.topLevelItem(n))
ui.webbrowser.open = lambda page: None
assert main.new_link()
assert not main.renewed("http://127.0.0.1:9/other.zip", "", "other.zip", "")
assert main.renewed("http://127.0.0.1:9/new/film.zip?key=2", "", "film.zip", "")
assert gone["url"].endswith("key=2")
main.downloads.stop(gone["id"])
assert "Nothing" in main.statistics() or ":" in main.statistics()
options = ui.OptionsDialog(main)
options.texts["sites"].setPlainText("example.com | | 50")
options.checks["in_order"].setChecked(True)
assert options.apply() and core.torrent.IN_ORDER[0] and main.settings["sites"]
watched = os.path.join(box, "watch")
os.makedirs(watched)
dropped = os.path.join(watched, "x.torrent")
open(dropped, "w").write("x")
os.utime(dropped, (time.time() - 60,) * 2)
main.settings["watch"] = watched
before = len(main.downloads.items)
main.watch_sources()
assert len(main.downloads.items) == before + 1 and not os.path.exists(dropped)
main.downloads.remove(main.downloads.items[-1]["id"])
main.settings["watch"] = ""
# the side tree, a torrent from a file, the file map
kinds = main.side.topLevelItem(0)
assert kinds.data(0, ui.KEY) == "All downloads" and kinds.childCount() == 7 and kinds.isExpanded()
assert main.side.topLevelItem(main.side.topLevelItemCount() - 1).childCount() == len(main.settings["queues"])
main.side.setCurrentItem(kinds.child(0))
main.refresh()
main.side.setCurrentItem(kinds)
seed = os.path.join(box, "one.torrent")
open(seed, "w").write("x")
added = main.add_torrent(seed)
assert added["kind"] == "torrent"
main.downloads.stop(added["id"])
if added["id"] in main.windows:
    main.windows[added["id"]].close()
main.downloads.remove(added["id"])
strip = ui.progress.Segments()
strip.resize(400, 18)
strip.set(1000, [(500, 1000)])
assert strip.accessibleDescription() == "50%" and not strip.grab().isNull()
# half done in the old default folder, and the person's own folders in Downloads
old = os.path.join(box, "olddefault")
os.makedirs(os.path.join(old, "Compressed"))
open(os.path.join(old, "Compressed", "half.zip.sistate"), "w").write("{}")
half = main.downloads.add("http://127.0.0.1:9/half.zip", "file", True)
half["name"] = "half.zip"
ui.keep_unfinished(main.downloads, old)
assert half["folder"] == os.path.join(old, "Compressed")
main.downloads.remove(half["id"])
real, ui.paths.DOWNLOADS = ui.paths.DOWNLOADS, os.path.join(box, "dl")
for part in ("Photos", "Torrents/pack"):
    os.makedirs(os.path.join(box, "dl", part))
for part, stays in (("Photos", True), ("Torrents/pack", False)):
    path = os.path.join(box, "dl", *part.split("/"))
    ui.delete_download(os.path.join(box, "dl"), {"kind": "torrent", "name": os.path.basename(path), "path": path})
    assert os.path.isdir(path) == stays, part
ui.paths.DOWNLOADS = real
# a file that is already there: say which one, with its own window
there = os.path.join(box, "there.exe")
open(there, "w").write("x")
again = main.downloads.add("http://127.0.0.1:9/there.exe", "file", True)
again.update(status="Duplicate", existing=there, name="there.exe")
notice = ui.CompleteDialog(main, again)
assert there in [w.text() for w in notice.findChildren(ui.QLineEdit)]
assert main.path_of(again["id"]) == there
notice.close()
main.downloads.remove(again["id"])
assert os.path.exists(there)
# a download from the browser asks where to and when, unless that is switched off
main.settings["ask_before"] = True
count = len(main.downloads.items)
main.handle(("addfile", "http://127.0.0.1:9/asked.zip", "", "", "", "", 2048))
asked = next(d for d in main.open_dialogs if isinstance(d, ui.InfoDialog))
assert len(main.downloads.items) == count  # nothing yet
assert asked.category.currentData() == "Compressed" and asked.name.text() == "asked.zip"
assert asked.folder.text().endswith("Compressed")
shot(asked, "info")
queued = asked.go(True)
assert queued["status"] == "Queued" and not queued.get("folder") and len(main.downloads.items) == count + 1
main.downloads.remove(queued["id"])
main.handle(("add", "http://127.0.0.1:9/watch", "720", False, "", None, {"name": "A video"}))
asked = next(d for d in main.open_dialogs if isinstance(d, ui.InfoDialog) and d.isVisible())
asked.folder.setText(os.path.join(box, "mine"))
asked.chosen = True
asked.ask.setChecked(True)
queued = asked.go(True)
assert queued["folder"] == os.path.join(box, "mine") and queued["quality"] == "720"
assert not main.settings["ask_before"]
main.downloads.remove(queued["id"])
# the classic window: menus, columns and buttons the person arranges, the small drop window
assert main.settings["theme"] in ui.THEMES and main.table.header().count() == len(ui.COLUMNS)
for name in ("limit_on", "limit_off"):
    main.acts[name].trigger()
    assert (core.speed[0] > 0) == (name == "limit_on")
columns = ui.ColumnsDialog(main)
columns.rows.list.setCurrentRow(1)
columns.rows.move_row(1)
columns.rows.list.item(0).setCheckState(Qt.Unchecked)  # the name column cannot go
main.set_columns(columns.rows.result())
assert main.table.header().visualIndex(1) == 2 and not main.table.isColumnHidden(0) and main.settings["header"]
columns.reject()
buttons = ui.ToolbarDialog(main)
buttons.rows.list.item(0).setCheckState(Qt.Unchecked)
main.set_toolbar(buttons.rows.result())
assert main.toolbar.widgetForAction(main.acts["add"]) is None and main.toolbar.widgetForAction(main.acts["stop"])
buttons.reject()
main.set_toolbar([(n, True) for n in ui.TOOLBAR])
main.show_basket(True)
shot(main.basket, "basket")
main.show_basket(False)
assert not main.basket.isVisible() and not main.settings["mini"]
kept = os.path.join(box, "movable.txt")
open(kept, "w").write("x")
moving = main.downloads.add("http://127.0.0.1:9/movable.txt", "file", True)
moving.update(status="Done", path=kept, name="movable.txt")
main.refresh()
main.table.clearSelection()
for n in range(main.table.topLevelItemCount()):
    if main.table.topLevelItem(n).data(0, ui.KEY) == moving["id"]:
        main.table.setCurrentItem(main.table.topLevelItem(n))
assert main.move_file(os.path.join(box, "moved.txt")) and moving["name"] == "moved.txt"
assert os.path.exists(os.path.join(box, "moved.txt"))
described = ui.PropertiesDialog(main, moving)
described.description.setText("my note")
described.apply()
assert moving["description"] == "my note"
main.downloads.remove(moving["id"])
waiting = [main.downloads.add(f"http://127.0.0.1:9/q{n}.zip", "file", True) for n in range(2)]
order = ui.SchedulerDialog(main, manager.MAIN)
ids = [order.files.item(n).data(ui.KEY) for n in range(order.files.count())]
order.files.setCurrentRow(ids.index(waiting[1]["id"]))
order.move_file(-1)
now = [order.files.item(n).data(ui.KEY) for n in range(order.files.count())]
assert now.index(waiting[1]["id"]) == ids.index(waiting[1]["id"]) - 1
order.reject()
for item in waiting:
    main.downloads.remove(item["id"])
options = ui.OptionsDialog(main, "Connection")
options.show()
shot(options, "options-connection")
options.reject()
main.show()
shot(main, "ui-classic")
# right-to-left
main.settings["language"] = "ar"
main.save_settings()
application.setLayoutDirection(Qt.RightToLeft)
arabic = ui.MainWindow(core)
assert lang.current[0] == "ar" and arabic.windowTitle() == "SI Downloader"
arabic.resize(1000, 520)
arabic.show()
shot(arabic, "rtl-window")
web.shutdown()
print("windows ok")
