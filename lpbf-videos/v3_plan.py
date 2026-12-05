"""Video 3's floor plan checks: where a MiR250 with its cameras and Class D unit can and cannot go in CB154.

Everything here is read from PR 441's exported scene (.cache/cb154.json) and PR 318's unit (props.mir250), not
typed in: obstacles() lists what stands on the floor, footprint() is the unit's plan outline, and audit() walks a
route and reports the closest it comes to anything.

    python v3_plan.py            # prints the obstacle list and the clearance of every leg in video3_robots.ROUTES

World frame: millimetres, z up, as lpbfvid.cb154 (PR 441 plan metres (x, y) -> (x, -y) * 1000).
"""
from __future__ import annotations

import base64
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
JSON = HERE / ".cache" / "cb154.json"
Z_MAX = 1850.0            # the unit's mast camera tops out at 1797 mm: anything wholly above this is not in its way
ROUND = ("chair", "trash", "stool", "extinguisher")     # props drawn as round things: checked as circles


def _in_doorway(meta, tag, q):
    """Is this 24-vertex box of 'enclosure:side:N'/panelEdge a frame post standing inside a strip-curtain opening?
    lpbfvid.cb154 leaves those two posts out of the scene (see KEEP_DOORWAY_POSTS there); this mirrors it."""
    import os
    if os.environ.get("LPBF_DOORWAY_POSTS", "") == "1" or not tag.startswith("enclosure:side:") or q[:, 2].min() > 100.0:
        return False
    s = meta["enclosure"]["sides"][int(tag.split(":")[2])]
    a, b = np.array(s["a"], float), np.array(s["b"], float)
    u = (b - a) / np.linalg.norm(b - a)
    c = q[:, :2].mean(0) / 1000.0
    along = float((np.array([c[0], -c[1]]) - a) @ u)
    return any(float(o["from"]) < along < float(o["to"]) for o in s.get("openings", []))


def _layout(out):
    """The shared set's layout (lpbfvid.stage.LAYOUT) applied to PR 441's obstacles. In "enclosure": the prep table,
    what stands on it and the small bin under it are turned round and moved out of the enclosure (stage.PREP_AT), the
    chair, the tall bin and the stool move aside (stage.AISLE_PROPS), and the printer's bench is added."""
    import os
    if os.environ.get("LPBF_LAYOUT", "enclosure") != "enclosure":
        return out
    c0, c1 = (2209.8, -2697.48), (2209.8, -3617.0 - 30.0 - 380.0)       # stage.PREP_C0, PREP_C1 (a 180 deg turn)
    moved = ("station:prep", "station:doser", "station:airgradient", "prop:4:")
    aisle = {"prop:5:chair": (850.0, -1820.0), "prop:6:trash": (350.0, -4200.0), "prop:7:stool": (900.0, -3800.0)}
    res = []
    for name, kind, data in out:
        if any(name.startswith(t) for t in moved):
            if kind == "box":
                x0, x1, y0, y1 = data
                data = (2 * c0[0] - x1 + c1[0] - c0[0], 2 * c0[0] - x0 + c1[0] - c0[0],
                        2 * c0[1] - y1 + c1[1] - c0[1], 2 * c0[1] - y0 + c1[1] - c0[1])
            else:
                data = (2 * c0[0] - data[0] + c1[0] - c0[0], 2 * c0[1] - data[1] + c1[1] - c0[1], data[2])
        elif name in aisle and kind == "circle":
            data = (aisle[name][0], aisle[name][1], data[2])
        res.append((name, kind, data))
    wall_y = -10.3 * 304.8                             # lpbfvid.stage.BENCH: 2.7 x 0.94 m, 30 mm off that wall
    res.append(("bench (the printer's)", "box", (250.0, 2950.0, wall_y + 30.0, wall_y + 30.0 + 940.0)))
    if os.environ.get("LPBF_DOSER", "inside") == "inside":     # lpbfvid.places: the charge station inside the enclosure
        from lpbfvid import places as PL
        dx, dy = PL.VACUUM_C1[0] - PL.VACUUM_C0[0], PL.VACUUM_C1[1] - PL.VACUUM_C0[1]
        out2 = []
        for name, kind, data in res:
            if name.startswith("station:vacuum"):
                data = (data[0] + dx, data[1] + dx, data[2] + dy, data[3] + dy)
            elif name.startswith("station:hx"):              # lpbfvid.stage.HX_AT: off the rePowder's door side
                hx, hy = PL.HX_MOVE
                data = (data[0] + hx, data[1] + hx, data[2] + hy, data[3] + hy)
            elif name.startswith("station:doser"):          # on the doser's table now: the table's box covers it
                continue
            elif name == "prop:5:chair":
                data = (PL.CHAIR_TO[0], PL.CHAIR_TO[1], data[2])
            out2.append((name, kind, data))
        res = out2
        for key, tb in (("doser table", PL.DOSER_TABLE), ("press table", PL.PRESS_TABLE)):
            res.append((key, "box", (tb["x0"], tb["x1"], tb["y0"], tb["y1"])))
        # DAL PR 189's camera units and displays on the rePowder (video 4 draws them: atom_cams), the front one 236 mm
        # proud of the chamber
        res.append(("rePowder camera units", "box", PL.CAM_UNITS_BOX))
    return res


def _world(m):
    v = np.frombuffer(base64.b64decode(m["v"]), dtype=np.float32).reshape(-1, 3).astype(float)
    return np.column_stack([v[:, 0], -v[:, 2], v[:, 1]]) * 1000.0


def obstacles(entrance_open=True):
    """[(name, kind, data)]: kind "box" -> (x0, x1, y0, y1), kind "circle" -> (cx, cy, r). Walls, the closet, the
    pillar, the enclosure's panels and frame posts (each on its own, so the doorways stay open), every station and
    prop that reaches below Z_MAX. Strip curtains are not obstacles. The entrance's leaf is taken as open (swung
    into the room on its hinge) unless entrance_open is False."""
    d = json.loads(JSON.read_text())
    out = []
    for m in d["meshes"]:
        tag, mat = m["tag"], m["mat"]
        if mat in ("cone", "strip", "roof", "floor") or tag.startswith("room:closetRoof"):
            continue
        p = _world(m)
        parts = tag.split(":")
        if parts[0] == "wall" and parts[2] == "curb":
            continue
        if parts[0] == "wall" and parts[2] == "door":
            if tag == "wall:2:door:1":                       # the entrance: the leaf, open or shut
                lo, hi = p.min(0), p.max(0)
                if entrance_open:
                    hx, hy = lo[0] - 30.0, hi[1]             # hinge: 30 mm left of the leaf, on the wall's inner face
                    out.append((tag + " (open)", "box", (hx, hx + (hi[1] - lo[1]), hy + (lo[0] - hx), hy + (hi[0] - hx))))
                else:
                    out.append((tag, "box", (lo[0], hi[0], lo[1], hi[1])))
            continue                                         # the other doors stay shut, inside their walls
        # a merged mesh of boxes (walls, panels, posts): one obstacle per 24-vertex box, so openings stay open
        if parts[0] in ("wall", "enclosure") or tag == "room":
            if mat == "wallTop":                             # a wall slab's top face: the slab's other faces cover it
                continue
            nv = 20 if (parts[0] == "wall" and mat == "wall") else 24    # a slab's five wall-coloured faces, or a whole box
            for k in range(len(p) // nv):
                q = p[k * nv:(k + 1) * nv]
                lo, hi = q.min(0), q.max(0)
                if lo[2] > Z_MAX or hi[2] < 15.0:
                    continue
                if mat == "panelEdge" and _in_doorway(d["meta"], tag, q):     # left out of the scene (lpbfvid.cb154)
                    continue
                out.append((f"{tag}/{mat}/{k}", "box", (lo[0], hi[0], lo[1], hi[1])))
            continue
        lo, hi = p.min(0), p.max(0)
        if lo[2] > Z_MAX or hi[2] < 15.0:
            continue
        name = f"{tag}/{mat}"
        if parts[0] == "prop" and parts[2] in ROUND:
            out.append((tag, "circle", ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1]) / 2)))
        else:
            out.append((name, "box", (lo[0], hi[0], lo[1], hi[1])))
    out = _layout(out)
    # one circle per round prop, one box per (tag, material) otherwise: merge duplicates of round props
    seen, uniq = {}, []
    for name, kind, data in out:
        if kind == "circle":
            if name in seen:
                a = seen[name]
                uniq[a] = (name, kind, (data[0], data[1], max(uniq[a][2][2], data[2])))
                continue
            seen[name] = len(uniq)
        uniq.append((name, kind, data))
    return uniq


def footprint(step=20.0):
    """The unit's plan outline as points in the MiR's frame (x along it, the arm's side +y): the body with its camera
    posts, and the Class D unit hanging off the -y side. Sizes from props.mir250() (402 mm to each end with the
    camera posts, 292 mm to the arm's side, the extinguisher's hose 498.5 mm to the back)."""
    rects = [(-402.0, 402.0, -292.0, 292.0), (-137.0, 169.0, -498.5, -292.0)]
    pts = []
    for x0, x1, y0, y1 in rects:
        xs = np.arange(x0, x1 + 1e-6, step)
        ys = np.arange(y0, y1 + 1e-6, step)
        pts += [(x, y0) for x in xs] + [(x, y1) for x in xs] + [(x0, y) for y in ys] + [(x1, y) for y in ys]
    return np.array(pts), rects


def _dist_box(p, b):
    dx = np.maximum(np.maximum(b[0] - p[:, 0], p[:, 0] - b[1]), 0.0)
    dy = np.maximum(np.maximum(b[2] - p[:, 1], p[:, 1] - b[3]), 0.0)
    return np.hypot(dx, dy)


def clearance(pose, obs, pts, rects):
    """(mm, name): the least distance from the unit at `pose` (x, y, heading deg) to any obstacle; 0 if it overlaps."""
    x, y, hd = pose
    c, s = math.cos(math.radians(hd)), math.sin(math.radians(hd))
    w = np.column_stack([x + pts[:, 0] * c - pts[:, 1] * s, y + pts[:, 0] * s + pts[:, 1] * c])
    best = (1e9, "")
    for name, kind, data in obs:
        if kind == "box":
            d = float(_dist_box(w, data).min())
            # an obstacle corner inside the unit's outline counts as an overlap
            cs = np.array([(data[0], data[2]), (data[0], data[3]), (data[1], data[2]), (data[1], data[3]),
                           ((data[0] + data[1]) / 2, (data[2] + data[3]) / 2)])
        else:
            d = float(max(0.0, (np.hypot(w[:, 0] - data[0], w[:, 1] - data[1]) - data[2]).min()))
            cs = np.array([(data[0], data[1])])
        lx = (cs[:, 0] - x) * c + (cs[:, 1] - y) * s
        ly = -(cs[:, 0] - x) * s + (cs[:, 1] - y) * c
        for x0, x1, y0, y1 in rects:
            if np.any((lx > x0) & (lx < x1) & (ly > y0) & (ly < y1)):
                d = 0.0
        if d < best[0]:
            best = (d, name)
    return best


def poses_along(start, pts, end_heading=None, reverse_first=False, ds=25.0, da=2.0):
    """The poses a pivot-drive-pivot route passes through (as lpbfvid.robots.MobileArm.route drives it)."""
    x, y, hd = start
    out = [(x, y, hd)]
    for i, (px, py) in enumerate(pts):
        dist = math.hypot(px - x, py - y)
        if dist < 1:
            continue
        want = math.degrees(math.atan2(py - y, px - x)) + (180.0 if reverse_first and i == 0 else 0.0)
        turn = (want - hd + 180.0) % 360.0 - 180.0
        for a in np.linspace(0, turn, max(2, int(abs(turn) / da) + 1))[1:]:
            out.append((x, y, hd + a))
        hd += turn
        for f in np.linspace(0, 1, max(2, int(dist / ds) + 1))[1:]:
            out.append((x + (px - x) * f, y + (py - y) * f, hd))
        x, y = px, py
    if end_heading is not None:
        turn = (end_heading - hd + 180.0) % 360.0 - 180.0
        for a in np.linspace(0, turn, max(2, int(abs(turn) / da) + 1))[1:]:
            out.append((x, y, hd + a))
        hd += turn
    return out


def audit(start, legs, obs=None, extra=()):
    """legs: [(pts, end_heading, reverse_first), ...] driven one after another from `start`. extra: more obstacles
    (e.g. the other unit, parked). -> (least clearance mm, obstacle name, pose there, end pose)."""
    obs = (obstacles() if obs is None else list(obs)) + list(extra)
    pts, rects = footprint()
    pose, worst = tuple(start), (1e9, "", None)
    for leg_pts, end_heading, reverse_first in legs:
        ps = poses_along(pose, leg_pts, end_heading, reverse_first)
        for p in ps:
            d, name = clearance(p, obs, pts, rects)
            if d < worst[0]:
                worst = (d, name, p)
        pose = ps[-1]
    return worst[0], worst[1], worst[2], pose


def unit_box(pose):
    """A parked unit as obstacles for the other one: its body and its Class D unit, as axis-aligned boxes (only for
    headings that are multiples of 90 degrees)."""
    x, y, hd = pose
    c, s = round(math.cos(math.radians(hd))), round(math.sin(math.radians(hd)))
    out = []
    for k, (x0, x1, y0, y1) in enumerate(footprint()[1]):
        cs = [(x + px * c - py * s, y + px * s + py * c) for px in (x0, x1) for py in (y0, y1)]
        xs, ys = [p[0] for p in cs], [p[1] for p in cs]
        out.append((f"other unit/{k}", "box", (min(xs), max(xs), min(ys), max(ys))))
    return out


if __name__ == "__main__":
    for name, kind, data in obstacles():
        print(f"{kind:6s} {name:44s} " + " ".join(f"{v:8.0f}" for v in data))
    import video3_robots as V
    V.print_audit()
