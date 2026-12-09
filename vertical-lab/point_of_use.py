"""Point-of-use safety equipment and PPE for the vertical lab: how many of each, where on the round-16 floor, what each
needs and what it costs (#452, for #303 / PR #318). notes/point_of_use.md has the sources, the reasoning and the bill.

Sterling, #452 (2026-12-01): "I don't think the design has eyewash stations, safety showers, etc. in the right places,
and I'm not sure how many we'd need. Check for other missing safety equipment too, and lab coats, lab coat racks,
safety glasses and so on."

What is here, on top of safety.py (the Class D units) and safety_other.py (three ABC units on the racking, a Guardian
G1902 at the fume hood and one at the ICP-MS station's suggested spot, eight O2 monitors), which it reuses and doesn't
redo:

* **The emergency water, checked on the round-16 floor** (ANSI/ISEA Z358.1, OSHA 1910.151(c)): every place a person
  handles a corrosive, an irritant, metal powder, a cryogen or something hot (HAZARDS), the walk from it to the nearest
  unit round the machines (safety_other.walk_field's grid), whether that walk crosses the MiR250s' 3 m aisle, and the
  units that fix what fails (WATER): a third G1902 at the floor's west end, the east one made unconditional, two
  hand-wash sinks with Guardian drench hoses (No. 18), and a supplemental eyewash-bottle station between the Shuttles.
* **The other point-of-use equipment** (ITEMS): spill kits, dry-sand bins, first aid, an AED, emergency stops, a
  pedestrian crossing, signs; and NFPA 10's walks re-run for the round-16 floor (the machining cell's IPA and chips).
* **PPE and gowning**: a PPE board at the people's door, the powder area's clean-side board and dirty-side ESD coat
  stands with tacky mats at each powder boundary (No. 32's doffing order), the fume hood's splash board, the machining
  cell's board; quantities for the staffing facility/needs.md assumes (STAFF).

    python3 point_of_use.py                  # the checks and the bill -> out/point_of_use.json
    python3 point_of_use.py plan             # the floor from above, no 3-D build -> out/point_of_use_plan.png
    VLAB_ONLY_TRAYS= xvfb-run -a python3 point_of_use.py top    # the 3-D lab from above, the ANSI radii drawn
                                                                  #   -> out/point_of_use_top.png
    xvfb-run -a python3 point_of_use.py sheet  # the new props one by one -> out/point_of_use_props.png

setup_lab.build adds the props after safety_other's; VLAB_POINT_OF_USE=0 leaves them out.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np

import safety as S
import safety_other as SO

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IN = 25.4
FT = 304.8

# ================================================================================================ the rules
ANSI = dict(SO.ANSI, door="a door is an obstruction; for a non-corrosive hazard one door may be in the way if it opens "
                          "in the direction of travel and can't be locked; for a corrosive, no door",
            weekly="plumbed units activated weekly, long enough to clear the supply line; inspected yearly to the "
                   "standard; self-contained units serviced as the maker says",
            drain="not required by the standard; a design question (water on the floor, a slip, metal powder)")
WALK_ADJ = SO.ANSI["adjacent_m"] * 1000.0            # 3 m: "immediately adjacent", as safety_other reads it
WALK_10S = SO.ANSI["travel_m"] * 1000.0              # 16.8 m (55 ft): 10 s at a normal walk
NFPA10 = dict(class_d=75 * FT, class_a=75 * FT, class_b_ordinary=50 * FT, class_b_extra=50 * FT,
              source="NFPA 10 (2022) 6.5 (Class D: 75 ft of travel to the hazard), Table 6.2.1.1 (Class A: 75 ft), "
                     "Table 6.3.1.1 (Class B: an 80-B unit within 50 ft, ordinary or extra hazard)")
AED_S = 90.0                                         # ours, after the AHA: a shock within about 3 min of collapse,
WALK_MPS = 1.2                                       # so the AED a 90 s walk away at most; 1.2 m/s, a normal walk
AISLE = (-10200.0, 10200.0, -5400.0, -2400.0)        # out/tray_plan.json, aisle_mm: the MiR250s' 3 m aisle
WALL_S = -12900.0                                    # ours: the floor's south wall; offices and support rooms
DOOR = dict(x=(2000.0, 3000.0), y=WALL_S,            # beyond, as facility/footprint.py draws them (PR #344)
            what="the people's door (ours): in the south wall, south of the fume hood and the DED; people walk "
                 "north through the 1,128 mm gap between them to the aisle")
EOS_STRIP = (-11540.0, -8767.0, -9763.0, -5400.0)    # notes/lab_r16.md: the EOS's clear strip to the aisle, kept

# the staffing facility/needs.md (PR #344) works from, and what PPE quantities follow
STAFF = {
    "round 11": dict(fte=1.0, people=2, powder=2, visitors=6,
                     note="needs.md: one person on the weekday day shift (31 h a week); ours: a second trained person "
                          "for cover and two-person tasks, and up to six visitors on a tour"),
    "ten a day": dict(fte=6.0, people=6, powder=5, visitors=6,
                      note="needs.md: 5-6 FTE for ten alloys a day (2.5-3 with crucible robots); ours: five of them "
                           "work powder"),
}

# ================================================================================================ the hazards
# key: (x, y, class, what, source). The point is where a person stands to do the work (round-16 floor, mm).
# classes: "strong" a strong acid or caustic, opened; "capped" a corrosive handled capped, in mL; "irritant" an eye or
# skin irritant (IPA, resin, polishing slurry); "powder" metal powder handled open or in its containers; "cryogen";
# "hot" (the crucible, the furnace). A key in CONDITIONAL is only there if its station is built.
HAZARDS = {
    "fume hood": (1500.0, -6000.0, "strong",
                  "Weck's reagent (4 g KMnO4 and 1 g NaOH in 100 mL; UN3266, class 8, OX) mixed and used; the waste "
                  "station's acid and solvent cabinets under it (#368): spent etchant, acid aqueous, IPA",
                  "notes/waste.md; notes/lab_r8.md"),
    "ICP-MS hood": (11741.0, 683.0, "strong",
                    "concentrated HNO3 and HCl, aqua regia, a 450 C hot block (round 21 V2: the station on the floor, "
                    "against the east wall north of exit E)", "notes/icpms.md; icpms.FLOOR"),
    "Shuttle 1's opening": (0.0, -1750.0, "capped",
                            "tray A: a capped 20 mL vial of 1 M HNO3 (about 6 %, skin corrosion 1B) and a 12 mL trough "
                            "of 2 % HNO3, swapped by hand; tray F: polishing slurry, the furnace and quench; trays B, "
                            "D, E: powder", "notes/cubxl_corrosion.md; setup_lab.TRAYS"),
    "Shuttle 2's opening": (3630.0, -1750.0, "irritant",
                            "tray G: Form 4 resin and the Form Wash's IPA (litres); tray H: flux and IPA; trays K, I, "
                            "M, N-Q: the glovebox, powder", "setup_lab.TRAYS; notes/floor_cleaning.md"),
    "glovebox": (-7300.0, -1350.0, "powder",
                 "powder in and out through the antechamber; the dewar for its first N2 purge (cryogen)",
                 "notes/instruments_r7.md"),
    "powder point": (-5400.0, 750.0, "powder",
                     "the 118EXP vacuums' liners changed, sealed and set in their pails (#368's waste clip): the "
                     "finest powder in the lab", "notes/waste_clip.md; powder_point.py"),
    "rePowder": (-3500.0, -3350.0, "hot",
                 "the container off, the chamber vacuumed, the crucible hour (hot graphite, the melt's leftovers)",
                 "notes/floor_cleaning.md; notes/upkeep.md"),
    "sieving cell": (-1982.0, -1800.0, "powder", "jars, sieves, the tipper; the sieve wash's IPA",
                     "notes/alloy_print.md"),
    "Aconity MIDI": (6950.0, -1800.0, "powder", "the 55 mm kit's powder change, unloading, the depowdering box",
                     "notes/alloy_workflow.md"),
    "packaging": (10050.0, -1850.0, "powder", "jars of powder packed for shipping", "setup_lab.FLOOR_PLAN"),
    "DED": (3900.0, -6050.0, "powder", "the powder-fed DED's hoppers", "notes/instruments_lab.md"),
    "EOS M 400-4": (-9450.0, -9550.0, "powder", "powder by the 100 kg in EOS's containers, by people (no MiR dock)",
                    "notes/scaleup.md"),
    "machining cell": (-2935.0, -8300.0, "irritant",
                       "the west bench's two IPA baths and vacuum dryer, the blow-off, chips (Al, Cu) in the bins: "
                       "entered for upkeep only", "notes/machining.md; machining_cell.py"),
    "wire EDM": (6600.0, -6050.0, "irritant", "deionised water, its resin cartridges, brass wire",
                 "notes/instruments_r7.md"),
}
CONDITIONAL = {"ICP-MS hood": "the ICP-MS station (round 21 V2: on the floor at icpms.FLOOR; facility/needs.md "
                              "sends ICP-MS to campus instead)"}
CLASS_RULE = {
    "strong": "a combination unit (shower and eyewash) immediately adjacent (3 m here), no door (ANSI Z358.1 B5; "
              "OSHA 1910.151(c))",
    "capped": "an eyewash within 10 s (16.8 m); OSHA 1910.151(c) 'within the work area'. Ours: the vial is only ever "
              "opened by the CubXL's capper or in the fume hood, so nothing corrosive is open at the opening",
    "irritant": "an eyewash within 10 s (16.8 m); one non-locking door opening the right way allowed",
    "powder": "an eyewash within 10 s (16.8 m) (the AlSi10Mg SDS: 'eyewash stations and safety showers close')",
    "cryogen": "an eyewash within 10 s; flush with tepid water",
    "hot": "an eyewash and a shower within 10 s (a burn, a clothing fire); never water on the powder itself",
}

# ================================================================================================ the emergency water
# key: (kind, x, y, face, what, status). face: the way the unit's front looks, as safety_other.PLACES (0 is -y, 90 is
# +x, 180 is +y, -90 is -x). kinds: "g1902" (Guardian's combination unit, safety_other.shower_parts), "sink" (a
# hand-wash sink with a Guardian drench hose: supplemental, ANSI doesn't count it), "bottles" (a two-bottle personal
# eyewash station: supplemental). Each spot is the nearest to its target that clears every machine, docked MiR250,
# approach lane, pivot circle, target post, the aisle, the Shuttles' fronts, every Class D unit and keep-clear area,
# every safety_other unit and every other item here (place_check; found with the same search as safety_other's).
WATER = {
    "fume hood": ("g1902", 450.0, -7300.0, 180.0,
                  "west of the fume hood, in the gap by the chargers: Weck's, the waste station", "PR #318 (kept)"),
    "east end": ("g1902", 11015.0, -5750.0, 180.0,
                 "the floor's south-east: the east half (round 21 V2: the ICP-MS station's own G1902 went with it, to "
                 "its hood)", "PR #318's spot for the ICP-MS station's; here built in any case"),
    "ICP-MS hood": ("g1902", 11200.0, 1200.0, 180.0,
                    "the ICP-MS station's hood, across its MiR250's lane (round 21 V2: safety_other.PLACES' unit, "
                    "which draws it)", "PR #318's, moved with the station"),
    "west end": ("g1902", -11683.0, -1700.0, 90.0,
                 "the floor's west end against rack W, north of the aisle, out of every robot lane: the north row "
                 "and the EOS without crossing the aisle", "new"),
    "sink, west": ("sink", -11783.0, -3000.0, 90.0,
                   "the powder area's clean side, against rack W: hands and face washed after powder (the SDS), a "
                   "Guardian drench hose", "new"),
    "sink, door": ("sink", 4300.0, -12800.0, 180.0, "at the people's door: hands washed on the way out, a drench hose",
                   "new"),
    "bottles": ("bottles", 1415.0, -1450.0, 90.0,
                "on Shuttle 1's east side at the mouth of the gap between the Shuttles, 1.3 m up: a first flush at "
                "either opening while walking to a G1902", "new"),
}

# ================================================================================================ everything else
# key: (kind, x, y, face, what, role). Placed like WATER (place_check).
ITEMS = {
    # the people's door: PPE, first aid, the AED, the floor's emergency information, an E-stop
    "board, door": ("board", 1300.0, -12800.0, 180.0, "at the people's door, on the south wall", "entrance"),
    "e-stop, door": ("estop", 3300.0, -12800.0, 180.0, "beside the people's door", "estop"),
    # the north-west powder area: clean side at the west end, dirty side behind the glovebox (No. 32)
    "e-stop, west": ("estop", -11733.0, -2300.0, 90.0, "on rack W between the west G1902 and the sink", "estop"),
    "board, west": ("board", -11733.0, 900.0, 90.0, "the powder area's clean side, on rack W", "powder_clean"),
    "mat, north-west": ("mat", -8300.0, 1950.0, 0.0,
                        "across the corridor behind the glovebox, the powder area's way in and out", "mat"),
    "ESD stand, north-west": ("esd", -7000.0, 2750.0, 0.0,
                              "the powder area's dirty side, against rack N behind the glovebox", "esd"),
    "powder spill kit, north-west": ("spill", -6250.0, 2750.0, 0.0, "beside the ESD stand", "spill_powder"),
    "sand bin, north-west": ("sand", -5450.0, 2750.0, 0.0, "behind the powder point, against rack N", "sand"),
    # the EOS M 400-4
    "ESD stand, EOS": ("esd", -12600.0, -9600.0, 90.0, "the EOS's west end, its dirty side", "esd"),
    "mat, EOS": ("mat", -11200.0, -9163.0, 90.0, "on the EOS's zone line, its way out to the west strip", "mat"),
    "sand bin, EOS": ("sand", -12400.0, -10500.0, 90.0, "west of the EOS", "sand"),
    "powder spill kit, EOS": ("spill", -12400.0, -11300.0, 90.0, "west of the EOS", "spill_powder"),
    # the Aconity MIDI and the DED
    "ESD stand, MIDI": ("esd", 6300.0, -200.0, 180.0, "behind the Aconity MIDI, inside its zone", "esd"),
    "mat, MIDI": ("mat", 6300.0, 870.0, 0.0, "on the MIDI's zone line behind it", "mat"),
    "sand bin, MIDI": ("sand", 7600.0, 2750.0, 0.0, "against rack N behind the MIDI", "sand"),
    "ESD stand, DED": ("esd", 4300.0, -7600.0, 0.0, "behind the DED, its dirty side", "esd"),
    "mat, DED": ("mat", 4300.0, -8550.0, 0.0, "on the DED's way out to the south", "mat"),
    # chemicals: the fume hood and the waste station
    # the safety batch (PR #318, 2026-12-01) settled one acid and caustic kit for the hood and the cabinets: #483 had it
    # behind the hood at (1700, -7450), #482 between its cabinets, #486 beside the hood; it stands between the
    # flammable and corrosives cabinets in the chemical corner behind the hood (point_of_use_batch.py)
    "chemical spill kit, hood": ("spill", 410.0, -9300.0, 90.0, "the chemical corner behind the fume hood, between "
                                 "the flammable and corrosives cabinets", "spill_chem"),
    "splash board, hood": ("wallboard", 2110.0, -6700.0, 90.0, "on the fume hood's east side, 1.2-1.8 m up",
                           "hood"),
    # the machining cell (#367)
    "board, machining": ("board", -5400.0, -9800.0, -90.0, "west of the machining cell, outside its fence",
                         "machining"),
    "oil spill kit, machining": ("spill", -5450.0, -10900.0, -90.0, "west of the machining cell", "spill_oil"),
    "sand bin, machining": ("sand", -6150.0, -11300.0, -90.0, "west of the machining cell: its chip bins", "sand"),
    # the rest of the e-stop network
    "e-stop, east": ("wallestop", 12900.0, -3400.0, -90.0, "on the east wall beside exit E, south of the ICP-MS "
                     "station (round 21 V2: it stood on a post at x 11700, y -3000, where the station's MiR250 now "
                     "turns; a post anywhere nearer the aisle's end stands in that MiR250's way in, the Meltio cell's "
                     "forklift strip or the packaging station's B570 clear area)", "estop"),
    "e-stop, north": ("estop", 1800.0, 2700.0, 0.0, "on rack N behind the gap between the Shuttles", "estop"),
    "e-stop, hood": ("wallestop", 2110.0, -6350.0, 90.0, "on the fume hood's east side, by the south row's walkway",
                     "estop"),
    # where people cross the aisle: from the gap between the fume hood and the DED
    "crossing": ("crossing", 2670.0, -3900.0, 0.0, "a marked pedestrian crossing of the aisle on the walkway's line, a "
                                                   "MiR speed and sound zone over it", "crossing"),
}

# plan rectangles, in an item's own frame (its front to -y): what stands ("solid") and the floor its user needs
# ("clear"). The G1902's are safety_other.place_rects's.
RECTS = {
    "sink": dict(solid=(-330.0, 330.0, -560.0, 0.0), clear=(-400.0, 400.0, -1260.0, -560.0)),
    "board": dict(solid=(-650.0, 650.0, -380.0, 60.0), clear=(-650.0, 650.0, -1080.0, -380.0)),
    "esd": dict(solid=(-380.0, 380.0, -520.0, 0.0), clear=(-380.0, 380.0, -1020.0, -520.0)),
    "spill": dict(solid=(-310.0, 310.0, -620.0, 0.0)),
    "sand": dict(solid=(-400.0, 400.0, -480.0, 0.0)),
    "estop": dict(solid=(-110.0, 110.0, -160.0, 60.0)),
}
MAT = dict(w=36 * IN, l=45 * IN)                      # a 36 x 45 in tacky mat, 30 sheets


def rects(kind, x, y, face):
    """World plan rectangles (solid, clear) of a unit or item; (None, None) for what hangs on a wall or lies flat."""
    if kind == "g1902":
        r = SO.place_rects("shower", x, y, face)
        return r["solid"], r.get("clear")
    if kind not in RECTS:
        return None, None
    d = RECTS[kind]
    return SO._turn(d["solid"], x, y, face), (SO._turn(d["clear"], x, y, face) if "clear" in d else None)


def placed_all():
    """[(key, kind, x, y, face)] of everything this file places."""
    return [(k, v[0], v[1], v[2], v[3]) for k, v in WATER.items()] + [(k, v[0], v[1], v[2], v[3])
                                                                       for k, v in ITEMS.items()]


def place_check() -> list:
    """Each placed unit and item against safety_other.obstacles (machines, racking, ch. 5's fixtures, docked MiR250s with
    their Class D units, approach lanes, pivot circles, target posts' feet, the aisle, the Shuttles' fronts, the
    rePowder's plates, every Class D unit and keep-clear area), every safety_other unit, the EOS's clear strip, the
    south wall and each other. The G1902s at the hood and the east end are safety_other's own and are checked there."""
    import safety_render as SR
    ob = SO.obstacles()
    others = []
    for st, k, x, y, f, what, ex in SO.PLACES:
        pr = SO.place_rects(k, x, y, f)
        others.append((f"{st} {k}", pr["solid"]))
        if "clear" in pr:
            others.append((f"{st} {k} (spray floor)", pr["clear"]))
    mine = []
    for key, kind, x, y, f in placed_all():
        sol, cl = rects(kind, x, y, f)
        if sol is not None and key not in ("fume hood", "ICP-MS hood"):
            mine.append((key, kind, sol, cl))
    out = []
    for key, kind, sol, cl in mine:
        h = []
        for k, rr in ob["rects"].items():
            if SR._rect_hit(sol, rr, 10.0 if k.startswith("rack") else 50.0):
                h.append(f"machine {k}")
        h += [f"docked MiR {k}" for k, rr in ob["mirs"].items() if SR._rect_hit(sol, rr, SR.MARGIN)]
        h += [f"lane {k}" for k, rr in ob["lanes"].items() if SR._rect_hit(sol, rr, SR.MARGIN)]
        h += [f"pivot {k}" for k, (c, r) in ob["circles"].items() if SR._rect_circle(sol, c, r + SR.MARGIN)]
        h += [f"post {k}" for k, rr in ob["feet"].items() if SR._rect_hit(sol, rr, SR.MARGIN)]
        if SR._rect_hit(sol, ob["plates"], 0.0):
            h.append("the rePowder's floor plates")
        h += [k for k, rr in ob["keep"].items() if SR._rect_hit(sol, rr, 0.0)]
        h += [f"Class D {i}" for i, rr in enumerate(ob["classd"]) if SR._rect_hit(sol, rr, 50.0)]
        h += [k for k, rr in others if SR._rect_hit(sol, rr, 50.0)]
        h += [k2 for k2, kd2, s2, c2 in mine if k2 != key and (SR._rect_hit(sol, s2, 50.0) or
                                                               (c2 is not None and SR._rect_hit(sol, c2, 0.0)))]
        if SR._rect_hit(sol, EOS_STRIP, 0.0):
            h.append("the EOS's clear strip")
        if sol[2] < WALL_S - 1.0:
            h.append("the south wall")
        if cl is not None:
            h += [f"user's floor: machine {k}" for k, rr in ob["rects"].items() if SR._rect_hit(cl, rr, 0.0)]
            h += [f"user's floor: docked MiR {k}" for k, rr in ob["mirs"].items() if SR._rect_hit(cl, rr, 0.0)]
            h += [f"user's floor: {k}" for k, rr in ob["keep"].items() if SR._rect_hit(cl, rr, 0.0)]
            h += [f"user's floor: {k}" for k, rr in others if SR._rect_hit(cl, rr, 0.0)]
            h += [f"user's floor: {k2}" for k2, kd2, s2, c2 in mine if k2 != key and SR._rect_hit(cl, s2, 0.0)]
        out.append(dict(key=key, kind=kind, solid=[round(v) for v in sol], hits=h, ok=not h))
    return out


# ================================================================================================ the walks
def _field(points):
    return SO.walk_field(points)


def take_point(kind, x, y, face):
    """Where a person stands to use a unit: under the G1902's head, in front of a sink or a board."""
    a = math.radians(face)
    out = {"g1902": -SO.SHOWER["head_y"], "sink": 700.0, "bottles": 450.0, "board": 600.0}.get(kind, 400.0)
    return (x + out * math.sin(a), y - out * math.cos(a))


def trace(field, x, y):
    """The walk from (x, y) down the field to its source: [(x, y)] on the 100 mm grid."""
    dist, x0, y0 = field[0], field[1], field[2]
    g = 100.0
    i, j = int(round((x - x0) / g)), int(round((y - y0) / g))
    if not np.isfinite(dist[i, j]):                   # a point inside a machine's 250 mm margin: nearest walkable cell
        best = None
        for di in range(-9, 10):
            for dj in range(-9, 10):
                a, b = i + di, j + dj
                if 0 <= a < dist.shape[0] and 0 <= b < dist.shape[1] and np.isfinite(dist[a, b]):
                    d = dist[a, b] + math.hypot(di, dj) * g
                    if best is None or d < best[0]:
                        best = (d, a, b)
        if best is None:
            return []
        i, j = best[1], best[2]
    path = [(float(x), float(y)), (x0 + i * g, y0 + j * g)]     # from the point itself, then down the grid
    for _ in range(4000):
        if dist[i, j] <= 0.0:
            break
        nb = [(dist[i + di, j + dj], i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1)
              if (di or dj) and 0 <= i + di < dist.shape[0] and 0 <= j + dj < dist.shape[1]]
        d, a, b = min(nb)
        if d >= dist[i, j]:
            break
        i, j = a, b
        path.append((x0 + i * g, y0 + j * g))
    return path


def crosses_aisle(path, inset=300.0) -> bool:
    """Whether a walk crosses the aisle: within the aisle's length (less `inset` at each end) it is on both sides of
    it. Walking round the aisle's ends, beyond x +-10.2 m, isn't crossing it."""
    a = AISLE
    inside = [py for px, py in path if a[0] + inset < px < a[1] - inset]
    return bool(inside) and max(inside) >= a[3] and min(inside) <= a[2]


def water_units(which="ansi"):
    """[(key, kind, take point)] of the emergency water units: "ansi" the G1902s (the units ANSI counts), "all" with the
    supplemental sinks and bottles, "pr318" the units PR #318 built (the hood's; the ICP-MS station's is off its floor)."""
    out = []
    for k, (kind, x, y, f, what, status) in WATER.items():
        if which == "pr318" and k != "fume hood":
            continue
        if which in ("ansi", "pr318") and kind != "g1902":
            continue
        out.append((k, kind, take_point(kind, x, y, f)))
    return out


def water_check() -> dict:
    """For each hazard: the walk to each G1902 and to the nearest; whether that walk crosses the aisle; the rule for its
    class and whether it passes, with this file's units and with PR #318's alone (the hood's G1902; the ICP-MS one only
    comes with the station)."""
    units = water_units("ansi")
    fields = {k: _field([tp]) for k, kind, tp in units}
    sup = {k: _field([tp]) for k, kind, tp in water_units("all") if kind != "g1902"}
    rows = {}
    for hk, (x, y, cls, what, src) in HAZARDS.items():
        walks = {k: SO.walk_at(f, x, y) for k, f in fields.items()}
        k_near = min(walks, key=walks.get)
        path = trace(fields[k_near], x, y)
        d = walks[k_near]
        # the nearest without crossing the aisle
        clean = {k: v for k, v in walks.items() if not crosses_aisle(trace(fields[k], x, y))}
        k_clean = min(clean, key=clean.get) if clean else None
        need = WALK_ADJ if cls == "strong" else WALK_10S
        ok = d <= need
        # PR #318: the hood's G1902, and the ICP-MS station's only for the ICP-MS hood (it comes with the station)
        k318 = "ICP-MS hood" if hk in CONDITIONAL else "fume hood"
        d318 = walks[k318]
        ok318 = d318 <= need
        p318 = trace(fields[k318], x, y)
        sup_m = {k: round(SO.walk_at(f, x, y) / 1000.0, 1) for k, f in sup.items()}
        rows[hk] = dict(at=[x, y], cls=cls, what=what, source=src, rule=CLASS_RULE[cls],
                        conditional=CONDITIONAL.get(hk),
                        walks_m={k: round(v / 1000.0, 2) for k, v in walks.items()},
                        nearest=k_near, nearest_m=round(d / 1000.0, 2), crosses_aisle=crosses_aisle(path),
                        nearest_no_crossing=k_clean, nearest_no_crossing_m=round(clean[k_clean] / 1000.0, 2)
                        if k_clean else None, need_m=round(need / 1000.0, 1), ok=ok,
                        pr318_m=round(d318 / 1000.0, 2), pr318_crosses_aisle=crosses_aisle(p318), pr318_ok=ok318,
                        supplemental_m=sup_m)
    return rows


def floor_reach() -> dict:
    """The farthest a person can be on the floor from the nearest G1902, by walking, with PR #318's one unit and with
    this file's three; and the share of the floor within 10 s."""
    out = {}
    for name, which in (("pr318", "pr318"), ("this", "ansi")):
        f = _field([tp for k, kind, tp in water_units(which)])
        reach = SO.checked(f)
        dist = f[0]
        worst = float(dist[reach].max())
        iw = np.unravel_index(np.argmax(np.where(reach, dist, -1)), dist.shape)
        out[name] = dict(worst_m=round(worst / 1000.0, 2), worst_at=[float(f[1] + iw[0] * 100.0),
                                                                    float(f[2] + iw[1] * 100.0)],
                         within_10s_pct=round(100.0 * float((dist[reach] <= WALK_10S).mean()), 1),
                         within_5s_pct=round(100.0 * float((dist[reach] <= WALK_10S / 2).mean()), 1))
    return out


def extinguisher_check() -> dict:
    """NFPA 10 on the round-16 floor: the walk from each powder station (safety.HAZARDS) and from the machining cell's
    chip bins to the nearest fixed Class D unit (75 ft); from the Class B hazards (the fume hood, the machining cell's
    IPA baths, Shuttle 2's opening with the Form Wash's IPA) to the nearest ABC unit (an 80-B unit within 50 ft); and the
    farthest floor cell from an ABC unit (Class A, 75 ft), as safety_other.abc_check measures it."""
    cd_pts = [S_take(k, x, y, f) for _, k, x, y, f, _ in S.PLACES if k in ("b570", "680r")]
    fd = _field(cd_pts)
    abc_pts = [SO.take_point(k, x, y, f) for _, k, x, y, f, _, _ in SO.PLACES if k == "abc"]
    fa = _field(abc_pts)
    class_d = {k: round(SO.walk_at(fd, x, y) / 1000.0, 2) for k, (x, y) in S.HAZARDS.items()}
    class_d["machining cell (chip bins)"] = round(SO.walk_at(fd, *HAZARDS["machining cell"][:2]) / 1000.0, 2)
    class_b = {k: round(SO.walk_at(fa, *HAZARDS[k][:2]) / 1000.0, 2)
               for k in ("fume hood", "machining cell", "Shuttle 2's opening")}
    reach = SO.checked(fa)
    worst_a = float(fa[0][reach].max())
    return dict(class_d_m=class_d, class_d_ok=all(v * 1000.0 <= NFPA10["class_d"] for v in class_d.values()),
                class_b_m=class_b, class_b_ok=all(v * 1000.0 <= NFPA10["class_b_extra"] for v in class_b.values()),
                class_a_worst_m=round(worst_a / 1000.0, 2), class_a_ok=worst_a <= NFPA10["class_a"],
                counts=dict(class_d_fixed=sum(1 for p in S.PLACES if p[1] == "b570"),
                            class_d_on_mirs=2, wheeled_680r=sum(1 for p in S.PLACES if p[1] == "680r"),
                            abc=sum(1 for p in SO.PLACES if p[1] == "abc")),
                source=NFPA10["source"])


def S_take(kind, x, y, face):
    """Where a person takes a Class D unit: in front of its post (safety.PLACES' face is -1 or +1 in y)."""
    return (x, y + (-450.0 if face < 0 else 450.0))


def aed_check() -> dict:
    """The walk from the farthest floor cell to the AED on the door's board, in seconds at 1.2 m/s."""
    k = ITEMS["board, door"]
    f = _field([take_point("board", k[1], k[2], k[3])])
    reach = SO.checked(f)
    worst = float(f[0][reach].max())
    return dict(worst_m=round(worst / 1000.0, 1), worst_s=round(worst / 1000.0 / WALK_MPS, 0),
                ok=worst / 1000.0 / WALK_MPS <= AED_S, rule=f"ours, after the AHA: within {AED_S:.0f} s of walking")


def first_aid_check() -> dict:
    pts = [take_point("board", v[1], v[2], v[3]) for k, v in ITEMS.items() if v[0] == "board" and v[5] in
           ("entrance", "powder_clean")]
    f = _field(pts)
    reach = SO.checked(f)
    return dict(kits=len(pts), worst_m=round(float(f[0][reach].max()) / 1000.0, 1))


# ================================================================================================ the bill
# Each row: item, group, need ("required" with its source, or "recommended"), count, where, services (plumbing, power,
# drain), unit price (USD), vendor link, basis ("published": read on the vendor's page; "snippet": seen only in a
# search result; "estimate": ours). Prices from public pages, 2026-12-01; nothing was ordered or asked for.
def bom() -> list:
    from point_of_use_bom import ROWS
    return ROWS


def totals(rows) -> dict:
    """The bill added up: all of it, what is already in PR #318's bills (carried), what is new here, by group; and the
    total for ten alloys a day, where the PPE that scales with people changes."""
    by: dict = {}
    tot = carried = req = ten = 0.0
    for r in rows:
        if r.get("unit_usd") is None:
            continue
        v = r["count"] * r["unit_usd"]
        tot += v
        ten += (r["ten_a_day"] if r.get("ten_a_day") is not None else r["count"]) * r["unit_usd"]
        by[r["group"]] = by.get(r["group"], 0.0) + v
        if r.get("in_pr318"):
            carried += v
        if r["need"].startswith("required"):
            req += v
    return dict(total_usd=round(tot, 0), carried_from_pr318_usd=round(carried, 0), new_usd=round(tot - carried, 0),
                rows_marked_required_usd=round(req, 0), ten_a_day_total_usd=round(ten, 0),
                by_group={k: round(v, 0) for k, v in by.items()})


def report() -> dict:
    rows = bom()
    rep = dict(water=water_check(), reach=floor_reach(), places=place_check(), extinguishers=extinguisher_check(),
               aed=aed_check(), first_aid=first_aid_check(), ansi=ANSI, staff=STAFF, door=DOOR,
               bom=rows, totals=totals(rows))
    rep["places_ok"] = all(p["ok"] for p in rep["places"])
    path = OUT / "point_of_use.json"
    path.write_text(json.dumps(rep, indent=1, default=float) + "\n")
    short = {k: (v["cls"], v["nearest"], v["nearest_m"], "X" if v["crosses_aisle"] else "-", v["ok"],
                 "| PR318", v["pr318_m"], "X" if v["pr318_crosses_aisle"] else "-", v["pr318_ok"])
             for k, v in rep["water"].items()}
    print(json.dumps(dict(water=short, reach=rep["reach"], places=[(p["key"], p["hits"]) for p in rep["places"]
                                                                  if p["hits"]],
                          extinguishers=rep["extinguishers"], aed=rep["aed"], first_aid=rep["first_aid"],
                          totals=rep["totals"]), indent=1, default=float))
    print("->", path.relative_to(HERE))
    return rep


# ================================================================================================ the props
# Simple stand-ins, drawn to read from above and from the floor, not makers' models (the G1902 is safety_other's
# part-by-part model). {name: (PolyData, material)} in each prop's own frame: its front to -y, its back on y = 0.
S.MATS.update({
    "pou_white": (0.95, 0.95, 0.93, 1.0, 0.3), "pou_steel": (0.78, 0.80, 0.82, 1.0, 0.7),
    "pou_coat": (0.10, 0.10, 0.11, 1.0, 0.2), "pou_coat_white": (0.93, 0.93, 0.92, 1.0, 0.2),
    "pou_esd": (0.16, 0.17, 0.19, 1.0, 0.2), "pou_badge": (0.98, 0.80, 0.05, 1.0, 0.2),
    "pou_green": (0.00, 0.55, 0.30, 1.0, 0.2), "pou_red": (0.82, 0.08, 0.06, 1.0, 0.4),
    "pou_yellow": (0.98, 0.80, 0.05, 1.0, 0.3), "pou_blue": (0.12, 0.35, 0.75, 1.0, 0.3),
    "pou_clear": (0.80, 0.90, 0.95, 0.55, 0.6), "pou_mat": (0.90, 0.92, 0.95, 1.0, 0.1),
    "pou_black": (0.07, 0.07, 0.08, 1.0, 0.3), "pou_orange": (0.97, 0.45, 0.05, 1.0, 0.3),
    "pou_sand": (0.80, 0.70, 0.50, 1.0, 0.1), "pou_board": (0.86, 0.87, 0.86, 1.0, 0.2),
    "pou_tape_w": (0.97, 0.97, 0.95, 1.0, 0.05),
})


def _box(x0, x1, y0, y1, z0, z1):
    pv = S._pv()
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1)).triangulate()


def _cyl(x, y, z0, r, h, d=(0, 0, 1), res=24):
    pv = S._pv()
    d = np.asarray(d, float)
    c = np.array([x, y, z0]) + d * h / 2
    return pv.Cylinder(center=c, direction=d, radius=r, height=h, resolution=res).triangulate()


def _add(p, name, mesh, mat):
    S._add(p, name, mesh, mat)


def _diamond_704(p, x, y, z, s=380.0):
    """An NFPA 704 placard on a face at y (facing -y): four squares turned 45 deg, blue, red, yellow, white."""
    pv = S._pv()
    h = s / 2.0 / math.sqrt(2.0)
    for (dx, dz), mat in (((-h, 0.0), "pou_blue"), ((0.0, h), "pou_red"), ((h, 0.0), "pou_yellow"),
                          ((0.0, -h), "pou_white")):
        sq = pv.Box(bounds=(-h * 0.96, h * 0.96, -2.0, 0.0, -h * 0.96, h * 0.96)).triangulate()
        sq.rotate_y(45.0, inplace=True)
        sq.translate((x + dx, y, z + dz), inplace=True)
        _add(p, f"704 {mat}", sq, mat)


def _cross(p, x, y, z, s, mat="pou_green", t=2.0):
    _add(p, "cross", _box(x - s / 2, x + s / 2, y - t, y, z - s / 6, z + s / 6), mat)
    _add(p, "cross", _box(x - s / 6, x + s / 6, y - t, y, z - s / 2, z + s / 2), mat)


def sink_parts() -> dict:
    """A wall-hung style hand-wash sink on two legs, 610 x 510 mm, its rim 860 mm up, a knee-operated faucet, a Guardian
    style drench hose in its yellow holder on the left, the green EYE WASH / DRENCH HOSE sign over it, and the tempered
    water's mixing valve box under it."""
    p: dict = {}
    _add(p, "sink bowl", _box(-305, 305, -510, 0, 760, 860), "pou_steel")
    _add(p, "sink splash", _box(-305, 305, -30, 0, 860, 1160), "pou_steel")
    for x in (-260, 260):
        _add(p, "sink legs", _cyl(x, -420, 0, 22, 760), "pou_steel")
    _add(p, "sink faucet", _cyl(0, -60, 860, 14, 260), "pou_steel")
    _add(p, "sink faucet", _cyl(0, -60, 1120, 12, 130, d=(0, -1, 0)), "pou_steel")
    _add(p, "drench holder", _box(-300, -230, -120, -30, 900, 1080), "pou_yellow")
    _add(p, "drench head", _cyl(-265, -110, 1080, 30, 90), "pou_green")
    _add(p, "drench hose", _cyl(-265, -75, 560, 9, 340), "pou_black")
    _add(p, "tmv box", _box(-150, 150, -160, 0, 300, 560), "pou_white")
    _add(p, "sign", _box(-200, 200, -6, 0, 1300, 1560), "pou_green")
    _cross(p, 0, -6, 1430, 140, "pou_white")
    return p


def bottles_parts() -> dict:
    """A two-bottle personal eyewash station: a green wall box, 300 x 130 x 400 mm, its bottom 1.1 m up (supplemental,
    not a primary unit), 80 mm off the wall."""
    p: dict = {}
    _add(p, "bottles box", _box(-150, 150, -80, 0, 1100, 1500), "pou_green")
    for x in (-70, 70):
        _add(p, "bottles", _cyl(x, -55, 1180, 45, 220), "pou_white")
    _cross(p, 0, -80, 1440, 90, "pou_white")
    return p


def board_parts(role: str) -> dict:
    """A PPE board on two posts, 1,300 mm wide, its face 60 mm in front of y = 0: what it carries depends on its role."""
    p: dict = {}
    for x in (-600, 600):
        _add(p, "board posts", _box(x - 25, x + 25, -25, 25, 0, 2100), "galv")
    _add(p, "board", _box(-650, 650, -60, -40, 900, 2050), "pou_board")
    coat = {"entrance": "pou_coat", "powder_clean": "pou_coat", "machining": None, "hood": None}.get(role)
    n_coats = {"entrance": 6, "powder_clean": 6}.get(role, 0)
    for i in range(n_coats):
        x = -560 + i * 95
        _add(p, "coat hooks", _cyl(x, -60, 1820, 8, 70, d=(0, -1, 0)), "pou_steel")
        _add(p, "coats", _box(x - 38, x + 38, -150, -60, 1050, 1800), coat)
    # dispensers: glasses (clear), gloves (three blue boxes), earplugs (orange) on the right half
    if role in ("entrance", "powder_clean", "machining"):
        _add(p, "glasses dispenser", _box(60, 300, -140, -60, 1500, 1750), "pou_clear")
        for i in range(3):
            _add(p, "glove boxes", _box(330 + i * 95, 410 + i * 95, -190, -60, 1520, 1650), "pou_blue")
    if role == "machining":
        _add(p, "earplug dispenser", _box(-300, -120, -160, -60, 1450, 1720), "pou_orange")
        _add(p, "cut gloves", _box(-560, -360, -110, -60, 1400, 1750), "pou_black")
    if role in ("entrance", "powder_clean"):
        _add(p, "first aid cabinet", _box(60, 420, -170, -60, 1050, 1400), "pou_white")
        _cross(p, 240, -170, 1225, 150)
    if role == "entrance":
        _add(p, "aed cabinet", _box(450, 640, -200, -60, 1050, 1400), "pou_white")
        _add(p, "aed heart", _box(500, 590, -202, -200, 1180, 1270), "pou_red")
    if role == "powder_clean":
        _add(p, "esd tester", _box(450, 620, -140, -60, 1150, 1350), "pou_yellow")
        _add(p, "esd foot plate", _box(380, 690, -560, -100, 0, 20), "pou_yellow")
        _add(p, "burn kit", _box(450, 620, -160, -60, 1400, 1480), "pou_red")
    if role in ("entrance", "powder_clean"):
        _diamond_704(p, -300, -62, 1960, 300)
        _add(p, "ppe sign", _box(80, 620, -62, -60, 1800, 2000), "pou_blue")
    if role == "machining":
        _add(p, "ppe sign", _box(-560, 600, -62, -60, 1800, 2000), "pou_blue")
    return p


def wallboard_parts() -> dict:
    """The fume hood's splash board on its side panel, 600 x 600 mm, 1.2-1.8 m up: goggles, a face shield, a chemical
    apron, long-cuff gloves."""
    p: dict = {}
    _add(p, "hood board", _box(-300, 300, -25, 0, 1200, 1800), "pou_board")
    _add(p, "face shield", _box(-260, -120, -90, -25, 1550, 1760), "pou_clear")
    _add(p, "goggles", _box(-90, 60, -80, -25, 1600, 1700), "pou_clear")
    _add(p, "apron", _box(80, 260, -60, -25, 1240, 1760), "pou_blue")
    return p


def esd_parts() -> dict:
    """The dirty-side ESD point: a coat stand of 4 hooks on a 760 mm frame with black ESD coats (yellow badges), a lidded
    static-dissipative glove bin, the wrist-strap coil to its ground plate, a NO WATER / NO COMPRESSED AIR sign."""
    p: dict = {}
    _add(p, "esd frame", _box(-380, 380, -60, -20, 1700, 1740), "pou_steel")
    for x in (-360, 360):
        _add(p, "esd frame", _box(x - 20, x + 20, -60, -20, 0, 1740), "pou_steel")
        _add(p, "esd frame", _box(x - 20, x + 20, -420, 0, 0, 30), "pou_steel")
    for i, x in enumerate((-270, -90, 90, 270)):
        _add(p, "esd coats", _box(x - 70, x + 70, -170, -60, 900, 1690), "pou_esd")
        _add(p, "esd badges", _box(x + 10, x + 50, -172, -170, 1450, 1500), "pou_badge")
    _add(p, "glove bin", _cyl(0, -380, 0, 160, 520), "pou_black")
    _add(p, "glove bin lid", _cyl(0, -380, 520, 168, 30), "pou_black")
    _add(p, "ground plate", _box(250, 370, -500, -400, 0, 8), "pou_steel")
    _add(p, "strap coil", _cyl(310, -450, 8, 22, 900), "pou_red")
    _add(p, "esd sign", _box(-250, 250, -22, -20, 1760, 1960), "pou_yellow")
    return p


def spill_parts(role: str) -> dict:
    """A 20 gal spill kit: a wheeled drum, yellow for chemicals, grey-green for oil, red lid for metal powder (non-
    sparking scoop, dustpan and brush, conductive bags)."""
    p: dict = {}
    body = {"spill_chem": "pou_yellow", "spill_oil": "pou_green", "spill_powder": "pou_board"}[role]
    _add(p, "spill drum", _cyl(0, -310, 40, 260, 620), body)
    _add(p, "spill lid", _cyl(0, -310, 660, 272, 40), "pou_red" if role == "spill_powder" else body)
    for x in (-180, 180):
        _add(p, "spill wheels", _cyl(x, -310, 0, 40, 40), "pou_black")
    return p


def sand_parts() -> dict:
    """A covered dry-sand bin, 800 x 480 x 560 mm, red, its lid shut, a long non-sparking (aluminium) shovel on its
    side: dry sand finer than 20 mesh, for small metal fires (facility/zoning-and-safety.md)."""
    p: dict = {}
    _add(p, "sand bin", _box(-400, 400, -480, 0, 0, 560), "pou_red")
    _add(p, "sand lid", _box(-410, 410, -490, 10, 560, 590), "pou_red")
    _add(p, "sand label", _box(-250, 250, -492, -490, 300, 480), "pou_white")
    _add(p, "shovel", _cyl(-430, -240, 80, 15, 1300, d=(0, 0.25, 1.0)), "pou_steel")
    return p


def estop_parts(post: bool = True) -> dict:
    """An emergency-stop station: a yellow box with a 40 mm red mushroom, 1.2 m up, on a strut post (or a wall)."""
    p: dict = {}
    if post:
        _add(p, "estop post", _box(-21, 21, -21, 21, 0, 1500), "galv")
        _add(p, "estop post", _box(-100, 100, -100, 100, 0, 10), "galv")
    _add(p, "estop box", _box(-45, 45, -100, -21, 1150, 1270), "pou_yellow")
    _add(p, "estop button", _cyl(0, -100, 1210, 22, 30, d=(0, -1, 0)), "pou_red")
    _add(p, "estop sign", _box(-70, 70, -23, -21, 1300, 1420), "pou_red")
    return p


def mat_parts() -> dict:
    p: dict = {}
    _add(p, "tacky mat", _box(-MAT["w"] / 2, MAT["w"] / 2, -MAT["l"] / 2, MAT["l"] / 2, 0.0, 4.0), "pou_mat")
    return p


def crossing_parts() -> dict:
    """A pedestrian crossing across the 3 m aisle: white stripes 300 mm wide, 1.2 m long, 300 mm apart, and a solid line
    at each edge."""
    p: dict = {}
    w = 1200.0
    y0, y1 = AISLE[2], AISLE[3]
    yc = (y0 + y1) / 2
    n = int((y1 - y0) // 600)
    for k in range(n):
        y = y0 + 150 + k * 600
        _add(p, "crossing", _box(-w / 2, w / 2, y - yc, y - yc + 300, 0.0, 3.0), "pou_tape_w")
    return p


def props(kind, role=None) -> dict:
    if kind == "g1902":
        return {**SO.shower_parts("lab"), **SO.mixer_parts()}
    return {"sink": sink_parts, "bottles": bottles_parts, "wallboard": wallboard_parts, "esd": esd_parts,
            "sand": sand_parts, "mat": mat_parts, "crossing": crossing_parts}.get(kind, lambda: None)() or \
        {"board": lambda: board_parts(role), "spill": lambda: spill_parts(role), "estop": lambda: estop_parts(True),
         "wallestop": lambda: estop_parts(False)}[kind]()


def floor_parts() -> dict:
    """{name: (PolyData, material)}, world: every unit of WATER and item of ITEMS where it stands, turned to its face.
    The hoods' G1902s are safety_other's and aren't drawn again (the ICP-MS hood's only goes in with the station:
    ICPMS_ON_FLOOR); the east end's is drawn here."""
    from scene import T
    out: dict = {}
    cache: dict = {}
    entries = [(k, v[0], v[1], v[2], v[3], None) for k, v in WATER.items()]
    entries += [(k, v[0], v[1], v[2], v[3], v[5]) for k, v in ITEMS.items()]
    for key, kind, x, y, face, role in entries:
        if key in ("fume hood", "ICP-MS hood"):
            continue
        ck = (kind, role)
        if ck not in cache:
            cache[ck] = props(kind, role)
        if kind == "crossing":
            M = T((x, (AISLE[2] + AISLE[3]) / 2, 0.0))
        else:
            M = T((x, y, 0.0)) @ SO._rot(face)
        for name, (mesh, mat) in cache[ck].items():          # the material in the name: a spill drum's colour
            S._add(out, f"{kind} {name} {mat}", mesh.transform(M, inplace=False), mat)     # depends on its role
        if kind == "g1902":                    # its hot and cold feeds, as safety_other draws them
            pv = S._pv()
            z0 = 2560.0 + SO.MIXER["cab"][1] + 300.0
            feeds = [pv.Cylinder(center=(x_, 0.0, (z0 + SO.ROOF_Z) / 2), direction=(0, 0, 1), radius=17.0,
                                 height=SO.ROOF_Z - z0, resolution=12).triangulate() for x_ in (-90.0, 90.0)]
            S._add(out, "g1902 supply", S._merge(feeds).transform(M, inplace=False), "galv")
    # the safety batch (PR #318, 2026-12-01): the 17 placements files of PRs #470-#487, settled into one registry
    # (point_of_use_batch.ENTRIES and ZONES); VLAB_SAFETY_BATCH=0 leaves them out
    import point_of_use_batch as PB
    out.update(PB.floor_parts())
    return out


def floor_meshes() -> dict:
    """{name: (PolyData, rgb, specular)} for setup_lab.build, merged by material and cached on this file and the two it
    builds on."""
    import hashlib
    import pickle
    cache = HERE / ".cache"
    cache.mkdir(exist_ok=True)
    h = hashlib.sha256(b"".join((HERE / f).read_bytes() for f in ("point_of_use.py", "safety_other.py", "safety.py",
                                                                   "point_of_use_batch.py",
                                                                   "safety/electrical_plan.py"))).hexdigest()[:16]
    # round 21: the bond plates' material is in the name too. point_of_use_batch.PLATE_MAT comes from POU_PLATE_MAT, so
    # without it an audit run with the old plates left a cache that every later run on the same runner read as today's
    import point_of_use_batch as PB
    plates = "" if PB.PLATE_MAT == "sb_plate" else f"_{PB.PLATE_MAT}"
    path = cache / (f"point_of_use_floor_{h}_{int(SO.ICPMS_ON_FLOOR)}"
                    f"_{os.environ.get('VLAB_SAFETY_BATCH', '1')}{plates}.pkl")
    if path.exists():
        return pickle.loads(path.read_bytes())
    by: dict = {}
    for name, (mesh, mat) in floor_parts().items():
        by.setdefault(mat, []).append(mesh)
    out = {}
    for mat, ms in by.items():
        m = S._merge(ms).clean().triangulate()
        out[f"pou {mat}"] = (m, S.colour(mat), S.MATS[mat][4])
    path.write_bytes(pickle.dumps(out))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="?", default="report")
    a = ap.parse_args()
    import point_of_use_render as PR
    PR.main(a.what)
