"""The main window (Qt, so that screen readers such as Narrator and NVDA can read it)."""
import datetime, hashlib, json, os, platform, re, shutil, subprocess, sys, threading, time, urllib.parse
import urllib.request, webbrowser, zipfile
from PySide6.QtCore import QByteArray, Qt, QSize, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QKeySequence, QPalette
from PySide6.QtWidgets import (
    QTabWidget, QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QGridLayout, QHeaderView,
    QHBoxLayout, QInputDialog, QPlainTextEdit, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMenu, QMessageBox,
    QPushButton, QSplitter, QSystemTrayIcon, QToolBar, QToolButton,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, QSizePolicy)
import engine, extras, icons, look, manager, paths, progress, schedule, tray, updates, vault
import lang as languages
from lang import tr
from progress import hidden, size_text

COLUMNS = [("name", "File name", 280), ("q", "Q", 34), ("size", "Size", 85), ("status", "Status", 110),
           ("eta", "Time left", 80), ("rate", "Transfer rate", 100), ("added", "Last try date", 100),
           ("description", "Description", 150)]
TOOLBAR = ["add", "resume", "stop", "stop_all", "delete", "clean", "options", "scheduler", "start_queue",
           "stop_queue", "add_torrent", "vault"]
SIDE_ORDER = ["Compressed", "Documents", "Music", "Programs", "Video", "Torrents", "Other"]
AFTER_NAMES = {"nothing": "Nothing", "shutdown": "Shut down", "sleep": "Sleep", "hibernate": "Hibernate",
               "exit": "Exit"}
THEMES = ["Same as Windows", "Light", "Dark"]
SHORTCUTS = [("Ctrl+N / Ctrl+V", "Add URL"), ("Enter", "Open / Progress"), ("Ctrl+R", "Resume"), ("Ctrl+S", "Stop"),
             ("Delete", "Delete"), ("Ctrl+A", "Select all"), ("Ctrl+Up / Ctrl+Down", "Move up / Move down"),
             ("Shift+F10", "Right-click menu"), ("Ctrl+F", "Search"), ("Alt+Enter", "Properties"),
             ("Ctrl+O", "Open folder"), ("Ctrl+P", "Options"), ("Ctrl+T", "Scheduler"),
             ("Tab / Shift+Tab", "Move between parts"), ("Esc", "Close a window"), ("Ctrl+Q", "Quit")]
SIDE_ICONS = {"All downloads": "folder", "Video": "video", "Music": "music", "Programs": "program",
              "Compressed": "zip", "Documents": "document", "Torrents": "torrent", "Other": "folder",
              "Unfinished": "stop_queue", "Finished": "done"}
RELEASES = "https://api.github.com/repos/shafayetinfo6146/Si-downloader-pc/releases/latest"
LINKS = ("http://", "https://", "ftp://", "ftps://", "magnet:?")
KEY, PERCENT = Qt.UserRole, Qt.UserRole + 1


def status_text(item):
    if item["status"] == "Downloading":
        return item["progress"]
    if item["status"] == "Failed":
        return tr("Failed") + ": " + item["note"]
    if item["status"] == "Duplicate":
        return tr("Already downloaded")
    if item["status"] == "Done":
        return (tr("Complete") + " " + item["note"]).strip()
    return tr(item["status"])


def open_path(path):
    """Opens a file or folder with whatever the system uses for it."""
    if hasattr(os, "startfile"):
        os.startfile(path)
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", path])


def newer_build(answer, mine):
    """The build number in GitHub's answer when it is newer than this program, else 0."""
    found = re.fullmatch(r"build-(\d+)", str(answer.get("tag_name", "")))
    number = int(found.group(1)) if found else 0
    return number if number > mine else 0


def expand(text):
    """Addresses from pasted text; file[1-3].zip stands for file1.zip, file2.zip, file3.zip."""
    found = []
    for line in text.split():
        if not line.lower().startswith(LINKS):
            continue
        span = re.search(r"\[(\d+)-(\d+)\]", line)
        if span:
            first, last = span.group(1), span.group(2)
            width = len(first) if first.startswith("0") else 0
            for n in range(int(first), min(int(last), int(first) + 499) + 1):
                found.append(line[:span.start()] + str(n).zfill(width) + line[span.end():])
        else:
            found.append(line)
    return list(dict.fromkeys(found))[:500]


def keep_unfinished(downloads, old):
    """What was half done in the old default folder is finished there."""
    for item in downloads.items:
        if item.get("folder") or item["status"] == "Done":
            continue
        spots = [old] + [os.path.join(old, label) for label in manager.CATEGORIES]
        if item["kind"] == "torrent":
            if os.path.isdir(old):
                item["folder"] = old
        elif item["name"]:
            for spot in spots:
                if any(os.path.exists(os.path.join(spot, item["name"] + end)) for end in (".sistate", ".part")):
                    item["folder"] = spot
                    break
    downloads.save()


def sha256_of(path):
    value = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def delete_download(folder, item):
    """A download's file and its half-finished pieces. Never anything outside what it made."""
    name, path = item["name"], item["path"]
    targets = [path] if path else []
    if name and os.path.basename(name) == name and name not in (".", ".."):
        for base in [folder] + [os.path.join(folder, label) for label in manager.CATEGORIES]:
            start = os.path.join(base, name)
            targets += [start + end for end in (".sipart", ".sistate", ".part", ".ytdl")]
    # directly in Downloads there are the person's own folders: only our Torrents folder is emptied there
    here = os.path.normcase(os.path.abspath(folder))
    homes = [os.path.join(here, os.path.normcase("Torrents"))]
    if here != os.path.normcase(os.path.abspath(paths.DOWNLOADS)):
        homes.append(here)
    for target in targets:
        try:
            if os.path.isfile(target):
                os.remove(target)
            elif item["kind"] == "torrent" and os.path.isdir(target) \
                    and os.path.normcase(os.path.dirname(os.path.abspath(target))) in homes \
                    and os.path.basename(target) not in (*manager.CATEGORIES, "Torrents"):
                shutil.rmtree(target)
        except OSError:
            pass


def palette(dark):
    window, base, text, button = ("#1e1e2e", "#27273a", "#eeeeee", "#2f2f45") if dark else \
        ("#f0f0f0", "#ffffff", "#111111", "#f0f0f0")
    p = QPalette()
    for role, colour in [(QPalette.Window, window), (QPalette.Base, base), (QPalette.AlternateBase, window),
                         (QPalette.Button, button), (QPalette.Text, text), (QPalette.WindowText, text),
                         (QPalette.ButtonText, text), (QPalette.ToolTipBase, base), (QPalette.ToolTipText, text),
                         (QPalette.Highlight, "#2f6fd0"), (QPalette.HighlightedText, "#ffffff"),
                         (QPalette.Link, "#2f6fd0"), (QPalette.PlaceholderText, "#888899")]:
        p.setColor(role, QColor(colour))
    for role in (QPalette.Text, QPalette.WindowText, QPalette.ButtonText):
        p.setColor(QPalette.Disabled, role, QColor("#77778a"))
    return p


class Row(QTreeWidgetItem):
    """Sorts by the real number or date, not by the text shown."""

    def __lt__(self, other):
        column = self.treeWidget().sortColumn()
        mine, theirs = self.data(column, Qt.UserRole + 2), other.data(column, Qt.UserRole + 2)
        if mine is None or theirs is None:
            return self.text(column).lower() < other.text(column).lower()
        return mine < theirs


class Dialog(QDialog):
    """A dialog that is built in code, remembered while open and freed when closed."""

    def __init__(self, main, title):
        super().__init__(main)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle(title)
        main.open_dialogs.add(self)
        self.finished.connect(lambda _=0: main.open_dialogs.discard(self))

    def buttons(self, *pairs):
        box = QDialogButtonBox()
        made = []
        for text, action, role in pairs:
            button = box.addButton(text, role)
            button.setAutoDefault(False)
            button.clicked.connect(lambda _=False, action=action: action())
            made.append(button)
        if made:
            made[0].setDefault(True)
        return box


class AddDialog(Dialog):
    def __init__(self, main, address=""):
        super().__init__(main, tr("Enter new address to download"))
        self.main, core, settings = main, main.core, main.settings
        form = QFormLayout(self)
        self.link = QLineEdit(address)
        self.link.setMinimumWidth(460)
        form.addRow(tr("Address"), self.link)
        self.quality = QComboBox()
        self.quality.addItems(core.QUALITY)
        self.quality.setCurrentText(settings["quality"])
        form.addRow(tr("Video quality"), self.quality)
        self.audio = QComboBox()
        self.audio.addItems(core.LANGS)
        form.addRow(tr("Audio language"), self.audio)
        self.playlist = QCheckBox(tr("Whole playlist"))
        form.addRow("", self.playlist)
        self.part = QLineEdit()
        self.part.setPlaceholderText("1:00-2:30")
        form.addRow(tr("Only this part of the video"), self.part)
        self.queue = QComboBox()
        for q in settings["queues"]:
            self.queue.addItem(tr(q["name"]), q["name"])
        self.queue.setCurrentIndex(max(self.queue.findData(main.current_queue()), 0))
        form.addRow(tr("Queue"), self.queue)
        torrent = QPushButton(tr("Open .torrent"))
        torrent.setAutoDefault(False)
        torrent.clicked.connect(lambda _=False: self.browse())
        form.addRow("", torrent)
        form.addRow(self.buttons((tr("Download now"), lambda: self.add(False), QDialogButtonBox.AcceptRole),
                                 (tr("Download later"), lambda: self.add(True), QDialogButtonBox.ActionRole),
                                 (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))
        self.link.setFocus()

    def browse(self):
        chosen = QFileDialog.getOpenFileName(self, "", "", "Torrent (*.torrent)")[0]
        if chosen:
            self.link.setText(chosen)

    def add(self, later):
        core, downloads = self.main.core, self.main.downloads
        url, queue = self.link.text().strip(), self.queue.currentData()
        if core.torrent.is_torrent(url):
            item = downloads.add(url, "torrent", later, queue=queue)
        elif not url.lower().startswith(LINKS):
            QMessageBox.warning(self, "SI Downloader", tr("The address must start with http://, https:// or ftp://"))
            return None
        elif core.is_file(url):
            item = downloads.add(url, "file", later, queue=queue)
        else:
            part = self.part.text().strip()
            try:
                extras.section(part)
            except ValueError:
                QMessageBox.warning(self, "SI Downloader", tr("Write the part like 1:00-2:30"))
                return None
            item = downloads.add(url, "video", later, quality=self.quality.currentText(), section=part,
                                 playlist=self.playlist.isChecked(), lang=self.audio.currentText(), queue=queue)
        self.accept()
        if not later:
            self.main.popup_progress(item)
        self.main.refresh()
        return item


class ManyDialog(Dialog):
    """Many links at once."""

    def __init__(self, main):
        super().__init__(main, tr("Add many links"))
        self.main = main
        layout = QVBoxLayout(self)
        label = QLabel(tr("One link per line. file[1-20].zip adds 20 numbered files."))
        self.text = QPlainTextEdit(QApplication.clipboard().text())
        self.text.setMinimumSize(520, 260)
        self.text.setTabChangesFocus(True)
        label.setBuddy(self.text)
        layout.addWidget(label)
        layout.addWidget(self.text)
        layout.addWidget(self.buttons((tr("Download now"), lambda: self.add(False), QDialogButtonBox.AcceptRole),
                                      (tr("Download later"), lambda: self.add(True), QDialogButtonBox.ActionRole),
                                      (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))

    def add(self, later):
        core, downloads = self.main.core, self.main.downloads
        links = expand(self.text.toPlainText())
        for url in links:
            kind = "torrent" if core.torrent.is_torrent(url) else "file" if core.is_file(url) else "video"
            # "now" still goes through the queue, so 500 links do not start 500 downloads at once
            downloads.add(url, kind, True, quality=self.main.settings["quality"], queue=self.main.current_queue())
        if links and not later:
            downloads.start_queue(self.main.current_queue())
        self.accept()
        self.main.refresh()
        return len(links)


class OptionsDialog(Dialog):
    TABS = ["General", "Save to", "Downloads", "Connection", "Proxy", "Torrent", "Sounds"]

    def __init__(self, main, tab="General"):
        super().__init__(main, tr("Options"))
        self.main, settings = main, main.settings
        layout = QVBoxLayout(self)
        self.book = QTabWidget()
        layout.addWidget(self.book)
        forms = {}
        for name in self.TABS:
            page = QWidget()
            forms[name] = QFormLayout(page)
            self.book.addTab(page, tr(name))
        self.entries, self.texts, self.checks = {}, {}, {}

        def entry(tab, key, label):
            self.entries[key] = QLineEdit(str(settings[key]))
            forms[tab].addRow(tr(label), self.entries[key])

        def check(tab, key, label, value=None):
            self.checks[key] = QCheckBox(tr(label))
            self.checks[key].setChecked(bool(settings[key] if value is None else value))
            forms[tab].addRow(self.checks[key])

        def text(tab, key, label):
            self.texts[key] = QPlainTextEdit(settings[key])
            self.texts[key].setTabChangesFocus(True)
            self.texts[key].setLineWrapMode(QPlainTextEdit.NoWrap)
            self.texts[key].setMaximumHeight(90)
            caption = QLabel(tr(label))
            caption.setBuddy(self.texts[key])
            forms[tab].addRow(caption)
            forms[tab].addRow(self.texts[key])

        check("General", "boot", "Start with Windows", schedule.autostart())
        check("General", "clipboard", "Offer to download copied links")
        check("General", "auto_engine", "Update the video engine every week")
        self.theme = QComboBox()
        for name in THEMES:
            self.theme.addItem(tr(name), name)
        self.theme.setCurrentIndex(self.theme.findData(settings["theme"]))
        forms["General"].addRow(tr("Theme"), self.theme)
        self.language = QComboBox()
        for code, name in languages.NAMES.items():
            self.language.addItem(name, code)
        self.language.setCurrentIndex(self.language.findData(settings["language"]))
        forms["General"].addRow(tr("Language (after restart)"), self.language)

        self.entries["folder"] = QLineEdit(settings["folder"])
        self.entries["folder"].setMinimumWidth(320)
        browse = QPushButton(tr("Browse"))
        browse.setAutoDefault(False)
        browse.clicked.connect(lambda _=False: self.browse())
        row = QHBoxLayout()
        row.addWidget(self.entries["folder"])
        row.addWidget(browse)
        caption = QLabel(tr("Save to"))
        caption.setBuddy(self.entries["folder"])
        forms["Save to"].addRow(caption, row)
        check("Save to", "type_folders", "Sort into Video, Music, ... folders")
        check("Save to", "thumbnails", "Save the video's picture too")
        entry("Save to", "watch", "Add .torrent files from this folder")

        check("Downloads", "show_progress", "Show a progress window when a download starts")
        check("Downloads", "show_complete", "Tell me when a download finishes")
        check("Downloads", "ask_before", "Ask before a download from the browser starts")
        self.quality = QComboBox()
        self.quality.addItems(main.core.QUALITY)
        self.quality.setCurrentText(settings["quality"])
        forms["Downloads"].addRow(tr("Default video quality"), self.quality)
        self.subtitles = QComboBox()
        for code in main.core.LANGS:
            self.subtitles.addItem(code or tr("None"), code)
        self.subtitles.setCurrentIndex(max(self.subtitles.findData(settings["subtitles"]), 0))
        forms["Downloads"].addRow(tr("Subtitles for videos"), self.subtitles)

        entry("Connection", "connections", "Connections per file (1-16)")
        entry("Connection", "parallel", "Queue: files at once (1-8)")
        entry("Connection", "limit", "Speed limit KB/s (0 = none)")
        check("Connection", "limit_active_only", "Limit speed only while I use the PC")
        text("Connection", "sites", "Site rules: domain | folder | KB/s")

        entry("Proxy", "proxy", "Proxy (empty = the system's)")

        entry("Torrent", "seed", "Torrent: share for minutes after finishing")
        check("Torrent", "in_order", "Torrent: download in order (to watch early)")
        text("Torrent", "feeds", "Torrent feeds (RSS): address words")

        check("Sounds", "sound_done", "A sound when a download finishes")
        check("Sounds", "sound_failed", "A sound when a download fails")

        self.book.setCurrentIndex(self.TABS.index(tab))
        layout.addWidget(self.buttons((tr("OK"), self.apply, QDialogButtonBox.AcceptRole),
                                      (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))
        self.resize(520, 400)

    def browse(self):
        chosen = QFileDialog.getExistingDirectory(self, "", self.entries["folder"].text())
        if chosen:
            self.entries["folder"].setText(chosen)

    def apply(self):
        settings = self.main.settings
        numbers = {k: self.entries[k].text().strip() for k in ("limit", "connections", "parallel", "seed")}
        if not (all(v.isdigit() for v in numbers.values()) and 1 <= int(numbers["connections"]) <= 16
                and 1 <= int(numbers["parallel"]) <= 8):
            QMessageBox.warning(self, tr("Options"), tr("Check the numbers"))
            return False
        settings.update({k: int(v) for k, v in numbers.items()})
        proxy = self.entries["proxy"].text().strip()
        if proxy and "://" not in proxy:
            proxy = "http://" + proxy
        if int(numbers["limit"]):
            settings["limit_saved"] = int(numbers["limit"])
        settings.update({k: t.toPlainText().strip() for k, t in self.texts.items()},
                        watch=self.entries["watch"].text().strip())
        settings.update(folder=self.entries["folder"].text().strip() or settings["folder"], proxy=proxy,
                        subtitles=self.subtitles.currentData(),
                        quality=self.quality.currentText(), theme=self.theme.currentData(),
                        language=self.language.currentData(),
                        **{k: c.isChecked() for k, c in self.checks.items() if k != "boot"})
        settings["queues"][0]["parallel"] = settings["parallel"]
        schedule.autostart(f'"{sys.executable}" --hidden', self.checks["boot"].isChecked())
        self.main.apply_settings()
        self.main.save_settings()
        self.main.paint()
        self.accept()
        return True


class SchedulerDialog(Dialog):
    def __init__(self, main, name):
        queue = main.queue_named(name)
        super().__init__(main, f"{tr('Scheduler')} - {tr(queue['name'])}")
        self.main, self.name = main, queue["name"]
        outer = QGridLayout(self)
        self.pick = QListWidget()
        for q in main.settings["queues"]:
            QListWidgetItem(icons.icon("start_queue"), tr(q["name"]), self.pick).setData(KEY, q["name"])
        self.pick.setAccessibleName(tr("Queue"))
        self.pick.setMaximumWidth(180)
        outer.addWidget(self.pick, 0, 0)
        book = QTabWidget()
        outer.addWidget(book, 0, 1)
        page = QWidget()
        layout = QGridLayout(page)
        book.addTab(page, tr("Schedule"))
        files = QWidget()
        inside = QVBoxLayout(files)
        self.files = QListWidget()
        self.files.setAccessibleName(tr("Files in the queue"))
        inside.addWidget(self.files)
        row = QHBoxLayout()
        for label, step in (("Move up", -1), ("Move down", 1)):
            button = QPushButton(tr(label))
            button.setAutoDefault(False)
            button.clicked.connect(lambda _=False, step=step: self.move_file(step))
            row.addWidget(button)
        row.addStretch()
        inside.addLayout(row)
        book.addTab(files, tr("Files in the queue"))
        self.on = QCheckBox(tr("Use the schedule"))
        layout.addWidget(self.on, 0, 0)
        self.entries = {}
        for row, (key, label) in enumerate([("start", "Start download at (HH:MM)"),
                                            ("stop", "Stop download at (empty = never)"),
                                            ("date", "Date for Once (YYYY-MM-DD)")], 1):
            caption, self.entries[key] = QLabel(tr(label)), QLineEdit()
            caption.setBuddy(self.entries[key])
            layout.addWidget(caption, row, 0)
            layout.addWidget(self.entries[key], row, 1)
        self.repeat = QComboBox()
        for value, label in [("daily", "Daily on:"), ("once", "Once")]:
            self.repeat.addItem(tr(label).rstrip(":："), value)
        self.repeat.setAccessibleName(tr("Scheduler"))
        days = QHBoxLayout()
        days.addWidget(self.repeat)
        self.days = []
        for day in "Mon Tue Wed Thu Fri Sat Sun".split():
            self.days.append(QCheckBox(tr(day)))
            days.addWidget(self.days[-1])
        layout.addLayout(days, 4, 0, 1, 2)
        self.after = QComboBox()
        for a in schedule.AFTER:
            self.after.addItem(tr(AFTER_NAMES[a]), a)
        self.at_once = QLineEdit()
        for row, (label, widget) in enumerate([("When the queue finishes", self.after),
                                               ("Queue: files at once (1-8)", self.at_once)], 5):
            caption = QLabel(tr(label))
            caption.setBuddy(widget)
            layout.addWidget(caption, row, 0)
            layout.addWidget(widget, row, 1)
        outer.addWidget(self.buttons((tr("Apply"), self.apply, QDialogButtonBox.AcceptRole),
                                      (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)), 1, 0, 1, 2)
        self.load(self.name)
        self.pick.currentRowChanged.connect(
            lambda n: n >= 0 and self.load(self.pick.item(n).data(KEY)))

    def load(self, name):
        queue = self.main.queue_named(name)
        self.name, s = queue["name"], queue["schedule"]
        self.setWindowTitle(f"{tr('Scheduler')} - {tr(self.name)}")
        for n in range(self.pick.count()):
            if self.pick.item(n).data(KEY) == self.name:
                self.pick.setCurrentRow(n)
        self.show_files()
        self.on.setChecked(s["on"])
        for key, entry in self.entries.items():
            entry.setText(s[key] or (datetime.date.today().isoformat() if key == "date" else ""))
        self.repeat.setCurrentIndex(self.repeat.findData(s["repeat"]))
        for n, box in enumerate(self.days):
            box.setChecked(n in s["days"])
        self.after.setCurrentIndex(self.after.findData(s["after"]))
        self.at_once.setText(str(queue["parallel"]))

    def show_files(self, chosen=None):
        self.files.clear()
        for item in self.main.downloads.items:
            if item["queued"] and manager.queue_of(item) == self.name:
                row = QListWidgetItem(item["name"] or hidden(item["url"]), self.files)
                row.setData(KEY, item["id"])
                if item["id"] == chosen:
                    self.files.setCurrentItem(row)

    def move_file(self, step):
        row = self.files.currentItem()
        if not row:
            return
        key, ids = row.data(KEY), [self.files.item(n).data(KEY) for n in range(self.files.count())]
        place = ids.index(key) + step
        if 0 <= place < len(ids):
            # past the downloads of other queues that lie between them
            every = [i["id"] for i in self.main.downloads.items]
            for _ in range(abs(every.index(ids[place]) - every.index(key))):
                self.main.downloads.move(key, step)
            self.show_files(key)
            self.main.refresh()

    def apply(self):
        number = self.at_once.text().strip()
        new = {**schedule.DEFAULT, "on": self.on.isChecked(), "repeat": self.repeat.currentData(),
               "after": self.after.currentData(), "days": [n for n, b in enumerate(self.days) if b.isChecked()],
               "fired": {}, **{k: e.text().strip() for k, e in self.entries.items()}}
        try:
            schedule.check(new)
            if not (number.isdigit() and 1 <= int(number) <= 8):
                raise ValueError("files at once")
        except ValueError:
            QMessageBox.warning(self, tr("Scheduler"), tr("Check the times, the date and the days"))
            return False
        queue = self.main.queue_named(self.name)
        queue["schedule"], queue["parallel"] = new, int(number)
        if queue["name"] == manager.MAIN:
            self.main.settings["parallel"] = int(number)
        self.main.apply_settings()
        self.main.save_settings()
        self.accept()
        return True


class PropertiesDialog(Dialog):
    """Facts about one download. The address can be replaced when the old link has expired."""

    def __init__(self, main, item):
        super().__init__(main, tr("Properties"))
        self.main, self.key, self.rename = main, item["id"], None
        form = QFormLayout(self)
        for label, value in [("File name", item["name"]), ("Status", status_text(item)),
                             ("Size", size_text(item["size"])), ("Save to", item["path"]), ("Added", item["added"])]:
            field = QLineEdit(str(value))
            field.setReadOnly(True)
            if label == "File name" and item["status"] == "Done" and os.path.isfile(item["path"] or ""):
                field.setReadOnly(False)
                self.rename = field
            field.setMinimumWidth(440)
            form.addRow(tr(label), field)
        if item["path"] and os.path.isfile(item["path"]):
            self.checksum = QLineEdit()
            self.checksum.setReadOnly(True)
            compute = QPushButton(tr("Calculate"))
            compute.setAutoDefault(False)
            compute.clicked.connect(lambda _=False, path=item["path"]: main.in_background(
                lambda: sha256_of(path), self.show_checksum))
            row = QHBoxLayout()
            row.addWidget(self.checksum)
            row.addWidget(compute)
            caption = QLabel("SHA-256")
            caption.setBuddy(self.checksum)
            form.addRow(caption, row)
        self.address = QLineEdit(item["url"])
        self.address.setReadOnly(item["run"] is not None or item["status"] == "Done")
        form.addRow(tr("Address"), self.address)
        self.description = QLineEdit(item.get("description", ""))
        form.addRow(tr("Description"), self.description)
        self.mirrors = QLineEdit(" ".join(item.get("mirrors", [])))
        self.mirrors.setReadOnly(self.address.isReadOnly())
        if item["kind"] == "file":
            form.addRow(tr("Backup addresses (space between them)"), self.mirrors)
        form.addRow(self.buttons((tr("OK"), self.apply, QDialogButtonBox.AcceptRole),
                                 (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))

    def show_checksum(self, value):
        try:
            self.checksum.setText(value)
        except RuntimeError:  # the window was closed meanwhile
            pass

    def apply(self):
        item, url = self.main.downloads.get(self.key), self.address.text().strip()
        if item and self.description.text().strip() != item.get("description", ""):
            item["description"] = self.description.text().strip()
            self.main.downloads.save()
            self.main.refresh()
        new = self.rename.text().strip() if self.rename else ""
        if item and new and new != item["name"]:
            old, path = item["path"], os.path.join(os.path.dirname(item["path"]), engine.safe_name(new))
            try:
                if os.path.exists(path):
                    raise OSError(tr("A file with this name is already there"))
                os.rename(old, path)
            except OSError as e:
                QMessageBox.warning(self, tr("Properties"), str(e))
                return
            item.update(path=path, name=os.path.basename(path))
            self.main.core.moved(old, path)  # it still counts as downloaded
            self.main.downloads.save()
            self.main.refresh()
        if item and not item["run"] and item["kind"] == "file":
            item["mirrors"] = [u for u in self.mirrors.text().split() if u.lower().startswith(LINKS[:4])]
            self.main.downloads.save()
        if item and not item["run"] and url != item["url"] and url.lower().startswith(LINKS):
            folder = item.get("folder") or self.main.settings["folder"]
            if item["name"]:  # keep what has arrived already
                extras.renew([folder, self.main.core.sorted_folder(folder, item["name"])],
                             item["name"], item["url"], url)
            item["url"] = url
            self.main.downloads.save()
            self.main.refresh()
        self.accept()


def fixed_line(text):
    """A long path or address: one line that can be read through and copied."""
    line = QLineEdit(text)
    line.setReadOnly(True)
    line.setCursorPosition(0)
    return line


class InfoDialog(Dialog):
    """What IDM asks before a download from the browser: where to, now or later."""

    def __init__(self, main, url, kind, cookies, extra):
        super().__init__(main, tr("Download File Info") + " - SI Downloader")
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)  # the person is looking at the browser
        self.setWindowIcon(icons.icon("add"))
        self.main, self.url, self.kind, self.cookies, self.extra = main, url, kind, cookies, extra
        form = QFormLayout(self)
        address = fixed_line(hidden(url))
        address.setMinimumWidth(440)
        form.addRow(tr("Address"), address)
        given = extra.get("filename", "")
        if kind == "file":
            given = given or urllib.parse.unquote(urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1])
        self.name = QLineEdit(engine.safe_name(given) if given else "")
        self.name.setPlaceholderText(extra.get("name", "") or tr("The video's own title"))
        self.suggested = self.name.text()
        sample = {"kind": kind, "name": self.suggested, "url": url, "quality": extra.get("quality", "")}
        self.category = QComboBox()
        for label in (*manager.CATEGORIES, "Other"):
            self.category.addItem(tr(label), label)
        self.category.setCurrentIndex(self.category.findData(
            manager.category(sample) if manager.category(sample) in manager.CATEGORIES else "Other"))
        form.addRow(tr("Category"), self.category)
        row = QHBoxLayout()
        self.folder = QLineEdit(self.usual_folder())
        browse = QPushButton("...")
        browse.setAccessibleName(tr("Browse"))
        browse.setAutoDefault(False)
        browse.clicked.connect(self.browse)
        row.addWidget(self.folder)
        row.addWidget(browse)
        form.addRow(tr("Save in"), row)
        self.remember = QCheckBox(tr("Remember this folder for this category"))
        form.addRow("", self.remember)
        self.chosen = self.category.currentData() in main.settings["category_folders"]
        self.folder.textEdited.connect(lambda _: setattr(self, "chosen", True))
        self.category.currentIndexChanged.connect(self.category_changed)
        form.addRow(tr("File name"), self.name)
        self.description = QLineEdit()
        form.addRow(tr("Description"), self.description)
        facts = [size_text(extra.get("size", 0))]
        if kind == "video":
            quality = extra.get("quality", "")
            facts.append(tr("Video quality") + ": " + (quality + "p" if quality.isdigit() else quality))
        form.addRow("", QLabel("   ".join(f for f in facts if f)))
        self.ask = QCheckBox(tr("Don't ask again"))
        form.addRow("", self.ask)
        form.addRow(self.buttons((tr("Start download"), lambda: self.go(False), QDialogButtonBox.ActionRole),
                                 (tr("Download later"), lambda: self.go(True), QDialogButtonBox.ActionRole),
                                 (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))

    def usual_folder(self):
        base = extras.site_rule(self.main.settings["sites"], self.url)[0] or self.main.settings["folder"]
        label = self.category.currentData()
        if label in self.main.settings["category_folders"]:
            return self.main.settings["category_folders"][label]
        if self.main.settings["type_folders"] and base == self.main.settings["folder"] and label != "Other":
            return os.path.join(base, label)
        return base

    def category_changed(self):
        self.folder.setText(self.usual_folder())
        self.chosen = self.main.settings["type_folders"]

    def browse(self):
        chosen = QFileDialog.getExistingDirectory(self, "", self.folder.text())
        if chosen:
            self.folder.setText(chosen)
            self.chosen = True

    def go(self, later):
        extra = dict(self.extra)
        extra.pop("size", None)
        folder = self.folder.text().strip()
        if self.chosen and folder:
            extra["folder"] = folder
        name = self.name.text().strip()
        if name and name != self.suggested:
            extra["filename"] = engine.safe_name(name)
        if self.ask.isChecked():
            self.main.settings["ask_before"] = False
            self.main.save_settings()
        if self.remember.isChecked() and folder:
            self.main.settings["category_folders"][self.category.currentData()] = folder
            self.main.save_settings()
        if self.description.text().strip():
            extra["description"] = self.description.text().strip()
        item = self.main.downloads.add(self.url, self.kind, later, cookies=self.cookies, **extra)
        if not later:
            self.main.popup_progress(item)
        self.accept()
        return item


class CompleteDialog(Dialog):
    def __init__(self, main, item):
        there = item["status"] == "Duplicate"  # nothing new: show what is on the computer
        title = tr("Already downloaded") if there else tr("Download finished")
        super().__init__(main, title + " - SI Downloader")
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        layout = QVBoxLayout(self)
        path = item.get("existing", "") if there else item["path"]
        size = item["size"] or 0
        texts = [title, f"{size_text(size)}  ({size} bytes)" if size else "", tr("Address")]
        for text in texts[:2]:
            layout.addWidget(QLabel(text))
        layout.addWidget(QLabel(texts[2]))
        layout.addWidget(fixed_line(hidden(item["url"])))
        layout.addWidget(QLabel(tr("The file is saved as")))
        layout.addWidget(fixed_line(path))

        def act(target):
            if target and os.path.exists(target):
                open_path(target)
            self.accept()

        def open_with():
            if os.path.exists(path):
                subprocess.Popen(["rundll32.exe", "shell32.dll,OpenAs_RunDLL", os.path.normpath(path)])
            self.accept()

        choices = [(tr("Open"), lambda: act(path), QDialogButtonBox.AcceptRole)]
        if sys.platform == "win32":
            choices.append((tr("Open with..."), open_with, QDialogButtonBox.ActionRole))
        choices += [(tr("Open folder"), lambda: act(os.path.dirname(path) or main.settings["folder"]),
                     QDialogButtonBox.ActionRole),
                    (tr("Close"), self.reject, QDialogButtonBox.RejectRole)]
        layout.addWidget(self.buttons(*choices))
        if not there:
            again = QCheckBox(tr("Don't show this dialog again"))

            def never(on):
                main.settings["show_complete"] = not on
                main.save_settings()

            again.toggled.connect(never)
            layout.addWidget(again)
        self.setMinimumWidth(480)


class ColumnsDialog(Dialog):
    def __init__(self, main):
        super().__init__(main, tr("Columns"))
        header = main.table.header()
        order = sorted(range(len(COLUMNS)), key=header.visualIndex)
        self.rows = look.Arrange([(COLUMNS[n][0], tr(COLUMNS[n][1]), not main.table.isColumnHidden(n))
                                  for n in order])
        layout = QVBoxLayout(self)
        layout.addWidget(self.rows)
        layout.addWidget(self.buttons(
            (tr("OK"), lambda: (main.set_columns(self.rows.result()), self.accept()), QDialogButtonBox.AcceptRole),
            (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))


class ToolbarDialog(Dialog):
    def __init__(self, main):
        super().__init__(main, tr("Customize toolbar..."))
        chosen = main.settings["toolbar"] or TOOLBAR
        order = [n for n in chosen if n in TOOLBAR] + [n for n in TOOLBAR if n not in chosen]
        self.rows = look.Arrange([(n, main.acts[n].text(), n in chosen) for n in order])
        layout = QVBoxLayout(self)
        layout.addWidget(self.rows)
        layout.addWidget(self.buttons(
            (tr("OK"), lambda: (main.set_toolbar(self.rows.result()), self.accept()), QDialogButtonBox.AcceptRole),
            (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))
        self.resize(360, 420)


class ChooseDialog(Dialog):
    """Which files of a torrent to fetch. The download waits until this is answered."""

    def __init__(self, main, names, answer, ready, button="Download"):
        super().__init__(main, tr("Choose files"))
        layout = QVBoxLayout(self)
        self.list = QListWidget()
        self.list.setAccessibleName(tr("Choose files"))
        for name in names:
            row = QListWidgetItem(name, self.list)
            row.setFlags(row.flags() | Qt.ItemIsUserCheckable)
            row.setCheckState(Qt.Checked)
        layout.addWidget(self.list)
        self.resize(560, 400)
        replied, first = [], set()

        def mark():
            n = self.list.currentRow()
            if n >= 0:
                first.symmetric_difference_update({n})
                font = self.list.item(n).font()
                font.setBold(n in first)
                self.list.item(n).setFont(font)
        if button == "Download":
            early = QPushButton(tr("Download this one first"))
            early.setAutoDefault(False)
            early.clicked.connect(lambda _=False: mark())
            layout.addWidget(early)
        self.mark = mark

        def reply(accepted):
            if not replied:
                replied.append(True)
                answer.append([n for n in range(self.list.count())
                               if self.list.item(n).checkState() == Qt.Checked] if accepted else None)
                if accepted and first:
                    answer.append(sorted(first))
                ready.set()

        self.accepted.connect(lambda: reply(True))
        self.rejected.connect(lambda: reply(False))
        layout.addWidget(self.buttons((tr(button), self.accept, QDialogButtonBox.AcceptRole),
                                      (tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))


class VaultDialog(Dialog):
    def __init__(self, main, password):
        super().__init__(main, tr("Vault"))
        self.main, self.password = main, password
        layout = QVBoxLayout(self)
        self.list = QListWidget()
        self.list.setAccessibleName(tr("Vault"))
        self.list.setSelectionMode(QListWidget.ExtendedSelection)
        for path in vault.files():
            try:
                QListWidgetItem(vault.name_of(path, password), self.list).setData(KEY, path)
            except Exception:
                pass
        layout.addWidget(self.list)
        layout.addWidget(self.buttons(
            (tr("Move back to downloads"), self.take_out, QDialogButtonBox.ActionRole),
            (tr("Close"), self.reject, QDialogButtonBox.RejectRole)))
        self.resize(520, 320)

    def take_out(self):
        for row in self.list.selectedItems():
            path = row.data(KEY)
            self.list.takeItem(self.list.row(row))
            self.main.in_background(lambda path=path: vault.restore(path, self.password, self.main.settings["folder"]),
                                    lambda out, path=path: self.main.restored(path, out))


class Countdown(Dialog):
    """Thirty seconds to change your mind before the PC goes off."""

    def __init__(self, main, action):
        super().__init__(main, tr("Queue finished"))
        self.main, self.action, self.left = main, action, 30
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        layout = QVBoxLayout(self)
        self.text = QLabel()
        layout.addWidget(self.text)
        layout.addWidget(self.buttons((tr("Cancel"), self.reject, QDialogButtonBox.RejectRole)))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.count)
        self.finished.connect(lambda _=0: self.timer.stop())
        self.timer.start(1000)
        self.count()

    def count(self):
        if self.main.downloads.busy():  # something new started: leave the PC on
            self.reject()
        elif self.left > 0:
            self.text.setText(tr("{action} in {n} seconds").format(action=tr(AFTER_NAMES[self.action]), n=self.left))
            self.left -= 1
        else:
            self.accept()
            if self.action == "exit":
                self.main.quit_app()
            else:
                schedule.power(self.action)


class MainWindow(QMainWindow):
    def __init__(self, core):
        super().__init__()
        self.core, self.data = core, os.path.dirname(core.HISTORY)
        self.open_dialogs, self.windows, self.before = set(), {}, {}
        self.tray, self.quitting, self.awake, self.dark, self.ticks = None, False, False, None, 0
        self.basket, self.header_changed = None, False
        self.load_settings()
        self.downloads = manager.Manager(os.path.join(self.data, "list.json"), self.start_download,
                                         core.cancelled.add)
        self.before = {i["id"]: (i["status"], i["queued"]) for i in self.downloads.items}
        if self.moved_from_old:
            keep_unfinished(self.downloads, paths.OLD_DOWNLOADS)
            self.save_settings()
        self.apply_settings()
        self.setWindowTitle("SI Downloader")
        self.setWindowIcon(icons.icon("add"))
        self.setAcceptDrops(True)
        self.build_actions()
        self.build_body()
        self.build_menus()
        self.apply_view()
        self.paint()
        if self.settings["mini"]:
            self.show_basket(True)
        screen = QApplication.primaryScreen().availableGeometry()
        self.resize(max(860, min(1180, screen.width() - 20)), min(620, screen.height() - 40))
        self.refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.renewing, self.offered = None, ""
        QApplication.clipboard().dataChanged.connect(self.clipboard_changed)

    def clipboard_changed(self):
        if not self.settings["clipboard"] or QApplication.clipboard().ownsClipboard():
            return
        link = extras.clipboard_link(QApplication.clipboard().text(), self.core.is_file,
                                     self.core.torrent.is_torrent)
        if link and link != self.offered:
            self.offered = link
            dialog = AddDialog(self, link)
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()

    def watch_sources(self):
        """New torrents from the watched folder and from the feeds."""
        for path in extras.watched_torrents(self.settings["watch"], os.path.join(self.data, "torrents")):
            self.downloads.add(path, "torrent", silent=True)
        if not self.settings["feeds"] or time.time() < self.feeds_at:
            return
        self.feeds_at = time.time() + 1800
        feeds, store = self.settings["feeds"], os.path.join(self.data, "feeds.json")

        def read(url):
            with engine._open(url) as r:
                return r.read(5_000_000)

        def done(links):
            for link in links if isinstance(links, list) else []:
                if not any(i["url"] == link for i in self.downloads.items):
                    self.downloads.add(link, "torrent", silent=True)
        self.in_background(lambda: extras.new_from_feeds(feeds, store, read), done)

    def new_link(self):
        """For an expired address: the next matching file from the browser replaces it."""
        item = next((self.downloads.get(k) for k in self.selected()), None)
        if not item or item["kind"] != "file" or item["run"] or item["status"] == "Done":
            return False
        self.renewing = (item["id"], time.time() + 600)
        page = item.get("page") or item.get("referer")
        if page and page.startswith(("http://", "https://")):
            webbrowser.open(page)
        box = QMessageBox(QMessageBox.Information, "SI Downloader",
                          tr("Now start the same file again in the browser"), QMessageBox.Ok, self)
        box.setAttribute(Qt.WA_DeleteOnClose)
        box.show()
        return True

    def renewed(self, url, referer, name, cookie):
        key, until = self.renewing or ("", 0)
        item = self.downloads.get(key)
        if not item or item["run"] or time.time() > until:
            return False

        def base(u):
            return urllib.parse.unquote(urllib.parse.urlsplit(u).path.rsplit("/", 1)[-1])
        new = engine.safe_name(name or base(url))
        if new.lower() not in {(item["name"] or "").lower(), engine.safe_name(base(item["url"])).lower()}:
            return False
        folder = item.get("folder") or extras.site_rule(self.settings["sites"], item["url"])[0] \
            or self.settings["folder"]
        if item["name"]:
            extras.renew([folder, self.core.sorted_folder(folder, item["name"])], item["name"], item["url"], url)
        self.renewing = None
        item.update(url=url, referer=referer)
        if cookie:
            self.downloads.cookies[item["id"]] = cookie
        self.downloads.start(item["id"])
        self.popup_progress(item)
        return True

    def statistics(self):
        months = extras.totals(os.path.join(self.data, "stats.json"))
        lines = []
        for month in sorted(months, reverse=True)[:12]:
            rows = months[month]
            lines.append(f"{month}: {sum(r[0] for r in rows.values())} - "
                         f"{size_text(sum(r[1] for r in rows.values()))}")
            lines += [f"    {tr(name)}: {n} - {size_text(size)}" for name, (n, size) in sorted(rows.items())]
        text = "\n".join(lines) or tr("Nothing finished yet")
        box = QMessageBox(QMessageBox.NoIcon, tr("Statistics"), text, QMessageBox.Ok, self)
        box.setAttribute(Qt.WA_DeleteOnClose)
        box.show()
        return text

    # ---- settings

    def load_settings(self):
        self.settings_file = os.path.join(self.data, "settings.json")
        settings = {"theme": "", "dark": False, "limit": 0, "parallel": 1, "folder": self.core.folder,
                    "connections": 8, "limit_active_only": False, "language": languages.system(), "hidden": [], "seed": 0,
                    "quality": "1080", "show_progress": True, "show_complete": True, "ask_before": True, "queues": [],
                    "subtitles": "", "proxy": "", "type_folders": True, "auto_engine": True,
                    "clipboard": False, "in_order": False, "thumbnails": False, "watch": "", "sites": "", "feeds": "",
                    "toolbar": [], "big_icons": True, "header": "", "mini": False, "mini_at": [], "look": 0,
                    "sound_done": False, "sound_failed": False, "category_folders": {}, "limit_saved": 100}
        try:
            with open(self.settings_file, encoding="utf-8") as f:
                settings.update(json.load(f))
        except (OSError, ValueError, TypeError):
            pass
        if settings["theme"] not in THEMES:  # before 2.2 there was only a dark mode tick
            settings["theme"] = "Dark" if settings["dark"] else "Same as Windows"
        if settings["look"] < 2:  # the classic look is light; dark stays one click away
            settings["look"] = 2
            if settings["theme"] == "Same as Windows":
                settings["theme"] = "Light"
        old = settings.pop("schedule", {})  # versions before 2.1 had one queue
        if not settings["queues"]:
            settings["queues"] = [{"name": manager.MAIN, "parallel": settings["parallel"], "schedule": old}]
        for q in settings["queues"]:
            q["schedule"] = {**schedule.DEFAULT, **q.get("schedule", {})}
        if paths.PORTABLE and not os.path.isdir(os.path.dirname(settings["folder"])):
            settings["folder"] = self.core.folder  # the drive letter changed
        self.moved_from_old = not paths.PORTABLE and os.path.normcase(os.path.abspath(settings["folder"])) \
            == os.path.normcase(paths.OLD_DOWNLOADS)
        if self.moved_from_old:
            settings["folder"] = self.core.folder
        languages.current[0] = settings["language"]
        self.settings = settings

    def save_settings(self):
        os.makedirs(self.data, exist_ok=True)
        with open(self.settings_file, "w", encoding="utf-8") as f:
            json.dump(self.settings, f)

    def apply_settings(self):
        s = self.settings
        self.core.folder, self.core.speed[0] = s["folder"], int(s["limit"]) * 1024
        engine.PARTS = int(s["connections"])
        self.core.seeding[0] = int(s["seed"])
        self.core.subtitles[0], self.core.by_type[0] = s["subtitles"], bool(s["type_folders"])
        engine.PROXY[0] = s["proxy"]
        if s["type_folders"]:
            self.core.make_folders(s["folder"])
        self.core.torrent.IN_ORDER[0] = bool(s["in_order"])
        self.core.thumbnails[0] = bool(s["thumbnails"])
        self.feeds_at = 0  # look at the feeds again soon
        if hasattr(self, "downloads"):
            self.downloads.queues = {q["name"]: int(q["parallel"]) for q in s["queues"]}

    def queue_named(self, name):
        return next((q for q in self.settings["queues"] if q["name"] == name), self.settings["queues"][0])

    def start_download(self, key, item, cookies):
        rule_folder, rule_limit = extras.site_rule(self.settings["sites"], item["url"])
        for folder in (item.get("folder"), rule_folder, self.settings["folder"], paths.DOWNLOADS):
            if not folder:
                continue
            try:  # an unplugged drive or a mistyped path falls back to the next
                os.makedirs(folder, exist_ok=True)
                break
            except OSError:
                pass
        self.core.limits[item["id"]] = (item.get("limit") or rule_limit) * 1024
        if item["kind"] == "torrent":
            work, args = self.core.torrent_worker, (key, item["url"], folder,
                                                    not (item["queued"] or item.get("silent")))
        elif item["kind"] == "file":
            work, args = self.core.file_worker, (key, item["url"], item["referer"], folder, None,
                                                 item.get("filename", ""), item.get("page", ""),
                                                 cookies if isinstance(cookies, str) else "",
                                                 tuple(item.get("mirrors", ())))
        else:
            work, args = self.core.worker, (key, item["url"], item["quality"], item["playlist"],
                                            folder, item["lang"], cookies, None, item.get("filename", ""),
                                            item["referer"], extras.section(item.get("section")))
        threading.Thread(target=work, args=args, daemon=True).start()

    # ---- building the window

    def action(self, text, slot, icon=None, keys=()):
        action = QAction(tr(text), self)
        if icon:
            action.setIcon(icons.icon(icon))
        if keys:
            action.setShortcuts([QKeySequence(k) for k in keys])
        action.triggered.connect(lambda _=False: slot())
        self.addAction(action)
        return action

    def build_actions(self):
        a = self.action
        self.acts = {
            "add": a("Add URL", self.add_url, "add", ["Ctrl+N", "Ctrl+V"]),
            "open_with": a("Open with...", self.open_with),
            "move": a("Move or rename", self.move_file),
            "again": a("Download again", self.download_again),
            "find": a("Find", lambda: self.search.setFocus(), keys=["Ctrl+F"]),
            "limit_on": a("Turn on", lambda: self.limiter(True)),
            "limit_off": a("Turn off", lambda: self.limiter(False)),
            "limit_set": a("Settings", lambda: OptionsDialog(self, "Connection").show()),
            "columns": a("Columns...", lambda: ColumnsDialog(self).show()),
            "buttons": a("Customize toolbar...", lambda: ToolbarDialog(self).show()),
            "add_torrent": a("Add torrent", self.add_torrent, "torrent"),
            "many": a("Add many links", lambda: ManyDialog(self).show(), keys=["Ctrl+M"]),
            "export": a("Export list and settings", self.export_list),
            "import": a("Import list and settings", self.import_list),
            "extract": a("Extract ZIP", self.extract),
            "resume": a("Resume", self.resume, "resume", ["Ctrl+R"]),
            "stop": a("Stop", self.stop, "stop", ["Ctrl+S"]),
            "stop_all": a("Stop all", self.stop_all, "stop_all"),
            "delete": a("Delete", self.remove, "delete"),
            "clean": a("Delete finished", self.remove_finished, "clean"),
            "options": a("Options", lambda: OptionsDialog(self).show(), "options", ["Ctrl+P"]),
            "scheduler": a("Scheduler", lambda: SchedulerDialog(self, self.current_queue()).show(), "scheduler",
                           ["Ctrl+T"]),
            "start_queue": a("Start queue", self.start_queue, "start_queue"),
            "stop_queue": a("Stop queue", self.stop_queue, "stop_queue"),
            "vault": a("Vault", self.open_vault, "vault"),
            "open": a("Open", self.play),
            "folder": a("Open folder", self.show_folder, "folder", ["Ctrl+O"]),
            "progress": a("Progress", self.show_progress),
            "properties": a("Properties", self.properties, keys=["Alt+Return"]),
            "lock": a("Move to vault", self.lock_files),
            "copy": a("Copy address", self.copy_address),
            "new_link": a("Get a new link from the browser", self.new_link),
            "up": a("Move up", lambda: self.move_rows(-1), keys=["Ctrl+Up"]),
            "down": a("Move down", lambda: self.move_rows(1), keys=["Ctrl+Down"]),
            "dequeue": a("Remove from queue", lambda: self.queue_selected(False)),
            "new_queue": a("New queue", self.new_queue),
            "delete_queue": a("Delete queue", self.delete_queue),
            "quit": a("Quit", self.quit_app, keys=["Ctrl+Q"]),
        }

    def build_toolbar(self):
        """The buttons the person chose, in their order."""
        chosen = [n for n in (self.settings["toolbar"] or TOOLBAR) if n in self.acts]
        big = self.settings["big_icons"]
        self.toolbar.clear()
        self.toolbar.setIconSize(QSize(40, 40) if big else QSize(22, 22))
        for name in chosen:
            self.toolbar.addAction(self.acts[name])
            button = self.toolbar.widgetForAction(self.acts[name])
            button.setFocusPolicy(Qt.TabFocus)
            button.setAccessibleName(self.acts[name].text())
            if name in ("clean", "options", "stop_queue"):
                self.toolbar.addSeparator()

    def build_body(self):
        bar = QToolBar(tr("Toolbar"))
        bar.setMovable(False)
        bar.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.addToolBar(bar)
        self.toolbar = bar
        self.build_toolbar()
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search"))
        self.search.setAccessibleName(tr("Search"))
        self.search.setClearButtonEnabled(True)
        self.search.setMaximumWidth(220)
        self.search.textChanged.connect(lambda _="": self.refresh())

        self.side = QTreeWidget()
        self.side.setHeaderHidden(True)
        self.side.setIndentation(16)
        self.side.setAccessibleName(tr("Categories"))
        self.side.setIconSize(QSize(18, 18))
        self.panel = QWidget()
        inside = QVBoxLayout(self.panel)
        inside.setContentsMargins(0, 0, 0, 0)
        inside.setSpacing(0)
        head = QHBoxLayout()
        caption = QLabel(tr("Categories"))
        caption.setObjectName("panelTitle")
        close = QToolButton()
        close.setText("\u00d7")
        close.setAutoRaise(True)
        close.setAccessibleName(tr("Close"))
        close.clicked.connect(lambda _=False: self.shown["Categories"].setChecked(False))
        head.addWidget(caption)
        head.addStretch()
        head.addWidget(close)
        inside.addLayout(head)
        inside.addWidget(self.side)
        self.show_side()
        self.side.currentItemChanged.connect(lambda *a: self.refresh())

        self.table = QTreeWidget()
        self.table.setAccessibleName(tr("Downloads"))
        self.table.setHeaderLabels([tr(title) for _, title, _ in COLUMNS])
        self.table.setRootIsDecorated(False)
        self.table.setAlternatingRowColors(False)
        self.table.setUniformRowHeights(True)
        self.table.setSelectionMode(QTreeWidget.ExtendedSelection)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(-1, Qt.AscendingOrder)  # the list's own order until a heading is clicked
        self.table.setIconSize(QSize(18, 18))
        for n, (_, _, width) in enumerate(COLUMNS):
            self.table.setColumnWidth(n, width)
        header = self.table.header()
        header.setStretchLastSection(True)
        header.setMinimumSectionSize(30)
        header.setSectionsMovable(True)
        if self.settings["header"]:  # widths and order as the person left them
            header.restoreState(QByteArray.fromBase64(self.settings["header"].encode()))
        header.sectionMoved.connect(lambda *a: self.keep_header())
        header.sectionResized.connect(lambda *a: self.keep_header())
        self.table.itemSelectionChanged.connect(self.enable_actions)
        self.table.itemActivated.connect(lambda *a: self.activate())
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.context_menu)
        remove = QAction(self.table)
        remove.setShortcut(QKeySequence(Qt.Key_Delete))
        remove.setShortcutContext(Qt.WidgetShortcut)
        remove.triggered.connect(lambda _=False: self.remove())
        self.table.addAction(remove)

        self.split = QSplitter()
        self.split.addWidget(self.panel)
        right = QWidget()
        column = QVBoxLayout(right)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(2)
        find = QHBoxLayout()
        find.addStretch()
        find.addWidget(self.search)
        column.addLayout(find)
        column.addWidget(self.table)
        self.split.addWidget(right)
        self.split.setStretchFactor(1, 1)
        self.split.setSizes([190, 800])
        self.setCentralWidget(self.split)
        self.status = QLabel()
        self.statusBar().addWidget(self.status)
        self.total = QLabel()  # all downloads together
        self.statusBar().addPermanentWidget(self.total)

    def build_menus(self):
        english = self.settings["language"] == "en"

        def title(text):
            return ("&" if english else "") + tr(text)  # Alt+letter opens the menu

        bar, a = self.menuBar(), self.acts
        limiter = QMenu(tr("Speed limiter"), self)
        for name in ("limit_on", "limit_off", "limit_set"):
            limiter.addAction(a[name])
        for name, entries in [
            ("Tasks", ["add", "many", "add_torrent", None, "export", "import", None, "quit"]),
            ("File", ["open", "open_with", "folder", "progress", None, "move", "again", "resume", "stop", "new_link",
                      "extract", "lock", "delete", None, "properties"]),
            ("Downloads", ["stop_all", "clean", None, "find", None, "scheduler", "start_queue", "stop_queue",
                           "new_queue", "delete_queue", None, limiter, "vault", "options"]),
        ]:
            menu = bar.addMenu(title(name))
            for entry in entries:
                if entry is None:
                    menu.addSeparator()
                elif isinstance(entry, str):
                    menu.addAction(a[entry])
                else:
                    menu.addMenu(entry)
        view = bar.addMenu(title("View"))
        self.shown = {}
        columns = None
        for name, text in [("Toolbar", "Toolbar"), ("Categories", "Categories"), ("Status bar", "Status bar"),
                           ("Large icons", "Large icons"), *[(key, heading) for key, heading, _ in COLUMNS[1:]]]:
            if name == COLUMNS[1][0]:
                columns = view.addMenu(tr("Columns"))
            box = QAction(tr(text), self, checkable=True)
            box.setChecked(self.settings["big_icons"] if name == "Large icons" else name not in self.settings["hidden"])
            box.toggled.connect(lambda _=False: self.toggle_view())
            (columns or view).addAction(box)
            self.shown[name] = box
        arrange = view.addMenu(tr("Arrange files"))
        for n, (_, heading, _) in enumerate(COLUMNS):
            arrange.addAction(tr(heading), lambda _=False, n=n: self.table.sortByColumn(n, Qt.AscendingOrder))
        arrange.addAction(tr("Order added"), lambda: (self.table.sortByColumn(-1, Qt.AscendingOrder), self.refresh()))
        view.addAction(self.acts["columns"])
        view.addAction(self.acts["buttons"])
        self.basket_box = QAction(tr("Drop window"), self, checkable=True)
        self.basket_box.setChecked(self.settings["mini"])
        self.basket_box.toggled.connect(self.show_basket)
        view.addAction(self.basket_box)
        for label, choices, key, slot in [
            ("Theme", [(tr(t), t) for t in THEMES], "theme", self.set_theme),
            ("Language", [(n, c) for c, n in languages.NAMES.items()], "language", self.set_language),
        ]:
            menu = view.addMenu(tr(label))
            group = QActionGroup(self)
            for text, value in choices:
                choice = QAction(text, self, checkable=True)
                choice.setChecked(self.settings[key] == value)
                choice.triggered.connect(lambda _=False, value=value, slot=slot: slot(value))
                group.addAction(choice)
                menu.addAction(choice)
        menu = bar.addMenu(title("Help"))
        for text, slot in [("Add to browser", self.add_extension), ("Keyboard shortcuts", self.shortcuts),
                           ("Statistics", self.statistics),
                           ("Check for updates", self.check_updates),
                           ("Update the video engine", self.update_engine), ("Report a problem", self.report_problem),
                           ("About", self.about)]:
            menu.addAction(self.action(text, slot))

    def show_side(self):
        picked = self.side.currentItem()
        current = picked.data(0, KEY) if picked else "All downloads"
        closed = {self.side.topLevelItem(n).data(0, KEY) for n in range(self.side.topLevelItemCount())
                  if not self.side.topLevelItem(n).isExpanded()}
        self.side.blockSignals(True)
        self.side.clear()

        def node(parent, key, text, icon):
            row = QTreeWidgetItem(parent, [text])
            row.setIcon(0, icons.icon(icon))
            row.setData(0, KEY, key)
            if key == current:
                self.side.setCurrentItem(row)
            return row
        kinds = node(self.side, "All downloads", tr("All downloads"), "folder")
        for name in SIDE_ORDER:
            node(kinds, name, tr(name), SIDE_ICONS.get(name, "folder"))
        for name in manager.FILTERS[-2:]:  # unfinished, finished
            node(self.side, name, tr(name), SIDE_ICONS.get(name, "folder"))
        queues = node(self.side, "queues", tr("Queues"), "start_queue")
        queues.setFlags(queues.flags() & ~Qt.ItemIsSelectable)  # only a heading
        for q in self.settings["queues"]:
            node(queues, "q:" + q["name"], tr(q["name"]), "start_queue")
        for parent in (kinds, queues):
            parent.setExpanded(parent.data(0, KEY) not in closed)
        if not self.side.currentItem():
            self.side.setCurrentItem(kinds)
        self.side.blockSignals(False)

    # ---- view

    def toggle_view(self):
        self.settings["big_icons"] = self.shown["Large icons"].isChecked()
        self.settings["hidden"] = [name for name, box in self.shown.items()
                                   if name != "Large icons" and not box.isChecked()]
        self.save_settings()
        self.build_toolbar()
        self.apply_view()

    def apply_view(self):
        hidden_parts = self.settings["hidden"]
        self.toolbar.setVisible("Toolbar" not in hidden_parts)
        self.panel.setVisible("Categories" not in hidden_parts)
        self.statusBar().setVisible("Status bar" not in hidden_parts)
        for n, (key, _, _) in enumerate(COLUMNS):
            self.table.setColumnHidden(n, key in hidden_parts)

    def keep_header(self):
        self.settings["header"] = bytes(self.table.header().saveState().toBase64()).decode()
        self.header_changed = True  # written to disk by the timer, not at every pixel

    def set_columns(self, order):
        """order: (key, shown) as they should stand from left to right."""
        header, keys = self.table.header(), [key for key, _, _ in COLUMNS]
        for place, (key, shown) in enumerate(order):
            header.moveSection(header.visualIndex(keys.index(key)), place)
            if key in self.shown:
                self.shown[key].setChecked(shown or key == "name")
        self.keep_header()
        self.save_settings()

    def set_toolbar(self, order):
        self.settings["toolbar"] = [key for key, shown in order if shown] or TOOLBAR
        self.save_settings()
        self.build_toolbar()

    def show_basket(self, on):
        self.settings["mini"] = on
        self.basket_box.setChecked(on)
        if on and self.basket is None:
            self.basket = look.DropBasket(self)
            area = QApplication.primaryScreen().availableGeometry()
            at = self.settings["mini_at"] or [area.right() - 90, area.bottom() - 100]
            self.basket.move(*at)
        if self.basket:
            self.basket.setVisible(on)
        self.save_settings()

    def bring_up(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def limiter(self, on):
        s = self.settings
        if on:
            s["limit"] = int(s["limit"]) or s["limit_saved"]
        elif int(s["limit"]):
            s["limit_saved"], s["limit"] = int(s["limit"]), 0
        self.apply_settings()
        self.save_settings()

    def open_with(self):
        for key in self.selected()[:1]:
            path = self.path_of(key)
            if path and sys.platform == "win32":
                subprocess.Popen(["rundll32.exe", "shell32.dll,OpenAs_RunDLL", os.path.normpath(path)])
            elif path:
                open_path(path)

    def move_file(self, target=""):
        """Puts a finished file somewhere else; it still counts as downloaded."""
        for key in self.selected()[:1]:
            item, path = self.downloads.get(key), self.path_of(key)
            if not path or item["run"] or not os.path.isfile(path):
                return False
            target = target or QFileDialog.getSaveFileName(self, tr("Move or rename"), path)[0]
            if not target or os.path.abspath(target) == os.path.abspath(path):
                return False
            try:
                if os.path.exists(target):
                    raise OSError(tr("A file with this name is already there"))
                shutil.move(path, target)
            except OSError as e:
                QMessageBox.warning(self, "SI Downloader", str(e))
                return False
            item.update(path=target, name=os.path.basename(target))
            self.core.moved(path, target)
            self.downloads.save()
            self.refresh()
            return True
        return False

    def download_again(self):
        """Only for a file that is gone: what is on the computer is never fetched twice."""
        for key in self.selected():
            item = self.downloads.get(key)
            if item["run"]:
                continue
            if self.path_of(key):
                CompleteDialog(self, {**item, "status": "Duplicate", "existing": self.path_of(key)}).show()
                continue
            item.update(status="Stopped", path="", progress="", note="")
            item.pop("existing", None)
            self.downloads.start(key)
        self.refresh()

    def set_theme(self, name):
        self.settings["theme"] = name
        self.save_settings()
        self.paint()

    def set_language(self, code):
        self.settings["language"] = code
        self.save_settings()
        QMessageBox.information(self, "SI Downloader",
                                languages.tr_in(code, "Restart the app to change the language."))

    def system_is_dark(self):
        hints = QApplication.styleHints()
        return hasattr(Qt, "ColorScheme") and hints.colorScheme() == Qt.ColorScheme.Dark

    def paint(self):
        theme = self.settings["theme"]
        dark = theme == "Dark" or (theme != "Light" and self.system_is_dark())
        if dark != self.dark:
            self.dark = dark
            QApplication.instance().setPalette(palette(dark))

    # ---- the list

    def current_view(self):
        row = self.side.currentItem()
        return row.data(0, KEY) if row else "All downloads"

    def current_queue(self):
        """The queue picked in the side list, or the main one."""
        view = self.current_view()
        return view[2:] if view.startswith("q:") else manager.MAIN

    def selected(self):
        return [row.data(0, KEY) for row in self.table.selectedItems()]

    def enable_actions(self):
        chosen = bool(self.table.selectedItems())
        for name in ("resume", "stop", "delete", "open", "progress", "properties", "lock", "extract", "open_with",
                     "move", "again"):
            self.acts[name].setEnabled(chosen)

    def refresh(self):
        view, wanted = self.current_view(), self.search.text().strip().lower()
        order = [q["name"] for q in self.settings["queues"]]
        shown = [i for i in self.downloads.items if manager.matches(i, view)
                 and (not wanted or wanted in (i["name"] + " " + i["url"]).lower())]
        rows = {self.table.topLevelItem(n).data(0, KEY): self.table.topLevelItem(n)
                for n in range(self.table.topLevelItemCount())}
        ids = [i["id"] for i in shown]
        sorted_by_user = self.table.header().sortIndicatorSection() >= 0
        for key, row in rows.items():
            if key not in ids:
                self.table.takeTopLevelItem(self.table.indexOfTopLevelItem(row))
        for n, item in enumerate(shown):
            row = rows.get(item["id"])
            if row is None:
                row = Row()
                row.setData(0, KEY, item["id"])
                self.table.addTopLevelItem(row)
                kind = {"Video": "video", "Music": "music", "Programs": "program", "Compressed": "zip",
                        "Documents": "document"}.get(manager.category(item), "other")
                row.setIcon(0, icons.icon("torrent" if item["kind"] == "torrent" else kind))
            mark = "" if not item["queued"] else "●" if len(order) == 1 or manager.queue_of(item) not in order \
                else str(order.index(manager.queue_of(item)) + 1)
            found = re.match(r"\s*(\d+(?:\.\d+)?)%", item["progress"] or "")
            percent = int(float(found.group(1))) if found and item["status"] == "Downloading" else None
            state = status_text(item)
            if percent is not None:
                state = re.sub(r"\s+[\d.]+ MB/s$", "", state)
            values = (item["name"] or hidden(item["url"]), mark, size_text(item["size"]), state,
                      item["eta"], item["rate"], item.get("last") or item["added"], item.get("description", ""))
            for column, value in enumerate(values):
                if row.text(column) != value:
                    row.setText(column, value)
            row.setData(2, Qt.UserRole + 2, item["size"])
            left = 0
            for part in item["eta"].split(":") if item["eta"] else []:
                left = left * 60 + int(part)
            row.setData(4, Qt.UserRole + 2, left)
            row.setData(5, Qt.UserRole + 2, progress.rate_value(item["rate"]))
            row.setData(6, Qt.UserRole + 2, int(item["id"].split("-")[0]) / 1e9)
            if row.data(3, PERCENT) != percent:
                row.setData(3, PERCENT, percent)
            row.setToolTip(0, values[0])
            if not sorted_by_user and self.table.indexOfTopLevelItem(row) != n:
                chosen = row.isSelected()
                self.table.takeTopLevelItem(self.table.indexOfTopLevelItem(row))
                self.table.insertTopLevelItem(n, row)
                row.setSelected(chosen)
        running = "   " + tr("Queue running") + ": " + ", ".join(tr(n) for n in self.downloads.on) \
            if self.downloads.on else ""
        self.enable_actions()
        active = [i for i in self.downloads.items if i["run"] is not None]
        speed = sum(progress.rate_value(i["rate"]) for i in active)
        total = f"\u2193 {speed:.1f} MB/s  ({len(active)})" if active else ""
        if self.total.text() != total:
            self.total.setText(total)
        if self.basket:
            self.basket.show_speed(f"{speed:.1f} MB/s" if active else "")
        text = tr("{n} downloads").format(n=len(shown)) + running
        if self.status.text() != text:
            self.status.setText(text)

    # ---- what the buttons do

    def add_url(self, address=""):
        if not address:
            clip = QApplication.clipboard().text().strip()
            address = clip if clip.lower().startswith(LINKS) else ""
        dialog = AddDialog(self, address)
        dialog.show()
        return dialog

    def add_torrent(self, path=""):
        """A .torrent file from the computer; magnet links go through Add URL."""
        path = path or QFileDialog.getOpenFileName(self, tr("Add torrent"), "", "Torrent (*.torrent)")[0]
        if not path:
            return None
        item = self.downloads.add(path, "torrent")
        self.refresh()
        self.popup_progress(item)
        return item

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        data = event.mimeData()
        found = [u.toLocalFile() if u.isLocalFile() else u.toString() for u in data.urls()] or [data.text().strip()]
        for address in found[:10]:
            if address.lower().startswith(LINKS) or address.lower().endswith(".torrent"):
                self.add_url(address)
        event.acceptProposedAction()

    def resume(self):
        for key in self.selected():
            self.downloads.start(key)
        self.refresh()

    def stop(self):
        for key in self.selected():
            self.downloads.stop(key)
        self.refresh()

    def stop_all(self):
        self.downloads.stop_all()
        self.refresh()

    def remove(self):
        keys = self.selected()
        if not keys:
            return
        box = QMessageBox(QMessageBox.Question, "SI Downloader",
                          tr("Remove {n} from the list? Files stay on the PC.").format(n=len(keys)),
                          QMessageBox.Yes | QMessageBox.No, self)
        also = QCheckBox(tr("Also delete the files from the PC"))
        box.setCheckBox(also)
        if box.exec() == QMessageBox.Yes:
            self.remove_keys(keys, also.isChecked())

    def remove_keys(self, keys, delete_files=False):
        for key in keys:
            item = self.downloads.get(key)
            if not item:
                continue
            was_running, item = item["run"], dict(item)
            self.downloads.remove(key)
            if delete_files:
                folder = item.get("folder") or self.settings["folder"]
                taken = {i["path"] for i in self.downloads.items if i["path"]}
                if item["path"] not in taken:
                    delete_download(folder, item)
                    if was_running:  # the download lets go of its files a moment later
                        QTimer.singleShot(2000, lambda folder=folder, item=item: delete_download(folder, item))
        self.refresh()

    def restored(self, locked, out):
        self.core.moved(locked, out)
        for item in self.downloads.items:
            if item["status"] == "In vault" and item["name"] == os.path.basename(out):
                item.update(status="Done", path=out)
                break
        self.downloads.save()
        self.refresh()

    def extract(self):
        for key in self.selected()[:1]:
            path = self.path_of(key)
            if not (path and zipfile.is_zipfile(path)):
                QMessageBox.information(self, "SI Downloader", tr("Choose a finished ZIP file"))
                return
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
            answer, ready = [], threading.Event()
            dialog = ChooseDialog(self, names, answer, ready, "Extract")
            dialog.accepted.connect(lambda path=path, names=names: self.extract_files(
                path, [names[n] for n in answer[0]]))
            dialog.show()

    def extract_files(self, path, names):
        out, n = os.path.splitext(path)[0], 1
        while os.path.exists(out):  # never write over what is already there
            out, n = f"{os.path.splitext(path)[0]} ({n})", n + 1

        def work():
            with zipfile.ZipFile(path) as z:
                z.extractall(out, names)  # zipfile keeps every name inside "out"
            return out

        self.in_background(work, open_path if names else lambda _: None)

    def export_list(self, path=""):
        path = path or QFileDialog.getSaveFileName(self, "", "si-downloader.json", "JSON (*.json)")[0]
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"settings": self.settings, "downloads": self.downloads.items}, f)

    def import_list(self, path=""):
        path = path or QFileDialog.getOpenFileName(self, "", "", "JSON (*.json)")[0]
        if not path:
            return 0
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            have = {(i["url"], i["added"]) for i in self.downloads.items}
            added = 0
            for old in data["downloads"]:
                if (old["url"], old["added"]) in have or not str(old["url"]).lower().startswith(LINKS):
                    continue
                # only facts are taken over; nothing starts and nothing points at files on this PC
                item = self.downloads.add(str(old["url"]), str(old["kind"]), True, added=str(old["added"]))
                item.update(name=os.path.basename(str(old["name"])), size=int(old["size"]), queued=False,
                            status="Stopped", quality=str(old.get("quality", "1080")))
                added += 1
            for key in ("theme", "limit", "connections", "parallel", "quality", "subtitles", "type_folders"):
                if key in data["settings"] and type(data["settings"][key]) is type(self.settings[key]):
                    self.settings[key] = data["settings"][key]
        except (OSError, ValueError, KeyError, TypeError):
            QMessageBox.warning(self, "SI Downloader", tr("That file could not be read"))
            return 0
        self.apply_settings()
        self.save_settings()
        self.downloads.save()
        self.paint()
        self.refresh()
        return added

    def remove_finished(self):
        for item in list(self.downloads.items):
            if item["status"] in ("Done", "Duplicate"):
                self.downloads.remove(item["id"])
        self.refresh()

    def start_queue(self):
        self.downloads.start_queue(self.current_queue())

    def stop_queue(self):
        self.downloads.stop_queue(self.current_queue())
        self.refresh()

    def queue_selected(self, on, name=None):
        for key in self.selected():
            self.downloads.enqueue(key, on, name)
        self.refresh()

    def new_queue(self, name=""):
        if not name:
            name = QInputDialog.getText(self, tr("New queue"), tr("Name of the queue:"))[0]
        name = name.strip()[:30]
        if not name or name in [q["name"] for q in self.settings["queues"]]:
            return
        self.settings["queues"].append({"name": name, "parallel": 1, "schedule": {**schedule.DEFAULT, "fired": {}}})
        self.apply_settings()
        self.save_settings()
        self.show_side()

    def delete_queue(self, sure=False):
        name = self.current_queue()
        if name == manager.MAIN:
            QMessageBox.information(self, "SI Downloader",
                                    tr("Select a queue on the left first (not the main one)"))
            return
        if not sure and QMessageBox.question(
                self, "SI Downloader",
                tr("Delete this queue? Its downloads stay in the list.") + "\n" + name) != QMessageBox.Yes:
            return
        self.downloads.delete_queue(name)
        self.settings["queues"].remove(self.queue_named(name))
        self.save_settings()
        self.show_side()
        self.refresh()

    def move_rows(self, step):
        self.table.sortByColumn(-1, Qt.AscendingOrder)
        keys = self.selected()
        for key in (keys if step < 0 else reversed(keys)):
            self.downloads.move(key, step)
        self.refresh()

    def path_of(self, key):
        item = self.downloads.get(key)
        path = (item.get("path") or item.get("existing", "")) if item else ""
        return path if path and os.path.exists(path) else ""

    def play(self):
        for key in self.selected():
            if self.path_of(key):
                open_path(self.path_of(key))

    def activate(self):
        for key in self.selected():
            if self.downloads.get(key)["status"] in ("Done", "Duplicate") and self.path_of(key):
                open_path(self.path_of(key))
            else:
                self.open_progress(key)

    def show_folder(self):
        os.makedirs(self.settings["folder"], exist_ok=True)
        open_path(self.settings["folder"])

    def copy_address(self):
        QApplication.clipboard().setText("\n".join(self.downloads.get(k)["url"] for k in self.selected()))

    def properties(self):
        for key in self.selected()[:1]:
            PropertiesDialog(self, self.downloads.get(key)).show()

    def context_menu(self, point):
        row = self.table.itemAt(point) or self.table.currentItem()
        if not row:
            return
        if not row.isSelected():
            self.table.setCurrentItem(row)
        menu, a = QMenu(self), self.acts
        for name in ("open", "open_with", "folder", "progress", None, "move", "again", "resume", "stop", "new_link",
                     None):
            menu.addSeparator() if name is None else menu.addAction(a[name])
        into = menu.addMenu(tr("Add to queue"))
        for q in self.settings["queues"]:
            into.addAction(tr(q["name"]), lambda _=False, name=q["name"]: self.queue_selected(True, name))
        for name in ("dequeue", "up", "down", None, "copy", "extract", "lock", "delete", None, "properties"):
            menu.addSeparator() if name is None else menu.addAction(a[name])
        menu.popup(self.table.viewport().mapToGlobal(point))

    # ---- progress windows and messages

    def set_limit(self, key, kbs):
        item = self.downloads.get(key)
        if item:
            item["limit"], self.core.limits[key] = kbs, kbs * 1024
            self.downloads.save()

    def open_progress(self, key):
        item = self.downloads.get(key)
        if not item:
            return None
        if key not in self.windows:
            self.core.watching.add(key)
            self.windows[key] = progress.Window(item, lambda k: (self.downloads.stop(k), self.refresh()),
                                                lambda k: (self.downloads.start(k), self.refresh()),
                                                self.closed, self.set_limit)
            self.update_progress(key)
        window = self.windows.get(key)
        if window:
            window.show()
            window.raise_()
            window.activateWindow()
        return window

    def show_progress(self):
        for key in self.selected():
            self.open_progress(key)

    def popup_progress(self, item):
        if self.settings["show_progress"]:
            self.open_progress(item["id"])

    def closed(self, key):
        window = self.windows.pop(key, None)
        if window:  # not freed while it is still closing
            QTimer.singleShot(0, lambda: window.deleteLater())
        self.core.watching.discard(key)

    def update_progress(self, key):
        item, window = self.downloads.get(key), self.windows[key]
        if not item or (item["status"] in ("Done", "Duplicate") and window.seen_running):
            window.close()
            self.closed(key)
        else:
            detail = dict(self.downloads.details.get(key) or {})
            if item["kind"] in ("file", "video") and item["name"] and item["status"] != "Done":
                folder = item.get("folder") or extras.site_rule(self.settings["sites"], item["url"])[0] \
                    or self.settings["folder"]
                detail["segments"] = extras.segments(
                    [self.core.sorted_folder(folder, item["name"]),
                     self.core.sorted_folder(folder, "", item["kind"], item.get("quality", "")), folder], item["name"])
            window.show_item(item, status_text(item), detail)

    def announce_finished(self):
        """A message for each download that has just finished, unless it ran from a queue."""
        for item in self.downloads.items:
            status, queued = self.before.get(item["id"], ("Waiting", item["queued"]))
            if item["status"] != status and self.settings.get("sound_" + {"Done": "done", "Failed": "failed"}.get(
                    item["status"], "none")):
                QApplication.beep()
            if item["status"] == "Done" and status != "Done" and not queued and not item.get("silent") \
                    and not item.get("quit") and self.settings["show_complete"]:
                CompleteDialog(self, item).show()
            elif item["status"] == "Duplicate" and status != "Duplicate" and not queued \
                    and not item.get("silent") and not item.get("quit"):
                CompleteDialog(self, item).show()
        self.before = {i["id"]: (i["status"], i["queued"]) for i in self.downloads.items}

    # ---- vault

    def ask_password(self):
        new = not vault.exists()

        def ask(label):
            text, ok = QInputDialog.getText(self, tr("Vault"), label, QLineEdit.Password)
            return text if ok else ""

        password = ask(tr("New password (if forgotten, files are lost):") if new else tr("Vault password:"))
        if not password:
            return None
        if new and password != ask(tr("Type it again:")):
            QMessageBox.critical(self, tr("Vault"), tr("Passwords do not match"))
            return None
        if not vault.unlock(password):
            QMessageBox.critical(self, tr("Vault"), tr("Wrong password"))
            return None
        return password

    def in_background(self, work, done):
        result = []

        def job():
            try:
                result.append((work(), None))
            except Exception as e:
                result.append((None, str(e) or type(e).__name__))

        def check():
            if not result:
                QTimer.singleShot(300, check)
            elif result[0][1]:
                QMessageBox.critical(self, "SI Downloader", result[0][1])
            else:
                done(result[0][0])

        threading.Thread(target=job, daemon=True).start()
        check()

    def lock_files(self):
        keys = [k for k in self.selected() if os.path.isfile(self.path_of(k))]
        if not keys:
            QMessageBox.information(self, tr("Vault"), tr("Select finished downloads first"))
            return
        password = self.ask_password()
        if not password:
            return
        for key in keys:
            old = self.path_of(key)

            def locked(new, key=key, old=old):
                self.core.moved(old, new)
                self.downloads.get(key).update(status="In vault", path="")
                self.downloads.save()

            self.in_background(lambda old=old: vault.add(old, password), locked)

    def open_vault(self):
        password = self.ask_password()
        if password:
            VaultDialog(self, password).show()

    # ---- help

    def add_extension(self):
        QApplication.clipboard().setText(self.core.EXT_DIR)
        open_path(os.path.join(self.core.HERE, "help.html"))

    def shortcuts(self):
        QMessageBox.information(self, tr("Keyboard shortcuts"),
                                "\n".join(f"{k}:  {tr(what)}" for k, what in SHORTCUTS))

    def about(self):
        QMessageBox.about(self, "SI Downloader",
                          f"SI Downloader {paths.VERSION} (build {paths.BUILD})\n© 2026 shafayetinfo6146")

    def report_problem(self):
        """A new GitHub issue with the version and system already filled in."""
        facts = f"\n\n\n---\nSI Downloader {paths.VERSION} build {paths.BUILD}\n{platform.platform()}\n" \
                f"Language: {self.settings['language']}"
        webbrowser.open("https://github.com/shafayetinfo6146/Si-downloader-pc/issues/new?body="
                        + urllib.parse.quote(facts))

    def check_updates(self):
        def work():
            with urllib.request.urlopen(urllib.request.Request(RELEASES, headers={"User-Agent": "SIDownloader"}),
                                        timeout=20) as r:
                return json.load(r)

        def done(answer):
            number = newer_build(answer, paths.BUILD)
            if not number:
                QMessageBox.information(self, "SI Downloader", tr("This is the newest version."))
            elif sys.platform == "win32" and not paths.PORTABLE:
                if QMessageBox.question(self, "SI Downloader", tr("A newer version is ready. Install it now?")
                                        + f" (build {number})") == QMessageBox.Yes:
                    self.in_background(lambda: updates.installer(answer), self.install)
            elif QMessageBox.question(self, "SI Downloader", tr("A newer version is ready. Open its page?")
                                      + f" (build {number})") == QMessageBox.Yes:
                webbrowser.open(f"https://github.com/shafayetinfo6146/Si-downloader-pc/releases/tag/build-{number}")

        self.in_background(work, done)

    def install(self, setup):
        if not setup:
            webbrowser.open("https://github.com/shafayetinfo6146/Si-downloader-pc/releases/latest")
            return
        subprocess.Popen([setup, "/SILENT"])
        self.quit_app()

    def update_engine(self):
        def done(version):
            QMessageBox.information(self, "SI Downloader", tr("The video engine was updated. Restart the app.")
                                    + f" ({version})" if version else tr("This is the newest version."))

        self.in_background(updates.fetch, done)

    def update_engine_quietly(self):
        """Video sites change often; a newer engine is fetched in the background for the next start."""
        def work():
            try:
                updates.fetch()
            except Exception:
                pass  # offline: try again next time

        if self.settings["auto_engine"] and updates.due():
            threading.Thread(target=work, daemon=True).start()

    # ---- running

    def show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def api(self, request):
        core, downloads = self.core, self.downloads
        action, key = request.get("action"), str(request.get("id", ""))
        if action == "show":
            self.show_window()
            return {"ok": True}
        if action == "list":
            return {"downloads": [{"id": i["id"], "name": i["name"] or hidden(i["url"]), "status": i["status"],
                                   "progress": i["progress"]} for i in downloads.items]}
        if action == "queue":
            downloads.start_queue(manager.MAIN)
            return {"ok": True}
        if action == "add":
            url, quality = str(request.get("url", "")), str(request.get("quality", self.settings["quality"]))
            local = core.torrent.is_torrent(url) and os.path.isfile(url)
            if not (local or url.startswith(LINKS)) or quality not in core.QUALITY:
                return {"ok": False}
            kind = "torrent" if core.torrent.is_torrent(url) else "file" if core.is_file(url) else "video"
            item = downloads.add(url, kind, bool(request.get("later")), quality=quality,
                                 folder=str(request.get("folder") or ""), filename=str(request.get("filename") or ""),
                                 silent=bool(request.get("silent")), quit=bool(request.get("quit")))
            if request.get("popup"):
                self.popup_progress(item)
            return {"ok": True, "id": item["id"]}
        if not downloads.get(key) or action not in ("pause", "resume", "remove"):
            return {"ok": False}
        {"pause": downloads.stop, "resume": downloads.start, "remove": downloads.remove}[action](key)
        return {"ok": True}

    def offer(self, url, kind, cookies, **extra):
        """A download that came from the browser."""
        if self.settings["ask_before"]:
            dialog = InfoDialog(self, url, kind, cookies, extra)
            dialog.show()
            dialog.raise_()
            dialog.activateWindow()
            return
        extra.pop("size", None)
        self.popup_progress(self.downloads.add(url, kind, cookies=cookies, **extra))

    def handle(self, job):
        """One message from a download thread, the browser or another program."""
        downloads = self.downloads
        kind = job[0]
        if kind == "add":
            url, quality, playlist, lang, cookies, extra = (*job[1:], None, None, None)[:6]
            self.offer(url, "video", cookies, quality=quality, playlist=playlist, lang=lang or "", **(extra or {}))
        elif kind == "addtorrent":
            self.popup_progress(downloads.add(job[1], "torrent"))
        elif kind == "addfile":
            url, referer, name, page, cookie, size = (*job[1:], "", "", "", 0)[:6]
            if self.renewed(url, referer, name, cookie):
                return
            self.offer(url, "file", cookie or None, referer=referer, filename=name, page=page, size=size)
        elif kind == "api":
            try:
                job[2].append(self.api(job[1]))
            finally:
                job[3].set()
        elif kind == "choose":
            dialog = ChooseDialog(self, *job[1:])
            dialog.show()
            dialog.raise_()
        elif kind == "name":
            downloads.named(*job[1:])
        elif kind == "detail":
            downloads.detail(*job[1:])
        elif kind == "meta":
            downloads.meta(*job[1:])
        elif kind == "found":
            downloads.found(*job[1:])
        elif kind == "file":
            downloads.finished_file(*job[1:])
        else:
            item = downloads.runs.get(job[1])
            downloads.update(*job[1:])
            if item and item["status"] == "Done":
                extras.count(os.path.join(self.data, "stats.json"), manager.category(item), item["size"])

    def poll(self):
        if self.header_changed:
            self.header_changed = False
            self.save_settings()
        core, downloads, settings = self.core, self.downloads, self.settings
        while not core.jobs.empty():
            self.handle(core.jobs.get())
        for q in settings["queues"]:
            action = schedule.due(q["schedule"], datetime.datetime.now())
            if action:
                (downloads.start_queue if action == "start" else downloads.stop_queue)(q["name"])
                self.save_settings()
        away = settings["limit_active_only"] and tray.idle_seconds() > 60
        core.speed[0] = 0 if away else int(settings["limit"]) * 1024
        downloads.tick()
        self.ticks_watch = getattr(self, "ticks_watch", 0) + 1
        if self.ticks_watch % 12 == 0:
            self.watch_sources()
        self.refresh()
        for key in list(self.windows):
            self.update_progress(key)
        self.announce_finished()
        wanted = [i for i in downloads.items if i.get("quit") and i["status"] in ("Done", "Duplicate")]
        if wanted and not downloads.busy():  # started with /q
            for item in wanted:
                item["quit"] = False
            self.quit_app()
            return
        self.paint()
        if downloads.busy() != self.awake:
            self.awake = downloads.busy()
            schedule.keep_awake(self.awake)
        if downloads.finished and not (downloads.busy() or downloads.on):
            actions = [self.queue_named(n)["schedule"]["after"] for n in downloads.finished]
            downloads.finished.clear()
            action = next((a for a in reversed(actions) if a != "nothing"), "nothing")
            if action != "nothing":
                Countdown(self, action).show()

    def add_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return False
        self.tray = QSystemTrayIcon(icons.icon("add"), self)
        self.tray.setToolTip("SI Downloader")
        menu = QMenu(self)
        for text, slot in [("Show", self.show_window), ("Stop all", self.stop_all), ("Quit", self.quit_app)]:
            menu.addAction(tr(text), slot)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda why: why in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) and self.show_window())
        self.tray.show()
        return True

    def closeEvent(self, event):
        """Closing keeps it running for the browser extension."""
        if self.quitting:
            event.accept()
            return
        event.ignore()
        if self.tray:
            self.hide()
        else:
            self.showMinimized()

    def quit_app(self):
        self.quitting = True
        self.downloads.save()
        if self.tray:
            self.tray.hide()
        QApplication.quit()


def application():
    app = QApplication.instance() or QApplication(["SIDownloader"])
    app.setStyle("Fusion")
    app.setStyleSheet(look.STYLE)
    app.setApplicationName("SI Downloader")
    app.setQuitOnLastWindowClosed(False)  # it lives on in the notification area
    return app


def run(core):
    app = application()
    window = MainWindow(core)
    app.setLayoutDirection(Qt.RightToLeft if languages.current[0] in languages.RTL else Qt.LeftToRight)
    in_tray = window.add_tray()
    if "--hidden" not in sys.argv:
        window.show()
    elif not in_tray:
        window.showMinimized()
    window.timer.start(400)
    window.poll()
    window.update_engine_quietly()
    app.exec()
    window.downloads.save()


def tray_available():
    application()
    return QSystemTrayIcon.isSystemTrayAvailable()
