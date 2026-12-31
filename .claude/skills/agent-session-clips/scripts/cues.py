"""Write each scene's cue times (beats, timeline marks, end card, tile audio) and duration to narration/cues.json.

    python cues.py [scene ...]   # no args: every scene; with args, only those are updated
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
scenes = sys.argv[1:] or sorted(p.stem for p in (HERE / "scenes").glob("*.js"))
CJ = HERE / "narration" / "cues.json"
out = json.loads(CJ.read_text(encoding="utf-8")) if CJ.exists() else {}  # update only the scenes asked for
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    for s in scenes:
        pg.goto((HERE / "engine" / "stage.html").as_uri() + f"?scene={s}")
        pg.wait_for_function("window.__ready === true", timeout=60000)
        out[s] = pg.evaluate("({duration: window.SCENE.duration, cues: (window.SCENE.cues||[]).map(c => ({...c, t0: Math.round(c.t0*100)/100, t1: c.t1 == null ? null : Math.round(c.t1*100)/100}))})")
    b.close()
json.dump(dict(sorted(out.items())), open(CJ, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("wrote narration/cues.json", len(out))
