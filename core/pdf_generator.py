"""Lays worksheets out on pages and exports them as PDF (for printing) and SVG (for the preview).

Every page is a ReportLab Drawing, so the on-screen preview is exactly what gets printed.
"""

import io
from dataclasses import dataclass

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Group
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

from core.drawing import Pen, Style
from data.activity_library import AGE_GROUPS, DIFFICULTIES, MIXED_TOPIC, THEMES

PAGE_SIZES = {"A4": (595.28, 841.89), "US Letter": (612.0, 792.0)}
MARGIN = 36
GAP = 12
PAD = 8
HEADER_H = 92
FOOTER_H = 36
PROMPT_SIZE, PROMPT_LEAD = 11, 14
BADGE_R = 11
DISCLAIMER = ("These activities are intended for playful early learning. Every child develops at their own pace. "
              "Please adapt activities to your child's needs.")

# Activities whose drawings are small enough to share a row; everything else gets the full width.
HALF_KINDS = {
    "count_objects", "count_choose", "number_match", "number_find", "more_less", "addition", "subtraction",
    "shape_count", "shape_match", "shape_find", "size_compare", "measure_compare", "size_order", "odd_one_out",
    "clue_match", "case_match", "picture_word", "alphabet_find", "sort_count", "cut_paste", "maze",
    "draw_complete", "creative_numletter", "finish_picture", "story_end", "colour_by_rule", "spot_diff",
    "connect_dots",
}


@dataclass
class Cell:
    number: int
    activity: object
    x: float
    y: float          # top of the cell, measured from the top of the page content area
    w: float
    h: float
    lines: list


def _style(ws):
    theme = THEMES[ws.settings.theme]
    return Style(ws.settings.colour, theme["accent"], theme["tint"])


def _prompt_lines(text, cell_w):
    return simpleSplit(text, "Helvetica-Bold", PROMPT_SIZE, cell_w - 2 * PAD - 2 * BADGE_R - 8)


def _cell_height(activity, lines):
    head = max(len(lines) * PROMPT_LEAD, 2 * BADGE_R)
    return PAD + head + 6 + activity.body_h + PAD


def _layout(items, paper):
    """items: [(number, activity)]. Returns pages, each a list of Cells (y = distance from content top)."""
    pw, ph = PAGE_SIZES[paper]
    content_w = pw - 2 * MARGIN
    half_w = (content_w - GAP) / 2
    area_h = ph - 2 * MARGIN - HEADER_H - FOOTER_H
    rows, pending = [], None

    def full_row(item):
        n, a = item
        lines = _prompt_lines(a.prompt, content_w)
        return [(n, a, 0, content_w, lines)]

    for item in items:
        n, a = item
        if a.kind in HALF_KINDS:
            if pending is None:
                pending = item
            else:
                (n1, a1), (n2, a2) = pending, item
                rows.append([(n1, a1, 0, half_w, _prompt_lines(a1.prompt, half_w)),
                             (n2, a2, half_w + GAP, half_w, _prompt_lines(a2.prompt, half_w))])
                pending = None
        else:
            if pending is not None:
                rows.append(full_row(pending))
                pending = None
            rows.append(full_row(item))
    if pending is not None:
        rows.append(full_row(pending))

    pages, current, y = [], [], 0.0
    for row in rows:
        heights = [_cell_height(a, lines) for _, a, _, _, lines in row]
        h = max(heights)
        if y + h > area_h and current:
            pages.append(current)
            current, y = [], 0.0
        for (n, a, x, w, lines) in row:
            current.append(Cell(n, a, x, y, w, h, lines))
        y += h + GAP
    if current:
        pages.append(current)
    return pages or [[]]


def _fit_text(text, font, size, width):
    while size > 6 and stringWidth(text, font, size) > width:
        size -= 0.5
    return size


def _draw_header(g, ws, style, pw, ph, key):
    top = ph - MARGIN
    cw = pw - 2 * MARGIN
    band = Group()
    pen = Pen(band, style)
    g.add(band)
    pen.rect(MARGIN, top - HEADER_H + 8, cw, HEADER_H - 8, style.tint, True, 1.2, 14, color=style.border)
    pen.circle(MARGIN + 22, top - 20, 10, style.accent, False)
    pen.text(MARGIN + 38, top - 25, "Little Steps Studio", 13, True, "start", style.accent if style.colour else "#000000")
    name = (ws.settings.name or "").strip()
    label = f"Name: {name}" if name else "Name: ______________________"
    pen.text(pw - MARGIN - 14, top - 25, label + "     Date: ____________", 10, False, "end")
    title = f"Answer Key: {ws.title}" if key else ws.title
    size = _fit_text(title, "Helvetica-Bold", 22, cw - 28)
    pen.text(MARGIN + 14, top - 58, title, size, True)
    topic = ws.settings.topic if ws.settings.topic != MIXED_TOPIC else "Mixed practice"
    sub = f"Ages {AGE_GROUPS[ws.settings.age].replace(' years', '')}  |  {ws.settings.category}  |  {topic}  |  " \
          f"{DIFFICULTIES[ws.settings.difficulty]}"
    if key:
        sub = "For grown-ups  |  " + sub
    pen.text(MARGIN + 14, top - 76, sub, _fit_text(sub, "Helvetica", 9.5, cw - 28), False, "start", style.muted)


def _draw_footer(g, style, pw, page_no, total, key):
    pen = Pen(g, style)
    y = MARGIN
    size = _fit_text(DISCLAIMER, "Helvetica", 6.5, pw - 2 * MARGIN)
    pen.text(pw / 2, y + 18, DISCLAIMER, size, False, "middle", style.muted)
    pen.line(MARGIN, y + 29, pw - MARGIN, y + 29, 0.6, color=style.border)
    left = "Little Steps Studio  ·  Little learners. Big discoveries."
    pen.text(MARGIN, y + 4, left, 8, False, "start", style.muted)
    pen.text(pw - MARGIN, y + 4, ("Answer key  ·  " if key else "") + f"Page {page_no} of {total}", 8, False,
             "end", style.muted)


def _draw_cell(g, cell, style, pw, ph, show_answer, report=None):
    top = ph - MARGIN - HEADER_H - cell.y
    x0 = MARGIN + cell.x
    y0 = top - cell.h
    pen = Pen(g, style)
    pen.rect(x0, y0, cell.w, cell.h, "white", True, 1.2, 12, color=style.border)
    pen.circle(x0 + PAD + BADGE_R, top - PAD - BADGE_R, BADGE_R, style.accent, False)
    pen.text(x0 + PAD + BADGE_R, top - PAD - BADGE_R - 4, cell.number, 11, True, "middle", "#FFFFFF")
    tx = x0 + PAD + 2 * BADGE_R + 8
    for i, line in enumerate(cell.lines):
        pen.text(tx, top - PAD - 11 - i * PROMPT_LEAD + (BADGE_R - 6 if len(cell.lines) == 1 else 0), line,
                 PROMPT_SIZE, True)
    head = max(len(cell.lines) * PROMPT_LEAD, 2 * BADGE_R)
    body_w = cell.w - 2 * PAD
    body_h = cell.activity.body_h
    body_y = y0 + PAD + (cell.h - 2 * PAD - head - 6 - body_h) / 2
    body = Group()
    body.translate(x0 + PAD, body_y)
    g.add(body)
    cell.activity.draw(Pen(body, style), body_w, body_h, show_answer)
    if report is not None:
        report.append((cell, body, body_w, body_h, x0 + PAD, body_y))


def _page(ws, style, cells, page_no, total, show_answer, key, report=None):
    pw, ph = PAGE_SIZES[ws.settings.paper]
    d = Drawing(pw, ph)
    bg = Group()
    Pen(bg, style).rect(0, 0, pw, ph, "white", False)
    d.add(bg)
    _draw_header(d, ws, style, pw, ph, key)
    for cell in cells:
        _draw_cell(d, cell, style, pw, ph, show_answer, report)
    _draw_footer(d, style, pw, page_no, total, key)
    return d


def build_pages(ws, include_key=None, report=None):
    """Return the list of page Drawings: worksheet pages, then answer-key pages (if wanted)."""
    style = _style(ws)
    items = [(i + 1, a) for i, a in enumerate(ws.activities)]
    work = _layout(items, ws.settings.paper)
    want_key = ws.settings.answer_key if include_key is None else include_key
    keyed = [(n, a) for n, a in items if a.has_answer]
    key_pages = _layout(keyed, ws.settings.paper) if (want_key and keyed) else []
    total = len(work) + len(key_pages)
    pages = [_page(ws, style, cells, i + 1, total, False, False, report) for i, cells in enumerate(work)]
    pages += [_page(ws, style, cells, len(work) + i + 1, total, True, True, report)
              for i, cells in enumerate(key_pages)]
    return pages


def page_counts(ws):
    items = [(i + 1, a) for i, a in enumerate(ws.activities)]
    keyed = [(n, a) for n, a in items if a.has_answer]
    return (len(_layout(items, ws.settings.paper)),
            len(_layout(keyed, ws.settings.paper)) if (ws.settings.answer_key and keyed) else 0)


def worksheet_pdf(ws, include_key=None):
    """Create the printable PDF and return its bytes."""
    pages = build_pages(ws, include_key)
    buf = io.BytesIO()
    pw, ph = PAGE_SIZES[ws.settings.paper]
    c = canvas.Canvas(buf, pagesize=(pw, ph))
    c.setTitle(ws.title)
    c.setAuthor("Little Steps Studio")
    c.setSubject("Printable early learning worksheet")
    for d in pages:
        renderPDF.draw(d, c, 0, 0)
        c.showPage()
    c.save()
    return buf.getvalue()


def worksheet_svgs(ws, include_key=None):
    """One SVG string per page, for the on-screen preview."""
    out = []
    for d in build_pages(ws, include_key):
        svg = renderSVG.drawToString(d)
        out.append(svg)
    return out


def overflow_report(ws, include_key=True, tolerance=1.5):
    """List activities whose drawing spills outside its allotted box (empty list = everything fits)."""
    report, problems = [], []
    build_pages(ws, include_key, report)
    for cell, body, bw, bh, tx, ty in report:
        x0, y0, x1, y1 = body.getBounds()
        x0, x1, y0, y1 = x0 - tx, x1 - tx, y0 - ty, y1 - ty
        if x0 < -tolerance or y0 < -tolerance or x1 > bw + tolerance or y1 > bh + tolerance:
            problems.append(f"#{cell.number} {cell.activity.kind}: bounds ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) "
                            f"vs box {bw:.0f}x{bh:.0f}")
    return problems
