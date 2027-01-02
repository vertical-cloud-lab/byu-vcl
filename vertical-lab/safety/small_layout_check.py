"""Round 19 (#303, PR #318): the 3,000 ft² layout's west wall and its walks to the exits, checked.

PR #489 (the small high-bay layouts, its comment of 2026-12-01) put PR #318's floor into the 3,000 ft² building that
`facility/small_footprint.py` draws (74 x 41 ft; Shuttle 1's centre at x 35.0, y 29.8 ft; a 14 ft grade-level door in
the west wall from y 16.0 to 30.0 ft) and found two clashes on that wall in `placements/`:

- the SDS station (chemical-hygiene-plan.tsv, 3,000 ft²: x 1.0, y 33.0 ft) inside the gas bank's run, which stands
  along the same wall from y 29.3 to 35.7 ft (gas-cylinders.tsv: scene y -160 to 1,800 mm);
- exit W's leaf (egress-and-emergency-info.tsv: scene y -4,757 to -3,843 mm, 14.2 to 17.2 ft here) over the grade-level
  door's south end (16.0 ft).

This check found a third on the same wall: the gas bank's first cylinder (centre y -160, so 115 mm round it) stands in
the grade-level door's opening, whose north jamb is at y 61 (30.0 ft). In #318's own scene there is no such door (its
west wall is rack W's, x -12,900), so the bank stays where setup_lab draws it; in this layout it moves 490 mm north.

Round 19 moves exit W south in this layout, its leaf 1 ft clear of the grade-level door's south jamb, with the devices
round it (pull station, phone, horn/strobe, map) moved the same 668 mm, the SDS station onto the same wall past them,
and the gas bank's eight positions 490 mm north, its south cylinder 154 mm clear of the door's north jamb.
This script checks the wall (no item in a door's opening or in the gas bank's run, none overlapping another, the
leaf's gap to the grade-level door) and walks every floor cell of the building to the nearer exit (W, and E at the
aisle's east end), with exit W where it was and where it is now.

    python3 safety/small_layout_check.py      # -> safety/out/small_3k_check.json

Frames: #318's scene (mm, origin Shuttle 1's centre, +x east, +y north), and the building's feet (origin its
south-west corner): x_ft = 35.0 + x_mm / 304.8, y_ft = 29.8 + y_mm / 304.8.
"""
from __future__ import annotations

import heapq
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
FT = 304.8
OX, OY = 35.0, 29.8                                     # small_footprint.BUILDINGS["3k"]: Shuttle 1's centre, ft
W_FT, D_FT = 74.0, 41.0
X0, X1 = -OX * FT, (W_FT - OX) * FT                     # the building's walls in the scene's frame: -10,668 to 11,887
Y0, Y1 = -OY * FT, (D_FT - OY) * FT                     # -9,083 to 3,414
ROUND11 = {"glovebox", "repowder", "sieve_cell", "vlm", "vlm2", "aconity", "packaging", "instron_floor", "instron_small",
           "fumehood", "ded", "wire_edm", "powder_point"}   # small_footprint.ROUND11, plus #369's powder point (round 16)
GRADE = (16.0 - OY) * FT, (30.0 - OY) * FT              # the grade-level door's jambs: -4,206 to 61
LEAF = 36 * 25.4                                        # a 36 in personnel door's leaf, 914 mm
GAP = 1.0 * FT                                          # wall between exit W's hinge jamb and the grade-level door's
EXIT_W_OLD = -4300.0                                    # #318's exit W (point_of_use_batch.DOORS)
EXIT_W = GRADE[0] - GAP - LEAF / 2                      # round 19, this layout: -4,968
CYL_R = 115.0                                           # a 9 in (229 mm) argon or nitrogen cylinder's radius
BANK_OLD = (-160.0, 1800.0)                             # gas-cylinders.tsv: the first and last positions' centres
BANK = (330.0, 2290.0)                                  # round 19, this layout: 490 mm north
SHIFT = EXIT_W - EXIT_W_OLD                             # -668: the devices round the door move with it


def ft(y_mm: float) -> float:
    return round(OY + y_mm / FT, 2)


def wall_items(exit_y: float, bank=BANK_OLD) -> list:
    """(label, y0, y1, z0, z1, kind) on the west wall; kind 'door' (an opening), 'run' (keep clear), 'item'."""
    d = exit_y - EXIT_W_OLD
    items = [("grade-level door, 14 ft", GRADE[0], GRADE[1], 0.0, 16 * FT, "door"),
             ("exit W's leaf, 36 in, outswing", exit_y - LEAF / 2, exit_y + LEAF / 2, 0.0, 2134.0, "door"),
             # gas-cylinders.tsv: 8 positions at 280 mm pitch from y -160 to 1,800, chained at 0.5 and 1.0 m; the
             # manifold and regulator over them to 1.5 m; its keep-out in the robots' map is the bank plus 0.5 m
             ("gas bank (8 cylinders, manifold)", bank[0] - CYL_R, bank[1] + CYL_R, 0.0, 1800.0, "run"),
             # egress-and-emergency-info.tsv's devices inside exit W (#318: y -5,050 to -6,000), moved with it
             ("fire-alarm pull station", -5050.0 + d - 60, -5050.0 + d + 60, 1090.0, 1250.0, "item"),
             ("emergency phone", -5500.0 + d - 110, -5500.0 + d + 110, 1050.0, 1350.0, "item"),
             ("horn/strobe", -5800.0 + d - 70, -5800.0 + d + 70, 2200.0, 2400.0, "item"),
             ("evacuation map, 11 x 17 in", -6000.0 + d - 150, -6000.0 + d + 150, 1300.0, 1740.0, "item")]
    return items


def sds(y_mm: float) -> tuple:
    """The SDS station: a tablet enclosure about 12 x 16 in, screen centre 48 in (1.22 m) up."""
    return ("SDS station (tablet enclosure)", y_mm - 155.0, y_mm + 155.0, 1015.0, 1425.0, "item")


def check_wall(items: list) -> list:
    """Every pair that clashes: an item in a door's opening or the gas bank's run, or two items overlapping in y and z
    (or closer than 50 mm along the wall at overlapping heights)."""
    bad = []
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            ov_y = min(a[2], b[2]) - max(a[1], b[1])
            ov_z = min(a[4], b[4]) - max(a[3], b[3])
            if "door" in (a[5], b[5]) or "run" in (a[5], b[5]):
                if ov_y > -1.0:                             # nothing in an opening or the bank's run, at any height
                    bad.append(dict(a=a[0], b=b[0], overlap_mm=round(ov_y, 1)))
            elif ov_z > 0 and ov_y > -50.0:
                bad.append(dict(a=a[0], b=b[0], overlap_mm=round(ov_y, 1)))
    return bad


def walk(exit_w: float, bank=BANK_OLD) -> dict:
    """Walking distance from every reachable 100 mm cell of the building to the nearer exit, round round 11's machines,
    the powder point, the gas bank and the safety batch's floor props inside the building, each grown by 250 mm for a
    body (point_of_use_batch.egress_check's rule)."""
    import point_of_use_batch as PB
    import safety_render as SR
    fl = SR.floor()
    g, body = SR.GRID_MM, SR.BODY
    rects = [v for k, v in fl["machines"].items() if k in ROUND11]
    rects += [(X0, X0 + 450.0, bank[0] - CYL_R, bank[1] + CYL_R)]                 # the gas bank's cylinders
    for e in PB.ENTRIES.values():
        r = PB.world_rects(e)[0]
        if r is None or e["kind"] in ("plate", "floorsign"):
            continue
        if r[1] > X0 and r[0] < X1 and r[3] > Y0 and r[2] < Y1:
            rects.append(r)
    nx, ny = int((X1 - X0) / g) + 1, int((Y1 - Y0) / g) + 1
    xs, ys = X0 + np.arange(nx) * g, Y0 + np.arange(ny) * g
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    block = np.zeros((nx, ny), bool)
    for a, b, c, d in rects:
        block |= (X > a - body) & (X < b + body) & (Y > c - body) & (Y < d + body)
    doors = [(X0, exit_w), (X1, -4300.0)]
    dist = np.full((nx, ny), np.inf)
    pq = []
    for sx, sy in doors:
        i, j = int(round((sx - X0) / g)), int(round((sy - Y0) / g))
        i, j = min(max(i, 0), nx - 1), min(max(j, 0), ny - 1)
        dist[i, j] = 0.0
        block[i, j] = False
        heapq.heappush(pq, (0.0, i, j))
    nb = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142),
          (-1, -1, 1.4142)]
    while pq:
        dd, i, j = heapq.heappop(pq)
        if dd > dist[i, j]:
            continue
        for di, dj, w in nb:
            a_, b_ = i + di, j + dj
            if 0 <= a_ < nx and 0 <= b_ < ny and not block[a_, b_]:
                nd = dd + w * g
                if nd < dist[a_, b_]:
                    dist[a_, b_] = nd
                    heapq.heappush(pq, (nd, a_, b_))
    free = ~block
    reach = np.isfinite(dist)
    far = float(dist[reach].max())
    # a free cell nobody can reach is a pocket walled in by machines (a body can't get in), reported, not a fault of
    # the doors; the aisle's cells must all be reachable
    ax0, ax1, ay0, ay1 = fl["aisle_mm"]
    aisle = (X >= max(ax0, X0)) & (X <= min(ax1, X1)) & (Y >= ay0) & (Y <= ay1) & free
    return dict(doors_mm=[[round(v) for v in p] for p in doors], farthest_m=round(far / 1000.0, 1),
                farthest_ft=round(far / FT, 0), free_cells=int(free.sum()), reachable=int(reach.sum()),
                aisle_cells_cut_off=int((aisle & ~reach).sum()), ok=bool((aisle & ~reach).sum() == 0 and far <= 22860.0))


def main() -> dict:
    y_sds = EXIT_W_OLD + SHIFT - 2103.0                   # past the map: -7,071 (6.6 ft)
    before = wall_items(EXIT_W_OLD) + [sds((33.0 - OY) * FT)]
    after = wall_items(EXIT_W, BANK) + [sds(y_sds)]
    rep = dict(
        what="the 3,000 ft² layout (facility/small_footprint.py, 74 x 41 ft): its west wall and the walks to its two "
             "exits, before and after round 19's fix; scene mm and building ft",
        building_mm=dict(x=[round(X0), round(X1)], y=[round(Y0), round(Y1)]),
        grade_level_door=dict(y_mm=[round(GRADE[0]), round(GRADE[1])], y_ft=[ft(GRADE[0]), ft(GRADE[1])]),
        exit_w=dict(before_y_mm=EXIT_W_OLD, after_y_mm=round(EXIT_W), after_y_ft=ft(EXIT_W),
                    leaf_after_ft=[ft(EXIT_W - LEAF / 2), ft(EXIT_W + LEAF / 2)],
                    gap_to_grade_door_mm=round(GRADE[0] - (EXIT_W + LEAF / 2)), devices_moved_mm=round(SHIFT)),
        sds=dict(before_ft=[1.0, 33.0], after_ft=[1.0, ft(y_sds)], after_y_mm=round(y_sds)),
        gas_bank=dict(before_centres_y_mm=list(BANK_OLD), after_centres_y_mm=list(BANK),
                      after_ft=[ft(BANK[0] - CYL_R), ft(BANK[1] + CYL_R)],
                      gap_to_grade_door_mm=round(BANK[0] - CYL_R - GRADE[1])),
        wall_before=check_wall(before), wall_after=check_wall(after),
        wall_items_after=[dict(item=a, y_ft=[ft(b), ft(c)], z_mm=[round(d), round(e)]) for a, b, c, d, e, _ in after],
        walk_before=walk(EXIT_W_OLD), walk_after=walk(EXIT_W, BANK),
        rule="no wall item in a door's opening or the gas bank's run, or overlapping another at its height; every aisle "
             "cell reaches an exit; the farthest walk within 75 ft (22.9 m), where one exit would do "
             "(egress-and-emergency-info.md §3)")
    rep["ok"] = not rep["wall_after"] and rep["walk_after"]["ok"]
    out = HERE / "out" / "small_3k_check.json"
    out.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: rep[k] for k in ("exit_w", "sds", "gas_bank", "wall_before", "wall_after", "walk_before", "walk_after",
                                         "ok")}, indent=1))
    return rep


if __name__ == "__main__":
    main()
