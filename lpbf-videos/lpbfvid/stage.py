"""The shared set for videos 2 to 4: CB154 with the printer and the two mobile arms.

Every video builds its set with build(), so the room, the printer's place and the robots' parking spots are the
same in all of them. All positions are world millimetres, z up (see cb154.py for the frame).

Where the printer stands: two layouts, chosen by LPBF_LAYOUT.

  "enclosure"  Sterling's correction of 2026-11-30 (issue 444): the printer is inside the atomizer enclosure,
               against the wall that faces the atomizer (the enclosure's page-bottom wall), on the plain bench
               video 1 ends on (2.7 x 0.94 m, top 857 mm up), its front (chamber door and guard door) to the
               atomizer across the aisle. PR 441 draws the prep table on that wall, so it is moved aside: the
               prep table with what stands on it (the powder doser, the AirGradient monitor) and the small bin
               beside it go 0.87 m straight out through the wall, to stand against its outside face, same x.
               Nothing else in the room moves. Set.moved lists what moved and by how much.
  "island"     the first run's guess, which the four videos uploaded on 2026-11-30 show: the printer on the
               black-top island (PR 441's spot E, 2.6 x 1.3 m, 0.91 m high), along its edge nearest the enclosure,
               its front to the enclosure's doorway.

The default is still "island", because videos 2 to 4 are written for it: their routes, docks and cameras name the
island. A video is moved to the enclosure layout by reworking those and then rendering with LPBF_LAYOUT=enclosure;
when all three are moved, change the default here. unreal/README.md lists what each script still assumes.

Not documented anywhere and assumed here (each is listed in the PR description and the issue thread):

  * The bench under the printer in the enclosure, and exactly where along the wall it stands: its right end stops
    68 mm short of the strip doorway in that wall, so the printer's centre is 0.58 m to the left of the atomizer's.
  * Where the prep table goes when the printer takes its wall.
  * The two mobile arms park side by side against the page-top wall, between the enclosure's corner and door
    154-2, noses to the wall.
"""
from __future__ import annotations

import numpy as np

from . import base, cb154, printer
from .base import R, T

import os

import pyvista as pv

FT = cb154.FT
LAYOUT = os.environ.get("LPBF_LAYOUT", "island")
if LAYOUT not in ("island", "enclosure"):
    raise SystemExit(f"LPBF_LAYOUT={LAYOUT!r}: island or enclosure")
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
# what PR 441 draws on that wall, moved straight out through it (world -y) to its outside face
PREP_SHIFT = (0.0, -870.0, 0.0)
PREP_STATIONS = ("prep", "doser", "airgradient")          # the table and what stands on it
PREP_PROPS = (4,)                                         # PROPS[4]: the small white bin beside the table

if LAYOUT == "enclosure":
    # the printer: turned 180 deg so its front (-Y in its own frame) faces +y, the atomizer; its back (y +300 in
    # its frame) 100 mm from the bench's back edge
    PRINTER_XY = (BENCH_CX, BENCH_BACK_Y + 100.0 + 300.0)
    PRINTER_AT = T((PRINTER_XY[0], PRINTER_XY[1], BENCH["h"] + printer.FOOT)) @ R((0, 0, 1), 180.0)
    # where a mobile arm stands to work on the printer's front: in the aisle between the bench and the atomizer,
    # its arm side (+y of the MiR) toward the printer. v3_plan.clearance puts the unit 178 mm from the bench here,
    # its nearest neighbour; 200 mm further left it is 66 mm from the heat exchanger.
    PRINTER_DOCK = (2400.0, BENCH_FRONT_Y + 470.0, 180.0)
else:
    # the printer: turned 180 deg so its front (-Y in its own frame) faces +y, the enclosure; its guard's front
    # face (y -272.5 in its frame) sits 60 mm inside the island's edge
    PRINTER_XY = (ISLAND["x"], ISLAND_EDGE_Y - 60.0 - 272.5)
    PRINTER_AT = T((PRINTER_XY[0], PRINTER_XY[1], ISLAND["h"] + printer.FOOT)) @ R((0, 0, 1), 180.0)
    # where a mobile arm stands to work on the printer's front: its arm side (+y of the MiR) toward the printer
    PRINTER_DOCK = (PRINTER_XY[0], ISLAND_EDGE_Y + 520.0, 180.0)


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
        self.room = cb154.Room(sc, booth_opacity=booth_opacity, skip_stations=skip_stations, skip_props=skip_props)
        self.moved = []
        if LAYOUT == "enclosure":
            self._enclosure_layout()
        self.printer = printer.Printer(sc, "lpbf", at=PRINTER_AT, fasteners=fasteners) if with_printer else None

    def station_xy(self, sid):
        """World (x, y) of one of PR 441's stations in this layout (the prep table's group is moved in "enclosure")."""
        x, y = self.room.station(sid)["xy"]
        if LAYOUT == "enclosure" and sid in PREP_STATIONS:
            return (x + PREP_SHIFT[0], y + PREP_SHIFT[1])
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
                sc.gmat[g] = T(PREP_SHIFT)
                self.moved.append((room.stations[sid]["name"], PREP_SHIFT))
        # the bin beside it is a prop in the room's own group: give it a group that moves
        g = f"{room.group}:moved"
        sc.parent[g] = room.group
        sc.gmat[g] = T(PREP_SHIFT)
        for tag, names in room.names.items():
            parts = tag.split(":")
            if parts[0] == "prop" and int(parts[1]) in PREP_PROPS:
                for n in names:
                    sc.group_of[n] = g
                self.moved.append((f"prop {parts[1]} ({parts[2]})", PREP_SHIFT))


def build(sc, **kw) -> Set:
    return Set(sc, **kw)
