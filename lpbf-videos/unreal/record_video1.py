#!/usr/bin/env python3
"""Records one chapter of video 1 (video1_build.py) for the Unreal pass, without drawing or encoding it.

    cd lpbf-videos
    xvfb-run -a -s "-screen 0 1920x1080x24" python unreal/record_video1.py CHAPTER RECORD_ROOT [video1_build options]
    # CHAPTER: intro kit chamber parts module process tray   ->  RECORD_ROOT/video1_<chapter>/{index.json, data.npz}
    # options are passed on to video1_build.py, e.g. --pace 0.2 for a short test

video1_build.py is imported as it is, with the same chapter argument, so its pace, its camera zoom and its
no-text switches all apply. Two things are replaced from outside, and nothing in it is edited:

  Stage.shot   poses the frame exactly as video1_build's own does (same hold lengths), then records the plotter
               (unreal/record_vtk.py) instead of rendering it
  Encoder      counts frames and passes holds to the recorder; no ffmpeg is started

video1_build.join() cross-fades the chapter clips by 0.4 s. The Unreal renders are joined the same way, from
chapters that are each exactly as long as these records (box/join_video1.sh).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

if len(sys.argv) < 3:
    raise SystemExit(__doc__)
CHAPTER, REC_ROOT = sys.argv[1], sys.argv[2]
os.environ.setdefault("LPBF_OUT", str(Path(REC_ROOT) / "_v1_out"))     # video1_build writes a small JSON per chapter
sys.argv = ["video1_build.py", CHAPTER, *sys.argv[3:]]

import video1_build as V1  # noqa: E402
from record_vtk import PlotterRecorder  # noqa: E402

RB = V1.RB
try:                                    # the roughness lpbfvid/printer.py gives each bare metal
    sys.path.insert(0, str(ROOT))
    from lpbfvid.printer import METALS
except Exception:                       # noqa: BLE001
    METALS = {"al6061": 0.38, "mic6": 0.42, "ss316l": 0.3, "ss304": 0.3, "ss174ph": 0.3, "steel": 0.35, "brass": 0.3}

STATE: dict = {}


def _rgb(h):
    h = h.lstrip("#")
    return tuple(round(int(h[i:i + 2], 16) / 255, 3) for i in (0, 2, 4))


# render_build's own colours for what is not a model part: stock, cutters, holders, screws
BY_COLOR = {
    _rgb(RB.STOCK_COL): dict(metal=0.9, rough=0.45, emit=0.0, mat="stock"),
    _rgb(RB.SS_STOCK): dict(metal=0.9, rough=0.4, emit=0.0, mat="stock_ss"),
    _rgb(RB.TOOL_COL): dict(metal=0.9, rough=0.28, emit=0.0, mat="cutter"),
    _rgb(RB.HOLDER_COL): dict(metal=0.85, rough=0.4, emit=0.0, mat="holder"),
    _rgb("#a9b1b9"): dict(metal=0.9, rough=0.35, emit=0.0, mat="screw"),
}


def hint_for(st):
    parts = {}
    for i, (a, e, s, p) in st.sc.actors.items():
        parts[a.GetAddressAsString("")] = p
        if s is not None and s != "empty":
            parts[s.GetAddressAsString("")] = p

    def hint(actor):
        p = parts.get(actor.GetAddressAsString(""))
        if p is not None:
            metal = p.mat in METALS
            return dict(metal=0.9 if metal else 0.0, rough=METALS.get(p.mat, 0.5), emit=0.0, mat=p.mat, label=p.name[:60])
        prop = actor.GetProperty()
        if prop.GetAmbient() >= 0.99 and prop.GetDiffuse() <= 0.01:          # Stage.add(glow=True)
            return dict(metal=0.0, rough=0.5, emit=1.0, mat="glow")
        c = tuple(round(float(x), 3) for x in prop.GetColor())
        h = BY_COLOR.get(c)
        return dict(h) if h else None
    return hint


def shot(self, n=1):
    if n > 1:
        n = max(1, int(round(n * V1.Pace.factor() * V1.Pace.hold)))
    self.apply()
    rec = STATE.get("rec")
    if rec is None:
        rec = STATE["rec"] = PlotterRecorder(self.pl, f"video1_{CHAPTER}", REC_ROOT, V1.FPS, V1.SIZE, hint=hint_for(self),
                                             background="#eef1f4")
    rec.record(n)
    V1.ENC.n += n
    if V1.ENC.n // 300 != (V1.ENC.n - n) // 300:
        print(f"  video1_{CHAPTER}: frame {V1.ENC.n}", flush=True)


class NoEncoder:
    def __init__(self, path, size, crf):
        path.parent.mkdir(parents=True, exist_ok=True)       # video1_build.run() writes its chapter JSON beside it
        self.path, self.n, self.last, self.proc = path, 0, None, None

    def write(self, img, n=1):
        self.n += n

    def hold(self, seconds):
        k = int(round(seconds * V1.FPS))
        self.n += k
        if STATE.get("rec") is not None:
            STATE["rec"].hold(k)

    def close(self):
        pass


RB.Stage.shot = shot
V1.Encoder = NoEncoder
V1.run(CHAPTER)
STATE["rec"].save()
print(f"video1_{CHAPTER}: {STATE['rec'].frame} frames recorded, {STATE['rec'].frame / V1.FPS:.1f} s (not rendered)", flush=True)
