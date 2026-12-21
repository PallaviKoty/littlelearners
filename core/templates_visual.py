"""Visual-learning builders: matching pictures, differences, odd one out, mazes and clues."""

from collections import deque

from core.drawing import draw_icon, grid_positions
from core.template_helpers import act, find_draw, icon_item, sample_distinct
from data.questions import CLUES


def picture_match(ctx):
    r = ctx.rng
    n = [4, 4, 5][ctx.age] + (1 if ctx.diff == 2 and ctx.age < 2 else 0)
    names = ctx.icons(n)
    target = names[0]
    choices = names[:]
    r.shuffle(choices)
    answer = choices.index(target)

    def draw(p, w, h, ans):
        p.rect(4, 8, 78, h - 16, "white", True, 1.4, 12, color=p.s.accent)
        draw_icon(p, target, 43, h / 2, 56)
        p.text(98, h / 2 - 8, "=", 22, True, "middle")
        cw = (w - 120) / n
        for i, name in enumerate(choices):
            cx = 114 + cw * (i + 0.5)
            draw_icon(p, name, cx, h / 2, min(cw * 0.85, 48))
            if ans and i == answer:
                rs = min(cw * 0.92, h - 8)
                p.ring(cx - rs / 2, h / 2 - rs / 2, rs, rs)

    return act("picture_match", "Find the picture that is the same as the one in the box. Circle it.", 84, draw,
               "circled", (target, tuple(choices)), target=target, choices=choices, answer_index=answer)


def spot_diff(ctx):
    r = ctx.rng
    n = [4, 5, 6][ctx.age] if ctx.diff else 4
    diffs = [1, 2, 3][ctx.diff]
    base = ctx.icons(n + 1)
    row = [base[i % len(base)] for i in range(n)]
    changed = sorted(r.sample(range(n), diffs))
    other = row[:]
    for i in changed:
        other[i] = next(c for c in base[::-1] + ctx.icons(30) if c != row[i] and c not in row)
    pos = list(range(n))
    r.shuffle(pos)

    def draw(p, w, h, ans):
        pw = (w - 16) / 2
        pts, size = grid_positions(n, pw - 12, h - 12)
        for k in range(2):
            x0 = k * (pw + 16)
            p.rect(x0, 2, pw, h - 4, "white", True, 1.4, 12, color=p.s.accent)
            for slot, (x, y) in enumerate(pts):
                i = pos[slot]
                name = row[i] if k == 0 else other[i]
                draw_icon(p, name, x0 + 6 + x, 6 + y, min(size * 0.72, 40))
                if ans and k == 1 and i in changed:
                    s = min(size * 0.8, 44)
                    p.ring(x0 + 6 + x - s / 2, 6 + y - s / 2, s, s, 8)

    return act("spot_diff", f"Look carefully. Circle {diffs} {'difference' if diffs == 1 else 'differences'} "
                            f"in the picture on the right.", 150, draw, f"{diffs} different",
               (tuple(row), tuple(other)), left=row, right=other, changed=changed, positions=pos)


def odd_one_out(ctx):
    r = ctx.rng
    n = 4 if ctx.age < 2 or ctx.diff < 2 else 5
    same, odd = ctx.icons(2)
    values = [same] * (n - 1) + [odd]
    r.shuffle(values)
    hit = values.index(odd)
    draw, h = find_draw([icon_item(v) for v in values], {hit}, n, 66)
    return act("odd_one_out", "One picture is different from the others. Circle the odd one out.", h, draw,
               "circled", (tuple(values),), values=values, odd=odd, hits=[hit])


def clue_match(ctx):
    r = ctx.rng
    prompt = r.choice(list(CLUES))
    good, bad = CLUES[prompt]
    n = 3 if ctx.age == 1 else (3 if ctx.diff == 0 else 4)
    right = r.choice(good)
    wrong = r.sample([b for b in bad if b not in good], n - 1)
    choices = [right] + wrong
    r.shuffle(choices)
    hit = choices.index(right)
    draw, h = find_draw([icon_item(v) for v in choices], {hit}, n, 70)
    return act("clue_match", prompt, h, draw, "circled", (prompt, tuple(choices)), clue=prompt, choices=choices,
               correct=right, hits=[hit])


def _make_maze(rng, n):
    seen = {(0, 0)}
    open_ = set()
    stack = [(0, 0)]
    while stack:
        x, y = stack[-1]
        nbrs = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= x + dx < n and 0 <= y + dy < n and (x + dx, y + dy) not in seen]
        if not nbrs:
            stack.pop()
            continue
        nxt = rng.choice(nbrs)
        seen.add(nxt)
        open_.add(frozenset(((x, y), nxt)))
        stack.append(nxt)
    return open_


def _solve(open_, n):
    start, end = (0, 0), (n - 1, n - 1)
    prev = {start: None}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        if cur == end:
            break
        x, y = cur
        for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nb not in prev and frozenset((cur, nb)) in open_:
                prev[nb] = cur
                queue.append(nb)
    path, cur = [], end
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return path[::-1]


def maze(ctx):
    n = ctx.lim("maze")
    open_ = _make_maze(ctx.rng, n)
    path = _solve(open_, n)

    def draw(p, w, h, ans):
        cs = min(w, h) / n
        x0, y0 = (w - cs * n) / 2, (h - cs * n) / 2 + cs * n
        sw = 3
        for y in range(n):
            for x in range(n):
                px, py = x0 + x * cs, y0 - y * cs
                if x < n - 1 and frozenset(((x, y), (x + 1, y))) not in open_:
                    p.line(px + cs, py, px + cs, py - cs, sw)
                if y < n - 1 and frozenset(((x, y), (x, y + 1))) not in open_:
                    p.line(px, py - cs, px + cs, py - cs, sw)
        p.line(x0, y0, x0, y0 - cs * n + 0, sw)
        p.line(x0 + cs * n, y0, x0 + cs * n, y0 - cs * n, sw)
        p.line(x0, y0 - cs * n, x0 + cs * n, y0 - cs * n, sw)
        p.line(x0, y0, x0 + cs * n, y0, sw)
        p.start_dot(x0 + cs / 2, y0 - cs / 2)
        p.end_flag(x0 + cs * (n - 0.5), y0 - cs * (n - 0.5))
        if ans:
            p.polyline([(x0 + (x + .5) * cs, y0 - (y + .5) * cs) for x, y in path], 2.6, color=p.s.ans)

    return act("maze", "Find the way through the maze. Start at the green dot and finish at the flag.", 190,
               draw, "solved", (n, tuple(sorted(tuple(sorted(e)) for e in open_))), size=n,
               open_=open_, path=path)
