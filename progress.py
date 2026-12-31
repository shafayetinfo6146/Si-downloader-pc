"""The window that shows one download while it runs."""
import re
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIntValidator, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (QCheckBox, QDialog, QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QProgressBar, QPushButton, QTabWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
                               QWidget)
import icons
from lang import tr


def hidden(url):
    """The address without the password an ftp:// link may carry."""
    return re.sub(r"^(ftps?://[^/:@]+):[^/]*@", r"\1:***@", url, flags=re.I)


def size_text(n):
    if not n:
        return ""
    for unit, step in (("GB", 1073741824), ("MB", 1048576), ("KB", 1024)):
        if n >= step:
            return f"{n / step:.1f} {unit}"
    return f"{int(n)} B"


def time_text(seconds):
    if seconds is None or seconds < 0:
        return ""
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60}:{rest % 60:02d}"


def rate_text(n):
    return size_text(n) + "/s" if n >= 1 else ""


def rate_value(text):
    """"1.5 MB/s" back into a number, for the graph."""
    found = re.match(r"([\d.]+)", text or "")
    return float(found.group(1)) if found else 0.0


def percent(part, whole):
    return f"{part * 100 / whole:.0f}%" if whole else ""


# tab name -> title, columns (title, width), and how one raw row turns into text
TABS = {
    "connections": ("Connections", [("N.", 50), ("Downloaded", 140), ("Info", 260)],
                    lambda r: (str(r[0]), exact_size(r[1]),
                               f"{tr('Receiving data...')}  {rate_text(r[2])}" if r[2] >= 1 else tr("Connecting..."))),
    "streams": ("Parts", [("File name", 220), ("Downloaded", 90), ("Size", 90), ("Speed", 90),
                          ("Time left", 70), ("Pieces", 60)],
                lambda r: (r[0], size_text(r[1]), size_text(r[2]), rate_text(r[3]), time_text(r[4]), r[5])),
    "files": ("Files", [("File name", 360), ("Size", 100), ("Done", 60)],
              lambda r: (r[0], size_text(r[1]), percent(r[2], r[1]))),
    "peers": ("Peers", [("Address", 170), ("Program", 150), ("Has", 60), ("Down", 90), ("Up", 90)],
              lambda r: (r[0], r[1], percent(r[2], 1), rate_text(r[3]), rate_text(r[4]))),
    "trackers": ("Trackers", [("Address", 360), ("Status", 160)], lambda r: (r[0], r[1])),
}
KINDS = {"file": ["connections"], "video": ["connections", "streams"], "torrent": ["files", "peers", "trackers"]}


class Graph(QWidget):
    """Speed over the last minute or so."""

    def __init__(self):
        super().__init__()
        self.values = []
        self.setFixedHeight(70)
        self.setAccessibleName(tr("Speed"))

    def add(self, value):
        self.values = (self.values + [value])[-150:]
        self.setAccessibleDescription(f"{value:.1f} MB/s")
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), self.palette().base())
        top = max(self.values, default=0) or 1
        w, h = self.width(), self.height()
        points = [QPointF(i * w / 149, h - 4 - v / top * (h - 18)) for i, v in enumerate(self.values)]
        if len(points) > 1:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(124, 58, 237, 60))
            p.drawPolygon(QPolygonF([QPointF(0, h), *points, QPointF(points[-1].x(), h)]))
            p.setPen(QPen(QColor(icons.VIOLET), 2))
            p.drawPolyline(QPolygonF(points))
        p.setPen(self.palette().text().color())
        if self.values:
            p.drawText(self.rect().adjusted(6, 2, -6, 0), Qt.AlignTop | Qt.AlignLeft, f"{top:.1f} MB/s")


class Pieces(QWidget):
    """One square per piece; many pieces share a square, darker when more are here."""

    def __init__(self):
        super().__init__()
        self.pieces = []

    def set(self, pieces):
        if pieces != self.pieces:
            self.pieces = pieces
            have = sum(pieces)
            self.setAccessibleName(tr("Pieces"))
            self.setAccessibleDescription(f"{have} / {len(pieces)}")
            self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        cells, across = min(len(self.pieces), 600), max((self.width() - 8) // 14, 1)
        for n in range(cells):
            group = self.pieces[n * len(self.pieces) // cells:(n + 1) * len(self.pieces) // cells]
            share = sum(group) / len(group)
            p.setBrush(QColor("#6d28d9" if share == 1 else "#b794f4" if share else "#e5e7eb"))
            p.setPen(QColor("#9ca3af"))
            p.drawRect(QRectF(4 + n % across * 14, 4 + n // across * 14, 11, 11))


class Segments(QWidget):
    """The whole file from left to right; the filled stretches have arrived."""

    def __init__(self):
        super().__init__()
        self.size, self.todo = 0, []
        self.setFixedHeight(18)
        self.setAccessibleName(tr("Pieces"))

    def set(self, size, todo):
        if (size, todo) == (self.size, self.todo):
            return
        self.size, self.todo = size, todo
        left = sum(b - a for a, b in todo)
        self.setAccessibleDescription(percent(size - left, size))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), self.palette().base())
        if not self.size:
            return
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(icons.VIOLET))
        for a, b in self.todo:
            p.fillRect(QRectF(a * w / self.size, 0, (b - a) * w / self.size, h), self.palette().base())
            p.fillRect(QRectF(a * w / self.size, 0, 2, h), QColor(icons.GREEN))  # a connection's place


def exact_size(n):
    """Three decimals, so that the number is seen to move."""
    if not n:
        return ""
    for unit, step in (("GB", 1073741824), ("MB", 1048576), ("KB", 1024)):
        if n >= step:
            return f"{n / step:.3f} {unit}"
    return f"{int(n)} B"


def table_of(columns, name):
    table = QTreeWidget()
    table.setRootIsDecorated(False)
    table.setHeaderLabels([tr(heading) for heading, _ in columns])
    table.setAccessibleName(tr(name))
    for n, (_, width) in enumerate(columns):
        table.setColumnWidth(n, width)
    table.header().setSectionResizeMode(0, QHeaderView.Interactive)
    return table


BAR = ("QProgressBar {border: 1px solid #9aa4b2; background: palette(base); text-align: center;}"
       "QProgressBar::chunk {background: #2e9e3f;}")


class Window(QDialog):
    """Download status, speed limiter and what to do at the end; details of the connections below."""

    def __init__(self, item, pause, resume, closed, set_limit=lambda key, kbs: None):
        super().__init__(None, Qt.Window)
        self.key, self.closed, self.seen_running, self.running = item["id"], closed, False, False
        self.item = item
        self.setWindowTitle(tr("Progress") + " - SI Downloader")
        self.setWindowIcon(icons.icon("add"))
        self.resize(620, 560)
        layout = QVBoxLayout(self)
        self.pages = QTabWidget()
        layout.addWidget(self.pages)

        status = QWidget()
        form = QFormLayout(status)
        self.name, self.address = QLabel(), QLineEdit()
        self.name.setTextFormat(Qt.PlainText)  # names come from websites
        self.name.setWordWrap(True)
        self.address.setReadOnly(True)
        self.address.setFrame(False)
        self.address.setAccessibleName(tr("Address"))
        form.addRow(self.name)
        form.addRow(self.address)
        self.facts = {}
        for key, title in (("status", "Status"), ("size", "File size"), ("done", "Downloaded"),
                           ("rate", "Transfer rate"), ("left", "Time left"), ("resume", "Resume capability")):
            value = QLabel()
            value.setTextFormat(Qt.PlainText)
            value.setWordWrap(True)
            value.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
            form.addRow(tr(title), value)
            self.facts[key] = value
        self.pages.addTab(status, tr("Download status"))

        limiter = QWidget()
        inside = QVBoxLayout(limiter)
        own = QHBoxLayout()
        label = QLabel(tr("Speed limit KB/s (0 = none)"))
        self.limit = QLineEdit(str(item.get("limit", 0)))
        self.limit.setValidator(QIntValidator(0, 10_000_000, self))
        self.limit.setMaximumWidth(100)
        label.setBuddy(self.limit)

        def apply_limit():
            if self.limit.text().isdigit():
                set_limit(self.key, int(self.limit.text()))

        self.limit.returnPressed.connect(apply_limit)
        self.set_button = QPushButton(tr("Set"))
        self.set_button.setAutoDefault(False)
        self.set_button.clicked.connect(apply_limit)
        for part in (label, self.limit, self.set_button):
            own.addWidget(part)
        own.addStretch()
        inside.addLayout(own)
        self.graph = Graph()
        inside.addWidget(self.graph)
        inside.addStretch()
        self.pages.addTab(limiter, tr("Speed limiter"))

        after = QWidget()
        inside = QVBoxLayout(after)
        for text, field, value, when in (("Tell me when a download finishes", "silent", not item.get("silent"), False),
                                         ("Exit SI Downloader when done", "quit", bool(item.get("quit")), True)):
            box = QCheckBox(tr(text))
            box.setChecked(value)
            box.toggled.connect(lambda on, field=field, when=when: item.__setitem__(field, on if when else not on))
            inside.addWidget(box)
        inside.addStretch()
        self.pages.addTab(after, tr("Options on completion"))

        self.bar = QProgressBar()
        self.bar.setAccessibleName(tr("Progress"))
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet(BAR)
        layout.addWidget(self.bar)

        buttons = QHBoxLayout()
        self.details_button = QPushButton()
        self.stop_button = QPushButton()
        cancel = QPushButton(tr("Cancel"))
        for button in (self.details_button, self.stop_button, cancel):
            button.setAutoDefault(False)
        self.details_button.clicked.connect(lambda: self.show_details(self.details.isHidden()))
        self.stop_button.clicked.connect(lambda: (pause if self.running else resume)(self.key))
        cancel.clicked.connect(lambda: (pause(self.key), self.close()))
        buttons.addWidget(self.details_button)
        buttons.addStretch()
        buttons.addWidget(self.stop_button)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

        self.details = QWidget()
        below = QVBoxLayout(self.details)
        below.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.details, 1)
        self.segments = Segments() if item["kind"] in ("file", "video") else None
        if self.segments:
            caption = QLabel(tr("Start positions and download progress by connections"))
            caption.setAlignment(Qt.AlignCenter)
            below.addWidget(caption)
            below.addWidget(self.segments)
        book = QTabWidget()
        below.addWidget(book, 1)
        self.tables = {}
        for name in KINDS.get(item["kind"], []):
            title, columns, _ = TABS[name]
            self.tables[name] = table_of(columns, title)
            book.addTab(self.tables[name], tr(title))
        self.map = None
        if item["kind"] == "torrent":
            self.map = Pieces()
            book.addTab(self.map, tr("Pieces"))
        self.show_details(True)
        self.show_buttons()

    def show_details(self, on):
        if on == self.details.isHidden():
            self.details.setVisible(on)
            if self.isVisible():
                self.resize(self.width(), 560 if on else self.minimumSizeHint().height())
        self.details_button.setText(tr("<< Hide details") if on else tr("Show details >>"))

    def show_buttons(self):
        self.stop_button.setText(tr("Pause") if self.running else tr("Resume"))

    def done(self, result):  # Esc and the close button both end up here
        super().done(result)
        self.closed(self.key)

    def show_item(self, item, status, detail):
        running = self.running = item["run"] is not None
        self.seen_running = self.seen_running or running
        self.show_buttons()
        found = re.match(r"\s*(\d+(?:\.\d+)?)%", item["progress"] or "")
        share = 100 if item["status"] == "Done" else float(found.group(1)) if found else 0
        self.bar.setValue(int(share))
        name = item["name"] or hidden(item["url"])
        if share:  # "0%" says nothing while the size is still unknown
            self.setWindowTitle(f"{int(share)}% {name[:60]} - SI Downloader")
        self.name.setText(name)
        if self.address.text() != hidden(item["url"]):
            self.address.setText(hidden(item["url"]))
            self.address.setCursorPosition(0)
        size = item["size"] or 0
        detail = detail or {}
        for key, value in (("status", status), ("size", exact_size(size)),
                           ("done", f"{exact_size(size * share / 100)}  ( {share:.0f} % )" if size else ""),
                           ("rate", item["rate"] if running else ""), ("left", item["eta"] if running else ""),
                           ("resume", tr("Yes") if item["kind"] == "torrent" or len(detail.get("connections", ())) > 1
                            else self.facts["resume"].text())):
            self.facts[key].setText(value)
        if running:
            self.graph.add(rate_value(item["rate"]))
        if self.segments:
            if item["status"] == "Done":
                self.segments.set(max(size or 1, 1), [])
            elif detail.get("segments"):
                self.segments.set(*detail["segments"])
        for name, table in self.tables.items():
            if name not in detail:
                continue
            rows = [TABS[name][2](r) for r in detail[name]]
            while table.topLevelItemCount() < len(rows):
                table.addTopLevelItem(QTreeWidgetItem())
            while table.topLevelItemCount() > len(rows):
                table.takeTopLevelItem(table.topLevelItemCount() - 1)
            for n, values in enumerate(rows):
                row = table.topLevelItem(n)
                for column, value in enumerate(values):
                    if row.text(column) != str(value):
                        row.setText(column, str(value))
        if self.map is not None and detail.get("pieces"):
            self.map.set(detail["pieces"])
