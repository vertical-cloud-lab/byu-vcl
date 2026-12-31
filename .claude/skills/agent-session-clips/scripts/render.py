"""Render agentic-session scenes to MP4 (and stills) by stepping time frame by frame.

Each scene in scenes/<name>.js draws itself as a pure function of t, so every
frame is exact: no screen recording, no dropped frames, crisp text at 1080p.

    python render.py demo                 # out/demo.mp4 + poster
    python render.py --all                     # every scene
    python render.py demo --stills 2,8,14 # PNG stills only, for checking
    python render.py demo --names handles # show people's GitHub handles instead of roles
    python render.py --all --check             # clipped-text check only (no video), every scene
    python render.py demo --variant full  # a scene's other layout: out/demo-full.mp4

Every render also runs the clipped-text check (engine/clipcheck.js) on every sixth frame and
prints any line of text whose glyphs are cut by a box that clips its overflow (a scrolling panel,
a card, a tile) or by the frame edge, with the time and the text. --check runs only the check,
stepping through every frame like a render and checking every --every seconds, and exits 1 if it
finds anything; --report writes the hits as JSON.

Needs Playwright with Chromium (`uv run playwright install chromium`) and ffmpeg on PATH.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
CLIP = {"x": 0, "y": 0, "width": 1920, "height": 1080}


def scene_names() -> list[str]:
    return sorted(p.stem for p in (ROOT / "scenes").glob("*.js"))


def open_scene(page, name: str, names: str) -> float:
    url = (ROOT / "engine" / "stage.html").as_uri() + f"?scene={name}&names={names}"
    if ARGS.variant:                                   # a scene's other layout, e.g. --variant full
        url += f"&variant={ARGS.variant}"
    page.goto(url)
    page.wait_for_function("window.__ready === true", timeout=30_000)
    if ARGS.bg:                                        # e.g. --bg "#FFFFFF" for a white slide deck
        page.add_style_tag(content=f":root {{ --bg: {ARGS.bg}; }}")
    return float(page.evaluate("window.__duration"))


CHECK_JS = ROOT / "engine" / "clipcheck.js"


def clip_hits(page, t: float) -> list[dict]:
    """The clipped-text check on the frame as drawn at t (engine/clipcheck.js)."""
    if not page.evaluate("typeof window.__clipCheck === 'function'"):
        page.add_script_tag(path=str(CHECK_JS))
    hits = page.evaluate("window.__clipCheck()")
    for h in hits:
        h["t"] = round(t, 2)
    return hits


def summarize(name: str, hits: list[dict], samples: int) -> dict:
    """Distinct cut lines (same text, same cause) and how many sampled frames had any."""
    lines: dict[tuple, dict] = {}
    for h in hits:
        k = (h["kind"], h["by"], h["edge"], h["text"])
        if k not in lines:
            lines[k] = {**h, "first": h["t"], "last": h["t"], "frames": 0}
        lines[k]["last"] = h["t"]
        lines[k]["frames"] += 1
    frames = len({h["t"] for h in hits})
    out = {"scene": name, "samples": samples, "frames_with_cuts": frames, "lines": len(lines),
           "hits": sorted(lines.values(), key=lambda x: x["first"])}
    if not lines:
        print(f"  check {name}: no clipped text in {samples} sampled frames")
    else:
        print(f"  check {name}: {len(lines)} clipped line(s) in {frames} of {samples} sampled frames")
        for x in out["hits"][:12]:
            span = f"{x['first']:.1f} s" if x["first"] == x["last"] else f"{x['first']:.1f}-{x['last']:.1f} s"
            print(f"    {span:>12}  {x['kind']:<9} {x['edge']:<6} {x['px']:>5.1f} px by {x['by']:<22} \"{x['text'][:70]}\"")
        if len(lines) > 12:
            print(f"    ... and {len(lines) - 12} more")
    return out


def check_scene(page, name: str, every: float) -> dict:
    """Step through every frame in order, as a render does (the camera measures each key on the first
    frame that reaches it), and run the check every `every` seconds. No screenshots, so it's quick."""
    dur = open_scene(page, name, ARGS.names)
    n, step = int(round(dur * ARGS.fps)), max(1, int(round(every * ARGS.fps)))
    hits, samples = [], 0
    for i in range(n):
        page.evaluate(f"window.__render({i / ARGS.fps})")
        if i % step == 0:
            hits += clip_hits(page, i / ARGS.fps)
            samples += 1
    return summarize(name, hits, samples)


def render_video(page, name: str, out: Path, fps: int, crf: int, scale: float) -> None:
    dur = open_scene(page, name, ARGS.names)
    n = int(round(dur * fps))
    vf = [] if scale == 1 else ["-vf", f"scale={int(1920*scale)}:-2:flags=lanczos"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
           *vf, "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    hits, samples = [], 0
    for i in range(n):
        page.evaluate(f"window.__render({i / fps})")
        if i % 6 == 0:
            hits += clip_hits(page, i / fps)
            samples += 1
        ff.stdin.write(page.screenshot(type="png", clip=CLIP))
        if i % (fps * 5) == 0:
            print(f"  {name}: frame {i}/{n} ({time.time() - t0:.0f} s)", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed for {name}")
    # poster: the last frame (the end card)
    page.evaluate(f"window.__render({dur - 0.05})")
    page.screenshot(path=str(out.with_suffix(".png")), clip=CLIP)
    print(f"  wrote {out.name} ({dur:.1f} s, {n} frames, {time.time() - t0:.0f} s to render)")
    summarize(name, hits, samples)


def render_stills(page, name: str, times: list[float], outdir: Path) -> None:
    open_scene(page, name, ARGS.names)
    for t in times:
        page.evaluate(f"window.__render({t})")
        p = outdir / f"{name}_t{t:05.1f}.png"
        page.screenshot(path=str(p), clip=CLIP)
        print("  wrote", p)


def main() -> None:
    global ARGS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--scale", type=float, default=1.0, help="output scale, e.g. 0.5 for a small preview")
    ap.add_argument("--stills", default="", help="comma-separated times: write PNGs instead of video")
    ap.add_argument("--names", default="roles", choices=["roles", "handles"])
    ap.add_argument("--variant", default="", help="a scene's other layout, passed as ?variant= (e.g. full); the output gets a -<variant> suffix")
    ap.add_argument("--bg", default="", help='stage background colour, e.g. "#FFFFFF" (default: engine.css --bg, #F5F4EF)')
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--check", action="store_true", help="only run the clipped-text check (no video)")
    ap.add_argument("--every", type=float, default=0.2, help="--check: seconds between sampled frames")
    ap.add_argument("--report", default="", help="--check: write the hits to this JSON file")
    ARGS = ap.parse_args()
    names = scene_names() if ARGS.all else ARGS.scenes
    if not names:
        sys.exit("name a scene or pass --all; scenes: " + ", ".join(scene_names()))
    out = Path(ARGS.out)
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.on("console", lambda m: m.type in ("error", "warning") and print("  [page]", m.text))
        page.on("pageerror", lambda e: print("  [pageerror]", e))
        if ARGS.check:
            res = [check_scene(page, name, ARGS.every) for name in names]
            browser.close()
            if ARGS.report:
                Path(ARGS.report).write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
            sys.exit(1 if any(r["lines"] for r in res) else 0)
        for name in names:
            if ARGS.stills:
                render_stills(page, name, [float(x) for x in ARGS.stills.split(",")], out)
            else:
                suffix = ("" if ARGS.names == "roles" else "-handles") + (f"-{ARGS.variant}" if ARGS.variant else "")
                render_video(page, name, out / f"{name}{suffix}.mp4", ARGS.fps, ARGS.crf, ARGS.scale)
        browser.close()


if __name__ == "__main__":
    main()
