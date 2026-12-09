"""The shared set for videos 2 to 4: CB154 with the printer and the two mobile arms.

Every video builds its set with build(), so the room, the printer's place and the robots' parking spots are the
same in all of them. All positions are world millimetres, z up (see cb154.py for the frame).

Where the printer stands: two layouts, chosen by LPBF_LAYOUT.

  "enclosure"  Sterling's correction of 2026-11-30 (issue 444): the printer is inside the atomizer enclosure,
               against the wall that faces the atomizer (the enclosure's page-bottom wall), on the plain bench
               video 1 ends on (2.7 x 0.94 m, top 857 mm up), its front (chamber door and guard door) to the
               atomizer across the aisle. PR 441 draws the prep table on that wall, so it moves out of the
               enclosure: the prep table with what stands on it (the powder doser, the AirGradient monitor) and the
               small bin under it are turned round (its front to the room) and stand outside, same x, its back
               30 mm off the building column PR 441 draws against that wall (PREP_AT). Moved straight out by
               0.87 m, as first drawn, it stood half inside that column and faced the wall.
               Set.moved lists what moved.
  "island"     the first run's guess, which the four videos uploaded on 2026-11-30 show: the printer on the
               black-top island (PR 441's spot E, 2.6 x 1.3 m, 0.91 m high), along its edge nearest the enclosure,
               its front to the enclosure's doorway.

The default is "enclosure" (Sterling confirmed it on 2026-11-30; videos 2 to 4 were reworked for it). "island"
reproduces the four videos uploaded first.

In "enclosure" two more loose items move, so that a MiR250 (0.79 m across with its Class D unit) and the lift table
can get through the page-bottom strip doorway and along the aisle: the chair just inside that doorway (PR 441's
prop 5) and the tall bin beside it (prop 6) go to the aisle's far end, by the cabinet and the heat exchanger
(AISLE_PROPS). And the two frame posts PR 441 draws inside the strip doorways are left out (lpbfvid.cb154). With
the charge station inside (DOSER_INSIDE), the rubber floor mat in front of the rePowder (PR 441's prop 0) is taken up
as well (TAKEN_UP): arm 1's MiR250 works the furnace and the container over that floor.

Not documented anywhere and assumed here (each is listed in the PR description and the issue thread):

  * The bench under the printer in the enclosure, and exactly where along the wall it stands: its right end stops
    68 mm short of the strip doorway in that wall, so the printer's centre is 0.58 m to the left of the atomizer's.
  * Where the prep table goes when the printer takes its wall.
  * The two mobile arms park side by side against the page-top wall, between the enclosure's corner and door
    154-2, noses to the wall.
"""
from __future__ import annotations

import numpy as np

from . import base, cb154, places, printer
from .base import R, T

import os

import pyvista as pv

FT = cb154.FT
LAYOUT = os.environ.get("LPBF_LAYOUT", "enclosure")
if LAYOUT not in ("island", "enclosure"):
    raise SystemExit(f"LPBF_LAYOUT={LAYOUT!r}: island or enclosure")
# the multi-doser: "inside" the enclosure, on its own table right of the atomizer, with the plug press beside it
# (Sterling, PR 488, 2026-12-03; lpbfvid/places.py), or "outside" on the prep table, as videos 2 to 4 were first
# reworked for the enclosure (2026-11-30). Only the "enclosure" layout has it inside.
DOSER = os.environ.get("LPBF_DOSER", places.LAYOUT_DOSER)
if DOSER not in ("inside", "outside"):
    raise SystemExit(f"LPBF_DOSER={DOSER!r}: inside or outside")
DOSER_INSIDE = LAYOUT == "enclosure" and DOSER == "inside"
# PR 441's rubber floor mat in front of the rePowder (0.9 x 1.2 m, 12 mm thick, x 1745..2645, y -2002..-802) is taken
# up in that layout: arm 1's MiR250 works the furnace and the container over that floor, and its body (drawn down to
# the floor) would cut 12 mm into the mat on every drive (video 4a's audit, 2026-12-03)
TAKEN_UP = ("floorMat",) if DOSER_INSIDE else ()
# PR 441 lab.js: { kind: 'labBench', opts: { w: 2.6, d: 1.3, h: 0.91 }, x: F(13.2), y: F(21.6) }
ISLAND = dict(x=13.2 * FT, y=-21.6 * FT, w=2600.0, d=1300.0, h=910.0)
ISLAND_EDGE_Y = ISLAND["y"] + ISLAND["d"] / 2            # the island's edge nearest the enclosure
# parking: MiR poses (x, y, heading); heading 90 puts the MiR's front end to the page-top wall
PARK = [(4760.0, -640.0, 90.0), (5620.0, -640.0, 90.0)]
# doorways (centre x, y) in world mm: the main entrance, and the enclosure's two strip-curtain doorways
ENTRANCE = ((10.2 + 14.0) / 2 * FT, -31.38 * FT)
BOOTH_DOOR_S = ((9.9 + 13.1) / 2 * FT, -10.3 * FT)        # side 0: in the enclosure's page-bottom face
BOOTH_DOOR_E = (14.0 * FT, -(6.2 + 9.4) / 2 * FT)         # side 1: in the enclosure's page-right face

# ---- the enclosure layout
BOOTH_WALL_Y = -10.3 * FT                                 # the enclosure's page-bottom wall: the one facing the atomizer
# the bench video 1 ends on (video1_build.BENCH): top 2700 x 940 x 40, 857 mm up, legs 60 square with a stretcher
BENCH = dict(w=2700.0, d=940.0, t=40.0, h=857.0, leg=60.0, gap=30.0, x0=250.0)
BENCH_TOP, BENCH_LEG = "#c9ced4", "#7d868e"               # video1_build's colours
BENCH_CX = BENCH["x0"] + BENCH["w"] / 2
BENCH_BACK_Y = BOOTH_WALL_Y + BENCH["gap"]                # 30 mm off the wall panel
BENCH_FRONT_Y = BENCH_BACK_Y + BENCH["d"]
# what PR 441 draws on that wall, moved out of the enclosure: turned 180 deg about the prep table's centre (PR 441:
# x 2.2098, y 2.69748 m; 1.52 x 0.76 m) so its front faces the room, and set down outside with its back 30 mm off
# the column (PR 441 room.columns[0]: 480 mm square at x 1.664, y 3.377 m, so its front face is at world y -3617)
PREP_C0 = (2209.8, -2697.48)
PREP_C1 = (2209.8, -3617.0 - 30.0 - 380.0)
PREP_AT = T((PREP_C1[0], PREP_C1[1], 0.0)) @ R((0, 0, 1), 180.0) @ T((-PREP_C0[0], -PREP_C0[1], 0.0))
PREP_STATIONS = ("prep", "doser", "airgradient")          # the table and what stands on it
PREP_PROPS = (4,)                                         # PROPS[4]: the small white bin under the table
# loose items in the enclosure's aisle, moved aside (enclosure layout only): tag -> (PR 441's centre, new centre, turn)
AISLE_PROPS = {
    "prop:5:chair": ((12.0 * FT, -8.0 * FT), (850.0, -1820.0), -20.0),     # just inside the page-bottom doorway
    # beside it, by the page-right doorway. It went to the aisle's dead end by the heat exchanger, which now takes its
    # place (HX_AT), so it goes outside too, by the transformer
    "prop:6:trash": ((13.0 * FT, -6.9 * FT), (350.0, -4200.0), 0.0),
    # the stool in the corner between the two doorways (it takes 0.22 m of each) goes outside, by the transformer
    "prop:7:stool": ((13.3 * FT, -9.6 * FT), (900.0, -3800.0), 0.0),
}
if DOSER_INSIDE:      # the Nilfisk takes the chair's place in the aisle's dead end, and the chair goes outside
    AISLE_PROPS["prop:5:chair"] = ((12.0 * FT, -8.0 * FT), places.CHAIR_TO, -20.0)
# PR 441's simple powder doser (station "doser", on the prep table, facing the aisle, +y): with DOSER_INSIDE it stands
# where the multi-doser does, on the doser's table by the page-right wall, turned to face the room (-x). Videos 4a and
# 4b leave it out and draw PR 318's multi-doser there instead (lpbfvid.places).
DOSER_C0 = (2316.48, -2910.84)
DOSER_AT = T((places.DOSER_XY[0], places.DOSER_XY[1], 0.0)) @ R((0, 0, 1), 90.0) @ T((-DOSER_C0[0], -DOSER_C0[1], 0.0))
VACUUM_AT = T((places.VACUUM_C1[0] - places.VACUUM_C0[0], places.VACUUM_C1[1] - places.VACUUM_C0[1], 0.0))
# PR 441's heat exchanger (station "hx", 600 x 605 mm, x 1133..1733, y -1402..-797) stood on the floor beside the
# rePowder's chamber door, 144 mm from the chamber's left wall, so no arm could reach the door (Sterling on PR 488,
# 2026-12-05: "move what has to move in the enclosure so it does, following PR 318's turnaround layout"). PR 318's
# plate swap, brushing and vacuuming all work from that side (atom_plate: MiR 2 at model (-600, -720); atom_vacuum,
# atom_container's brush at A_LEFT). It moves 594 mm along the desk's front into the tall bin's place, against the
# powder cabinet (x 539..1139, y -1430..-825: 5 mm from the cabinet, 3 mm from the desk, 5 mm above the Nilfisk); its
# chilled-water lines to the rePowder get about 0.6 m longer. PR 318's own model puts its heat exchanger behind the
# machine's right side, where our press table stands; PR 441's 30 November walk puts it at the back wall.
HX_MOVE = places.HX_MOVE if DOSER_INSIDE else (0.0, 0.0)
HX_AT = T((HX_MOVE[0], HX_MOVE[1], 0.0))

if LAYOUT == "enclosure":
    # the printer: turned 180 deg so its front (-Y in its own frame) faces +y, the atomizer; its back (y +300 in
    # its frame) 100 mm from the bench's back edge
    PRINTER_XY = (BENCH_CX, BENCH_BACK_Y + 100.0 + 300.0)
    PRINTER_AT = T((PRINTER_XY[0], PRINTER_XY[1], BENCH["h"] + printer.FOOT)) @ R((0, 0, 1), 180.0)
    # where a mobile arm stands to work on the printer's front: in the aisle between the bench and the atomizer,
    # its arm side (+y of the MiR) toward the printer. v3_plan.clearance puts the unit 178 mm from the bench here,
    # its nearest neighbour (200 mm further left it was 66 mm from the heat exchanger before HX_AT moved it).
    PRINTER_DOCK = (2400.0, BENCH_FRONT_Y + 470.0, 180.0)
else:
    # the printer: turned 180 deg so its front (-Y in its own frame) faces +y, the enclosure; its guard's front
    # face (y -272.5 in its frame) sits 60 mm inside the island's edge
    PRINTER_XY = (ISLAND["x"], ISLAND_EDGE_Y - 60.0 - 272.5)
    PRINTER_AT = T((PRINTER_XY[0], PRINTER_XY[1], ISLAND["h"] + printer.FOOT)) @ R((0, 0, 1), 180.0)
    # where a mobile arm stands to work on the printer's front: its arm side (+y of the MiR) toward the printer
    PRINTER_DOCK = (PRINTER_XY[0], ISLAND_EDGE_Y + 520.0, 180.0)


def table_meshes(tb, top_col=(0.95, 0.95, 0.94), leg_col=(0.62, 0.64, 0.67)):
    """[(mesh, colour)] of a plain table (lpbfvid.places: x0, x1, y0, y1, h, t, leg), world mm: a top, four legs and
    a low shelf rail."""
    x0, x1, y0, y1, z1 = tb["x0"], tb["x1"], tb["y0"], tb["y1"], tb["h"]
    z0, s = z1 - tb["t"], tb["leg"]
    top = pv.Box((x0, x1, y0, y1, z0, z1)).triangulate()
    legs = [pv.Box((cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, 0.0, z0))
            for cx in (x0 + 40.0, x1 - 40.0) for cy in (y0 + 40.0, y1 - 40.0)]
    legs.append(pv.Box((x0 + 40.0, x1 - 40.0, y0 + 25.0, y0 + 55.0, 150.0, 180.0)))
    legs.append(pv.Box((x0 + 40.0, x1 - 40.0, y1 - 55.0, y1 - 25.0, 150.0, 180.0)))
    frame = legs[0].merge(legs[1:]).extract_surface(algorithm=None).triangulate()
    return [(top, top_col), (frame, leg_col)]


def bench_meshes():
    """[(mesh, colour)] of the printer's bench in the enclosure, world mm: video 1's bench, against the wall."""
    b = BENCH
    x0, x1 = b["x0"], b["x0"] + b["w"]
    y0, y1 = BENCH_BACK_Y, BENCH_FRONT_Y
    z1 = b["h"]
    z0 = z1 - b["t"]
    s = b["leg"]
    top = pv.Box((x0, x1, y0, y1, z0, z1)).triangulate()
    legs, rails = [], []
    for cx in (x0 + 90.0, x1 - 90.0):
        for cy in (y0 + 80.0, y1 - 80.0):
            legs.append(pv.Box((cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, 0.0, z0)))
        rails.append(pv.Box((cx - 20.0, cx + 20.0, y0 + 80.0, y1 - 80.0, 180.0, 230.0)))
    rails.append(pv.Box((x0 + 90.0, x1 - 90.0, (y0 + y1) / 2 - 20.0, (y0 + y1) / 2 + 20.0, 180.0, 230.0)))
    frame = legs[0].merge(legs[1:] + rails).extract_surface(algorithm=None).triangulate()
    return [(top, BENCH_TOP), (frame, BENCH_LEG)]


class Set:
    """room: cb154.Room; printer: printer.Printer or None; moved: what the layout moved, [(what, (dx, dy, dz) mm)]."""

    def __init__(self, sc, with_printer=True, booth_opacity=None, skip_stations=(), skip_props=(), fasteners=False):
        self.sc = sc
        self.room = cb154.Room(sc, booth_opacity=booth_opacity, skip_stations=skip_stations,
                               skip_props=tuple(skip_props) + TAKEN_UP)
        self.moved = []
        if LAYOUT == "enclosure":
            self._enclosure_layout()
        self.printer = printer.Printer(sc, "lpbf", at=PRINTER_AT, fasteners=fasteners) if with_printer else None

    def station_xy(self, sid):
        """World (x, y) of one of PR 441's stations in this layout (the prep table's group is moved in "enclosure", and
        with DOSER_INSIDE the doser and the Nilfisk vacuum too)."""
        x, y = self.room.station(sid)["xy"]
        M = None
        if DOSER_INSIDE and sid == "doser":
            M = DOSER_AT
        elif DOSER_INSIDE and sid == "vacuum":
            M = VACUUM_AT
        elif LAYOUT == "enclosure" and sid in PREP_STATIONS:
            M = PREP_AT
        if M is not None:
            p = M @ np.array([x, y, 0.0, 1.0])
            return (float(p[0]), float(p[1]))
        return (x, y)

    def _enclosure_layout(self):
        sc, room = self.sc, self.room
        hints = sc.__dict__.setdefault("hints", {})
        for k, (mesh, col) in enumerate(bench_meshes()):
            name = f"bench/{('top', 'frame')[k]}"
            sc.add(name, mesh, base.rgb(col), "bench", specular=0.2)
            hints[name] = dict(metal=0.0, rough=0.6, emit=0.0, mat="bench")
        sc.parent["bench"] = room.group
        # the prep table and what stands on it: each station is a group of its own (cb154.Room)
        for sid in PREP_STATIONS:
            g = f"{room.group}:{sid}"
            if g in sc.gmat:
                if DOSER_INSIDE and sid == "doser":
                    sc.gmat[g] = DOSER_AT
                    self.moved.append((room.stations[sid]["name"], "onto the doser's table, inside the enclosure"))
                    continue
                sc.gmat[g] = PREP_AT
                self.moved.append((room.stations[sid]["name"], "turned round, out of the enclosure"))
        if DOSER_INSIDE:
            # the doser's and the press's tables (lpbfvid.places), and the Nilfisk out of the press table's way
            for key, tb in (("doser table", places.DOSER_TABLE), ("press table", places.PRESS_TABLE)):
                for k, (mesh, col) in enumerate(table_meshes(tb)):
                    name = f"{key}/{('top', 'frame')[k]}"
                    sc.add(name, mesh, col, "charge tables", specular=0.2)
                    hints[name] = dict(metal=0.0 if k == 0 else 0.6, rough=0.6 if k == 0 else 0.4, emit=0.0,
                                       mat="table top" if k == 0 else "table frame")
            sc.parent["charge tables"] = room.group
            g = f"{room.group}:vacuum"
            if g in sc.gmat:
                sc.gmat[g] = VACUUM_AT
                self.moved.append((room.stations["vacuum"]["name"], "to the aisle's dead end, by the powder cabinet"))
            g = f"{room.group}:hx"
            if g in sc.gmat:
                sc.gmat[g] = HX_AT
                self.moved.append((room.stations["hx"]["name"], "594 mm along the desk's front, into the tall bin's "
                                   "place by the powder cabinet: off the rePowder's door side"))
        # the bin beside it is a prop in the room's own group: give it a group that moves
        g = f"{room.group}:moved"
        sc.parent[g] = room.group
        sc.gmat[g] = PREP_AT
        for tag, names in room.names.items():
            parts = tag.split(":")
            if parts[0] == "prop" and int(parts[1]) in PREP_PROPS:
                for n in names:
                    sc.group_of[n] = g
                self.moved.append((f"prop {parts[1]} ({parts[2]})", "with the prep table"))
        # the chair and the tall bin in the aisle: each in a group of its own, turned about its own centre
        for tag, ((cx, cy), (nx, ny), turn) in AISLE_PROPS.items():
            g = f"{room.group}:{tag.replace(':', '_')}"
            sc.parent[g] = room.group
            sc.gmat[g] = T((nx, ny, 0.0)) @ R((0, 0, 1), turn) @ T((-cx, -cy, 0.0))
            for n in room.names.get(tag, []):
                sc.group_of[n] = g
            self.moved.append((tag, (nx - cx, ny - cy, 0.0)))


def build(sc, **kw) -> Set:
    return Set(sc, **kw)
