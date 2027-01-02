"""Check the rePowder model against the readings in dims.json, before and after PR 318's refinement (2026-12-31).

Each row measures the built model (its CadQuery parts, not the constants) where a reading says something, in Mark A's
frame (the floor under the cone's axis), and compares the two. ``--before <rev>`` measures the model.py of that git
revision the same way, where it has the part.

    python3 repowder/check_dims.py                    # the model now
    python3 repowder/check_dims.py --before 0f56c89   # and the model before the refinement, side by side
        -> out/repowder_model/check_dims.md, check_dims.json
"""
from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "repowder_model"


def load_model(rev: str | None = None):
    """model.py now, or at a git revision (in a temporary directory, with that revision's dims.json if it had one)."""
    if rev is None:
        path = HERE / "model.py"
    else:
        tmp = Path(tempfile.mkdtemp(prefix=f"repowder_{rev}_"))
        for f in ("model.py", "dims.json"):
            r = subprocess.run(["git", "show", f"{rev}:vertical-lab/repowder/{f}"], cwd=HERE, capture_output=True)
            if r.returncode == 0:
                (tmp / f).write_bytes(r.stdout)
        path = tmp / "model.py"
    name = f"repowder_model_{rev or 'now'}"
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def bbox(shape, slab=None):
    """(xmin, xmax, ymin, ymax, zmin, zmax) of a shape, or of its part inside slab = (axis, lo, hi)."""
    import cadquery as cq
    if slab is not None:
        ax, lo, hi = slab
        b = [-5000.0, 5000.0] * 3
        i = "xyz".index(ax)
        b[2 * i], b[2 * i + 1] = lo, hi
        cut = cq.Solid.makeBox(b[1] - b[0], b[3] - b[2], b[5] - b[4], pnt=cq.Vector(b[0], b[2], b[4]))
        shape = shape.intersect(cut)
    bb = shape.BoundingBox()
    return bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax


def measure(M) -> dict:
    """{key: (value, how)} for every reading the model can be held to; value None if the model has no such part."""
    P = {p.name: p for p in M.parts()}
    ax0 = 288.0 if not hasattr(M, "MARK_A") else float(M.MARK_A[0])
    out = {}

    def put(key, value, how):
        out[key] = (None if value is None else round(float(value), 2), how)

    # the outlet: the KF face (now) or the videos' joint (before)
    if hasattr(M, "KF_FACE"):
        put("cone.kf_face_z", bbox(P["chute"].shape)[4], "the cone's lowest face")
        b = bbox(P["chute"].shape, ("z", M.KF_FACE + 0.5, M.KF_FACE + 2.0))
        put("cone.flange_od", b[1] - b[0], "the cone's flange across x, 1 mm above its face")
        zp = M.KF_FACE + M.dim("cone.side_port_under") + M.dim("cone.side_port_od") / 2
        b = bbox(P["chute"].shape, ("z", zp - 1.0, zp + 1.0))
        put("cone.side_port_reach", b[1] - ax0, "the side port's end from the axis")
        put("cone.side_port_deg", math.degrees(math.atan2((b[2] + b[3]) / 2, b[1] - ax0)), "its direction")
    else:
        put("cone.kf_face_z", (M.CLAMP_Z[0] + M.CLAMP_Z[1]) / 2, "no KF cone: the videos' clamped joint")
        put("cone.flange_od", None, "no KF flange")
        put("cone.side_port_reach", None, "no side port")
        put("cone.side_port_deg", None, "no side port")
    ch = bbox(P["chamber"].shape)
    put("chamber.underside_z", ch[4], "the chamber's lowest face")
    put("chamber.front_y", ch[2], "the chamber's front face")
    put("chamber.depth", ch[3] - ch[2], "front to back")
    put("chamber.round_tip_x", ch[1] - ax0, "the chamber's rightmost point (the rounded end's tip)")
    grips = [n for n in P if n.startswith("cone_latch") and n.endswith("_grip")]
    put("handles.drop", (ch[4] - min(bbox(P[n].shape)[4] for n in grips)) if grips else None,
        "the underside to the grips' bottom" if grips else "no handles")
    cab = bbox(P["cabinet"].shape)
    put("cabinet.front_y", cab[2], "the cabinet's front")
    put("cabinet.underside_z", cab[4], "the cabinet's underside")
    put("cabinet.top_z", cab[5], "the cabinet's top")
    import cadquery as cq
    mid = bbox(P["base_frame"].shape, ("y", 200.0, 300.0))
    rails = P["base_frame"].shape.intersect(cq.Solid.makeBox(4000, 100, 2000, pnt=cq.Vector(-2000, 200, -500)))
    xs = sorted([s.BoundingBox().xmin, s.BoundingBox().xmax] for s in rails.Solids())
    put("rails.inside_left_x", xs[0][1] - ax0, "the left rail's inside face")
    put("rails.inside_right_x", xs[-1][0] - ax0, "the right rail's inside face")
    fr = bbox(P["base_frame"].shape)
    put("rails.top_z", fr[5], "the rails' top")
    put("rails.bottom_z", fr[4], "the rails' bottom")
    put("rails.front_y", fr[2], "the rails' front ends")
    feet = [s.BoundingBox() for s in P["feet"].shape.Solids()]
    front = [b for b in feet if b.ymin < min(f.ymin for f in feet) + 1.0]
    front.sort(key=lambda b: b.xmin)
    put("feet.lane", front[-1].xmin - front[0].xmax, "the front feet, inside to inside")
    if "cone_couplings" in P:
        zc0, zc1 = M.COUPLING_Z
        b = bbox(P["cone_couplings"].shape, ("z", zc0 + 1.0, zc1 - 1.0))
        put("couplings.edge_r", b[0] - ax0, "the coupling body's closest edge from the axis")
        put("couplings.body_d", b[1] - b[0], "its width")
        put("couplings.bottom_below_face", M.KF_FACE - zc0, "the KF face to the coupling body's bottom")
        b = bbox(P["cone_hoses"].shape, ("z", 100.0, 200.0))
        put("couplings.loop_far_r", b[1] - M.dim("couplings.hose_d") / 2 - ax0, "the hose loop's far leg, center line")
        put("couplings.loop_far_near_r", b[1] - M.dim("couplings.hose_d") - ax0, "the far leg's near side")
        put("couplings.hose_low_z", bbox(P["cone_hoses"].shape)[4], "the hoses' lowest point (they reach the floor)")
    else:
        for k in ("couplings.edge_r", "couplings.body_d", "couplings.bottom_below_face", "couplings.loop_far_r",
                  "couplings.loop_far_near_r", "couplings.hose_low_z"):
            put(k, None, "no couplings or hoses")
    import pyvista as pv
    routes = M.pipe_routes()
    if "tower_cable" in routes:
        sp = pv.Spline(np.array(routes["tower_cable"]["pts"], float), 120)
        put("tower.cable_low_z", sp.points[:, 2].min(), "the tower cable's lowest point (as the scenes draw it)")
    else:
        put("tower.cable_low_z", None, "no cable (the air line to the cover sags to "
            f"{min(p[2] for p in routes['air']['pts']):.0f})")
    kn = P["hood_knob"].shape
    k = (-180.0 + ax0, -50.0, 1405.0)
    d = kn.distance(cq.Vertex.makeVertex(*k)) if hasattr(kn, "distance") else None
    put("lid.knob_gap", d, "the reading's point to the drawn knob's surface")
    c = M.knob_centre()
    put("lid.knob_ball_dz", c[2] - 1405.0, "the drawn knob ball's center above the reading")
    hx, hy = M.DOOR_HINGE
    dv = np.array([[v.X, v.Y] for v in P["door"].shape.Vertices()])
    put("door.swing_r", np.hypot(dv[:, 0] - hx, dv[:, 1] - hy).max(), "the door's farthest point from its hinge, in plan")
    machine = [p for n, p in P.items() if p.group not in ("utilities",) and n != "floor"]
    put("machine.height", max(bbox(p.shape)[5] for p in machine), "the machine's top (the cabinet's)")
    # the touchscreen: its height, and its arm's wall plate on the cabinet's front (Dec 30)
    if "hmi" in P:
        b = bbox(P["hmi"].shape)
        put("touchscreen.screen_h", b[5] - b[4], "the screen's height (untilted)")
    px = getattr(M, "HMI_PLATE_X", None)
    plate = None if px is None else P["hmi_arm"].shape.intersect(
        cq.Solid.makeBox(80, 7, 3000, pnt=cq.Vector(px - 40, cab[2] - 7.5, 0)))
    if plate is not None and plate.Solids():
        put("touchscreen.plate_top_z", plate.BoundingBox().zmax, "the arm's wall plate on the cabinet's front: its top")
    else:
        put("touchscreen.plate_top_z", None, "no wall plate on the cabinet's front (the arm came off its right side)")
    # Audrey's stay-out zone (Dec 30)
    zp = {p.name: p for p in M.zone_parts()} if hasattr(M, "zone_parts") else {}
    b = bbox(zp["zone_stay_out"].shape) if "zone_stay_out" in zp else [None] * 6
    for k, v in zip(("x0", "x1", "y0", "y1", "z0", "z1"), b):
        put(f"zones.stay_out_{k}", None if v is None else v - (ax0 if k[0] == "x" else 0.0),
            f"the stay-out zone's {k}" if v is not None else "no stay-out zone")
    return out


READING = {                      # key: (reading in Mark A's frame, what it is) -- from dims.json where it is one value
    "cone.kf_face_z": "cone.kf_face_z", "cone.flange_od": "cone.flange_od", "cone.side_port_reach": "cone.side_port_reach",
    "cone.side_port_deg": "cone.side_port_deg", "chamber.underside_z": "chamber.underside_z",
    "chamber.front_y": "chamber.front_y", "chamber.depth": "chamber.depth", "handles.drop": "handles.drop",
    "cabinet.front_y": "cabinet.front_y", "cabinet.underside_z": "cabinet.underside_z",
    "cabinet.top_z": "cabinet.top_z", "rails.inside_left_x": ("rails.inside_x", 0),
    "rails.inside_right_x": ("rails.inside_x", 1), "rails.top_z": ("rails.z", 1), "rails.bottom_z": ("rails.z", 0),
    "rails.front_y": "rails.front_y", "feet.lane": "feet.lane", "couplings.edge_r": "couplings.edge_r",
    "couplings.body_d": "couplings.body_d", "couplings.bottom_below_face": "couplings.bottom_below_face",
    "couplings.loop_far_r": "couplings.loop_far_r", "couplings.loop_far_near_r": "couplings.loop_far_near_r",
    "couplings.hose_low_z": None, "chamber.round_tip_x": "chamber.round_tip_x",
    "touchscreen.plate_top_z": "touchscreen.plate_top_z", "touchscreen.screen_h": ("touchscreen.screen", 1),
    "zones.stay_out_x0": ("zones.stay_out_x", 0), "zones.stay_out_x1": ("zones.stay_out_x", 1),
    "zones.stay_out_y0": ("zones.stay_out_y", 0), "zones.stay_out_y1": ("zones.stay_out_y", 1),
    "zones.stay_out_z0": ("zones.stay_out_z", 0), "zones.stay_out_z1": ("zones.stay_out_z", 1),
    "tower.cable_low_z": "tower.cable_low_z", "lid.knob_gap": None, "lid.knob_ball_dz": None,
    "door.swing_r": "door.swing_r", "machine.height": "machine.height",
}


def reading(dims: dict, ref):
    if ref is None:
        return None
    if isinstance(ref, tuple):
        return float(dims[ref[0]]["value"][ref[1]])
    return float(dims[ref]["value"])


def main(argv):
    before_rev = argv[argv.index("--before") + 1] if "--before" in argv else None
    dims = json.loads((HERE / "dims.json").read_text())["dims"]
    now = measure(load_model())
    old = measure(load_model(before_rev)) if before_rev else {}
    rows = []
    for key, ref in READING.items():
        r = reading(dims, ref)
        st = dims[ref if isinstance(ref, str) else ref[0]]["status"] if ref else "-"
        op = bool(dims[ref if isinstance(ref, str) else ref[0]].get("open")) if ref else False
        v, how = now[key]
        b = old.get(key, (None, ""))[0] if old else None
        rows.append(dict(key=key, reading=r, status=st, open=op, before=b, now=v, how=how,
                         d_before=None if (b is None or r is None) else round(b - r, 2),
                         d_now=None if (v is None or r is None) else round(v - r, 2)))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "check_dims.json").write_text(json.dumps(dict(before=before_rev, rows=rows), indent=1))
    f = lambda x: "-" if x is None else f"{x:g}"   # noqa: E731
    lines = ["| Reading | Value (Mark A frame) | Status | Before" + (f" (`{before_rev}`)" if before_rev else "") +
             " | Difference | Now | Difference | Measured on the model as |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| `{r['key']}` | {f(r['reading'])}{' (open)' if r['open'] else ''} | {r['status']} | "
                     f"{f(r['before'])} | {f(r['d_before'])} | {f(r['now'])} | {f(r['d_now'])} | {r['how']} |")
    (OUT / "check_dims.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    tol = {"lid.knob_gap": None, "lid.knob_ball_dz": None, "door.swing_r": None, "couplings.hose_low_z": None,
           "feet.lane": 6.0, "machine.height": 5.0}
    bad = [r["key"] for r in rows if r["d_now"] is not None and tol.get(r["key"], 0.5) is not None
           and abs(r["d_now"]) > tol.get(r["key"], 0.5)]
    print("\nmeasured readings off by more than their tolerance:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
