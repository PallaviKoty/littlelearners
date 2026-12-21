"""Fine-motor and creativity builders."""

import math
import random

from core.drawing import draw_icon
from core.template_helpers import GREY, act, sample_distinct
from data.questions import (COLOUR_NAMES, CREATIVE_LETTER_PROMPTS, CREATIVE_NUMBER_PROMPTS, DRAW_COMPLETE,
                            ORDINALS, STORY_STARTS, SYMMETRIC_ICONS)
from core.drawing import PALETTE, icon_word
from core.template_helpers import ALPHABET

LINE_STYLES = {0: ["straight", "diagonal", "wave"], 1: ["straight", "vertical", "diagonal", "wave", "zigzag"],
               2: ["wave", "zigzag", "steps", "loops", "diagonal", "vertical"]}


def _line_points(style, w, cy):
    x0, x1 = 22, w - 22
    pts = []
    if style == "straight":
        return [(x0, cy), (x1, cy)]
    if style == "diagonal":
        return [(x0, cy - 12), (x1, cy + 12)]
    if style == "zigzag":
        k = 6
        return [(x0 + (x1 - x0) * i / k, cy + (12 if i % 2 else -12)) for i in range(k + 1)]
    if style == "steps":
        k = 5
        for i in range(k):
            xa = x0 + (x1 - x0) * i / k
            xb = x0 + (x1 - x0) * (i + 1) / k
            ya = cy - 12 + 6 * i
            pts += [(xa, ya), (xb, ya)]
        return pts + [(x1, cy - 12 + 6 * (k - 1) + 0)]
    if style == "wave":
        for i in range(61):
            t = i / 60
            pts.append((x0 + (x1 - x0) * t, cy + 12 * math.sin(t * 2 * math.pi * 3)))
        return pts
    # loops: a curl that moves forward
    loops = max(3, round((x1 - x0) / 62))
    a = (x1 - x0 - 28) / (2 * math.pi * loops)
    b = a * 1.5
    for i in range(loops * 24 + 1):
        th = 2 * math.pi * loops * i / (loops * 24)
        pts.append((x0 + 14 + a * th - b * math.sin(th), cy - b * math.cos(th) + 0))
    return pts


def line_trace(ctx):
    style = ctx.rng.choice(LINE_STYLES[ctx.age])
    vertical = style == "vertical"
    rows = 6 if vertical else (3 if style == "loops" else 4)
    body = 130 if vertical else (3 * 52 if style == "loops" else 4 * 38)

    def draw(p, w, h, ans):
        if vertical:
            gap = w / rows
            for i in range(rows):
                x = gap * (i + 0.5)
                p.line(x, 14, x, h - 14, 2.4, [6, 5], p.s.muted)
                p.start_dot(x, h - 10)
                p.end_flag(x, 10)
            return
        rh = h / rows
        for i in range(rows):
            cy = h - rh * (i + 0.5)
            pts = _line_points(style, w, cy)
            p.polyline(pts, 2.4, [6, 5], p.s.muted)
            p.start_dot(pts[0][0] - 8, pts[0][1])
            p.end_flag(pts[-1][0] + 8, pts[-1][1])

    return act("line_trace", "Trace the dotted lines with your pencil. Start at the green dot and stop at the flag.",
               body, draw, None, (style,), style=style)


def _smooth(points, steps=14):
    pts = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps):
            t = s / steps
            out.append(tuple(0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t +
                                    (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(points[-1])
    return out


def _wiggle(rng, w, h, bends, margin):
    n = bends + 2
    pts = []
    for i in range(n):
        x = margin + (w - 2 * margin) * i / (n - 1)
        low = i % 2 == 0
        y = rng.uniform(0.18, 0.38) * h if low else rng.uniform(0.62, 0.82) * h
        pts.append((x, y))
    return _smooth(pts)


def path_follow(ctx):
    r = ctx.rng
    a, b = ctx.icons(2)
    bends = ctx.diff + 2
    seed = r.random()

    def draw(p, w, h, ans):
        pts = _wiggle(random.Random(seed), w, h, bends, 40)
        p.polyline(pts, 2.6, [6, 5], p.s.muted)
        draw_icon(p, a, 18, pts[0][1], 34)
        draw_icon(p, b, w - 18, pts[-1][1], 34)

    return act("path_follow", f"Help the {icon_word(a)} get to the {icon_word(b)}. Trace the dotted path.", 130,
               draw, None, (a, b, round(seed, 6)), start=a, end=b)


def lane_draw(ctx):
    r = ctx.rng
    bends = ctx.diff + 2
    width = [34, 28, 24][ctx.age]
    seed = r.random()

    def draw(p, w, h, ans):
        pts = _wiggle(random.Random(seed), w, h, bends, 36)
        p.polyline(pts, width + 5, None, p.s.guide)
        p.polyline(pts, width, None, "#FFFFFF")
        p.start_dot(pts[0][0] - 14, pts[0][1])
        p.end_flag(pts[-1][0] + 14, pts[-1][1])

    return act("lane_draw", "Draw a line along the road from the green dot to the flag. Stay inside the road!",
               130, draw, None, (width, round(seed, 6)), width=width)


def draw_complete(ctx):
    name, prompt = ctx.rng.choice(DRAW_COMPLETE)
    size = 64

    def draw(p, w, h, ans):
        p.rect(2, 2, w - 4, h - 4, "white", True, 1.4, 14, [5, 4], p.s.muted)
        draw_icon(p, name, w / 2, h / 2, size)

    return act("draw_complete", prompt, 150, draw, None, (name,), icon=name)


def colour_by_rule(ctx):
    r = ctx.rng
    name = ctx.icon()
    n = 4 + (1 if ctx.diff == 2 else 0)
    k = 2 + (1 if ctx.diff else 0)
    spots = sorted(r.sample(range(n), k))
    colours = sample_distinct(r, COLOUR_NAMES, k)
    word = icon_word(name)
    parts = [f"the {ORDINALS[s]} {word} {c}" for s, c in zip(spots, colours)]
    text = "Colour " + (", ".join(parts[:-1]) + " and " + parts[-1] if k > 1 else parts[0]) + "."

    def draw(p, w, h, ans):
        cw = w / n
        q = p.sub(0, 0, "outline")
        for i in range(n):
            draw_icon(q, name, cw * (i + 0.5), h / 2 + 6, min(cw * 0.8, 52))
            p.text(cw * (i + 0.5), 2, ORDINALS[i], 8, False, "middle", p.s.muted)

    return act("colour_by_rule", text, 80, draw, None, (name, tuple(spots), tuple(colours)), icon=name,
               spots=spots, colours=colours)


def finish_picture(ctx):
    name = ctx.rng.choice([i for i in SYMMETRIC_ICONS if i != "house"])

    def draw(p, w, h, ans):
        size = min(h - 16, 110)
        cx = w / 2
        draw_icon(p, name, cx, h / 2, size)
        p.rect(cx, 0, w / 2, h, "white", False)
        p.line(cx, 6, cx, h - 6, 1.6, [5, 4], p.s.muted)

    return act("finish_picture", "Draw the other half of the picture to finish it. Then colour it in!", 140,
               draw, None, (name,), icon=name)


def create_pattern(ctx):
    r = ctx.rng
    a, b = ctx.icons(2)
    unit = r.choice(["AB", "AAB"] if ctx.age else ["AB"])
    seq = [a if unit[i % len(unit)] == "A" else b for i in range(len(unit) * 2)]
    total = 7 if ctx.age else 6
    shown = len(seq)

    def draw(p, w, h, ans):
        cs = min(w / total - 4, 46)
        x0 = (w - cs * total) / 2
        for i in range(total):
            x = x0 + i * cs
            if i < shown:
                draw_icon(p, seq[i], x + cs / 2, h / 2, cs * 0.8)
            else:
                p.write_box(x + 3, (h - cs) / 2 + 3, cs - 6, cs - 6)

    return act("create_pattern", "Look at the pattern. Draw or colour the empty boxes to carry it on.", 62, draw,
               None, (a, b, unit, total), icons=[a, b], unit=unit)


def story_end(ctx):
    r = ctx.rng
    name = ctx.icon()
    text = r.choice(STORY_STARTS).format(a=icon_word(name))

    def draw(p, w, h, ans):
        p.rect(2, 2, w - 4, h - 4, "white", True, 1.4, 14, [5, 4], p.s.muted)
        draw_icon(p, name, 40, h - 38, 48)

    return act("story_end", text + " Draw the end of the story.", 150, draw, None, (text,), icon=name)


def creative_numletter(ctx):
    r = ctx.rng
    use_number = r.random() < 0.5
    if use_number:
        value = str(r.randint(1, min(ctx.max_n, 10)))
        text = r.choice(CREATIVE_NUMBER_PROMPTS).format(n=value)
    else:
        value = r.choice(ALPHABET[:ctx.lim("letters")])
        text = r.choice(CREATIVE_LETTER_PROMPTS).format(L=value)

    def draw(p, w, h, ans):
        p.rect(2, 2, w - 4, h - 4, "white", True, 1.4, 14, [5, 4], p.s.muted)
        p.text(50, h / 2 - 28, value, 86, True, "middle", GREY if p.s.colour else "#AAAAAA")

    return act("creative_numletter", text, 130, draw, None, (text,), value=value)
