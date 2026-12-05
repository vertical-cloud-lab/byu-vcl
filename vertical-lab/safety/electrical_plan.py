"""Electrical safety on PR #318's lab floor: where the panels go, the working space in front of each (NEC 110.26),
the GFCI points near water, the EPO stations and the MiR charging area. Draws the plan, checks that nothing parks in
a working space, and writes the placements list.

byu-vcl #466 (for #303, PR #318). Everything here is ours: positions are proposals drawn on the floor plan that
`setup_lab.py fit` last measured, not an electrical design. The write-up is `electrical-safety.md` beside this file.

Standard library only, so it runs without the repo's 3-D stack. It reads the committed plan data:
  ../out/tray_plan.json      machines, docks (MiR250 dock poses, pivot spots), the aisle
  ../out/safety.json         the Class D units (safety.py)
  ../out/safety_other.json   the ordinary extinguishers, the showers, the O2 monitors (safety_other.py)
  ../out/floor_cleaning.json the powder zones (floor_cleaning.py)
and writes
  out/electrical_plan.svg, out/electrical_plan.json, placements/electrical-safety.tsv

    python3 vertical-lab/safety/electrical_plan.py
    google-chrome --headless=new --hide-scrollbars --window-size=1700,1300 \
        --screenshot=vertical-lab/safety/out/electrical_plan.png file://$PWD/vertical-lab/safety/out/electrical_plan.svg
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
VL_OUT = HERE.parent / "out"
IN_MM = 25.4

# ---------------------------------------------------------------------------------------------------- the rules
# NEC 2023 Table 110.26(A)(1) (OSHA 1910.303(g)(1) Table S-1 is the same): depth of working space by voltage to
# ground and condition. 1: exposed live parts on one side, nothing live or grounded on the other; 2: grounded parts
# on the other side (concrete, a steel frame); 3: exposed live parts on both sides.
DEPTH_IN = {"0-150": {1: 36, 2: 36, 3: 36}, "151-600": {1: 36, 2: 42, 3: 48}}
WIDTH_MIN_IN = 30          # 110.26(A)(2): the width of the equipment or 30 in, whichever is greater
HEIGHT_MIN_IN = 78         # 110.26(A)(3): 6.5 ft, or the equipment's height
GFCI_SINK_IN = 72          # 210.8(B): receptacles within 6 ft of a sink's bowl (and of a shower stall)
CHARGER_CLEAR_IN = 36      # IFC 2024 309.3: combustible storage 3 ft from battery chargers
CHARGER_EXT_FT = 20        # IFC 2024 309.5: a 4-A:20-B:C extinguisher within 20 ft of the charger
PAIL_EXIT_IN = 60          # IFC 2024 320.4.1: battery containers 5 ft from exits

# ---------------------------------------------------------------------------------------------------- the floor
TP = json.loads((VL_OUT / "tray_plan.json").read_text())["floor"]
MACHINES = {k: tuple(v) for k, v in TP["machines"].items()}            # (x0, x1, y0, y1) mm
DOCKS = TP["docks"]
AISLE = tuple(TP["aisle_mm"])
# warehouse.RACKS: (x0, y0, bays, along), RACK bay 2743, depth 1067, backs to the wall
RACK_BAY, RACK_D = 2743.0, 1067.0
RACKS = {"rack W": (-12900.0, -12900.0 + RACK_D, -9200.0, -9200.0 + 5 * RACK_BAY),
         "rack E": (12900.0 - RACK_D, 12900.0, -9200.0, -9200.0 + 5 * RACK_BAY)}
# rack N: eight bays from x -11000 at y 2800. Bays 5 and 6 (x -28 to 5458), behind the two Shuttles, become the
# electrical bay (ours); the frame at x -28 stays, with safety_other's ABC unit on it.
RN_X0, RN_Y0 = -11000.0, 2800.0
WALL_N = RN_Y0 + RACK_D                     # 3867: the north wall, behind rack N
BAY_X = (RN_X0 + 4 * RACK_BAY, RN_X0 + 6 * RACK_BAY)      # (-28, 5458)
RACKS["rack N, bays 1-4"] = (RN_X0, BAY_X[0], RN_Y0, WALL_N)
RACKS["rack N, bays 7-8"] = (BAY_X[1], RN_X0 + 8 * RACK_BAY, RN_Y0, WALL_N)

MIR_L, MIR_W, MIR_UNIT = 800.0, 580.0, 208.5             # props.MIR; safety.json mir.beside_mm (the Class D unit)
R_PIVOT = 499.0                                          # safety.json mir.r_unit
CHARGER_X = [-1500.0, -300.0, -3100.0]                   # warehouse.CHARGERS, then floor_cleaning.BAY (unit 3)
Y_FACE_S = -6238.0
CHARGER_PLATE = [(x - 311.0, x + 311.0, Y_FACE_S - 487.0, Y_FACE_S) for x in CHARGER_X]   # W.CHARGER W, D_plate
CHARGER_PARK = [(x, Y_FACE_S + 20.0 + MIR_L / 2, -90.0) for x in CHARGER_X]               # W.charger_pose

SAFETY = json.loads((VL_OUT / "safety.json").read_text())["places"]
SAFETY_OTHER = json.loads((VL_OUT / "safety_other.json").read_text())["places"]
ZONES = {k: tuple(v["rect_mm"]) for k, v in
         json.loads((VL_OUT / "floor_cleaning.json").read_text())["coverage"]["zones"].items()}
ZONES = {k: v for k, v in ZONES.items() if k != "aisle"}  # the aisle is drawn as itself


def mir_rect(x, y, heading_deg, unit=True):
    """A MiR250's plan rectangle at a pose, with its Class D unit on the aisle side (grown symmetrically: the side
    flips with the heading)."""
    a = math.radians(heading_deg)
    along = abs(math.cos(a)) > 0.5
    hl, hw = MIR_L / 2, MIR_W / 2 + (MIR_UNIT if unit else 0.0)
    return (x - hl, x + hl, y - hw, y + hw) if along else (x - hw, x + hw, y - hl, y + hl)


# ---------------------------------------------------------------------------------------------------- the gear (ours)
# (key, label, plan rect (x0, x1, y0, y1), face '+y' / '-y' / '+x' / '-x', volts to ground class, condition,
#  height mm, what it is). Faces point at the working space.
YF = WALL_N - 150.0                                      # strut 150 mm off the wall (and a transformer's 6 in)
GEAR = [
    ("T1", "T1 480-208Y/120 V, 112.5 kVA", (250.0, 1114.0, YF - 711.0, YF), "-y", "151-600", 2, 1270.0,
     "ventilated dry-type transformer on a 100 mm pad, about 34 x 28 x 50 in (ours, typical)"),
    ("LP-N", "LP-N 208Y/120 V (2 sections)", (1400.0, 2416.0, YF - 146.0, YF), "-y", "0-150", 1, 1830.0,
     "panelboards for the docks, both Shuttles, the plant and the north row: about 60 poles"),
    ("LP-S", "LP-S 208Y/120 V", (2700.0, 3208.0, YF - 146.0, YF), "-y", "0-150", 1, 1830.0,
     "panelboard for the south row: the EDM, the Instrons, the chargers, the hood, the DED"),
    ("T2", "T2 480-400Y/230 V, 112.5 kVA", (3500.0, 4364.0, YF - 711.0, YF), "-y", "151-600", 2, 1270.0,
     "for the rePowder now (about 30 kVA), the EOS and the Meltio cell later (about 110 kVA, needs.md)"),
    ("PP-4", "PP-4 400Y/230 V", (4650.0, 5158.0, YF - 146.0, YF), "-y", "151-600", 2, 1830.0,
     "panelboard for the 400 V machines"),
    # #318's own: each Shuttle's 208 V feed ends at a disconnect on its back (setup_lab.utilities, round 14), drawn
    # at 2390-2850 mm; the proposal lowers it so its handle is at about 1.5 m (NEC 404.8(A)).
    ("DS-1", "Shuttle 1 disconnect", (740.0, 1060.0, 1562.0, 1702.0), "+y", "0-150", 1, 460.0,
     "#318's box on Shuttle 1's back, at x 900"),
    ("DS-2", "Shuttle 2 disconnect", (4370.0, 4690.0, 1562.0, 1702.0), "+y", "0-150", 1, 460.0,
     "#318's box on Shuttle 2's back, at x 4530"),
]


def working_space(rect, face, volts, cond):
    x0, x1, y0, y1 = rect
    d = DEPTH_IN[volts][cond] * IN_MM
    w = max(WIDTH_MIN_IN * IN_MM, (x1 - x0) if face in "+y-y" else (y1 - y0))
    if face in ("-y", "+y"):
        cx = (x0 + x1) / 2
        return (cx - w / 2, cx + w / 2, y0 - d, y0) if face == "-y" else (cx - w / 2, cx + w / 2, y1, y1 + d)
    cy = (y0 + y1) / 2
    return (x1, x1 + d, cy - w / 2, cy + w / 2) if face == "+x" else (x0 - d, x0, cy - w / 2, cy + w / 2)


# EPO stations, GFCI points, the battery pail and an ABC unit for the chargers: (key, label, (x, y), note)
EPO = [("EPO-W", "EPO, west end", (-11300.0, -2200.0), "on a post at the aisle's west end, the button 48 in up"),
       ("EPO-E", "EPO, east end", (11350.0, -2200.0), "on a post at the aisle's east end, the button 48 in up")]
JB_N, JB_S = -862.0 - 60.0, -6838.0 + 60.0               # setup_lab.utilities: the junction boxes' y, north and south
GFCI = [("G-charg", "chargers' box", (-900.0, JB_S), "the chargers' junction box: 1.4 m from the hood's shower"),
        ("G-hood", "hood's box", (900.0, JB_S), "the fume hood's junction box: 0.7 m from its shower"),
        ("G-edm", "EDM's box", (6600.0, JB_S), "over the wire EDM's front, where its work tank is (ours)"),
        ("G-plant", "plant box", (1815.0, 1900.0), "new: the chiller, compressor and N2 generator in the Shuttles' gap"),
        ("G-icp", "ICP-MS station", (10400.0, -6000.0), "the station's own receptacles, when it goes in")]
WATER = [("shower, fume hood", (450.0, -7300.0)), ("shower, ICP-MS", (11015.0, -5750.0)),
         ("chiller (ThermoFlex 900)", (1815.0, 1460.0))]
PAIL = ("PAIL", "battery pail", (-2300.0, -7750.0), "spent and damaged lithium cells (notes/waste.md)")
ABC_C = ("ABC-C", "ABC for the chargers", (-2300.0, -12150.0),
         "a 4-A:80-B:C unit like safety_other's B456, within 20 ft of the chargers")


# ---------------------------------------------------------------------------------------------------- geometry
def overlap(a, b, m=0.0):
    return a[0] < b[1] + m and b[0] < a[1] + m and a[2] < b[3] + m and b[2] < a[3] + m


def rect_dist(a, b):
    dx = max(b[0] - a[1], a[0] - b[1], 0.0)
    dy = max(b[2] - a[3], a[2] - b[3], 0.0)
    return math.hypot(dx, dy)


def pt_rect_dist(p, r):
    return rect_dist((p[0], p[0], p[1], p[1]), r)


def circle_hits_rect(c, r, rect):
    return pt_rect_dist(c, rect) < r


def obstacles():
    """Everything that stands or parks on the floor: (name, rect, kind)."""
    obs = []
    for k, r in MACHINES.items():
        obs.append((k, r, "machine"))
    for k, r in RACKS.items():
        obs.append((k, r, "rack"))
    for k, d in DOCKS.items():
        x, y, hdg = d["dock"]
        obs.append((f"MiR250 docked at {k}", mir_rect(x, y, hdg), "parked"))
    for i, (x, y, hdg) in enumerate(CHARGER_PARK):
        obs.append((f"MiR250 on charger {i}", mir_rect(x, y, hdg), "parked"))
    for p in SAFETY + SAFETY_OTHER:
        obs.append((f"{p['kind']} ({p['station']})", tuple(p["solid"]), "safety asset"))
    return obs


def check():
    obs = obstacles()
    res = {"gear": {}, "rules": {"depth_in": DEPTH_IN, "width_min_in": WIDTH_MIN_IN, "height_min_in": HEIGHT_MIN_IN,
                                 "source": "NEC 2023 110.26(A)(1)-(3), (B); OSHA 1910.303(g)(1)(i)-(ii), Table S-1"}}
    spaces = {}
    for key, label, rect, face, volts, cond, h, what in GEAR:
        ws = working_space(rect, face, volts, cond)
        spaces[key] = ws
        hits = [n for n, r, kind in obs if overlap(ws, r)]
        pivots = [k for k, d in DOCKS.items() if circle_hits_rect(d["pivot"], R_PIVOT, ws)]
        lanes = []
        for k, d in DOCKS.items():
            (x, y, _), (px, py) = d["dock"], d["pivot"]
            lane = (min(x, px), max(x, px), y - MIR_W / 2, y + MIR_W / 2)
            if overlap(ws, lane):
                lanes.append(k)
        zones = [z for z, r in ZONES.items() if overlap(rect, r)]
        res["gear"][key] = dict(label=label, rect_mm=[round(v) for v in rect], face=face, volts_to_ground=volts,
                                condition=cond, depth_mm=round(DEPTH_IN[volts][cond] * IN_MM),
                                working_space_mm=[round(v) for v in ws], what=what, parked_or_standing_in_it=hits,
                                pivot_spots_in_it=pivots, approach_lanes_through_it=lanes,
                                gear_in_a_powder_zone=zones, aisle=overlap(ws, AISLE),
                                ok=not hits and not pivots and not zones)
    # the Shuttles' disconnects: #318 draws the box at 2390-2850 mm, its handle above NEC 404.8(A)'s 2.0 m
    res["disconnect_height"] = dict(drawn_mm=[2390, 2850], handle_max_mm=2000, proposed_handle_mm=1500,
                                    source="setup_lab.utilities (round 14): z_end 2650, the box z_end - 260 to "
                                           "z_end + 200; NEC 2023 404.8(A)")
    # GFCI: each point's distance to each water source
    res["gfci"] = {}
    for key, label, p, note in GFCI:
        near = {w: round(math.hypot(p[0] - q[0], p[1] - q[1])) for w, q in WATER}
        res["gfci"][key] = dict(label=label, at_mm=list(p), note=note, to_water_mm=near,
                                within_6ft=[w for w, d in near.items() if d <= GFCI_SINK_IN * IN_MM])
    # the hood's shower against the chargers
    sh = next(p for p in SAFETY_OTHER if p["kind"] == "shower" and p["station"] == "fumehood")
    head = (sh["at"][0], sh["at"][1] + 24 * IN_MM)              # the head 24 in from the pipe, towards the aisle
    spray = (head[0] - 16 * IN_MM, head[0] + 16 * IN_MM, head[1] - 16 * IN_MM, head[1] + 16 * IN_MM)
    res["shower_vs_chargers"] = {
        f"charger {i}": dict(plate_mm=round(rect_dist(spray, CHARGER_PLATE[i])),
                             parked_mir_mm=round(rect_dist(spray, mir_rect(*CHARGER_PARK[i], unit=False))))
        for i in range(len(CHARGER_X))}
    res["shower_vs_chargers"]["spray_square_mm"] = [round(v) for v in spray]
    res["shower_vs_chargers"]["note"] = ("the 32 in spray square round the head, 24 in from the pipe (safety_other); "
                                         "the parked MiR250's body only: its Class D unit rides on its far side")
    # the charging area: 3 ft round each plate, what stands in it
    res["charging_area"] = {}
    for i, plate in enumerate(CHARGER_PLATE):
        halo = (plate[0] - CHARGER_CLEAR_IN * IN_MM, plate[1] + CHARGER_CLEAR_IN * IN_MM,
                plate[2] - CHARGER_CLEAR_IN * IN_MM, plate[3])
        inside = [n for n, r, kind in obs if kind in ("machine", "safety asset", "rack") and overlap(halo, r)
                  and not n.startswith("charger")]
        res["charging_area"][f"charger {i}"] = dict(halo_mm=[round(v) for v in halo], in_it=inside)
    # the battery pail and the ABC unit for the chargers
    px, py = PAIL[2]
    res["pail"] = dict(at_mm=[px, py], to_chargers_mm=[round(pt_rect_dist((px, py), r) - 150) for r in CHARGER_PLATE],
                       to_parked_mirs_mm=[round(pt_rect_dist((px, py), mir_rect(*c)) - 150) for c in CHARGER_PARK],
                       hits=[n for n, r, kind in obs if circle_hits_rect((px, py), 150 + 30, r)],
                       min_to_charger_mm=round(CHARGER_CLEAR_IN * IN_MM))
    ax_, ay_ = ABC_C[2]
    class_d = [tuple(p["at"]) for p in SAFETY if p["kind"] in ("b570", "680r")]
    res["abc_for_chargers"] = dict(
        at_mm=[ax_, ay_],
        to_chargers_m=[round(pt_rect_dist((ax_, ay_), r) / 1000, 2) for r in CHARGER_PLATE],
        max_m=round(CHARGER_EXT_FT * 12 * IN_MM / 1000, 2),
        nearest_class_d_m=round(min(math.hypot(ax_ - x, ay_ - y) for x, y in class_d) / 1000, 2),
        hits=[n for n, r, kind in obs if circle_hits_rect((ax_, ay_), 150, r)],
        note="straight lines; safety_other.abc_check's walking rules (3 m from every Class D unit, and a Class D unit "
             "nearer by 3 m at every powder station) still have to be run on it")
    abcs = [tuple(p["at"]) for p in SAFETY_OTHER if p["kind"] == "abc"]
    res["abc_now"] = {f"charger {i}": round(min(pt_rect_dist(a, r) for a in abcs) / 1000, 2)
                      for i, r in enumerate(CHARGER_PLATE)}
    res["abc_now_note"] = "metres from each charger's plate to the nearest of safety_other's three B456 units"
    res["epo"] = {k: dict(at_mm=list(p), note=n, hits=[o for o, r, kind in obs if circle_hits_rect(p, 150, r)])
                  for k, _, p, n in EPO}
    res["ok"] = all(g["ok"] for g in res["gear"].values())
    return res, spaces


# ---------------------------------------------------------------------------------------------------- the drawing
INK, INK2, MUTED, SURF = "#191919", "#666666", "#9c9c9c", "#ffffff"
BLUE, ORANGE, AQUA, YELLOW, VIOLET, CRIT = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#dc3c3d"
ML, MT = 30, 74
MAIN = dict(x0=-13200.0, x1=13200.0, y0=-12800.0, y1=4700.0, s=1 / 16.0, ox=ML, oy=MT)
MAIN_H = (MAIN["y1"] - MAIN["y0"]) * MAIN["s"]
INSET = dict(x0=-700.0, x1=5900.0, y0=1250.0, y1=4050.0, s=1 / 4.4, ox=ML + 40, oy=MT + MAIN_H + 64)
INSET_H = (INSET["y1"] - INSET["y0"]) * INSET["s"]
W_PX = int((MAIN["x1"] - MAIN["x0"]) * MAIN["s"]) + 2 * ML
H_PX = int(MT + MAIN_H + 64 + INSET_H + 40 + 150)
GAP_UNITS = {"N2 gen.": (305.0, 406.0, 200.0), "compressor": (450.0, 450.0, 660.0), "chiller": (420.0, 600.0, 1160.0)}


def px(v, x, y):
    return v["ox"] + (x - v["x0"]) * v["s"], v["oy"] + (v["y1"] - y) * v["s"]


def clip(v, r):
    return (max(r[0], v["x0"]), min(r[1], v["x1"]), max(r[2], v["y0"]), min(r[3], v["y1"]))


def rect_svg(v, r, fill, stroke, sw=1.0, extra=""):
    r = clip(v, r)
    if r[0] >= r[1] or r[2] >= r[3]:
        return ""
    x0, y0 = px(v, r[0], r[3])
    return (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{(r[1] - r[0]) * v["s"]:.1f}" '
            f'height="{(r[3] - r[2]) * v["s"]:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def text(x, y, s, size=11, color=INK, anchor="middle", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="DejaVu Sans, Arial, sans-serif">{s}</text>')


NAMES = {"vlm": "Shuttle 1", "vlm2": "Shuttle 2", "repowder": "rePowder", "aconity": "Aconity MIDI",
         "packaging": "packaging", "glovebox": "glovebox", "instron_floor": "68FM-100", "instron_small": "68SC-2",
         "fumehood": "hood", "ded": "DED", "wire_edm": "wire EDM", "eos_m400": "EOS M 400-4",
         "meltio_cell": "Meltio cell", "sieve_cell": "sieve", "machining": "machining cell",
         "powder_point": "powder point"}


def scene(v, res, spaces, inset=False):
    o = []
    step = 500 if inset else 1000
    xs = range(int(v["x0"] // step) + 1, int(v["x1"] // step) + 1)
    ys = range(int(v["y0"] // step) + 1, int(v["y1"] // step) + 1)
    for g in xs:
        x, _ = px(v, g * step, 0)
        o.append(f'<line x1="{x:.1f}" y1="{v["oy"]}" x2="{x:.1f}" y2="{v["oy"] + (v["y1"] - v["y0"]) * v["s"]:.1f}" '
                 f'stroke="#f0efec" stroke-width="0.7"/>')
    for g in ys:
        _, y = px(v, 0, g * step)
        o.append(f'<line x1="{v["ox"]}" y1="{y:.1f}" x2="{v["ox"] + (v["x1"] - v["x0"]) * v["s"]:.1f}" y2="{y:.1f}" '
                 f'stroke="#f0efec" stroke-width="0.7"/>')
    o.append(rect_svg(v, (v["x0"], v["x1"], v["y0"], v["y1"]), "none", "#d9d8d3", 1.0))
    if not inset:
        o.append(rect_svg(v, AISLE, "none", MUTED, 1.0, 'stroke-dasharray="6 4"'))
        ax, ay = px(v, AISLE[0] + 150, (AISLE[2] + AISLE[3]) / 2)
        o.append(text(ax, ay, "aisle, 3.0 m", 11, INK2, "start"))
        for z, r in ZONES.items():
            o.append(rect_svg(v, r, "url(#powder)", MUTED, 0.6, 'stroke-dasharray="2 3"'))
    for k, r in RACKS.items():
        o.append(rect_svg(v, r, "#eef0f4", "#b8bec9", 0.8))
    bx0, by0 = px(v, BAY_X[0], WALL_N)
    bx1, _ = px(v, BAY_X[1], WALL_N)
    o.append(f'<line x1="{bx0:.1f}" y1="{by0:.1f}" x2="{bx1:.1f}" y2="{by0:.1f}" stroke="{INK2}" stroke-width="3"/>')
    if inset:
        o.append(text((bx0 + bx1) / 2, by0 - 7, "north wall: rack N's bays 5 and 6 (x -28 to 5458) become the "
                      "electrical bay", 12, INK2))
    for k, r in MACHINES.items():
        if k.startswith("charger"):
            continue
        o.append(rect_svg(v, r, "#f4f3ef", "#8d8a80", 0.9))
        if k in NAMES:
            c = clip(v, r)
            if c[0] < c[1] and c[2] < c[3]:
                cx, cy = px(v, (c[0] + c[1]) / 2, (c[2] + c[3]) / 2)
                o.append(text(cx, cy + 4, NAMES[k], 12 if inset else 10.5, INK2))
    if inset:                                    # the plant in the gap, the overhead tray and argon line
        for nm, (w, d, y0) in GAP_UNITS.items():
            o.append(rect_svg(v, (1815 - w / 2, 1815 + w / 2, y0, y0 + d), "#f4f3ef", "#8d8a80", 0.8))
        cx, cy = px(v, 1815, 1460)
        o.append(text(cx, cy + 4, "chiller", 10, INK2))
        for y, lab in ((1812.0, "north cable tray overhead, 4.3 m"), (2042.0, "argon line overhead, 4.15 m")):
            a, b = px(v, v["x0"], y)
            c, _ = px(v, v["x1"], y)
            o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{b:.1f}" stroke="{MUTED}" '
                     f'stroke-width="1" stroke-dasharray="10 5"/>')
            o.append(text(c - 6, b - 4, lab, 10, INK2, "end"))
    for k, d in DOCKS.items():
        x, y, hdg = d["dock"]
        o.append(rect_svg(v, mir_rect(x, y, hdg, unit=False), "none", "#8d8a80", 0.8, 'stroke-dasharray="3 2"'))
    for p in SAFETY + SAFETY_OTHER:
        o.append(rect_svg(v, tuple(p["solid"]), "#d9d8d3", "#8d8a80", 0.6))
    if inset:
        cx, cy = px(v, -28, 2700)
        o.append(text(cx - 10, cy + 4, "ABC unit on rack N's frame", 10, INK2, "end"))
    for w, (x, y) in WATER:
        if not (v["x0"] <= x <= v["x1"] and v["y0"] <= y <= v["y1"]):
            continue
        cx, cy = px(v, x, y)
        if not inset:
            o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{GFCI_SINK_IN * IN_MM * v["s"]:.1f}" fill="{AQUA}" '
                     f'fill-opacity="0.06" stroke="{AQUA}" stroke-width="1.2" stroke-dasharray="5 3"/>')
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{AQUA}"/>')
    if not inset:
        for i, plate in enumerate(CHARGER_PLATE):
            halo = res["charging_area"][f"charger {i}"]["halo_mm"]
            o.append(rect_svg(v, halo, ORANGE, ORANGE, 1.0, 'fill-opacity="0.08" stroke-dasharray="4 3"'))
            o.append(rect_svg(v, plate, ORANGE, "#b34d14", 1.0, 'fill-opacity="0.55"'))
            o.append(rect_svg(v, mir_rect(*CHARGER_PARK[i], unit=False), "none", ORANGE, 1.0,
                              'stroke-dasharray="3 2"'))
        cx, cy = px(v, -2150, -7000)
        o.append(text(cx, cy + 12, "MiR chargers: 3 ft kept clear", 10.5, INK))
        sq = res["shower_vs_chargers"]["spray_square_mm"]
        o.append(rect_svg(v, sq, "none", AQUA, 1.6))
        d1 = res["shower_vs_chargers"]["charger 1"]
        sx, sy = px(v, 200, -7700)
        o.append(text(sx, sy + 10, f"hood's shower: its spray square is {d1['plate_mm']} mm from charger 1", 10.5,
                      INK, "start", "bold"))
        o.append(text(sx, sy + 24, f"and {d1['parked_mir_mm']} mm from the MiR250 charging there", 10.5, INK,
                      "start", "bold"))
    for key, ws in spaces.items():
        o.append(rect_svg(v, ws, "url(#nopark)", CRIT, 1.0))
    for key, label, rect, face, volts, cond, h, what in GEAR:
        o.append(rect_svg(v, rect, BLUE, "#174f8f", 1.0))
        if not inset:
            continue
        g = res["gear"][key]
        ws = spaces[key]
        cx, _ = px(v, (rect[0] + rect[1]) / 2, 0)
        if key.startswith("DS"):
            _, ty = px(v, 0, rect[2])
            o.append(text(cx, ty + 14, f"{key}: #318's disconnect", 11, INK, "middle", "bold"))
            _, ty = px(v, 0, ws[2] + 260)
            o.append(text(cx, ty, f"36 in ({g['depth_mm']} mm)", 11, INK, "middle", "bold"))
        else:
            _, ty = px(v, 0, ws[2])
            o.append(text(cx, ty + 14, key, 12, INK, "middle", "bold"))
            o.append(text(cx, ty + 28, f"{round(g['depth_mm'] / IN_MM)} in ({g['depth_mm']} mm)", 11, INK))
    if inset:
        key, label, (x, y), note = GFCI[3]
        cx, cy = px(v, x, y)
        o.append(f'<rect x="{cx - 8:.1f}" y="{cy - 8:.1f}" width="16" height="16" fill="{AQUA}" stroke="#007a62"/>')
        o.append(text(cx, cy + 4, "G", 11, SURF, "middle", "bold"))
        o.append(text(cx + 14, cy + 4, "GFCI box for the plant", 10.5, INK, "start"))
        return o
    for key, label, (x, y), note in GFCI:
        cx, cy = px(v, x, y)
        o.append(f'<rect x="{cx - 7:.1f}" y="{cy - 7:.1f}" width="14" height="14" fill="{AQUA}" stroke="#007a62"/>')
        o.append(text(cx, cy + 4, "G", 10, SURF, "middle", "bold"))
    for key, label, (x, y), note in EPO:
        cx, cy = px(v, x, y)
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{VIOLET}" stroke="#3f2a9e"/>')
        o.append(text(cx, cy + 22, "EPO", 10.5, INK, "middle", "bold"))
    for key, label, (x, y), note in (PAIL, ABC_C):
        cx, cy = px(v, x, y)
        col = YELLOW if key == "PAIL" else CRIT
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="{col}" stroke="{INK2}"/>')
        o.append(text(cx + 12, cy + 4, label, 10.5, INK, "start"))
    # where the inset is
    o.append(rect_svg(v, (INSET["x0"], INSET["x1"], INSET["y0"], INSET["y1"]), "none", INK, 1.2,
                      'stroke-dasharray="7 4"'))
    cx, cy = px(v, INSET["x1"] + 120, INSET["y0"] + 300)
    o.append(text(cx, cy, "inset below", 11, INK, "start", "bold"))
    return o


def draw(res, spaces):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_PX}" height="{H_PX}" viewBox="0 0 {W_PX} {H_PX}">',
         f'<rect width="100%" height="100%" fill="{SURF}"/>',
         '<defs><pattern id="nopark" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         f'<rect width="9" height="9" fill="{CRIT}" fill-opacity="0.10"/>'
         f'<line x1="0" y1="0" x2="0" y2="9" stroke="{CRIT}" stroke-width="2.2"/></pattern>'
         '<pattern id="powder" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(135)">'
         f'<line x1="0" y1="0" x2="0" y2="7" stroke="{MUTED}" stroke-width="0.8"/></pattern></defs>']
    o.append(text(ML, 28, "Electrical safety on the #318 floor: the panels in a bay behind the Shuttles, and the "
                  "working space in front of each kept clear (NEC 110.26)", 17, INK, "start", "bold"))
    o.append(text(ML, 52, "Positions are proposals (ours), checked against every machine, rack, docked or charging "
                  "MiR250, pivot spot and safety asset in #318's committed plan data. Grid: 1 m. North is up.", 12,
                  INK2, "start"))
    o += scene(MAIN, res, spaces)
    o.append(text(INSET["ox"], INSET["oy"] - 14, "Inset: the electrical bay and the Shuttles' disconnects (grid 0.5 m)",
                  14, INK, "start", "bold"))
    o += scene(INSET, res, spaces, inset=True)
    lx0, ly0 = ML, INSET["oy"] + INSET_H + 40
    items = [("rect", BLUE, "panels and transformers (ours), and #318's Shuttle disconnects"),
             ("hatch", CRIT, "working space, NEC 110.26: 36 in at 0-150 V to ground, 42 in at 151-600 V (Condition 2)"),
             ("sq", AQUA, "G: GFCI receptacles; dashed circle: 6 ft round a shower or the chiller"),
             ("rect", ORANGE, "MiR Charge 48V plate, its parked MiR250 (dashed) and the 3 ft charging area"),
             ("circ", VIOLET, "EPO station (stand-ins at the aisle's ends; at the exits in a real building)"),
             ("circ", YELLOW, "battery pail: 3 ft from the chargers (IFC 309.3), 5 ft from exits (320.4.1)"),
             ("circ", CRIT, "an ABC unit within 20 ft of the chargers (IFC 309.5), for the combining step"),
             ("pow", MUTED, "powder zone (floor_cleaning.py); grey: machines, docked MiR250s, safety assets")]
    for i, (kind, col, label) in enumerate(items):
        x = lx0 + (i % 2) * 820
        y = ly0 + (i // 2) * 24
        if kind == "hatch":
            o.append(f'<rect x="{x}" y="{y - 11}" width="26" height="14" fill="url(#nopark)" stroke="{CRIT}"/>')
        elif kind == "pow":
            o.append(f'<rect x="{x}" y="{y - 11}" width="26" height="14" fill="url(#powder)" stroke="{col}"/>')
        elif kind == "sq":
            o.append(f'<rect x="{x + 6}" y="{y - 11}" width="14" height="14" fill="{col}"/>')
        elif kind == "circ":
            o.append(f'<circle cx="{x + 13}" cy="{y - 4}" r="7" fill="{col}"/>')
        else:
            o.append(f'<rect x="{x}" y="{y - 11}" width="26" height="14" fill="{col}" fill-opacity="0.8"/>')
        o.append(text(x + 36, y, label, 12, INK, "start"))
    verdict = ("every working space is clear of machines, racks, docked or charging MiR250s, pivot spots and safety "
               "assets" if res["ok"] else "a working space is blocked: see out/electrical_plan.json")
    o.append(text(lx0, ly0 + 4 * 24 + 12, "Check: " + verdict + ".", 12, INK2, "start"))
    o.append("</svg>")
    return "\n".join(x for x in o if x)


# ---------------------------------------------------------------------------------------------------- the TSV
def tsv_rows(res):
    g = res["gear"]

    def ws(k):
        a = g[k]["working_space_mm"]
        return f"x {a[0]} to {a[1]}, y {a[2]} to {a[3]}"

    def at(k):
        a = g[k]["rect_mm"]
        return f"x {a[0]} to {a[1]}, y {a[2]} to {a[3]}"
    rows = [
        ("electrical bay: rack N's bays 5 and 6 taken out (the frames at x -28 and 5458 stay)", "1",
         f"x {BAY_X[0]:.0f} to {BAY_X[1]:.0f}, y {RN_Y0:.0f} to {WALL_N:.0f} (north wall)", "floor; the north wall",
         "a 480 V feeder from the building's distribution (about 400 A, needs.md); lighting 50 fc at the panels"),
        ("T1 transformer, 480-208Y/120 V, 112.5 kVA, ventilated dry-type", "1", at("T1") + ", face south",
         "floor, on a 100 mm housekeeping pad, anchored (seismic category D); 6 in off the wall",
         "480 V 3-phase in; 208Y/120 V out to LP-N and LP-S"),
        ("LP-N panelboard, 208Y/120 V 3-phase, two sections (docks, Shuttles, plant, north row)", "1",
         at("LP-N") + ", face south, top at 1.83 m", "surface, on strut 150 mm off the north wall",
         "from T1; shunt-trip main for the EPO"),
        ("LP-S panelboard, 208Y/120 V 3-phase (south row)", "1", at("LP-S") + ", face south, top at 1.83 m",
         "surface, on strut 150 mm off the north wall", "from T1; shunt-trip main for the EPO"),
        ("T2 transformer, 480-400Y/230 V, 112.5 kVA, ventilated dry-type", "1", at("T2") + ", face south",
         "floor, on a 100 mm pad, anchored; 6 in off the wall", "480 V 3-phase in; 400Y/230 V out to PP-4"),
        ("PP-4 panelboard, 400Y/230 V 3-phase (rePowder; later EOS, Meltio)", "1", at("PP-4") + ", face south",
         "surface, on strut 150 mm off the north wall", "from T2; shunt-trip main for the EPO"),
        ("working space, floor marking (hatched red and white tape, KEEP CLEAR 36 IN or 42 IN stencil)", "5",
         "; ".join(f"{k} {ws(k)}" for k in ("T1", "LP-N", "LP-S", "T2", "PP-4")),
         "floor tape and stencil", "none"),
        ("Shuttle supply disconnect, lockable, moved down so its handle is about 1.5 m up", "2",
         f"DS-1 {at('DS-1')}; DS-2 {at('DS-2')}; box z about 1300 to 1760 (drawn now at 2390 to 2850)",
         "on each Shuttle's back, where #318 draws it", "208 V 3-phase from LP-N"),
        ("working space at each Shuttle disconnect, floor marking", "2", f"DS-1 {ws('DS-1')}; DS-2 {ws('DS-2')}",
         "floor tape", "none"),
        ("arc-flash label (NFPA 70E 130.5(H)), from the study", "16; 18 with the EOS and the Meltio cell; 26 more "
         "with a 13-unit array", "the 480 V distribution panel feeding the bay, T1, LP-N (2 sections), LP-S, T2, PP-4, "
         "DS-1, DS-2, each Shuttle's drive and control cabinet (2), and the control cabinets of the rePowder, Aconity "
         "MIDI, wire EDM, 68FM-100 and DED; then the EOS and the Meltio cell; a 36 ft array adds a disconnect and a "
         "drive cabinet per unit", "adhesive, on the door or cover", "none"),
        ("small arc-flash/shock warning label (NEC 110.16(A)) on each dock's valve-bank contactor box", "14",
         "under each dock, in each Shuttle's side cavity: six slots and the bay per Shuttle (coupling.md, "
         "services.CIRCUITS)", "adhesive", "none"),
        ("tray UPS label: TWO SOURCES, outlets live when undocked; UPS off and battery out before work", "12",
         "each powered tray: on the distribution box (back right corner) and on the tray's front", "adhesive", "none"),
        ("GFCI receptacles (Class A, self-test), replacing the duplexes in a junction box", "3 boxes, 6 duplexes",
         "; ".join(f"{label} at x {p[0]:.0f}, y {p[1]:.0f}" for key, label, p, note in GFCI[:3]),
         "in the junction boxes setup_lab draws", "20 A 120 V circuits from LP-S"),
        ("GFCI receptacle box for the plant (chiller, compressor, N2 generator)", "1",
         f"x {GFCI[3][2][0]:.0f}, y {GFCI[3][2][1]:.0f}, z 1200, facing the gap between the Shuttles",
         "on a strut post at the gap's north end", "two 20 A 120 V circuits from LP-N"),
        ("GFCI receptacles at the ICP-MS station", "1 box", f"near x {GFCI[4][2][0]:.0f}, y {GFCI[4][2][1]:.0f}",
         "with the station (safety_other.ICPMS_ON_FLOOR)", "from LP-S"),
        ("2-pole and 1-pole GFCI branch breakers in tray F's distribution box (the PX500 polisher, the quench lift)",
         "2", "tray F (Shuttle 1, slot F2)", "in the tray's box", "the dock's 208Y/120 V"),
        ("EPO station, yellow, turn-to-reset, under a hinged cover, with a sign", "2",
         "; ".join(f"{k} at x {p[0]:.0f}, y {p[1]:.0f}" for k, _, p, n in EPO) + " (stand-ins; at each exit)",
         "on a strut post, button 48 in up", "a hard-wired loop to the shunt trips in LP-N, LP-S and PP-4 and to the "
         "tray UPSs' remote-off inputs"),
        ("charging area marking round each MiR Charge 48V, 3 ft, NO STORAGE", "3",
         "; ".join(f"charger {i} x {a[0]} to {a[1]}, y {a[2]} to {a[3]}" for i, a in
                   ((i, res['charging_area'][f'charger {i}']['halo_mm']) for i in range(3))),
         "floor tape", "none"),
        ("battery pail (noncombustible or listed for battery collection, lid, sand or a fire-suppressing medium)", "1",
         f"x {PAIL[2][0]:.0f}, y {PAIL[2][1]:.0f}: replaces 'the battery pail by the MiR chargers' (notes/waste.md)",
         "floor", "none"),
        ("ABC extinguisher, 4-A:80-B:C (safety_other's B456 model), for the charging area", "1",
         f"candidate x {ABC_C[2][0]:.0f}, y {ABC_C[2][1]:.0f}; to be placed by the combining step against "
         "safety_other.abc_check", "post", "none"),
        ("splash shield or move: the fume hood's shower against charger 1", "1",
         "between the shower's spray square and charger 1 (x about 0 to 30, y -7100 to -6240), or charger 1 moved "
         "to a new spot (its neighbours leave no room nearby)", "floor-anchored panel, 1.8 m", "none"),
        ("sign at the electrical bay: ELECTRICAL EQUIPMENT, QUALIFIED PERSONS ONLY, KEEP CLEAR", "1",
         "on the north wall over LP-N", "wall", "none"),
    ]
    return rows


def main():
    res, spaces = check()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "electrical_plan.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "electrical_plan.svg").write_text(draw(res, spaces) + "\n")
    rows = tsv_rows(res)
    head = ("item", "count", "area or scene coordinates (mm, setup_lab's frame)", "mounting", "utilities it needs")
    (HERE / "placements").mkdir(exist_ok=True)
    (HERE / "placements" / "electrical-safety.tsv").write_text(
        "\n".join("\t".join(r) for r in [head] + rows) + "\n")
    for k, g in res["gear"].items():
        print(f"{k:5s} depth {g['depth_mm']:4d} mm  space {g['working_space_mm']}  hits {g['parked_or_standing_in_it']}"
              f"  pivots {g['pivot_spots_in_it']}  lanes {g['approach_lanes_through_it']}  zones "
              f"{g['gear_in_a_powder_zone']}  ok {g['ok']}")
    print("shower vs chargers:", res["shower_vs_chargers"])
    print("gfci:", {k: v["within_6ft"] for k, v in res["gfci"].items()})
    print("charging area:", {k: v["in_it"] for k, v in res["charging_area"].items()})
    print("pail:", res["pail"])
    print("abc:", res["abc_for_chargers"])
    print("epo:", res["epo"])
    print("all working spaces clear:", res["ok"])


if __name__ == "__main__":
    main()
