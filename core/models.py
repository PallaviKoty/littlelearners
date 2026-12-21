"""Plain data classes shared by the generator, validator and PDF code."""

import random
from dataclasses import dataclass, field
from typing import Callable

from data.activity_library import MIXED_TOPIC, MIXED_TYPE, THEMES, limit
from core.drawing import ICONS


@dataclass
class Settings:
    """Everything a parent chooses. Only the optional first name is personal data."""
    age: int = 0                      # 0 = 3-4, 1 = 4-5, 2 = 5-6
    category: str = "Numeracy"
    topic: str = MIXED_TOPIC
    wtype: str = MIXED_TYPE
    difficulty: int = 1               # 0 easy, 1 standard, 2 challenge
    count: int = 10
    paper: str = "A4"
    theme: str = "Animals"
    name: str = ""
    colour: bool = True
    answer_key: bool = True


@dataclass
class Activity:
    kind: str
    topic: str
    wtype: str
    prompt: str
    body_h: float
    draw: Callable                    # draw(pen, width, height, show_answer)
    has_answer: bool = False
    answer_text: str = ""
    sig: tuple = ()
    data: dict = field(default_factory=dict)


@dataclass
class Worksheet:
    settings: Settings
    title: str
    activities: list
    seed: int


class Ctx:
    """Helper handed to every activity builder: random numbers, limits and icons."""

    def __init__(self, rng, age, diff, theme):
        self.rng, self.age, self.diff, self.theme = rng, age, diff, theme

    def lim(self, name):
        return limit(name, self.age, self.diff)

    @property
    def max_n(self):
        return self.lim("max_n")

    def icons(self, n):
        """n different icons, preferring the chosen theme."""
        pool = list(THEMES[self.theme]["icons"])
        self.rng.shuffle(pool)
        rest = [i for i in ICONS if i not in pool]
        self.rng.shuffle(rest)
        return (pool + rest)[:n]

    def icon(self):
        return self.icons(1)[0]

    def other_icons(self, n, avoid):
        pool = [i for i in self.icons(len(ICONS)) if i not in avoid]
        return pool[:n]
