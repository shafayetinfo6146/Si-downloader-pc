"""Our own icons, drawn when the program runs, so no picture files are needed."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF

VIOLET, GREEN, RED, AMBER, BLUE, GREY = "#7c3aed", "#16a34a", "#dc2626", "#d97706", "#2563eb", "#6b7280"


def _line(p, *points):
    p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def _solid(p, colour, *points):
    p.save()
    p.setBrush(QColor(colour))
    p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    p.restore()


def _box(p, x, y, w, h, colour=None, r=4):
    p.save()
    if colour:
        p.setBrush(QColor(colour))
        p.setPen(Qt.NoPen)
    p.drawRoundedRect(QRectF(x, y, w, h), r, r)
    p.restore()


def _add(p, c):
    _box(p, 6, 6, 52, 52, c, 14)
    p.setPen(QPen(QColor("white"), 7, Qt.SolidLine, Qt.RoundCap))
    _line(p, (32, 18), (32, 46))
    _line(p, (18, 32), (46, 32))


def _resume(p, c): _solid(p, c, (18, 10), (54, 32), (18, 54))


def _stop(p, c): _box(p, 14, 14, 36, 36, c, 6)


def _stop_all(p, c):
    p.drawEllipse(QRectF(7, 7, 50, 50))
    _box(p, 22, 22, 20, 20, c)


def _delete(p, c):
    p.setPen(QPen(QColor(c), 9, Qt.SolidLine, Qt.RoundCap))
    _line(p, (17, 17), (47, 47))
    _line(p, (47, 17), (17, 47))


def _clean(p, c):
    _line(p, (10, 20), (54, 20))
    _line(p, (24, 20), (24, 10), (40, 10), (40, 20))
    _line(p, (16, 20), (20, 56), (44, 56), (48, 20))
    _line(p, (24, 38), (30, 45), (41, 31))


def _options(p, c):
    p.save()
    p.translate(32, 32)
    for _ in range(8):
        _box(p, -5, -29, 10, 12, c, 3)
        p.rotate(45)
    p.restore()
    p.setPen(QPen(QColor(c), 10))
    p.drawEllipse(QRectF(17, 17, 30, 30))


def _scheduler(p, c):
    p.drawEllipse(QRectF(8, 8, 48, 48))
    _line(p, (32, 18), (32, 33), (43, 39))


def _start_queue(p, c):
    _solid(p, c, (10, 14), (32, 32), (10, 50))
    _solid(p, c, (32, 14), (54, 32), (32, 50))


def _stop_queue(p, c):
    _box(p, 15, 12, 12, 40, c)
    _box(p, 37, 12, 12, 40, c)


def _vault(p, c):
    p.drawArc(QRectF(19, 8, 26, 34), 0, 180 * 16)
    _box(p, 12, 28, 40, 28, c, 7)


def _folder(p, c):
    path = QPainterPath(QPointF(8, 16))
    for x, y in [(26, 16), (32, 23), (56, 23), (56, 52), (8, 52)]:
        path.lineTo(x, y)
    path.closeSubpath()
    p.fillPath(path, QColor(c))


def _video(p, c):
    _box(p, 7, 13, 50, 38, c, 7)
    _solid(p, "white", (26, 22), (44, 32), (26, 42))


def _music(p, c):
    _line(p, (24, 46), (24, 14), (50, 9), (50, 41))
    p.setBrush(QColor(c))
    p.drawEllipse(QRectF(10, 40, 14, 12))
    p.drawEllipse(QRectF(36, 35, 14, 12))


def _program(p, c):
    for x in (10, 36):
        for y in (10, 36):
            _box(p, x, y, 18, 18, c)


def _zip(p, c):
    _box(p, 14, 7, 36, 50)
    for y in range(12, 40, 8):
        _box(p, 27, y, 6, 4, c, 1)
        _box(p, 33, y + 4, 6, 4, c, 1)
    _box(p, 27, 43, 12, 9, c, 2)


def _document(p, c):
    _line(p, (14, 7), (40, 7), (50, 18), (50, 57), (14, 57), (14, 7))
    for y in (26, 36, 46):
        _line(p, (22, y), (42, y))


def _done(p, c):
    p.drawEllipse(QRectF(7, 7, 50, 50))
    _line(p, (19, 33), (28, 42), (46, 23))


def _torrent(p, c):
    p.setPen(QPen(QColor(c), 12, Qt.SolidLine, Qt.FlatCap))
    path = QPainterPath(QPointF(16, 10))
    path.lineTo(16, 32)
    path.arcTo(QRectF(16, 16, 32, 34), 180, 180)
    path.lineTo(48, 10)
    p.drawPath(path)


DRAW = {
    "add": (_add, VIOLET), "resume": (_resume, GREEN), "stop": (_stop, AMBER), "stop_all": (_stop_all, AMBER),
    "delete": (_delete, RED), "clean": (_clean, RED), "options": (_options, GREY), "scheduler": (_scheduler, BLUE),
    "start_queue": (_start_queue, GREEN), "stop_queue": (_stop_queue, AMBER), "vault": (_vault, VIOLET),
    "folder": (_folder, AMBER), "video": (_video, RED), "music": (_music, VIOLET), "program": (_program, BLUE),
    "zip": (_zip, AMBER), "document": (_document, BLUE), "torrent": (_torrent, RED), "done": (_done, GREEN),
}


def pixmap(name, size=64):
    draw, colour = DRAW[name]
    picture = QPixmap(size, size)
    picture.fill(Qt.transparent)
    p = QPainter(picture)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 64, size / 64)
    p.setPen(QPen(QColor(colour), 5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    draw(p, colour)
    p.end()
    return picture


def icon(name):
    return QIcon(pixmap(name))
