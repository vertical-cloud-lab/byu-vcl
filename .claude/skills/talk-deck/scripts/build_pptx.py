"""storyboard.json + media/ -> out/deck-draft.pptx (python-pptx).

    DECK_DIR=example python scripts/build_pptx.py [--template my-master.pptx|.potx]

Geometry comes from layout.py (the same as index.html), scaled to the slide width: 6,350 EMU per px on a
13.333 x 7.5 in slide. Without a template, python-pptx's default is resized to 13.333 x 7.5 in and text is set
in the storyboard's fonts (talk.font / talk.title_font, default Aptos). With --template, any 16:9 size works
(Google Slides exports 10 x 5.625 in), its own slides are dropped, and text keeps the template's theme fonts
unless the storyboard names one. It needs a title-only and a blank layout, found by name or by their
placeholders. Shapes that build are named "build-<click>-...", clips "play-<click>-clip<k>[-appear]", so
com_finish.py can give them Appear or Play on the right click. Notes = `say`, then `notes`, then the sources.
"""
import io
import sys
import zipfile
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L  # noqa: E402

DECK = L.DECK
RGB = lambda h: RGBColor.from_string(h.lstrip("#"))
ALIGN = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
ANCHOR = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}


def open_template(path):
    """A .pptx, or a .potx/.potm opened as a presentation (python-pptx refuses template content types)."""
    p = Path(path)
    if p.suffix.lower() not in (".potx", ".potm"):
        return Presentation(str(p))
    buf = io.BytesIO()
    with zipfile.ZipFile(p) as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                for t in (b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml",
                          b"application/vnd.ms-powerpoint.template.macroEnabled.main+xml"):
                    data = data.replace(t, b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml")
            zout.writestr(item, data)
    buf.seek(0)
    return Presentation(buf)


def find_layout(prs, want):
    """The layout named `want` (any case), else the first whose placeholders fit: 'title only' has a title and no
    body, picture or content placeholder; 'blank' has none (date, footer and slide number don't count)."""
    for lay in prs.slide_layouts:
        if lay.name.strip().lower() == want:
            return lay
    minor = {PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER, PP_PLACEHOLDER.SLIDE_NUMBER}
    titles = {PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE}
    for lay in prs.slide_layouts:
        kinds = {ph.placeholder_format.type for ph in lay.placeholders} - minor
        if (want == "blank" and not kinds) or (want == "title only" and kinds and kinds <= titles):
            return lay
    sys.exit(f"the template has no '{want}' layout (it has: {', '.join(l.name for l in prs.slide_layouts)}); "
             "add one in Slide Master view or rename one")


TEMPLATE = sys.argv[sys.argv.index("--template") + 1] if "--template" in sys.argv else None
prs = open_template(TEMPLATE) if TEMPLATE else Presentation()
if TEMPLATE:
    if abs(prs.slide_height / prs.slide_width - L.H / L.W) > 0.01:
        sys.exit(f"the template is {prs.slide_width / 914400:.3f} x {prs.slide_height / 914400:.3f} in, not 16:9; "
                 "the layouts are drawn for 16:9 (Design > Slide Size > Widescreen)")
    sld_ids = prs.slides._sldIdLst
    if len(sld_ids):
        print(f"dropping the template's {len(sld_ids)} slide(s); its masters and layouts stay")
    for sid in list(sld_ids):
        prs.part.drop_rel(sid.rId)
        sld_ids.remove(sid)
else:
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
PX = prs.slide_width / L.W                       # EMU per layout px (6,350 on a 13.333 in slide)
E = lambda v: Emu(int(round(v * PX)))
PT = lambda px: Pt(px * PX / 12700)              # a layout size in px -> points on this slide (px / 2 at 13.333 in)
# fonts: the storyboard's, else the template's theme fonts, else Aptos
BODY_FONT = L.FONT if (L.FONT_SET or not TEMPLATE) else None
TITLE_FONT = L.TITLE_FONT if (L.FONT_SET or not TEMPLATE) else None
L_TITLE = find_layout(prs, "title only")
L_BLANK = find_layout(prs, "blank")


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
    p.runs[0].font.size = PT(e["size"])
    if TITLE_FONT:
        p.runs[0].font.name = TITLE_FONT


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
            p.space_after = PT(e["gap"])
        r = p.add_run()
        r.text = ln
        r.font.size = PT(e["size"])
        fn = TITLE_FONT if e["font"] == "display" else BODY_FONT
        if fn:
            r.font.name = fn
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
    if e.get("alt"):   # alt text, read by screen readers and kept in exported PDFs
        pic._element.nvPicPr.cNvPr.set("descr", e["alt"])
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
        shp.line.width = PT(e.get("lw", 2))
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
        r.font.size = PT(e.get("size", 48))
        if BODY_FONT:
            r.font.name = BODY_FONT
        r.font.color.rgb = RGB(L.INK)
    shp.name = name_of(e, k)
    return shp


def add_arrow(sl, e, k):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(e["x1"]), E(e["y1"]), E(e["x2"]), E(e["y2"]))
    c.line.color.rgb = RGB(L.INK)
    c.line.width = PT(e["lw"])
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
    a.line.width = PT(e["lw"])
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
