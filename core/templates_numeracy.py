"""Numeracy activity builders: counting, numbers, shapes, patterns, sorting, sizes."""

import math

from core.drawing import (SHAPE_COLOURS, SHAPES, SHAPE_PLURALS, draw_icon, draw_shape, grid_positions,
                          icon_plural, icon_word)
from core.template_helpers import (act, find_draw, fit_font, group_item, match_draw, sample_distinct, seq_draw,
                                   shape_item, text_item, trace_draw)
from reportlab.pdfbase.pdfmetrics import stringWidth


def count_objects(ctx):
    r = ctx.rng
    n = r.randint(min(2, ctx.max_n), ctx.max_n)
    name = ctx.icon()

    def draw(p, w, h, ans):
        pts, size = grid_positions(n, w - 84, h)
        for x, y in pts:
            draw_icon(p, name, x, y, min(size * 0.82, 44))
        p.text(w - 42, h / 2 + 28, "How many?", 9, False, "middle", p.s.muted)
        p.write_box(w - 70, h / 2 - 20, 56, 40)
        if ans:
            p.answer_text(w - 42, h / 2 - 8, n, 24)

    return act("count_objects", f"Count the {icon_plural(name)}. Write how many.", 118, draw, str(n), (name, n),
               n=n, icon=name)


def count_choose(ctx):
    r = ctx.rng
    top = min(ctx.max_n, 12)
    n = r.randint(min(2, top), top)
    name = ctx.icon()
    others = r.sample([v for v in range(1, top + 1) if v != n], 2)
    choices = [n] + others
    r.shuffle(choices)

    def draw(p, w, h, ans):
        pts, size = grid_positions(n, w, h - 52)
        for x, y in pts:
            draw_icon(p, name, x, y + 52, min(size * 0.8, 40))
        for i, v in enumerate(choices):
            cx = w * (i + 0.5) / 3
            p.circle(cx, 24, 18, "white", True, 1.4)
            p.text(cx, 17, v, 20, True, "middle")
            if ans and v == n:
                p.circle(cx, 24, 22, None, True, 2.4, color=p.s.ans)

    return act("count_choose", f"How many {icon_plural(name)} can you count? Circle the right number.", 132, draw,
               str(n), (name, n), n=n, choices=choices, icon=name)


def number_trace(ctx):
    r = ctx.rng
    k = min(5, 3 + ctx.diff)
    nums = sample_distinct(r, range(1, ctx.max_n + 1), k)
    if ctx.age == 0:
        nums.sort()
    items = [str(v) for v in nums]
    return act("number_trace", "Trace each number with your pencil. Then write it again on the lines.",
               112, trace_draw(items), None, tuple(items), numbers=nums)


def number_match(ctx):
    r = ctx.rng
    pairs = ctx.lim("pairs")
    nums = sample_distinct(r, range(1, min(ctx.max_n, 10) + 1), pairs)
    name = ctx.icon()
    order = list(range(pairs))
    r.shuffle(order)
    left = [text_item(str(v), 26) for v in nums]
    right = [group_item(name, nums[j]) for j in order]
    mapping = [order.index(i) for i in range(pairs)]
    return act("number_match", "Draw a line from each number to the group with the same amount.", pairs * 46,
               match_draw(left, right, mapping), "matches", tuple(nums), numbers=nums, order=order, icon=name)


def _find_symbols(kind, prompt, values, target, render_value, ctx, cols, row_h):
    hits = {i for i, v in enumerate(values) if v == target}
    draw, h = find_draw([render_value(v) for v in values], hits, cols, row_h)
    return act(kind, prompt, h, draw, str(len(hits)), (target, tuple(values)),
               values=values, target=target, hits=sorted(hits))


def number_find(ctx):
    r = ctx.rng
    m = ctx.lim("choices")
    target = r.randint(1, ctx.max_n)
    pool = [v for v in range(1, ctx.max_n + 1) if v != target]
    copies = r.randint(1, 2) if pool else m
    values = [target] * copies + [r.choice(pool) for _ in range(m - copies)] if pool else [target] * m
    r.shuffle(values)
    cols = min(m, 5)
    return _find_symbols("number_find", f"Find and circle the number {target}.", values, target,
                         lambda v: text_item(str(v), 28), ctx, cols, 54)


def more_less(ctx):
    r = ctx.rng
    top = min(ctx.max_n, 10)
    a, b = r.sample(range(1, top + 1), 2)
    want_more = ctx.age == 0 or r.random() < 0.6
    name = ctx.icon()
    ans_idx = 0 if (a > b) == want_more else 1
    counts = (a, b)

    def draw(p, w, h, ans):
        bw = (w - 14) / 2
        for i in range(2):
            x = i * (bw + 14)
            p.rect(x + 3, 3, bw - 6, h - 6, "white", True, 1.2, 10, color=p.s.guide)
            pts, size = grid_positions(counts[i], bw - 20, h - 20)
            for px, py in pts:
                draw_icon(p, name, x + 10 + px, 10 + py, min(size * 0.8, 34))
            if ans and i == ans_idx:
                p.ring(x + 2, 2, bw - 4, h - 4, 11)

    word = "more" if want_more else "fewer"
    return act("more_less", f"Circle the group that has {word} {icon_plural(name)}.", 112, draw,
               "left" if ans_idx == 0 else "right", (name, a, b, word), counts=counts, more=want_more, icon=name)


def number_seq(ctx):
    r = ctx.rng
    length = min([5, 5, 6][ctx.diff], ctx.max_n)
    start = r.randint(1, ctx.max_n - length + 1)
    values = list(range(start, start + length))
    nb = max(1, min(ctx.diff + 1, length - 2))
    blanks = set(r.sample(range(length), nb))
    return act("number_seq", "Count in order. Write the missing numbers.", 62,
               seq_draw([str(v) for v in values], blanks), ", ".join(str(values[i]) for i in sorted(blanks)),
               (start, length, tuple(sorted(blanks))), values=values, blanks=sorted(blanks))


def number_pattern(ctx):
    r = ctx.rng
    allowed = {0: [-1], 1: [-1, 2], 2: [-1, 2, 5, 10]}[ctx.diff]
    if ctx.age == 1:
        allowed = [s for s in allowed if s in (-1, 2)]
    options = []
    for step in allowed:
        for length in (5, 4):
            span = abs(step) * (length - 1)
            if span + 1 <= ctx.max_n:
                lo = 1 if step > 0 else 1 + span
                hi = ctx.max_n - span if step > 0 else ctx.max_n
                if lo <= hi:
                    options.append((step, length, lo, hi))
                    break
    step, length, lo, hi = r.choice(options)
    start = r.randint(lo, hi)
    if step in (5, 10):
        start = step
    values = [start + step * i for i in range(length)]
    nb = max(1, min(ctx.diff, 2, length - 2))
    nb = max(nb, 1)
    blanks = set(r.sample(range(1, length), nb))
    how = {-1: "Count backwards.", 2: "Count in twos.", 5: "Count in fives.", 10: "Count in tens."}[step]
    return act("number_pattern", f"{how} Write the missing numbers.", 62,
               seq_draw([str(v) for v in values], blanks), ", ".join(str(values[i]) for i in sorted(blanks)),
               (tuple(values), tuple(sorted(blanks))), values=values, blanks=sorted(blanks), step=step)


def _dot_points(shape, n):
    pts = []
    if shape == "star":
        for k in range(n):
            ang = math.pi / 2 - k * 2 * math.pi / n
            rad = 1.0 if k % 2 == 0 else 0.45
            pts.append((rad * math.cos(ang), rad * math.sin(ang)))
    elif shape == "heart":
        for k in range(n):
            t = 2 * math.pi * k / n
            pts.append((16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
                                                     - math.cos(4 * t)) / 17))
    else:
        for k in range(n):
            ang = math.pi / 2 - k * 2 * math.pi / n
            pts.append((math.cos(ang), math.sin(ang)))
    return pts


def connect_dots(ctx):
    r = ctx.rng
    n = ctx.lim("dots")
    shapes = ["polygon"]
    if n % 2 == 0 and n >= 6:
        shapes.append("star")
    if n >= 10:
        shapes.append("heart")
    shape = r.choice(shapes)
    unit = _dot_points(shape, n)

    def draw(p, w, h, ans):
        s = min(w, h) / 2 - 18
        cx, cy = w / 2, h / 2
        pts = [(cx + x * s, cy + y * s) for x, y in unit]
        if ans:
            p.polyline(pts + [pts[0]], 2, color=p.s.ans)
        for i, (x, y) in enumerate(pts):
            p.circle(x, y, 3.2, "ink", False)
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) or 1
            p.text(x + dx / d * 10, y + dy / d * 10 - 3, i + 1, 9, True, "middle")

    return act("connect_dots", f"Join the dots from 1 to {n} in order. Then join the last dot back to 1.", 176,
               draw, f"a {shape}", (shape, n), shape=shape, n=n)


def addition(ctx):
    r = ctx.rng
    limit_sum = ctx.lim("sum_max")
    a = r.randint(1, limit_sum - 1)
    b = r.randint(1, limit_sum - a)
    total = a + b
    name = ctx.icon()
    pictures = total <= 10

    def draw(p, w, h, ans):
        if pictures:
            box = 48
            usable = w - box - 56
            wa, wb = usable * a / total, usable * b / total
            for count, x0, ww in ((a, 0, wa), (b, wa + 26, wb)):
                pts, size = grid_positions(count, ww, h)
                for px, py in pts:
                    draw_icon(p, name, x0 + px, py, min(size * 0.8, 34))
            p.text(wa + 13, h / 2 - 9, "+", 26, True, "middle")
            p.text(w - box - 15, h / 2 - 9, "=", 26, True, "middle")
            bx = w - box
        else:
            label = f"{a} + {b} ="
            width = stringWidth(label, "Helvetica-Bold", 30)
            x0 = (w - width - 60) / 2
            p.text(x0, h / 2 - 10, label, 30, True)
            bx = x0 + width + 12
        p.write_box(bx, h / 2 - 22, 48, 44)
        if ans:
            p.answer_text(bx + 24, h / 2 - 9, total, 26)

    return act("addition", "Add the numbers. Write the answer in the box.", 84, draw, str(total), (a, b, name),
               a=a, b=b, total=total)


def subtraction(ctx):
    r = ctx.rng
    top = ctx.lim("sum_max")
    a = r.randint(2, top)
    b = r.randint(1, a - 1)
    name = ctx.icon()
    pictures = a <= 10
    left = a - b

    def draw(p, w, h, ans):
        box = 48
        if pictures:
            area = w - box - 96
            pts, size = grid_positions(a, area, h)
            for i, (px, py) in enumerate(pts):
                s = min(size * 0.8, 34)
                draw_icon(p, name, px, py, s)
                if ans and i >= a - b:
                    p.line(px - s / 2, py - s / 2, px + s / 2, py + s / 2, 2.2, color=p.s.ans)
                    p.line(px - s / 2, py + s / 2, px + s / 2, py - s / 2, 2.2, color=p.s.ans)
            p.text(area + 6, h / 2 - 9, f"- {b} =", 22, True)
            bx = w - box
        else:
            label = f"{a} - {b} ="
            width = stringWidth(label, "Helvetica-Bold", 30)
            x0 = (w - width - 60) / 2
            p.text(x0, h / 2 - 10, label, 30, True)
            bx = x0 + width + 12
        p.write_box(bx, h / 2 - 22, 48, 44)
        if ans:
            p.answer_text(bx + 24, h / 2 - 9, left, 26)

    prompt = ("Take away: cross out the pictures, then write how many are left." if pictures
              else "Take away. Write the answer in the box.")
    return act("subtraction", prompt, 84, draw, str(left), (a, b, name), a=a, b=b, result=left)


SHAPE_POOL_SIZES = [[3, 4, 5], [4, 5, 6], [5, 6, 7]]


def _shape_pool(ctx):
    return SHAPES[:SHAPE_POOL_SIZES[ctx.age][ctx.diff]]


def shape_find(ctx):
    r = ctx.rng
    m = ctx.lim("choices")
    pool = _shape_pool(ctx)
    target = r.choice(pool)
    copies = r.randint(1, 3)
    others = [s for s in pool if s != target]
    values = [target] * copies + [r.choice(others) for _ in range(m - copies)]
    r.shuffle(values)
    colours = [r.choice(SHAPE_COLOURS) for _ in values]
    hits = {i for i, v in enumerate(values) if v == target}
    renderers = [shape_item(v, c) for v, c in zip(values, colours)]
    draw, h = find_draw(renderers, hits, min(m, 4), 56)
    return act("shape_find", f"Find and circle all the {SHAPE_PLURALS[target]}.", h, draw, str(len(hits)),
               (target, tuple(values)), values=values, target=target, hits=sorted(hits))


def shape_count(ctx):
    r = ctx.rng
    pool = _shape_pool(ctx)
    kinds = r.sample(pool, 3 if len(pool) > 3 and ctx.diff > 0 else 2)
    cap = min(ctx.max_n, 6)
    counts = [r.randint(1, cap) for _ in kinds]
    target = r.randrange(len(kinds))
    seq = [(k, r.choice(SHAPE_COLOURS)) for k, c in zip(kinds, counts) for _ in range(c)]
    r.shuffle(seq)

    def draw(p, w, h, ans):
        pts, size = grid_positions(len(seq), w - 84, h)
        for (x, y), (kind, colour) in zip(pts, seq):
            draw_shape(p, kind, x, y, min(size * 0.8, 36), colour)
        p.text(w - 42, h / 2 + 28, "How many?", 9, False, "middle", p.s.muted)
        p.write_box(w - 70, h / 2 - 20, 56, 40)
        if ans:
            p.answer_text(w - 42, h / 2 - 8, counts[target], 24)

    return act("shape_count", f"Count the {SHAPE_PLURALS[kinds[target]]}. Write how many.", 118, draw,
               str(counts[target]), (tuple(kinds), tuple(counts), target), kinds=kinds, counts=counts, target=target)


def shape_match(ctx):
    r = ctx.rng
    pairs = ctx.lim("pairs")
    shapes = sample_distinct(r, _shape_pool(ctx), pairs)
    order = list(range(pairs))
    r.shuffle(order)
    left = [shape_item(s, SHAPE_COLOURS[i]) for i, s in enumerate(shapes)]
    right = [shape_item(shapes[j], SHAPE_COLOURS[(j + 3) % 7]) for j in order]
    mapping = [order.index(i) for i in range(pairs)]
    return act("shape_match", "Draw a line to join the shapes that are the same.", pairs * 46,
               match_draw(left, right, mapping), "matches", tuple(shapes), shapes=shapes, order=order)


def _top_point(name, cx, cy, s):
    h = s / 2
    return {"circle": (cx, cy + h * .9), "square": (cx - h * .85, cy + h * .85), "triangle": (cx, cy + h * .9),
            "rectangle": (cx - h, cy + h * .6), "star": (cx, cy + h * .95), "diamond": (cx, cy + h),
            "oval": (cx, cy + h * .6), "heart": (cx, cy + s * .22),
            "hexagon": (cx + h * .5, cy + h * .78)}[name]


def shape_trace(ctx):
    r = ctx.rng
    k = 3 if (ctx.age == 0 and ctx.diff == 0) else 4
    shapes = sample_distinct(r, _shape_pool(ctx), k)

    def draw(p, w, h, ans):
        cw = w / k
        s = min(cw * 0.78, 56)
        for i, name in enumerate(shapes):
            cx, cy = cw * (i + 0.5), h / 2
            draw_shape(p, name, cx, cy, s, outline_only=True, dash=[5, 4], sw=2.4, color=p.s.muted)
            p.start_dot(*_top_point(name, cx, cy, s))

    return act("shape_trace", "Trace each shape with your pencil. Start at the green dot.", 82, draw, None,
               tuple(shapes), shapes=shapes)


PATTERN_UNITS = {0: ["AB"], 1: ["AB", "AAB", "ABB"], 2: ["AB", "AAB", "ABB", "ABC", "ABBC"]}


def pattern_complete(ctx):
    r = ctx.rng
    units = PATTERN_UNITS[ctx.age]
    unit = r.choice(units if ctx.diff > 0 else units[: max(1, len(units) // 2)])
    length = [5, 6, 8][ctx.age]
    blanks_n = max(1, min(1 + ctx.diff, length - len(unit) - 1))
    icons = ctx.icons(3)
    symbol = {"A": icons[0], "B": icons[1], "C": icons[2]}
    seq = [symbol[unit[i % len(unit)]] for i in range(length)]
    blanks = set(range(length - blanks_n, length))

    def draw(p, w, h, ans):
        cs = min(w / length, 52)
        x0 = (w - cs * length) / 2
        for i, name in enumerate(seq):
            x = x0 + i * cs
            if i in blanks:
                p.write_box(x + 3, (h - cs) / 2 + 3, cs - 6, cs - 6)
                if ans:
                    draw_icon(p, name, x + cs / 2, h / 2, cs * 0.7)
            else:
                draw_icon(p, name, x + cs / 2, h / 2, cs * 0.8)

    return act("pattern_complete", "What comes next? Draw the missing pictures to finish the pattern.", 62, draw,
               ", ".join(seq[i] for i in sorted(blanks)), (unit, tuple(seq)), unit=unit, seq=seq,
               blanks=sorted(blanks))


def sort_count(ctx):
    r = ctx.rng
    a, b = ctx.icons(2)
    cap = min(ctx.max_n, 6)
    ca, cb = r.randint(1, cap), r.randint(1, cap)
    seq = [a] * ca + [b] * cb
    r.shuffle(seq)

    def draw(p, w, h, ans):
        pts, size = grid_positions(len(seq), w, h - 66)
        for (x, y), name in zip(pts, seq):
            draw_icon(p, name, x, y + 66, min(size * 0.8, 36))
        bw = (w - 12) / 2
        for i, (name, count) in enumerate(((a, ca), (b, cb))):
            x = i * (bw + 12)
            p.rect(x, 4, bw, 54, "white", True, 1.2, 10, color=p.s.guide)
            draw_icon(p, name, x + 26, 31, 34)
            p.text(x + bw - 70, 42, "How many?", 8, False, "start", p.s.muted)
            p.write_box(x + bw - 62, 10, 50, 28)
            if ans:
                p.answer_text(x + bw - 37, 16, count, 18)

    return act("sort_count", f"Sort the pictures. How many {icon_plural(a)} and how many {icon_plural(b)}?", 150,
               draw, f"{ca} and {cb}", (a, b, ca, cb), icons=[a, b], counts=[ca, cb])


def cut_paste(ctx):
    r = ctx.rng
    a, b = ctx.icons(2)
    total = [4, 5, 6][ctx.diff]
    ca = total // 2
    cb = total - ca
    seq = [a] * ca + [b] * cb
    r.shuffle(seq)

    def draw(p, w, h, ans):
        pts, size = grid_positions(total, w, 56)
        for (x, y), name in zip(pts, seq):
            s = min(size * 0.9, 50)
            p.rect(x - s / 2, y + h - 56 - s / 2, s, s, "white", True, 1.2, 6, [3, 3], p.s.muted)
            draw_icon(p, name, x, y + h - 56, s * 0.7)
        bw = (w - 12) / 2
        for i, (name, count) in enumerate(((a, ca), (b, cb))):
            x = i * (bw + 12)
            p.rect(x, 4, bw, h - 70, "white", True, 1.4, 10, color=p.s.muted)
            draw_icon(p, name, x + 18, h - 70 - 14, 24)
            if ans:
                pp, sz = grid_positions(count, bw - 20, h - 94)
                for px, py in pp:
                    draw_icon(p, name, x + 10 + px, 8 + py, min(sz * 0.7, 28))

    return act("cut_paste", f"Ask a grown-up to help you cut. Glue each picture in its box: {icon_plural(a)} or "
                            f"{icon_plural(b)}.", 150, draw, f"{ca} and {cb}", (a, b, tuple(seq)),
               icons=[a, b], counts=[ca, cb])


def size_compare(ctx):
    r = ctx.rng
    name = ctx.icon()
    sizes = [28, 42, 58]
    r.shuffle(sizes)
    biggest = r.random() < 0.5
    target = sizes.index(max(sizes) if biggest else min(sizes))

    def draw(p, w, h, ans):
        cw = w / 3
        for i, s in enumerate(sizes):
            cx = cw * (i + 0.5)
            draw_icon(p, name, cx, h / 2, s)
            if ans and i == target:
                p.ring(cx - 36, 3, 72, h - 6)

    word = "biggest" if biggest else "smallest"
    return act("size_compare", f"Circle the {word} {icon_word(name)}.", 80, draw, word, (name, tuple(sizes), word),
               sizes=sizes, target=target, biggest=biggest)


def measure_compare(ctx):
    r = ctx.rng
    ratio = [0.5, 0.67, 0.8][ctx.diff]
    horizontal = r.random() < 0.5
    longer = r.random() < 0.5
    first_long = r.random() < 0.5
    colours = ("coral", "blue")
    lengths = (1.0, ratio) if first_long else (ratio, 1.0)
    target = lengths.index(max(lengths) if longer else min(lengths))

    def draw(p, w, h, ans):
        if horizontal:
            full = w * 0.84
            for i, frac in enumerate(lengths):
                y = h - 30 - i * 40
                p.rect(w * 0.08, y, full * frac, 20, colours[i], True, 1.4, 10)
                if ans and i == target:
                    p.ring(w * 0.08 - 5, y - 5, full * frac + 10, 30, 12)
        else:
            full = h - 14
            for i, frac in enumerate(lengths):
                x = w * (0.28 + 0.4 * i) - 14
                p.rect(x, 6, 28, full * frac, colours[i], True, 1.4, 10)
                if ans and i == target:
                    p.ring(x - 5, 1, 38, full * frac + 10, 12)

    word = ("longer" if horizontal else "taller") if longer else "shorter"
    return act("measure_compare", f"Which one is {word}? Circle it.", 96 if not horizontal else 86, draw, word,
               (horizontal, longer, lengths), lengths=lengths, target=target, horizontal=horizontal)


def size_order(ctx):
    r = ctx.rng
    n = 3 if ctx.diff < 2 else 4
    name = ctx.icon()
    ranks = list(range(1, n + 1))
    r.shuffle(ranks)

    def draw(p, w, h, ans):
        cw = w / n
        biggest = min(cw * 0.9, 58)
        for i, rank in enumerate(ranks):
            cx = cw * (i + 0.5)
            draw_icon(p, name, cx, 66, biggest * (0.45 + 0.55 * rank / n))
            p.write_box(cx - 15, 6, 30, 30)
            if ans:
                p.answer_text(cx, 14, rank, 18)

    numbers = ", ".join(str(v) for v in range(1, n + 1))
    return act("size_order", f"Write {numbers} under the pictures. Start with 1 for the smallest.", 100, draw,
               ", ".join(str(v) for v in ranks), (name, tuple(ranks)), ranks=ranks, icon=name)
