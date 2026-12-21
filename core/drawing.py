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


# ---------------------------------------------------------------- icons

class Ic:
    """Draws one icon in unit coordinates (-0.5 .. 0.5) scaled to size s at (cx, cy)."""

    def __init__(self, pen, cx, cy, s):
        self.p, self.cx, self.cy, self.s = pen, cx, cy, s
        self.sw = max(0.7, min(1.6, s * 0.04))

    def X(self, x):
        return self.cx + x * self.s

    def Y(self, y):
        return self.cy + y * self.s

    def c(self, x, y, r, fill, stroke=True):
        self.p.circle(self.X(x), self.Y(y), r * self.s, fill, stroke, self.sw)

    def e(self, x, y, rx, ry, fill, stroke=True):
        self.p.ellipse(self.X(x), self.Y(y), rx * self.s, ry * self.s, fill, stroke, self.sw)

    def r(self, x, y, w, h, fill, rad=0.0):
        self.p.rect(self.X(x), self.Y(y), w * self.s, h * self.s, fill, True, self.sw, rad * self.s)

    def t(self, pts, fill):
        self.p.poly([(self.X(x), self.Y(y)) for x, y in pts], fill, True, self.sw)

    def l(self, x1, y1, x2, y2, w=1.0):
        self.p.line(self.X(x1), self.Y(y1), self.X(x2), self.Y(y2), self.sw * w)

    def path(self, ops, fill):
        conv_ops = []
        for op in ops:
            if op[0] == "Z":
                conv_ops.append(("Z",))
                continue
            vals = list(op[1:])
            conv = [op[0]]
            for k in range(0, len(vals), 2):
                conv += [self.X(vals[k]), self.Y(vals[k + 1])]
            conv_ops.append(tuple(conv))
        self.p.path(conv_ops, fill, True, self.sw)

    def union(self, shapes, fill):
        """Draw overlapping shapes as one blob with a single outline."""
        for outline in (True, False):
            for sh in shapes:
                x, y = self.X(sh[1]), self.Y(sh[2])
                sw = self.sw * 2
                if sh[0] == "c":
                    self.p.circle(x, y, sh[3] * self.s, fill, outline, sw)
                else:
                    self.p.rect(x, y, sh[3] * self.s, sh[4] * self.s, fill, outline, sw)


def _star(i):
    pts = []
    for k in range(10):
        ang = math.pi / 2 + k * math.pi / 5
        rad = 0.5 if k % 2 == 0 else 0.22
        pts.append((rad * math.cos(ang), rad * math.sin(ang) - 0.03))
    i.t(pts, "yellow")


def _heart(i):
    i.path([("M", 0, -.45), ("C", -.15, -.3, -.5, -.1, -.5, .12), ("C", -.5, .35, -.18, .45, 0, .22),
            ("C", .18, .45, .5, .35, .5, .12), ("C", .5, -.1, .15, -.3, 0, -.45), ("Z",)], "red")


def _fish(i):
    i.t([(.2, 0), (.5, .22), (.5, -.22)], "orange")
    i.e(-.05, 0, .33, .22, "blue")
    i.t([(-.05, .2), (.05, .3), (.12, .18)], "sky")
    i.c(-.22, .06, .04, "ink")


def _flower(i):
    i.l(0, -.15, 0, -.5, 1.6)
    i.e(.1, -.38, .12, .05, "green")
    for k in range(5):
        a = math.pi / 2 + k * 2 * math.pi / 5
        i.c(.22 * math.cos(a), .22 * math.sin(a) + .15, .15, "pink")
    i.c(0, .15, .12, "yellow")


def _apple(i):
    i.l(0, .32, .04, .48, 1.4)
    i.e(.14, .4, .12, .06, "green")
    i.c(0, -.05, .38, "red")
    i.e(-.15, .08, .05, .09, "white", False)


def _car(i):
    i.t([(-.28, .15), (-.15, .38), (.2, .38), (.33, .15)], "sky")
    i.r(-.5, -.18, 1, .33, "blue", .08)
    i.c(-.28, -.2, .12, "ink")
    i.c(.28, -.2, .12, "ink")
    i.c(-.28, -.2, .04, "white", False)
    i.c(.28, -.2, .04, "white", False)


def _bus(i):
    i.r(-.5, -.3, 1, .62, "yellow", .06)
    for k in range(3):
        i.r(-.4 + k * .27, .06, .2, .17, "sky", .02)
    i.l(-.5, -.08, .5, -.08)
    i.c(-.28, -.3, .1, "ink")
    i.c(.28, -.3, .1, "ink")


def _rocket(i):
    i.t([(-.18, -.05), (-.38, -.35), (-.18, -.3)], "coral")
    i.t([(.18, -.05), (.38, -.35), (.18, -.3)], "coral")
    i.t([(-.1, -.3), (0, -.5), (.1, -.3)], "orange")
    i.t([(0, .5), (.18, .2), (.18, -.3), (-.18, -.3), (-.18, .2)], "lavender")
    i.c(0, .08, .09, "sky")


def _tree(i):
    i.r(-.06, -.5, .12, .3, "brown")
    i.t([(-.32, -.15), (0, .2), (.32, -.15)], "green")
    i.t([(-.26, .08), (0, .5), (.26, .08)], "green")


def _sun(i):
    for k in range(8):
        a = k * math.pi / 4
        i.l(.32 * math.cos(a), .32 * math.sin(a), .5 * math.cos(a), .5 * math.sin(a), 1.6)
    i.c(0, 0, .26, "yellow")


def _moon(i):
    i.path([("M", .15, .5), ("C", -.55, .45, -.55, -.45, .15, -.5), ("C", -.2, -.3, -.2, .3, .15, .5), ("Z",)], "yellow")


def _cat(i):
    i.t([(-.36, .12), (-.32, .5), (-.08, .3)], "orange")
    i.t([(.36, .12), (.32, .5), (.08, .3)], "orange")
    i.c(0, -.04, .37, "orange")
    i.c(-.14, .02, .04, "ink")
    i.c(.14, .02, .04, "ink")
    i.t([(-.05, -.08), (.05, -.08), (0, -.15)], "pink")
    i.l(-.38, -.1, -.18, -.12, .8)
    i.l(.38, -.1, .18, -.12, .8)
    i.l(-.38, -.2, -.18, -.16, .8)
    i.l(.38, -.2, .18, -.16, .8)


def _bird(i):
    i.t([(-.3, 0), (-.5, .16), (-.5, -.12)], "blue")
    i.e(0, -.05, .33, .22, "blue")
    i.c(.24, .16, .16, "blue")
    i.t([(.38, .2), (.5, .13), (.38, .08)], "orange")
    i.c(.28, .2, .03, "ink")
    i.e(-.05, -.04, .16, .09, "sky")


def _boat(i):
    i.l(0, -.1, 0, .46, 1.4)
    i.t([(.04, .44), (.04, -.04), (.38, -.04)], "yellow")
    i.t([(-.46, -.1), (.46, -.1), (.3, -.36), (-.3, -.36)], "coral")


def _cloud(i):
    i.union([("c", -.2, -.06, .2), ("c", 0, .08, .26), ("c", .22, -.04, .2), ("r", -.4, -.25, .82, .19)], "sky")


def _house(i):
    i.r(-.35, -.4, .7, .45, "yellow")
    i.t([(-.46, .05), (0, .47), (.46, .05)], "coral")
    i.r(-.07, -.4, .14, .25, "brown")
    i.r(.15, -.2, .14, .14, "sky")


def _balloon(i):
    i.l(0, -.3, .04, -.5, .8)
    i.t([(-.04, -.3), (.04, -.3), (0, -.24)], "coral")
    i.e(0, .08, .27, .36, "coral")
    i.e(-.1, .2, .05, .09, "white", False)


def _bug(i):
    i.c(0, 0, .36, "red")
    i.c(0, .33, .14, "ink")
    i.l(0, .36, 0, -.36)
    i.l(-.06, .45, -.14, .52, .8)
    i.l(.06, .45, .14, .52, .8)
    for x, y in ((-.17, .1), (.17, .1), (-.15, -.17), (.15, -.17)):
        i.c(x, y, .06, "ink")


def _cupcake(i):
    i.union([("c", -.2, .05, .18), ("c", .2, .05, .18), ("c", 0, .2, .2)], "pink")
    i.c(0, .42, .07, "red")
    i.t([(-.34, -.02), (.34, -.02), (.24, -.42), (-.24, -.42)], "yellow")
    i.l(-.12, -.02, -.08, -.42, .8)
    i.l(.12, -.02, .08, -.42, .8)


def _dino(i):
    i.t([(-.2, -.02), (-.5, -.2), (-.2, -.25)], "green")
    i.t([(.1, -.05), (.18, .3), (.38, .26), (.3, -.1)], "green")
    i.e(0, -.1, .3, .2, "green")
    i.c(.3, .3, .14, "green")
    i.c(.34, .33, .03, "ink")
    i.r(-.15, -.44, .1, .2, "green")
    i.r(.1, -.44, .1, .2, "green")
    for x in (-.15, 0, .15):
        i.t([(x - .05, .08), (x, .2), (x + .05, .08)], "orange")


def _planet(i):
    i.c(0, 0, .27, "lavender")
    i.p.ellipse(i.X(0), i.Y(0), .5 * i.s, .12 * i.s, None, True, i.sw * 1.6)


def _whale(i):
    i.t([(.3, -.08), (.5, .2), (.28, .05)], "blue")
    i.e(-.05, -.12, .4, .22, "blue")
    i.c(-.24, -.06, .035, "ink")
    i.l(-.1, .1, -.1, .24, 1.2)
    i.l(-.1, .24, -.19, .32, 1.2)
    i.l(-.1, .24, -.01, .32, 1.2)


def _egg(i):
    i.e(0, 0, .28, .38, "cream")
    for x, y, r in ((-.08, .12, .06), (.1, -.08, .07), (-.06, -.22, .05)):
        i.c(x, y, r, "green")


def _carrot(i):
    for x, a in ((-.1, .1), (0, .14), (.1, .1)):
        i.e(x, .38, .05, a, "green")
    i.t([(-.17, .3), (.17, .3), (0, -.5)], "orange")
    i.l(-.07, .15, .0, .15, .8)
    i.l(.03, -.05, .1, -.05, .8)


def _lemon(i):
    i.e(0, -.02, .42, .28, "yellow")
    i.t([(-.4, .03), (-.5, 0), (-.4, -.03)], "yellow")
    i.t([(.4, .03), (.5, 0), (.4, -.03)], "yellow")
    i.e(.12, .3, .12, .06, "green")


def _castle(i):
    i.r(-.3, -.4, .6, .55, "lavender")
    i.r(-.46, -.4, .2, .72, "lavender")
    i.r(.26, -.4, .2, .72, "lavender")
    i.t([(-.5, .32), (-.36, .5), (-.22, .32)], "coral")
    i.t([(.22, .32), (.36, .5), (.5, .32)], "coral")
    i.r(-.07, -.4, .14, .22, "brown", .05)
    i.r(-.04, .0, .08, .12, "sky")


def _crown(i):
    i.t([(-.45, -.3), (-.45, .2), (-.22, -.02), (0, .3), (.22, -.02), (.45, .2), (.45, -.3)], "yellow")
    i.r(-.45, -.3, .9, .1, "orange")
    for x, y in ((-.45, .22), (0, .33), (.45, .22)):
        i.c(x, y, .05, "red")


ICONS = {
    "star": ("star", "stars", _star), "heart": ("heart", "hearts", _heart),
    "fish": ("fish", "fish", _fish), "flower": ("flower", "flowers", _flower),
    "apple": ("apple", "apples", _apple), "car": ("car", "cars", _car),
    "bus": ("bus", "buses", _bus), "rocket": ("rocket", "rockets", _rocket),
    "tree": ("tree", "trees", _tree), "sun": ("sun", "suns", _sun),
    "moon": ("moon", "moons", _moon), "cat": ("cat", "cats", _cat),
    "bird": ("bird", "birds", _bird), "boat": ("boat", "boats", _boat),
    "cloud": ("cloud", "clouds", _cloud), "house": ("house", "houses", _house),
    "balloon": ("balloon", "balloons", _balloon), "bug": ("bug", "bugs", _bug),
    "cupcake": ("cupcake", "cupcakes", _cupcake), "dino": ("dino", "dinos", _dino),
    "planet": ("planet", "planets", _planet), "whale": ("whale", "whales", _whale),
    "egg": ("egg", "eggs", _egg), "carrot": ("carrot", "carrots", _carrot),
    "lemon": ("lemon", "lemons", _lemon), "castle": ("castle", "castles", _castle),
    "crown": ("crown", "crowns", _crown),
}


def icon_word(name):
    return ICONS[name][0]


def icon_plural(name):
    return ICONS[name][1]


def draw_icon(pen, name, cx, cy, size):
    ICONS[name][2](Ic(pen, cx, cy, size))


# ---------------------------------------------------------------- shapes

SHAPES = ["circle", "square", "triangle", "rectangle", "star", "diamond", "oval", "heart", "hexagon"]
SHAPE_PLURALS = {"circle": "circles", "square": "squares", "triangle": "triangles", "rectangle": "rectangles",
                 "star": "stars", "diamond": "diamonds", "oval": "ovals", "heart": "hearts", "hexagon": "hexagons"}


def draw_shape(pen, name, cx, cy, s, fill="blue", outline_only=False, dash=None, sw=1.4, color=None):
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
