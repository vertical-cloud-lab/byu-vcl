"""Checks of program_v3.py's new shots, run inside the scene server (animatic.py serve) with ProgramV3 loaded:

    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<this folder>\"); import check_cams_v3 as C; print(C.run(A, \"<this folder>/checks_v3.json\"))"}' 3600

1. Camera clearance, every frame of H1b, L3 and L6a (check_cams_v2's test): the camera's distance to the nearest
   visible surface among the actors whose bounding box (padded 300 mm) holds the camera, and whether it is inside a
   closed one. A frame fails if the camera is inside a mesh or within 60 mm of one. The sets' domes and floors are
   skipped: the camera is inside them by design.
2. The arm in L6a, every frame: the least distance from the UR10e, its gripper and fingers (and the bar once it is
   held) to everything else on the set that it must not touch: the plate and its parts, the other two bars, the comb
   and its ejector, the wire head and guides, the angle plate, the clamps and the table. The fingers touching the
   picked bar while they hold it is the grasp, not a collision. A frame fails under 2 mm. Two contacts are by design
   and are not counted: the arm's base link on its mounting plate (bolted; it never moves), and the held bar against
   its own plate face, comb slot and ejector pin, which it slides out of and off (a cut part sits in its kerf). The
   held bar's signed distance to those is reported on its own and fails only if the bar goes into one (below
   -0.05 mm).

Writes checks_v3.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "video-dec18-v2"))
import check_cams_v2 as C2  # noqa: E402

FPS = 30
MIN_ARM = 2.0
KERF_TARGETS = ("v3edm/plate", "v3edm/catch comb", "v3edm/comb wall")    # and the picked bar's own pin


def _skip(name):
    return name.endswith(("/dome", "/floor")) and name.startswith(("v2_", "v3_"))


def clearance(P, shots):
    """check_cams_v2.clearance with v3's spans and v3's domes skipped as well as v2's."""
    import vtk
    import timemap_v3 as TM
    sc = P.sc
    cache, implicit, out = {}, {}, {}
    for shot in shots:
        t0, t1 = TM.SPAN3[shot]
        frames = range(int(round(t0 * FPS)), int(round(t1 * FPS)))
        worst, fails = (1e18, None, None), []
        for n in frames:
            t = n / FPS
            P.at(t)
            pos = np.asarray(sc.cam[0], float)
            best = (1e18, None, False)
            for name, a in sc.actors.items():
                if not a.GetVisibility() or sc.alpha.get(name, 1.0) <= 0.02 or _skip(name):
                    continue
                b = a.GetBounds()
                if b[0] > b[1]:
                    continue
                if not (b[0] - C2.PAD <= pos[0] <= b[1] + C2.PAD and b[2] - C2.PAD <= pos[1] <= b[3] + C2.PAD and
                        b[4] - C2.PAD <= pos[2] <= b[5] + C2.PAD):
                    continue
                m = C2._world_mesh(sc, name, cache)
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
                    best = (abs(d), name, inside)
                    if inside:
                        break
            if best[0] < worst[0]:
                worst = (best[0], best[1], round(t, 3))
            if best[2] or best[0] < C2.MIN_CLEAR:
                fails.append(dict(t=round(t, 3), actor=best[1], dist_mm=round(best[0], 1), inside=bool(best[2])))
        out[shot] = dict(frames=len(frames), min_clear_mm=round(float(worst[0]), 1), nearest=worst[1], at_s=worst[2],
                         fails=fails[:40], n_fail=len(fails))
    return out


def _points(sc, name, n_max=600):
    from vtk.util.numpy_support import vtk_to_numpy
    poly = sc.actors[name].GetMapper().GetInput()
    if poly.GetNumberOfPoints() == 0:
        return np.zeros((0, 3))
    P = vtk_to_numpy(poly.GetPoints().GetData()).astype(float)
    if len(P) > n_max:
        P = P[np.linspace(0, len(P) - 1, n_max).astype(int)]
    return P


def arm_clearance(P):
    """The arm (and the held bar) against the set, every frame of L6a."""
    import vtk
    import timemap_v3 as TM
    from vtk.util.numpy_support import vtk_to_numpy  # noqa: F401
    sc = P.sc
    t0, t1 = TM.SPAN3["L6a"]
    picked = P.bar_x[P.pick_k][3]                      # the picked bar's group
    # the base link is bolted to its mounting plate on the cabinet and never moves: not a mover
    mover = [n for n in P.names3["edm"] if n.startswith("v3edm_ur") and not n.startswith("v3edm_ur/base")]
    bars = {g for _, _, _, g in P.bar_x}
    still = [n for n in P.names3["edm"] if not n.startswith("v3edm_ur") and not n.startswith(("v3_edm/", "v3edm_mir"))
             and n not in ("v3edm/sparks",) and sc.group_of[n] != picked]
    pts = {n: _points(sc, n) for n in mover + [n for n in P.names3["edm"] if sc.group_of[n] == picked]}
    held_names = [n for n in P.names3["edm"] if sc.group_of[n] == picked]
    imp_cache = {}

    def implicit(name):
        m = C2._world_mesh(sc, name, {})
        if m is None:
            return None
        W = sc.world(sc.group_of[name])
        key = W.tobytes()
        hit = imp_cache.get(name)
        if hit is not None and hit[0] == key:
            return hit[1]
        f = vtk.vtkImplicitPolyDataDistance()
        f.SetInput(m)
        imp_cache[name] = (key, f)
        return f

    rows, worst = [], (1e18, None, None, None)
    kerf = (1e18, None, None, None)
    n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for n in range(n0, n1):
        t = n / FPS
        P.at(t)
        tl = t - t0
        held = P.edm_state(tl)[1][P.pick_k][3]
        movers = mover + (held_names if held else [])
        targets = [x for x in still if sc.actors[x].GetVisibility() and sc.alpha.get(x, 1.0) > 0.02]
        if not held:
            targets += [x for x in held_names]          # the picked bar, before the fingers close on it
        best = (1e18, None, None)
        # bounding-box prefilter, then the implicit distance of every mover point
        for m in movers:
            if not sc.actors[m].GetVisibility() or sc.alpha.get(m, 1.0) <= 0.02 or not len(pts[m]):
                continue
            W = sc.world(sc.group_of[m])
            Q = pts[m] @ W[:3, :3].T + W[:3, 3]
            lo, hi = Q.min(0) - 40.0, Q.max(0) + 40.0
            for x in targets:
                if x in held_names and m.startswith("v3edm_ur") and ("_sf_" in m or "finger" in m or "pad" in m) \
                        and tl >= P.CLOSE[0] - 0.05:
                    continue                             # the fingers on the bar they are closing on: the grasp
                b = sc.actors[x].GetBounds()
                if b[0] > hi[0] or b[1] < lo[0] or b[2] > hi[1] or b[3] < lo[1] or b[4] > hi[2] or b[5] < lo[2]:
                    continue
                f = implicit(x)
                if f is None:
                    continue
                if m in held_names and (x in KERF_TARGETS or x == f"v3edm/pin{P.pick_k}"):
                    # the held bar leaving its own kerf along the plate's face and its own slot in the comb: these
                    # touch by design (a cut part sits in its kerf), so only a penetration fails, and the gap is
                    # reported on its own
                    sd = min(f.EvaluateFunction(*q) for q in Q)
                    if sd < kerf[0]:
                        kerf = (sd, m, x, round(t, 3))
                    continue
                d = min(abs(f.EvaluateFunction(*q)) for q in Q)
                if d < best[0]:
                    best = (d, m, x)
        rows.append(dict(t=round(t, 3), min_mm=round(float(best[0]), 1) if best[1] else None, mover=best[1],
                         target=best[2], held=bool(held)))
        if best[1] and best[0] < worst[0]:
            worst = (best[0], best[1], best[2], round(t, 3))
    fails = [r for r in rows if r["min_mm"] is not None and r["min_mm"] < MIN_ARM]
    return dict(frames=len(rows), min_mm=round(float(worst[0]), 1), mover=worst[1], target=worst[2], at_s=worst[3],
                n_fail=len(fails), fails=fails[:40],
                held_bar_vs_kerf=dict(about="the held bar against its own plate face, comb slot and ejector pin: signed mm, "
                                            "negative = inside; fails below -0.05",
                                      min_signed_mm=round(float(kerf[0]), 2) if kerf[1] else None, mover=kerf[1],
                                      target=kerf[2], at_s=kerf[3], fail=bool(kerf[1]) and kerf[0] < -0.05),
                min_by_frame=[[r["t"], r["min_mm"]] for r in rows])


def run(A, out_path, shots=("H1b", "L3", "L6a")):
    P = A.program
    tt = time.time()
    res = dict(about=__doc__.strip().splitlines()[0], min_clear_mm=C2.MIN_CLEAR, pad_mm=C2.PAD, min_arm_mm=MIN_ARM)
    res["clearance"] = clearance(P, shots)
    res["arm"] = arm_clearance(P)
    res["seconds"] = round(time.time() - tt, 1)
    Path(out_path).write_text(json.dumps(res, indent=1) + "\n")
    return {k: (v if k != "arm" else {kk: vv for kk, vv in v.items() if kk != "min_by_frame"})
            for k, v in res.items()}
