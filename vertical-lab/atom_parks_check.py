"""Round 19 (#303, PR #318): the turnaround's MiR250 parks against the lab's floor props, in plan.

Round 19 puts the lab's floor props round the rePowder into the turnaround's scene (atom_base.LAB_PROPS_BOX). Each clip's
own audit checked every frame for contact (collide.py: the MiR250s and their arms as movers, the props static) and
found none. This gives the clearance that leaves: every place a clip parks a unit or drives it to (atom_base.PARK and
the clips' own spots, read from their source), its MiR250's 800 x 580 mm footprint against each prop's plan box
(lab_props.rects: the posts, boards, cabinets and stands, not what lies on the floor) and the powder point's own
rectangle (powder_point.RECT). Plan only: the arm and the cabinet top are the audits'.

    python3 atom_parks_check.py      # -> out/collisions/atom_parks_props.json and a markdown table
"""
from __future__ import annotations

import ast
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
RP = (-3775.0, -1700.0)                  # animate.REPOWDER_AT: the rePowder model's origin in the world
MIR_L, MIR_W = 800.0, 580.0              # props.MIR
BODY_H = 780.0                           # props.MIR["H"] + props.CAB_H: the unit and its cabinet; the arm is the audits'


def _const(path: str, name: str):
    """A module-level tuple constant read from a clip's source (several clips build their scene on import)."""
    src = (HERE / path).read_text()
    m = re.search(rf"^{name}\s*=\s*(\([^)]*\))", src, re.M)
    if not m:
        return None
    try:
        return tuple(float(v) for v in ast.literal_eval(m.group(1)))
    except (ValueError, SyntaxError):
        return None


def parks() -> list[tuple[str, tuple]]:
    import atom_base as AB
    # round 20: atom_base.PARK["left"] (-760, -40, 90), which no clip used, is deleted (round 19 had it 10 mm from the
    # rePowder's B570 sign at 1.9 m)
    used = {"front": "every clip's start", "front_left": "every clip's start", "right": "vacuum, plate"}
    out = [(f"atom_base.PARK['{k}'] ({used.get(k, '')})", v) for k, v in AB.PARK.items()]
    import repowder.model as M
    cx = float(M.CHUTE_X)
    for path, names in (("atom_bn.py", ("BENCH_SPOT", "HOOD_SPOT")), ("atom_container.py", ("A_LEFT", "B_FRONT")),
                        ("atom_crucible.py", ("MIR2_AT",)), ("atom_latch.py", ("A_AT", "B_AT")),
                        ("atom_vacuum.py", ("MIR_PARK", "MIR_START"))):
        for n in names:
            v = _const(path, n)
            if v is not None:
                out.append((f"{path[:-3]}.{n}", v))
    out += [("atom_container.A_FRONT", (cx - 320.0, -950.0, 0.0)),
            ("atom_cameras (MiR250 2, parked)", (1150.0, -950.0, 90.0)),
            ("atom_cameras (MiR250 1's swing spot)", (100.0, -620.0, 0.0)),
            ("atom_cameras (MiR250 1, after)", (250.0, -1250.0, 0.0)),
            ("atom_plate (MiR250 2)", (-600.0, -1250.0, 0.0)), ("atom_plate (MiR250 2, in)", (-600.0, -720.0, 0.0))]
    return out


def footprint(x: float, y: float, yaw: float):
    """The MiR250's turned 800 x 580 mm rectangle in the world (a shapely polygon), from a model-frame park."""
    from shapely.geometry import Polygon
    wx, wy = x + RP[0], y + RP[1]
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(wx + c * u - s * v, wy + s * u + c * v) for u, v in ((-MIR_L / 2, -MIR_W / 2), (MIR_L / 2, -MIR_W / 2),
                                                                 (MIR_L / 2, MIR_W / 2), (-MIR_L / 2, MIR_W / 2))]
    return Polygon(pts)


def gap(fp, b: tuple) -> float:
    """The plan gap from the footprint to a prop's box, mm (negative: how deep they overlap)."""
    from shapely.geometry import box
    r = box(b[0], b[2], b[1], b[3])
    if fp.intersects(r):
        return -math.sqrt(fp.intersection(r).area)
    return fp.distance(r)


def main() -> list[dict]:
    import atom_base as AB
    import lab_props
    import powder_point as PP
    box = lab_props.box(*AB.LAB_PROPS_BOX)
    pp = ("the powder point (not in the vacuum clip)", tuple(PP.RECT))
    props = lab_props.rects(box) + [pp]                                  # at any height
    low = lab_props.rects(box, below=BODY_H) + [pp]                       # what starts below the unit's cabinet top
    rows = []
    for name, (x, y, yaw) in parks():
        fp = footprint(x, y, yaw)
        near = sorted(((gap(fp, r), k) for k, r in props))
        near_low = sorted(((gap(fp, r), k) for k, r in low))
        rows.append(dict(park=name, model_xy_yaw=[x, y, yaw], world_box=[round(v) for v in fp.bounds],
                         nearest=near[0][1], gap_mm=round(near[0][0]), next=near[1][1], next_gap_mm=round(near[1][0]),
                         nearest_below_cabinet=near_low[0][1], gap_below_cabinet_mm=round(near_low[0][0])))
    rows.sort(key=lambda r: r["gap_mm"])
    (OUT / "collisions").mkdir(parents=True, exist_ok=True)
    (OUT / "collisions" / "atom_parks_props.json").write_text(json.dumps(dict(
        what="the turnaround's MiR250 parks (model frame, footprint 800 x 580 mm) against the lab's floor props round "
             "the rePowder, in plan; gap_mm < 0 would be an overlap", rows=rows), indent=1) + "\n")
    return rows


if __name__ == "__main__":
    print("| Park | Nearest prop, any height | Gap | Nearest below the cabinet's top (0.78 m) | Gap |")
    print("| --- | --- | --- | --- | --- |")
    for r in main():
        print(f"| `{r['park']}` | {r['nearest']} | {r['gap_mm']} mm | {r['nearest_below_cabinet']} | "
              f"{r['gap_below_cabinet_mm']} mm |")
