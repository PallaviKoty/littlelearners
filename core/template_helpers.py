"""Shared building blocks for the activity templates."""

import math
import string

from reportlab.pdfbase.pdfmetrics import stringWidth

from core.drawing import draw_icon, grid_positions
from core.models import Activity
from data.activity_library import KIND_INFO

ALPHABET = string.ascii_uppercase
GREY = "#C3C6D2"


def act(kind, prompt, body_h, draw, answer=None, sig=(), **data):
    """Create an Activity. Pass answer (a short text) if the activity has an answer key."""
    return Activity(kind=kind, topic="", wtype=KIND_INFO[kind][0], prompt=prompt, body_h=body_h,
                    draw=draw, has_answer=answer is not None, answer_text=answer or "",
                    sig=(kind,) + tuple(sig), data=data)


def fit_font(text, size, max_width, bold=True):
    """Shrink a font size so text fits max_width."""
    font = "Helvetica-Bold" if bold else "Helvetica"
    width = stringWidth(str(text), font, size)
    return size if width <= max_width else size * max_width / width


def text_item(txt, size=26, bold=True):
    """A matching/choice item that shows text."""
    def item(p, cx, cy, bw, bh):
        s = fit_font(txt, size, bw, bold)
        p.text(cx, cy - s * 0.35, txt, s, bold, "middle")
    return item


def icon_item(name):
    def item(p, cx, cy, bw, bh):
        draw_icon(p, name, cx, cy, min(bw, bh) * 0.92)
    return item


def group_item(name, n):
    """A tidy group of n small icons (for number matching)."""
    def item(p, cx, cy, bw, bh):
        pts, size = grid_positions(n, bw, bh)
        for x, y in pts:
            draw_icon(p, name, cx - bw / 2 + x, cy - bh / 2 + y, min(size * 0.85, 24))
    return item


def shape_item(name, colour):
    from core.drawing import draw_shape

    def item(p, cx, cy, bw, bh):
        draw_shape(p, name, cx, cy, min(bw, bh) * 0.85, colour)
    return item


def match_draw(left, right, mapping):
    """Two columns of items joined by lines. mapping[i] = position in `right` matching left[i]."""
    def draw(p, w, h, ans):
        n = len(left)
        rh = h / n
        ldot, rdot = w * 0.27, w * 0.46
        for i in range(n):
            y = h - rh * (i + 0.5)
            left[i](p, w * 0.12, y, w * 0.2, rh * 0.9)
            right[i](p, w * 0.73, y, w * 0.5, rh * 0.9)
            p.circle(ldot, y, 4.5, "white", True, 1.4)
            p.circle(rdot, y, 4.5, "white", True, 1.4)
        if ans:
            for i, j in enumerate(mapping):
                p.line(ldot, h - rh * (i + 0.5), rdot, h - rh * (j + 0.5), 2.2, color=p.s.ans)
    return draw


def find_draw(renderers, hits, cols, row_h):
    """A grid of items; in the answer key the items in `hits` get a ring."""
    n = len(renderers)
    rows = math.ceil(n / cols)

    def draw(p, w, h, ans):
        cw = w / cols
        for i, render in enumerate(renderers):
            r, c = divmod(i, cols)
            in_row = min(cols, n - r * cols)
            cx = (w - in_row * cw) / 2 + cw * (c + 0.5)
            cy = h - row_h * (r + 0.5)
            render(p, cx, cy, cw * 0.8, row_h * 0.8)
            if ans and i in hits:
                p.ring(cx - cw * 0.45, cy - row_h * 0.45, cw * 0.9, row_h * 0.9)
    return draw, rows * row_h


def seq_draw(labels, blanks):
    """A row of boxes with some left empty to fill in."""
    n = len(labels)

    def draw(p, w, h, ans):
        cs = min(w / n - 6, 46)
        gap = (w - cs * n) / n
        for i, label in enumerate(labels):
            x = gap / 2 + i * (cs + gap)
            y = (h - cs) / 2
            if i in blanks:
                p.write_box(x, y, cs, cs)
                if ans:
                    p.answer_text(x + cs / 2, y + cs / 2 - 8, label, 24)
            else:
                p.rect(x, y, cs, cs, "white", True, 1.2, 6)
                p.text(x + cs / 2, y + cs / 2 - 8, label, 24, True, "middle")
    return draw


def trace_draw(items, size=46):
    """Big grey characters to trace over, with a practice line underneath."""
    n = len(items)

    def draw(p, w, h, ans):
        cw = w / n
        fs = min(fit_font(t, size, cw * 0.85) for t in items)
        cap = fs * 0.72
        for base in (h * 0.6, h * 0.08):
            p.line(0, base, w, base, 1, color=p.s.guide)
            p.line(0, base + cap, w, base + cap, 0.8, dash=[3, 3], color=p.s.guide)
        for i, t in enumerate(items):
            p.text(cw * (i + 0.5), h * 0.6, t, fs, False, "middle", GREY if p.s.colour else "#AAAAAA")
    return draw


def trace_height(size=46):
    return 112


def line_in_box(p, x, y, w, h):
    p.rect(x, y, w, h, None, True, 1.2, 10, color=p.s.guide)


def center_y(h, size):
    return h / 2 - size * 0.35


def sample_distinct(rng, pool, k):
    pool = list(pool)
    rng.shuffle(pool)
    return pool[:k]
