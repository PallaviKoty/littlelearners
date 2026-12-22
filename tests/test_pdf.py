import io
import itertools

import pytest
from pypdf import PdfReader  # noqa: F401  (installed via requirements-dev)

from core.models import Settings
from core.pdf_generator import PAGE_SIZES, overflow_report, page_counts, worksheet_pdf, worksheet_svgs
from core.worksheet_generator import generate_worksheet
from data.activity_library import CATEGORIES, THEMES


def reader(pdf):
    return PdfReader(io.BytesIO(pdf))


def test_pdf_is_valid_and_a4_by_default():
    ws = generate_worksheet(Settings(count=20), seed=1)
    pdf = worksheet_pdf(ws)
    assert pdf.startswith(b"%PDF")
    box = reader(pdf).pages[0].mediabox
    assert (round(float(box.width)), round(float(box.height))) == (595, 842)


def test_us_letter_size():
    ws = generate_worksheet(Settings(paper="US Letter", count=5), seed=1)
    box = reader(worksheet_pdf(ws)).pages[0].mediabox
    assert (round(float(box.width)), round(float(box.height))) == (612, 792)


def test_large_worksheet_has_several_pages():
    ws = generate_worksheet(Settings(count=20, answer_key=False), seed=1)
    assert len(reader(worksheet_pdf(ws)).pages) >= 3


def test_answer_key_is_on_separate_pages():
    ws = generate_worksheet(Settings(count=20, answer_key=True), seed=1)
    work, key = page_counts(ws)
    assert key >= 1
    assert len(reader(worksheet_pdf(ws)).pages) == work + key
    assert len(worksheet_pdf(ws, include_key=False)) < len(worksheet_pdf(ws, include_key=True))
    pages = reader(worksheet_pdf(ws)).pages
    assert "Answer Key" not in pages[0].extract_text()
    assert "Answer Key" in pages[work].extract_text()


def test_no_answer_key_when_not_wanted_or_not_possible():
    ws = generate_worksheet(Settings(count=5, answer_key=False), seed=1)
    assert page_counts(ws)[1] == 0
    tracing = generate_worksheet(Settings(category="Fine motor skills", topic="Trace numbers", count=5), seed=1)
    assert page_counts(tracing)[1] == 0


def test_name_title_and_disclaimer_appear_in_pdf():
    ws = generate_worksheet(Settings(name="Emma", count=5), seed=1)
    text = reader(worksheet_pdf(ws)).pages[0].extract_text()
    assert "Emma" in text
    assert "playful early learning" in text
    assert "Every child develops at their own pace" in text


def test_black_and_white_and_colour_both_work():
    for colour in (True, False):
        pdf = worksheet_pdf(generate_worksheet(Settings(colour=colour, count=5), seed=4))
        assert len(pdf) > 3000


def test_svg_preview_matches_page_count():
    ws = generate_worksheet(Settings(count=20), seed=1)
    work, key = page_counts(ws)
    svgs = worksheet_svgs(ws)
    assert len(svgs) == work + key
    assert all("<svg" in s for s in svgs)


def test_nothing_overflows_for_any_category_age_difficulty_theme_or_paper():
    themes = itertools.cycle(THEMES)
    problems = []
    for cat in CATEGORIES:
        for age in range(3):
            for diff in range(3):
                for paper in PAGE_SIZES:
                    for seed in range(2):
                        ws = generate_worksheet(Settings(age=age, category=cat, difficulty=diff, count=20,
                                                         paper=paper, theme=next(themes)), seed)
                        problems += overflow_report(ws)
    assert problems == []
