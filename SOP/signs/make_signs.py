#!/usr/bin/env python3
"""Text-only lab safety signs, 8.5 x 5.5 in, two to a US Letter sheet (issue #506).

Each sign's words are set as large as they will fit inside its border: every way of
breaking the text into lines is tried, and the one that allows the biggest type wins.
A sign can instead spell out its own line breaks with " / ", which is how the signs
below avoid ending a line on a word like "IN" when that costs only a little size.

    python3 SOP/signs/make_signs.py

writes, next to this file:

    safety-signs-letter.pdf   the file to print: Letter pages, two signs each
    <name>.pdf                each sign on its own 8.5 x 5.5 in page
    previews/<name>.png       a picture of each sign, and of each printed page

Needs reportlab, and pymupdf for the previews: pip install reportlab pymupdf
"""
from __future__ import annotations

import argparse
import itertools
from pathlib import Path

from reportlab.lib.colors import black, Color
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent

# (file name, text). " / " marks a line break; leave the breaks out to let the script pick.
SIGNS = [
    ("gloves", "PUT ON GLOVES / BEFORE / TOUCHING / ANYTHING / IN CONTAINMENT"),
    ("ipa-wipe", "WIPE DOWN / TOOLS WITH IPA / BEFORE / REMOVING THEM / FROM / CONTAINMENT"),
    ("respirator", "DO NOT OPEN / ANY JARS / WITHOUT / WEARING / A RESPIRATOR"),
]

SIGN_W, SIGN_H = 8.5 * inch, 5.5 * inch  # two of these, one above the other, make a Letter page
BORDER_INSET = 0.3 * inch  # sign edge to border; most printers can't print the outer ~0.25 in
BORDER_WIDTH = 4  # pt
BORDER_RADIUS = 0.2 * inch
PADDING = 0.18 * inch  # border to text
GAP = 0.35  # space between lines, as a fraction of the height of a capital letter
MAX_GAP = 0.6  # the most that space may grow to, to fill the height when the width is the limit

# Liberation Sans and Arial have identical metrics, so any of these gives the same layout.
FONT_FILES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",  # Debian, Ubuntu
    "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",  # Fedora
    "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",  # Arch
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",  # macOS
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",  # Windows
]


def load_font() -> tuple[str, float]:
    """Register a bold sans-serif font. Returns its name and its capital height in em."""
    for path in FONT_FILES:
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont("SignBold", path))  # embedded (subset) in the PDF
            return "SignBold", pdfmetrics.getFont("SignBold").face.capHeight / 1000
    print("No Liberation Sans Bold or Arial Bold found; using the PDF's built-in Helvetica-Bold.")
    return "Helvetica-Bold", 0.718  # CapHeight from the Helvetica-Bold AFM


def line_options(text: str):
    """The text's own line breaks if it has any, otherwise every way of breaking it."""
    if " / " in text:
        yield [line.strip() for line in text.split(" / ")]
        return
    words = text.split()
    for k in range(1, len(words) + 1):
        for cuts in itertools.combinations(range(1, len(words)), k - 1):
            ends = (0, *cuts, len(words))
            yield [" ".join(words[a:b]) for a, b in zip(ends, ends[1:])]


def fit(text: str, font: str, cap: float, box_w: float, box_h: float):
    """Largest font size for the text in a box_w x box_h box: (size, lines, gap between lines)."""
    best = None
    for lines in line_options(text):
        k = len(lines)
        widest = max(pdfmetrics.stringWidth(line, font, 1) for line in lines)
        size = min(box_w / widest, box_h / (cap * (k + (k - 1) * GAP)))
        if best is None or size > best[0]:
            best = (size, lines)
    size, lines = best
    k = len(lines)
    gap = GAP if k == 1 else min(MAX_GAP, (box_h / (cap * size) - k) / (k - 1))
    return size, lines, gap * cap * size


def draw_sign(c: canvas.Canvas, x: float, y: float, text: str, font: str, cap: float, border: bool):
    """Draw one sign with its lower-left corner at (x, y)."""
    if border:
        c.setStrokeColor(black)
        c.setLineWidth(BORDER_WIDTH)
        c.roundRect(x + BORDER_INSET, y + BORDER_INSET, SIGN_W - 2 * BORDER_INSET,
                    SIGN_H - 2 * BORDER_INSET, BORDER_RADIUS, stroke=1, fill=0)
        inset = BORDER_INSET + BORDER_WIDTH / 2 + PADDING
    else:
        inset = BORDER_INSET
    size, lines, gap = fit(text, font, cap, SIGN_W - 2 * inset, SIGN_H - 2 * inset)
    cap_h = cap * size
    block = len(lines) * cap_h + (len(lines) - 1) * gap
    top = y + SIGN_H / 2 + block / 2  # tops of the first line's capitals, block centred
    c.setFillColor(black)
    c.setFont(font, size)
    for i, line in enumerate(lines):
        c.drawCentredString(x + SIGN_W / 2, top - cap_h - i * (cap_h + gap), line)
    return size, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE, help="output folder (default: next to this script)")
    ap.add_argument("--no-border", action="store_true", help="leave out the border round each sign")
    ap.add_argument("--no-previews", action="store_true", help="skip the PNG previews (no pymupdf needed)")
    args = ap.parse_args()
    font, cap = load_font()
    border = not args.no_border
    args.out.mkdir(parents=True, exist_ok=True)

    # The file to print: two signs per Letter page, with a dashed cut line between them.
    sheet = args.out / "safety-signs-letter.pdf"
    c = canvas.Canvas(str(sheet), pagesize=letter, invariant=1)
    c.setTitle("Lab safety signs, two per Letter page")
    for page in range(0, len(SIGNS), 2):
        for slot, (name, text) in enumerate(SIGNS[page:page + 2]):
            draw_sign(c, 0, SIGN_H if slot == 0 else 0, text, font, cap, border)
        c.setStrokeColor(Color(0.55, 0.55, 0.55))
        c.setLineWidth(0.6)
        c.setDash(6, 4)
        c.line(0, SIGN_H, letter[0], SIGN_H)
        c.setDash()
        c.showPage()
    c.save()

    # Each sign on its own page, at its finished size.
    for name, text in SIGNS:
        c = canvas.Canvas(str(args.out / f"{name}.pdf"), pagesize=(SIGN_W, SIGN_H), invariant=1)
        c.setTitle(f"Lab safety sign: {text.replace(' / ', ' ')}")
        size, lines = draw_sign(c, 0, 0, text, font, cap, border)
        c.showPage()
        c.save()
        print(f"{name}.pdf: {size:.1f} pt, capitals {cap * size / inch:.2f} in tall: {' / '.join(lines)}")

    if args.no_previews:
        return
    import pymupdf

    previews = args.out / "previews"
    previews.mkdir(exist_ok=True)
    for name, _ in SIGNS:
        with pymupdf.open(args.out / f"{name}.pdf") as doc:
            doc[0].get_pixmap(dpi=100).save(previews / f"{name}.png")
    with pymupdf.open(sheet) as doc:
        for i, page in enumerate(doc, 1):
            page.get_pixmap(dpi=60).save(previews / f"safety-signs-letter-page{i}.png")
    print(f"wrote {sheet.name}, {len(SIGNS)} single-sign PDFs and previews in {args.out}")


if __name__ == "__main__":
    main()
