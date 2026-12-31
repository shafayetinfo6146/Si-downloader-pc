"""The classic look: its style sheet, the small drop window and the chooser of columns and buttons."""
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (QDialogButtonBox, QHBoxLayout, QListWidget, QListWidgetItem, QMenu, QPushButton,
                               QVBoxLayout, QWidget)
import icons
from lang import tr

STYLE = """
QToolBar { spacing: 1px; padding: 3px; border-bottom: 1px solid palette(mid); }
QToolBar QToolButton { padding: 3px 5px; border: 1px solid transparent; border-radius: 3px; }
QToolBar QToolButton:hover { border-color: #7da2ce; background: rgba(90, 150, 230, 60); }
QToolBar QToolButton:pressed { background: rgba(90, 150, 230, 110); }
QTreeWidget::item { padding: 2px 0; }
QHeaderView::section { padding: 3px 6px; border: 0; border-right: 1px solid palette(mid);
                       border-bottom: 1px solid palette(mid); background: palette(button); }
QLabel#panelTitle { padding: 3px 6px; font-weight: bold; }
"""


class Arrange(QWidget):
    """A list of things that can be ticked and moved up and down."""

    def __init__(self, entries):  # entries: (key, label, shown)
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.list = QListWidget()
        for key, label, shown in entries:
            entry = QListWidgetItem(label, self.list)
            entry.setData(Qt.UserRole, key)
            entry.setFlags(entry.flags() | Qt.ItemIsUserCheckable)
            entry.setCheckState(Qt.Checked if shown else Qt.Unchecked)
        self.list.setCurrentRow(0)
        row.addWidget(self.list)
        side = QVBoxLayout()
        for text, step in (("Move up", -1), ("Move down", 1)):
            button = QPushButton(tr(text))
            button.setAutoDefault(False)
            button.clicked.connect(lambda _=False, step=step: self.move_row(step))
            side.addWidget(button)
        side.addStretch()
        row.addLayout(side)

    def move_row(self, step):
        at = self.list.currentRow()
        if at >= 0 and 0 <= at + step < self.list.count():
            self.list.insertItem(at + step, self.list.takeItem(at))
            self.list.setCurrentRow(at + step)

    def result(self):
        rows = [self.list.item(n) for n in range(self.list.count())]
        return [(r.data(Qt.UserRole), r.checkState() == Qt.Checked) for r in rows]


class DropBasket(QWidget):
    """A small window that stays on top: drop a link on it, drag it anywhere, double click to open."""

    def __init__(self, main):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.main, self.held, self.speed = main, None, ""
        self.setAcceptDrops(True)
        self.setFixedSize(64, 64)
        self.setAccessibleName("SI Downloader")
        self.setToolTip(tr("Drop a link here"))

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#dbeafe"))
        p.setPen(QPen(QColor("#2563eb"), 2))
        p.drawRect(self.rect().adjusted(1, 1, -1, -1))
        p.drawPixmap(QRect(12, 4, 40, 40), icons.pixmap("add"))
        p.setPen(QColor("#14213d"))
        p.drawText(QRect(0, 45, 64, 16), Qt.AlignCenter, self.speed)

    def show_speed(self, text):
        if text != self.speed:
            self.speed = text
            self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.held = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self.held is not None:
            self.move(event.globalPosition().toPoint() - self.held)

    def mouseReleaseEvent(self, event):
        if self.held is not None:
            self.held = None
            self.main.settings["mini_at"] = [self.x(), self.y()]
            self.main.save_settings()

    def mouseDoubleClickEvent(self, event):
        self.main.bring_up()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        for name in ("add", "stop_all", "options"):
            menu.addAction(self.main.acts[name])
        menu.addAction(tr("Open SI Downloader"), self.main.bring_up)
        menu.addAction(tr("Close"), lambda: self.main.show_basket(False))
        menu.popup(event.globalPos())

    def dragEnterEvent(self, event):
        self.main.dragEnterEvent(event)

    def dropEvent(self, event):
        self.main.dropEvent(event)
