"""The shared set for videos 2 to 4: CB154 with the printer on the island and the two mobile arms.

Every video builds its set with build(), so the room, the printer's place and the robots' parking spots are the
same in all of them. All positions are world millimetres, z up (see cb154.py for the frame).

What is NOT documented anywhere and is assumed here (each is listed in the PR description and the issue thread):

  * The printer stands on the black-top island (PR 441's spot E, 2.6 x 1.3 m, 0.91 m high), along its edge
    nearest the atomizer enclosure, its front (chamber door and guard door) facing the enclosure's doorway.
    DAL PR 266 designs the machine for a Kardex tray 857 mm off the floor; nothing says where it goes in CB154.
    The enclosure itself has no free run of wall for a 2.0 m machine without moving the prep table, the
    cabinet or the desk, which PR 441 documents.
  * The two mobile arms park side by side against the page-top wall, between the enclosure's corner and door
    154-2, noses to the wall.
"""
from __future__ import annotations

import numpy as np

from . import base, cb154, printer
from .base import R, T

FT = cb154.FT
# PR 441 lab.js: { kind: 'labBench', opts: { w: 2.6, d: 1.3, h: 0.91 }, x: F(13.2), y: F(21.6) }
ISLAND = dict(x=13.2 * FT, y=-21.6 * FT, w=2600.0, d=1300.0, h=910.0)
ISLAND_EDGE_Y = ISLAND["y"] + ISLAND["d"] / 2            # the island's edge nearest the enclosure
# the printer: turned 180 deg so its front (-Y in its own frame) faces +y, the enclosure; its guard's front face
# (y -272.5 in its frame) sits 60 mm inside the island's edge
PRINTER_XY = (ISLAND["x"], ISLAND_EDGE_Y - 60.0 - 272.5)
PRINTER_AT = T((PRINTER_XY[0], PRINTER_XY[1], ISLAND["h"] + printer.FOOT)) @ R((0, 0, 1), 180.0)
# parking: MiR poses (x, y, heading); heading 90 puts the MiR's front end to the page-top wall
PARK = [(4760.0, -640.0, 90.0), (5620.0, -640.0, 90.0)]
# doorways (centre x, y) in world mm: the main entrance, and the enclosure's two strip-curtain doorways
ENTRANCE = ((10.2 + 14.0) / 2 * FT, -31.38 * FT)
BOOTH_DOOR_S = ((9.9 + 13.1) / 2 * FT, -10.3 * FT)        # side 0: in the enclosure's page-bottom face
BOOTH_DOOR_E = (14.0 * FT, -(6.2 + 9.4) / 2 * FT)         # side 1: in the enclosure's page-right face
# where a mobile arm stands to work on the printer's front: its arm side (+y of the MiR) toward the printer
PRINTER_DOCK = (PRINTER_XY[0], ISLAND_EDGE_Y + 520.0, 180.0)


class Set:
    """room: cb154.Room; printer: printer.Printer or None."""

    def __init__(self, sc, with_printer=True, booth_opacity=None, skip_stations=(), skip_props=(), fasteners=False):
        self.sc = sc
        self.room = cb154.Room(sc, booth_opacity=booth_opacity, skip_stations=skip_stations, skip_props=skip_props)
        self.printer = printer.Printer(sc, "lpbf", at=PRINTER_AT, fasteners=fasteners) if with_printer else None


def build(sc, **kw) -> Set:
    return Set(sc, **kw)
