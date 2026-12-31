#!/usr/bin/env python3
"""Stills of the rePowder in its CB154 place, the same views for any version of the model, for before/after checks.

    xvfb-run -a -s "-screen 0 1920x1080x24" python rp_stills.py out/stills/after
    # the same views of another checkout and its sources (e.g. the commit before PR 318's measured model):
    LPBF_DIR=/path/to/that/lpbf-videos LPBF_SRC=/path/to/its/.sources xvfb-run -a python rp_stills.py out/stills/before

The machine is dressed as videos 2 and 3 show it (lpbfvid.machines.add: the latch, the safety pin, DAL PR 189's camera
units, the charge station), with the lift home under the container (lpbfvid.powdercan.add_lift, or video 4a's own
lines where a checkout has no add_lift). Arm 1 stands at video 4a's container stop with its gripper on the
container's valve lever, as beat 7 takes it (video4a_powder.LEVER_END), unless --no-arm. Audrey's keep-out right of
the couplings is drawn as a see-through orange box (its Mark A numbers, the same for both models: Mark A is model
(288, 0, 0) in each), unless --no-zone. --video-views adds three of the videos' own shots with the rePowder in them
(video 2's last, video 4a's two at the container), drawn as the video draws them, without the box. Writes one PNG per
view into the folder given; nothing else is saved.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

LPBF = Path(os.environ.get("LPBF_DIR", Path(__file__).resolve().parent)).resolve()
sys.path.insert(0, str(LPBF))
os.chdir(LPBF)

from lpbfvid import base, stage, machines, powdercan, robots     # noqa: E402
from lpbfvid.base import R, T                                    # noqa: E402

import numpy as np              # noqa: E402
import pyvista as pv            # noqa: E402
from PIL import Image           # noqa: E402

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
ARM = "--no-arm" not in sys.argv
ZONE = "--no-zone" not in sys.argv
SIZE = (1600, 900)
MARK_A = np.array([288.0, 0.0, 0.0])                       # model frame
KEEP_OUT = (65.97, 342.0, -120.0, 148.0, 0.0, 331.0)       # Mark A: lpbfvid.atomizer.KEEP_OUT at e80a925

sc = base.new_scene("rp_stills", size=SIZE)
st = stage.build(sc, skip_stations=("atomizer", "doser"))
room = st.room
atom, cs = machines.add(sc, room)
W = atom.W
M = machines.M
print("model:", M.__file__, "KF face" if hasattr(M, "KF_FACE") else "videos' outlet", flush=True)
cb = atom.container_base()
if hasattr(powdercan, "add_lift"):
    powdercan.add_lift(sc, room.group, cb)
else:                                                       # video4a_powder.py's own lines before 2026-12-31
    from lpbfvid.base import S
    plate = pv.Box(bounds=(-95, 95, -95, 95, 3.0, 13.0)).triangulate()
    rails = pv.Box(bounds=(-68, -52, -345, 110, 0.0, 2.0)).triangulate().merge(
        pv.Box(bounds=(52, 68, -345, 110, 0.0, 2.0)).triangulate())
    column = pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=16.0, height=1.0, resolution=24).triangulate()
    platform = pv.Cylinder(center=(0, 0, -6.0), direction=(0, 0, 1), radius=70.0, height=12.0,
                           resolution=48).triangulate()
    sc.add("v4a/lift rails", rails, (0.55, 0.57, 0.60), "v4a:rails", specular=0.4)
    sc.add("v4a/lift plate", plate, (0.30, 0.32, 0.36), "v4a:lift", specular=0.3)
    sc.add("v4a/lift column", column, (0.62, 0.64, 0.68), "v4a:lift col", specular=0.5)
    sc.add("v4a/lift platform", platform, (0.30, 0.32, 0.36), "v4a:lift top", specular=0.3)
    sc.parent["v4a:lift"] = sc.parent["v4a:rails"] = room.group
    sc.gmat["v4a:lift"] = sc.gmat["v4a:rails"] = T((float(cb[0]), float(cb[1]), 0.0))
    sc.parent["v4a:lift col"] = sc.parent["v4a:lift top"] = "v4a:lift"
    z_top = float(cb[2]) - 1.0
    sc.gmat["v4a:lift top"] = T((0, 0, z_top))
    sc.gmat["v4a:lift col"] = T((0, 0, 13.0)) @ S((1.0, 1.0, max(z_top - 25.0, 1.0)))

if ZONE:
    x0, x1, y0, y1, z0, z1 = KEEP_OUT
    lo, hi = W(MARK_A + (x0, y0, z0)), W(MARK_A + (x1, y1, z1))
    sc.add("stills/keep-out", pv.Box(bounds=(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])).triangulate(),
           (0.98, 0.55, 0.10), "stills:zone", opacity=0.22, specular=0.0)

if ARM:
    import video4a_powder as V4A                             # its places and its lever point, as that checkout has them
    import props as P
    a1 = robots.MobileArm(sc, "arm1", V4A.CONT_STOP)
    Wk = sc.world(atom.container_group)
    lev = P.tcp_frame(tuple((Wk @ np.r_[V4A.LEVER_END, 1.0])[:3]), (0.0, 1.0, 0.0), 90.0)
    import atom_latch as AL
    a1.rb.joint_to(Tw=lev)(1.0)
    a1.rb.grip_to(AL.LT.close_for_gap(12.8))(1.0)           # closed on the 12 mm bar, as beat 7 does
    print("lever taken at model", tuple(round(float(v), 1) for v in V4A.LEVER_END), flush=True)


def cam(eye, at):
    return [tuple(float(v) for v in W(eye)), tuple(float(v) for v in W(at)), (0, 0, 1)]


VIEWS = {
    # arm 1's MiR250 stands in front of the machine (model x -200..600, y -1180..-600), so these look in from the right
    # the lower machine from the front right: cone, cup, couplings and hoses, the right latch, the right rail's end
    "front_right": (cam((1450, -760, 700), (290, -10, 250)), 34.0),
    # the cup and the lever, close, from the front right and a little above
    "cup": (cam((820, -600, 430), (300, -45, 215)), 30.0),
    # from the right, low, across the keep-out: the couplings, both hoses and their far leg, the cabinet's front
    "right": (cam((1550, -260, 380), (300, 40, 210)), 30.0),
    # the left rail and its front foot, from the front left, low
    "rails": (cam((-760, -900, 330), (-20, 200, 110)), 40.0),
}
# the videos' own cameras (world frame) with the rePowder in shot, to judge how much of the change a viewer would see.
# These draw it as that video does: no keep-out box; arm 1 and the lift (ours, video 4's) only in video 4a's
VIDEO_VIEWS = {
    "v2_back": ([(3900.0, -1500.0, 2300.0), (1750.0, -1550.0, 1000.0), (0, 0, 1)], 42.0, False),   # video 2, CAM_BACK0
    "v4a_cont": ([(3050.0, -1600.0, 1050.0), (2330.0, -880.0, 380.0), (0, 0, 1)], 42.0, True),    # video 4a, C_CONT
    "v4a_cont_lo": ([(2750.0, -1500.0, 600.0), (2300.0, -800.0, 300.0), (0, 0, 1)], 40.0, True),  # video 4a, C_CONT_LO
}
V4_NAMES = [n for n, g in sc.group_of.items()
            if g == "arm1" or g.startswith(("arm1_", "arm1ur_", "v4a:"))]
ZONE_NAMES = [n for n, g in sc.group_of.items() if g == "stills:zone"]
ALL_VIEWS = {k: (c, fov, None) for k, (c, fov) in VIEWS.items()}
if "--video-views" in sys.argv:
    ALL_VIEWS.update(VIDEO_VIEWS)
for name, (c, fov, v4_shown) in ALL_VIEWS.items():
    if v4_shown is not None:                                # a video's view: as the video draws it
        sc.show(V4_NAMES, 1.0 if v4_shown else 0.0)
        sc.show(ZONE_NAMES, 0.0)
    sc.cam, sc.view_angle = c, fov
    try:
        room.cutaway(eye=c[0])
    except TypeError:
        room.cutaway()
    for h in sc.frame_hooks:
        if h is not getattr(sc, "auditor", None):
            h(sc)
    img = sc.render_base()
    Image.fromarray(img).save(out / f"{name}.png")
    print("still", out / f"{name}.png", flush=True)
if getattr(sc, "mp4", None) is not None:
    sc.mp4.kill()
sc.pl.close()
