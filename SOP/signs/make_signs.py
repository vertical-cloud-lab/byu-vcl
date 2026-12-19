#!/usr/bin/env python3
"""Lab safety signs, 8.5 x 5.5 in, two to a US Letter sheet (issue #506).

Each sign is an OSHA caution sign (29 CFR 1910.145(c)(2) and (d)(4)), with up to four parts, top to
bottom:

    header  a black panel with CAUTION in yellow letters
    icons   ISO 7010 mandatory-action symbols for what the sign asks you to wear, if there are any
    text    the instruction: two lines in bold, black on yellow
    note    two short lines in smaller type: the hazard behind the instruction, or how to follow it

The layout follows Jean-Luc Doumont: every part shares one left edge, lines break where the meaning
does (" / " marks each break; nothing else breaks a line), and all four signs use the same text size,
set by the longest line in the set. A sign whose lines are short gets a gentle indent, so that its text
doesn't crowd the left edge. README.md gives the sources for the wording and the layout.

`--plain` leaves out the header, the icons and the note and prints black on white: the text-only
signs first asked for in issue #506.

    python3 SOP/signs/make_signs.py

writes, next to this file:

    safety-signs-letter.pdf   the file to print: Letter pages, two signs each
    <name>.pdf                each sign on its own 8.5 x 5.5 in page
    previews/<name>.png       a picture of each sign, and of each printed page

Needs reportlab and svglib, and pymupdf for the previews: pip install reportlab svglib pymupdf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from reportlab.lib.colors import Color, HexColor, black, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent

# header: a key of HEADERS. icons: ISO 7010 codes, each an SVG in icons/. text: the instruction, with
# " / " where each line ends. note: smaller type under the instruction, " / " again ending each line.
SIGNS = [
    dict(name="gloves", header="CAUTION", icons=["M009"],
         text="Put on nitrile gloves / before you go in",
         note="Metal powder settles on every surface in there. / "
              "Take them off before you come out; wash your hands."),
    # No icon: ISO 7010 has no symbol for cleaning a tool, and a home-made one would need testing.
    dict(name="ipa-wipe", header="CAUTION", icons=[],
         text="Wipe down tools with IPA / before you take them out",
         note="Brush or vacuum off loose powder first. / "
              "Never blow it off. IPA is isopropyl alcohol."),
    # Two respirator signs: a half mask is enough to weigh a few grams of Al or Si powder, and the full
    # face is for the atomizer and everything else (README.md, "Full face or half mask").
    dict(name="respirator-powder", header="CAUTION", icons=["M017", "M004"],
         text="Wear a respirator and goggles / to open jars or handle powder",
         note="Weighing a few grams of Al or Si: a half mask with P100s. / "
              "Pouring, sieving, spills, copper or NAB: the full-face."),
    dict(name="respirator-atomizer", header="CAUTION", icons=["M017"],
         text="Put on a full-face respirator / before opening the atomizer",
         note="Keep it on to collect powder and clean the chamber. / "
              "Breathing fine metal powder may cause asthma."),
]

SIGN_W, SIGN_H = 8.5 * inch, 5.5 * inch  # two of these, one above the other, make a Letter page
BORDER_INSET = 0.3 * inch  # sign edge to border; most printers can't print the outer ~0.25 in
BORDER_WIDTH = 4  # pt
BORDER_RADIUS = 0.2 * inch
PADDING = 0.22 * inch  # border or header panel to the nearest text or icon

HEADER_H = 1.0 * inch  # height of the header panel, from the border's outer edge
SIGNAL_RATIO = 1.5  # header word to instruction, capital to capital: "at least 50 percent greater" (Z535.2 8.2.3)
ICON_H = 1.15 * inch  # diameter of each ISO 7010 symbol
ICON_GAP = 0.2 * inch  # between two symbols side by side
ICON_TEXT_GAP = 0.25 * inch  # symbols to the instruction
LEADING = 1.2  # instruction lines, baseline to baseline, as a multiple of the type size
NOTE_SIZE = 19  # pt; shrinks if a note line is too wide
NOTE_LEADING = 1.3  # baseline to baseline, as a multiple of the note's size
NOTE_GAP = 0.28 * inch  # instruction to note
INDENT_SHARE = 1 / 3  # the gentle indent: this share of the room the longest line leaves on the right,
MAX_INDENT = 0.8 * inch  # up to this much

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


def split(text: str) -> list[str]:
    """A text's lines: it breaks only where " / " says so."""
    return [line.strip() for line in text.split(" / ")] if text else []


def descent(font: str) -> float:
    """How far the font's descenders reach below the baseline, in em."""
    return -pdfmetrics.getFont(font).face.descent / 1000


class Layout:
    """Where everything goes on one sign, for a given instruction size (or the largest that fits)."""

    def __init__(self, sign: dict, fonts: dict, border: bool, plain: bool):
        self.sign, self.fonts, self.border = sign, fonts, border
        self.header = None if plain else sign.get("header")
        self.icons = [] if plain else sign.get("icons", [])
        self.note = [] if plain else split(sign.get("note", ""))
        self.lines = split(sign["text"])
        bold = fonts["SignBold"][0]
        regular = fonts["SignRegular"][0]
        edge = BORDER_WIDTH / 2 if border else 0  # how far the border's stroke reaches inside it
        self.left, self.bottom = BORDER_INSET, BORDER_INSET
        self.width, self.height = SIGN_W - 2 * BORDER_INSET, SIGN_H - 2 * BORDER_INSET
        self.box_left = self.left + edge + PADDING
        self.box_right = self.left + self.width - edge - PADDING
        top = self.bottom + self.height
        self.body_top = (top - HEADER_H if self.header else top - edge) - PADDING
        self.body_bottom = self.bottom + edge + PADDING
        self.text_w = max(pdfmetrics.stringWidth(line, bold, 1) for line in self.lines)  # at 1 pt
        self.note_w = max((pdfmetrics.stringWidth(line, regular, 1) for line in self.note), default=0)

    def note_height(self, size: float) -> float:
        """Cap top of the note's first line to its last line's descenders."""
        if not self.note:
            return 0
        regular, cap = self.fonts["SignRegular"]
        return cap * size + (len(self.note) - 1) * NOTE_LEADING * size + descent(regular) * size

    def stack(self, size: float) -> float:
        """Height of icons, instruction and note together, with the instruction at `size` pt."""
        bold, cap = self.fonts["SignBold"]
        text = cap * size + (len(self.lines) - 1) * LEADING * size + descent(bold) * size
        icons = ICON_H + ICON_TEXT_GAP if self.icons else 0
        note = NOTE_GAP + self.note_height(NOTE_SIZE) if self.note else 0
        return icons + text + note

    def largest(self) -> float:
        """The largest instruction size that fits this sign, in pt."""
        size = (self.box_right - self.box_left) / self.text_w
        while self.stack(size) > self.body_top - self.body_bottom:
            size *= 0.99
        return size

    def indent(self, size: float) -> float:
        """The gentle indent for an instruction at `size` pt: a share of the room left on the right."""
        room = self.box_right - self.box_left - self.text_w * size
        return min(MAX_INDENT, INDENT_SHARE * max(room, 0))


def draw_icon(c: canvas.Canvas, code: str, x: float, y: float, size: float):
    """Draw ISO 7010 symbol `code` as a size x size square with its lower-left corner at (x, y)."""
    from reportlab.graphics import renderPDF
    from svglib.svglib import svg2rlg

    drawing = svg2rlg(str(HERE / "icons" / f"ISO_7010_{code}.svg"))
    scale = size / max(drawing.width, drawing.height)
    drawing.scale(scale, scale)
    drawing.width, drawing.height = drawing.width * scale, drawing.height * scale
    renderPDF.draw(drawing, c, x, y)


def draw_sign(c: canvas.Canvas, x: float, y: float, lay: Layout, size: float):
    """Draw one sign with its lower-left corner at (x, y), its instruction at `size` pt."""
    bold, bold_cap = lay.fonts["SignBold"]
    regular, regular_cap = lay.fonts["SignRegular"]
    left, bottom = x + lay.left, y + lay.bottom
    top = bottom + lay.height
    x0 = x + lay.box_left + lay.indent(size)  # the one left edge every part of the sign starts from

    if lay.header:
        background, panel, letters = HEADERS[lay.header]
        c.saveState()  # the colours fill the border's rounded rectangle
        clip = c.beginPath()
        clip.roundRect(left, bottom, lay.width, lay.height, BORDER_RADIUS)
        c.clipPath(clip, stroke=0, fill=0)
        c.setFillColor(background)
        c.rect(left, bottom, lay.width, lay.height, stroke=0, fill=1)
        c.setFillColor(panel)
        c.rect(left, top - HEADER_H, lay.width, HEADER_H, stroke=0, fill=1)
        c.restoreState()
        edge = BORDER_WIDTH / 2 if lay.border else 0
        header_size = min(SIGNAL_RATIO * size, 0.6 * HEADER_H / bold_cap,
                          (x + lay.box_right - x0) / pdfmetrics.stringWidth(lay.header, bold, 1))
        if header_size < SIGNAL_RATIO * size:
            print(f"  {lay.sign['name']}: header word only {header_size / size:.2f} x the instruction's size")
        c.setFillColor(letters)
        c.setFont(bold, header_size)
        c.drawString(x0, top - (HEADER_H + edge) / 2 - bold_cap * header_size / 2, lay.header)
    if lay.border:
        c.setStrokeColor(black)
        c.setLineWidth(BORDER_WIDTH)
        c.roundRect(left, bottom, lay.width, lay.height, BORDER_RADIUS, stroke=1, fill=0)

    # Icons, instruction and note, one under the other, centred as a group between header and border.
    cursor = y + (lay.body_top + lay.body_bottom) / 2 + lay.stack(size) / 2  # top of the group
    if lay.icons:
        for i, code in enumerate(lay.icons):
            draw_icon(c, code, x0 + i * (ICON_H + ICON_GAP), cursor - ICON_H, ICON_H)
        cursor -= ICON_H + ICON_TEXT_GAP
    c.setFillColor(black)
    c.setFont(bold, size)
    for i, line in enumerate(lay.lines):
        c.drawString(x0, cursor - bold_cap * size - i * LEADING * size, line)
    cursor -= bold_cap * size + (len(lay.lines) - 1) * LEADING * size + descent(bold) * size
    if lay.note:
        note_size = min(NOTE_SIZE, (x + lay.box_right - x0) / lay.note_w)
        if note_size < NOTE_SIZE:
            print(f"  {lay.sign['name']}: note shrunk to {note_size:.1f} pt to fit; consider shortening it")
        cursor -= NOTE_GAP
        c.setFont(regular, note_size)
        for i, line in enumerate(lay.note):
            c.drawString(x0, cursor - regular_cap * note_size - i * NOTE_LEADING * note_size, line)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE, help="output folder (default: next to this script)")
    ap.add_argument("--plain", action="store_true",
                    help="text only, black on white: leave out the CAUTION header, the icons and the note")
    ap.add_argument("--no-border", action="store_true", help="leave out the border round each sign")
    ap.add_argument("--no-previews", action="store_true", help="skip the PNG previews (no pymupdf needed)")
    args = ap.parse_args()
    fonts = {name: load_font(name) for name in FONT_FILES}
    args.out.mkdir(parents=True, exist_ok=True)

    # One instruction size for every sign: the largest that fits them all.
    layouts = [Layout(sign, fonts, not args.no_border, args.plain) for sign in SIGNS]
    size = min(lay.largest() for lay in layouts)

    # The file to print: two signs per Letter page, with a dashed cut line between them.
    sheet = args.out / "safety-signs-letter.pdf"
    c = canvas.Canvas(str(sheet), pagesize=letter, invariant=1)
    c.setTitle("Lab safety signs, two per Letter page")
    for page in range(0, len(layouts), 2):
        for slot, lay in enumerate(layouts[page:page + 2]):
            draw_sign(c, 0, SIGN_H if slot == 0 else 0, lay, size)
        c.setStrokeColor(Color(0.55, 0.55, 0.55))
        c.setLineWidth(0.6)
        c.setDash(6, 4)
        c.line(0, SIGN_H, letter[0], SIGN_H)
        c.setDash()
        c.showPage()
    c.save()

    # Each sign on its own page, at its finished size.
    print(f"instruction: {size:.1f} pt, capitals {fonts['SignBold'][1] * size / inch:.2f} in tall")
    for lay in layouts:
        c = canvas.Canvas(str(args.out / f"{lay.sign['name']}.pdf"), pagesize=(SIGN_W, SIGN_H), invariant=1)
        c.setTitle(f"Lab safety sign: {' '.join(lay.lines)}")
        draw_sign(c, 0, 0, lay, size)
        c.showPage()
        c.save()
        print(f"{lay.sign['name']}.pdf: indent {lay.indent(size) / inch:.2f} in: {' / '.join(lay.lines)}")

    if args.no_previews:
        return
    import pymupdf

    previews = args.out / "previews"
    previews.mkdir(exist_ok=True)
    for lay in layouts:
        with pymupdf.open(args.out / f"{lay.sign['name']}.pdf") as doc:
            doc[0].get_pixmap(dpi=100).save(previews / f"{lay.sign['name']}.png")
    with pymupdf.open(sheet) as doc:
        for i, page in enumerate(doc, 1):
            page.get_pixmap(dpi=60).save(previews / f"safety-signs-letter-page{i}.png")
    print(f"wrote {sheet.name}, {len(layouts)} single-sign PDFs and previews in {args.out}")


if __name__ == "__main__":
    main()
