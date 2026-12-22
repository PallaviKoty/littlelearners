"""Small drawing toolkit used by every worksheet activity.

Everything is drawn with ReportLab graphics shapes, so the very same drawing can
be written to a PDF (for printing) and to SVG (for the on-screen preview).
"""

import math

from reportlab.graphics.shapes import Circle, Ellipse, Group, Line, Path, PolyLine, Polygon, Rect, String
from reportlab.lib.colors import HexColor

PALETTE = {
    "coral": "#FF6B5B", "yellow": "#FFC83D", "blue": "#5BB5E8", "mint": "#6FD3A8",
    "lavender": "#B79CF0", "orange": "#FF9F43", "pink": "#FF8FB1", "brown": "#A9744F",
    "green": "#4CAF50", "red": "#E5484D", "cream": "#FFF1C9", "sky": "#CDEBFA",
}
SHAPE_COLOURS = ["coral", "yellow", "blue", "mint", "lavender", "orange", "pink"]


class Style:
    """Colours for one worksheet. colour=False gives a clean black-and-white print."""

    def __init__(self, colour=True, accent="#FF6B5B", tint="#FFF4E6"):
        self.colour = colour
        self.accent = accent if colour else "#000000"
        self.tint = tint if colour else "#FFFFFF"
        self.ink = "#2D3142" if colour else "#000000"
        self.ans = "#D6336C" if colour else "#000000"
        self.guide = "#B8BCC8" if colour else "#9A9A9A"
        self.muted = "#6B7080" if colour else "#444444"
        self.border = "#F3D9B8" if colour else "#888888"


class Pen:
    """Draws onto a Group. mode: None (normal), 'outline' (colouring page) or 'ghost' (faint)."""

    def __init__(self, group, style, mode=None):
        self.g, self.s, self.mode = group, style, mode

    def sub(self, dx=0, dy=0, mode="inherit"):
        group = Group()
        group.translate(dx, dy)
        self.g.add(group)
        return Pen(group, self.s, self.mode if mode == "inherit" else mode)

    def fc(self, fill):
        if fill is None:
            return None
        if fill == "ink":
            return self.s.ink
        if fill == "white":
            return "#FFFFFF"
        if not self.s.colour or self.mode in ("outline", "ghost"):
            return "#FFFFFF"
        return PALETTE.get(fill, fill)

    def _add(self, shape, fill, stroke, sw, dash, color):
        fc = self.fc(fill)
        if not isinstance(shape, (Line, PolyLine)):
            shape.fillColor = HexColor(fc) if fc else None
        line = color or (self.s.guide if self.mode == "ghost" else self.s.ink)
        shape.strokeColor = HexColor(line) if stroke else None
        shape.strokeWidth = sw
        shape.strokeLineJoin = 1
        shape.strokeLineCap = 1
        if dash:
            shape.strokeDashArray = dash
        self.g.add(shape)
        return shape

    def rect(self, x, y, w, h, fill=None, stroke=True, sw=1.2, r=0, dash=None, color=None):
        return self._add(Rect(x, y, w, h, rx=r, ry=r), fill, stroke, sw, dash, color)

    def circle(self, x, y, r, fill=None, stroke=True, sw=1.2, dash=None, color=None):
        return self._add(Circle(x, y, r), fill, stroke, sw, dash, color)

    def ellipse(self, x, y, rx, ry, fill=None, stroke=True, sw=1.2, dash=None, color=None):
        return self._add(Ellipse(x, y, rx, ry), fill, stroke, sw, dash, color)

    def poly(self, pts, fill=None, stroke=True, sw=1.2, dash=None, color=None):
        flat = [v for p in pts for v in p]
        return self._add(Polygon(flat), fill, stroke, sw, dash, color)

    def polyline(self, pts, sw=1.2, dash=None, color=None):
        flat = [v for p in pts for v in p]
        return self._add(PolyLine(flat), None, True, sw, dash, color)

    def line(self, x1, y1, x2, y2, sw=1.2, dash=None, color=None):
        return self._add(Line(x1, y1, x2, y2), None, True, sw, dash, color)

    def path(self, ops, fill=None, stroke=True, sw=1.2, color=None):
        """ops: ('M',x,y) ('L',x,y) ('C',x1,y1,x2,y2,x3,y3) ('Z',)."""
        shape = Path()
        for op in ops:
            if op[0] == "M":
                shape.moveTo(op[1], op[2])
            elif op[0] == "L":
                shape.lineTo(op[1], op[2])
            elif op[0] == "C":
                shape.curveTo(*op[1:])
            else:
                shape.closePath()
        return self._add(shape, fill, stroke, sw, None, color)

    def text(self, x, y, s, size=12, bold=False, anchor="start", color=None):
        t = String(x, y, str(s), fontName="Helvetica-Bold" if bold else "Helvetica",
                   fontSize=size, textAnchor=anchor)
        t.fillColor = HexColor(color or self.s.ink)
        self.g.add(t)
        return t

    def ring(self, x, y, w, h, r=8):
        """Answer ring drawn around something (x, y is the bottom-left corner)."""
        return self.rect(x, y, w, h, None, True, 2.4, r, color=self.s.ans)

    def answer_text(self, x, y, s, size=16, anchor="middle"):
        return self.text(x, y, s, size, True, anchor, self.s.ans)

    def write_box(self, x, y, w, h, dash=True):
        return self.rect(x, y, w, h, "white", True, 1.4, 6, [4, 3] if dash else None)

    def start_dot(self, x, y):
        self.circle(x, y, 5, "green", True, 1)

    def end_flag(self, x, y):
        self.line(x, y - 6, x, y + 8, 1.4)
        self.poly([(x, y + 8), (x + 9, y + 4.5), (x, y + 1)], "red", True, 1)


def grid_positions(n, w, h):
    """Centres for n items in a w x h box, as large as possible. Returns (points, cell_size)."""
    best = None
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        size = min(w / cols, h / rows)
        if best is None or size > best[0] + 1e-9:
            best = (size, cols, rows)
    size, cols, rows = best
    top = h - (h - rows * size) / 2
    pts = []
    for i in range(n):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x0 = (w - in_row * size) / 2
        pts.append((x0 + size * (c + 0.5), top - size * (r + 0.5)))
    return pts, size


# Pictures live in core/cartoon.py; re-exported here so other modules keep importing them from core.drawing.
from core.cartoon import ICONS, Ic, draw_icon, icon_plural, icon_word  # noqa: E402,F401


# ---------------------------------------------------------------- shapes

SHAPES = ["circle", "square", "triangle", "rectangle", "star", "diamond", "oval", "heart", "hexagon"]
SHAPE_PLURALS = {"circle": "circles", "square": "squares", "triangle": "triangles", "rectangle": "rectangles",
                 "star": "stars", "diamond": "diamonds", "oval": "ovals", "heart": "hearts", "hexagon": "hexagons"}


def _shape_body(pen, name, cx, cy, s, fill="blue", outline_only=False, dash=None, sw=1.4, color=None):
    """Draw a basic shape in a box of size s. outline_only gives an empty (traceable) outline."""
    f = None if outline_only else fill
    h = s / 2
    kw = dict(fill=f, sw=sw, dash=dash, color=color)
    if name == "circle":
        pen.circle(cx, cy, h * .9, **kw)
    elif name == "square":
        pen.rect(cx - h * .85, cy - h * .85, h * 1.7, h * 1.7, **kw)
    elif name == "rectangle":
        pen.rect(cx - h, cy - h * .6, s, h * 1.2, **kw)
    elif name == "oval":
        pen.ellipse(cx, cy, h, h * .6, **kw)
    elif name == "triangle":
        pen.poly([(cx - h, cy - h * .8), (cx + h, cy - h * .8), (cx, cy + h * .9)], **kw)
    elif name == "diamond":
        pen.poly([(cx, cy + h), (cx + h * .75, cy), (cx, cy - h), (cx - h * .75, cy)], **kw)
    elif name == "hexagon":
        pen.poly([(cx + h * math.cos(k * math.pi / 3), cy + h * .9 * math.sin(k * math.pi / 3)) for k in range(6)], **kw)
    elif name == "star":
        pts = []
        for k in range(10):
            ang = math.pi / 2 + k * math.pi / 5
            rad = h if k % 2 == 0 else h * .45
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang) - h * .05))
        pen.poly(pts, **kw)
    elif name == "heart":
        k = s
        ops = [("M", cx, cy - .45 * k), ("C", cx - .15 * k, cy - .3 * k, cx - .5 * k, cy - .1 * k, cx - .5 * k, cy + .12 * k),
               ("C", cx - .5 * k, cy + .35 * k, cx - .18 * k, cy + .45 * k, cx, cy + .22 * k),
               ("C", cx + .18 * k, cy + .45 * k, cx + .5 * k, cy + .35 * k, cx + .5 * k, cy + .12 * k),
               ("C", cx + .5 * k, cy - .1 * k, cx + .15 * k, cy - .3 * k, cx, cy - .45 * k), ("Z",)]
        pen.path(ops, f, True, sw, color)

def draw_shape(pen, name, cx, cy, s, fill="blue", outline_only=False, dash=None, sw=1.4, color=None):
    """A basic shape. Filled shapes in colour get a warm outline and a little shine to match the pictures."""
    cartoon = fill is not None and not outline_only and color is None and pen.s.colour and pen.mode is None
    _shape_body(pen, name, cx, cy, s, fill, outline_only, dash, sw, "#7A4B3A" if cartoon else color)
    if cartoon and s >= 16:
        h = s / 2
        dx, dy = {"triangle": (-.2, -.05), "heart": (-.5, .35), "star": (-.18, .3), "diamond": (-.25, .3),
                  "rectangle": (-.5, .25)}.get(name, (-.45, .4))
        shine = pen.ellipse(cx + dx * h, cy + dy * h, h * .2, h * .1, "white", False, 0)
        shine.fillOpacity = .6
