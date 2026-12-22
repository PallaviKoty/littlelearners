"""Build the sellable PDF packs into the products/ folder.

Run from the project folder:  .venv\Scripts\python tools\make_packs.py
The files are the ones you upload to Payhip. The same seeds always give the same PDFs.
"""

import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from core.models import Settings
from core.pdf_generator import build_pages, page_counts
from core.worksheet_generator import generate_worksheet
from data.activity_library import CATEGORIES, MIXED_TOPIC

OUT = Path(__file__).resolve().parent.parent / "products"
THEME_CYCLE = ["Animals", "Nature", "Space", "Under the sea", "Transport", "Dinosaurs", "Farm", "Food",
               "Shapes and colours", "Fantasy"]
NUMERACY = ["Number recognition", "Counting", "Number tracing", "Number matching", "More and less",
            "Number sequencing", "Simple addition", "Simple subtraction", "Shapes", "Patterns"]
LITERACY = ["Alphabet recognition", "Uppercase and lowercase matching", "Letter tracing", "Beginning sounds",
            "Picture and word matching", "Simple vocabulary", "Missing letters", "Rhyming words",
            "Pre-writing exercises"]
DISCLAIMER = ("These activities are intended for playful early learning. Every child develops at their own "
              "pace. Please adapt activities to your child's needs.")


def make_ws(category, topic, age, theme, seed):
    """One validated worksheet, or None if that topic is not offered for this age."""
    s = Settings(age=age, category=category, topic=topic, difficulty=1, count=10, theme=theme)
    try:
        return generate_worksheet(s, seed)
    except Exception as exc:
        print(f"  skipped {topic} (age {age}): {exc}")
        return None


def collect(specs, seed0=100):
    out, n = [], 0
    for category, topic in specs:
        for age in range(3):
            ws = make_ws(category, topic, age, THEME_CYCLE[n % len(THEME_CYCLE)], seed0 + n)
            n += 1
            if ws:
                out.append(ws)
    return out


def cover(c, title, subtitle, count):
    w, h = A4
    c.setFillColor(HexColor("#FFF4CC"))
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setFillColor(HexColor("#2B2D42"))
    c.setFont("Helvetica-Bold", 34)
    c.drawCentredString(w / 2, h - 250, title)
    c.setFont("Helvetica", 18)
    c.drawCentredString(w / 2, h - 290, subtitle)
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(w / 2, h - 350, f"{count} printable worksheets, ages 3-6, with answer keys")
    c.setFont("Helvetica", 12)
    c.drawCentredString(w / 2, 120, "Little Steps Studio - Little learners. Big discoveries.")
    c.setFont("Helvetica", 9)
    c.drawCentredString(w / 2, 100, "Print at home on A4 paper for personal or classroom use.")
    cut = DISCLAIMER.rfind(" ", 0, 95)
    c.drawCentredString(w / 2, 84, DISCLAIMER[:cut])
    c.drawCentredString(w / 2, 72, DISCLAIMER[cut + 1:])
    c.showPage()


def write_pack(filename, title, subtitle, worksheets):
    """Cover, then all worksheets, then every answer key together at the end."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(title)
    c.setAuthor("Little Steps Studio")
    cover(c, title, subtitle, len(worksheets))
    keys = []
    for ws in worksheets:
        pages = build_pages(ws, include_key=True)
        n_work, _ = page_counts(ws)
        for d in pages[:n_work]:
            renderPDF.draw(d, c, 0, 0)
            c.showPage()
        keys += pages[n_work:]
    for d in keys:
        renderPDF.draw(d, c, 0, 0)
        c.showPage()
    c.save()
    path = OUT / filename
    path.write_bytes(buf.getvalue())
    print(f"{path.name}: {len(worksheets)} worksheets, {path.stat().st_size // 1024} KB")


def main():
    OUT.mkdir(exist_ok=True)
    num = [("Numeracy", t) for t in NUMERACY]
    lit = [("Literacy", t) for t in LITERACY]
    write_pack("Numeracy_Starter_Pack.pdf", "Numeracy Starter Pack",
               "Counting, numbers, shapes and patterns", collect(num))
    write_pack("Letters_and_Early_Literacy_Pack.pdf", "Letters & Early Literacy Pack",
               "Alphabet, tracing, sounds and first words", collect(lit, 300))
    bundle = []
    for i, category in enumerate(CATEGORIES):
        for j in range(2):
            for age in range(3):
                theme = THEME_CYCLE[(i * 2 + j + age) % len(THEME_CYCLE)]
                ws = make_ws(category, MIXED_TOPIC, age, theme, 500 + i * 10 + j * 3 + age)
                if ws:
                    bundle.append(ws)
    write_pack("Complete_Worksheet_Bundle.pdf", "Complete Worksheet Bundle",
               "All six learning areas in one bundle", bundle + collect(num + lit, 700))


if __name__ == "__main__":
    main()
