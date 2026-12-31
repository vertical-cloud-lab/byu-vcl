"""Measure the style of decks a speaker made by hand, as counts to turn into written rules.

    python scripts/style_stats.py old-talk-1.pptx old-talk-2.pptx

Prints, over all slides: slide size; fonts, sizes and text colors (with how many runs use each, theme fonts
resolved); title length, form (question, sentence, label) and position; words per slide outside the title;
pictures, charts, tables and videos; animation effects per slide; and every run under 24 pt. Text that
inherits its size from the layout counts as "inherited"; text inside charts isn't measured. Reads .pptx only
(save a .ppt or .key as .pptx first).
"""
import re
import statistics as st
import sys
from collections import Counter
from pptx import Presentation
from pptx.util import Emu

QN = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def theme_fonts(prs):
    """{'+mj-lt': major latin font, '+mn-lt': minor latin font} from the first master's theme."""
    out = {}
    for rel in prs.slide_masters[0].part.rels.values():
        if rel.reltype.endswith("/theme"):
            xml = rel.target_part.blob.decode("utf8", "replace")
            for key, tag in (("+mj-lt", "majorFont"), ("+mn-lt", "minorFont")):
                m = re.search(rf"<a:{tag}>\s*<a:latin typeface=\"([^\"]*)\"", xml)
                if m:
                    out[key] = m.group(1)
    return out


def title_of(slide):
    if slide.shapes.title is not None and slide.shapes.title.has_text_frame and slide.shapes.title.text_frame.text.strip():
        return slide.shapes.title
    boxes = [s for s in slide.shapes if s.has_text_frame and s.text_frame.text.strip() and s.top is not None]
    def size(s):
        return max([r.font.size.pt for p in s.text_frame.paragraphs for r in p.runs if r.font.size] or [0])
    top = [s for s in boxes if s.top < Emu(1371600)] or boxes          # in the top 1.5 in
    return max(top, key=size) if top else None


def main(paths):
    fonts, sizes, colors, small = Counter(), Counter(), Counter(), []
    words, twords, forms, tpos, media, effects, n, titles = [], [], Counter(), Counter(), Counter(), [], 0, []
    for path in paths:
        prs = Presentation(path)
        th = theme_fonts(prs)
        print(f"{path}: {len(prs.slides)} slides, {prs.slide_width / 914400:.3f} x {prs.slide_height / 914400:.3f} in")
        for i, sl in enumerate(prs.slides, 1):
            n += 1
            t = title_of(sl)
            if t is not None:
                tt = " ".join(t.text_frame.text.split())
                twords.append(len(tt.split()))
                forms["question" if tt.endswith("?") else "label (1-3 words)" if len(tt.split()) <= 3 else "4+ words"] += 1
                titles.append(tt)
                tpos[f"left {t.left / 914400:.1f} in, top {t.top / 914400:.1f} in"] += 1
            w = 0
            for sh in sl.shapes:
                kind = "chart" if sh.has_chart else "table" if sh.has_table else "video" if sh.shape_type == 16 and "movie" in sh._element.xml else "picture" if sh.shape_type == 13 else None
                if kind:
                    media[kind] += 1
                if not sh.has_text_frame:
                    continue
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if not r.text.strip():
                            continue
                        name = r.font.name or th.get("+mj-lt" if sh == t else "+mn-lt", "inherited")
                        fonts[th.get(name, name)] += 1
                        pt = r.font.size.pt if r.font.size else None
                        sizes[f"{pt:g} pt" if pt else "inherited"] += 1
                        try:
                            colors[str(r.font.color.rgb)] += 1 if r.font.color and r.font.color.type is not None else 0
                        except AttributeError:
                            pass
                        if pt and pt < 24:
                            small.append(f"slide {i} of {path}: {pt:g} pt \"{r.text.strip()[:50]}\"")
                if sh != t:
                    w += len(sh.text_frame.text.split())
            words.append(w)
            effects.append(len(re.findall(r"presetClass=", sl._element.xml)))
    med = lambda xs: f"median {st.median(xs):g}, range {min(xs)}-{max(xs)}" if xs else "none"
    print(f"\n{n} slides")
    print("fonts (runs):", ", ".join(f"{k} {v}" for k, v in fonts.most_common()))
    print("sizes (runs):", ", ".join(f"{k} {v}" for k, v in sizes.most_common()))
    print("text colors (runs):", ", ".join(f"#{k} {v}" for k, v in colors.most_common(6) if v) or "theme defaults")
    print("title words:", med(twords), "| forms:", dict(forms), "| positions:", dict(tpos.most_common(3)))
    print("titles:", " | ".join(titles[:20]))
    print("words per slide outside the title:", med(words))
    print("media:", dict(media) or "none", "| animation effects per slide:", med(effects))
    print(f"runs under 24 pt: {len(small)}")
    for x in small[:15]:
        print("  ", x)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
