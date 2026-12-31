"""storyboard.json + media/ -> index.html, the click-through deck (geometry: layout.py).

    DECK_DIR=example python scripts/build_html.py       # after media.py

Keys: → / space / click = next build, clip or slide; ← = back; S = speaker notes (say + notes + sources);
G = show the backup slides; F = full screen. ?slide=N opens slide N.
For narrated.py: ?static=1&step=K shows builds up to click K and hides clips (they are overlaid later);
?layer=top shows only the elements drawn over clips, on a transparent page.
"""
import html, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L  # noqa: E402

DECK = L.DECK
E = html.escape
_FALLBACK = '"Segoe UI",Arial,"Liberation Sans",sans-serif'
BODY_CSS = f'"{L.FONT}",{_FALLBACK}'
TITLE_CSS = f'"{L.TITLE_FONT}","{L.FONT}",{_FALLBACK}'


def box_css(b):
    x, y, w, h = b
    return f"left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px"


def common(e):
    a = ""
    if e.get("click"):
        a += f' data-click="{e["click"]}"'
    if e.get("top"):
        a += ' data-top="1"'
    return a


def icon_svg(kind, size):
    if kind == "person":
        body = '<circle cx="50" cy="30" r="17"/><path d="M18 92 v-14 a32 32 0 0 1 64 0 v14 z"/>'
    elif kind == "gear":
        import math
        pts = []
        for k in range(16):
            r = 46 if k % 2 == 0 else 34
            for d in (-7, 7):
                a = math.radians(k * 22.5 + d)
                pts.append(f"{50 + r * math.cos(a):.1f},{50 + r * math.sin(a):.1f}")
        body = f'<polygon points="{" ".join(pts)}"/><circle cx="50" cy="50" r="14" fill="#fff"/>'
    else:  # spark: a four-point star
        body = '<polygon points="50,4 60,40 96,50 60,60 50,96 40,60 4,50 40,40"/>'
    return f'<svg viewBox="0 0 100 100" width="{size}" height="{size}" fill="#000">{body}</svg>'


def el_html(e):
    t = e["t"]
    if t == "bg":
        return f'<div class="bg" style="left:0;top:0;width:1920px;height:1080px;background:{e["color"]}"></div>'
    if t == "title":
        return f'<div class="title" style="{box_css(e["box"])}">{E(e["text"][0])}</div>'
    if t == "text":
        al = {"l": "left", "c": "center", "r": "right"}[e["align"]]
        va = {"t": "flex-start", "m": "center", "b": "flex-end"}[e["valign"]]
        fam = TITLE_CSS if e["font"] == "display" else BODY_CSS
        gap = e.get("gap", 0)
        ps = "".join(f'<p style="margin:0 0 {gap}px">{E(x)}</p>' for x in e["text"])
        st = box_css(e["box"]) + f";font-size:{e['size']}px;color:{e['color']};text-align:{al};justify-content:{va};font-family:{fam};line-height:{e.get('lh', 1.15)}"
        if e.get("bg"):     # a chip that hugs its text
            x, y, _, h = e["box"]
            st = f"left:{x}px;top:{y}px;height:{h}px;padding:0 {e.get('pad', 10)}px;background:{e['bg']};border-radius:8px;font-size:{e['size']}px;color:{e['color']};justify-content:center;font-family:{BODY_CSS}"
        return f'<div class="tx"{common(e)} style="{st}">{ps}</div>'
    if t == "media":
        st = box_css(e["box"])
        fit = e["fit"]
        if e["kind"] == "clip":
            attr = common(e) + f' data-play="{e["play"]}"' + (' data-appear="1"' if e.get("appear") else "")
            return (f'<div class="media clipbox"{attr} style="{st}"><video class="clip" src="media/{e["file"]}" preload="auto" playsinline '
                    f'style="object-fit:{fit}"{"" if e["audio"] else " muted"}></video><img class="poster" src="media/{e["poster"]}" alt="{E(e.get("alt", ""))}" style="object-fit:{fit}"></div>')
        return f'<div class="media"{common(e)} style="{st}"><img src="media/{e["file"]}" alt="{E(e.get("alt", ""))}" style="object-fit:{fit}"></div>'
    if t == "rect":
        st = box_css(e["box"]) + f";background:{e.get('fill', 'none')}"
        if e.get("line"):
            st += f";border:{e.get('lw', 2)}px solid {e['line']};box-sizing:border-box"
        if e.get("radius"):
            st += f";border-radius:{e['radius']}px"
        inner = ""
        if e.get("text"):
            st += f";display:flex;align-items:center;justify-content:center;font-size:{e.get('size', 48)}px"
            inner = E(e["text"][0])
        return f'<div class="rect"{common(e)} style="{st}">{inner}</div>'
    if t == "arrow":
        x1, y1, x2, y2, lw = e["x1"], e["y1"], e["x2"], e["y2"], e["lw"]
        return (f'<svg class="shape"{common(e)} width="1920" height="1080" style="left:0;top:0"><defs><marker id="ah" markerWidth="4" markerHeight="4" refX="2.2" refY="2" orient="auto">'
                f'<path d="M0,0 L4,2 L0,4 z" fill="#000"/></marker></defs><line x1="{x1}" y1="{y1}" x2="{x2 - lw * 2}" y2="{y2}" stroke="#000" stroke-width="{lw}" marker-end="url(#ah)"/></svg>')
    if t == "loop":
        import math
        cx, cy, r, lw = e["cx"], e["cy"], e["r"], e["lw"]
        a0, a1 = math.radians(-60), math.radians(240)          # 300 degrees, clockwise, gap at the top right
        p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
        p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
        return (f'<svg class="shape"{common(e)} width="1920" height="1080" style="left:0;top:0"><defs><marker id="lh" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto">'
                f'<path d="M0,0 L4,2 L0,4 z" fill="#000"/></marker></defs><path d="M{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 1 1 {p1[0]:.1f},{p1[1]:.1f}" fill="none" stroke="#000" stroke-width="{lw}" marker-end="url(#lh)"/></svg>')
    if t == "icon":
        sz = e["size"]
        return f'<div class="icon"{common(e)} style="left:{e["cx"] - sz / 2:.1f}px;top:{e["cy"] - sz / 2:.1f}px">{icon_svg(e["kind"], sz)}</div>'
    return ""


def slide_html(s):
    parts = "".join(el_html(e) for e in L.elements(s))
    src = " · ".join(m.get("credit") for m in (s.get("media") or []) if m.get("credit"))
    notes = (f'<div class="notes"><h4>{s["n"]} · {E(s["id"])} · {s.get("seconds", "?")} s · {E(s["title"])}</h4><p class="say">{E(s.get("say", ""))}</p>'
             f'<p class="nt">{E(s.get("notes", ""))}</p><p class="nt">Sources: {E(src)}</p></div>')
    return f'<section class="slide{" backup" if s.get("backup") else ""}" data-n="{s["n"]}">{parts}{notes}</section>'


CSS = """
html,body{margin:0;height:100%;background:#111;overflow:hidden}
body.layer{background:transparent}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;background:#fff;overflow:hidden}
body.layer #stage{background:transparent}
.slide{position:absolute;inset:0;display:none;font-family:BODYFONT;color:#000}
.slide.on{display:block}
.slide>*{position:absolute}
.title{font-family:TITLEFONT;font-size:64px;line-height:.98;display:flex;align-items:flex-start}
.tx{display:flex;flex-direction:column;box-sizing:border-box}
.media img,.media video{width:100%;height:100%;display:block}
.media .poster{position:absolute;inset:0}
.media.playing .poster{display:none}
.shape{pointer-events:none;overflow:visible}
[data-click],[data-appear]{visibility:hidden}
[data-click].shown,[data-appear].shown{visibility:visible}
body.static .clipbox{visibility:hidden!important}
body.layer .slide.on>*:not([data-top]){visibility:hidden!important}
.notes{display:none}
body.shownotes .slide.on .notes{display:block;position:fixed;left:0;right:0;bottom:0;max-height:38vh;overflow:auto;background:rgba(20,20,20,.94);color:#eee;font:20px/1.4 system-ui;padding:14px 22px;z-index:9}
.notes h4{margin:0 0 6px;font-size:16px;color:#aaa}.notes .nt{color:#bbb}
"""

JS = """
const st=document.getElementById('stage'), slides=[...document.querySelectorAll('.slide')];
const qs=new URLSearchParams(location.search), STATIC=qs.get('static')==='1', LAYER=qs.get('layer')==='top';
if(STATIC) document.body.classList.add('static'); if(LAYER) document.body.classList.add('layer','static');
let showGrave=false, i=Math.max(0,(+qs.get('slide')||1)-1), step=+(qs.get('step')||0);
const visible=()=>slides.filter(s=>showGrave||!s.classList.contains('backup'));
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform=`translate(-50%,-50%) scale(${k})`;}
function maxStep(s){return Math.max(0,...[...s.querySelectorAll('[data-click],[data-play]')].map(e=>+(e.dataset.click||e.dataset.play)))}
function vids(s){return [...s.querySelectorAll('video.clip')]}
function reset(s){vids(s).forEach(x=>{x.pause();x.currentTime=0;x.parentElement.classList.remove('playing')})}
function apply(s,play){s.querySelectorAll('[data-click]').forEach(e=>e.classList.toggle('shown',+e.dataset.click<=step));
  s.querySelectorAll('[data-appear]').forEach(e=>e.classList.toggle('shown',+e.dataset.play<=step));
  s.querySelectorAll('[data-play]').forEach(b=>{const v=b.querySelector('video'); if(+b.dataset.play>step){v.pause();v.currentTime=0;b.classList.remove('playing')}
    else if(play&&+b.dataset.play===step){b.classList.add('playing');v.play()}});}
function show(play){const v=visible(); i=Math.max(0,Math.min(i,v.length-1)); slides.forEach(s=>{if(s!==v[i]){s.classList.remove('on');reset(s)}});
  const s=v[i]; s.classList.add('on'); apply(s,play); if(STATIC) document.title='ready';}
function next(){const s=visible()[i]; if(step<maxStep(s)){step++;show(true);return} if(i<visible().length-1){i++;step=0;show(false)}}
function prev(){if(step>0){step--;show(false);return} if(i>0){i--;step=maxStep(visible()[i]);show(false)}}
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();next()} else if(['ArrowLeft','PageUp'].includes(e.key)){prev()} else if(e.key==='s'||e.key==='S'){document.body.classList.toggle('shownotes')} else if(e.key==='g'||e.key==='G'){showGrave=!showGrave;show(false)} else if(e.key==='f'||e.key==='F'){document.documentElement.requestFullscreen?.()}});
st.addEventListener('click',next); addEventListener('resize',fit); fit(); show(false);
"""

if __name__ == "__main__":
    body = "".join(slide_html(s) for s in L.SB["slides"])
    title = E(L.SB["talk"]["title"])
    (DECK / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS.replace('BODYFONT', BODY_CSS).replace('TITLEFONT', TITLE_CSS)}</style></head><body><div id="stage">{body}</div><script>{JS}</script></body></html>', encoding="utf-8")
    print("wrote index.html,", len(L.SB["slides"]), "slides,", sum(1 for s in L.SB["slides"] if s.get("backup")), "backups")
