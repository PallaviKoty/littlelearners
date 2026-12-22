"""Cartoon picture library: round, friendly characters and objects with faces, blush, shine and warm outlines.

Each picture is drawn in unit coordinates (-0.5 .. 0.5, y up) scaled to the requested size. Decorations
(blush, shine) are skipped for black-and-white printing and colouring pages, which keep plain ink outlines.
"""

import math

OUTLINE = "#7A4B3A"
EYE = "#3B2A2A"
GREEN, LEAF = "#6BCB77", "#5CC46B"
CREAM = "#FFF1C9"


class Ic:
    """Draws one picture centred at (cx, cy) with size s."""

    def __init__(self, pen, cx, cy, s):
        self.p, self.cx, self.cy, self.s = pen, cx, cy, s
        self.sw = max(0.8, min(2.0, s * 0.05))
        self.deco = pen.s.colour and pen.mode is None
        self.ol = OUTLINE if self.deco else None
        self.big = s >= 16

    def X(self, x):
        return self.cx + x * self.s

    def Y(self, y):
        return self.cy + y * self.s

    # basic shapes (all with the warm outline)
    def c(self, x, y, r, fill, stroke=True):
        self.p.circle(self.X(x), self.Y(y), r * self.s, fill, stroke, self.sw, color=self.ol)

    def e(self, x, y, rx, ry, fill, stroke=True):
        self.p.ellipse(self.X(x), self.Y(y), rx * self.s, ry * self.s, fill, stroke, self.sw, color=self.ol)

    def r(self, x, y, w, h, fill, rad=0.0):
        self.p.rect(self.X(x), self.Y(y), w * self.s, h * self.s, fill, True, self.sw, rad * self.s, color=self.ol)

    def t(self, pts, fill):
        self.p.poly([(self.X(x), self.Y(y)) for x, y in pts], fill, True, self.sw, color=self.ol)

    def l(self, x1, y1, x2, y2, w=1.0, color=None):
        self.p.line(self.X(x1), self.Y(y1), self.X(x2), self.Y(y2), self.sw * w, color=color or self.ol)

    def path(self, ops, fill, stroke=True):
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
        self.p.path(conv_ops, fill, stroke, self.sw, color=self.ol)

    def union(self, shapes, fill):
        """Draw overlapping shapes as one blob with a single outline."""
        for outline in (True, False):
            for sh in shapes:
                x, y = self.X(sh[1]), self.Y(sh[2])
                sw = self.sw * 2
                if sh[0] == "c":
                    self.p.circle(x, y, sh[3] * self.s, fill, outline, sw, color=self.ol)
                else:
                    self.p.rect(x, y, sh[3] * self.s, sh[4] * self.s, fill, outline, sw, color=self.ol)

    # soft details
    def tint(self, x, y, rx, ry, color, opacity=1.0):
        """A soft, outline-free patch (belly, cheek, shine). Only in full-colour prints."""
        if self.deco and self.big:
            shape = self.p.ellipse(self.X(x), self.Y(y), rx * self.s, ry * self.s, color, False, 0)
            shape.fillOpacity = opacity

    def glow(self, x, y, rx, ry, opacity=0.6):
        self.tint(x, y, rx, ry, "#FFFFFF", opacity)

    def blush(self, x, y, k=1.0):
        self.tint(x, y, .055 * k, .035 * k, "#FF7A93", .55)

    def eye(self, x, y, r=.045):
        if not self.big:
            return
        self.p.circle(self.X(x), self.Y(y), r * self.s, EYE if self.deco else "ink", False, 0)
        self.p.circle(self.X(x + r * .35), self.Y(y + r * .4), r * .38 * self.s, "white", False, 0)

    def shut_eye(self, x, y, w=.05):
        if self.big:
            self.arc(x - w, y - w * .3, x + w, y - w * .3, w * 1.6)

    def arc(self, x1, y1, x2, y2, bulge):
        """A line curving upward (bulge > 0) or downward (bulge < 0)."""
        self.path([("M", x1, y1), ("C", x1, y1 + bulge, x2, y2 + bulge, x2, y2)], None, True)

    def smile(self, x, y, w=.07, d=.05, open_mouth=True):
        if not self.big:
            return
        if open_mouth and self.s >= 26:
            self.path([("M", x - w, y), ("L", x + w, y), ("C", x + w * .8, y - d * 2.2, x - w * .8, y - d * 2.2, x - w, y),
                       ("Z",)], "#D9485A")
        else:
            self.path([("M", x - w, y), ("C", x - w * .6, y - d * 1.8, x + w * .6, y - d * 1.8, x + w, y)], None, True)

    def face(self, x, y, k=1.0, mouth=True):
        """Two eyes, a smile and rosy cheeks centred at (x, y); k scales the face."""
        self.eye(x - .12 * k, y + .03 * k, .045 * k)
        self.eye(x + .12 * k, y + .03 * k, .045 * k)
        if mouth:
            self.smile(x, y - .07 * k, .07 * k, .045 * k)
        self.blush(x - .2 * k, y - .04 * k, k)
        self.blush(x + .2 * k, y - .04 * k, k)


def _star(i):
    pts = []
    for k in range(10):
        ang = math.pi / 2 + k * math.pi / 5
        rad = .5 if k % 2 == 0 else .26
        pts.append((rad * math.cos(ang), rad * math.sin(ang) - .03))
    i.t(pts, "#FFD23F")
    i.glow(-.1, .17, .06, .03)
    i.face(0, -.04, .8)


def _heart(i):
    i.path([("M", 0, -.45), ("C", -.15, -.3, -.5, -.1, -.5, .12), ("C", -.5, .35, -.18, .45, 0, .22),
            ("C", .18, .45, .5, .35, .5, .12), ("C", .5, -.1, .15, -.3, 0, -.45), ("Z",)], "#FF6B8A")
    i.glow(-.28, .2, .07, .04)
    i.face(0, .02, 1)


def _fish(i):
    i.t([(.18, 0), (.5, .24), (.5, -.24)], "#FF9F43")
    i.e(-.05, 0, .34, .24, "#5BB5E8")
    i.tint(-.05, -.13, .24, .08, "#E6F5FD", .9)
    i.t([(-.05, .2), (.05, .34), (.14, .18)], "#2E9BD6")
    i.l(.08, .14, .08, -.14, .8)
    i.glow(-.12, .13, .1, .03)
    i.eye(-.2, .05, .05)
    i.smile(-.27, -.07, .045, .03, False)
    i.blush(-.15, -.06)


def _flower(i):
    i.r(-.03, -.5, .06, .4, LEAF)
    i.e(.13, -.36, .14, .06, LEAF)
    for k in range(5):
        a = math.pi / 2 + k * 2 * math.pi / 5
        i.c(.22 * math.cos(a), .22 * math.sin(a) + .15, .15, "#FF8FB1")
    i.c(0, .15, .13, "#FFD23F")
    i.face(0, .15, .6)


def _apple(i):
    i.l(0, .3, .03, .46, 1.6)
    i.e(.15, .4, .13, .06, LEAF)
    i.union([("c", -.13, -.04, .3), ("c", .13, -.04, .3)], "#EF4B4B")
    i.glow(-.24, .1, .05, .1)
    i.face(0, -.06, 1)


def _car(i):
    i.t([(-.28, .15), (-.15, .38), (.2, .38), (.33, .15)], "#CDEBFA")
    i.l(.03, .15, .03, .38, .8)
    i.r(-.5, -.18, 1, .33, "#FF6B5B", .1)
    i.glow(-.15, .09, .22, .025)
    i.c(.43, .0, .05, "#FFE08A")
    for x in (-.28, .28):
        i.c(x, -.2, .12, "#4A4A5A")
        i.c(x, -.2, .05, "#E6E6EE", False)


def _bus(i):
    i.r(-.5, -.3, 1, .62, "#FFC83D", .08)
    for k in range(3):
        i.r(-.4 + k * .27, .06, .2, .17, "#CDEBFA", .03)
    i.l(-.5, -.08, .5, -.08)
    i.glow(-.2, .27, .24, .02)
    for x in (-.28, .28):
        i.c(x, -.3, .1, "#4A4A5A")
        i.c(x, -.3, .04, "#E6E6EE", False)


def _rocket(i):
    i.t([(-.1, -.3), (0, -.5), (.1, -.3)], "#FFC83D")
    i.t([(-.17, -.05), (-.38, -.35), (-.17, -.3)], "#FF6B5B")
    i.t([(.17, -.05), (.38, -.35), (.17, -.3)], "#FF6B5B")
    i.path([("M", 0, .5), ("C", .22, .3, .2, -.1, .17, -.3), ("L", -.17, -.3), ("C", -.2, -.1, -.22, .3, 0, .5), ("Z",)],
           "#F4F6FA")
    i.path([("M", 0, .5), ("C", .1, .4, .15, .32, .17, .26), ("L", -.17, .26), ("C", -.15, .32, -.1, .4, 0, .5),
            ("Z",)], "#FF6B5B")
    i.c(0, .05, .1, "#5BB5E8")
    i.glow(-.03, .08, .03, .03, .8)


def _tree(i):
    i.r(-.07, -.5, .14, .34, "#A9744F")
    i.union([("c", -.2, -.04, .2), ("c", .2, -.04, .2), ("c", 0, .27, .23), ("c", 0, .03, .26)], GREEN)
    i.glow(-.14, .3, .07, .04)
    for x, y in ((.1, .12), (-.14, -.04), (.2, -.06)):
        i.c(x, y, .035, "#EF4B4B")


def _sun(i):
    for k in range(8):
        a = k * math.pi / 4
        i.l(.34 * math.cos(a), .34 * math.sin(a), .5 * math.cos(a), .5 * math.sin(a), 2.0, "#FF9F43" if i.deco else None)
    i.c(0, 0, .27, "#FFD23F")
    i.shut_eye(-.1, .04)
    i.shut_eye(.1, .04)
    i.smile(0, -.07, .07, .05)
    i.blush(-.17, -.04)
    i.blush(.17, -.04)


def _moon(i):
    i.path([("M", .2, .5), ("C", -.6, .45, -.6, -.45, .2, -.5), ("C", -.05, -.3, -.05, .3, .2, .5), ("Z",)], "#FFD23F")
    i.glow(-.33, .2, .03, .08)
    i.shut_eye(-.3, .05, .04)
    i.shut_eye(-.14, .05, .04)
    i.smile(-.22, -.05, .05, .035)
    i.blush(-.34, -.03, .8)
    i.blush(-.1, -.03, .8)


def _cat(i):
    i.t([(-.36, .12), (-.32, .5), (-.08, .3)], "#FF9F43")
    i.t([(.36, .12), (.32, .5), (.08, .3)], "#FF9F43")
    i.t([(-.3, .2), (-.28, .4), (-.16, .3)], "#FFB6C8")
    i.t([(.3, .2), (.28, .4), (.16, .3)], "#FFB6C8")
    i.c(0, -.04, .37, "#FF9F43")
    for x in (-.1, 0, .1):
        i.l(x, .3, x * .8, .2, .8)
    i.tint(0, -.17, .14, .09, CREAM, 1)
    i.eye(-.15, .04, .055)
    i.eye(.15, .04, .055)
    i.t([(-.04, -.07), (.04, -.07), (0, -.12)], "#FF8FB1")
    i.smile(-.04, -.15, .04, .03, False)
    i.smile(.04, -.15, .04, .03, False)
    i.blush(-.25, -.1)
    i.blush(.25, -.1)
    for sgn in (-1, 1):
        i.l(sgn * .4, -.1, sgn * .2, -.12, .7)
        i.l(sgn * .4, -.2, sgn * .2, -.16, .7)


def _bird(i):
    i.t([(-.3, 0), (-.5, .14), (-.5, -.14)], "#3FA3DA")
    i.l(-.05, -.3, -.05, -.44, 1.2, "#FF9F43" if i.deco else None)
    i.l(.1, -.3, .1, -.44, 1.2, "#FF9F43" if i.deco else None)
    i.e(0, -.05, .33, .26, "#6EC1F0")
    i.tint(.02, -.15, .2, .1, "#E6F5FD", .95)
    i.e(-.1, -.02, .17, .1, "#3FA3DA")
    i.c(.2, .16, .17, "#6EC1F0")
    i.t([(.34, .19), (.5, .12), (.34, .07)], "#FF9F43")
    i.eye(.24, .2, .04)
    i.blush(.17, .09, .8)
    i.glow(.14, .27, .05, .025)


def _boat(i):
    i.t([(-.46, -.1), (.46, -.1), (.3, -.36), (-.3, -.36)], "#FF6B5B")
    i.l(0, -.1, 0, .46, 1.4)
    i.t([(.04, .44), (.04, -.04), (.38, -.04)], "#FFD23F")
    i.t([(-.04, .3), (-.04, -.04), (-.3, -.04)], CREAM)
    i.t([(0, .48), (.13, .43), (0, .38)], "#EF4B4B")
    i.c(0, -.23, .05, "#CDEBFA")
    i.e(0, -.4, .5, .08, "#9AD8F5")


def _cloud(i):
    i.union([("c", -.2, -.06, .2), ("c", 0, .08, .26), ("c", .22, -.04, .2), ("r", -.4, -.25, .82, .19)], "#E6F5FD")
    i.glow(-.12, .2, .09, .04, .9)
    i.face(0, -.04, 1)


def _house(i):
    i.r(.18, .16, .1, .22, "#A9744F")
    i.r(-.35, -.4, .7, .45, "#FFE9B0")
    i.t([(-.46, .05), (0, .47), (.46, .05)], "#FF6B5B")
    i.r(-.07, -.4, .14, .26, "#A9744F", .05)
    i.c(.03, -.28, .02, "#FFD23F")
    for x in (-.3, .17):
        i.r(x, -.2, .14, .14, "#CDEBFA", .02)
        i.l(x + .07, -.2, x + .07, -.06, .6)
    i.glow(-.12, .2, .12, .025)


def _balloon(i):
    i.path([("M", 0, -.3), ("C", .08, -.37, -.08, -.43, 0, -.5)], None, True)
    i.e(0, .08, .27, .36, "#FF6B5B")
    i.t([(-.05, -.3), (.05, -.3), (0, -.23)], "#EF4B4B")
    i.glow(-.12, .24, .06, .11)
    i.face(0, .06, 1)


def _bug(i):
    for sgn in (-1, 1):
        i.l(sgn * .06, .45, sgn * .16, .53, .8)
    i.c(0, .33, .15, "#3B3341")
    i.c(0, 0, .36, "#EF4B4B")
    i.l(0, .36, 0, -.36)
    for x, y in ((-.18, .1), (.18, .1), (-.15, -.17), (.15, -.17)):
        i.c(x, y, .06, "#3B3341", False)
    i.eye(-.06, .35, .035)
    i.eye(.06, .35, .035)
    i.glow(-.22, .2, .06, .04)


def _cupcake(i):
    i.t([(-.34, -.02), (.34, -.02), (.24, -.42), (-.24, -.42)], "#6FD3A8")
    for x in (-.12, .12):
        i.l(x, -.02, x * .7, -.42, .7)
    i.union([("c", -.2, .05, .18), ("c", .2, .05, .18), ("c", 0, .2, .2)], "#FF8FB1")
    i.c(0, .42, .07, "#EF4B4B")
    for x, y, a in ((-.18, .1, 20), (.15, .15, -30), (0, .06, 60), (.28, .03, 10)):
        i.l(x - .02, y, x + .02, y + .02, 1.0, "#FFFFFF" if i.deco else None)
    i.glow(-.12, .24, .07, .04)
    i.face(0, -.2, .75)


def _dino(i):
    i.t([(-.2, -.02), (-.5, -.2), (-.2, -.25)], GREEN)
    for x in (-.15, .1):
        i.r(x, -.46, .12, .24, GREEN, .05)
    i.e(0, -.1, .3, .2, GREEN)
    i.tint(.0, -.17, .2, .1, "#E8F5C0", 1)
    i.t([(.1, -.05), (.18, .3), (.38, .26), (.3, -.1)], GREEN)
    i.c(.3, .3, .15, GREEN)
    for x in (-.15, 0, .15):
        i.t([(x - .05, .08), (x, .2), (x + .05, .08)], "#FF9F43")
    for x, y in ((-.15, -.05), (.12, -.02), (-.02, -.13)):
        i.tint(x, y, .03, .03, "#4FAF5D", 1)
    i.eye(.34, .34, .04)
    i.smile(.37, .26, .05, .03)
    i.blush(.25, .27, .8)
    i.glow(.24, .39, .05, .025)


def _planet(i):
    i.c(0, 0, .27, "#B79CF0")
    i.glow(-.12, .15, .05, .03)
    i.face(0, -.02, .8)
    i.p.ellipse(i.X(0), i.Y(0), .5 * i.s, .12 * i.s, None, True, i.sw * 1.6, color="#FFC83D" if i.deco else None)


def _whale(i):
    i.t([(.3, -.08), (.5, .2), (.28, .05)], "#5BB5E8")
    i.e(-.05, -.12, .4, .22, "#5BB5E8")
    i.tint(-.05, -.22, .32, .07, "#E6F5FD", 1)
    for dx in (-.07, .0, .07):
        i.l(-.1, .1, -.1 + dx * 2, .26, 1.4, "#9AD8F5" if i.deco else None)
    i.glow(-.18, -.02, .12, .03)
    i.eye(-.24, -.08, .045)
    i.smile(-.3, -.17, .06, .035, False)
    i.blush(-.2, -.15)


def _egg(i):
    i.e(0, 0, .28, .38, CREAM)
    for x, y, r in ((-.1, .22, .05), (.12, .17, .045), (.19, -.22, .05), (-.18, -.24, .045)):
        i.c(x, y, r, GREEN, False)
    i.glow(-.12, .1, .04, .09)
    i.face(0, -.04, .8)


def _carrot(i):
    for x, a in ((-.1, .1), (0, .14), (.1, .1)):
        i.e(x, .38, .05, a, LEAF)
    i.t([(-.17, .3), (.17, .3), (0, -.5)], "#FF9F43")
    i.l(-.12, -.0, -.04, -.0, .7)
    i.l(.04, -.2, .1, -.2, .7)
    i.glow(-.1, .2, .025, .07)
    i.face(0, .12, .55)


def _lemon(i):
    i.t([(-.4, .03), (-.5, 0), (-.4, -.03)], "#FFE066")
    i.t([(.4, .03), (.5, 0), (.4, -.03)], "#FFE066")
    i.e(0, -.02, .42, .28, "#FFE066")
    i.e(.12, .3, .13, .06, LEAF)
    i.glow(-.18, .1, .1, .04)
    i.face(0, -.04, 1)


def _castle(i):
    i.r(-.3, -.4, .6, .55, "#B79CF0")
    i.r(-.46, -.4, .2, .72, "#B79CF0")
    i.r(.26, -.4, .2, .72, "#B79CF0")
    i.l(-.4, .4, -.4, .5, 1.0)
    i.t([(-.5, .32), (-.36, .52), (-.22, .32)], "#FF6B5B")
    i.t([(.22, .32), (.36, .52), (.5, .32)], "#FF6B5B")
    i.r(-.07, -.4, .14, .22, "#A9744F", .05)
    i.r(-.04, .0, .08, .12, "#CDEBFA")
    for x in (-.4, .32):
        i.r(x, .08, .08, .1, "#CDEBFA")
    i.glow(-.38, .0, .02, .14)


def _crown(i):
    i.t([(-.45, -.3), (-.45, .2), (-.22, -.02), (0, .3), (.22, -.02), (.45, .2), (.45, -.3)], "#FFD23F")
    i.r(-.45, -.3, .9, .1, "#FF9F43")
    for x, y, col in ((-.45, .22, "#EF4B4B"), (0, .33, "#5BB5E8"), (.45, .22, "#6FD3A8")):
        i.c(x, y, .055, col)
    i.glow(-.3, -.05, .08, .03)
    i.c(0, -.1, .05, "#EF4B4B")


def _bear(i):
    for sgn in (-1, 1):
        i.c(sgn * .28, .3, .13, "#B9824F")
        i.c(sgn * .28, .3, .06, "#E9B994", False)
    i.c(0, -.02, .37, "#B9824F")
    i.tint(0, -.12, .16, .12, "#F3D3B0", 1)
    i.eye(-.14, .06, .05)
    i.eye(.14, .06, .05)
    i.e(0, -.05, .05, .035, "#4A3428")
    i.smile(0, -.14, .06, .035)
    i.blush(-.25, -.08)
    i.blush(.25, -.08)
    i.glow(-.2, .22, .06, .03)


def _fox(i):
    for sgn in (-1, 1):
        i.t([(sgn * .34, .1), (sgn * .3, .5), (sgn * .06, .3)], "#FF8A3D")
        i.t([(sgn * .28, .2), (sgn * .27, .38), (sgn * .16, .29)], "#4A3428")
    i.c(0, -.04, .35, "#FF8A3D")
    i.path([("M", -.34, -.05), ("C", -.25, -.25, -.1, -.34, 0, -.37), ("C", .1, -.34, .25, -.25, .34, -.05),
            ("C", .15, -.14, -.15, -.14, -.34, -.05), ("Z",)], "#FFF6EA")
    i.eye(-.15, .06, .05)
    i.eye(.15, .06, .05)
    i.c(0, -.3, .035, "#4A3428")
    i.smile(0, -.2, .06, .03, False)
    i.blush(-.24, -.04)
    i.blush(.24, -.04)


def _bunny(i):
    for sgn in (-1, 1):
        i.e(sgn * .14, .32, .09, .2, "#F5EDE6")
        i.e(sgn * .14, .32, .045, .14, "#FFB6C8", False)
    i.c(0, -.1, .32, "#F5EDE6")
    i.eye(-.13, -.04, .05)
    i.eye(.13, -.04, .05)
    i.t([(-.04, -.12), (.04, -.12), (0, -.17)], "#FF8FB1")
    i.smile(-.04, -.2, .04, .03, False)
    i.smile(.04, -.2, .04, .03, False)
    i.blush(-.22, -.15)
    i.blush(.22, -.15)
    for sgn in (-1, 1):
        i.l(sgn * .36, -.12, sgn * .18, -.15, .7)


def _owl(i):
    for sgn in (-1, 1):
        i.t([(sgn * .3, .3), (sgn * .22, .52), (sgn * .1, .36)], "#A9744F")
    i.e(0, -.02, .34, .4, "#A9744F")
    i.tint(0, -.14, .22, .24, "#E9C79A", 1)
    for sgn in (-1, 1):
        i.e(sgn * .14, .12, .13, .13, "#FFF6EA")
        i.c(sgn * .14, .12, .06, EYE if i.deco else "ink", False)
        i.c(sgn * .12, .15, .02, "#FFFFFF", False)
        i.e(sgn * .3, -.1, .06, .18, "#8B5E3C")
    i.t([(-.05, .03), (.05, .03), (0, -.07)], "#FFC83D")
    for y in (-.16, -.28):
        for x in (-.07, .07):
            i.arc(x - .04, y, x + .04, y, -.04)
    i.l(-.1, -.4, -.1, -.48, 1.2, "#FF9F43" if i.deco else None)
    i.l(.1, -.4, .1, -.48, 1.2, "#FF9F43" if i.deco else None)
    i.blush(-.24, .0, .9)
    i.blush(.24, .0, .9)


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
    "bear": ("bear", "bears", _bear), "fox": ("fox", "foxes", _fox),
    "bunny": ("bunny", "bunnies", _bunny), "owl": ("owl", "owls", _owl),
}


def icon_word(name):
    return ICONS[name][0]


def icon_plural(name):
    return ICONS[name][1]


def draw_icon(pen, name, cx, cy, size):
    ICONS[name][2](Ic(pen, cx, cy, size))
