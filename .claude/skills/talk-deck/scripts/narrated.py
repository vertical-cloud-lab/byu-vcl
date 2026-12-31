"""The narrated preview of the deck: each main slide drawn from index.html, its clips playing in place, and
its `say` voiced by Kokoro, joined into out/narrated-preview.mp4. Steps (Kokoro lives in its own venv):

    python scripts/narrated.py render                 # stills per build step + the over-clip layer (Playwright);
                                                      # warns about text that overflows its box or is under 24 pt
    <tts venv python> scripts/narrated.py tts         # Kokoro: out/say/NN-P.wav, one per voice part
    python scripts/narrated.py compose                # ffmpeg: one segment per slide, then the joined preview
    python scripts/narrated.py sheet                  # contact sheet of the live slides (posters, all builds)

`say` is split at the click cues in `notes` (layout.plan). A clip with its own sound starts after the voice
part before its cue, and the next part waits for it, so two voices never overlap; muted clips and builds
start at their cue and the voice runs on. compose also writes out/timing.json, the schedule.
"""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L  # noqa: E402  (imports only json/re/pathlib at module level, so the tts venv can load it)

DECK, OUT = L.DECK, L.DECK / "out"
OUT.mkdir(exist_ok=True)
MAIN = L.main_slides()
LEAD, GAP, TAIL = 0.6, 0.4, 0.9
VOICE = "af_heart"
# Pronunciation fixes, [regex, replacement], from an optional say.json beside the storyboard. Kokoro takes
# phonemes inline, e.g. ["\\bCALPHAD\\b", "[CALPHAD](/kˈælfæd/)"]. Find them by transcribing the first preview.
_SAY = DECK / "say.json"
SAY = json.loads(_SAY.read_text(encoding="utf-8")) if _SAY.exists() else []


# Text that doesn't fit its box, or is smaller than 48 px (24 pt on the slide), in the fonts this machine has.
FIT_JS = """() => [...document.querySelectorAll('.slide.on .tx, .slide.on .title')].flatMap(e => {
  const out = [], t = e.innerText.trim().slice(0, 60), fs = parseFloat(getComputedStyle(e).fontSize);
  if (e.scrollHeight > e.clientHeight + 2) out.push(`overflows its box by ${e.scrollHeight - e.clientHeight} px: "${t}"`);
  if (e.scrollWidth > e.clientWidth + 2) out.push(`is ${e.scrollWidth - e.clientWidth} px too wide: "${t}"`);
  if (fs < 47.5) out.push(`is ${fs / 2} pt (under 24 pt): "${t}"`);
  return out; })"""


def steps_of(s):
    return sorted({e["click"] for e in L.elements(s) if e.get("click")})


def render():
    from playwright.sync_api import sync_playwright
    url = (DECK / "index.html").as_uri()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for k, s in enumerate(MAIN, 1):
            n = s["n"]
            for st in [0] + steps_of(s):
                pg.goto(f"{url}?slide={k}&static=1&step={st}")
                pg.wait_for_function("document.title === 'ready'", timeout=30000)
                pg.wait_for_timeout(250)
                pg.screenshot(path=str(OUT / f"slide-{n:02d}-s{st}.png"))
            for w in pg.evaluate(FIT_JS):                      # checked at the last build step
                print(f"  slide {n} ({s['id']}): text {w}")
            if any(e.get("top") for e in L.elements(s)):
                pg.goto(f"{url}?slide={k}&layer=top")
                pg.wait_for_function("document.title === 'ready'", timeout=30000)
                pg.wait_for_timeout(150)
                pg.screenshot(path=str(OUT / f"top-{n:02d}.png"), omit_background=True)
            print("rendered", n, s["id"])
        b.close()
    # the voice parts, for the tts step (its venv has no python-pptx or Pillow)
    (OUT / "plan.json").write_text(json.dumps({s["n"]: L.plan(s)[0] for s in MAIN}, indent=1, ensure_ascii=False), encoding="utf-8")


def sheet():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    url = (DECK / "index.html").as_uri()
    shots = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for k, s in enumerate(MAIN, 1):
            pg.goto(f"{url}?slide={k}&step=9")
            pg.wait_for_timeout(500)
            p = OUT / f"live-{s['n']:02d}.png"
            pg.screenshot(path=str(p))
            shots.append(p)
        b.close()
    cols, tw = 4, 480
    th = tw * 9 // 16
    for part in range(0, len(shots), 12):
        sub = shots[part:part + 12]
        im = Image.new("RGB", (cols * (tw + 8), ((len(sub) + cols - 1) // cols) * (th + 8)), "#333")
        for i, p in enumerate(sub):
            t = Image.open(p).resize((tw, th))
            im.paste(t, ((i % cols) * (tw + 8), (i // cols) * (th + 8)))
        im.save(OUT / f"sheet-{part // 12 + 1}.png")
        print("sheet", OUT / f"sheet-{part // 12 + 1}.png")


def tts():
    import numpy as np, soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    (OUT / "say").mkdir(exist_ok=True)
    plan_file = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT / "plan.json"
    dfile = OUT / "say" / "durations.json"
    dur = {int(k): v for k, v in json.loads(dfile.read_text(encoding="utf-8")).items()} if dfile.exists() and len(sys.argv) > 2 else {}
    plans = {int(k): v for k, v in json.loads(plan_file.read_text(encoding="utf-8")).items()}
    for s in [x for x in L.SB["slides"] if x["n"] in plans]:
        parts = plans[s["n"]]
        dur[s["n"]] = []
        for p, text in enumerate(parts):
            f = OUT / "say" / f"{s['n']:02d}-{p}.wav"
            if not text:
                dur[s["n"]].append(0.0)
                continue
            for pat, rep in SAY:
                text = re.sub(pat, rep, text)
            a = np.concatenate([r.audio.numpy() for r in pipe(text, voice=VOICE, speed=1.08)])
            sf.write(f, a, 24000)
            dur[s["n"]].append(len(a) / 24000)
        plan_s = f" (planned {s['seconds']})" if s.get("seconds") else ""
        print(f"say {s['n']:02d}: {' + '.join(f'{d:.1f}' for d in dur[s['n']])} s{plan_s}")
    dfile.write_text(json.dumps(dur, indent=1), encoding="utf-8")


def schedule(s, durs):
    """Absolute times on the slide: voice parts, clip starts, build appearances, and the slide's length."""
    parts, events = L.plan(s)
    t, sched, ends = LEAD, [], []
    for ev in [e for e in events if e["after"] == -1]:
        sched.append({**ev, "t": LEAD})
        if ev["what"] == "play":
            ends.append(LEAD + ev["seconds"])
    for p, _ in enumerate(parts):
        d = durs[p] if p < len(durs) else 0.0
        if d:
            sched.append({"what": "voice", "part": p, "t": round(t, 2), "seconds": round(d, 2)})
        t += d
        for ev in [e for e in events if e["after"] == p]:
            if ev["what"] == "pause":
                sched.append({**ev, "t": round(t, 2)})
                t += ev["seconds"]
            elif ev["what"] == "play" and ev["audio"]:
                t0 = t + GAP
                sched.append({**ev, "t": round(t0, 2)})
                t = t0 + ev["seconds"] + GAP
            else:
                sched.append({**ev, "t": round(t + 0.2, 2)})
                if ev["what"] == "play":
                    ends.append(t + 0.2 + ev["seconds"])
    D = max(t + TAIL, max(ends, default=0) + 0.5, 3.0)
    return sched, D


def compose():
    durs = {int(k): v for k, v in json.loads((OUT / "say" / "durations.json").read_text(encoding="utf-8")).items()}
    seg_list, timing, t_all = [], [], 0.0
    for s in MAIN:
        n = s["n"]
        sched, D = schedule(s, durs.get(n, []))
        els = {e.get("key"): e for e in L.elements(s) if e["t"] == "media"}
        args, fl, ai = [], [], []
        # background: step-0 still, later steps laid over from their appear time
        stills = [(0, 0.0)] + [(e["click"], e["t"]) for e in sched if e["what"] == "appear"]
        for j, (st, _) in enumerate(stills):
            args += ["-loop", "1", "-t", f"{D:.3f}", "-i", str(OUT / f"slide-{n:02d}-s{st}.png")]
        last = "0:v"
        for j, (st, t0) in enumerate(stills[1:], start=1):
            fl.append(f"[{last}][{j}:v]overlay=enable='gte(t,{t0:.3f})'[b{j}]")
            last = f"b{j}"
        idx = len(stills)
        # clips: first frame held until they start (appearing clips show only from their start)
        for ev in [e for e in sched if e["what"] == "play"]:
            e = els[ev["key"]]
            x, y, w, h = e["box"]
            w, h = int(round(w)), int(round(h))
            args += ["-i", str(DECK / "media" / e["file"])]
            sc = f"scale={w}:{h}:force_original_aspect_ratio={'decrease' if e['fit'] == 'contain' else 'increase'}" + ("" if e["fit"] == "contain" else f",crop={w}:{h}")
            fl.append(f"[{idx}:v]{sc},tpad=start_mode=clone:start_duration={ev['t']:.3f}:stop_mode=clone:stop_duration={D:.3f},trim=0:{D:.3f},setpts=PTS-STARTPTS[c{idx}]")
            en = f":enable='gte(t,{ev['t']:.3f})'" if ev.get("appear") else ""
            fl.append(f"[{last}][c{idx}]overlay=x={x:.0f}+({w}-overlay_w)/2:y={y:.0f}+({h}-overlay_h)/2:eof_action=pass{en}[v{idx}]")
            last = f"v{idx}"
            if e["audio"]:
                fl.append(f"[{idx}:a]aresample=48000,adelay={int(ev['t'] * 1000)}:all=1[a{idx}]")
                ai.append(f"[a{idx}]")
            idx += 1
        top = OUT / f"top-{n:02d}.png"
        if top.exists() and any(e.get("top") for e in L.elements(s)):
            args += ["-loop", "1", "-t", f"{D:.3f}", "-i", str(top)]
            fl.append(f"[{last}][{idx}:v]overlay[t{idx}]")
            last = f"t{idx}"
            idx += 1
        for ev in [e for e in sched if e["what"] == "voice"]:
            args += ["-i", str(OUT / "say" / f"{n:02d}-{ev['part']}.wav")]
            fl.append(f"[{idx}:a]aresample=48000,volume=1.6,adelay={int(ev['t'] * 1000)}:all=1[n{idx}]")
            ai.append(f"[n{idx}]")
            idx += 1
        fl.append(f"[{last}]fps=30,format=yuv420p[vout]")
        if ai:
            fl.append(f"{''.join(ai)}amix=inputs={len(ai)}:normalize=0,apad,atrim=0:{D:.3f},aformat=channel_layouts=stereo[aout]")
        else:
            fl.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{D:.3f}[aout]")
        seg = OUT / f"seg-{n:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(fl), "-map", "[vout]", "-map", "[aout]",
                        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{D:.3f}", str(seg)], check=True)
        seg_list.append(seg)
        timing.append({"n": n, "id": s["id"], "start": round(t_all, 2), "seconds": round(D, 2), "planned": s.get("seconds"), "events": sched})
        t_all += D
        print(f"segment {n:02d} {s['id']}: {D:.1f} s" + (f" (planned {s['seconds']})" if s.get("seconds") else ""))
    lst = OUT / "segments.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in seg_list), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(OUT / "narrated-preview.mp4")], check=True)
    (OUT / "timing.json").write_text(json.dumps({"total_s": round(t_all, 1), "slides": timing}, indent=1), encoding="utf-8")
    print(f"narrated preview: {t_all / 60:.1f} min, {len(seg_list)} slides -> out/narrated-preview.mp4")


if __name__ == "__main__":
    {"render": render, "tts": tts, "compose": compose, "sheet": sheet}[sys.argv[1]]()
