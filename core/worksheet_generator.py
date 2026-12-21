"""Turns a parent's choices into a validated Worksheet."""

import random
import re

from core.models import Ctx, Settings, Worksheet
from core.worksheet_templates import BUILDERS
from core.worksheet_validator import validate_activity, validate_settings
from data.activity_library import (CATEGORIES, MIXED_TOPIC, available_topics, available_types,  # noqa: F401
                                   kinds_for)

MAX_TRIES = 40


def clean_name(name):
    """Keep only letters, spaces, hyphens and apostrophes; max 20 characters."""
    name = re.sub(r"[^A-Za-z\u00C0-\u024F '\-]", "", name or "").strip()
    return re.sub(r"\s+", " ", name)[:20]


def make_title(settings):
    topic = settings.topic if settings.topic != MIXED_TOPIC else settings.category
    name = clean_name(settings.name)
    if name:
        possessive = name + ("'" if name.lower().endswith("s") else "'s")
        return f"{possessive} {topic} Worksheet"
    return f"{topic} Worksheet"


def _topic_of(settings, kind):
    topics = CATEGORIES[settings.category]["topics"]
    if settings.topic != MIXED_TOPIC:
        return settings.topic
    return next(t for t, kinds in topics.items() if kind in kinds)


def generate_worksheet(settings: Settings, seed: int = 0) -> Worksheet:
    """Build a worksheet. The same settings and seed always give the same worksheet."""
    problems = validate_settings(settings)
    if problems:
        raise ValueError("; ".join(problems))
    kinds = kinds_for(settings.category, settings.topic, settings.age, settings.wtype)
    rng = random.Random(seed)
    ctx = Ctx(rng, settings.age, settings.difficulty, settings.theme)
    activities, seen, order = [], set(), []
    while len(activities) < settings.count:
        if not order:
            order = kinds[:]
            rng.shuffle(order)
        kind = order.pop()
        activity = fallback = None
        for _ in range(MAX_TRIES):
            candidate = BUILDERS[kind](ctx)
            if validate_activity(candidate, settings.age, settings.difficulty):
                continue
            if candidate.sig not in seen:
                activity = candidate
                break
            fallback = candidate
        if activity is None:
            if fallback is None:
                raise RuntimeError(f"Could not build a valid '{kind}' activity")
            activity = fallback  # this kind has run out of variety; repeat is better than failing        seen.add(activity.sig)
        activity.topic = _topic_of(settings, kind)
        activities.append(activity)
    return Worksheet(settings=settings, title=make_title(settings), activities=activities, seed=seed)
