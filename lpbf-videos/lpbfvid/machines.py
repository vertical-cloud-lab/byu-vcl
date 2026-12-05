"""PR 318's machines in the enclosure, standing as video 4a finds them, for the videos that only show them.

Videos 4a and 4b draw PR 318's rePowder (lpbfvid.atomizer, with DAL PR 189's camera units and displays) and the
charge station inside the enclosure (lpbfvid.chargestation: the multi-doser on its table by the page-right wall, the
vacuum press and #222's rack of cups and plugs on theirs, lpbfvid.places). Videos 2 and 3 drew PR 441's simpler
atomizer and doser instead, and the doser stood outside on the prep table (Sterling on PR 488: "Videos 2 and 3 with the
doser inside the enclosure, so all four match"). This draws the same machines in the same places, so the enclosure
looks the same in all four:

    st = stage.build(sc, skip_stations=("atomizer", "doser"))
    atom, cs = machines.add(sc, st.room)

The furnace is dressed as lpbfvid.furnace.Furnace dresses it before video 4a's arm reaches it, without an arm: the
lever's safety pin through its eye, atom_latch's redrawn latch, the lid shut and latched with the bolt back, and the
camera units with the top one parked for loading. The container is on, its clamp shut. The four 5N Al cups wait in
the rack (video 4a starts with them there).
"""
from __future__ import annotations

import numpy as np

from . import atomizer, chargestation

import alloy_atomize as AA          # noqa: E402  (PR 318)
import atom_base as AB              # noqa: E402
import atom_cams as CAMS            # noqa: E402
import atom_crucible_tools as CT    # noqa: E402
import atom_latch as AL             # noqa: E402

M = AA.M
g = AA.g


def add(sc, room, cups=True):
    """PR 318's rePowder at the atomizer's spot and the charge station; returns (Atomizer, chargestation.Station)."""
    atom = atomizer.Atomizer(sc, room, effects=False)
    sc.AB, sc.AL = AB, AL
    for name, (mesh, col) in CT.pin_meshes(M.Z_ARM).items():
        sc.add(name, mesh, col, "safety_pin", specular=0.4)
    sc.parent["safety_pin"] = g("arm")
    sc.gmat["safety_pin"] = np.eye(4)
    sc.soft = set(getattr(sc, "soft", ())) | set(sc.members("safety_pin"))
    AL.swap_latch(sc)
    AB.set_joints(sc, lid=0.0, latch=0.0, loop=0.0, bolt=1.0, door=0.0, clamp0=0.0, clamp1=0.0)
    CAMS.add_units(sc)
    CAMS.set_top_arm(sc, 1.0)
    cs = chargestation.Station(sc, room.group, cups=cups)
    return atom, cs
