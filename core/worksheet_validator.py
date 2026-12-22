"""Checks that settings and generated activities are correct and age-appropriate."""

from core.drawing import ICONS
from data.activity_library import (ACTIVITY_COUNTS, AGE_GROUPS, CATEGORIES, DIFFICULTIES, MIXED_TOPIC, MIXED_TYPE,
                                   PAPER_SIZES, THEMES, kinds_for, limit)


def validate_settings(s):
    """Return a list of plain-English problems (empty list = fine)."""
    problems = []
    if s.age not in range(len(AGE_GROUPS)):
        problems.append("Please choose an age group.")
    if s.difficulty not in range(len(DIFFICULTIES)):
        problems.append("Please choose a difficulty.")
    if s.count not in ACTIVITY_COUNTS:
        problems.append("Please choose 5, 20, 30 or 50 activities.")
    if s.paper not in PAPER_SIZES:
        problems.append("Please choose A4 or US Letter.")
    if s.theme not in THEMES:
        problems.append("Please choose a theme.")
    if s.category not in CATEGORIES:
        problems.append("Please choose a learning category.")
        return problems
    if s.topic != MIXED_TOPIC and s.topic not in CATEGORIES[s.category]["topics"]:
        problems.append("That topic is not part of the chosen category.")
        return problems
    if not problems and not kinds_for(s.category, s.topic, s.age, s.wtype):
        problems.append("There are no activities for that mix of age, topic and worksheet type. "
                        "Try 'Mixed practice' or another topic.")
    return problems


def _in(values, lo, hi):
    return all(lo <= v <= hi for v in values)


def validate_activity(a, age, diff):
    """Return a list of problems with one activity. Checks answers are right and numbers fit the age."""
    d, k, bad = a.data, a.kind, []
    top = limit("max_n", age, diff)

    def need(cond, msg):
        if not cond:
            bad.append(f"{k}: {msg}")

    if k == "count_objects":
        need(1 <= d["n"] <= top and a.answer_text == str(d["n"]), "count outside limit or wrong key")
    elif k == "count_choose":
        need(d["n"] in d["choices"] and len(set(d["choices"])) == 3 and a.answer_text == str(d["n"]), "choices")
        need(_in(d["choices"], 1, max(top, 12 if top >= 12 else top)), "choice out of range")
    elif k in ("number_trace", "number_match"):
        need(_in(d["numbers"], 1, top) and len(set(d["numbers"])) == len(d["numbers"]), "numbers")
    elif k == "number_find":
        need(d["target"] in d["values"] and _in(d["values"], 1, top), "values")
        need(d["hits"] == [i for i, v in enumerate(d["values"]) if v == d["target"]], "hits")
    elif k == "more_less":
        x, y = d["counts"]
        need(x != y and _in(d["counts"], 1, min(top, 10)), "counts")
        need(a.answer_text == ("left" if (x > y) == d["more"] else "right"), "wrong answer")
    elif k in ("number_seq", "number_pattern"):
        v = d["values"]
        step = d.get("step", 1)
        need(all(v[i + 1] - v[i] == step for i in range(len(v) - 1)), "not a regular sequence")
        need(_in(v, 0, top) and 0 < len(d["blanks"]) < len(v), "range or blanks")
        need(a.answer_text == ", ".join(str(v[i]) for i in d["blanks"]), "wrong key")
    elif k == "connect_dots":
        need(d["n"] == limit("dots", age, diff), "dot count")
    elif k == "addition":
        need(d["a"] >= 1 and d["b"] >= 1 and d["a"] + d["b"] == d["total"], "sum wrong")
        need(d["total"] <= limit("sum_max", age, diff) and a.answer_text == str(d["total"]), "limit or key")
    elif k == "subtraction":
        need(d["a"] - d["b"] == d["result"] and d["result"] >= 0 and d["b"] < d["a"], "difference wrong")
        need(d["a"] <= limit("sum_max", age, diff) and a.answer_text == str(d["result"]), "limit or key")
    elif k in ("shape_find", "alphabet_find", "word_find"):
        need(d["target"] in d["values"], "target missing")
        need(d["hits"] == [i for i, v in enumerate(d["values"]) if v == d["target"]], "hits")
        need(a.answer_text == str(len(d["hits"])), "key")
    elif k == "shape_count":
        need(a.answer_text == str(d["counts"][d["target"]]) and len(set(d["kinds"])) == len(d["kinds"]), "count")
    elif k in ("shape_match", "case_match", "picture_word"):
        key = {"shape_match": "shapes", "case_match": "letters", "picture_word": "icons"}[k]
        need(len(set(d[key])) == len(d[key]) and sorted(d["order"]) == list(range(len(d[key]))), "pairs")
    elif k == "pattern_complete":
        unit, seq = d["unit"], d["seq"]
        need(all(seq[i] == seq[i % len(unit)] if i < len(unit) else seq[i] == seq[i - len(unit)]
                 for i in range(len(seq))), "pattern broken")
        need(min(d["blanks"]) >= len(unit), "answer not derivable")
    elif k in ("sort_count", "cut_paste"):
        need(d["icons"][0] != d["icons"][1] and a.answer_text == f"{d['counts'][0]} and {d['counts'][1]}", "key")
    elif k == "size_compare":
        need(len(set(d["sizes"])) == 3, "sizes")
        need(d["sizes"][d["target"]] == (max if d["biggest"] else min)(d["sizes"]), "wrong answer")
    elif k == "measure_compare":
        need(d["lengths"][0] != d["lengths"][1], "equal lengths")
    elif k == "size_order":
        need(sorted(d["ranks"]) == list(range(1, len(d["ranks"]) + 1)), "ranks")
    elif k == "alphabet_seq":
        need(a.answer_text == ", ".join(d["values"][i] for i in d["blanks"]), "key")
        need(all(ord(d["values"][i + 1]) - ord(d["values"][i]) == 1 for i in range(len(d["values"]) - 1)), "order")
    elif k == "letter_trace":
        need(len(d["letters"]) == len(set(d["letters"])), "duplicates")
    elif k == "beginning_sound":
        need(d["icon"] in ICONS and d["letter"] == ICONS[d["icon"]][0][0].upper(), "wrong letter")
        need(d["letter"] in d["choices"] and len(set(d["choices"])) == 3, "choices")
    elif k == "vocab_choice":
        need(d["word"] == ICONS[d["icon"]][0] and d["word"] in d["choices"] and len(set(d["choices"])) == 3,
             "choices")
    elif k == "missing_letter":
        need(d["word"] == ICONS[d["icon"]][0].upper() and a.answer_text == d["word"][d["index"]], "word")
    elif k == "rhyme":
        fam = d["family"]
        need(d["word"] in fam and d["rhymes"] in fam and d["word"] != d["rhymes"], "family")
        need(sum(c in fam for c in d["choices"]) == 1 and len(set(d["choices"])) == 3, "ambiguous choices")
    elif k == "picture_match":
        need(d["choices"][d["answer_index"]] == d["target"] and d["choices"].count(d["target"]) == 1, "match")
    elif k == "spot_diff":
        need(all(d["left"][i] != d["right"][i] for i in d["changed"]), "no difference")
        need(all(d["left"][i] == d["right"][i] for i in range(len(d["left"])) if i not in d["changed"]), "extra")
    elif k == "odd_one_out":
        need(d["values"].count(d["odd"]) == 1 and len(set(d["values"])) == 2, "odd")
    elif k == "clue_match":
        from data.questions import CLUES
        good, _ = CLUES[d["clue"]]
        need(sum(c in good for c in d["choices"]) == 1 and d["correct"] in good, "ambiguous clue")
    elif k == "maze":
        path = d["path"]
        need(path[0] == (0, 0) and path[-1] == (d["size"] - 1,) * 2, "maze ends")
        need(all(frozenset((path[i], path[i + 1])) in d["open_"] for i in range(len(path) - 1)), "path blocked")
        need(d["size"] == limit("maze", age, diff), "maze size")
    elif k == "colour_by_rule":
        need(len(set(d["colours"])) == len(d["colours"]) and len(set(d["spots"])) == len(d["spots"]), "rules")
    return bad
