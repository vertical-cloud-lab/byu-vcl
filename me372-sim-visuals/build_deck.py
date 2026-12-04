"""Build index.html and README.md from slides/*.json.

Run from anywhere: python3 me372-sim-visuals/build_deck.py
Each slides/<group>.json is a list of slide dicts (id, discipline, title, clip,
course_idea, notes, sources[{file, branch, commit}], script).
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/vertical-cloud-lab/byu-vcl"
ORDER = [("heat", "Heat transfer"), ("fluids", "Fluids"),
         ("struct", "Structures and vibration"), ("mat", "Materials"),
         ("robo", "Robotics and operations")]


def load():
    groups = []
    for key, name in ORDER:
        p = HERE / "slides" / f"{key}.json"
        if not p.exists():
            continue
        slides = [s for s in json.loads(p.read_text()) if (HERE / s["clip"]).exists()]
        if slides:
            groups.append((name, slides))
    return groups


CSS = """
html,body{margin:0;height:100%;background:#000;overflow:hidden;font-family:"DejaVu Sans",Helvetica,Arial,sans-serif}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}
section{position:absolute;inset:0;background:#fff;display:none;color:#222}
section.on{display:block}
section video{position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:contain}
section h1{position:absolute;left:60px;right:60px;top:34px;margin:0;font-size:64px;line-height:1.15;font-weight:700;z-index:2;white-space:nowrap}
section.divider h1{top:300px;font-size:96px;white-space:normal}
section.divider p{position:absolute;left:80px;right:80px;top:640px;font-size:48px;color:#6b6b6b;margin:0}
section .num{position:absolute;right:40px;bottom:24px;font-size:28px;color:#999;z-index:2}
aside.notes{display:none}
body.shownotes aside.notes{display:block;position:fixed;left:0;right:0;bottom:0;max-height:40vh;overflow:auto;background:rgba(20,20,20,.92);color:#eee;font-size:20px;line-height:1.45;padding:16px 24px;z-index:10}
#help{position:fixed;left:12px;bottom:8px;color:#777;font-size:13px;z-index:11}
"""

JS = """
const S=[...document.querySelectorAll('section')];let i=0;
function fit(){const k=Math.min(innerWidth/1920,innerHeight/1080);
 document.getElementById('stage').style.transform=`translate(-50%,-50%) scale(${k})`;}
function show(n){i=Math.max(0,Math.min(S.length-1,n));
 S.forEach((s,j)=>{s.classList.toggle('on',j===i);const v=s.querySelector('video');
  if(v){if(j===i){v.currentTime=0;v.play().catch(()=>{});}else v.pause();}});
 history.replaceState(null,'','#'+(i+1));}
addEventListener('keydown',e=>{
 if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(e.key)){show(i+1);e.preventDefault();}
 else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){show(i-1);e.preventDefault();}
 else if(e.key==='Home')show(0);else if(e.key==='End')show(S.length-1);
 else if(e.key==='n'||e.key==='N')document.body.classList.toggle('shownotes');
 else if(e.key==='r'||e.key==='R'){const v=S[i].querySelector('video');if(v){v.currentTime=0;v.play();}}});
addEventListener('click',e=>show(i+(e.clientX<innerWidth/4?-1:1)));
S.forEach(s=>{const h=s.querySelector('h1');if(h&&!s.classList.contains('divider')){s.style.display='block';
 let f=64;while(h.scrollWidth>h.clientWidth+1&&f>52){f-=2;h.style.fontSize=f+'px';}s.style.display='';}});
addEventListener('resize',fit);fit();show((parseInt(location.hash.slice(1))||1)-1);
"""


def build():
    groups = load()
    out, rows, n = [], [], 0

    def sec(inner, cls=""):
        nonlocal n
        n += 1
        out.append(f'<section class="{cls}">{inner}<div class="num">{n}</div></section>')

    sec('<h1>Simulations behind the vertical lab and its digital twin</h1>'
        '<p>Heat transfer · Fluids · Structures · Materials · Robotics</p>'
        '<aside class="notes">ME EN 372, 2026-12-04. Every clip is built from numbers committed in '
        'vertical-cloud-lab/byu-vcl: the vertical lab (PR 318, issue 303), the digital twin (PRs 393, 400, 405), '
        'the charge-cup machining (PR 373), the OT-2 lid-camera mount (PR 234) and the color-sensor FEA (PR 60). '
        'README.md lists each slide\'s source file and commit. Keys: arrows or space to move, N for notes, '
        'R to replay a clip.</aside>', "divider")
    for name, slides in groups:
        ideas = sorted({s.get("course_idea", "") for s in slides} - {""})
        sec(f'<h1>{html.escape(name)}</h1><p>{html.escape(" · ".join(ideas))}</p>'
            f'<aside class="notes">{html.escape(name)}: {len(slides)} slides.</aside>', "divider")
        for s in slides:
            notes = html.escape(s.get("notes", ""))
            src = "; ".join(f'{x["file"]} @ {x.get("commit", "")}' for x in s.get("sources", []))
            sec(f'<h1>{html.escape(s["title"])}</h1>'
                f'<video src="{html.escape(s["clip"])}" muted playsinline loop preload="metadata"></video>'
                f'<aside class="notes">{notes}<br><br>Source: {html.escape(src)}</aside>')
            rows.append((n, name, s))

    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<title>ME 372: simulations behind the vertical lab</title>"
            f"<style>{CSS}</style></head><body><div id='stage'>" + "\n".join(out) +
            "</div><div id='help'>← → move · N notes · R replay</div>"
            f"<script>{JS}</script></body></html>\n")
    (HERE / "index.html").write_text(page)

    md = ["# ME 372: simulations behind the vertical lab and its digital twin", "",
          "A click-through deck for ME EN 372 (2026-12-04, issue #504). Open `index.html` in a browser from this "
          "folder: arrow keys or space to move, `N` for speaker notes, `R` to replay a clip. Every clip is "
          "1920×1080 H.264 in `clips/`, made by the script named below from numbers committed in this repo. "
          "Speaker notes start with the course idea each slide shows (Kt, modes or buckling, boundary-condition "
          "assumptions, or hand calc vs. FEA) and carry the caveats.", "",
          "Rebuild: run a slide's script from this folder (`python3 src/<script>.py`), then "
          "`python3 build_deck.py`. Scripts need numpy, matplotlib and imageio-ffmpeg, and read their inputs "
          "from the commits listed (`git show <commit>:<path>`).", "",
          "| # | Discipline | Slide | Course idea | Clip | Source (file @ commit) | Script |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for k, name, s in rows:
        srcs = "<br>".join(
            f'[`{x["file"]}`]({REPO}/blob/{x.get("commit", "main")}/{x["file"]}) @ `{x.get("commit", "")}`'
            + (f' ({x["branch"]})' if x.get("branch") and x["branch"] != "main" else "")
            for x in s.get("sources", []))
        md.append(f'| {k} | {name} | {s["title"]} | {s.get("course_idea", "")} | [`{s["clip"]}`]({s["clip"]}) '
                  f'| {srcs} | [`{s.get("script", "")}`]({s.get("script", "")}) |')
    md += ["", "Topics covered in vertical-cloud-lab/digital-alloy-lab instead (the desktop LPBF machine and the "
           "atomizer collection cup) are left out here on purpose.", ""]
    (HERE / "README.md").write_text("\n".join(md))
    return rows


if __name__ == "__main__":
    r = build()
    print(f"{len(r)} content slides")
