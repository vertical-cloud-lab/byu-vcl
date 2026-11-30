"""MiR chargers at the two parking spots, and the strip of corridor outside the entrance (video 3's set dressing).

The charger is PR 318's own model (warehouse.charger_mesh(): MiR Charge 48V, 622 x 237 x 287 mm, with its floor
plate). It carries no lettering. One stands against the page-top wall at each parking spot of lpbfvid.stage.PARK,
facing the room; a unit parks nose-in over the plate, 20 mm off the charger's front, as PR 318's charger_pose()
does. That puts the unit's centre 657 mm from the wall (PARK_Y), 17 mm further out than stage.PARK's y.

Corridor 101 is not in PR 441's model. So that the units don't arrive across empty space, a plain strip of floor
and a far wall are drawn outside the entrance, in PR 441's floor and wall colours, 2.4 m wide (assumed). They are
shown only while the camera is inside the room, where all that can be seen of them is what shows through the open
door.
"""
from __future__ import annotations

import numpy as np
import pyvista as pv

from lpbfvid import base, stage
from lpbfvid.base import R, T

import props as P            # PR 318
import warehouse as W        # PR 318

NOSE_GAP = 20.0                                             # mm between the unit's front and the charger's body
PARK_Y = -(W.CHARGER["D"] + NOSE_GAP + P.MIR["L"] / 2)      # -657: the parked unit's centre, the wall at y = 0
PARK = [(x, PARK_Y, 90.0) for x, _, _ in stage.PARK]
CORRIDOR_W = 2400.0                                         # assumed
FLOOR_C, WALL_C = base.rgb("#d8d4cc"), base.rgb("#f1eee8")  # PR 441's floor and wall


def add(sc, poses=PARK):
    """One charger per parking spot, its back on the page-top wall (y = 0), facing -y."""
    names = []
    for i, (x, _, _) in enumerate(poses):
        g = f"charger{i}"
        for nm, (mesh, col) in W.charger_mesh().items():
            sc.add(f"{g}/{nm}", mesh, col, g, **(dict(ambient=0.8) if "led" in nm else {}))
            names.append(f"{g}/{nm}")
        # the model's origin is the plate's front edge and it faces +y: turn it round and back it against the wall
        sc.gmat[g] = T((x, -W.CHARGER["D_plate"], 0.0)) @ R((0, 0, 1), 180.0)
    return names


def boxes(poses=PARK):
    """The chargers' bodies as plan obstacles (x0, x1, y0, y1) for v3_plan.audit."""
    w = W.CHARGER["W"]
    return [(f"charger{i}", "box", (x - w / 2, x + w / 2, -W.CHARGER["D"], 0.0)) for i, (x, _, _) in enumerate(poses)]


def corridor(sc, room, x0=1200.0, x1=7300.0):
    """A strip of floor and a far wall outside the entrance. -> actor names (shown or hidden together)."""
    y_out = -room.L - 200.0                                  # the page-bottom wall's outer face
    floor = pv.Box(bounds=(x0, x1, y_out - CORRIDOR_W, y_out + 195.0, -6.0, -1.0)).triangulate()
    wall = pv.Box(bounds=(x0, x1, y_out - CORRIDOR_W - 200.0, y_out - CORRIDOR_W, 0.0, room.H)).triangulate()
    sc.add("corridor/floor", floor, FLOOR_C, "corridor", ambient=0.36, diffuse=0.56, specular=0.05)
    sc.add("corridor/far walls", wall, WALL_C, "corridor", ambient=0.52, diffuse=0.40, specular=0.05)
    sc.gmat["corridor"] = np.eye(4)
    return ["corridor/floor", "corridor/far walls"]
