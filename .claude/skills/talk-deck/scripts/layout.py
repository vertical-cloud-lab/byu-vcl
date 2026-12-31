"""Slide geometry shared by build_html.py, build_pptx.py and narrated.py, so the click-through deck, the
narrated preview and the PowerPoint put every element in the same place.

Stage: 1920 x 1080 px = 13.333 x 7.5 in, so 2 px = 1 pt. `elements(s)` turns one storyboard slide into a
list of dicts, drawn in order (later ones on top):

    title      text, box; PowerPoint uses the "Title Only" placeholder
    text       text (a list of paragraphs), box, size (px), color, align l|c|r, valign t|m|b, font body|display
    media      key (media/manifest.json), box, fit contain|cover, kind image|clip;
               images may build (`click`), clips play on click `play`, `appear` = also appears then
    rect       box, fill, line, lw, radius
    arrow      x1, y1, x2, y2, lw
    loop       cx, cy, r, lw: a nearly closed circular arrow
    icon       kind person|gear|spark, cx, cy, size

Any element can carry `click` (it appears on that click), `top` (drawn over clips in the narrated
preview) and `ppt: False` (the PowerPoint layout already has it). `plan(s)` splits `say` at the click
cues in `notes` and lists what happens after each part, for the narrated preview and the recording.
"""
import json, os, re
from pathlib import Path

DECK = Path(os.environ.get("DECK_DIR", ".")).resolve()   # the folder holding storyboard.json
SB = json.loads((DECK / "storyboard.json").read_text(encoding="utf-8"))
_MF = DECK / "media" / "manifest.json"
MAN = json.loads(_MF.read_text(encoding="utf-8")) if _MF.exists() else {}
W, H, TOP, M = 1920, 1080, 210, 60
# Fonts: storyboard "talk": {"font": ..., "title_font": ...}. Aptos is Office's default; where it is missing (Linux,
# older Office) the HTML falls back to Segoe UI, Arial or Liberation Sans, so check the renders where the talk is shown.
_T = SB.get("talk", {})
FONT_SET = bool(_T.get("font") or _T.get("title_font"))
FONT = _T.get("font") or "Aptos"
TITLE_FONT = _T.get("title_font") or (_T["font"] if _T.get("font") else "Aptos Display")
MH = 775                                  # media boxes end at y = 985, above the tag
BLEED = (54, 0, 1812, 1019)               # "full-bleed": the frame, inset so the tag gets a band below it
FULL = (0, 0, 1920, 1080)                 # a slide of clips: the video is the whole slide, no band, no tag
GREY, INK, INK2 = "#7F7F7F", "#000000", "#404040"
TITLE_BOX = (M, 65, 1798, 136)

# when a build waits for a line of the voice instead of starting the slide (the notes say it in words)
PAUSE = re.compile(r"\s*\[pause (\d+(?:\.\d+)?) s\]\s*")   # in `say`: silence while the room reads a clip


def main_slides():
    return [s for s in SB["slides"] if not s.get("backup")]


def key(s, k):
    return f"{s['n']:02d}-{s['id']}-{k}"


def items(on):
    if not on:
        return []
    return list(on) if isinstance(on, list) else [x.strip() for x in on.split(" · ")]


def kind(s):
    media = s.get("media") or []
    lay = s.get("layout", "full-media")
    if lay == "full-bleed":
        return "full-bleed" if media else "title-only"   # the media fill the slide; the title goes to the notes
    if lay == "two-media" and len(media) == 1:
        return "media-left"
    if lay == "full-media" and len(media) > 2:
        return "grid"
    return lay


def media_size(f):
    from PIL import Image
    with Image.open(DECK / "media" / (f.get("poster") or f["file"])) as im:
        return im.size


def corner_color(f):
    """The frame's own background (top-left pixel), so the band around an inset frame blends in."""
    from PIL import Image
    with Image.open(DECK / "media" / (f.get("poster") or f["file"])) as im:
        r, g, b = im.convert("RGB").getpixel((4, 4))
    return f"#{r:02X}{g:02X}{b:02X}"


def fit_rect(box, size, fit):
    x, y, w, h = box
    iw, ih = size
    k = (min if fit == "contain" else max)(w / iw, h / ih)
    nw, nh = iw * k, ih * k
    return x + (w - nw) / 2, y + (h - nh) / 2, nw, nh


def clip_clicks(s):
    """Click numbers of the 'play ...' builds, in order: one per clip."""
    return [b["click"] for b in (s.get("builds") or []) if b.get("what", "").lower().startswith("play")]


def cues(s):
    """{click: phrase}: the click comes right after that phrase of `say` (from the notes)."""
    out = {}
    for m in re.finditer(r"Click(?: (\d+))? (?:right )?after '([^']+)'", s.get("notes", "")):
        out[int(m.group(1) or 1)] = m.group(2)
    return out


def text(t, box, size=48, color=INK, align="l", valign="t", font="body", **kw):
    return {"t": "text", "text": t if isinstance(t, list) else [t], "box": box, "size": size, "color": color, "align": align, "valign": valign, "font": font, **kw}


def media_el(s, k, m, box, fit=None, **kw):
    f = MAN.get(key(s, k))
    if not f:
        return None
    return {"t": "media", "key": key(s, k), "file": f["file"], "poster": f.get("poster"), "kind": f["kind"], "audio": f.get("audio", False),
            "seconds": f.get("seconds"), "box": box, "fit": fit or m.get("fit", "contain"), "alt": m.get("alt", ""), **kw}


def all_clips(s):
    media = s.get("media") or []
    return bool(media) and all(m["kind"] == "clip" for m in media)


def tag_el(s, lay):
    if not s.get("tag") or all_clips(s):
        return []
    if lay == "full-bleed":     # in the band under the frame
        return [text(s["tag"], (M, 1021, 700, 58), color=GREY, name="tag")]
    return [text(s["tag"], (M, 1000, 700, 56), color=GREY, name="tag")]


def title_slide(s):
    """The talk title, authors and meeting, from storyboard.json's "talk"."""
    t = SB["talk"]
    return [text([t["title"]], (120, 200, 1680, 330), size=88, valign="b", font="display", lh=1.0, name="talk-title"),
            text(["   ·   ".join(t.get("authors", []))], (120, 590, 1680, 120), size=48, color=INK2, name="authors"),
            text([t.get("meeting", "")], (120, 720, 1680, 60), size=48, color=GREY, name="meeting")]


def numbers_slide(s):
    """onscreen "42 runs · 97.4 % dense · 10x fewer": each number (with a %, x, × or °C attached) over its label."""
    els, its = [], items(s.get("onscreen"))
    cw = (W - 2 * M) / max(1, len(its))
    for i, it in enumerate(its):
        m = re.match(r"([~<>≈]?[\d,.]+\s?(?:%|×|x|°C|K)?)\s+(.*)", it)
        num, lab = (m.group(1), m.group(2)) if m else (it, "")
        x = M + i * cw
        els.append(text([num], (x, 400, cw, 160), size=120, align="c", valign="b", font="display", name=f"num-{i}"))
        els.append(text([lab], (x + 20, 580, cw - 40, 130), size=48, align="c", color=INK2, name=f"label-{i}"))
    return els


def elements(s):
    lay = kind(s)
    media = s.get("media") or []
    on = items(s.get("onscreen"))
    els = []
    if lay == "title":
        return title_slide(s)
    if lay == "statement":
        if media:      # the close: message left, QR right, the address under both
            els.append(text([s["title"]], (120, 170, 1180, 560), size=88, valign="m", font="display", lh=1.05, name="statement"))
            el = media_el(s, 0, media[0], (1400, 200, 400, 400))
            if el:
                els.append(el)
            if on:
                els.append(text([on[0]], (120, 790, 1680, 72), size=56, name="address"))
                if len(on) > 1:
                    els.append(text(["  ·  ".join(on[1:])], (120, 872, 1680, 130), color=INK2, name="repos"))
        else:
            els.append(text([s["title"]], (120, 160, 1680, 700), size=104, valign="m", font="display", lh=1.05, name="statement"))
    elif lay != "full-bleed":
        els.append({"t": "title", "text": [s["title"]], "box": TITLE_BOX, "size": 64})
    plays = clip_clicks(s)
    ci = 0
    if lay == "full-bleed":
        f0 = MAN.get(key(s, 0))
        if f0:
            els.insert(0, {"t": "bg", "color": corner_color(f0)})
        for k, m in enumerate(media):
            if m["kind"] == "clip":
                c = plays[ci] if ci < len(plays) else ci + 1
                el = media_el(s, k, m, FULL if all_clips(s) else BLEED, play=c, appear=ci > 0)
                ci += 1
            else:
                el = media_el(s, k, m, BLEED)
            if el:
                els.append(el)
    elif lay == "grid":
        n = len(media)
        tw = (1800 - 30 * (n - 1)) / n
        for k, m in enumerate(media):
            el = media_el(s, k, m, (M + k * (tw + 30), 250, tw, 420), fit="cover")
            if el:
                els.append(el)
            if k < len(on):
                els.append(text([on[k]], (M + k * (tw + 30), 690, tw, 130), align="c", name=f"label-{k}"))
        on = []
    elif lay == "media-left":
        el = media_el(s, 0, media[0], (M, TOP, 1180, MH))
        if el:
            els.append(el)
        if on:
            els.append(text(on, (1290, 230, 570, 760), lh=1.15, gap=36, name="onscreen"))
        on = []
    elif lay in ("full-media", "two-media"):
        boxes = [(M, TOP, 1800, MH - 85 if on else MH)] if lay == "full-media" else [(M, TOP, 885, MH), (975, TOP, 885, MH)]
        for k, m in enumerate(media[:len(boxes)] if lay == "two-media" else media[:1]):
            if m["kind"] == "clip":
                c = plays[ci] if ci < len(plays) else ci + 1
                el = media_el(s, k, m, boxes[k], play=c)
                ci += 1
            else:
                el = media_el(s, k, m, boxes[k])
            if el:
                els.append(el)
        if on:
            els.append(text(["  ·  ".join(on)], (M, 912, 1800, 60), name="onscreen"))
            on = []
    if lay == "numbers":
        els += numbers_slide(s)
        on = []
    if on and lay in ("title-only", "statement") and not media and lay != "full-bleed":
        els.append(text(on, (120, 640, 1680, 300), name="onscreen"))
    if s.get("cite") and lay != "full-bleed":          # a full-bleed clip carries its own credit line
        els.append(text([s["cite"]], (M, 880, 1800, 150), color=GREY, align="r", valign="b", name="cite"))
    els += tag_el(s, lay)
    return els


def plan(s):
    """Voice parts and events. Returns (parts, events): parts = list of strings (the `say` split at each
    cue phrase and at each `[pause N s]`), events = list of dicts {after: part index or -1,
    what: play|appear|pause, click, el?}, in order. A pause is N seconds of silence after its part, so the
    room can read what a clip shows instead of listening over it (the marker stays visible in the notes)."""
    raw, say, pauses, last = s.get("say", "").strip(), "", [], 0
    for m in PAUSE.finditer(raw):
        say += raw[last:m.start()]
        pauses.append((len(say), float(m.group(1))))
        say += " "
        last = m.end()
    say += raw[last:]
    cue = cues(s)
    els = elements(s)
    clicks = sorted({e.get("click") for e in els if e.get("click")} | {e.get("play") for e in els if e.get("play")})
    cuts = []
    for c in clicks:
        ph = cue.get(c)
        if ph and ph in say:
            pos = say.index(ph) + len(ph)
            while pos < len(say) and say[pos] in ".,;:!?”\"'":   # the cue's own punctuation stays with it
                pos += 1
            cuts.append((pos, 0, c))
    cuts += [(pos, 1, n) for pos, n in pauses]               # a pause at a cue comes after the click
    cuts.sort()
    parts, at, held, prev = [], {}, [], 0
    for pos, kind, v in cuts:
        parts.append(say[prev:pos].strip())
        if kind == 0:
            at[v] = len(parts) - 1
        else:
            held.append((len(parts) - 1, v))
        prev = pos
    parts.append(say[prev:].strip())
    if not any(parts):
        parts = [""]
    events = []
    for c in clicks:
        after = at.get(c, -1)
        for e in els:
            if e.get("play") == c:
                events.append({"after": after, "what": "play", "click": c, "key": e["key"], "audio": e["audio"], "seconds": e["seconds"] or 0, "appear": e.get("appear", False)})
        if any(e.get("click") == c for e in els):
            events.append({"after": after, "what": "appear", "click": c})
    events += [{"after": p, "what": "pause", "seconds": n} for p, n in held]
    return parts, events
