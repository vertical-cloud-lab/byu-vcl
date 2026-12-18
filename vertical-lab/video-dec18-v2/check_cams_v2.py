"""Two checks of program_v2.py's cameras, run inside the scene server (animatic.py serve) with ProgramV2 loaded:

    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<this folder>\"); import check_cams_v2 as C; C.run(A, \"<this folder>/checks_v2.json\")"}'

1. Clearance, every frame at 30 fps of every 3D shot: the camera's distance to the nearest visible surface among the
   actors whose bounding box (padded 300 mm) holds the camera, and whether it is inside a closed one
   (vtkImplicitPolyDataDistance's sign). A frame fails if the camera is inside a mesh or within 60 mm of one.
2. Visibility of the highlighted station, every 0.5 s of the shots about one: the station's pixels with the scene as
   it is, over its pixels with everything else hidden (flat-shaded masks, no lights).

Writes checks_v2.json: per shot, the worst clearance and the frames that fail, and the visible fractions.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

FPS = 30
PAD = 300.0
MIN_CLEAR = 60.0


def _world_mesh(sc, name, cache):
    import pyvista as pv
    a = sc.actors[name]
    g = sc.group_of[name]
    W = sc.world(g)
    data = a.GetMapper().GetInput()
    key = (W.tobytes(), id(data), data.GetMTime())
    hit = cache.get(name)
    if hit is not None and hit[0] == key:
        return hit[1]
    m = pv.wrap(data)
    if m.n_points == 0 or m.n_cells == 0:
        cache[name] = (key, None)
        return None
    m = m.transform(W, inplace=False) if not np.allclose(W, np.eye(4)) else m
    if hasattr(m, "extract_surface"):
        m = m.extract_surface()
    cache[name] = (key, m)
    return m


def clearance(A, P, shots, fps=FPS):
    import vtk
    sc = P.sc
    cache, implicit = {}, {}
    out = {}
    for shot in shots:
        t0, t1 = P.span(shot) if hasattr(P, "span") else _span(shot)
        frames = range(int(round(t0 * FPS)), int(round(t1 * FPS)), int(round(FPS / fps)))
        worst, fails = (1e18, None, None), []
        for n in frames:
            t = n / FPS
            P.at(t)
            pos = np.asarray(sc.cam[0], float)
            best = (1e18, None, False)
            for name, a in sc.actors.items():
                if not a.GetVisibility() or sc.alpha.get(name, 1.0) <= 0.02:
                    continue
                if name.endswith(("/dome", "/floor")) and name.startswith("v2_"):
                    continue                     # a close-up set's backdrop: the camera is inside it by design
                b = a.GetBounds()
                if b[0] > b[1]:
                    continue
                if not (b[0] - PAD <= pos[0] <= b[1] + PAD and b[2] - PAD <= pos[1] <= b[3] + PAD and
                        b[4] - PAD <= pos[2] <= b[5] + PAD):
                    continue
                m = _world_mesh(sc, name, cache)
                if m is None:
                    continue
                key = cache[name][0]
                imp = implicit.get(name)
                if imp is None or imp[0] != key:
                    f = vtk.vtkImplicitPolyDataDistance()
                    f.SetInput(m)
                    closed = m.n_open_edges == 0 if hasattr(m, "n_open_edges") else False
                    implicit[name] = imp = (key, f, closed)
                d = imp[1].EvaluateFunction(*pos)
                inside = imp[2] and d < -1.0
                if abs(d) < best[0] or inside:
                    best = (abs(d), name, inside or best[2] and False)
                    if inside:
                        break
            if best[0] < worst[0]:
                worst = (best[0], best[1], round(t, 3))
            if best[2] or best[0] < MIN_CLEAR:
                fails.append(dict(t=round(t, 3), actor=best[1], dist_mm=round(best[0], 1), inside=bool(best[2])))
        out[shot] = dict(frames=len(frames), min_clear_mm=round(worst[0], 1), nearest=worst[1], at_s=worst[2],
                         fails=fails[:40], n_fail=len(fails))
    return out


def _span(shot):
    import program_v2 as P2
    return P2.SPAN[shot]


def visible_fraction(A, P, shots, step=0.5):
    """station pixels as seen / station pixels alone, flat masks (white station, black rest)."""
    sc = P.sc
    import program_v2 as P2
    out = {}
    for shot in shots:
        t0, t1 = P2.SPAN[shot]
        rows = []
        for t in np.arange(t0 + 0.1, t1 - 0.05, step):
            P.at(float(t))
            groups = P2.stations_for(float(t))
            names = [n for n, g in sc.group_of.items() if any(g == x or g.startswith(x + "/") for x in groups)
                     and sc.actors[n].GetVisibility()]
            if not names:
                continue
            props = {}
            for n, a in sc.actors.items():
                p = a.GetProperty()
                props[n] = (p.GetColor(), p.GetAmbient(), p.GetDiffuse(), p.GetSpecular(), p.GetLighting())
                p.SetLighting(False)
                p.SetColor((1.0, 1.0, 1.0) if n in names else (0.0, 0.0, 0.0))
            sc.pl.set_background("black")
            sc._set_camera()
            sc.pl.render()
            seen = np.asarray(sc.pl.screenshot(return_img=True))[..., :3].mean(axis=2) > 127
            vis = {n: a.GetVisibility() for n, a in sc.actors.items()}
            for n, a in sc.actors.items():
                if n not in names:
                    a.SetVisibility(False)
            sc.pl.render()
            alone = np.asarray(sc.pl.screenshot(return_img=True))[..., :3].mean(axis=2) > 127
            for n, a in sc.actors.items():
                a.SetVisibility(vis[n])
                c, am, di, sp, li = props[n]
                p = a.GetProperty()
                p.SetColor(c)
                p.SetAmbient(am)
                p.SetDiffuse(di)
                p.SetSpecular(sp)
                p.SetLighting(li)
            sc.pl.set_background("white")
            frac = float(seen.sum()) / max(1.0, float(alone.sum()))
            rows.append(dict(t=round(float(t), 2), visible_fraction=round(frac, 3),
                             screen_share=round(float(alone.mean()), 4)))
        out[shot] = dict(stations=P2.stations_for(t0 + 0.1), samples=rows,
                         min_visible=min((r["visible_fraction"] for r in rows), default=None),
                         median_visible=float(np.median([r["visible_fraction"] for r in rows])) if rows else None)
    return out


def run(A, out_path, clear_shots=("L1", "L2", "L3", "L4", "L5", "L6", "Y1", "Y2", "Y3", "C1", "C2"),
        vis_shots=("L1", "L2", "L4"), fps=FPS):
    P = A.program
    tt = time.time()
    res = dict(about=__doc__.strip().splitlines()[0], min_clear_mm=MIN_CLEAR, pad_mm=PAD)
    res["clearance"] = clearance(A, P, clear_shots, fps=fps)
    res["visibility"] = visible_fraction(A, P, vis_shots)
    res["seconds"] = round(time.time() - tt, 1)
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n")
    return res
