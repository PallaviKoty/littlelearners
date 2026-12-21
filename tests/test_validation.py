import random

import pytest

from core.models import Ctx, Settings
from core.worksheet_generator import generate_worksheet
from core.worksheet_templates import BUILDERS
from core.worksheet_validator import validate_activity, validate_settings
from data.activity_library import KIND_INFO, LIMITS, MIXED_TOPIC, THEMES


@pytest.mark.parametrize("kind", sorted(BUILDERS))
def test_every_activity_is_correct_for_every_age_difficulty(kind):
    for age in range(3):
        if KIND_INFO[kind][1] > age:
            continue
        for diff in range(3):
            for seed in range(30):
                ctx = Ctx(random.Random(seed), age, diff, list(THEMES)[seed % len(THEMES)])
                activity = BUILDERS[kind](ctx)
                assert validate_activity(activity, age, diff) == []


def test_arithmetic_answers_are_right():
    for seed in range(200):
        ctx = Ctx(random.Random(seed), 2, 2, "Animals")
        add = BUILDERS["addition"](ctx)
        assert int(add.answer_text) == add.data["a"] + add.data["b"]
        sub = BUILDERS["subtraction"](ctx)
        assert int(sub.answer_text) == sub.data["a"] - sub.data["b"] >= 0


def test_numbers_stay_within_age_limits():
    for age in range(3):
        for diff in range(3):
            for seed in range(50):
                ctx = Ctx(random.Random(seed), age, diff, "Space")
                assert BUILDERS["count_objects"](ctx).data["n"] <= LIMITS["max_n"][age][diff]


def test_validator_catches_a_wrong_answer():
    ctx = Ctx(random.Random(1), 1, 1, "Animals")
    activity = BUILDERS["addition"](ctx)
    activity.answer_text = str(int(activity.answer_text) + 1)
    assert validate_activity(activity, 1, 1)


def test_validator_catches_numbers_too_big():
    ctx = Ctx(random.Random(1), 2, 2, "Animals")
    activity = BUILDERS["count_objects"](ctx)
    assert validate_activity(activity, 0, 0)


@pytest.mark.parametrize("bad", [dict(age=7), dict(difficulty=9), dict(count=3), dict(paper="A0"),
                                 dict(theme="Nope"), dict(category="Nope"), dict(topic="Nope")])
def test_invalid_settings_are_reported(bad):
    assert validate_settings(Settings(**bad))
    with pytest.raises(ValueError):
        generate_worksheet(Settings(**bad))


def test_impossible_combination_is_reported():
    s = Settings(category="Literacy", topic="Rhyming words", age=0)
    assert validate_settings(s)


def test_default_settings_are_valid():
    assert validate_settings(Settings()) == []
    assert Settings().topic == MIXED_TOPIC
