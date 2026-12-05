#!/usr/bin/env python3
"""Video 1 (issue #444): machining and assembly of the desktop LPBF printer, with no text.

This drives digital-alloy-lab PR 266's own build animation, desktop-lpbf/cad/render_build.py (with
render_machining.py, render_vmc.py and render_scale.py), which already shows every step of the current
low-profile design: what arrives, the chamber frame and floor plate cut on a VF-4 with its 4th axis, the build
module's parts turned, welded and honed, the heated build module put together, the process module built up
round the chamber, then the rack and the gas module. Nothing under .sources/ is edited. This script imports
those modules and changes four things from outside:

  no text      every caption, title, zone label, dimension label and ruler label is switched off (see NO TEXT
               below), and the two logo debosses are left out of the model
  no tray      the model is built without the Kardex tray, its dock and the umbilicals to it: the three modules
               end up on a plain bench, since video 2 installs the machine on a lab bench in CB154
  pace         every frame count in the original is multiplied (it was written for 9 fps; this is 30 fps), by
               more where something interesting happens and by less through screws and batches (PACE below)
  output       frames go straight to ffmpeg at 1920 x 1080, one clip per chapter, instead of a list in memory

    export PATH=/tmp/bin:$PATH        # an ffmpeg on PATH
    xvfb-run -a -s "-screen 0 1920x1080x24" python video1_build.py all            # seven chapters, then the join
    xvfb-run -a -s "-screen 0 1920x1080x24" python video1_build.py kit module     # just those chapters
    python video1_build.py join                                                    # out/clean/video1_build.mp4
    ... --size 640x360 --pace 0.35 --aa fxaa --tag draft                           # a quick draft of everything

Chapters are independent processes (each builds the model in about 16 s), so two or three can run side by side.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(os.environ.get("LPBF_SRC", HERE / ".sources"))
CAD = SRC / "desktop-lpbf" / "cad"
OUT = Path(os.environ.get("LPBF_OUT", HERE / "out"))
FPS = 30
# "machining" is the original's chapter 2 in one piece; "chamber" (the frame and floor plate on the VF-4) and "parts"
# (everything else in it) are the same chapter in two processes, and are what `all` and `join` use
CHAPTER_NAMES = ("intro", "kit", "chamber", "parts", "module", "process", "tray")


def _args(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="+", help="intro kit machining module process tray | all | join")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--pace", type=float, default=1.0, help="multiplies every frame count (0.35 for a quick draft)")
    ap.add_argument("--aa", default="ssaa", choices=("ssaa", "fxaa", "msaa", "none"))
    ap.add_argument("--tag", default="", help="suffix for the clip names (e.g. draft)")
    ap.add_argument("--crf", type=int, default=14, help="for the chapter clips; the join re-encodes at crf 18")
    ap.add_argument("--jobs", type=int, default=2, help="with 'all': chapters rendered side by side")
    ap.add_argument("--count", action="store_true", help="draw nothing: count each chapter's frames (to set the pace)")
    ap.add_argument("--record", default="", help="also record each chapter's scene for stage 2 into DIR/v1_<chapter> "
                                                 "(lpbfvid/vtkrecord.py; blender/export_record.py reads it)")
    ap.add_argument("--record-only", action="store_true", help="with --record: record without drawing or encoding")
    return ap.parse_args(argv)


ARGS = _args(sys.argv[1:])
SIZE = tuple(int(v) for v in ARGS.size.split("x"))
sys.argv = sys.argv[:1]            # render_build reads sys.argv for --quick when it is imported


# ================================================================================================ pace
class Pace:
    """How many frames each move gets. The original's counts were chosen for 9 fps; `chapter` is the multiple of
    those counts a chapter gets by default (30 / 9 = 3.33 would play at the original's pace), `site` is a further
    factor for one nf() call in the original, by function name and line (the pinned commit's), and the stack holds
    factors pushed for the length of a call (screws, a named beat)."""
    chapter = dict(intro=1.0, kit=1.7, machining=1.7, chamber=1.7, parts=1.7, module=2.4, process=2.3, tray=2.5)
    screws = 0.62                    # every drive(): the repetitive part
    hold = 1.0                       # shot(n > 1): frames held on a still
    site = {
        # (function, line) in digital-alloy-lab 61c286c, the build video's version 4 renderer (from 7a92220 only the
        # tray chapter's turn moved, 1550 -> 1553: three lines more for its person's new spot)
        # kit: the pull-back over everything that arrives, a little longer
        ("chapter_kit", 912): 1.25,
        # the chamber: the stock and the finished part each get a calm look
        ("chapter_chamber", 281): 1.2, ("chapter_chamber", 321): 1.5,
        ("_animate_op", 372): 1.25,                                 # the core slug lifting out in one piece
        ("_rotary_setup", 418): 1.2,                                # the 4th axis indexing to the next wall
        # the build module's body: weld and hone are quick beats; the other machined parts go by as one batch
        ("chapter_machining", 1019): 0.8, ("chapter_machining", 1045): 0.9, ("chapter_machining", 1139): 0.8,
        # module assembly: the stack going down into the bore, and the finished module's turn (version 4 already
        # doubled that turn's frames, so it needs less on top)
        ("chapter_module", 1267): 1.5, ("chapter_module", 1292): 1.1,
        # process module: the chamber on its base, the build module docking along its swap path, the Z arm taking
        # it, the door closing
        ("chapter_process", 1348): 1.2, ("chapter_process", 1390): 1.9, ("chapter_process", 1405): 1.3,
        ("chapter_process", 1451): 1.2,
        # the finished machine: one slow turn round it (version 4: 72 frames, twice version 3's)
        ("chapter_tray", 1553): 1.8,
    }
    # fly(): a factor by the name of the first part flying in (first match wins)
    fly = [("Process chamber body", 1.5), ("Chamber lid (", 1.4), ("Optics bridge (", 1.4), ("2-axis galvo", 1.4),
           ("f-theta lens", 1.4), ("Guard frame", 1.5), ("Build plate M50", 1.5), ("Build module M50", 1.4),
           ("Heater block M50", 1.3), ("Reservoir", 1.3), ("19 in. rack frame", 1.2), ("Base plate, gas", 1.1),
           ("Lift-out wall liner", 0.9), ("Helical inserts", 0.8), ("Disc springs", 0.8)]
    # machine_op(): by actor key. The chamber's cuts are the ones to watch; the rest are short
    # (version 4 already runs the routine ones 2 to 4 times faster than version 3, so these are larger than they were)
    op = [("ch-part", 1.5), ("m-", 1.2), ("h", 1.1)]
    k = 1.0
    stack: list[float] = []

    @classmethod
    def factor(cls):
        f = cls.k * ARGS.pace
        for s in cls.stack:
            f *= s
        return f

    @classmethod
    @contextlib.contextmanager
    def scaled(cls, s):
        cls.stack.append(s)
        try:
            yield
        finally:
            cls.stack.pop()


def nf(n):
    """render_build.nf: frames for a step. Looked up by every chapter at call time, so the factor can change as the
    chapter goes."""
    fr = sys._getframe(1)
    site = Pace.site.get((fr.f_code.co_name, fr.f_lineno), 1.0)
    return max(2, int(round(n * Pace.factor() * site)))


# ================================================================================================ NO TEXT
def _nothing(*a, **k):
    return None


import pyvista as pv  # noqa: E402

# 1. Nothing can add 2-D text or point labels to any plotter: render_build's captions (Stage.caption), its kit zone
#    labels, render_scale's dimension and ruler labels and render_low's titles all go through these two.
pv.Plotter.add_text = _nothing
pv.Plotter.add_point_labels = _nothing

sys.path.insert(0, str(CAD))
import logos  # noqa: E402

# 2. No logo debosses (the VCL lockup on the chamber door, BYU's Y on the rack drawer): lpbf_low.build() looks
#    logos.apply up when it runs.
logos.apply = lambda parts, M=None: parts

import numpy as np  # noqa: E402
import render_build as RB  # noqa: E402
import render_low as RL  # noqa: E402
import render_scale as RS  # noqa: E402

assert not RB.QUICK
M = RB.M
# version 4 scales its feature-edge lines with the frame (--res); this script sizes the frame itself
RL.EDGE_W = max(1.0, 0.75 * SIZE[1] / 540.0)

# 3. The callers of those two, switched off by name as well, so nothing depends on 1 alone.
RB.Stage.caption = _nothing
RL.Scene.title = _nothing


def _add_refs(st, key, pieces, labels=()):
    """render_scale.add_refs without its labels: the soda can, the steel rule (ticks, no numbers) and the person."""
    st.add_multi(key, pieces)


# render_scale.add_dims draws dimension lines with a label in mm and inches: left out altogether. The calls still
# mark beats in the original, so they are used to slow down for them (BEATS).
BEATS = {"ch-dims": 1.0, "proc-dims": 1.2, "mod-dims": 1.0, "tray-dims": 1.0, "kit-dims": 1.0}


def _add_dims(st, key, dims, **kw):
    Pace.stack.append(BEATS.get(key, 1.0))
    _DIMS.append(key)


def _remove_dims(st, key):
    if key in _DIMS:
        _DIMS.remove(key)
        Pace.stack.pop()


_DIMS: list[str] = []
RS.add_refs = _add_refs
RS.add_dims = _add_dims
RS.remove_dims = _remove_dims
RB.nf = nf


# ================================================================================================ output
class Encoder:
    """Raw RGB frames to ffmpeg (libx264, yuv420p, 30 fps)."""

    def __init__(self, path: Path, size, crf):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path, self.n = path, 0
        self.last = None
        if ARGS.count or ARGS.record_only:
            self.proc = None
            return
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
             "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
             "-threads", os.environ.get("FFMPEG_THREADS", "2"), "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)

    def write(self, img, n=1):
        buf = np.ascontiguousarray(img[:, :, :3]).tobytes()
        for _ in range(n):
            self.proc.stdin.write(buf)
        self.n += n
        self.last = buf

    def hold(self, seconds):
        if REC[0] is not None:                       # the record holds its last state for as long
            REC[0].frame += int(round(seconds * FPS))
        if self.proc is None:
            self.n += int(round(seconds * FPS))
        elif self.last is not None:
            for _ in range(int(round(seconds * FPS))):
                self.proc.stdin.write(self.last)
                self.n += 1

    def close(self):
        if self.proc is not None:
            self.proc.stdin.close()
            self.proc.wait()


ENC: Encoder | None = None
# V1_STILLS=dir,every: also save every Nth frame as a PNG, to look at
STILLS = (os.environ["V1_STILLS"].split(",")[0], int(os.environ["V1_STILLS"].split(",")[1])) if os.environ.get("V1_STILLS") else None
T0 = time.time()


REC = [None]          # a VtkRecorder while a chapter is recorded (--record)


def _shot(self, n=1):
    """Stage.shot: one frame rendered and written n times (the original kept every frame in a list)."""
    if n > 1:
        n = max(1, int(round(n * Pace.factor() * Pace.hold)))
    if ARGS.count:
        ENC.n += n
        return
    self.apply()
    if REC[0] is not None:
        REC[0].record(n)
    if ARGS.record_only:
        ENC.n += n
        return
    img = self.sc.shot()
    ENC.write(img, n)
    if STILLS and ENC.n // STILLS[1] != (ENC.n - n) // STILLS[1]:
        from PIL import Image
        Image.fromarray(img).save(Path(STILLS[0]) / f"{ENC.path.stem}_{ENC.n:05d}.png")
    if ENC.n // 150 != (ENC.n - n) // 150:
        print(f"  {ENC.path.stem}: frame {ENC.n} ({ENC.n / FPS:.1f} s) after {time.time() - T0:.0f} s", flush=True)


RB.Stage.shot = _shot

# The original framed every shot for 880 x 540 with a title above and a caption below. With no text and a 16:9 frame
# the subject can be larger: every camera distance is multiplied by its chapter's factor.
ZOOM = dict(intro=1.0, kit=0.96, machining=0.85, chamber=0.85, parts=0.85, module=0.8, process=0.85, tray=0.92)
ZOOM_NOW = [1.0]


def _cam(self, focal, dist, az, el):
    self.sc.cam(RL.orbit(focal, dist * ZOOM_NOW[0], az, el), focal)


RB.Stage.cam = _cam


def check_sites():
    """Every Pace.site entry must point at a line of the pinned source that calls nf(): a moved line would otherwise
    lose its factor without a word."""
    import inspect
    import render_machining as RMACH
    for (fn, line) in Pace.site:
        f = getattr(RB, fn, None) or getattr(RMACH, fn)
        src, start = inspect.getsourcelines(f)
        if not (0 <= line - start < len(src)) or "nf(" not in src[line - start]:
            raise SystemExit(f"Pace.site: {fn} line {line} is not an nf() call in the fetched source")


check_sites()

# ---- pace hooks on the original's helpers
_drive, _fly, _machine_op = RB.drive, RB.fly, RB.machine_op


def drive(st, key, shoot, **kw):
    with Pace.scaled(Pace.screws):
        return _drive(st, key, shoot, **kw)


def fly(st, idxs, frames, frm, cam, caption, sub, xf=None, extra=None):
    if not idxs:                       # parts this build does not have (the tray, its dock): no empty beat
        return
    name = st.parts[idxs[0]].name
    f = next((v for k, v in Pace.fly if k in name), 1.0)
    return _fly(st, idxs, max(2, int(round(frames * f))), frm, cam, caption, sub, xf=xf, extra=extra)


def machine_op(st, key, before, after, axis, tool, frames, color, caption, sub, cam, spin=None, tool_offset=0.0):
    f = next((v for k, v in Pace.op if key.startswith(k)), 1.0)
    return _machine_op(st, key, before, after, axis, tool, max(3, int(round(frames * f))), color, caption, sub, cam,
                       spin=spin, tool_offset=tool_offset)


RB.drive, RB.fly, RB.machine_op = drive, fly, machine_op
if ARGS.count:
    RB.halfspace_keep = lambda R_shape, axis, s: (None, 0.0)


# ================================================================================================ the plain bench
BENCH = dict(w=2700.0, d=940.0, t=40.0, h=857.0, leg=60.0)     # top at the level the modules' feet stand on (Z_TRAY)
BENCH_TOP, BENCH_LEG, FLOOR_COL = "#c9ced4", "#7d868e", "#eceff2"


def bench_pieces(floor=True):
    """A plain bench for the three modules to stand on, in place of the Kardex tray the original ends on: a 2.7 x
    0.94 m top, 857 mm above a floor (the height the original puts its tray at), on four legs with a stretcher."""
    z1 = M.Z_TRAY
    z0 = z1 - BENCH["t"]
    zf = z1 - BENCH["h"]
    w, d, s = BENCH["w"] / 2, BENCH["d"] / 2, BENCH["leg"]
    top = pv.Box((-w, w, -d, d, z0, z1))
    legs, rails = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (w - 90.0), sy * (d - 80.0)
            legs.append(pv.Box((cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, zf, z0)))
        rails.append(pv.Box((sx * (w - 90.0) - 20, sx * (w - 90.0) + 20, -(d - 80.0), d - 80.0, zf + 180.0, zf + 230.0)))
    rails.append(pv.Box((-(w - 90.0), w - 90.0, -20, 20, zf + 180.0, zf + 230.0)))
    frame = legs[0].merge(legs[1:] + rails)
    out = [(top, BENCH_TOP), (frame, BENCH_LEG)]
    if floor:      # wide enough that its edge is a far horizon, not a rectangle in the shot
        out.append((pv.Disc(center=(0.0, 0.0, zf - 1.0), inner=0.0, outer=40000.0, normal=(0, 0, 1), c_res=96), FLOOR_COL))
    return out


def bystander():
    """The original's person for scale in the closing turn (render_scale.person, 1.75 m), standing where it puts
    him, at the bench's right end (DAL 61c286c: 520 mm out from the tray's right end and 320 mm toward the front;
    7a92220 had him at 640 and 150). Here he is there from the start of the chapter, so he does not pop in, and
    the original's own call puts him on the same spot."""
    ox = M.TRAY["outer"][0] / 2
    return RS.person((ox + 520.0, -320.0, M.Z_TRAY - BENCH["h"]), facing=(-1.0, -0.15, 0.0), pose="relaxed",
                     colours=RS.SOFT_FACE)


# ================================================================================================ the chapters
def stage():
    t0 = time.time()
    parts = M.build(module="M50", include_tray=False)
    # On a busy runner VTK's first X connection sometimes fails ("Render window is not current", or a fall-back to
    # OSMesa, which is not installed): draw one empty frame, and make the stage again if that does not work.
    for attempt in range(8):
        st = RB.Stage(parts, size=SIZE)
        try:
            if ARGS.aa != "ssaa":
                st.pl.disable_anti_aliasing()
                if ARGS.aa != "none":
                    st.pl.enable_anti_aliasing(ARGS.aa)
            st.apply()
            st.sc.shot()
            if os.environ.get("DISPLAY") and st.pl.render_window.GetClassName() == "vtkOSOpenGLRenderWindow":
                raise RuntimeError("got an OSMesa window")
            break
        except Exception as e:  # noqa: BLE001
            print(f"stage: no usable render window ({e!r}); trying again ({attempt + 2})", flush=True)
            with contextlib.suppress(Exception):
                st.pl.close()
            time.sleep(1.0 + attempt)
    else:
        raise SystemExit("no render window after 8 tries")
    # as render_build.main(): the screws that are driven in on screen are drawn by the animation, not as model parts
    st.hidden.update(i for i, p in enumerate(parts) if "fastener" in p.tags
                     and RB.FS.CATALOG[p.mcm]["kind"] in ("shcs", "fhcs", "set", "captive"))
    RB.CATS[:] = [(c, title.replace("{rack_u}", str(RB.rack_units(parts)))) for c, title in RB.CATS]
    print(f"model: {len(parts)} parts, stage ready in {time.time() - t0:.0f} s", flush=True)
    return st


def never(st):
    """Never drawn: the tray dock's contacts, which stay in a build without the tray, and the calibration power
    head and its stand on the build plate (a commissioning tool, tagged as context in the model)."""
    return set(st.find("Dock PE contacts")) | {i for i, p in enumerate(st.parts) if "calibration" in p.tags}


class _Keep(set):
    """st.hidden for the tray chapter: clear() keeps the parts that are never drawn."""

    def __init__(self, it, keep):
        super().__init__(it)
        self._keep = set(keep)

    def clear(self):
        super().clear()
        self.update(self._keep)


def run(name):
    global ENC
    tag = f"-{ARGS.tag}" if ARGS.tag else ""
    path = OUT / "v1" / f"{name}{tag}.mp4"
    st = stage()
    st.hidden.update(never(st))
    ENC = Encoder(path, SIZE, ARGS.crf)
    if ARGS.record:
        from lpbfvid.vtkrecord import VtkRecorder
        REC[0] = VtkRecorder(st.pl, ARGS.record, f"v1_{name}", FPS, SIZE)

        def label_of(actor, st=st):
            """The part's name in DAL's model, or the key of the extra it belongs to (a tool, the stock, a person):
            DAL's actors carry no names of their own, and the collision audit's report is read by them."""
            for a, e, sec, prt in st.sc.actors.values():
                if actor is a or actor is sec:
                    return getattr(prt, "name", "")
            for key, acts in st.extra.items():
                if any(actor is x for x in acts):
                    return f"extra:{key}"
            for key, a in getattr(st.sc, "dyn", {}).items():
                if actor is a:
                    return f"dyn:{key}"
            return ""
        REC[0].label_of = label_of
    Pace.k = Pace.chapter[name]
    ZOOM_NOW[0] = ZOOM[name]
    t0 = time.time()
    if name == "intro":
        # the finished machine first, for a viewer who has never seen it: three modules on a bench, a slow quarter turn
        st.hidden = _Keep(st.hidden, never(st))
        st.hidden.clear()
        st.shown.update(range(len(st.parts)))
        st.add_multi("v1-bench", bench_pieces())
        n = max(2, int(round(4.0 * FPS * ARGS.pace)))
        for f in range(n):
            t = f / (n - 1)
            e = RB.ease(t)
            st.cam((0.0, 0.0, -40.0), 4500 - 500 * e, -40 + 30 * t, 19 - 3 * e)
            st.shot()
    elif name == "kit":
        RB.chapter_kit(st)
    elif name == "machining":
        RB.chapter_machining(st)
    elif name == "chamber":
        st.shown.clear()
        st.mat.clear()
        res = RB.RMACH.chapter_chamber(st, RB)
        print("chamber ops vs model:", {k: f"{100 * v:.3f} %" for k, v in res.items()}, flush=True)
    elif name == "parts":
        RB.RMACH.chapter_chamber = lambda st_, rb_: {}      # done in the "chamber" process
        RB.chapter_machining(st)
    elif name == "module":
        RB.chapter_module(st)
    elif name == "process":
        # as after chapter 3: the module's own screws are model parts from here on
        st.hidden.difference_update(i for i, p in enumerate(st.parts) if "fastener" in p.tags and p.group in ("module", "piston"))
        RB.chapter_process(st)
    elif name == "tray":
        st.hidden = _Keep(st.hidden, never(st))
        st.add_multi("v1-bench", bench_pieces())
        st.add_multi("v1-floor", bench_pieces()[2:])
        st.add_multi("tray-person", bystander())
        n = nf(12)
        # the original's own start for this chapter run by itself: the process module as chapter 4 leaves it
        st.shown.update(i for i, p in enumerate(st.parts) if p.step <= 9 or p.step == 12)
        st.shown.difference_update(st.find("Rack side panels", "19 in. rack", "UPS", "Fiber laser source", "Scan + laser",
                                           "DIN-rail", "Operator panel", "E-stop", "Key switch", "Emission", "Reset"))
        st.hidden.clear()
        st.extra["v1-bench"] = st.extra["v1-bench"][:2]            # the top and the frame rise; the floor stays put
        for f in range(n):
            t = RB.ease((f + 1) / n)
            st.move("v1-bench", RB.T((0, 0, -320.0 * (1 - t))))
            st.cam((0.0, 0.0, 40.0), 3800, 20 + 10 * t, 30)
            st.shot()
        RB.chapter_tray(st)
        ENC.hold(1.6)
    else:
        raise SystemExit(f"unknown chapter {name}")
    ENC.close()
    if REC[0] is not None:
        REC[0].save()
    if ARGS.count or ARGS.record_only:
        print(f"{'count' if ARGS.count else 'recorded'} {name}: {ENC.n} frames, {ENC.n / FPS:.1f} s", flush=True)
        return
    meta = dict(chapter=name, frames=ENC.n, seconds=ENC.n / FPS, size=list(SIZE), render_s=round(time.time() - t0, 1))
    path.with_suffix(".json").write_text(json.dumps(meta) + "\n")
    print(f"{path}: {ENC.n} frames, {ENC.n / FPS:.1f} s, rendered in {time.time() - t0:.0f} s", flush=True)


# ================================================================================================ the join
def join():
    """The seven chapter clips into one, with a short cross-fade between chapters."""
    tag = f"-{ARGS.tag}" if ARGS.tag else ""
    clips = [OUT / "v1" / f"{c}{tag}.mp4" for c in CHAPTER_NAMES]
    # a chapter rendered again with --tag hq (e.g. with the slower, cleaner anti-aliasing) takes its place
    if not tag:
        clips = [h if (h := c.with_name(c.stem + "-hq.mp4")).with_suffix(".json").exists() else c for c in clips]
    missing = [str(c) for c in clips if not c.exists()]
    if missing:
        raise SystemExit("missing chapter clips: " + ", ".join(missing))
    secs = [json.loads(c.with_suffix(".json").read_text())["seconds"] for c in clips]
    fade = 0.4
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for c in clips:
        cmd += ["-i", str(c)]
    filt, prev, off = [], "[0:v]", 0.0
    for k in range(1, len(clips)):
        off += secs[k - 1] - fade
        out = f"[x{k}]"
        filt.append(f"{prev}[{k}:v]xfade=transition=fade:duration={fade}:offset={off:.3f}{out}")
        prev = out
    dst = OUT / "clean" / f"video1_build{tag}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd += ["-filter_complex", ";".join(filt), "-map", prev, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    total = sum(secs) - fade * (len(clips) - 1)
    print(f"{dst}: {total:.1f} s ({', '.join(f'{c.stem} {s:.1f}' for c, s in zip(clips, secs))}), "
          f"{dst.stat().st_size / 1e6:.1f} MB", flush=True)


def run_all():
    """Each chapter in its own process, ARGS.jobs at a time, then the join."""
    base = [sys.executable, str(Path(__file__).resolve()), "--size", ARGS.size, "--pace", str(ARGS.pace), "--aa", ARGS.aa,
            "--crf", str(ARGS.crf)] + (["--tag", ARGS.tag] if ARGS.tag else []) \
        + (["--record", ARGS.record] if ARGS.record else []) + (["--record-only"] if ARGS.record_only else [])
    todo, live = list(CHAPTER_NAMES), {}
    # the longest chapters first, so the short ones fill in beside them
    todo.sort(key=lambda c: -dict(chamber=6, process=5, parts=4, module=3, tray=2, kit=1, intro=0)[c])
    failed, tries = [], {}
    while todo or live:
        while todo and len(live) < ARGS.jobs:
            c = todo.pop(0)
            tries[c] = tries.get(c, 0) + 1
            live[c] = subprocess.Popen(base + [c])
        for c, p in list(live.items()):
            if p.poll() is not None:
                del live[c]
                if p.returncode and tries[c] < 3:
                    print(f"{c}: exit {p.returncode}, trying again", flush=True)
                    todo.append(c)
                elif p.returncode:
                    failed.append(c)
        time.sleep(1.0)
    if failed:
        raise SystemExit("failed: " + ", ".join(failed))
    if not ARGS.record_only:
        join()


if __name__ == "__main__":
    for what in ARGS.what:
        if what == "all":
            run_all()
        elif what == "join":
            join()
        else:
            run(what)
