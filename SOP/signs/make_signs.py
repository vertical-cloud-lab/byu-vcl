#!/usr/bin/env python3
"""Lab safety signs, 8.5 x 5.5 in, two to a US Letter sheet (issue #506).

Each sign is an OSHA caution sign (29 CFR 1910.145(c)(2) and (d)(4)), with three parts, top to
bottom:

    header  a black panel with CAUTION in yellow letters
    text    the instruction, in black bold capitals on yellow, as large as it will fit
    note    one or two short lines in smaller type: the hazard behind the instruction, or how to
            follow it

`--plain` leaves out the header and the note and prints black on white: the text-only signs first
asked for in issue #506. README.md gives the sources for the wording and the layout.

The instruction is set as large as it will fit: every way of breaking it into lines is tried, and
the one that allows the biggest type wins. A sign can instead spell out its own line breaks with
" / ", which is how the signs below avoid ending a line on a word like "IN". " / " also breaks a
note's lines.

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

from reportlab.lib.colors import Color, HexColor, black, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent

# header: a key of HEADERS. text: the instruction; " / " marks a line break, so leave the breaks
# out to let the script pick. note: smaller type under the instruction.
SIGNS = [
    dict(name="gloves", header="CAUTION",
         text="PUT ON NITRILE / GLOVES BEFORE / TOUCHING ANYTHING / IN CONTAINMENT",
         note="Metal powder settles on every surface in here. / "
              "Take them off inside before you leave; wash your hands."),
    dict(name="ipa-wipe", header="CAUTION",
         text="WIPE DOWN TOOLS / WITH IPA BEFORE / REMOVING THEM / FROM CONTAINMENT",
         note="Brush or vacuum off loose powder first, then wipe with / "
              "isopropyl alcohol (IPA). Never blow powder off."),
    # Two respirator signs: the half mask is enough for small amounts of Al or Si powder, and the full
    # face is for the atomizer and everything else (README.md, "Full face or half mask").
    dict(name="respirator-powder", header="CAUTION",
         text="WEAR A RESPIRATOR / AND GOGGLES / TO OPEN JARS / OR HANDLE POWDER",
         note="Al or Si powder: a half mask with P100 filters will do. / "
              "Copper, NAB, sieving or spills: the full-face respirator."),
    dict(name="respirator-atomizer", header="CAUTION",
         text="PUT ON A FULL-FACE / RESPIRATOR / BEFORE OPENING / THE ATOMIZER",
         note="Keep it on to collect powder and clean the chamber. / "
              "Breathing fine metal powder may cause asthma."),
]

SIGN_W, SIGN_H = 8.5 * inch, 5.5 * inch  # two of these, one above the other, make a Letter page
BORDER_INSET = 0.3 * inch  # sign edge to border; most printers can't print the outer ~0.25 in
BORDER_WIDTH = 4  # pt
BORDER_RADIUS = 0.2 * inch
PADDING = 0.18 * inch  # border or header panel to text
GAP = 0.35  # space between lines, as a fraction of the height of a capital letter
MAX_GAP = 0.6  # the most that space may grow to, to fill the height when the width is the limit

HEADER_H = 1.0 * inch  # height of the header panel, from the border's outer edge
HEADER_CAP = 0.5 * inch  # capital height of the header word (smaller if the word is too wide)
NOTE_SIZE = 20  # pt; shrinks if a note line is too wide
NOTE_LEADING = 1.25  # baseline to baseline, as a multiple of the note's size
NOTE_GAP = 0.28 * inch  # instruction to note

# Approximate sRGB for the ANSI Z535.1 safety colours, which 1910.145(d) accepts, from their usual
# Pantone matches. An office printer won't match them exactly; in greyscale, yellow prints light grey.
SAFETY_YELLOW = HexColor("#FFD100")  # Pantone 109 C
SAFETY_GREEN = HexColor("#00AF66")  # Pantone 3405 C

# Header word: (background, panel, panel letters), as 1910.145(d) gives them. Letters on the
# background are black.
HEADERS = {
    "CAUTION": (SAFETY_YELLOW, black, SAFETY_YELLOW),  # (d)(4)
    "SAFETY INSTRUCTIONS": (white, SAFETY_GREEN, white),  # (d)(6)
}

# Liberation Sans and Arial have identical metrics, so either gives the same layout.
FONT_DIRS = [
    "/usr/share/fonts/truetype/liberation/",  # Debian, Ubuntu
    "/usr/share/fonts/liberation-sans/",  # Fedora
    "/usr/share/fonts/liberation/",  # Arch
]
FONT_FILES = {  # name: (Liberation file, Arial files for macOS and Windows)
    "SignBold": ("LiberationSans-Bold.ttf", ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                                             "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]),
    "SignRegular": ("LiberationSans-Regular.ttf", ["/System/Library/Fonts/Supplemental/Arial.ttf",
                                                   "/Library/Fonts/Arial.ttf", "C:/Windows/Fonts/arial.ttf"]),
}
BUILTIN = {"SignBold": ("Helvetica-Bold", 0.718), "SignRegular": ("Helvetica", 0.718)}  # AFM CapHeight


def load_font(name: str) -> tuple[str, float]:
    """Register a sans-serif font, embedded (subset) in the PDF. Returns its name and capital height in em."""
    liberation, arial = FONT_FILES[name]
    for path in [d + liberation for d in FONT_DIRS] + arial:
        if Path(path).exists():
            pdfmetrics.registerFont(TTFont(name, path))
            return name, pdfmetrics.getFont(name).face.capHeight / 1000
    print(f"No Liberation Sans or Arial for {name}; using the PDF's built-in {BUILTIN[name][0]}.")
    return BUILTIN[name]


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


def draw_sign(c: canvas.Canvas, x: float, y: float, sign: dict, fonts: dict, border: bool, plain: bool):
    """Draw one sign with its lower-left corner at (x, y). Returns the instruction's size and lines."""
    bold, bold_cap = fonts["SignBold"]
    regular, regular_cap = fonts["SignRegular"]
    left, bottom = x + BORDER_INSET, y + BORDER_INSET
    width, height = SIGN_W - 2 * BORDER_INSET, SIGN_H - 2 * BORDER_INSET
    top = bottom + height
    edge = BORDER_WIDTH / 2 if border else 0  # how far the border's stroke reaches inside it
    box_left, box_right = left + edge + PADDING, left + width - edge - PADDING
    header = None if plain else sign.get("header")
    note = "" if plain else sign.get("note", "")

    text_top = top - edge - PADDING
    if header:
        background, panel, letters = HEADERS[header]
        c.saveState()  # the colours fill the border's rounded rectangle
        clip = c.beginPath()
        clip.roundRect(left, bottom, width, height, BORDER_RADIUS)
        c.clipPath(clip, stroke=0, fill=0)
        c.setFillColor(background)
        c.rect(left, bottom, width, height, stroke=0, fill=1)
        c.setFillColor(panel)
        c.rect(left, top - HEADER_H, width, HEADER_H, stroke=0, fill=1)
        c.restoreState()
        size = min(HEADER_CAP / bold_cap, (box_right - box_left) / pdfmetrics.stringWidth(header, bold, 1))
        c.setFillColor(letters)
        c.setFont(bold, size)
        c.drawCentredString(x + SIGN_W / 2, top - (HEADER_H + edge) / 2 - bold_cap * size / 2, header)
        text_top = top - HEADER_H - PADDING
    if border:
        c.setStrokeColor(black)
        c.setLineWidth(BORDER_WIDTH)
        c.roundRect(left, bottom, width, height, BORDER_RADIUS, stroke=1, fill=0)

    text_bottom = bottom + edge + PADDING
    if note:
        lines = [line.strip() for line in note.split(" / ")]
        widest = max(pdfmetrics.stringWidth(line, regular, 1) for line in lines)
        size = min(NOTE_SIZE, (box_right - box_left) / widest)
        if size < NOTE_SIZE:
            print(f"  {sign['name']}: note shrunk to {size:.1f} pt to fit; consider shortening it")
        descent = -pdfmetrics.getFont(regular).face.descent / 1000 * size
        c.setFillColor(black)
        c.setFont(regular, size)
        for i, line in enumerate(reversed(lines)):  # bottom line first
            c.drawCentredString(x + SIGN_W / 2, text_bottom + descent + i * NOTE_LEADING * size, line)
        text_bottom += descent + (len(lines) - 1) * NOTE_LEADING * size + regular_cap * size + NOTE_GAP

    size, lines, gap = fit(sign["text"], bold, bold_cap, box_right - box_left, text_top - text_bottom)
    cap_h = bold_cap * size
    block = len(lines) * cap_h + (len(lines) - 1) * gap
    first_top = (text_top + text_bottom) / 2 + block / 2  # tops of the first line's capitals, block centred
    c.setFillColor(black)
    c.setFont(bold, size)
    for i, line in enumerate(lines):
        c.drawCentredString(x + SIGN_W / 2, first_top - cap_h - i * (cap_h + gap), line)
    return size, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE, help="output folder (default: next to this script)")
    ap.add_argument("--plain", action="store_true",
                    help="text only, black on white: leave out the CAUTION header and the note")
    ap.add_argument("--no-border", action="store_true", help="leave out the border round each sign")
    ap.add_argument("--no-previews", action="store_true", help="skip the PNG previews (no pymupdf needed)")
    args = ap.parse_args()
    fonts = {name: load_font(name) for name in FONT_FILES}
    border = not args.no_border
    args.out.mkdir(parents=True, exist_ok=True)

    # The file to print: two signs per Letter page, with a dashed cut line between them.
    sheet = args.out / "safety-signs-letter.pdf"
    c = canvas.Canvas(str(sheet), pagesize=letter, invariant=1)
    c.setTitle("Lab safety signs, two per Letter page")
    for page in range(0, len(SIGNS), 2):
        for slot, sign in enumerate(SIGNS[page:page + 2]):
            draw_sign(c, 0, SIGN_H if slot == 0 else 0, sign, fonts, border, args.plain)
        c.setStrokeColor(Color(0.55, 0.55, 0.55))
        c.setLineWidth(0.6)
        c.setDash(6, 4)
        c.line(0, SIGN_H, letter[0], SIGN_H)
        c.setDash()
        c.showPage()
    c.save()

    # Each sign on its own page, at its finished size.
    bold_cap = fonts["SignBold"][1]
    for sign in SIGNS:
        c = canvas.Canvas(str(args.out / f"{sign['name']}.pdf"), pagesize=(SIGN_W, SIGN_H), invariant=1)
        c.setTitle(f"Lab safety sign: {sign['text'].replace(' / ', ' ')}")
        size, lines = draw_sign(c, 0, 0, sign, fonts, border, args.plain)
        c.showPage()
        c.save()
        print(f"{sign['name']}.pdf: {size:.1f} pt, capitals {bold_cap * size / inch:.2f} in tall: {' / '.join(lines)}")

    if args.no_previews:
        return
    import pymupdf

    previews = args.out / "previews"
    previews.mkdir(exist_ok=True)
    for sign in SIGNS:
        with pymupdf.open(args.out / f"{sign['name']}.pdf") as doc:
            doc[0].get_pixmap(dpi=100).save(previews / f"{sign['name']}.png")
    with pymupdf.open(sheet) as doc:
        for i, page in enumerate(doc, 1):
            page.get_pixmap(dpi=60).save(previews / f"safety-signs-letter-page{i}.png")
    print(f"wrote {sheet.name}, {len(SIGNS)} single-sign PDFs and previews in {args.out}")


if __name__ == "__main__":
    main()
