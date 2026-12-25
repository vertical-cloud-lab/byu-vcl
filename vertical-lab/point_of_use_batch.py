"""The safety batch on the round-16 floor: the 17 placements files of PR #318's safety topics (safety/placements/*.tsv,
PRs #470-#487) turned into one registry, one count and one spot per item, drawn as props in point_of_use.py's pattern.

Sterling, PR #318 (2026-12-01): "fold the vertical lab's safety batch into the main renders and the top-level docs ...
Settle one count and location for each item ... Turn every placements file into props, extending the point_of_use.py
pattern rather than starting a second one ... Check that no prop collides with the MiR paths, the arm poses, the docks
or the egress routes."

What is here:
* RACK_OPEN: the racking bays the batch takes out (the two exits, the gallery's glazing, the electrical bay);
  warehouse.racking() leaves them out.
* ZONES: floor that must stay clear (exit keep-clear areas, the electrical working spaces, the chargers' no-storage
  areas, the gas bank's keep-out, the visitor bay, the Shuttles' service-panel floor), drawn as floor tape.
* ENTRIES: every prop: its kind, spot, face, the topics it serves and how it was settled (as proposed, moved, merged).
* ROWS_OFF_FLOOR: what each placements file proposes that is not a prop in this scene, and why (a building room from
  PR #344, a tray, inside a machine, a label, a programme).
* checks: every prop against point_of_use.place_check's obstacles (machines, racking, docked MiR250s with their units,
  approach lanes, pivot circles, target posts, the aisle, the Shuttles' fronts, the rePowder's plates, every Class D
  unit, safety_other's and point_of_use's units and their clear floor), the batch's own zones, each other, the arms'
  reach at their docks (UR12e, 1.3 m) and the egress walks (walk_field to the three doors, before and after).

    python3 point_of_use_batch.py            # the checks -> out/safety_batch.json
    python3 point_of_use_batch.py solve      # nearest clear spot for the entries marked search=...

point_of_use.floor_parts draws these with its own; VLAB_SAFETY_BATCH=0 leaves them (and RACK_OPEN) out.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
IN = 25.4
FT = 304.8

ON = os.environ.get("VLAB_SAFETY_BATCH", "1") != "0"

TOPICS = {  # slug: (PR, issue, doc). point-of-use is the base the others extend.
    "point-of-use": ("#483", "#452", "notes/point_of_use.md"),
    "respiratory-protection": ("#472", "#453", "safety/respiratory-protection.md"),
    "chemical-hygiene-plan": ("#486", "#454", "safety/chemical-hygiene-plan.md"),
    "lockout-tagout": ("#474", "#455", "safety/lockout-tagout.md"),
    "working-at-height": ("#484", "#456", "safety/working-at-height.md"),
    "flammable-corrosive-storage": ("#482", "#457", "safety/flammable-corrosive-storage.md"),
    "gas-cylinders": ("#470", "#458", "safety/gas-cylinders.md"),
    "cold-storage-and-food": ("#479", "#459", "safety/cold-storage-and-food.md"),
    "powder-grounding-bonding": ("#485", "#460", "safety/powder-grounding-bonding.md"),
    "exhausted-enclosures-combitac-exhaust": ("#480", "#461", "safety/exhausted-enclosures-combitac-exhaust.md"),
    "hand-wash-sinks": ("#473", "#462", "safety/hand-wash-sinks.md"),
    "fire-blanket-burn-kit": ("#478", "#463", "safety/fire-blanket-burn-kit.md"),
    "hydrogen-detection": ("#471", "#464", "safety/hydrogen-detection.md"),
    "sharps-broken-glass": ("#476", "#465", "safety/sharps-broken-glass.md"),
    "electrical-safety": ("#481", "#466", "safety/electrical-safety.md"),
    "egress-and-emergency-info": ("#477", "#467", "safety/egress-and-emergency-info.md"),
    "visitors": ("#475", "#468", "safety/visitors.md"),
    "exposure-monitoring": ("#487", "#469", "safety/exposure-monitoring.md"),
}

# ================================================================================================ the building's edges
WALL_W, WALL_E, WALL_N, WALL_S = -12900.0, 12900.0, 3867.0, -12900.0
RACK_BAY, RACK_D, RACK_H = 2743.0, 1067.0, 4877.0         # warehouse.RACK
# (rack, bay index from warehouse.RACKS' start): what goes there. Rack W and E run north from y -9200, rack N east
# from x -11000. The uprights at an opened run's ends stay; the ones inside it go (the electrical bay's x 2715).
RACK_OPEN = {
    ("W", 0): "the visitors' gallery glazing (#475). Moved here from rack W's bays 1-2 (y -5400 to -2400), where "
              "#477 puts the west exit: an exit can't lead out through the gallery room",
    ("W", 1): "exit door W, the main entrance (#477): a 36 in door at y -4300",
    ("E", 1): "exit door E (#477): a 36 in door at y -4300",
    ("E", 2): "the ICP-MS station (round 21 V2, #516: icpms.FLOOR): its dewar end, by the aisle's east end",
    ("E", 3): "the ICP-MS station (round 21 V2, #516: icpms.FLOOR): its hood end",
    ("N", 4): "the electrical bay (#481): T1, LP-N, LP-S",
    ("N", 5): "the electrical bay (#481): T2, PP-4",
}
RACK_INDEX = {"W": 0, "E": 1, "N": 2}


def rack_open_set() -> set:
    """{(index in warehouse.RACKS, bay)} for warehouse.racking(); empty when the batch is off."""
    return {(RACK_INDEX[r], b) for r, b in RACK_OPEN} if ON else set()


def racking_rects() -> dict:
    """The racking as plan rectangles with the opened bays cut out (for the walks to the doors)."""
    out = {}
    runs = {"W": (WALL_W, -9200.0, 5, "y"), "E": (WALL_E - RACK_D, -9200.0, 5, "y"), "N": (-11000.0, 2800.0, 8, "x")}
    for r, (x0, y0, n, along) in runs.items():
        for b in range(n):
            if ON and (r, b) in RACK_OPEN:
                continue
            if along == "y":
                out[f"rack {r}{b}"] = (x0, x0 + RACK_D, y0 + b * RACK_BAY, y0 + (b + 1) * RACK_BAY)
            else:
                out[f"rack {r}{b}"] = (x0 + b * RACK_BAY, x0 + (b + 1) * RACK_BAY, y0, y0 + RACK_D)
    return out


# ================================================================================================ the doors
# #477: the two exits at the aisle's ends; #483: the people's door in the south wall (offices, lockers, the control
# room beyond it); #475: a visitor door in the south wall at x 4150. Settled: the people's door is also the visitors'
# door (two doors 1.6 m apart from one corridor buy nothing), and the viewing bay keeps its spot with the door at its
# west end. Its west belt opens as the staff gate onto the walkway north between the fume hood and the DED.
DOORS = {
    "exit W": dict(x=WALL_W, y=-4300.0, face=90.0, w=36 * IN, what="exit door W, the main entrance (#477)"),
    "exit E": dict(x=WALL_E, y=-4300.0, face=-90.0, w=36 * IN, what="exit door E (#477)"),
    "people's door": dict(x=2500.0, y=WALL_S, face=180.0, w=36 * IN,
                          what="the people's door (#483), also the visitors' door (#475)"),
}

# ================================================================================================ zones (floor tape)
# key: (x0, x1, y0, y1, style, topics, what). style: "hatch_y" yellow and black, "hatch_r" red and white, "line_y"
# a yellow outline, "line_r" a red outline, "dash" a dashed white outline (a rule to keep, not a marking).
def _elec():
    """#481's gear and the working space in front of each (safety/electrical_plan.py's own numbers)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("electrical_plan", HERE / "safety" / "electrical_plan.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


EP = _elec()
ZONES = {
    "keep-clear, exit W": (-12900.0, -11400.0, -5207.0, -3714.0, "hatch_y", ("egress-and-emergency-info",),
                           "inside exit W, 1.5 m deep: no storage, no MiR (a forbidden zone in MiR Fleet)"),
    "keep-clear, exit E": (11400.0, 12900.0, -5207.0, -3714.0, "hatch_y", ("egress-and-emergency-info",),
                           "inside exit E"),
    "chargers, no storage": (-4325.0, 925.0, -7639.0, -6238.0, "line_r", ("electrical-safety",),
                             "3 ft round each MiR charger (IFC 309.3): no combustible storage; the union of #481's "
                             "three areas"),
    "MiR route, ICP-MS station": (11341.0, 11921.0, -3150.0, 678.5, "check", ("egress-and-emergency-info",),
                                  "round 21 V2 (#516): its MiR250 turns at the aisle's east end and backs in along the "
                                  "station's front to the hood; nothing stands in it"),
    "MiR route, machining cell": (-8267.0, -7687.0, -8371.0, -5400.0, "check", ("egress-and-emergency-info",),
                                  "the machining cell's MiR250 comes down from the aisle's west end (notes/lab_r16.md; "
                                  "#477's MiR Fleet zones) and along to its dock (the dock check's lane)"),
    "walkway, hood to DED": (2110.0, 3238.0, -9800.0, -6238.0, "dash", ("point-of-use", "egress-and-emergency-info"),
                             "the people's way from their door to the aisle, between the fume hood and the DED (#483): "
                             "nothing stands in it"),
    "visitor bay": (1900.0, 6400.0, -12800.0, -9800.0, "line_y", ("visitors",),
                    "the railed viewing bay, 4.5 x 3.0 m, no robots (#475); the people's door at its west end"),
    "gas bank, keep-out": (-10965.0, -9735.0, -660.0, 2300.0, "line_r", ("gas-cylinders",),
                           "the bank's footprint plus 0.5 m: no MiR, no storage (#470)"),
    "service panel, Shuttle 1 (west)": (-2215.0, -1415.0, -1562.0, 1562.0, "dash", ("working-at-height",),
                                        "#484: clear floor at a Shuttle's swinging service panel. Not clear here: "
                                        "the sieving cell stands in it (an open question for Kardex)"),
    "service panel, Shuttle 2 (east)": (5045.0, 5845.0, -1562.0, 1562.0, "dash", ("working-at-height",),
                                        "#484's, Shuttle 2's east side. Not clear: the Aconity MIDI's corner is in "
                                        "it (an open question for Kardex)"),
}
for _k, _lab, _r, _f, _v, _c, _h, _n in EP.GEAR:
    _ws = EP.working_space(_r, _f, _v, _c)
    ZONES[f"working space, {_k}"] = (_ws[0], _ws[1], _ws[2], _ws[3], "hatch_r", ("electrical-safety",),
                                     f"NEC 110.26 working space in front of {_lab}")
ZONE_RULE = {  # what may stand in each kind of zone
    "keep-clear": ("door", "doorkit"), "chargers": ("shield",),
    "working space": (), "visitor bay": ("stanchions", "floorsign", "sink"), "walkway": (),
    "gas bank": ("gasbank", "handtruck", "wallcase"),
    "service panel": (), "MiR route": (),
}

# ================================================================================================ the props
# key: dict(kind, x, y, z, face, topics, settled, + the kind's own parameters). face as point_of_use (0: the front
# looks to -y, 90 to +x, 180 to +y, -90 to -x); the origin is the back's centre on the floor (or on its mounting).
# settled: "as proposed", "moved: why", "merged: with what". in_rect: machines it may stand inside or against.
def E(kind, x, y, face=0.0, topics=(), settled="as proposed", **kw):
    return dict(kind=kind, x=float(x), y=float(y), face=float(face), topics=tuple(topics), settled=settled, **kw)


# the posts that already carry a B570 (safety.PLACES): #478's fire blankets and burn kits and #476's dropped-vial kits
# hang on them, on a board above the extinguisher, so a hot or powder station has one point for all of it
POSTS = {  # key: (x, y, face of the post's front (deg), which kits); WING: which side of the post the board goes
    "rePowder": (-5150.0, -1400.0, 0.0, ("blanket", "burn", "vial", "ground")),
    "between the Shuttles": (1750.0, -1150.0, 0.0, ("blanket", "burn", "vial", "noise")),
    "Aconity MIDI": (5380.0, -1250.0, 0.0, ("blanket", "burn", "vial", "ground")),
    "DED": (4900.0, -6650.0, 180.0, ("blanket", "burn", "ground")),
    "EOS M 400-4": (-9450.0, -9550.0, 180.0, ("blanket", "burn", "ground")),
    "glovebox": (-8050.0, -1150.0, 0.0, ("ground",)),
}
WING = {"between the Shuttles": 1, "Aconity MIDI": 0}   # 0: centred on the post's back (Shuttle 2 and the Aconity
#                                                        leave 335 mm either side of it)

ENTRIES = {
    # ---- #477 egress: the doors and what hangs beside them (on the wall panel that fills the opened bay)
    "exit door W": E("door", WALL_W, -4300.0, 90.0, ("egress-and-emergency-info", "cold-storage-and-food",
                                                     "hydrogen-detection"),
                     side=1, phone=True,
                     settled="as proposed; the H2 alarm's amber horn/strobe (#471) and the no-food sign (#479) "
                             "share its wall panel"),
    "exit door E": E("door", WALL_E, -4300.0, -90.0, ("egress-and-emergency-info", "cold-storage-and-food",
                                                      "hydrogen-detection"), side=-1, phone=False),
    # round 21 V2 (#516): the wall behind the ICP-MS station, in rack E's bays 2 and 3 (y -3714 to 1772; the upright
    # between bays 1 and 2 goes with them, so the panel meets exit E's at y -3714)
    "wall, ICP-MS station": E("wall", WALL_E, -971.0, -90.0, ("egress-and-emergency-info",), y0=-3714.0, y1=1772.0,
                              settled="new: the wall that rack E's bays 2 and 3 stood against, behind the ICP-MS "
                                      "station"),
    "exit sign, north-west": E("exitsign", -5514.0, 2650.0, 90.0, ("egress-and-emergency-info",), z=2400.0,
                               settled="as proposed: on rack N's upright at x -5514"),
    "exit sign, north-east": E("exitsign", 5458.0, 2650.0, 90.0, ("egress-and-emergency-info",), z=2400.0,
                               settled="as proposed: on rack N's upright at x 5458, which the electrical bay keeps"),
    "exit sign, south-west": E("exitsign", -9000.0, -8000.0, 0.0, ("egress-and-emergency-info",), z=2400.0, drop=True),
    "exit sign, south-east": E("exitsign", 9500.0, -8000.0, 0.0, ("egress-and-emergency-info",), z=2400.0, drop=True),
    "horn/strobe, north": E("hornstrobe", 5496.0, 2800.0, 0.0, ("egress-and-emergency-info",), z=2300.0,
                            settled="moved: #477 put it on rack N's upright at x 2715, which #481's electrical bay "
                                    "takes out; on the upright at x 5458 instead"),
    "horn/strobe, south": E("hornstrobe", 1500.0, -12850.0, 180.0, ("egress-and-emergency-info",), z=2300.0,
                            settled="as proposed: on the south wall beside the people's door"),
    "camera, north corridor": E("dome", -10960.0, 2800.0, 90.0, ("egress-and-emergency-info",), z=2800.0),
    "camera, south wall": E("dome", 0.0, -12850.0, 180.0, ("egress-and-emergency-info",), z=3500.0),
    # ---- #475 visitors: the gallery's glazing (moved to rack W's bay 0), the viewing bay
    "gallery glazing": E("glazing", WALL_W, -7790.0, 90.0, ("visitors",),
                         settled="moved: #475 put it in rack W's bays 1-2 (y -5400 to -2400), where #477's west exit "
                                 "is; in bay 0 (y -9124 to -6457) it looks at the EOS strip and the aisle's west end"),
    "viewing bay": E("stanchions", 0.0, 0.0, 0.0, ("visitors",),
                     posts=[(1900.0, -12750.0), (1900.0, -9800.0), (3300.0, -9800.0), (4150.0, -9800.0),
                            (6400.0, -9800.0), (6400.0, -12750.0)], gates=((1, 2), (4, 5)),
                     settled="merged: the people's door is the visitors' door; a post added at x 3300 so the belt "
                             "from x 1900 to 3300 is the staff gate onto the walkway"),
    "floor sign, bay west": E("floorsign", 2700.0, -10300.0, 0.0, ("visitors",)),
    "floor sign, bay east": E("floorsign", 5700.0, -10300.0, 0.0, ("visitors",)),
    # ---- #481 electrical: the bay on the north wall, the EPOs beside #483's e-stops, the chargers' corner
    "electrical bay": E("elecbay", 0.0, 0.0, 0.0, ("electrical-safety",),
                        settled="as proposed: rack N's bays 5 and 6 out; T1, LP-N, LP-S, T2, PP-4 on strut 150 mm off "
                                "the north wall"),
    "isolation board, Shuttle 1": E("isoboard", 900.0, 1562.0, 180.0, ("lockout-tagout", "electrical-safety"),
                                    station=True,
                                    settled="merged: #474's P2 board and #481's DS-1 are one panel on the Shuttle's "
                                            "back (the lockable main is the disconnect), its handle at 1.5 m; on "
                                            "#474's floor frame at y +1.9 m its face would be 0.9 m from T1's, under "
                                            "the 36 in NEC asks. Lockout station A on its side"),
    "isolation board, Shuttle 2": E("isoboard", 4530.0, 1562.0, 180.0, ("lockout-tagout", "electrical-safety"),
                                    station=False, settled="merged: #474's P2 board and #481's DS-2"),
    "EPO, west": E("epo", -11733.0, -2300.0, 90.0, ("electrical-safety",),
                   settled="merged: on rack W beside #483's west e-stop (one emergency point), not #481's own post at "
                           "(-11300, -2200)"),
    "EPO, east": E("epo", 12900.0, -3400.0, -90.0, ("electrical-safety",),
                   settled="merged: beside #483's east e-stop, not #481's post at (11350, -2200). Round 21 V2: both "
                           "moved from (11700, -3000), where the ICP-MS station's MiR250 turns, to the east wall "
                           "beside exit E"),
    "GFCI box, plant": E("wallcase", 1300.0, 1562.0, 180.0, ("electrical-safety",), z=1100.0, w=240.0, d=120.0,
                         h=180.0, mat="pou_board",
                         settled="moved: #481's post at (1815, 1900) stands in the north corridor and lengthens walks "
                                 "by up to 5 m; on Shuttle 1's back at its right-hand corner, by the gap"),
    "battery pail": E("can", -1500.0, -7850.0, 0.0, ("electrical-safety",), r=190.0, h=420.0, mat="pou_board",
                      lid="pou_red",
                      settled="moved: #481's spot (-2300, -7750) is 3 ft inside the chargers' area and beside the "
                              "machining cell's MiR250 dock; behind charger 0, outside the area, 5 ft from any exit"),
    "ABC, chargers": E("abcwall", 1700.0, -7197.0, 0.0, ("electrical-safety",),
                       settled="moved: #481's candidate (-2300, -12150) is behind the machining cell, a dead end; a "
                               "B456 on the hood's back, 2.6 to 4.3 m from the three chargers (IFC 309.5: 20 ft)"),
    "splash shield, hood shower": E("shield", 20.0, -6680.0, 90.0, ("electrical-safety",), w=840.0, h=1800.0,
                                    settled="as proposed: between the hood's G1902 and charger 1"),
    # ---- #482 flammable and corrosive storage, #476 sharps, #479 the fridge, #486 the spill kit: the chemical corner
    #      behind the fume hood. #482's spots (x -2050 and -550 on the south row) are inside #481's chargers' 3 ft
    #      no-storage area, and #479's fridge spot (200, -9100) is inside the machining cell, so all of it goes into
    #      the strip between the machining cell's east fence (x 357) and the walkway
    "flammable cabinet": E("cab", 410.0, -8380.0, 90.0, ("flammable-corrosive-storage",), w=1092.0, d=457.0,
                           h=1651.0, mat="pou_yellow", band="pou_red", doors=2,
                           settled="moved: #482's spot is in the chargers' no-storage area; against the machining "
                                   "cell's east fence, 2.3 m from the hood"),
    "corrosives cabinet": E("cab", 410.0, -10020.0, 90.0, ("flammable-corrosive-storage",), w=584.0, d=457.0,
                            h=889.0, mat="pou_blue", band="pou_white", doors=1,
                            settled="moved: with the flammable cabinet, the spill kit between them (#482's order)"),
    "lab fridge": E("cab", 410.0, -10720.0, 90.0, ("cold-storage-and-food",), w=600.0, d=610.0, h=860.0,
                    mat="pou_white", band="pou_red", doors=1,
                    settled="moved: #479's spot (200, -9100) is inside the machining cell; at the corner's south end, "
                            "door to the walkway"),
    "IPA waste can": E("can", 1800.0, -7450.0, 0.0, ("flammable-corrosive-storage",), r=160.0, h=480.0,
                       mat="pou_red", lid="pou_red",
                       settled="moved: #482's spot (2350, -6700) is in the walkway between the hood and the DED; "
                               "behind the hood, where #483's spill kit was"),
    "broken glass box": E("fbox", 1100.0, -7460.0, 0.0, ("sharps-broken-glass",), w=300.0, d=300.0, h=700.0,
                          mat="pou_white", band="pou_black",
                          settled="moved: #476's spot (2400, -6750) is in the walkway; behind the hood"),
    "tip box": E("fbox", 1450.0, -7400.0, 0.0, ("sharps-broken-glass",), w=200.0, d=200.0, h=350.0,
                 mat="pou_orange", band="pou_white", settled="moved: as the glass box"),
    "blade bank, hood": E("wallcase", 2000.0, -7197.0, 0.0, ("sharps-broken-glass",), z=1000.0, w=150.0, d=60.0,
                          h=220.0, mat="pou_red", settled="moved: onto the hood's back, out of the walkway"),
    "airflow monitor, hood": E("wallcase", 2050.0, -6238.0, 180.0, ("chemical-hygiene-plan",), z=1500.0, w=110.0,
                               d=40.0, h=110.0, mat="pou_green"),
    # ---- #478 the burn-cooling point at the hood's shower
    "burn station": E("wallcase", 1250.0, -7197.0, 0.0, ("fire-blanket-burn-kit",), z=1000.0, w=400.0, d=160.0,
                      h=500.0, mat="pou_green", cross=True, stool=True,
                      settled="moved: #478 puts it at the hood's G1902 (450, -7300), which stands in #481's chargers' "
                              "3 ft area with no wall beside it; on the hood's back, 1 m round the hood's west end "
                              "from the shower, with its folding stool"),
    # ---- #470 gas cylinders
    "gas bank": E("gasbank", -10350.0, 820.0, 90.0, ("gas-cylinders",), n=8, length=1960.0,
                  settled="as proposed: x -10350, y -160 to 1800, chained in a strut frame"),
    "cylinder hand truck": E("handtruck", -9650.0, 2200.0, 0.0, ("gas-cylinders",),
                             settled="moved: #470's spot (-9800, 1950) is in the bank's frame; chained beside its north end"),
    "argon shut-off": E("wallcase", -10560.0, 1950.0, 90.0, ("gas-cylinders",), z=1350.0, w=150.0, d=150.0, h=300.0,
                        mat="pou_yellow", post=True),
    # #470 put each point-of-use panel at the foot of its argon drop (y -632 on the north row), which stands inside
    # the glovebox's and the Aconity's footprints and against the rePowder's back (the set-up movie's audit found the
    # Aconity's body in its valve): each is on a post of its own just behind its machine, where its line comes down
    "gas panel, glovebox": E("gaspanel", -7100.0, 1230.0, 180.0, ("gas-cylinders",), z=1300.0, w=300.0, d=110.0,
                             post=True, search=(-7700.0, -6500.0, 1220.0, 1700.0),
                             settled="moved: on a post behind the glovebox (#470's spot is inside it)"),
    "gas panel, rePowder": E("gaspanel", -3750.0, -615.0, 180.0, ("gas-cylinders",), z=1300.0, w=300.0, d=110.0,
                             post=True, search=(-4300.0, -2900.0, -640.0, -300.0),
                             settled="moved: on a post behind the rePowder, beside #379's O2 monitor (#470's spot "
                                     "is against its back)"),
    "gas panel, Aconity": E("gaspanel", 7175.0, -100.0, 180.0, ("gas-cylinders",), z=1300.0, w=300.0, d=110.0,
                            post=True, search=(7000.0, 8000.0, -270.0, 200.0),
                            settled="moved: on a post behind the Aconity, beside #379's O2 monitor (#470's spot is "
                                    "inside it); 145 mm further back after round 17's set-up movie set the Aconity's "
                                    "steel 12 mm into the post at (7175, -245)"),
    "gas panel, DED": E("gaspanel", 4425.0, -7100.0, 0.0, ("gas-cylinders",), z=1300.0, w=300.0, d=110.0,
                        post=True, search=(3950.0, 4600.0, -7400.0, -7080.0),
                        settled="moved: on a post behind the DED, facing away from it (#470's faced into it)"),
    # ---- #474 lockout: station B in the powder area (station A is on Shuttle 1's isolation board)
    "lockout station B": E("wallcase", -5925.0, -1725.0, 0.0, ("lockout-tagout",), z=1000.0, w=420.0, d=110.0,
                           h=520.0, mat="pou_red", post=True, search=(-6400.0, -4500.0, -1900.0, -1260.0)),
    # ---- #472 respirators: the cabinet at the powder area's clean side, the used-filter can at the dirty side
    "respirator cabinet": E("wallcase", -11833.0, 1950.0, 90.0, ("respiratory-protection",), z=900.0, w=610.0,
                            d=300.0, h=900.0, mat="pou_white", band="pou_blue", door_sign="sb_blue",
                            settled="as proposed (#452's clean side): on rack W beside #483's west PPE board, with "
                                    "the PAPR charging shelf on top"),
    "used-filter can": E("can", -7650.0, 2550.0, 0.0, ("respiratory-protection",), r=160.0, h=480.0,
                         mat="pou_steel", lid="pou_steel", search=(-8200.0, -7400.0, 2300.0, 2750.0)),
    # ---- #473 hand-wash sinks: S1 and the powder boundary's are #483's two sinks, fitted out as #473 says
    #      (point_of_use.sink_parts draws the heater, soap, towels and can); S2 and S3 are building rooms (PR #344)
    # ---- #476 sharps at the packaging bench
    "sharps shelf, packaging": E("wallcase", 10300.0, -620.0, 180.0, ("sharps-broken-glass",), z=900.0, w=700.0,
                                 d=200.0, h=600.0, mat="pou_board", post=True,
                                 search=(9100.0, 11000.0, -800.0, -500.0),
                                 settled="as proposed: the benchtop glass box, a blade bank and cut gloves on a "
                                         "shelf behind the packaging bench"),
    # ---- #471 hydrogen: roof-deck heads (z 10820), vent fans on the Shuttles' roofs, the amber horn/strobes
    "H2 head, Shuttles' gap": E("h2", 1815.0, 0.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "H2 head, rePowder": E("h2", -2900.0, -800.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "H2 head, Aconity": E("h2", 6950.0, -500.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "H2 head, south row": E("h2", 5250.0, -7000.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "H2 head, EOS": E("h2", -9450.0, -10600.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "H2 head, glovebox and gas bank": E("h2", -8400.0, -400.0, 0.0, ("hydrogen-detection",), z=10820.0),
    "vent fan, Shuttle 1": E("roofbox", 0.0, 0.0, 0.0, ("hydrogen-detection",), w=600.0, d=600.0, h=420.0),
    "vent fan, Shuttle 2": E("roofbox", 3630.0, 0.0, 0.0, ("hydrogen-detection",), w=600.0, d=600.0, h=420.0),
    "H2 horn/strobe, west": E("hornstrobe", -11833.0, -3714.0, 90.0, ("hydrogen-detection",), z=2500.0, amber=True),
    "H2 horn/strobe, east": E("hornstrobe", 11833.0, -6457.0, -90.0, ("hydrogen-detection",), z=2500.0, amber=True),
    # ---- #485 grounding: plates at the docks, bars at the openings, bond lamps
    "bond plate, sieving cell": E("plate", -1700.0, -2232.0, 0.0, ("powder-grounding-bonding",)),
    "bond plate, Shuttle 1": E("plate", 0.0, -1932.0, 0.0, ("powder-grounding-bonding",)),
    "bond plate, Shuttle 2": E("plate", 3630.0, -1932.0, 0.0, ("powder-grounding-bonding",)),
    "bond plate, Aconity": E("plate", 6520.0, -2082.0, 0.0, ("powder-grounding-bonding",)),
    "bond plate, glovebox": E("plate", -7300.0, -1932.0, 0.0, ("powder-grounding-bonding",)),
    "bond plate, DED": E("plate", 3900.0, -5868.0, 0.0, ("powder-grounding-bonding",)),
    # on the opening's side post (vlm.OPEN_W 2500, POST_W 115): anything between the posts is in the trays' way
    "ground bar and lamp, Shuttle 1": E("bondpoint", -1307.5, -1592.0, 0.0, ("powder-grounding-bonding",),
                                        z=1500.0, settled="as proposed (beside the opening): on its left post"),
    "ground bar and lamp, Shuttle 2": E("bondpoint", 4937.5, -1592.0, 0.0, ("powder-grounding-bonding",),
                                        z=1500.0, settled="as proposed (beside the opening): on its right post"),
    # ---- #487 exposure monitoring
    "AirGradient, machining cell": E("airgradient", -3600.0, -8426.0, 180.0, ("exposure-monitoring",), z=1200.0,
                                     in_rect=("machining",),
                                     settled="as proposed: on the cell's guard by its dock"),
    "earplugs, rePowder": E("wallcase", -2525.0, -200.0, 0.0, ("exposure-monitoring",), z=1300.0, w=180.0,
                            d=120.0, h=300.0, mat="pou_orange", post=True, sign=("sb_blue", "pou_white"),
                            search=(-3300.0, -1600.0, -600.0, 200.0),
                            settled="moved: on a post at the rePowder's back corner, where people come to it; round "
                                    "21: its HEARING PROTECTION sign over it, at eye level (#487's row)"),
    # ---- round 21 (integration plan V3, notes/integration-plan-2026-12-05.md): what four topics had only on paper.
    # #484 working at height: the lift's bay, its gear cabinet and the drop-zone kit. #484 puts them in receiving from
    # 6,000 ft2 and nowhere at 3,000 ft2 ("not on the model's floor, whose 3.0 m aisle has no spare 9 m2"). Searched on
    # this floor at 200 mm steps, a 2.4 x 3.6 m bay clears every check in two places only: the west strip by exit W
    # and the north-east corner behind the packaging bench. The corner is a trap: a GS-3246's 1.17 m chassis can't
    # pass the 820 mm between the Aconity and the bench or the 739 mm between the bench and rack E, so the bay is the
    # west strip's, open to the aisle's west end, where the lift drives out. It stands in front of the gallery
    # glazing's north half (y -7900 to -6457 of -9124 to -6457): visitors see the lift, and the EOS strip past it
    # round 21 merge (#318): mcell_route_check.py, which V3 didn't run, found the bay's south-east corner 5 mm into the
    # machining cell's MiR250 route, where the unit turns on the spot at the corner of its lane and corridor (494 mm
    # round (-7977, -8081); V4's clip, mcell_route.py, drives that turn), and the gear cabinet 45,000 mm2 into it. 50 mm
    # west cleared the bay's kit and lead, which that check sees, but not its tape, which it doesn't (floor to drive
    # on): the clip's MiR250 audit then found the unit's corner over the taped corner, 415 mm from the turn's center,
    # in 20 frames, and the bay is a MiR Fleet forbidden zone. So the bay is 3.45 m wide, not 3.6, its east end 150 mm
    # in: its west end and kit stay clear of rack W as V3 left them (moving it whole would put the west stanchions'
    # bases into the racking), and its taped corner is 553 mm from the turn's center. The lift (2.44 m) still has
    # 500 mm at each end, its kit's bases 45 mm off its ends. The cabinet moved 2.4 m west, behind the bay's west end
    # (x -11200, was -8800). 200 mm west had cleared the turn, but the scale-up's audit on the merged floor found it,
    # at -9000 as at -8800, where V2's plate cart rolls out of the EOS M 400's door to the saw (scaleup.py's cart run:
    # x -9020 to -8120, y -9888 to -7935, and to -7210 before the merge shortened the cart's way in): the cart, the
    # plate on it and the saw's band ran into it and the lift's charger lead in 64 frames. East of the run is the
    # MiR's lane. From x -9700 west the cabinet clears the place and egress checks, and from -11100 west it also keeps
    # out of the 680R's way out and the B570's KEEP CLEAR (eos_m400 680r: x -10581 to -9819). Its GFCI receptacle,
    # and so the lift's charger lead, went with it
    "lift bay": E("liftbay", -10225.0, -7900.0, 180.0, ("working-at-height",), w=3450.0, d=2400.0,
                  lead_to=(625.0, 65.0),      # the cabinet's GFCI box (x -10850 on the floor; -1650 at x -8800)
                  settled="moved: #484 puts it in receiving (6,000 ft2 and up); the west strip by exit W, the one "
                          "spot that passes the checks and opens onto the aisle; a MiR Fleet forbidden zone"),
    "fall-protection gear cabinet": E("cab", -11200.0, -8500.0, 180.0, ("working-at-height",), w=900.0, d=500.0,
                                      h=1800.0, mat="sb_grey", band="sb_yellow", doors=2, gfci=True,
                                      settled="moved (round 21 merge): behind the bay's back edge at its west end, "
                                              "out of the scale-up's plate-cart run and the machining MiR's turn, its "
                                              "doors to the bay; the bay's 120 V, 20 A GFCI receptacle on its front"),
    # #472 respiratory protection: the PAPR shelf the cabinet's settled text had, the wash station beside it (the
    # batch sent it to the gowning room, PR #344; #472's own row puts it beside the cabinet on the clean side), the
    # RESPIRATOR REQUIRED sign at the boundary. The fit-test kit stays off the floor (#472: office or control room)
    "PAPR charging shelf": E("papr", -11833.0, 1950.0, 90.0, ("respiratory-protection",), z=1800.0,
                             settled="as proposed: on the respirator cabinet, outside every classified area (the "
                                     "TR-642 charger isn't intrinsically safe)"),
    "respirator wash station": E("washsink", -11500.0, WALL_N, 0.0, ("respiratory-protection",),
                                 settled="moved: the batch had sent it to the gowning room (PR #344); #472 puts it "
                                         "beside the cabinet on the clean side, apart from #462's sink: on a small "
                                         "stand against the north wall in the corner past the cabinet (on rack W "
                                         "north of the cabinet it shut the corner off from the doors: 21 cells)"),
    # #472's boundary sign and #486's printed SDS binder for the metal powders share a post at the mat, where people
    # go into the powder area (#486: "outside the powder room's door ... beside the station where there is one")
    "boundary post, powder area": E("signpost", -8300.0, 2620.0, -90.0, ("respiratory-protection",
                                                                        "chemical-hygiene-plan"),
                                    items=[(1450.0, 1850.0, 300.0, 4.0, "sb_blue", "pou_white"),
                                           (1030.0, 1410.0, 300.0, 90.0, "pou_red", "pou_white")],
                                    search=(-8700.0, -8000.0, 2300.0, 2700.0),
                                    settled="as proposed: at the boundary facing people going in (#472), the binder "
                                            "in its pocket below, about 1.2 m up (#486)"),
    # #486 chemical hygiene plan: the SDS station, the designated-area sign
    "SDS station, people's door": E("sds", 3690.0, WALL_S, 180.0, ("chemical-hygiene-plan",), z=1220.0,
                                    settled="moved: the batch's row had it on #483's entrance board; on the south "
                                            "wall 1.2 m east of the people's door, between its e-stop and its sink"),
    "designated-area sign, glovebox": E("wallcase", -7702.0, 900.0, -90.0, ("chemical-hygiene-plan",), z=1450.0,
                                        w=400.0, d=4.0, h=300.0, mat="pou_white", band="sb_red",
                                        in_rect=("glovebox",),
                                        settled="as proposed: on the glovebox's west face, where its glove ports are"),
    # #487 exposure monitoring: the DustTrak, where #487 keeps it at 3,000 ft2 (the other layouts: the control room)
    # round 21 merge (#318): V3 put it on rack E at y 600, in bays that V2 opened for the ICP-MS station (rack E's bays
    # 2 and 3, y -3714 to 1772), so the merged check found it in that station's MiR dock, lane, post and route zone. Rack
    # E's next face north, bay 4, has no spot left: there the cabinet stands in the ICP-MS shower's spray floor (y 2500
    # and below), or shuts off the 0.9 m pocket between rack N's east end and rack E (y 2600 to 3200: 28 to 4 egress
    # cells cut off), or its person's room lands inside rack N (y 3300 and up). So it moved to rack N's south face behind the
    # packaging bench, the nearest spot that passes the place, hanging and egress checks (x 9000 to 10900 searched;
    # from x 10500 east it is in the shower's spray floor)
    "DustTrak, packaging": E("dusttrak", 10400.0, 2800.0, 0.0, ("exposure-monitoring",),
                             search=(9000.0, 10900.0, 2800.0, 2800.0),
                             settled="moved (round 21 merge): stored and charged in a cabinet on rack N's south face "
                                     "behind the packaging bench, west of the ICP-MS station's shower (V3's spot on rack "
                                     "E at y 600 is in that station's lane), the tripod in front, carried to a "
                                     "station's AirGradient"),
    # ---- #478 hot stations: the Meltio cell's new post, and the landing plates
    "post, Meltio cell": E("kitpost", 7100.0, -9600.0, 0.0, ("fire-blanket-burn-kit",), kits=("blanket", "burn"),
                           search=(6950.0, 7350.0, -10200.0, -9000.0)),
    "landing plate, Aconity": E("table", 7600.0, 1500.0, 0.0, ("fire-blanket-burn-kit",),
                                search=(6900.0, 8100.0, 1100.0, 2300.0),
                                settled="moved: by the depowdering box (#478) it closes the 820 mm passage between the "
                                        "Aconity and the packaging bench; behind the Aconity instead"),
    "landing plate, DED": E("table", 3625.0, -7350.0, 0.0, ("fire-blanket-burn-kit",),
                            search=(3300.0, 4100.0, -7900.0, -7150.0),
                            settled="moved: east of the DED (#478) it closes the 0.98 m passage between the DED and "
                                    "the wire EDM; behind the DED, on its dirty side"),
    "landing plate, EOS": E("table", -7800.0, -9350.0, 90.0, ("fire-blanket-burn-kit",),
                            search=(-11000.0, -7600.0, -9700.0, -9000.0),
                            settled="moved (round 21 V2, #516): at (-8825, -9200) it stood in front of the chamber "
                                    "door, where the scale-up clip's lift cart takes the build plate out and rolls it "
                                    "to the saw (scaleup.py, now drawn on this floor); turned and 1 m east, beside the "
                                    "door, 120 mm clear of the cart's way out and clear of the touchscreen"),
    # ---- #480 exhaust: the two floor headers, up each Shuttle's back to the north wall over the corridor
    "exhaust headers": E("headers", 0.0, 0.0, 0.0, ("exhausted-enclosures-combitac-exhaust",),
                         settled="moved: #480 runs the DN100 powder header and the 5 in fume header at floor level "
                                 "and out to the powder room's wall; here they rise at each Shuttle's back-right "
                                 "corner and cross the north corridor at 2.7 m, so nothing lies across a walkway"),
}
for _pk, (_x, _y, _f, _kits) in POSTS.items():
    ENTRIES[f"kits, {_pk}"] = E("kitboard", _x, _y, _f, ("fire-blanket-burn-kit", "sharps-broken-glass",
                                                         "powder-grounding-bonding", "exposure-monitoring"),
                                kits=_kits, wing=WING.get(_pk, -1),
                                settled="merged: on the B570's post (safety.PLACES), above the "
                                                    "extinguisher: one point per hot or powder station")

# placements rows that are not props in this scene: (topic, item, why)
ROWS_OFF_FLOOR = [
    ("cold-storage-and-food", "break room, its fridge, sink, drinking water, bin, microwave", "a room outside the lab "
     "zone in PR #344's buildings; not on #318's floor"),
    ("hand-wash-sinks", "S2 (the powder room's door) and S3 (receiving)", "rooms in PR #344's 6,000 and 10,000 ft2 "
     "buildings; on #318's floor the powder boundary's sink is #483's west sink"),
    ("respiratory-protection", "fit-test kit and the programme's records", "the office or control room, not the lab "
     "floor (#472); round 21 brought the wash station onto the floor beside the cabinet"),
    ("working-at-height", "roof-hatch guardrail, skylight screens, the roof ladder's safety system, gas-detector cal "
     "ports at the columns", "the building's roof and its ladder (PR #344), and #464's heads; round 21 put the lift "
     "bay, the gear cabinet and the drop-zone kit on the floor"),
    ("exhausted-enclosures-combitac-exhaust", "wet collector, fume fan and stack, ducted balance enclosure",
     "outside, on the roof, and in the powder room (PR #344)"),
    ("exhausted-enclosures-combitac-exhaust", "duct docks, tray ports, downcomers", "in the slots, on the trays and "
     "in the columns' cavities: services.py and coupling.py"),
    ("egress-and-emergency-info", "door cards, NFPA 704 placards, key box, wall packs, assembly point", "outside the "
     "building"),
    ("egress-and-emergency-info", "emergency drivers in 8 high-bay fixtures, relays, MiR Fleet zones", "inside the "
     "fixtures, in the controls, in map data"),
    ("hydrogen-detection", "ppm heads inside the Shuttles' tops, leak cables and spot sensors, solenoid valves",
     "inside the units and their side cavities"),
    ("gas-cylinders", "ICP-MS dewar's dolly and helium; tray M's helium and its O2 sensor; pipe labels", "with the "
     "ICP-MS station (round 21 V2: on the floor, its dewar drawn with it; the dolly and helium not modelled); on tray "
     "M; labels"),
    ("chemical-hygiene-plan", "SDS tablet stations at receiving and the powder room's door; the label printer; the "
     "thermoanemometer; the QR codes", "PR #344's 6,000 and 10,000 ft2 rooms; kept in the control room; labels on "
     "trays, hoods and cabinets. Round 21 drew the people's door's station, the metal powders' binder and the "
     "glovebox's designated-area sign"),
    ("lockout-tagout", "P1 cut-offs, P3 valves, P4 receptacles, P6 covers, labels, placards", "on the trays, inline "
     "on the supplies, on the MiR250s, on the machines"),
    ("sharps-broken-glass", "cans and tongs inside the glovebox and the depowdering box; chip bins, hooks, blade "
     "bank and gloves inside the machining cell", "inside machines this scene models whole"),
    ("powder-grounding-bonding", "tray ground bars and strips, the lifts' ground shoes, footwear testers, the ESD "
     "floor", "on the trays, in the lifts, at the building's doors; the floor is a finish, not a prop"),
    ("electrical-safety", "arc-flash labels, GFCI receptacles in the junction boxes, tray F's breakers", "labels "
     "and parts of existing boxes"),
    ("exposure-monitoring", "the powder room's and the clean-side door's AirGradients, the outdoor Open Air, the "
     "plant's NOISE sign", "PR #344's rooms, the corridor side of the people's door, the roof; the sign only if the "
     "noise survey finds 85 dBA. Round 21 drew the DustTrak and the rePowder's HEARING PROTECTION sign"),
    ("visitors", "gallery room and screen, PPE station, bins, beacon, sign-in, briefing cards", "on the corridor "
     "side of the wall, outside this floor"),
    ("flammable-corrosive-storage", "ICP-MS hood's trays and spill kit; tray A's spill cups and leak sensor; the "
     "Form Wash solution", "inside the ICP-MS station's hood and acid cabinet (round 21 V2: the station is on the "
     "floor; these not modelled); on trays A and G"),
]


# ================================================================================================ the plan geometry
def _turn(r, x, y, face):
    import safety_other as SO
    return SO._turn(r, x, y, face)


def local_rects(e) -> tuple:
    """(solid, clear) in the prop's own frame (x0, x1, y0, y1), front to -y; None where it takes no floor."""
    k = e["kind"]
    if k in ("cab",):
        return (-e["w"] / 2, e["w"] / 2, -e["d"], 0.0), (-e["w"] / 2, e["w"] / 2, -e["d"] - 700.0, -e["d"])
    if k == "spill":
        return (-310.0, 310.0, -620.0, 0.0), None
    if k == "can":
        return (-e["r"], e["r"], -e["r"], e["r"]), None
    if k == "fbox":
        return (-e["w"] / 2, e["w"] / 2, -e["d"], 0.0), None
    if k in ("wallcase", "airgradient", "gaspanel") and e.get("post"):
        return (-max(e.get("w", 200.0) / 2, 100.0), max(e.get("w", 200.0) / 2, 100.0), -e.get("d", 120.0) - 25.0,
                25.0), (-e.get("w", 200.0) / 2, e.get("w", 200.0) / 2, -e.get("d", 120.0) - 625.0,
                        -e.get("d", 120.0) - 25.0)
    if k == "abcpost":
        return (-130.0, 130.0, -300.0, 100.0), (-300.0, 300.0, -900.0, -300.0)
    if k == "kitpost":
        return (-210.0, 210.0, -200.0, 100.0), (-300.0, 300.0, -800.0, -200.0)
    if k == "gasbank":
        return (-e["length"] / 2, e["length"] / 2, -330.0, 0.0), None
    if k == "handtruck":
        return (-300.0, 300.0, -350.0, 350.0), None
    if k == "table":
        return (-300.0, 300.0, -200.0, 200.0), None
    if k == "shield":
        return (-e["w"] / 2, e["w"] / 2, -20.0, 0.0), None
    if k == "floorsign":
        return (-200.0, 200.0, -200.0, 200.0), None
    # round 21 (#484, #472, #487): the lift's bay is its whole marked rectangle, back on y = 0 (the lift, the kit and the
    # room to walk round it and plug it in are inside); the wash station and the DustTrak's stand take floor and want
    # a person's room in front
    if k == "liftbay":
        return (-e["w"] / 2, e["w"] / 2, -e["d"], 0.0), None
    if k == "washsink":
        return (-300.0, 300.0, -480.0, 0.0), (-300.0, 300.0, -1080.0, -480.0)
    if k == "dusttrak":
        return (-330.0, 330.0, -760.0, 0.0), (-330.0, 330.0, -1260.0, -760.0)
    if k == "signpost":
        w = max(it[2] for it in e["items"])
        d = max(it[3] for it in e["items"])
        return (-max(w / 2, 100.0), max(w / 2, 100.0), -d - 25.0, 25.0), (-w / 2, w / 2, -d - 625.0, -d - 25.0)
    return None, None


def world_rects(e) -> tuple:
    s, c = local_rects(e)
    return (_turn(s, e["x"], e["y"], e["face"]) if s else None, _turn(c, e["x"], e["y"], e["face"]) if c else None)


def extra_solids(e, belts: bool = True) -> list:
    """World plan rectangles of the kinds drawn in world coordinates: the electrical bay's gear (#481), the viewing
    bay's belts (#475, the staff gate open)."""
    if e["kind"] == "elecbay":
        return [(r[0], r[1], r[2], r[3]) for k, lab, r, f, v, c, h, n in EP.GEAR if not k.startswith("DS")]
    if e["kind"] == "stanchions":
        out = [(px - 120.0, px + 120.0, py - 120.0, py + 120.0) for px, py in e["posts"]]
        pts = e["posts"]
        for i in range(len(pts) - 1):
            if (i, i + 1) in e.get("gates", ()) or not belts:
                continue
            (xa, ya), (xb, yb) = pts[i], pts[i + 1]
            out.append((min(xa, xb) - 30.0, max(xa, xb) + 30.0, min(ya, yb) - 30.0, max(ya, yb) + 30.0))
        return out
    return []


def _rh(a, b, m=0.0) -> bool:
    return a[0] < b[1] + m and b[0] < a[1] + m and a[2] < b[3] + m and b[2] < a[3] + m


def obstacles() -> dict:
    """point_of_use's obstacles plus its own units and items (with their clear floor), as point_of_use.place_check
    reads them."""
    import point_of_use as PU
    import safety_other as SO
    ob = SO.obstacles()
    others = []
    for st, k, x, y, f, what, ex in SO.PLACES:
        if ex.get("icpms") and not SO.ICPMS_ON_FLOOR:
            continue
        pr = SO.place_rects(k, x, y, f)
        others.append((f"{st} {k}", pr["solid"]))
        if "clear" in pr:
            others.append((f"{st} {k} (spray floor)", pr["clear"]))
    for key, kind, x, y, f in PU.placed_all():
        sol, cl = PU.rects(kind, x, y, f)
        if sol is not None:
            others.append((f"point_of_use {key}", sol))
        if cl is not None:
            others.append((f"point_of_use {key} (user's floor)", cl))
    ob["others"] = others
    return ob


ALLOW = {  # entry: obstacles it may touch by design
    "splash shield, hood shower": ("fumehood shower (spray floor)", "point_of_use fume hood"),
    "kits, rePowder": ("repowder b570",), "kits, between the Shuttles": ("vlm b570",),
    "kits, Aconity MIDI": ("aconity b570",), "kits, DED": ("ded b570",), "kits, EOS M 400-4": ("eos_m400 b570",),
    "kits, glovebox": ("glovebox b570",),
}


def hits(key, e, ob, placed) -> list:
    """What entry e hits on the plan (empty: clear)."""
    import safety_render as SR
    sol, cl = world_rects(e)
    if sol is None:
        return []
    inside = set(e.get("in_rect", ()))
    h = []
    for k, rr in ob["rects"].items():
        if k in inside or k.startswith("rack"):
            continue
        if _rh(sol, rr, 50.0):
            h.append(f"machine {k}")
    for k, rr in racking_rects().items():
        if _rh(sol, rr, 0.0) and not (e["kind"] in ("wallcase", "airgradient", "hornstrobe", "epo") and
                                      not e.get("post")):
            h.append(k)
    h += [f"docked MiR {k}" for k, rr in ob["mirs"].items() if _rh(sol, rr, SR.MARGIN)]
    h += [f"lane {k}" for k, rr in ob["lanes"].items() if _rh(sol, rr, SR.MARGIN)]
    h += [f"pivot {k}" for k, (c, r) in ob["circles"].items() if SR._rect_circle(sol, c, r + SR.MARGIN)]
    h += [f"post {k}" for k, rr in ob["feet"].items() if _rh(sol, rr, SR.MARGIN)]
    if _rh(sol, ob["plates"], 0.0):
        h.append("the rePowder's floor plates")
    h += [k for k, rr in ob["keep"].items() if _rh(sol, rr, 0.0)]
    h += [f"Class D {i}" for i, rr in enumerate(ob["classd"]) if _rh(sol, rr, 50.0)]
    allow = ALLOW.get(key, ())
    h += [k for k, rr in ob["others"] if _rh(sol, rr, 50.0) and not any(a in k for a in allow)]
    for zk, (x0, x1, y0, y1, st, tp, what) in ZONES.items():
        kind_ok = next((v for p, v in ZONE_RULE.items() if zk.startswith(p)), ())
        if e["kind"] in kind_ok:
            continue
        if _rh(sol, (x0, x1, y0, y1), 0.0):
            h.append(f"zone: {zk}")
    h += [f"batch {k2}" for k2, s2 in placed if k2 != key and _rh(sol, s2, 50.0)]
    if cl is not None:
        h += [f"its clear floor: machine {k}" for k, rr in ob["rects"].items()
              if _rh(cl, rr, 0.0) and k not in inside and not k.startswith("rack")]
        h += [f"its clear floor: {k}" for k, rr in ob["keep"].items() if _rh(cl, rr, 0.0) and k != "aisle"]
        h += [f"its clear floor: docked MiR {k}" for k, rr in ob["mirs"].items() if _rh(cl, rr, 0.0)]
    return h


OPENINGS = {"Shuttle 1's opening": (-1250.0, 1250.0, -1700.0, -1500.0),     # vlm.OPEN_W: what slides onto a tray
             "Shuttle 2's opening": (3630.0 - 1250.0, 3630.0 + 1250.0, -1700.0, -1500.0)}   # passes here


def mesh_footprints() -> dict:
    """{entry: (x0, x1, y0, y1)} of every prop's drawn meshes, world plan, for the props that hang on a wall, a post or
    a machine (they have no floor footprint in local_rects, so place_check alone can't see them over a machine)."""
    from scene import T
    import safety_other as SO
    _mats()
    out = {}
    for k, e in ENTRIES.items():
        if e["kind"] in WORLD_KINDS or local_rects(e)[0] is not None or e["kind"] in ("plate", "h2", "roofbox"):
            continue
        M = T((e["x"], e["y"], 0.0)) @ SO._rot(e["face"])
        b = None
        for name, (mesh, mat) in BUILDERS[e["kind"]](e).items():
            if "strut" in name or "post" in name:          # the post itself stands where its own spot is
                continue
            bb = mesh.transform(M, inplace=False).bounds
            b = bb if b is None else (min(b[0], bb[0]), max(b[1], bb[1]), min(b[2], bb[2]), max(b[3], bb[3]),
                                      min(b[4], bb[4]), max(b[5], bb[5]))
        if b is not None:
            out[k] = (b[0], b[1], b[2], b[3], b[4], b[5])
    return out


def hanging_check(ob=None) -> list:
    """The hung props' drawn footprints against the machines (except the one each is mounted on, in_rect) and the
    span of each Shuttle's opening (what is slid onto a tray passes through it; the set-up movie's audit found a ground
    bar there, 2026-12-01)."""
    import safety_render as SR
    fl = SR.floor()
    out = []
    for k, (x0, x1, y0, y1, z0, z1) in mesh_footprints().items():
        e = ENTRIES[k]
        inside = set(e.get("in_rect", ()))
        h = [f"machine {m}" for m, rr in fl["machines"].items()
             if m not in inside and not m.startswith("charger") and _rh((x0, x1, y0, y1), rr, -1.0)]
        h += [f"{o} (z {z0:.0f}-{z1:.0f})" for o, rr in OPENINGS.items() if _rh((x0, x1, y0, y1), rr, 0.0)
              and z0 < 2000.0]
        out.append(dict(key=k, footprint=[round(v) for v in (x0, x1, y0, y1)], z=[round(z0), round(z1)], hits=h,
                        ok=not h))
    return out


def place_check() -> list:
    ob = obstacles()
    placed = [(k, world_rects(e)[0]) for k, e in ENTRIES.items() if world_rects(e)[0] is not None]
    placed += [(k, r) for k, e in ENTRIES.items() for r in extra_solids(e)]
    out = []
    for k, e in ENTRIES.items():
        sol, cl = world_rects(e)
        h = hits(k, e, ob, placed)
        out.append(dict(key=k, kind=e["kind"], at=[e["x"], e["y"]], solid=None if sol is None else
                        [round(v) for v in sol], hits=h, ok=not h, settled=e["settled"], topics=list(e["topics"])))
    return out


def solve() -> dict:
    """The nearest clear spot for each entry with search=(x0, x1, y0, y1), to paste back into ENTRIES."""
    ob = obstacles()
    placed = [(k, world_rects(e)[0]) for k, e in ENTRIES.items() if world_rects(e)[0] is not None]
    out = {}
    for k, e in ENTRIES.items():
        if "search" not in e:
            continue
        if not hits(k, e, ob, placed):
            out[k] = (e["x"], e["y"], "already clear")
            continue
        x0, x1, y0, y1 = e["search"]
        best = None
        for x in np.arange(x0, x1 + 1, 25.0):
            for y in np.arange(y0, y1 + 1, 25.0):
                d = math.hypot(x - e["x"], y - e["y"])
                if best is not None and d >= best[0]:
                    continue
                e2 = dict(e, x=float(x), y=float(y))
                pl = [(kk, s) for kk, s in placed if kk != k] + [(k, world_rects(e2)[0])]
                if not hits(k, e2, ob, pl):
                    best = (d, float(x), float(y))
        out[k] = (best[1], best[2], f"moved {best[0]:.0f} mm") if best else (e["x"], e["y"], "no clear spot")
        if best:
            ENTRIES[k] = dict(e, x=best[1], y=best[2])
            placed = [(kk, world_rects(ENTRIES[kk])[0]) for kk in ENTRIES if world_rects(ENTRIES[kk])[0] is not None]
    return out


# ================================================================================================ the arms and the walks
ARM_REACH = 1300.0              # UR12e (the UR10e renamed), notes/ur12e.md


def arm_check() -> list:
    """Each prop that stands within an arm's reach of a docked MiR250's arm base (props.ARM_LOCAL on its top), with the
    gap: these are the ones the chapters' frame-by-frame audits must see (setup_lab's scene carries them all)."""
    import animate as A
    import safety as S
    import safety_render as SR
    fl = SR.floor()
    dk = SR.dock_check(fl, S.mir_footprint())
    out = []
    for key, d in dk.items():
        xd, yd, hd = d["dock"]
        a = math.radians(hd)
        lx, ly = A.ARM_LOCAL[0], A.ARM_LOCAL[1]
        bx, by = xd + lx * math.cos(a) - ly * math.sin(a), yd + lx * math.sin(a) + ly * math.cos(a)
        for k, e in ENTRIES.items():
            sol, _ = world_rects(e)
            if sol is None:
                continue
            dx = max(sol[0] - bx, 0.0, bx - sol[1])
            dy = max(sol[2] - by, 0.0, by - sol[3])
            g = math.hypot(dx, dy)
            if g < ARM_REACH:
                out.append(dict(dock=key, prop=k, plan_gap_mm=round(g), base=[round(bx), round(by)]))
    return out


def egress_check() -> dict:
    """Walks (safety_other.walk_field's grid, round the machines grown 250 mm) to the nearest door, from every reachable
    floor cell: with the racking's door bays open, before the batch's props and after. A prop may not cut a cell off or
    add more than 0.5 m to its walk."""
    import safety_render as SR
    import safety_other as SO
    doors = [(-12800.0, -4300.0), (12800.0, -4300.0), (2500.0, -12800.0)]
    fl = SR.floor()
    x0, x1, y0, y1 = WALL_W, WALL_E, WALL_S, WALL_N
    g = SR.GRID_MM

    def field(extra):
        import heapq
        nx, ny = int((x1 - x0) / g) + 1, int((y1 - y0) / g) + 1
        xs, ys = x0 + np.arange(nx) * g, y0 + np.arange(ny) * g
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        block = np.zeros((nx, ny), bool)
        rects = [v for k, v in fl["machines"].items() if not k.startswith("charger")] + list(SO._icpms_rects().values()) \
            if SO.ICPMS_ON_FLOOR else [v for k, v in fl["machines"].items() if not k.startswith("charger")]
        rects += list(racking_rects().values()) + list(extra)
        for a, b, c, d in rects:
            block |= (X > a - SR.BODY) & (X < b + SR.BODY) & (Y > c - SR.BODY) & (Y < d + SR.BODY)
        dist = np.full((nx, ny), np.inf)
        pq = []
        for sx, sy in doors:
            i, j = int(round((sx - x0) / g)), int(round((sy - y0) / g))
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
        return dist, block

    floor_props = [world_rects(e)[0] for e in ENTRIES.values() if world_rects(e)[0] is not None
                   and e["kind"] not in ("plate", "floorsign")]
    d0, b0 = field(())
    out = dict(doors=doors, farthest_before_m=round(float(d0[np.isfinite(d0)].max()) / 1000.0, 1),
               rule="no floor cell cut off from every door; the farthest walk to a door within 100 ft (30.5 m), "
                    "IBC 1017.2's limit for a sprinklered H-2 room, the strictest that could apply if the powder "
                    "area were classed H (F-1 and S-1 allow 250 ft); no prop in the aisle, the walkway, a door's "
                    "keep-clear area. The added walk per cell is reported, not limited.")
    for mode, belts in (("normal", False), ("tour", True)):
        props_ = floor_props + [r for e in ENTRIES.values() for r in extra_solids(e, belts)]
        d1, b1 = field(props_)
        reach0 = np.isfinite(d0)
        cut = reach0 & ~np.isfinite(d1) & ~b1
        both = reach0 & np.isfinite(d1)
        worse = (d1 - d0)[both]
        far = float(d1[np.isfinite(d1)].max())
        out[mode] = dict(belts_up=belts, farthest_m=round(far / 1000.0, 1), cells_cut_off=int(cut.sum()),
                         worst_added_m=round(float(worse.max()) / 1000.0, 2),
                         cells_over_1m_added=int((worse > 1000.0).sum()),
                         ok=bool(cut.sum() == 0 and far <= 30500.0))
    return out


def report() -> dict:
    places = place_check()
    hung = hanging_check()
    rep = dict(places=places, places_ok=all(p["ok"] for p in places), hung=hung, hung_ok=all(h["ok"] for h in hung),
               arms=arm_check(), egress=egress_check(),
               rack_open={f"{r}{b}": v for (r, b), v in RACK_OPEN.items()},
               zones={k: dict(rect=list(v[:4]), style=v[4], topics=list(v[5]), what=v[6]) for k, v in ZONES.items()},
               off_floor=[dict(topic=t, item=i, why=w) for t, i, w in ROWS_OFF_FLOOR],
               counts=count_by_topic())
    (OUT / "safety_batch.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    bad = [(p["key"], p["hits"]) for p in places if p["hits"]] + [(h["key"], h["hits"]) for h in hung if h["hits"]]
    print(json.dumps(dict(bad=bad, arms=rep["arms"], egress=rep["egress"]), indent=1, default=float))
    print("->", (OUT / "safety_batch.json").relative_to(HERE))
    return rep


def count_by_topic() -> dict:
    out: dict = {}
    for k, e in ENTRIES.items():
        for t in e["topics"]:
            out.setdefault(t, []).append(k)
    return out



# ================================================================================================ the props (3-D)
# Simple stand-ins, as point_of_use.py's: drawn to read from above and from the floor, not makers' models. Each builder
# returns {name: (PolyData, material)} in the prop's frame (front to -y, back on y = 0, z up from the floor), or in the
# world for the kinds that are placed piece by piece ("world" below).
WORLD_KINDS = ("stanchions", "elecbay", "headers")


def _pu():
    import point_of_use as PU
    return PU


def _mats():
    import safety as S
    S.MATS.update({
        "sb_yellow": (0.96, 0.78, 0.06, 1.0, 0.3), "sb_red": (0.80, 0.08, 0.06, 1.0, 0.3),
        "sb_grey": (0.55, 0.57, 0.60, 1.0, 0.4), "sb_dark": (0.20, 0.21, 0.23, 1.0, 0.3),
        "sb_wall": (0.86, 0.86, 0.84, 1.0, 0.1), "sb_glass": (0.70, 0.85, 0.95, 0.30, 0.8),
        "sb_copper": (0.80, 0.45, 0.22, 1.0, 0.7), "sb_amber": (1.00, 0.62, 0.10, 1.0, 0.5),
        "sb_exit": (0.05, 0.62, 0.30, 1.0, 0.3), "sb_steel": (0.74, 0.76, 0.78, 1.0, 0.7),
        "sb_hatch_r": (0.85, 0.12, 0.10, 1.0, 0.05), "sb_hatch_w": (0.97, 0.97, 0.95, 1.0, 0.05),
        "sb_hatch_y": (0.98, 0.80, 0.08, 1.0, 0.05), "sb_hatch_k": (0.08, 0.08, 0.09, 1.0, 0.05),
        "sb_line": (0.98, 0.98, 0.96, 1.0, 0.05), "sb_cyl_ar": (0.20, 0.55, 0.35, 1.0, 0.5),
        "sb_cyl_n2": (0.10, 0.10, 0.11, 1.0, 0.5), "sb_duct": (0.80, 0.82, 0.84, 1.0, 0.6),
        "sb_white": (0.95, 0.95, 0.93, 1.0, 0.3), "sb_blue": (0.12, 0.35, 0.75, 1.0, 0.3),
        "sb_green": (0.00, 0.55, 0.30, 1.0, 0.3), "sb_orange": (0.97, 0.45, 0.05, 1.0, 0.3),
        # round 18: the 3 mm bond plates in a material of their own (sb_steel's colour), so floor_meshes merges them
        # into a mesh 3 mm tall, which collide.Movers takes as floor (FLOOR_MM): merged with the batch's tall steel
        # parts, a MiR250 driving onto a plate read as 32 frames of collision in chapter 5's first round-18 render
        "sb_plate": (0.74, 0.76, 0.78, 1.0, 0.7),
        # round 21: the SDS station's tablet screen (#486)
        "sb_screen": (0.62, 0.86, 0.98, 1.0, 0.6),
    })
    return S


def _b(x0, x1, y0, y1, z0, z1):
    return _pu()._box(x0, x1, y0, y1, z0, z1)


def _c(x, y, z0, r, h, d=(0, 0, 1), res=24):
    return _pu()._cyl(x, y, z0, r, h, d, res)


def _a(p, name, mesh, mat):
    # round 21: a part of the same name in another material is kept apart. safety._add merges by name and keeps the
    # last material, so until round 21 the gas bank's cylinders were all one colour, the RESPIRATOR REQUIRED plate
    # took the SDS binder's red, and each striped tape or chain (the lift bay's, the viewing bay's belts) one colour
    if name in p and p[name][1] != mat:
        name = f"{name} {mat}"
    _pu()._add(p, name, mesh, mat)


def _cross(p, x, y, z, s, mat="sb_white"):
    _a(p, "cross", _b(x - s / 2, x + s / 2, y - 2, y, z - s / 6, z + s / 6), mat)
    _a(p, "cross", _b(x - s / 6, x + s / 6, y - 2, y, z - s / 2, z + s / 2), mat)


def _post(p, h=1800.0, mat="galv"):
    _a(p, "strut post", _b(-21, 21, -21, 21, 0, h), mat)
    _a(p, "strut base", _b(-100, 100, -100, 100, 0, 10), mat)


def cab_parts(e) -> dict:
    """A steel safety cabinet on 50 mm feet: two doors (or one), a handle, a label band near the top."""
    w, d, h = e["w"], e["d"], e["h"]
    p: dict = {}
    _a(p, "cab body", _b(-w / 2, w / 2, -d, 0, 50, h), e["mat"])
    for x in (-w / 2 + 40, w / 2 - 40):
        _a(p, "cab feet", _b(x - 25, x + 25, -d + 40, -40, 0, 50), "sb_dark")
    if e.get("doors", 1) == 2:
        _a(p, "cab seam", _b(-3, 3, -d - 2, -d, 70, h - 20), "sb_dark")
        for x in (-60, 60):
            _a(p, "cab handle", _b(x - 10, x + 10, -d - 22, -d, h * 0.45, h * 0.45 + 150), "sb_dark")
    else:
        _a(p, "cab handle", _b(w / 2 - 70, w / 2 - 50, -d - 22, -d, h * 0.45, h * 0.45 + 150), "sb_dark")
    if e.get("band"):
        _a(p, "cab band", _b(-w / 2 + 30, w / 2 - 30, -d - 2, -d, h - 260, h - 140), e["band"])
    if e.get("gfci"):                 # round 21 (#484): the lift bay's 120 V, 20 A GFCI receptacle, its in-use cover
        _a(p, "cab gfci box", _b(-w / 2 + 40, -w / 2 + 160, -d - 75, -d, 420, 580), "sb_grey")
        _a(p, "cab gfci cover", _b(-w / 2 + 50, -w / 2 + 150, -d - 85, -d - 75, 430, 570), "sb_glass")
    return p


def can_parts(e) -> dict:
    p: dict = {}
    _a(p, "can", _c(0, 0, 0, e["r"], e["h"]), e["mat"])
    _a(p, "can lid", _c(0, 0, e["h"], e["r"] + 8, 25), e.get("lid", e["mat"]))
    return p


def fbox_parts(e) -> dict:
    p: dict = {}
    w, d, h = e["w"], e["d"], e["h"]
    _a(p, "box", _b(-w / 2, w / 2, -d, 0, 0, h), e["mat"])
    if e.get("band"):
        _a(p, "box band", _b(-w / 2 - 1, w / 2 + 1, -d - 1, 1, h * 0.55, h * 0.70), e["band"])
    return p


def wallcase_parts(e) -> dict:
    """A case on a wall, a machine's side or a strut post (post=True: the post at the origin, the case on its front)."""
    p: dict = {}
    w, d, h, z = e["w"], e["d"], e["h"], e["z"]
    y0 = 0.0
    sign = e.get("sign")              # round 21: (face, band) of a sign over the case (#487's HEARING PROTECTION)
    if e.get("post"):
        _post(p, max(z + h + (420.0 if sign else 150.0), 1600.0))
        y0 = -21.0
    _a(p, "case", _b(-w / 2, w / 2, y0 - d, y0, z, z + h), e["mat"])
    if e.get("band"):
        _a(p, "case band", _b(-w / 2 + 20, w / 2 - 20, y0 - d - 2, y0 - d, z + h - 90, z + h - 30), e["band"])
    if sign:
        sw = max(w, 250.0)
        _a(p, "case sign", _b(-sw / 2, sw / 2, y0 - 4, y0, z + h + 40, z + h + 340), sign[0])
        _a(p, "case sign band", _b(-sw / 2 + 15, sw / 2 - 15, y0 - 6, y0 - 4, z + h + 250, z + h + 320), sign[1])
    if e.get("door_sign"):            # round 21 (#472): RESPIRATORS on the cabinet's door
        _a(p, "case door sign", _b(-w * 0.3, w * 0.3, y0 - d - 4, y0 - d, z + h * 0.45, z + h * 0.62), e["door_sign"])
    if e.get("cross"):
        _cross(p, 0.0, y0 - d - 1, z + h / 2, min(w, h) * 0.45)
    if e.get("stool"):
        _a(p, "stool", _b(-170, 170, -260, -60, 0, 420), "sb_grey")
    return p


def abcwall_parts(e) -> dict:
    """safety_other's B456 on its hook, on a wall: its frame's y = 0 is the wall's face."""
    import safety_other as SO
    return {k: v for k, v in SO.rack_parts("lab").items() if not k.startswith("abc mount u-bolts")}


def door_parts(e) -> dict:
    """An exit door in an opened rack bay (#477): the wall panel that fills the bay, the 36 in leaf with a panic bar, the
    exit sign and emergency light over it, and beside it the pull station, horn/strobe, evacuation map, phone, the
    no-food sign (#479) and a camera; the H2 horn/strobe (#471) hangs on the rack upright next to it. side: +1 for the
    west wall (local x is world +y), -1 for the east (local x is world -y)."""
    sd = e["side"]

    def lx(wy):
        return sd * (wy - e["y"])
    x0, x1 = sorted((lx(-6381.0), lx(-3714.0)))
    w = e.get("w", 36 * IN)
    p: dict = {}
    H = 3600.0
    # the panel, in two pieces either side of the opening and one over it
    _a(p, "door wall", _b(x0, -w / 2 - 60, 0, 60, 0, H), "sb_wall")
    _a(p, "door wall", _b(w / 2 + 60, x1, 0, 60, 0, H), "sb_wall")
    _a(p, "door wall", _b(-w / 2 - 60, w / 2 + 60, 0, 60, 2190, H), "sb_wall")
    _a(p, "door frame", _b(-w / 2 - 60, -w / 2, -10, 60, 0, 2190), "sb_dark")
    _a(p, "door frame", _b(w / 2, w / 2 + 60, -10, 60, 0, 2190), "sb_dark")
    _a(p, "door frame", _b(-w / 2 - 60, w / 2 + 60, -10, 60, 2134, 2190), "sb_dark")
    _a(p, "door leaf", _b(-w / 2, w / 2, 10, 55, 0, 2134), "sb_grey")
    _a(p, "panic bar", _b(-w / 2 + 60, w / 2 - 60, -40, 10, 990, 1060), "sb_steel")
    _a(p, "exit sign", _b(-180, 180, -60, 0, 2300, 2480), "sb_exit")
    _a(p, "emergency light", _b(-260, 260, -90, 0, 2510, 2590), "sb_white")
    _a(p, "pull station", _b(lx(-5050.0) - 55, lx(-5050.0) + 55, -45, 0, 1100, 1250), "sb_red")
    _a(p, "horn/strobe", _b(lx(-5800.0) - 60, lx(-5800.0) + 60, -60, 0, 2240, 2380), "sb_red")
    _a(p, "evacuation map", _b(lx(-6000.0) - 140, lx(-6000.0) + 140, -12, 0, 1305, 1735), "sb_white")
    if e.get("phone"):
        _a(p, "emergency phone", _b(lx(-5500.0) - 90, lx(-5500.0) + 90, -90, 0, 1120, 1360), "sb_red")
    _a(p, "no-food sign", _b(lx(-3800.0) - 180, lx(-3800.0) + 180, -4, 0, 1450, 1700), "sb_red")
    _a(p, "camera", _c(0.0, -70.0, 3420.0, 70.0, 110.0, res=16), "sb_white")
    return p


def wall_parts(e) -> dict:
    """A plain wall panel filling an opened run of rack bays (round 21 V2: behind the ICP-MS station), from world y0 to
    y1 on the east wall (local x is world -y, as door_parts' side -1)."""
    p: dict = {}
    x0, x1 = sorted((e["y"] - e["y0"], e["y"] - e["y1"]))
    _a(p, "wall panel", _b(x0, x1, 0, 60, 0, 3600.0), "sb_wall")
    return p


def glazing_parts(e) -> dict:
    """The visitors' gallery window in rack W's bay 0 (#475): framed glass 2,740 mm tall, a mullion, a sill."""
    p: dict = {}
    hw = (RACK_BAY - 76.0) / 2
    _a(p, "glazing", _b(-hw, hw, 10, 30, 600, 2740), "sb_glass")
    _a(p, "glazing frame", _b(-hw, hw, 0, 60, 0, 600), "sb_wall")
    _a(p, "glazing frame", _b(-hw, hw, 0, 60, 2740, 3600), "sb_wall")
    for x in (-hw, -25.0, hw - 50):
        _a(p, "glazing mullion", _b(x, x + 50, 0, 60, 600, 2740), "sb_dark")
    return p


def stanchion_parts(e) -> dict:
    """World: black posts 1 m tall on round bases, yellow-and-black belts between them (the gates' belts stowed)."""
    p: dict = {}
    pts = e["posts"]
    for x, y in pts:
        _a(p, "stanchion", _c(x, y, 0, 30, 960), "sb_dark")
        _a(p, "stanchion base", _c(x, y, 0, 170, 25), "sb_dark")
    for i in range(len(pts) - 1):
        if (i, i + 1) in e.get("gates", ()):
            continue
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        lx_, ly_ = xb - xa, yb - ya
        n = max(int(math.hypot(lx_, ly_) // 300), 1)
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            a_ = (xa + lx_ * t0, ya + ly_ * t0)
            b_ = (xa + lx_ * t1, ya + ly_ * t1)
            mat = "sb_hatch_y" if k % 2 == 0 else "sb_hatch_k"
            _a(p, "belt", _b(min(a_[0], b_[0]) - 2, max(a_[0], b_[0]) + 2, min(a_[1], b_[1]) - 2,
                             max(a_[1], b_[1]) + 2, 880, 930), mat)
    return p


def floorsign_parts(e) -> dict:
    p: dict = {}
    _a(p, "floor sign", _b(-150, 150, -60, 60, 0, 620), "sb_yellow")
    return p


def exitsign_parts(e) -> dict:
    """A double-faced exit sign on a flag bracket (or on a drop rod from the light rows)."""
    p: dict = {}
    z = e["z"]
    _a(p, "exit sign", _b(-160, 160, -15, 15, z, z + 190), "sb_exit")
    if e.get("drop"):
        _a(p, "exit sign rod", _c(0.0, 0.0, z + 190, 6, 10200.0 - z - 190, res=8), "sb_dark")
    else:
        _a(p, "exit sign bracket", _b(-10, 10, -15, 150, z + 190, z + 210), "sb_dark")
    return p


def hornstrobe_parts(e) -> dict:
    p: dict = {}
    z = e["z"]
    _a(p, "horn/strobe", _b(-60, 60, -60, 0, z, z + 140), "sb_red" if not e.get("amber") else "sb_dark")
    _a(p, "strobe lens", _b(-40, 40, -70, -60, z + 80, z + 130), "sb_amber" if e.get("amber") else "sb_white")
    return p


def dome_parts(e) -> dict:
    p: dict = {}
    _a(p, "camera", _c(0.0, -70.0, e["z"], 70.0, 110.0, res=16), "sb_white")
    _a(p, "camera mount", _b(-40, 40, -70, 0, e["z"] + 110, e["z"] + 140), "sb_white")
    return p


def isoboard_parts(e) -> dict:
    """#474's P2 isolation board with #481's lockable disconnect (setup_lab's box, lowered to 1.3-1.76 m), on the
    Shuttle's back: a strut frame, the dock breakers' panel, the valve rail with lockable quarter-turn valves, and (on
    Shuttle 1) lockout station A."""
    p: dict = {}
    for x in (-560, 560):
        _a(p, "iso strut", _b(x - 21, x + 21, -42, 0, 500, 2300), "galv")
    _a(p, "iso strut", _b(-560, 560, -42, 0, 2260, 2300), "galv")
    _a(p, "iso breakers", _b(200, 520, -140, -42, 1250, 1900), "sb_grey")
    _a(p, "iso valve rail", _b(-520, 520, -100, -42, 800, 850), "sb_steel")
    for i in range(8):
        x = -470 + i * 130
        _a(p, "iso valves", _c(x, -110, 760, 18, 130), "sb_red" if i % 2 else "sb_yellow")
    if e.get("station"):
        _a(p, "lockout station A", _b(-520, -220, -110, -42, 1300, 1800), "sb_red")
        _a(p, "lockout station A cover", _b(-510, -230, -114, -110, 1310, 1790), "sb_glass")
    return p


def epo_parts(e) -> dict:
    """#481's EPO station on #483's e-stop post: a yellow box with a red button under a hinged clear cover, beside the
    e-stop at the same height (one emergency point)."""
    p: dict = {}
    _a(p, "epo", _b(70, 210, -110, -21, 1130, 1290), "sb_yellow")
    _a(p, "epo button", _c(140, -110, 1210, 24, 25, d=(0, -1, 0), res=16), "sb_red")
    _a(p, "epo cover", _b(65, 215, -150, -110, 1125, 1295), "sb_glass")
    _a(p, "epo bracket", _b(21, 70, -60, -21, 1150, 1270), "galv")
    return p


def gasbank_parts(e) -> dict:
    """#470's bank: a strut frame along local x, eight cylinders in a row chained at two heights, the argon changeover
    manifold over two of them, the signs over the bank."""
    p: dict = {}
    L = e["length"]
    n = e["n"]
    for x in (-L / 2, L / 2):
        _a(p, "bank frame", _b(x - 21, x + 21, -42, 0, 0, 1900), "galv")
    for z in (700.0, 1250.0):
        _a(p, "bank frame", _b(-L / 2, L / 2, -42, 0, z, z + 42), "galv")
        _a(p, "bank chains", _b(-L / 2, L / 2, -300, -290, z, z + 12), "sb_steel")
    pitch = L / n
    for i in range(n):
        x = -L / 2 + pitch * (i + 0.5)
        mat = "sb_cyl_ar" if i < 3 else "sb_cyl_n2" if i < 6 else "sb_grey"
        _a(p, "cylinders", _c(x, -165, 0, 115, 1450), mat)
        _a(p, "cylinder caps", _c(x, -165, 1450, 60, 130), "sb_steel")
    _a(p, "manifold", _b(-L / 2 + 50, -L / 2 + 2 * pitch, -120, -42, 1550, 1800), "sb_steel")
    _a(p, "bank signs", _b(-450, 450, -46, -42, 2000, 2250), "sb_white")
    return p


def handtruck_parts(e) -> dict:
    p: dict = {}
    for x in (-180, 180):
        _a(p, "truck wheels", _c(x, -150, 130, 130, 50, d=(1, 0, 0)), "sb_dark")
    _a(p, "truck frame", _b(-160, 160, -120, -80, 60, 1300), "sb_red")
    _a(p, "truck nose", _b(-160, 160, -300, -80, 40, 60), "sb_red")
    return p


def gaspanel_parts(e) -> dict:
    p: dict = {}
    z = e["z"]
    if e.get("post"):
        _post(p, z + 550.0)
        y0 = -21.0
        q = {}
        _a(q, "gas panel", _b(-150, 150, -70, 0, z, z + 400), "sb_grey")
        for x in (-70, 70):
            _a(q, "gas gauges", _c(x, -70, z + 300, 35, 15, d=(0, -1, 0), res=16), "sb_white")
        _a(q, "gas valve", _b(-25, 25, -110, -70, z + 120, z + 170), "sb_yellow")
        for n_, (m_, mat_) in q.items():
            _a(p, n_, m_.translate((0.0, y0, 0.0), inplace=False), mat_)
        return p
    _a(p, "gas panel", _b(-150, 150, -70, 0, z, z + 400), "sb_grey")
    for x in (-70, 70):
        _a(p, "gas gauges", _c(x, -70, z + 300, 35, 15, d=(0, -1, 0), res=16), "sb_white")
    _a(p, "gas valve", _b(-25, 25, -110, -70, z + 120, z + 170), "sb_yellow")
    return p


def h2_parts(e) -> dict:
    p: dict = {}
    z = e["z"]
    _a(p, "h2 head", _b(-80, 80, -60, 60, z - 180, z), "sb_white")
    _a(p, "h2 sensor", _c(0, 0, z - 230, 25, 50), "sb_dark")
    return p


def roofbox_parts(e) -> dict:
    """A spark-resistant vent fan on a Shuttle's roof (#471, ask Kardex)."""
    import vlm as V
    p: dict = {}
    z = V.UNIT_H
    w, d, h = e["w"], e["d"], e["h"]
    _a(p, "roof fan", _b(-w / 2, w / 2, -d / 2, d / 2, z, z + h), "sb_grey")
    _a(p, "roof fan hood", _c(0, 0, z + h, w * 0.42, 80), "sb_steel")
    return p


# round 21: POU_PLATE_MAT=sb_steel puts the plates back on the batch's steel, as round 18's first renders had them,
# so that an audit can show their frames come back (out/collisions/<clip>_r20_oldplates.json); never set for a render
PLATE_MAT = os.environ.get("POU_PLATE_MAT", "sb_plate")


def plate_parts(e) -> dict:
    """A flush 304 stainless bonding plate under a dock (#485, atom_ground.py's design)."""
    p: dict = {}
    _a(p, "bond plate", _b(-300, 300, -200, 200, 0, 3), PLATE_MAT)
    return p


def bondpoint_parts(e) -> dict:
    """Beside a Shuttle's opening (#485): a copper ground bar on standoffs with a bonding clamp on its lead, and the
    amber/green bond lamp at eye height."""
    p: dict = {}
    z = e["z"]
    _a(p, "ground bar", _b(-20, 20, -45, -25, z - 560, z - 260), "sb_copper")
    for zz in (z - 540, z - 280):
        _a(p, "ground bar standoffs", _c(0, -25, zz, 12, 25, d=(0, 1, 0), res=8), "sb_dark")
    _a(p, "bond lamp", _b(-40, 40, -70, 0, z, z + 160), "sb_dark")
    _a(p, "bond lamp lens", _b(-25, 25, -74, -70, z + 90, z + 140), "sb_green")
    _a(p, "bond lamp lens", _b(-25, 25, -74, -70, z + 20, z + 70), "sb_amber")
    return p


def airgradient_parts(e) -> dict:
    p: dict = {}
    z = e["z"]
    _a(p, "airgradient", _b(-66, 66, -36, 0, z, z + 131), "sb_white")
    _a(p, "airgradient display", _b(-40, 40, -38, -36, z + 50, z + 100), "sb_dark")
    return p


def table_parts(e) -> dict:
    """A heat-resistant landing plate on a steel stand (#478): 600 x 400 mm, 850 mm up."""
    p: dict = {}
    for x in (-270, 270):
        for y in (-170, 170):
            _a(p, "table legs", _b(x - 20, x + 20, y - 20, y + 20, 0, 840), "sb_steel")
    _a(p, "landing plate", _b(-300, 300, -200, 200, 840, 860), "sb_dark")
    return p


def shield_parts(e) -> dict:
    p: dict = {}
    _a(p, "splash shield", _b(-e["w"] / 2, e["w"] / 2, -20, 0, 0, e["h"]), "sb_glass")
    _a(p, "splash shield feet", _b(-e["w"] / 2, e["w"] / 2, -120, 100, 0, 15), "sb_dark")
    return p


KIT = {  # the cases on a station's kit board (#478, #476, #485, #487): (width, depth, z0, z1, material, mark)
    "blanket": (170.0, 90.0, 1450.0, 1790.0, "sb_red", None),
    "burn": (190.0, 100.0, 1450.0, 1790.0, "sb_green", "cross"),
    "vial": (190.0, 120.0, 1150.0, 1400.0, "sb_yellow", None),
    "ground": (190.0, 40.0, 1240.0, 1290.0, "sb_copper", None),
    "noise": (190.0, 6.0, 1170.0, 1400.0, "sb_blue", None),
}


def kitboard_parts(e, post: bool = False) -> dict:
    """The kits on a B570's post: a 420 mm board on an arm off the post's side (wing -1: to local -x, +1: to +x), above
    the extinguisher (its top is under 42 in) and below the CLASS D sign's band."""
    p: dict = {}
    if post:
        _post(p, 2150.0, "post_red")
    wing = e.get("wing", -1)
    if wing == 0:                    # on the post's back, centred, its cases facing +y: built facing -y, turned 180
        q = kitboard_parts(dict(e, wing=-1))
        out = {}
        from scene import T, R
        M = R((0, 0, 1), 180.0) @ T((230.0, 0.0, 0.0))
        for n_, (m_, mat_) in q.items():
            if "arm" in n_:
                continue
            _a(out, n_, m_.transform(M, inplace=False), mat_)
        if post:
            _post(out, 2150.0, "post_red")
        return out
    xa, xb = (-440.0, -20.0) if wing < 0 else (20.0, 440.0)
    _a(p, "kit board arm", _b(min(xa, xb), max(xa, xb), -21, 21, 1820, 1850), "galv")
    _a(p, "kit board", _b(xa, xb, -41, -21, 1120, 1820), "pou_board")
    slots = {"blanket": (xa + 20, xa + 190), "burn": (xb - 210, xb - 20), "vial": (xa + 20, xa + 210),
             "ground": (xb - 210, xb - 20), "noise": (xb - 210, xb - 20)}
    for k in e["kits"]:
        w, d, z0, z1, mat, mark = KIT[k]
        a_, b_ = slots[k]
        _a(p, f"kit {k}", _b(a_, b_, -41 - d, -41, z0, z1), mat)
        if mark == "cross":
            _cross(p, (a_ + b_) / 2, -41 - d - 1, (z0 + z1) / 2, 100.0)
    return p


def elecbay_parts(e) -> dict:
    """World: #481's electrical bay behind the Shuttles: a wall board on the north wall, strut, the two dry-type
    transformers on pads, the three panelboards on strut 150 mm off the wall (tops at 1.83 m), the bay's sign."""
    p: dict = {}
    x0, x1 = EP.BAY_X
    _a(p, "elec wall", _b(x0, x1, WALL_N - 100, WALL_N, 0, 3200), "sb_wall")
    for k, lab, (a_, b_, c_, d_), f, v, cnd, h, n in EP.GEAR:
        if k.startswith("DS"):
            continue
        if k.startswith("T"):
            _a(p, "transformer pad", _b(a_ - 40, b_ + 40, c_ - 40, d_ + 40, 0, 100), "sb_grey")
            _a(p, "transformers", _b(a_, b_, c_, d_, 100, 100 + h), "sb_grey")
            for zz in (400.0, 600.0, 800.0, 1000.0):
                _a(p, "transformer louvres", _b(a_ + 80, b_ - 80, c_ - 3, c_, zz, zz + 40), "sb_dark")
        else:
            _a(p, "panel strut", _b(a_ - 40, b_ + 40, d_, d_ + 150, 300, 2000), "galv")
            _a(p, "panelboards", _b(a_, b_, c_, d_, h - 1500.0, h), "sb_grey")
            _a(p, "panel doors", _b(a_ + 30, b_ - 30, c_ - 3, c_, h - 1450.0, h - 50.0), "sb_steel")
    _a(p, "elec sign", _b(1500, 2300, WALL_N - 104, WALL_N - 100, 2300, 2700), "sb_yellow")
    return p


def headers_parts(e) -> dict:
    """World: #480's two exhaust headers (DN100 powder, 5 in fume) from each Shuttle's right-hand side at the floor, up
    its back-right corner to 2.7 m and over the north corridor to the north wall."""
    import vlm as V
    p: dict = {}
    yb = V.UNIT_D / 2 + V.SKIN
    for xc in (0.0, 3630.0):
        xr = xc + V.UNIT_W / 2 + V.SKIN
        for (dx, r, mat) in ((60.0, 57.0, "sb_duct"), (190.0, 67.0, "sb_duct")):
            x = xr + dx
            _a(p, "exhaust header", _c(x, -1200.0, r, r, yb - 120.0 + 1200.0, d=(0, 1, 0), res=16), mat)
            _a(p, "exhaust riser", _c(x, yb - 120.0 + dx / 3, 0, r, 2700.0, res=16), mat)
            _a(p, "exhaust over corridor", _c(x, yb - 120.0 + dx / 3, 2700.0 - r, r, WALL_N - (yb - 120.0), d=(0, 1, 0),
                                              res=16), mat)
    return p


# ------------------------------------------------------------------------- round 21: four topics' props (#484, #472,
# #486, #487), what the integration plan's V3 found close to documents only (notes/integration-plan-2026-12-05.md)
def _tape_rect(p, x0, x1, y0, y1, t=100.0, step=150.0):
    """A taped outline, yellow and black stripes t wide, 1.5 mm up (the bay's MiR Fleet forbidden zone)."""
    for (a0, a1, b0, b1, along) in ((x0, x1, y0, y0 + t, "x"), (x0, x1, y1 - t, y1, "x"), (x0, x0 + t, y0 + t, y1 - t, "y"),
                                    (x1 - t, x1, y0 + t, y1 - t, "y")):
        L = (a1 - a0) if along == "x" else (b1 - b0)
        for i in range(int(math.ceil(L / step))):
            mat = "sb_hatch_y" if i % 2 == 0 else "sb_hatch_k"
            if along == "x":
                _a(p, "bay tape", _b(a0 + i * step, min(a0 + (i + 1) * step, a1), b0, b1, 0.0, 1.5), mat)
            else:
                _a(p, "bay tape", _b(a0, a1, b0 + i * step, min(b0 + (i + 1) * step, b1), 0.0, 1.5), mat)


def liftbay_parts(e) -> dict:
    """#484's lift bay (round 21): the taped bay (w along local x, d deep; its back on y = 0), a 32 ft electric slab
    scissor parked in it (Genie GS-3246 class: 1,170 x 2,440 mm chassis, 2.4 m stowed with the rails up), its charger
    lead to the GFCI receptacle on the gear cabinet behind the bay, and the drop-zone kit kept standing round the lift:
    eight stanchions with chain and the two OVERHEAD WORK - KEEP OUT signs on it (working-at-height.md sections 4-6)."""
    p: dict = {}
    w, d = e["w"], e["d"]
    _tape_rect(p, -w / 2, w / 2, -d, 0.0)
    yc = -d / 2
    L2, W2 = 1220.0, 585.0
    # the lift: wheels, chassis, the folded scissor stack, the deck, the rails, the control box
    for sx in (-1, 1):
        for sy in (-1, 1):
            y0 = yc - W2 + 10 if sy < 0 else yc + W2 - 140
            _a(p, "lift wheels", _c(sx * (L2 - 330), y0, 190, 190, 130, d=(0, 1, 0), res=20), "sb_dark")
    _a(p, "lift chassis", _b(-L2, L2, yc - W2 + 150, yc + W2 - 150, 110, 690), "sb_orange")
    _a(p, "lift chassis", _b(-L2 + 520, L2 - 520, yc - W2, yc + W2, 300, 690), "sb_orange")
    for sy in (-1, 1):
        yy = yc + sy * (W2 - 120)
        for i, z in enumerate((700.0, 800.0, 900.0, 1000.0)):
            _a(p, "lift scissors", _b(-L2 + 120, L2 - 120, yy - 35, yy + 35, z, z + 70), "sb_dark")
    _a(p, "lift deck", _b(-L2, L2, yc - W2, yc + W2, 1080, 1180), "sb_steel")
    for x in (-L2 + 20, 0.0, L2 - 20):
        for sy in (-1, 1):
            yy = yc + sy * (W2 - 20)
            _a(p, "lift rails", _b(x - 20, x + 20, yy - 20, yy + 20, 1180, 2280), "sb_yellow")
    for sy in (-1, 1):
        yy = yc + sy * (W2 - 20)
        for z in (1700.0, 2240.0):
            _a(p, "lift rails", _b(-L2, L2, yy - 20, yy + 20, z, z + 40), "sb_yellow")
    for x in (-L2 + 20, L2 - 20):
        for z in (1700.0, 2240.0):
            _a(p, "lift rails", _b(x - 20, x + 20, yc - W2, yc + W2, z, z + 40), "sb_yellow")
    _a(p, "lift control box", _b(L2 - 300, L2 - 60, yc - W2 - 120, yc - W2 + 20, 1960, 2160), "sb_dark")
    # the charger lead: from the chassis' back end along the floor to the gear cabinet's GFCI box (e["lead_to"],
    # local x, y of the box's face)
    lx, ly = e.get("lead_to", (-1100.0, 100.0))
    xs = -L2 if lx < 0 else L2
    _a(p, "lift charger lead", _b(xs - 16 if xs < 0 else xs, xs if xs < 0 else xs + 16, yc - 8, yc + 8, 0, 320),
       "sb_dark")
    _a(p, "lift charger lead", _b(min(xs, lx), max(xs, lx), yc - 8, yc + 8, 0, 16), "sb_dark")
    _a(p, "lift charger lead", _b(lx - 8, lx + 8, min(yc, ly - 40), max(yc, ly - 40), 0, 16), "sb_dark")
    _a(p, "lift charger lead", _b(lx - 8, lx + 8, ly - 56, ly - 40, 0, 500), "sb_dark")
    # the drop-zone kit: eight stanchions 300 mm in from the tape, chained round the lift, two signs on the chain
    inx, iny = w / 2 - 300.0, 300.0
    pts = [(-inx, -iny), (0.0, -iny), (inx, -iny), (inx, yc), (inx, -d + iny), (0.0, -d + iny), (-inx, -d + iny),
           (-inx, yc)]
    for x, y in pts:
        _a(p, "kit stanchions", _c(x, y, 0, 30, 960, res=12), "sb_yellow")
        _a(p, "kit stanchion bases", _c(x, y, 0, 160, 25, res=16), "sb_dark")
    for i in range(len(pts)):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]
        n = max(int(math.hypot(xb - xa, yb - ya) // 200), 1)
        for k in range(n):
            a_ = (xa + (xb - xa) * k / n, ya + (yb - ya) * k / n)
            b_ = (xa + (xb - xa) * (k + 1) / n, ya + (yb - ya) * (k + 1) / n)
            _a(p, "kit chain", _b(min(a_[0], b_[0]) - 6, max(a_[0], b_[0]) + 6, min(a_[1], b_[1]) - 6,
                                 max(a_[1], b_[1]) + 6, 850, 862), "sb_hatch_y" if k % 2 == 0 else "sb_hatch_k")
    for y in (-iny, -d + iny):                 # OVERHEAD WORK - KEEP OUT, on the long sides' chain
        _a(p, "kit sign", _b(-720, -280, y - 3, y + 3, 560, 840), "sb_yellow")
        _a(p, "kit sign band", _b(-700, -300, y - 5, y + 5, 760, 820), "sb_hatch_k")
    return p


def papr_parts(e) -> dict:
    """#472's PAPR charging shelf on the respirator cabinet (round 21): a steel shelf, the 3M TR-642 charger with four
    TR-830 batteries, a TR-800 blower and its hood (the cabinet's settled text had it; nothing drew it)."""
    p: dict = {}
    z = e["z"]
    _a(p, "papr shelf", _b(-305, 305, -300, 0, z, z + 20), "sb_steel")
    _a(p, "papr charger", _b(-280, 120, -230, -30, z + 20, z + 110), "sb_dark")
    for i in range(4):
        x = -250 + i * 95
        _a(p, "papr batteries", _b(x, x + 70, -200, -60, z + 110, z + 180), "pou_black")
        _a(p, "papr charger lights", _b(x + 20, x + 50, -234, -230, z + 60, z + 85), "sb_green")
    _a(p, "papr blower", _b(150, 290, -230, -80, z + 20, z + 210), "sb_dark")
    _a(p, "papr hood", _c(220, -150, z + 210, 110, 170, res=20), "sb_white")
    return p


def washsink_parts(e) -> dict:
    """#472's respirator wash station beside the cabinet (round 21), on a small stand: a stainless basin, its mixing valve
    (tempered water held under 43 C, 1910.134 App. B-2), a gooseneck, the drying rack and the cleaning kit."""
    p: dict = {}
    for x in (-250, 250):
        _a(p, "wash stand", _b(x - 20, x + 20, -420, -380, 0, 800), "sb_steel")
        _a(p, "wash stand", _b(x - 20, x + 20, -40, 0, 0, 1750), "sb_steel")
    _a(p, "wash stand", _b(-270, 270, -40, 0, 1710, 1750), "sb_steel")
    _a(p, "wash basin", _b(-250, 250, -440, -20, 800, 960), "sb_steel")
    _a(p, "wash basin water", _b(-210, 210, -400, -60, 900, 905), "sb_glass")
    _a(p, "wash drain", _c(0, -200, 300, 25, 500, res=12), "sb_steel")
    _a(p, "wash mixing valve", _b(-80, 80, -80, -20, 1000, 1150), "sb_grey")
    _a(p, "wash gooseneck", _c(0, -60, 1150, 12, 160, res=10), "sb_steel")
    _a(p, "wash gooseneck", _c(0, -60, 1310, 12, 160, d=(0, -1, 0), res=10), "sb_steel")
    _a(p, "wash drying rack", _b(-230, 230, -260, -20, 1380, 1392), "sb_steel")
    for x in (-180, -60, 60, 180):
        _a(p, "wash drying rack", _b(x - 6, x + 6, -250, -30, 1392, 1600), "sb_steel")
    _a(p, "wash kit", _b(-230, 0, -160, -20, 1210, 1340), "pou_white")
    _a(p, "wash kit band", _b(-225, -5, -162, -160, 1290, 1320), "sb_blue")
    return p


def sds_parts(e) -> dict:
    """#486's SDS station (round 21): a tablet in a locked steel wall enclosure, kiosk mode, the screen's centre at z
    (1.22 m), a green SDS header, its PoE conduit up the wall."""
    p: dict = {}
    z = e["z"]
    _a(p, "sds enclosure", _b(-170, 170, -90, 0, z - 220, z + 220), "sb_dark")
    _a(p, "sds screen", _b(-125, 125, -93, -90, z - 90, z + 85), "sb_screen")
    _a(p, "sds header", _b(-150, 150, -93, -90, z + 120, z + 200), "sb_green")
    _a(p, "sds lock", _c(150, -90, z - 150, 10, 8, d=(0, -1, 0), res=10), "sb_steel")
    _a(p, "sds conduit", _c(0, -20, z + 220, 12, 2600.0 - z - 220, res=10), "sb_steel")
    return p


def signpost_parts(e) -> dict:
    """A strut post with what hangs on its front (round 21: the powder boundary's RESPIRATOR REQUIRED sign, #472, and
    the metal powders' printed SDS binder in its pocket, #486). items: (z0, z1, w, d, mat, band or None)."""
    p: dict = {}
    top = max(it[1] for it in e["items"])
    _post(p, top + 120.0)
    for z0, z1, w, d, mat, band in e["items"]:
        _a(p, "post item", _b(-w / 2, w / 2, -21 - d, -21, z0, z1), mat)
        if band:
            _a(p, "post item band", _b(-w / 2 + 15, w / 2 - 15, -23 - d, -21 - d, z1 - (z1 - z0) * 0.3, z1 - 15),
               band)
    return p


def dusttrak_parts(e) -> dict:
    """#487's DustTrak (round 21): its charging cabinet against the rack, and the photometer on its tripod in front of
    it, the inlet 1.45 m up, ready to be carried to a station's AirGradient."""
    p: dict = {}
    _a(p, "dusttrak cabinet", _b(-300, 300, -400, 0, 50, 1050), "sb_grey")
    for x in (-260, 260):
        _a(p, "dusttrak cabinet feet", _b(x - 25, x + 25, -360, -40, 0, 50), "sb_dark")
    _a(p, "dusttrak cabinet band", _b(-270, 270, -402, -400, 880, 980), "sb_orange")
    _a(p, "dusttrak cabinet handle", _b(200, 220, -422, -400, 500, 650), "sb_dark")
    cx, cy, hub = 0.0, -560.0, 980.0
    for a in (90.0, 210.0, 330.0):
        fx, fy = cx + 190.0 * math.cos(math.radians(a)), cy + 190.0 * math.sin(math.radians(a))
        v = np.array([cx - fx, cy - fy, hub])
        _a(p, "dusttrak tripod legs", _c(fx, fy, 0.0, 12, float(np.linalg.norm(v)), d=tuple(v / np.linalg.norm(v)),
                                         res=8), "sb_dark")
    _a(p, "dusttrak tripod column", _c(cx, cy, hub, 16, 140, res=10), "sb_dark")
    _a(p, "dusttrak", _b(cx - 110, cx + 110, cy - 70, cy + 70, hub + 140, hub + 440), "sb_white")
    _a(p, "dusttrak display", _b(cx - 70, cx + 70, cy - 72, cy - 70, hub + 280, hub + 390), "sb_dark")
    _a(p, "dusttrak inlet", _c(cx + 50, cy, hub + 440, 14, 50, res=10), "sb_steel")
    _a(p, "dusttrak charger lead", _b(cx - 6, cx + 6, cy, -400, hub + 160, hub + 172), "sb_dark")
    return p


BUILDERS = {"cab": cab_parts, "can": can_parts, "fbox": fbox_parts, "wallcase": wallcase_parts,
            "abcwall": abcwall_parts, "door": door_parts, "wall": wall_parts, "glazing": glazing_parts, "stanchions": stanchion_parts,
            "floorsign": floorsign_parts, "exitsign": exitsign_parts, "hornstrobe": hornstrobe_parts,
            "dome": dome_parts, "isoboard": isoboard_parts, "epo": epo_parts, "gasbank": gasbank_parts,
            "handtruck": handtruck_parts, "gaspanel": gaspanel_parts, "h2": h2_parts, "roofbox": roofbox_parts,
            "plate": plate_parts, "bondpoint": bondpoint_parts, "airgradient": airgradient_parts,
            "table": table_parts, "shield": shield_parts, "kitboard": kitboard_parts, "elecbay": elecbay_parts,
            "headers": headers_parts, "kitpost": lambda e: kitboard_parts(e, post=True),
            # round 21
            "liftbay": liftbay_parts, "papr": papr_parts, "washsink": washsink_parts, "sds": sds_parts,
            "signpost": signpost_parts, "dusttrak": dusttrak_parts}


def zone_parts() -> dict:
    """World: the zones as floor tape, 1.5 mm up: hatched ones as stripes, outlined ones as 50 mm lines."""
    p: dict = {}
    for k, (x0, x1, y0, y1, st, tp, what) in ZONES.items():
        if st == "check":                               # checked against, not taped (MiR Fleet map data)
            continue
        if st.startswith("hatch"):
            a_, b_ = ("sb_hatch_r", "sb_hatch_w") if st == "hatch_r" else ("sb_hatch_y", "sb_hatch_k")
            step = 150.0
            n = int((x1 - x0) // step)
            for i in range(n):
                _a(p, f"zone {st}", _b(x0 + i * step, x0 + (i + 1) * step, y0, y1, 0.0, 1.5), a_ if i % 2 else b_)
        else:
            mat = {"line_y": "sb_hatch_y", "line_r": "sb_hatch_r", "dash": "sb_line"}[st]
            t = 50.0
            if st == "dash":
                L = x1 - x0
                for i in range(int(L // 400)):
                    xa = x0 + i * 400
                    for yy in (y0, y1 - t):
                        _a(p, "zone dash", _b(xa, xa + 200, yy, yy + t, 0.0, 1.5), mat)
                for i in range(int((y1 - y0) // 400)):
                    ya = y0 + i * 400
                    for xx in (x0, x1 - t):
                        _a(p, "zone dash", _b(xx, xx + t, ya, ya + 200, 0.0, 1.5), mat)
                continue
            for r in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0, y1), (x1 - t, x1, y0, y1)):
                _a(p, f"zone {st}", _b(r[0], r[1], r[2], r[3], 0.0, 1.5), mat)
    return p


def floor_parts() -> dict:
    """{name: (PolyData, material)}, world: every entry where it stands, turned to its face, and the zones' tape."""
    from scene import T
    import safety_other as SO
    _mats()
    out: dict = {}
    if not ON:
        return out
    for key, e in ENTRIES.items():
        parts = BUILDERS[e["kind"]](e)
        if e["kind"] in WORLD_KINDS:
            M = np.eye(4)
        elif e["kind"] in ("plate", "can", "handtruck", "table", "floorsign", "h2", "roofbox"):
            M = T((e["x"], e["y"], 0.0)) @ SO._rot(e["face"])
        else:
            M = T((e["x"], e["y"], 0.0)) @ SO._rot(e["face"])
        for name, (mesh, mat) in parts.items():
            _a(out, f"batch {e['kind']} {name} {mat}", mesh.transform(M, inplace=False), mat)
    for name, (mesh, mat) in zone_parts().items():
        _a(out, f"batch {name} {mat}", mesh, mat)
    return out


# ================================================================================================ the plan figure
TOPIC_COLOUR = {  # one colour per family of topics, for the plan's markers
    "egress-and-emergency-info": "#2f6db5", "visitors": "#d4a000", "electrical-safety": "#c8201a",
    "lockout-tagout": "#c8201a", "flammable-corrosive-storage": "#e07b00", "sharps-broken-glass": "#7a5c99",
    "cold-storage-and-food": "#7a5c99", "chemical-hygiene-plan": "#7a5c99", "fire-blanket-burn-kit": "#b3261e",
    "gas-cylinders": "#2c8c5a", "hydrogen-detection": "#2c8c5a", "powder-grounding-bonding": "#a0522d",
    "exposure-monitoring": "#0e8f8a", "respiratory-protection": "#0e8f8a",
    "exhausted-enclosures-combitac-exhaust": "#55554f", "working-at-height": "#55554f",
    "hand-wash-sinks": "#0e8f8a", "point-of-use": "#0f8a4a",
}


def plan(path=None) -> str:
    """out/safety_layout.png: the round-16 floor from above with every safety item of #379, #452 and the batch, the
    batch's zones and opened racking, each G1902's 10 s (16.8 m) and 3 m radii, and the walk contour at 10 s."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patheffects as pe
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    import point_of_use as PU
    import point_of_use_render as PR
    import safety as S
    import safety_other as SO
    import safety_render as SR
    halo = [pe.withStroke(linewidth=2.6, foreground="white")]
    fl = SR.floor()
    fig = plt.figure(figsize=(26.0, 15.0), dpi=100)
    fig.patch.set_facecolor(PR.SURF)
    ax = fig.add_axes([0.015, 0.035, 0.665, 0.86])
    lg = fig.add_axes([0.69, 0.02, 0.305, 0.86])
    lg.axis("off")
    ax.set_facecolor(PR.SURF)
    for x0_, x1_, y0_, y1_ in ((WALL_W - 60, WALL_W, WALL_S, WALL_N), (WALL_E, WALL_E + 60, WALL_S, WALL_N),
                               (WALL_W, WALL_E, WALL_N, WALL_N + 60), (WALL_W, WALL_E, WALL_S - 60, WALL_S)):
        ax.add_patch(Rectangle((x0_, y0_), x1_ - x0_, y1_ - y0_, fc=PR.INK, ec="none", zorder=3))
    for k, (a, b, c, d) in fl["machines"].items():
        ax.add_patch(Rectangle((a, c), b - a, d - c, fc="#d7d7d2" if not k.startswith("charger") else "#ebebe7",
                               ec=PR.GREY, lw=0.8, zorder=2))
        ax.text((a + b) / 2, (c + d) / 2, {"vlm": "Shuttle 1", "vlm2": "Shuttle 2"}.get(k, k), ha="center",
                va="center", fontsize=8, color=PR.INK2, zorder=3)
    for k, (a, b, c, d) in racking_rects().items():
        ax.add_patch(Rectangle((a, c), b - a, d - c, fc="#dfe5ef", ec="#9aa7bd", lw=0.8, zorder=2))
    # zones
    zc = {"hatch_r": ("#c8201a", "////"), "hatch_y": ("#d4a000", "\\\\\\\\"), "line_y": ("#d4a000", None),
          "line_r": ("#c8201a", None), "dash": ("#55554f", None), "check": ("#2f6db5", None)}
    for k, (a, b, c, d, st, tp, what) in ZONES.items():
        col, hatch = zc[st]
        ax.add_patch(Rectangle((a, c), b - a, d - c, fill=False, ec=col, lw=1.3 if st != "dash" else 1.0,
                               ls="-" if st != "dash" else (0, (4, 3)), hatch=hatch, zorder=4))
    # each G1902: the 10 s straight-line radius and the 3 m disc; the walk contour at 10 s
    dist, x0, y0, block = PR._walk_nearest()
    reach = SO.checked((dist, x0, y0, block))
    dd = np.where(reach, dist, np.nan).T / 1000.0
    xs = x0 + np.arange(dist.shape[0]) * 100.0
    ys = y0 + np.arange(dist.shape[1]) * 100.0
    within10 = float(np.nanmean(dd[np.isfinite(dd)] <= PU.WALK_10S / 1000.0)) * 100.0
    cs = ax.contour(xs, ys, dd, levels=[PU.WALK_10S / 2000.0], colors=[PR.RED], linewidths=[1.6],
                    linestyles=[(0, (5, 3))], zorder=6)
    ax.clabel(cs, fmt={PU.WALK_10S / 2000.0: "5 s walk (8.4 m)"}, fontsize=9, inline=True)
    for k, kind, (tx, ty) in PU.water_units("ansi"):
        ax.add_patch(Circle((tx, ty), PU.WALK_10S, fill=False, ec=PR.GREEN, lw=1.4, ls=(0, (7, 5)), alpha=0.8,
                            zorder=5))
        ax.add_patch(Circle((tx, ty), PU.WALK_ADJ, fill=True, fc=PR.GREEN, alpha=0.10, ec=PR.GREEN, lw=1.2,
                            zorder=5))
        ax.plot(tx, ty, marker="P", color=PR.GREEN, ms=14, mec=PR.INK, mew=0.8, zorder=9, ls="none")
    # the earlier safety items: Class D (#379), ABC, showers, O2 (#379), #452's
    for st, k, x, y, f, what in S.PLACES:
        if k in ("b570", "680r"):
            ax.plot(x, y, marker="o", color=PR.YEL, ms=7, mec=PR.INK2, mew=0.6, zorder=7, ls="none")
    for st, k, x, y, f, what, ex in SO.PLACES:
        if ex.get("icpms") and not SO.ICPMS_ON_FLOOR or k == "shower":
            continue
        ax.plot(x, y, marker={"abc": "s", "o2": "^", "o2wall": "v"}[k], color={"abc": PR.RED, "o2": "#3a6fb0",
                                                                             "o2wall": "#6b4fb0"}[k],
                ms=6, mec="white", mew=0.6, zorder=7, ls="none")
    for key, kind, x, y, f in PU.placed_all():
        if kind in ("g1902", "crossing"):
            continue
        m, c, s_ = PR.SYMBOL.get(kind, ("o", PR.GREY, 8))
        ax.plot(x, y, marker=m, color=c, ms=s_ * 0.7, mec=PR.INK, mew=0.5, zorder=7, ls="none")
    # the batch, numbered
    num = []
    for i, (k, e) in enumerate(ENTRIES.items(), 1):
        col = TOPIC_COLOUR.get(e["topics"][0], PR.GREY)
        sol, cl = world_rects(e)
        for r in extra_solids(e):
            ax.add_patch(Rectangle((r[0], r[2]), r[1] - r[0], r[3] - r[2], fc=col, ec=PR.INK, lw=0.4, alpha=0.75,
                                   zorder=8))
        if e["kind"] in ("stanchions", "elecbay", "headers"):
            px, py = {"stanchions": (4150.0, -11300.0), "elecbay": (2700.0, 3300.0),
                      "headers": (1900.0, 2300.0)}[e["kind"]]
        elif sol is not None:
            ax.add_patch(Rectangle((sol[0], sol[2]), sol[1] - sol[0], sol[3] - sol[2], fc=col, ec=PR.INK, lw=0.5,
                                   alpha=0.85, zorder=8))
            px, py = (sol[0] + sol[1]) / 2, (sol[2] + sol[3]) / 2
        else:
            px, py = e["x"], e["y"]
            ax.plot(px, py, marker="D" if e.get("z", 0) < 5000 else "*", color=col, ms=7 if e.get("z", 0) < 5000
                    else 11, mec=PR.INK, mew=0.5, zorder=9, ls="none")
        ax.text(px + 120, py + 120, str(i), fontsize=7.5, color=PR.INK, zorder=10, path_effects=halo)
        num.append((i, k, e))
    if True:
        for pk, (x, y, f, kits) in POSTS.items():
            pass
    for nm, d in DOORS.items():
        ax.text(d["x"] + (350 if d["x"] < 0 else -350 if d["x"] > 0 else 0), d["y"] + (300 if d["y"] < -12000 else 0),
                nm, fontsize=9, color=PR.BLUE, ha="left" if d["x"] < 0 else "right" if d["x"] > 0 else "center",
                zorder=10, path_effects=halo, weight="bold")
    a = PU.AISLE
    ax.add_patch(Rectangle((a[0], a[2]), a[1] - a[0], a[3] - a[2], fill=False, ec=PR.BLUE, lw=1.0, ls=(0, (4, 3)),
                           zorder=4))
    ax.set_xlim(-13300, 13300)
    ax.set_ylim(-13300, 4300)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=8, colors=PR.INK2)
    rep = json.loads((OUT / "safety_batch.json").read_text()) if (OUT / "safety_batch.json").exists() else {}
    eg = rep.get("egress", {}).get("normal", {})
    fig.text(0.015, 0.965, "Safety on the round-16 floor, every topic in one layout: #379's Class D units, #452's water, "
             "PPE and e-stops, and the 18-topic batch (numbered)", fontsize=15, color=PR.INK, weight="bold")
    fig.text(0.015, 0.940, f"Green: each G1902's 55 ft (16.8 m) in a straight line, dashed, and 3 m shaded; red "
             f"dashed: a 5 s walk round the machines ({within10:.0f} % of the floor is within a 10 s walk). Every prop "
             f"clears the machines, MiR docks, lanes,\npivots, Class D units and the zones; no floor is cut off from a "
             f"door (the farthest walk to one: {eg.get('farthest_m', '?')} m). Doors: exit W and exit E (#477), the "
             f"people's door (#483), also the visitors' (#475).", fontsize=10.5, color=PR.INK2, va="top")
    # the legend: numbered entries by topic
    y = 1.0
    lg.text(0.0, y, "The batch (numbered on the plan)", fontsize=11, weight="bold", color=PR.INK, va="top",
            transform=lg.transAxes)
    y -= 0.022
    col_x = [0.0, 0.52]
    per = (len(num) + 1) // 2
    for j, (i, k, e) in enumerate(num):
        cx = col_x[0] if j < per else col_x[1]
        cy = y - (j if j < per else j - per) * 0.0118
        c = TOPIC_COLOUR.get(e["topics"][0], PR.GREY)
        lg.text(cx, cy, f"{i:>2}", fontsize=7.2, color=c, weight="bold", va="top", transform=lg.transAxes)
        lg.text(cx + 0.045, cy, k[:44], fontsize=7.2, color=PR.INK, va="top", transform=lg.transAxes)
    yb = y - per * 0.0118 - 0.02
    lg.text(0.0, yb, "Colour: the topic", fontsize=9.5, weight="bold", color=PR.INK, va="top", transform=lg.transAxes)
    fam = {}
    for t, c in TOPIC_COLOUR.items():
        fam.setdefault(c, []).append(TOPICS[t][0])
    for j, (c, prs) in enumerate(fam.items()):
        lg.text(0.0 + (j % 2) * 0.52, yb - 0.02 - (j // 2) * 0.016, "■ " + ", ".join(prs), color=c, fontsize=8,
                va="top", transform=lg.transAxes)
    yb2 = yb - 0.02 - ((len(fam) + 1) // 2) * 0.016 - 0.01
    keys = [("o", PR.YEL, "Class D unit (#379)"), ("s", PR.RED, "ABC extinguisher (#379)"),
            ("^", "#3a6fb0", "O2 monitor (#379)"), ("P", PR.GREEN, "G1902 shower and eyewash (#379, #452)"),
            ("o", PR.TEAL, "sink with drench hose (#452, fitted out as #473)"), ("X", PR.RED, "e-stop (#452)"),
            ("s", PR.BLUE, "PPE board (#452)"), ("D", PR.GREY, "batch item on a wall, post or machine"),
            ("*", PR.GREY, "batch item at the roof (H2 heads)")]
    for j, (m, c, t) in enumerate(keys):
        lg.plot([0.01 + (j % 2) * 0.52], [yb2 - (j // 2) * 0.017 - 0.006], marker=m, color=c, ms=7, mec=PR.INK, mew=0.5,
                transform=lg.transAxes, ls="none")
        lg.text(0.04 + (j % 2) * 0.52, yb2 - (j // 2) * 0.017, t, fontsize=8, color=PR.INK, va="top",
                transform=lg.transAxes)
    yb3 = yb2 - ((len(keys) + 1) // 2) * 0.017 - 0.012
    for j, (k, (a_, b_, c_, d_, st, tp, what)) in enumerate([(k, v) for k, v in ZONES.items()][:12]):
        pass
    lg.text(0.0, yb3, "Hatched red: NEC working space (#481). Hatched yellow: exit keep-clear (#477). Red outline: the "
                      "chargers' 3 ft and the gas bank's keep-out. Yellow outline: the visitor bay (#475). Dashed: the "
                      "walkway and #484's service-panel floor.", fontsize=8, color=PR.INK2, va="top", wrap=True,
            transform=lg.transAxes)
    path = path or OUT / "safety_layout.png"
    fig.savefig(path, facecolor=PR.SURF)
    plt.close(fig)
    return str(Path(path).relative_to(HERE))


def top() -> str:
    """out/safety_top.png: point_of_use_render.top's 3-D render of the floor from above (it saves its image in .cache),
    with the batch's items numbered as in out/safety_layout.png, the zones outlined and each G1902's radii."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.patheffects as pe
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    import point_of_use as PU
    import point_of_use_render as PR
    img_p, ext_p = HERE / ".cache" / "point_of_use_top_img.npy", HERE / ".cache" / "point_of_use_top_ext.json"
    if not img_p.exists():
        PR.top()
    img, ext = np.load(img_p), json.loads(ext_p.read_text())
    halo = [pe.withStroke(linewidth=2.8, foreground="white")]
    fig = plt.figure(figsize=(26.0, 13.6), dpi=100)
    fig.patch.set_facecolor(PR.SURF)
    ax = fig.add_axes([0.01, 0.03, 0.735, 0.88])
    lg = fig.add_axes([0.755, 0.03, 0.24, 0.88])
    lg.axis("off")
    ax.imshow(img, extent=ext, origin="upper", zorder=1, interpolation="lanczos")
    for k, kind, (tx, ty) in PU.water_units("ansi"):
        ax.add_patch(Circle((tx, ty), PU.WALK_10S, fill=False, ec=PR.GREEN, lw=1.6, ls=(0, (7, 5)), alpha=0.9,
                            zorder=5))
        ax.add_patch(Circle((tx, ty), PU.WALK_ADJ, fill=True, fc=PR.GREEN, alpha=0.12, ec=PR.GREEN, lw=1.2,
                            zorder=5))
    for i, (k, e) in enumerate(ENTRIES.items(), 1):
        sol, cl = world_rects(e)
        if e["kind"] in ("stanchions", "elecbay", "headers"):
            px, py = {"stanchions": (4150.0, -11300.0), "elecbay": (2700.0, 3300.0),
                      "headers": (1900.0, 2300.0)}[e["kind"]]
        elif sol is not None:
            px, py = (sol[0] + sol[1]) / 2, (sol[2] + sol[3]) / 2
        else:
            px, py = e["x"], e["y"]
        c = TOPIC_COLOUR.get(e["topics"][0], PR.GREY)
        ax.plot(px, py, marker="o", ms=4, color=c, mec="white", mew=0.6, zorder=8, ls="none")
        ax.text(px + 90, py + 90, str(i), fontsize=8, color=c, weight="bold", zorder=9, path_effects=halo)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    lg.text(0.0, 1.0, "The safety batch, numbered as on out/safety_layout.png", fontsize=11, weight="bold",
            color=PR.INK, va="top", transform=lg.transAxes)
    items = list(ENTRIES.items())
    per = (len(items) + 1) // 2
    for j, (k, e) in enumerate(items):
        cx_ = 0.0 if j < per else 0.52
        cy_ = 0.97 - (j if j < per else j - per) * 0.0123
        c = TOPIC_COLOUR.get(e["topics"][0], PR.GREY)
        lg.text(cx_, cy_, f"{j + 1:>2}", fontsize=7.4, color=c, weight="bold", va="top", transform=lg.transAxes)
        lg.text(cx_ + 0.06, cy_, k[:40], fontsize=7.4, color=PR.INK, va="top", transform=lg.transAxes)
    fig.suptitle("The lab from above with every safety item drawn: #379's Class D units, #452's water, PPE and e-stops, "
                 "and the 18-topic batch (numbered), with each G1902's 55 ft (16.8 m) radius dashed and 3 m shaded "
                 "(setup_lab.build, parallel projection, what hangs overhead hidden)", fontsize=14.5, color=PR.INK,
                 x=0.01, ha="left", y=0.985, wrap=True)
    path = OUT / "safety_top.png"
    fig.savefig(path, facecolor=PR.SURF)
    plt.close(fig)
    return str(path.relative_to(HERE))


# ================================================================================================ the clip
STOPS = [  # (label, caption, camera [eye, look, up], seconds of move, hold)
    ("The safety batch, on the floor",
     "Eighteen safety topics (PRs #470-#487) settled into one layout: one count and one spot per item, every prop "
     "checked against the machines, the MiR250s' docks, lanes and turning circles, the arms' reach and the walks to "
     "the three doors.", [(9000.0, -27000.0, 21000.0), (0.0, -4500.0, 0.0), (0, 0, 1)], 4.0, 3.5),
    ("Exit W, the main entrance (#477)",
     "A 36 in door in rack W's second bay: the exit sign and its emergency light, a pull station, a horn and strobe, "
     "the evacuation map, a phone that dials 911. The floor inside it is hatched and kept clear; the gallery's glass "
     "(#475) is in the bay south of it, not this one.", [(-8300.0, -2600.0, 2300.0), (-12900.0, -5600.0, 1500.0),
                                                        (0, 0, 1)], 5.0, 3.5),
    # round 21: the four topics that had only documents (NEW_STOPS below; integration plan V3)
    ("Working at height (#484): the lift's bay",
     "A 32 ft electric slab scissor parks and charges in a taped 2.4 x 3.45 m bay at the aisle's west end, a forbidden "
     "zone in the MiR fleet's map. Behind it, the gear cabinet: harnesses, restraint lanyards, hard hats, tool tethers. "
     "The drop-zone kit's eight stanchions stand chained round the lift, to ring a job 3 m out.",
     [(-5800.0, -3200.0, 4000.0), (-9800.0, -7000.0, 700.0), (0, 0, 1)], 5.0, 4.0),
    ("The gas bank (#470)",
     "Eight cylinders chained in a strut frame west of the glovebox, the argon changeover over two of them, the "
     "cylinder truck chained at its end, the shut-off where the line comes in; its keep-out is taped.",
     [(-6600.0, 3100.0, 3300.0), (-10350.0, 600.0, 700.0), (0, 0, 1)], 4.5, 3.0),
    ("Respiratory protection (#472): the clean side",
     "On rack W, the respirator cabinet (a bag per wearer, spare P100s, N95s) with the PAPR charging shelf on top, out "
     "of every classified area; past it, the respirator wash station, tempered water and a drying rack, apart from the "
     "hand-wash sink. Fit tests stay in the office.",
     [(-10600.0, 300.0, 3000.0), (-11650.0, 2700.0, 1200.0), (0, 0, 1)], 4.5, 4.0),
    ("Into the powder area: respiratory protection (#472), chemical hygiene (#486)",
     "At the mat where people go in: RESPIRATOR REQUIRED FOR THE LISTED TASKS, and below it the chemical hygiene "
     "plan's printed SDS binder for the metal powders. The glovebox's west face carries the designated-area sign for "
     "particularly hazardous substances.",
     [(-10900.0, 1500.0, 2900.0), (-8100.0, 1850.0, 1350.0), (0, 0, 1)], 4.5, 4.0),
    ("Kits on the station's post (#478, #476, #485)",
     "On each hot or powder station's Class D post, above the B570: a fire blanket and a hydrogel burn kit, a "
     "dropped-vial kit, a copper ground bar. One point for all of it.",
     [(-4900.0, -3300.0, 1650.0), (-5350.0, -1450.0, 1350.0), (0, 0, 1)], 4.5, 3.5),
    ("The electrical bay (#481) and the isolation boards (#474)",
     "Behind the Shuttles, in two bays of racking: T1 and T2 on pads, LP-N, LP-S and PP-4 on strut, the NEC working "
     "space hatched in front of each. Each Shuttle's disconnect is lowered to 1.3-1.8 m on its back, with its valves "
     "and lockout station A.", [(-1500.0, 2000.0, 2500.0), (2700.0, 3350.0, 1000.0), (0, 0, 1)], 5.5, 3.5),
    ("Exposure monitoring (#487): the DustTrak",
     "A DustTrak photometer on its tripod, charged in its cabinet behind the packaging bench, is carried to any "
     "station's AirGradient to set the lab's own correction factors and to chase an alarm. At the rePowder, the "
     "earplugs now hang under a HEARING PROTECTION sign.",
     # round 21 merge: aimed at the cabinet's new spot on rack N (V3 looked at rack E, y 500)
     [(8300.0, -400.0, 2500.0), (10400.0, 2300.0, 800.0), (0, 0, 1)], 5.5, 4.0),
    ("Behind the fume hood (#482, #486, #479, #476)",
     "The 45 gal flammable cabinet, one acid and caustic spill kit and the corrosives cabinet against the machining "
     "cell's fence, the lab fridge, out of the chargers' 3 ft; the broken-glass and tip boxes and the IPA can; the "
     "burn station and an ABC unit on the hood's back.", [(3500.0, -10900.0, 3200.0), (1000.0, -8500.0, 600.0),
                                                          (0, 0, 1)], 6.5, 3.5),    # V5: 5.5 s, + 1 for the via
    # round 21 (V5): #473 named here, where its sink is in view. The long-form's check that every topic of the batch
    # is named in a caption (longform.py safety-check) found it and #471 named nowhere
    ("The people's door, also the visitors' (#483, #475, #473)",
     "The railed viewing bay inside the south wall, where no robot drives; its west belt is the staff gate onto the "
     "walkway between the fume hood and the DED. The belts are up only during a tour. By the door, S1, a hand-wash "
     "sink (#473): a sensor faucet, its own 4 gal heater, touch-free soap and towels.",
     [(5900.0, -8100.0, 4800.0), (3900.0, -11700.0, 200.0), (0, 0, 1)], 5.0, 3.5),
    ("The chemical hygiene plan's SDS station (#486)",
     "Inside the people's door, a tablet in a locked wall enclosure in kiosk mode, its screen 1.22 m up: the SDS for "
     "every chemical on the floor (1910.1200(g)(8)). The QR codes on the trays, hoods and cabinets open the same "
     "pages.", [(4700.0, -10200.0, 1900.0), (3700.0, -12850.0, 1250.0), (0, 0, 1)], 4.5, 4.0),
    ("From above",
     "Hatched red and white: NEC working space. Hatched yellow and black: an exit's keep-clear floor. Red outline: "
     "the chargers' 3 ft and the gas bank's keep-out. Yellow: the visitor bay; a yellow and black edge, the lift's "
     "bay. Nobody is cut off from a door; the farthest walk to one is 16.5 m.", [(0.0, -4500.0, 34000.0), (0.0, -4499.0, 0.0), (0, 1, 0)], 5.0, 4.0),
]
# round 21: the walk's new stops (the four topics), and a close-up only the check render draws
NEW_STOPS = ("Working at height (#484): the lift's bay", "Respiratory protection (#472): the clean side",
             "Into the powder area: respiratory protection (#472), chemical hygiene (#486)",
             "Exposure monitoring (#487): the DustTrak", "The chemical hygiene plan's SDS station (#486)")
# round 21 (V5, PR #318): a via point for the one move that needs it. In Q1's render (PR #539, frames about 1,165 to
# 1,210) the straight move from the DustTrak's stop, now on rack N behind the packaging bench, to the fume hood's flew
# at bench height close past the DED's dark cabinets. Sterling, 2026-12-06: "Add a higher via point". The camera passes
# through VIA[label] halfway, so it rises over the floor's middle, already looking at the hood's corner, and comes down
# into the viewing bay (via_move)
VIA = {"Behind the fume hood (#482, #486, #479, #476)": [(6200.0, -5200.0, 7500.0), (1800.0, -8600.0, 400.0),
                                                        (0, 0, 1)]}
CHECK_EXTRA = [("Exposure monitoring (#487): HEARING PROTECTION",
                "The rePowder's earplug dispenser, now under its HEARING PROTECTION sign at eye level.",
                [(-3300.0, -1500.0, 2300.0), (-2525.0, -200.0, 1500.0), (0, 0, 1)], 3.0, 3.0)]


# ================================================================================================ #484's side panels
# Round 18 (#303, PR #318; Sterling, 2026-12-01: "the clear floor in front of each Shuttle's swinging service panel is
# blocked by the sieving cell and the Aconity. Work out from Kardex's published clearances what's needed. Then either
# move things so it's clear ... or list the specific question for Kardex"). Kardex publishes no figure: its order
# sheets give only the panels' arrangement, "Side Service Panels : ... One side Swing / one side Fixed (Standard
# Maintenance and Side Panels)", with a box for "Customer has no lateral access to the unit", and note that external
# supports are "only for stand-alone units (not for units positioned side by side)"; the Shuttle XP brochure and the
# product page give none (notes/round18.md). So this measures, on the floor as it stands, how much of each Shuttle
# side has clear floor in front of it, at the depths a panel might need, and leaves the choice to Kardex's figures.
PANEL_DEPTHS = (800.0, 914.0, 1000.0)    # 800: the zones round 17 drew; 914: 36 in, NEC 110.26's working depth (ours,
#                                          a yardstick for a person standing at an open panel); 1000: a round metre


def panel_floor(step: float = 25.0) -> dict:
    """For each side of each Shuttle, the stretches along the side (y, front -1562 to back 1562) with clear floor
    the full depth out from the skin: machines, racking, every placed prop with its own clear floor (#452's units,
    #379's, this batch's) and the batch's posts. -> {side: {depth: [(y0, y1), ...], 'blocked_by': [...]}}"""
    import safety_render as SR
    fl = SR.floor()
    m = fl["machines"]
    s1, s2 = m["vlm"], m["vlm2"]
    ob = obstacles()
    rects = [(k, tuple(v)) for k, v in m.items() if k not in ("vlm", "vlm2")]
    rects += [(f"fixture {k}", tuple(v)) for k, v in ob["rects"].items() if k not in m and not k.startswith("rack")]
    rects += [(k, tuple(v)) for k, v in racking_rects().items()]
    rects += [(k, tuple(v)) for k, v in ob["others"]]
    rects += [("Class D unit (#379)", tuple(r)) for r in ob["classd"]]
    rects += [(f"target post {k}", tuple(v)) for k, v in ob["feet"].items()]
    # MiR traffic is not fixed: a Kardex visit holds the robots off (safety/working-at-height.md section 6), so it is
    # reported, not counted against the panel's floor
    traffic = [(f"MiR {k}", tuple(v)) for k, v in ob["mirs"].items()] + \
              [(f"lane {k}", tuple(v)) for k, v in ob["lanes"].items()] + \
              [(f"pivot {k}", (c[0] - r, c[0] + r, c[1] - r, c[1] + r)) for k, (c, r) in ob["circles"].items()]
    for key, e in ENTRIES.items():
        sol, cl = world_rects(e)
        for tag, r in (("", sol), (" (its clear floor)", cl)):
            if r is not None and e["kind"] not in ("plate", "floorsign"):
                rects.append((f"{key}{tag}", tuple(r)))
        rects += [(f"{key} (part)", tuple(r)) for r in extra_solids(e, belts=False)]
    y0s, y1s = s1[2], s1[3]
    sides = {"Shuttle 1, west": (s1[0], -1), "Shuttle 1, east (the gap)": (s1[1], +1),
             "Shuttle 2, west (the gap)": (s2[0], -1), "Shuttle 2, east": (s2[1], +1)}
    ys = np.arange(y0s, y1s, step)
    out = {}
    for side, (xs, sgn) in sides.items():
        res = {"skin_x": xs}
        for depth in PANEL_DEPTHS:
            xa, xb = (xs, xs + depth) if sgn > 0 else (xs - depth, xs)
            free = np.ones(len(ys), bool)
            who = set()
            for name, r in rects:
                if r[0] < xb and xa < r[1]:
                    hit = (ys + step > r[2]) & (ys < r[3])
                    if hit.any():
                        free &= ~hit
                        who.add(name)
            # the other Shuttle, for the gap: 800 mm wide, so a deeper strip runs into the other unit
            other = s2 if sgn > 0 and xs < s2[0] else s1 if sgn < 0 and xs > s1[1] else None
            if other is not None and xa < other[1] and other[0] < xb:
                free[:] = False
                who.add("the other Shuttle (the gap is 800 mm)")
            runs, start = [], None
            for i, f in enumerate(free):
                if f and start is None:
                    start = ys[i]
                if (not f or i == len(free) - 1) and start is not None:
                    end = ys[i] + step if f else ys[i]
                    runs.append((round(float(start)), round(float(min(end, y1s)))))
                    start = None
            moving = sorted({name for name, r in traffic if r[0] < xb and xa < r[1] and r[2] < y1s and y0s < r[3]})
            res[f"{depth:.0f}"] = dict(clear=runs, clear_mm=int(sum(b - a for a, b in runs)),
                                      blocked_by=sorted(who), mir_traffic_held_off=moving)
        out[side] = res
    return out


def props_clip() -> str:
    """Round 21's check render of the new props (#484, #472, #486, #487): the walk's five new stops and a close-up of
    the HEARING PROTECTION sign, in the walk's own scene, so the whole walk need not be drawn to see them
    (out/<VIZ3D_HD_DIR>/safety_batch_r21_props.mp4 with VIZ3D_HD=1, audited inline with VIZ3D_AUDIT=1)."""
    os.environ.setdefault("VLAB_ONLY_TRAYS", "")
    import lab
    import setup_lab as SL
    data = lab.meshes()
    idata = SL.load_all()
    sc = SL.build(data, idata, mp4=True, name="safety_batch_r21_props",
                  title="Round 21: the four topics' new props")[0]
    sc.apply()
    stops = [st for st in STOPS if st[0] in NEW_STOPS] + CHECK_EXTRA
    assert len(stops) == len(NEW_STOPS) + len(CHECK_EXTRA)
    # a cut to each stop, 12 % nearer along its line of sight, then back out to the walk's own view: flown from stop
    # to stop as the walk is not, the camera would pass through the Shuttles and the machines between them
    near = [[tuple(np.add(c[1], np.subtract(c[0], c[1]) * 0.88)), tuple(c[1]), tuple(c[2])] for _, _, c, _, _ in stops]
    sc.cam = near[0]
    sc.intro = 0.5
    for (label, caption, cam, sec, hold), start in zip(stops, near):
        sc.cam = start
        sc.step(label, caption, 2.5, None, hold=hold, cam_to=cam)
    sc.save()
    return "safety_batch_r21_props"


def clip() -> str:
    """out/mp4/safety_batch.mp4 (or out/<VIZ3D_HD_DIR>/ with VIZ3D_HD=1): a walk round the floor's safety batch, in
    the whole lab (setup_lab.build, the trays' instruments left out, the Shuttles clad)."""
    os.environ.setdefault("VLAB_ONLY_TRAYS", "")
    import lab
    import setup_lab as SL
    data = lab.meshes()
    idata = SL.load_all()
    sc, L, F, items, rigs, units, util, ulabel, vp = SL.build(
        data, idata, mp4=True, name="safety_batch",
        title="The safety batch on the floor")
    sc.apply()
    sc.cam = STOPS[0][2]
    sc.intro = 0.8
    for label, caption, cam, sec, hold in STOPS:
        if label in VIA:
            sc.step(label, caption, sec, via_move(sc, sc.cam, cam, VIA[label]), hold=hold)
        else:
            sc.step(label, caption, sec, None, hold=hold, cam_to=cam)
    sc.save()
    return "safety_batch"


def via_move(sc, cam_from, cam_to, via):
    """update(e) for Scene.step (round 21, V5): the camera from cam_from to cam_to through `via` at e = 0.5, eye, look
    and up each on the quadratic Bezier curve through the three points (its control point 2 via - (from + to) / 2), so
    it passes the via point without stopping there and keeps the step's easing."""
    a3 = [np.array(v, float) for v in cam_from]
    b3 = [np.array(v, float) for v in cam_to]
    c3 = [2.0 * np.array(v, float) - (a + b) / 2.0 for a, b, v in zip(a3, b3, via)]

    def update(e):
        sc.cam = [tuple((1 - e) ** 2 * a + 2 * e * (1 - e) * c + e ** 2 * b) for a, b, c in zip(a3, b3, c3)]
    return update


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "solve":
        for k, v in solve().items():
            print(f"{k:40s} {v}")
    elif len(sys.argv) > 1 and sys.argv[1] == "plan":
        print("->", plan())
    elif len(sys.argv) > 1 and sys.argv[1] == "top":
        print("->", top())
    elif len(sys.argv) > 1 and sys.argv[1] == "clip":
        print("->", clip())
    elif len(sys.argv) > 1 and sys.argv[1] == "props":       # round 21: the new props' check render
        print("->", props_clip())
    elif len(sys.argv) > 1 and sys.argv[1] == "panels":     # round 18: #484's clear floor -> out/service_panels.json
        pf = panel_floor()
        (OUT / "service_panels.json").write_text(json.dumps(pf, indent=1) + "\n")
        for side, res in pf.items():
            print(side)
            for d in PANEL_DEPTHS:
                r = res[f"{d:.0f}"]
                print(f"  {d:5.0f} mm deep: clear {r['clear_mm']:5d} mm of 3124, {r['clear']}; blocked by "
                      f"{', '.join(r['blocked_by']) or 'nothing'}")
        print("->", (OUT / "service_panels.json").relative_to(HERE))
    else:
        report()
