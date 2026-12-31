"""Our own icons, drawn when the program runs, so no picture files are needed."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QTransform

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


def _glossy(c):
    """A colour that is light above and deep below, as a brush."""
    shade = QLinearGradient(0, 4, 0, 60)
    shade.setColorAt(0, QColor(c).lighter(175))
    shade.setColorAt(0.5, QColor(c))
    shade.setColorAt(1, QColor(c).darker(135))
    return shade


def _shape(p, c, path):
    p.save()
    p.setBrush(_glossy(c))
    p.setPen(QPen(QColor(c).darker(170), 2.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(path.simplified())
    p.restore()


def _poly(p, c, *points):
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        path.lineTo(*point)
    path.closeSubpath()
    _shape(p, c, path)


def _round(p, c, x, y, w, h, r=5):
    path = QPainterPath()
    path.addRoundedRect(QRectF(x, y, w, h), r, r)
    _shape(p, c, path)


def _disc(p, c, x, y, d):
    path = QPainterPath()
    path.addEllipse(QRectF(x, y, d, d))
    _shape(p, c, path)


def _mark(p, colour, width, *points):
    p.save()
    p.setPen(QPen(QColor(colour), width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    _line(p, *points)
    p.restore()


def _add(p, c):
    _disc(p, c, 5, 5, 50)  # a globe with a plus on it
    p.save()
    p.setPen(QPen(QColor(255, 255, 255, 170), 2.5))
    p.drawEllipse(QRectF(18, 5, 24, 50))
    _line(p, (6, 30), (54, 30))
    p.restore()
    _disc(p, GREEN, 33, 33, 28)
    _mark(p, "white", 5, (47, 40), (47, 54))
    _mark(p, "white", 5, (40, 47), (54, 47))


def _resume(p, c):
    _poly(p, c, (22, 5), (42, 5), (42, 28), (55, 28), (32, 52), (9, 28), (22, 28))
    _round(p, GREY, 9, 54, 46, 7, 2)


def _stop(p, c):
    _disc(p, c, 6, 6, 52)
    _round(p, "#ffffff", 22, 22, 20, 20, 3)


def _stop_all(p, c):
    for x, y in ((4, 4), (18, 18)):
        _disc(p, c, x, y, 42)
    _round(p, "#ffffff", 31, 31, 16, 16, 2)


def _delete(p, c):
    _poly(p, c, (16, 8), (32, 24), (48, 8), (56, 16), (40, 32), (56, 48), (48, 56), (32, 40), (16, 56), (8, 48),
          (24, 32), (8, 16))


def _clean(p, c):
    _poly(p, "#94a3b8", (13, 18), (51, 18), (46, 59), (18, 59))
    _round(p, "#94a3b8", 9, 10, 46, 8, 3)
    _round(p, "#94a3b8", 24, 3, 16, 8, 3)
    for x in (24, 32, 40):
        _mark(p, "#475569", 3, (x, 26), (x, 50))
    _disc(p, GREEN, 36, 36, 26)
    _mark(p, "white", 5, (42, 49), (47, 54), (56, 44))


def _options(p, c):
    gear = QPainterPath()
    gear.addEllipse(QRectF(12, 12, 40, 40))
    for turn in range(8):
        tooth = QPainterPath()
        tooth.addRoundedRect(QRectF(-6, -29, 12, 14), 3, 3)
        move = QTransform().translate(32, 32).rotate(45 * turn)
        gear = gear.united(move.map(tooth))
    _shape(p, c, gear)
    _disc(p, "#e2e8f0", 23, 23, 18)


def _scheduler(p, c):
    _disc(p, c, 4, 4, 56)
    _disc(p, "#ffffff", 11, 11, 42)
    _mark(p, "#1e293b", 4, (32, 18), (32, 32), (43, 39))


def _start_queue(p, c):
    _round(p, AMBER, 4, 12, 44, 40)
    for y in (22, 32, 42):
        _mark(p, "white", 4, (11, y), (30, y))
    _disc(p, c, 28, 28, 33)
    _poly(p, "#ffffff", (40, 36), (54, 45), (40, 54))


def _stop_queue(p, c):
    _round(p, AMBER, 4, 12, 44, 40)
    for y in (22, 32, 42):
        _mark(p, "white", 4, (11, y), (30, y))
    _disc(p, RED, 28, 28, 33)
    _round(p, "#ffffff", 37, 37, 15, 15, 2)


def _vault(p, c):
    p.drawArc(QRectF(19, 8, 26, 34), 0, 180 * 16)
    _box(p, 12, 28, 40, 28, c, 7)


def _folder(p, c):
    _poly(p, c, (5, 14), (26, 14), (32, 21), (59, 21), (59, 54), (5, 54))
    _poly(p, "#fcd34d", (5, 28), (59, 28), (59, 54), (5, 54))


def _page(p, c):
    """A sheet of paper with a folded corner and a coloured badge: the kind of a file."""
    _poly(p, "#e2e8f0", (10, 4), (41, 4), (54, 17), (54, 60), (10, 60))
    _poly(p, "#94a3b8", (41, 4), (54, 17), (41, 17))
    _round(p, c, 4, 30, 42, 24, 5)


def _video(p, c):
    _page(p, c)
    _poly(p, "#ffffff", (19, 35), (34, 42), (19, 49))


def _music(p, c):
    _page(p, c)
    _mark(p, "white", 3.5, (22, 48), (22, 35), (34, 33), (34, 46))
    p.save()
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("white"))
    p.drawEllipse(QRectF(15, 45, 9, 7))
    p.drawEllipse(QRectF(27, 43, 9, 7))
    p.restore()


def _program(p, c):
    _page(p, c)
    for x in (16, 27):
        for y in (33, 43):
            _box(p, x, y, 8, 8, "white", 1)


def _zip(p, c):
    for y, colour in ((8, "#dc2626"), (23, "#16a34a"), (38, "#2563eb")):
        _round(p, colour, 9, y, 46, 17, 3)
    _round(p, c, 26, 4, 12, 56, 2)
    _round(p, "#e2e8f0", 22, 26, 20, 13, 3)


def _document(p, c):
    _page(p, c)
    for y in (37, 43, 49):
        _mark(p, "white", 3, (12, y), (38, y))


def _other(p, c):
    _page(p, c)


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
    "add": (_add, BLUE), "resume": (_resume, GREEN), "stop": (_stop, AMBER), "stop_all": (_stop_all, "#ea580c"),
    "delete": (_delete, RED), "clean": (_clean, RED), "options": (_options, "#64748b"), "scheduler": (_scheduler, BLUE),
    "start_queue": (_start_queue, GREEN), "stop_queue": (_stop_queue, AMBER), "vault": (_vault, VIOLET),
    "folder": (_folder, AMBER), "video": (_video, RED), "music": (_music, VIOLET), "program": (_program, BLUE),
    "zip": (_zip, "#b45309"), "other": (_other, GREY), "document": (_document, BLUE), "torrent": (_torrent, RED), "done": (_done, GREEN),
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
