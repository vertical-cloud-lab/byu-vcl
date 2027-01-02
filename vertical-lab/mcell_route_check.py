"""Round 19 (#303, PR #318): the machining cell's MiR250 route against the lab's floor props, in plan.

Round 16 put the charge-cup cell south of the south row, its MiR250 in from the aisle down the row's west end and along
a corridor behind the row to its dock (machining.FLOOR: lane_x, corner, dock; notes/lab_r16.md), and left the route
neither animated nor audited. The safety batch then put props on that floor (the battery pail was moved off the cell's
dock for that reason: point_of_use_batch, "battery pail"). This sweeps the route in plan: the unit's 800 x 580 mm
footprint along each straight leg (its 290 mm half-width each side), a turn on the spot at the corner and at the dock
(the footprint's 493 mm half-diagonal), against every floor prop that starts below the unit's cabinet top
(lab_props.rects, below 780 mm), the machines' plan rectangles (out/tray_plan.json) and the target posts.

    python3 mcell_route_check.py      # -> out/collisions/mcell_route_props.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
HALF_W, HALF_DIAG = 290.0, math.hypot(400.0, 290.0)
BODY_H = 780.0


def main() -> dict:
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    import lab_props
    import machining as MA
    fl = json.loads((OUT / "tray_plan.json").read_text())["floor"]
    ay = fl["aisle_mm"][2]                                     # the aisle's south edge: where the unit turns in
    lx = MA.FLOOR["lane_x"]
    cx, cy = MA.FLOOR["corner"]
    dx, dy, _ = MA.FLOOR["dock"]
    route = [(lx, ay), (cx, cy), (dx, dy)]
    swept = unary_union([LineString(route).buffer(HALF_W, cap_style=2, join_style=2),
                         Point(route[0]).buffer(HALF_DIAG), Point(route[1]).buffer(HALF_DIAG),
                         Point(route[2]).buffer(HALF_DIAG)])
    obst = [(f"prop: {k}", r) for k, r in lab_props.rects(lambda x, y: True, below=BODY_H)]
    obst += [(f"machine: {k}", tuple(r)) for k, r in fl["machines"].items() if k != "machining"]
    for k, dk in fl["docks"].items():
        px, py = dk["target_post"]
        obst.append((f"target post: {k}", (px - 150.0, px + 150.0, py - 150.0, py + 150.0)))
    rows = []
    for k, (x0, x1, y0, y1) in obst:
        b = box(x0, y0, x1, y1)
        d = -math.sqrt(swept.intersection(b).area) if swept.intersects(b) else swept.distance(b)
        rows.append(dict(what=k, gap_mm=round(d), rect=[round(v) for v in (x0, x1, y0, y1)]))
    rows.sort(key=lambda r: r["gap_mm"])
    rep = dict(what="the machining cell's MiR250 route (machining.FLOOR), swept in plan: the unit's half-width along "
                    "each leg and a turn on the spot at each end and at the corner, against the floor props below its "
                    "cabinet top (lab_props.rects), the machines and the target posts; gap_mm < 0 is an overlap",
               route_mm=[[round(v) for v in p] for p in route], nearest=rows[:12],
               clear=all(r["gap_mm"] > 0 for r in rows if not r["what"].startswith("machine: charger")))
    (OUT / "collisions").mkdir(parents=True, exist_ok=True)
    (OUT / "collisions" / "mcell_route_props.json").write_text(json.dumps(rep, indent=1) + "\n")
    return rep


if __name__ == "__main__":
    r = main()
    print("route", r["route_mm"], "clear (chargers aside):", r["clear"])
    for x in r["nearest"]:
        print(f"  {x['gap_mm']:6d} mm  {x['what']}")
