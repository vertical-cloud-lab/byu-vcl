"""storyboard.json + media/ -> out/deck-draft.pptx (python-pptx).

    DECK_DIR=example python scripts/build_pptx.py [--template my-master.pptx]

Geometry comes from layout.py (the same as index.html; 6,350 EMU per px). The template needs "Title Only"
and "Blank" layouts; without one, python-pptx's default is resized to 13.333 x 7.5 in. Shapes that build are
named "build-<click>-...", clips "play-<click>-clip<k>[-appear]", so com_finish.py can give them Appear or
Play on the right click. Notes = `say`, then `notes`, then the sources.
"""
import sys
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L  # noqa: E402

DECK = L.DECK
PX = 6350
E = lambda v: Emu(int(round(v * PX)))
RGB = lambda h: RGBColor.from_string(h.lstrip("#"))
ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCHOR = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}

TEMPLATE = sys.argv[sys.argv.index("--template") + 1] if "--template" in sys.argv else None
prs = Presentation(TEMPLATE) if TEMPLATE else Presentation()
if not TEMPLATE:
    prs.slide_width, prs.slide_height = E(1920), E(1080)
L_TITLE = next(l for l in prs.slide_layouts if l.name == "Title Only")
L_BLANK = next(l for l in prs.slide_layouts if l.name == "Blank")


def set_title(sl, e):
    """The title placeholder, at layout.py's box and size, so it stays a real title in PowerPoint."""
    sh = sl.shapes.title
    sh.left, sh.top, sh.width, sh.height = (E(v) for v in e["box"])
    tf = sh.text_frame
    tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.text = e["text"][0]
    p = tf.paragraphs[0]
    p.alignment, p.line_spacing = PP_ALIGN.LEFT, 0.9
    p.runs[0].font.size, p.runs[0].font.name = Pt(e["size"] / 2), "Aptos Display"


def tail_arrow(line_el):
    ln = line_el if line_el.tag == qn("a:ln") else line_el.find(qn("a:ln"))
    te = etree.SubElement(ln, qn("a:tailEnd"))
    te.set("type", "triangle")
    te.set("w", "med")
    te.set("len", "med")


def name_of(e, k=None):
    base = e.get("name") or (f"clip{k}" if e["t"] == "media" and e["kind"] == "clip" else f"{e['t']}{k if k is not None else ''}")
    if e["t"] == "media" and e["kind"] == "clip":
        return f"play-{e['play']}-{base}" + ("-appear" if e.get("appear") else "")
    return f"build-{e['click']}-{base}" if e.get("click") else base


def add_text(sl, e, k):
    x, y, w, h = e["box"]
    if e.get("bg"):
        w = w or 200
    tb = sl.shapes.add_textbox(E(x), E(y), E(w or 600), E(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ANCHOR[e["valign"]]
    for i, ln in enumerate(e["text"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ALIGN[e["align"]]
        p.line_spacing = e.get("lh", 1.15) * 0.85        # PowerPoint's single spacing is ~1.2 em
        if e.get("gap") and i < len(e["text"]) - 1:
            p.space_after = Pt(e["gap"] / 2)
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(e["size"] / 2)
        r.font.name = "Aptos Display" if e["font"] == "display" else "Aptos"
        r.font.color.rgb = RGB(e["color"])
    tb.name = name_of(e, k)
    return tb


def add_media(sl, e, k):
    f = DECK / "media" / e["file"]
    iw, ih = L.media_size({"file": e["file"], "poster": e.get("poster")})
    x, y, w, h = e["box"]
    if e["kind"] == "clip":
        bx, by, bw, bh = L.fit_rect(e["box"], (iw, ih), "contain")
        mv = sl.shapes.add_movie(str(f), E(bx), E(by), E(bw), E(bh), poster_frame_image=str(DECK / "media" / e["poster"]), mime_type="video/mp4")
        mv.name = name_of(e, k)
        return mv
    if e["fit"] == "contain":
        bx, by, bw, bh = L.fit_rect(e["box"], (iw, ih), "contain")
        pic = sl.shapes.add_picture(str(f), E(bx), E(by), E(bw), E(bh))
    else:                                   # cover: fill the box, crop the overflow evenly
        pic = sl.shapes.add_picture(str(f), E(x), E(y), E(w), E(h))
        kk = max(w / iw, h / ih)
        cw, ch = (iw * kk - w) / (iw * kk), (ih * kk - h) / (ih * kk)
        pic.crop_left = pic.crop_right = cw / 2
        pic.crop_top = pic.crop_bottom = ch / 2
    pic.name = name_of(e, k)
    return pic


def add_rect(sl, e, k):
    x, y, w, h = e["box"]
    shp = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if e.get("radius") else MSO_SHAPE.RECTANGLE, E(x), E(y), E(w), E(h))
    if e.get("radius"):
        shp.adjustments[0] = e["radius"] / min(w, h)
    if e.get("fill") and e["fill"] != "none":
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGB(e["fill"])
    else:
        shp.fill.background()
    if e.get("line"):
        shp.line.color.rgb = RGB(e["line"])
        shp.line.width = Pt(e.get("lw", 2) / 2)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    if e.get("text"):
        tf.margin_left = tf.margin_right = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = e["text"][0]
        r.font.size, r.font.name = Pt(e.get("size", 48) / 2), "Aptos"
        r.font.color.rgb = RGB(L.INK)
    shp.name = name_of(e, k)
    return shp


def add_arrow(sl, e, k):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(e["x1"]), E(e["y1"]), E(e["x2"]), E(e["y2"]))
    c.line.color.rgb = RGB(L.INK)
    c.line.width = Pt(e["lw"] / 2)
    tail_arrow(c.line._get_or_add_ln())
    c.name = name_of(e, k)
    return c


def add_loop(sl, e, k):
    cx, cy, r = e["cx"], e["cy"], e["r"]
    a = sl.shapes.add_shape(MSO_SHAPE.ARC, E(cx - r), E(cy - r), E(2 * r), E(2 * r))
    gd = a._element.spPr.find(qn("a:prstGeom")).find(qn("a:avLst"))
    for g in list(gd):
        gd.remove(g)
    for nm, deg in (("adj1", 300), ("adj2", 240)):      # clockwise from -60 to 240 degrees, as in index.html
        el = etree.SubElement(gd, qn("a:gd"))
        el.set("name", nm)
        el.set("fmla", f"val {deg * 60000}")
    a.fill.background()                                  # an arc takes the theme fill otherwise (a pie wedge)
    a.line.color.rgb = RGB(L.INK)
    a.line.width = Pt(e["lw"] / 2)
    tail_arrow(a.line._get_or_add_ln())
    a.shadow.inherit = False
    a.name = name_of(e, k)
    return a


def add_icon(sl, e, k):
    cx, cy, s = e["cx"], e["cy"], e["size"]
    parts = []
    if e["kind"] == "person":
        parts.append(sl.shapes.add_shape(MSO_SHAPE.OVAL, E(cx - 0.17 * s), E(cy - 0.37 * s), E(0.34 * s), E(0.34 * s)))
        parts.append(sl.shapes.add_shape(MSO_SHAPE.ROUND_2_SAME_RECTANGLE, E(cx - 0.32 * s), E(cy + 0.0 * s), E(0.64 * s), E(0.42 * s)))
        parts[-1].adjustments[0] = 0.5
    elif e["kind"] == "gear":
        parts.append(sl.shapes.add_shape(MSO_SHAPE.GEAR_9, E(cx - 0.46 * s), E(cy - 0.46 * s), E(0.92 * s), E(0.92 * s)))
    else:
        parts.append(sl.shapes.add_shape(MSO_SHAPE.STAR_4_POINT, E(cx - 0.46 * s), E(cy - 0.46 * s), E(0.92 * s), E(0.92 * s)))
    for p in parts:
        p.fill.solid()
        p.fill.fore_color.rgb = RGB(L.INK)
        p.line.fill.background()
        p.shadow.inherit = False
    if len(parts) > 1:
        g = sl.shapes.add_group_shape(parts)
        g.name = name_of(e, k)
        return g
    parts[0].name = name_of(e, k)
    return parts[0]


def build():
    for s in L.SB["slides"]:
        lay = L.kind(s)
        els = L.elements(s)
        layout = L_BLANK if lay in ("full-bleed", "statement", "title") else L_TITLE
        sl = prs.slides.add_slide(layout)
        for k, e in enumerate(els):
            if e.get("ppt") is False:
                continue
            t = e["t"]
            if t == "bg":
                sl.background.fill.solid()
                sl.background.fill.fore_color.rgb = RGB(e["color"])
            elif t == "title":
                set_title(sl, e)
            elif t == "text":
                add_text(sl, e, k)
            elif t == "media":
                add_media(sl, e, k)
            elif t == "rect":
                add_rect(sl, e, k)
            elif t == "arrow":
                add_arrow(sl, e, k)
            elif t == "loop":
                add_loop(sl, e, k)
            elif t == "icon":
                add_icon(sl, e, k)
        src = " · ".join(m.get("credit") for m in (s.get("media") or []) if m.get("credit"))
        head = f"[{s['title']}]\n" if lay == "full-bleed" else ""
        sl.notes_slide.notes_text_frame.text = head + s.get("say", "") + (f"\n\n{s['notes']}" if s.get("notes") else "") + (f"\n\nSources: {src}" if src else "")
    out = DECK / "out" / "deck-draft.pptx"
    out.parent.mkdir(exist_ok=True)
    prs.save(str(out))
    print("wrote", out.relative_to(DECK), len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
