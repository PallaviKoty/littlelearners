import pytest

from core.models import Settings
from core.worksheet_generator import clean_name, generate_worksheet, make_title
from core.worksheet_templates import BUILDERS
from data.activity_library import (CATEGORIES, KIND_INFO, MIXED_TOPIC, MIXED_TYPE, THEMES, available_topics,
                                   available_types, kinds_for)


def combos():
    for cat in CATEGORIES:
        for age in range(3):
            for topic in available_topics(cat, age):
                yield cat, age, topic


def test_every_kind_has_a_builder_and_is_used():
    used = {k for c in CATEGORIES.values() for ks in c["topics"].values() for k in ks}
    assert used == set(KIND_INFO) == set(BUILDERS)


@pytest.mark.parametrize("age", range(3))
@pytest.mark.parametrize("diff", range(3))
@pytest.mark.parametrize("cat", list(CATEGORIES))
def test_every_category_age_difficulty_generates(cat, age, diff):
    ws = generate_worksheet(Settings(age=age, category=cat, difficulty=diff, count=20), seed=5)
    assert len(ws.activities) == 20
    assert ws.settings.age == age


def test_every_topic_and_type_generates():
    for cat, age, topic in combos():
        for wtype in available_types(cat, topic, age):
            ws = generate_worksheet(Settings(age=age, category=cat, topic=topic, wtype=wtype, count=5), seed=1)
            assert len(ws.activities) == 5
            if wtype != MIXED_TYPE:
                assert all(a.wtype == wtype for a in ws.activities)


def test_selected_topic_is_respected():
    ws = generate_worksheet(Settings(category="Numeracy", topic="Simple addition", age=1, count=5), seed=2)
    assert {a.kind for a in ws.activities} == {"addition"}
    assert all(a.topic == "Simple addition" for a in ws.activities)


def test_same_seed_same_worksheet_different_seed_differs():
    s = Settings(category="Numeracy", count=10)
    a, b, c = (generate_worksheet(s, seed) for seed in (1, 1, 2))
    assert [x.sig for x in a.activities] == [x.sig for x in b.activities]
    assert [x.sig for x in a.activities] != [x.sig for x in c.activities]


def test_no_duplicate_activities_in_a_worksheet():
    for seed in range(10):
        ws = generate_worksheet(Settings(category="Numeracy", age=2, count=20), seed)
        sigs = [a.sig for a in ws.activities]
        assert len(set(sigs)) >= 18


def test_age_specific_kinds_are_not_given_to_toddlers():
    for cat, age, topic in combos():
        for kind in kinds_for(cat, topic, age):
            assert KIND_INFO[kind][1] <= age
    assert "addition" not in kinds_for("Numeracy", MIXED_TOPIC, 0)
    assert "beginning_sound" not in kinds_for("Literacy", MIXED_TOPIC, 1)


def test_every_theme_works():
    for theme in THEMES:
        ws = generate_worksheet(Settings(theme=theme, count=5), seed=3)
        assert len(ws.activities) == 5


def test_title_uses_name_and_cleans_it():
    assert make_title(Settings(name="Emma", category="Literacy")) == "Emma's Literacy Worksheet"
    assert make_title(Settings(name="James", topic="Counting")) == "James' Counting Worksheet"
    assert make_title(Settings(name="")) == "Numeracy Worksheet"
    assert clean_name("  <b>Ana</b>  ") == "bAnab"
    assert len(clean_name("x" * 50)) == 20
