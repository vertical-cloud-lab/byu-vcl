"""Paths, the text-free switches, and the scene every video starts from.

Import this before anything from PR 318's pipeline:

    from lpbfvid import base
    sc = base.new_scene("video3_robots")

It puts PR 318's vertical-lab/ on sys.path and sets, before `scene` is imported, the switches that keep that
pipeline free of text:

    VIZ3D_CLEAN=1          no title, step label, caption bar, gauges or leader labels (scene.Scene.overlay)
    VLAB_ONLY_TRAYS=""     no tray items (their UPSs carry maker logos and asset tags as 3-D text)
    VLAB_CLASS_D=0         no fixed Class D floor units (signs and pails with 3-D lettering)
    VLAB_SAFETY_OTHER=0    no other safety fittings (3-D lettering)
    VLAB_POWDER_POINT=0    no powder point (lettered plates)

The Class D extinguisher on each MiR250 stays (VLAB_MIR_CLASS_D is left on); lpbfvid.robots drops only its
lettering. Units are millimetres, z up, as everywhere in PR 318's pipeline.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get("LPBF_SRC", HERE / ".sources"))
VLAB = SRC / "vertical-lab"          # byu-vcl PR 318
LABTOUR = SRC / "lab-tour"           # byu-vcl PR 441, docs/lab-tour
DAL = SRC / "desktop-lpbf"           # digital-alloy-lab PR 266
CACHE = HERE / ".cache"
OUT = Path(os.environ.get("LPBF_OUT", HERE / "out"))

for k, v in (("VIZ3D_CLEAN", "1"), ("VLAB_ONLY_TRAYS", ""), ("VLAB_CLASS_D", "0"), ("VLAB_SAFETY_OTHER", "0"),
             ("VLAB_POWDER_POINT", "0"), ("VIZ3D_FPS", "30"), ("VIZ3D_SIZE", "1920x1080"), ("VIZ3D_PROGRESS", "1")):
    os.environ.setdefault(k, v)
if not VLAB.exists():
    raise SystemExit(f"{VLAB} is missing: run ./fetch_sources.sh first")
if str(VLAB) not in sys.path:
    sys.path.insert(0, str(VLAB))

import numpy as np          # noqa: E402
import scene                # noqa: E402  (PR 318's scene.py)
from scene import R, S, T, ease, mix, window   # noqa: E402,F401

assert scene.CLEAN, "VIZ3D_CLEAN must be set: these videos carry no text"
scene.OUT = OUT              # Scene writes out/clean/<name>.mp4 and <name>.json under this folder
if os.environ.get("LPBF_RECORD"):   # stage 2: record the scene for Blender (lpbfvid/record.py)
    from . import record as _record
    _record.install(scene, os.environ["LPBF_RECORD"])
FPS = scene.FPS
SIZE = scene.SIZE
BACKGROUND = "#eef1f4"       # PR 441's scene background


def new_scene(name: str, size=None) -> "scene.Scene":
    """A text-free Scene: empty title, no GIF, PR 441's pale background."""
    sc = scene.Scene(name, "", size=size or SIZE, gif=False)
    sc.pl.set_background(BACKGROUND)
    sc._bg = BACKGROUND
    sc.intro = 0.0
    return sc


def step(sc, seconds, update=None, hold=0.0, cam=None, fov=None, live=False):
    """Scene.step with no label and no caption."""
    sc.step("", "", seconds, update, hold=hold, cam_to=cam, view_angle_to=fov, live=live)


def both(*updates):
    """One update(u) out of several (None entries are skipped)."""
    ups = [f for f in updates if f is not None]

    def up(u):
        for f in ups:
            f(u)
    return up


def lerp(a, b, u):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u


def orbit(focal, dist, az, el):
    """A camera [eye, focal, up] at `dist` mm from `focal`; az 0 looks along +y (from the -y side), el up from level."""
    az, el = np.radians(az), np.radians(el)
    f = np.asarray(focal, float)
    eye = f + dist * np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])
    return [tuple(eye), tuple(f), (0, 0, 1)]


def poly(v, f):
    """pv.PolyData from an (n, 3) vertex array and an (m, 3) triangle array."""
    import pyvista as pv
    v = np.asarray(v, float)
    f = np.asarray(f, np.int64).reshape(-1, 3)
    faces = np.hstack([np.full((len(f), 1), 3, np.int64), f]).ravel()
    return pv.PolyData(v, faces)


def rgb(hexstr: str):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
