"""Literacy activity builders: letters, sounds, words and rhymes."""

from core.drawing import draw_icon, icon_word
from core.template_helpers import (ALPHABET, act, find_draw, fit_font, group_item, icon_item, match_draw,
                                   sample_distinct, seq_draw, text_item, trace_draw)
from data.questions import EASY_WORDS, HARD_WORDS, RHYME_FAMILIES

# Letters that sound alike at the start of a word; never offered together as choices.
CONFUSABLE = [set("CKQ"), set("CS"), set("GJ")]


def _letters(ctx):
    return ALPHABET[:ctx.lim("letters")]


def _confusable(a, b):
    return any(a in grp and b in grp for grp in CONFUSABLE)


def alphabet_find(ctx):
    r = ctx.rng
    pool = list(_letters(ctx))
    m = ctx.lim("choices")
    target = r.choice(pool)
    lower = ctx.age > 0 and r.random() < 0.5
    show = (lambda c: c.lower()) if lower else (lambda c: c)
    others = [c for c in pool if c != target]
    copies = r.randint(1, 3)
    values = [target] * copies + [r.choice(others) for _ in range(m - copies)]
    r.shuffle(values)
    hits = {i for i, v in enumerate(values) if v == target}
    draw, h = find_draw([text_item(show(v), 30) for v in values], hits, min(m, 5), 54)
    return act("alphabet_find", f"Find and circle the letter {show(target)}.", h, draw, str(len(hits)),
               (target, tuple(values), lower), values=values, target=target, hits=sorted(hits), lower=lower)


def alphabet_seq(ctx):
    r = ctx.rng
    pool = _letters(ctx)
    length = 5
    start = r.randint(0, len(pool) - length)
    values = list(pool[start:start + length])
    nb = max(1, min(ctx.diff + 1, 3))
    blanks = set(r.sample(range(length), nb))
    return act("alphabet_seq", "Say the alphabet in order. Write the missing letters.", 62,
               seq_draw(values, blanks), ", ".join(values[i] for i in sorted(blanks)),
               (start, tuple(sorted(blanks))), values=values, blanks=sorted(blanks))


def case_match(ctx):
    r = ctx.rng
    pairs = ctx.lim("pairs")
    letters = sample_distinct(r, _letters(ctx), pairs)
    order = list(range(pairs))
    r.shuffle(order)
    left = [text_item(c, 28) for c in letters]
    right = [text_item(letters[j].lower(), 28) for j in order]
    mapping = [order.index(i) for i in range(pairs)]
    return act("case_match", "Draw a line from each big letter to its small letter.", pairs * 46,
               match_draw(left, right, mapping), "matches", tuple(letters), letters=letters, order=order)


def letter_trace(ctx):
    r = ctx.rng
    k = 3 if ctx.diff == 0 else 4
    letters = sample_distinct(r, _letters(ctx), k)
    lower = ctx.age > 0 and ctx.diff > 0 and r.random() < 0.5
    items = [c.lower() if lower else c for c in letters]
    return act("letter_trace", "Trace each letter with your pencil. Then write it again on the lines.", 112,
               trace_draw(items, 44), None, tuple(items), letters=items)


def _sound_choice(ctx):
    r = ctx.rng
    target = ctx.icon()
    first = icon_word(target)[0].upper()
    pool = [c for c in ALPHABET if c != first and not _confusable(c, first)]
    wrong = r.sample(pool, 2)
    choices = [first] + wrong
    r.shuffle(choices)
    return target, first, choices


def beginning_sound(ctx):
    target, first, choices = _sound_choice(ctx)

    def draw(p, w, h, ans):
        draw_icon(p, target, 44, h / 2, 62)
        for i, c in enumerate(choices):
            cx = 120 + (w - 130) * (i + 0.5) / 3
            p.circle(cx, h / 2, 22, "white", True, 1.4)
            p.text(cx, h / 2 - 9, c, 28, True, "middle")
            if ans and c == first:
                p.circle(cx, h / 2, 26, None, True, 2.4, color=p.s.ans)

    return act("beginning_sound", "What sound does this picture start with? Circle the letter.", 84, draw,
               first, (target, tuple(choices)), icon=target, letter=first, choices=choices)


def picture_word(ctx):
    r = ctx.rng
    pairs = ctx.lim("pairs")
    pool = [i for i in ctx.icons(30) if len(icon_word(i)) <= 6]
    names = sample_distinct(r, pool, pairs)
    firsts = [icon_word(n)[0] for n in names]
    if len(set(firsts)) < pairs:
        seen, uniq = set(), []
        for n in pool:
            if icon_word(n)[0] not in seen:
                seen.add(icon_word(n)[0])
                uniq.append(n)
        names = uniq[:pairs]
    order = list(range(pairs))
    r.shuffle(order)
    left = [icon_item(n) for n in names]
    right = [text_item(icon_word(names[j]), 24) for j in order]
    mapping = [order.index(i) for i in range(pairs)]
    return act("picture_word", "Draw a line from each picture to its word.", pairs * 46,
               match_draw(left, right, mapping), "matches", tuple(names), icons=names, order=order)


def vocab_choice(ctx):
    r = ctx.rng
    target = ctx.icon()
    word = icon_word(target)
    wrong_icons = [i for i in ctx.icons(30) if i != target and icon_word(i) != word]
    wrong = [icon_word(i) for i in wrong_icons[:2]]
    choices = [word] + wrong
    r.shuffle(choices)

    def draw(p, w, h, ans):
        draw_icon(p, target, 44, h / 2, 62)
        for i, c in enumerate(choices):
            x = 100 + (w - 100) * i / 3 + 4
            bw = (w - 100) / 3 - 12
            p.rect(x, h / 2 - 20, bw, 40, "white", True, 1.4, 12)
            s = fit_font(c, 20, bw - 8)
            p.text(x + bw / 2, h / 2 - s * 0.3, c, s, True, "middle")
            if ans and c == word:
                p.ring(x - 4, h / 2 - 24, bw + 8, 48, 14)

    return act("vocab_choice", "What is this a picture of? Circle the right word.", 84, draw, word,
               (target, tuple(choices)), icon=target, word=word, choices=choices)


def word_find(ctx):
    r = ctx.rng
    words = EASY_WORDS if ctx.diff == 0 else EASY_WORDS + HARD_WORDS
    target = r.choice(words)
    others = [w for w in words if w != target]
    m = min(ctx.lim("choices"), 6)
    copies = r.randint(1, 2)
    values = [target] * copies + [r.choice(others) for _ in range(m - copies)]
    r.shuffle(values)
    hits = {i for i, v in enumerate(values) if v == target}
    draw, h = find_draw([text_item(v, 24) for v in values], hits, 3, 50)
    return act("word_find", f'Find and circle the word "{target}".', h, draw, str(len(hits)),
               (target, tuple(values)), values=values, target=target, hits=sorted(hits))


def missing_letter(ctx):
    r = ctx.rng
    pool = [i for i in ctx.icons(30) if 3 <= len(icon_word(i)) <= (4 if ctx.diff == 0 else 6)]
    target = r.choice(pool)
    word = icon_word(target).upper()
    idx = r.randrange(len(word)) if ctx.diff else r.randrange(1, len(word))
    answer = word[idx]

    def draw(p, w, h, ans):
        draw_icon(p, target, 44, h / 2, 62)
        cs = 40
        n = len(word)
        x0 = 100 + (w - 100 - n * (cs + 6)) / 2
        for i, c in enumerate(word):
            x = x0 + i * (cs + 6)
            if i == idx:
                p.write_box(x, h / 2 - cs / 2, cs, cs)
                if ans:
                    p.answer_text(x + cs / 2, h / 2 - 10, c, 28)
            else:
                p.text(x + cs / 2, h / 2 - 10, c, 28, True, "middle")

    return act("missing_letter", "Which letter is missing? Write it in the box.", 84, draw, answer,
               (target, idx), icon=target, word=word, index=idx)


def rhyme(ctx):
    r = ctx.rng
    fam = r.choice(RHYME_FAMILIES)
    a, b = r.sample(fam, 2)
    pool = [w for f in RHYME_FAMILIES if f is not fam for w in f]
    wrong = r.sample(pool, 2)
    choices = [b] + wrong
    r.shuffle(choices)

    def draw(p, w, h, ans):
        p.text(w / 2, h - 28, a, 28, True, "middle")
        p.text(w / 2, h - 46, "rhymes with...", 10, False, "middle", p.s.muted)
        for i, c in enumerate(choices):
            bw = w / 3 - 12
            x = w * i / 3 + 6
            p.rect(x, 6, bw, 38, "white", True, 1.4, 12)
            s = fit_font(c, 20, bw - 8)
            p.text(x + bw / 2, 25 - s * 0.35, c, s, True, "middle")
            if ans and c == b:
                p.ring(x - 4, 2, bw + 8, 46, 14)

    return act("rhyme", f"Which word rhymes with {a}? Circle it.", 100, draw, b, (a, tuple(choices)),
               word=a, rhymes=b, choices=choices, family=fam)
