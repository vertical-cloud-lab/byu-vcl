"""Every freestanding object in CB154 on 2026-11-30, as one asset each, for ../scene/populate.js.

    python populate/inventory.py            # writes populate/inventory.json and populate/inventory.csv

Where things are comes from two sources, combined:
- the room and the documented stations of ../scene/lab.js (Facilities plan, Gage's tape, photos, camera fits);
- the two-phone walk of 30 November (take 2, frames t0001-t0544): what is on each bench, shelf and floor, in
  what order and at what size. The `ev` field of each object names the frame it was read from.
Objects are placed on the surface they stand on (`on(S, u, v)`: u along the surface's width, v toward its front,
both in metres from its centre), so a bench that moves takes its contents with it.

Assets: `glb` objects come from CAD that already existed (Opentrons' reference model, byu-vcl lab-models,
robot-arms' PiPER twin, powder-doser); `kind` objects are built by ../scene/models.js (the earlier lab-tour
models) or ../scene/assets.js (new for this pass), each with its own measured size and colour.
"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_assets import REPOWDER_COMMIT   # noqa: E402  the refined rePowder's commit, pinned there and only there

F = 0.3048
W, L = 25.78 * F, 31.38 * F
X158, Y158 = 8.53 * F, 18.08 * F
BX, BY = 5.2, 10.3 * F          # enclosure: 5.2 m long (measured from t0209_B, see ../scene/lab.js), 10.3 ft deep
DX = BX - 14 * F                 # how far the face toward the sink moved out from the old 14 ft (0.93 m)
DESK_H = 0.9
FACING = {'down': 0.0, 'right': math.pi / 2, 'up': math.pi, 'left': -math.pi / 2}

SRC = {
    'ot2': dict(cad=True, label="Opentrons' reference STEP", url='https://github.com/Opentrons/ot2'),
    'lab': dict(cad=True, label='lab-models CAD (byu-vcl PR #240)', url='https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models'),
    'labware': dict(cad=True, label='lab-models labware CAD', url='https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models/exports/labware'),
    'piper': dict(cad=True, label='robot-arms PiPER twin meshes', url='https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/Digital%20Twin/assets/piper'),
    'arms_tag': dict(cad=True, label='robot-arms AprilTag cube print', url='https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/AprilTags/Tag%20Cubes'),
    'doser': dict(cad=True, label='powder-doser CAD', url='https://github.com/vertical-cloud-lab/powder-doser/tree/claude/issue-165-20261001-1931/cad/full-assembly'),
    'repowder': dict(cad=True, label=f'refined rePowder model (byu-vcl vertical-lab/repowder/export, {REPOWDER_COMMIT[:7]})',
                     url=f'https://github.com/vertical-cloud-lab/byu-vcl/tree/{REPOWDER_COMMIT}/vertical-lab/repowder/export'),
    'tour': dict(cad=False, label='lab-tour model', url='../scene/models.js'),
    'new': dict(cad=False, label='new model', url='../scene/assets.js'),
}

ITEMS, FIXTURES, GROUPS = [], [], []
_ids = set()


def group(gid, title, sub='', **view):
    GROUPS.append(dict(id=gid, title=title, sub=sub, **view))
    return gid


def _id(name):
    base = ''.join(c if c.isalnum() else '-' for c in name.lower()).strip('-')[:40]
    k, i = base, 2
    while k in _ids:
        k, i = f'{base}-{i}', i + 1
    _ids.add(k)
    return k


def add(g, name, *, x, y, elev=0.0, facing='down', rot=0, kind=None, opts=None, glb=None, src='new', ev='', est=False,
        label=False, wall=False, fixture=False, **extra):
    it = dict(id=_id(name), name=name, group=g, x=round(x, 3), y=round(y, 3), elev=round(elev, 3), facing=facing, rot=rot,
              source=SRC[src], ev=ev, est=est, label=label, wall=wall)
    if glb:
        it['glb'] = '../populate/assets/' + glb
    if kind:
        it['kind'] = kind
    if opts:
        it['opts'] = opts
    it.update(extra)
    (FIXTURES if fixture else ITEMS).append(it)
    return it


class S:
    """A surface: centre (x, y), width w along its local x, depth d (front = +v), top at h, facing like lab.js."""

    def __init__(self, x, y, w, d, h, facing='down', rot=0):
        self.x, self.y, self.w, self.d, self.h, self.facing, self.rot = x, y, w, d, h, facing, rot
        self.th = FACING[facing] + math.radians(rot)

    def at(self, u, v):
        c, s = math.cos(self.th), math.sin(self.th)
        return self.x + u * c + v * s, self.y - u * s + v * c


def on(g, surf, u, v, name, elev=None, rot=0, **kw):
    x, y = surf.at(u, v)
    return add(g, name, x=x, y=y, elev=surf.h if elev is None else elev, facing=surf.facing, rot=surf.rot + rot, **kw)


def B(w, d, h, color='#b68a58', **o):        # a cardboard box
    return dict(kind='box', opts=dict(w=w, d=d, h=h, color=color, **o))


def bottle(d, h, body='#f2f2ee', cap='#ffffff', **o):
    return dict(kind='bottle', opts=dict(d=d, h=h, body=body, cap=cap, **o))


# ============================================================================ the empty room's built-ins (fixtures)
# (from lab.js PROPS: they are part of the building, so they are there before anything is brought in)
fx = lambda name, **kw: add('fixtures', name, fixture=True, src='tour', **kw)
# the counter runs from 0.12 m off the page-top wall to the pilaster (t0209_B: its far end at y 0.05-0.3; t0489_B)
fx('Sink and eye-rinse counter, upper cabinet', kind='counter', opts=dict(w=2.99, d=0.76, h=0.91, sink=True, upper=True, upperW=1.0, upperDx=0.95), x=W - 0.38, y=1.615, facing='left')
# its open shelves: two bays, y 7.20-8.31-9.20 (to the pilaster), 1.36-2.29 m high, middle shelf 1.84 (rays from the
# SfM-posed t0060_B, t0062_B, t0064_B onto the shelves' face; the walk-in tour had three 0.8 m bays from 6.83 m, 1.45-2.07)
SH_Y0, SH_Y1, SH_LO, SH_H = 7.20, 9.20, 1.36, 0.93
fx('Built-in L-desk, run A, with open shelves', kind='wallDesk', opts=dict(w=9.13 * F, d=0.8, h=DESK_H, shelves=True, shelfY=SH_LO, shelfH=SH_H, shelfW=SH_Y1 - SH_Y0,
   shelfDx=(SH_Y0 + SH_Y1) / 2 - (22.25 * F + 9.13 * F / 2), bays=[8.31 - SH_Y0, SH_Y1 - 8.31]), x=W - 0.4, y=22.25 * F + 9.13 * F / 2, facing='left')
fx('Built-in L-desk, run B', kind='wallDesk', opts=dict(w=7.85 * F, d=2.625 * F, h=DESK_H), x=15.1 * F + 7.85 * F / 2, y=L - 2.625 * F / 2, facing='up')
fx('Pass-through shutter', kind='shutter', opts=dict(w=1.17, h=1.04, y=DESK_H + 0.15, frameW=1.3, hood=0.4, ledge=0.2), x=21.1 * F, y=L - 0.02, facing='up')
# 2.16 x 1.46 m, y 4.80-6.96, h 0.84-2.30: rays from SfM-posed frames onto the wall (left edge and top from t0068_B, which
# the door 154A frame pins at 1.2 px; bottom from t0073_B and t0080_B; right edge from t0062_B, t0064_B and t0080_B).
# Its rectified photo comes out 1.46:1, the same shape; it had been drawn as a 6 x 4 ft board from 0.9 m.
fx('Whiteboard, page-right wall', kind='wallBoard', opts=dict(w=2.16, h=1.46), x=W - 0.012, y=4.80 + 1.08, elev=0.84, facing='left',
   decals=[dict(src='tex/whiteboard_right.jpg', w=2.12, h=1.42, y=0.73, rough=0.25)])
fx('Chilled-water and power drops', kind='wallPipes', opts=dict(h=3.4, y0=1.62), x=6.3 * F, y=0.0)
fx('Paper-towel dispenser by the 154A door', kind='towelDispenser', x=W - 0.33 - 0.11, y=11.0 * F, elev=1.25, facing='left')
# (a second towel dispenser, at the counter's far end, is not there: t0209_B looks straight at that wall)
fx('Fire alarm by the entrance', kind='fireAlarm', x=4.58, y=L - 0.03, elev=2.15, facing='up')
fx('Green sign holder by the entrance', kind='wallSign', opts=dict(w=0.14, h=0.2, color='#1f2226', accent='#5cc93f'), x=4.78, y=L - 0.01, elev=1.32, facing='up')
fx('NOTICE sign (no food or drink), CB158 wall', kind='wallSign', opts=dict(w=0.25, h=0.18, color='#f4f4f2', accent='#1f4fa8'), x=X158 + 0.01, y=7.2, elev=2.08, facing='right')   # above the whiteboard's end (t0509_B)
fx('Empty coat-hook rail, CB158 wall', kind='hook', opts=dict(n=5, w=0.4), x=X158 + 0.012, y=8.95, elev=1.6, facing='right')   # left of the ladder (t0509_B, t0517_B, t0519_B)
fx('BYU plaque above the OT-2', kind='wallSign', opts=dict(w=0.26, h=0.32, color='#1f2226'), x=4.98, y=L - 0.012, elev=1.85, facing='up')
fx('Light switch by the entrance', kind='wallSign', opts=dict(w=0.08, h=0.12, color='#f4f4f2'), x=4.45, y=L - 0.01, elev=1.2, facing='up')
fx('Disconnect switch 1 (atomizer supply)', kind='disconnect', x=5.33, y=0.08, elev=1.33, facing='down')   # t0209_B: x 5.19-5.57, h 1.33-1.90
fx('Disconnect switch 2', kind='disconnect', x=5.62, y=0.08, elev=1.4, facing='down', opts=dict(w=0.26, h=0.34))
fx('Coat-hook rail by the entrance', kind='hook', opts=dict(n=3, w=0.45), x=2.88, y=L - 0.012, elev=1.62, facing='up')
fx('LED strip, enclosure ceiling (1)', kind='bin', opts=dict(w=1.2, d=0.08, h=0.04, m='ledLight'), x=7.0 * F, y=3.4 * F, elev=3.15)
fx('LED strip, enclosure ceiling (2)', kind='bin', opts=dict(w=1.2, d=0.08, h=0.04, m='ledLight'), x=7.0 * F, y=6.9 * F, elev=3.15)

# ============================================================================ 1. the atomizer enclosure
g = group('enclosure', 'The atomizer enclosure', '5.2 × 3.1 m galvanized booth (about 17 × 10 ft), at least 3.2 m tall, two PVC strip doors',
          cam=[5.3, 3.4, 4.7], at=[2.0, 0.8, 1.35], fov=52, drift=8)
add(g, 'Atomizer enclosure, 17 × 10.3 ft, at least 10.5 ft tall', kind='enclosure', x=BX / 2, y=BY / 2, src='tour', label=True, seq=-10, wall=True, ev='t0281_A, t0321_A')
# the rePowder, the H2D and the OT-2's blackout are built to the walk frames rather than from lab-models' STEP
# approximations (byu-vcl PR #240), which had the wrong colours and proportions; the OT-2 box keeps the CAD's envelope
# Along the back wall the walk shows, left to right: the desk, the heat exchanger, the chilled-water drops, the
# atomizer, its vacuum pump on the floor, the three cylinders, then the sink-side face (t0310_B-t0313_B, t0341_B-t0349_B,
# t0297_B, t0309_B). Measured against the cylinders (0.235 m across, so ~2.2 m away in t0309_B): the right cylinder ends
# 0.19 m short of the corner with the sink-side face, the blue cabinet's right side is 0.37 m left of the first cylinder
# (t0310_B), and its left side is 0.78 m right of the copper drop (t0349_B, block courses of 8 in as the ruler). Until
# 3 December the atomizer stood 1.1 m further left, in front of the drops, from the 10/01 frame and the 14 ft enclosure.
# Since 31 December the rePowder is the refined model (byu-vcl vertical-lab/repowder/export at REPOWDER_COMMIT: Audrey's
# readings at the machine of Dec 29, the Dec 4 calipers, AMAZEMET's videos for the rest), made light by build_repowder.py
# and placed by its own origin, Mark A: the floor under the cone's axis. Mark A in the room (../atomizer/README.md):
# - x 3.685 m: Audrey's reading to the left wall (F2), the page-left block wall at x = 0. Her 1.73 m to the right wall
#   would put the sink-side face at 5.415 m, where the tour has 5.20 (and the electrical shorts 5.48): the walls stay,
#   so in the tour the machine is 1.515 m from that face. The walk agrees once the enclosure is longer: the cylinders
#   are placed from that face, and the 0.37 m the walk sees between them and the blue cabinet comes back at 5.415.
# - y 1.15 m: the refined model's back wall, which it assumes from the nearest outlet (F5: 1.15 m back, on the back wall
#   in photo E5); Audrey couldn't use the wall itself for cords. The parametric model before stood against the wall.
# The old walk-fit centre was x 3.33 (t0309_B, t0310_B, t0349_B), 0.37 m left of where the box centre is now.
MARK_A = (3.685, 1.150)
SIDECAR = '../populate/assets/repowder_refined.json'
add(g, 'AMAZEMET rePowder ultrasonic atomizer', glb='repowder_refined.glb', origin=True, x=MARK_A[0], y=MARK_A[1], src='repowder', label=True, seq=-9,
    ev="refined model at Mark A (Audrey's readings, Dec 29: left wall 3.685 m; outlet 1.15 m back); "
       't0317_A, t0317_B, t0341_A show it from the front: blue cabinet, stainless chamber and furnace, the HMI on its arm')
add(g, 'Argon cylinder 1 (5N), brass regulator', kind='cylinder', opts=dict(d=0.23, h=1.45, body='#1f2b5c', cap='#c9a54a', shoulder='#8a4b2c'), x=4.36, y=0.2, label=True, seq=-8, ev='t0293_A, t0309_A, t0309_B')
add(g, 'Argon cylinder 2 (5N), orange-top regulator', kind='cylinder', opts=dict(d=0.23, h=1.45, body='#22306a', cap='#e8772e', shoulder='#7a3f2c'), x=4.63, y=0.2, seq=-8, ev='t0309_A, t0309_B')
add(g, 'Gas cylinder 3, maroon, teal cap', kind='cylinder', opts=dict(d=0.23, h=1.42, body='#22306a', cap='#2a8a8a', shoulder='#5a2a2a'), x=4.90, y=0.2, seq=-8, ev='t0293_A, t0309_A, t0309_B')
add(g, 'Three-place cylinder wall rack and chains', kind='bin', opts=dict(w=0.85, d=0.06, h=0.05, m='steelDark'), x=4.63, y=0.04, elev=1.05, src='tour', ev='t0309_A, t0309_B')
add(g, 'Nilfisk CFM 118EXP ATEX vacuum', kind='vacuum', x=12.9 * F + DX, y=2.5 * F, src='tour', label=True, ev='t0309_A')
# the black AMAZEMET heat-exchanger cabinet stands against the back wall between the desk and the atomizer, with the
# chilled-water drops behind it and the AirGradient on top (t0313_B, t0317_B, t0339_B)
add(g, 'Heat exchanger (black AMAZEMET cabinet)', kind='heatSink', opts=dict(w=0.6, d=0.62, h=0.74, color='#3a3f46'), x=1.45, y=0.62, facing='down', label=True, ev='t0317_B, t0339_B')
add(g, 'AirGradient ONE air monitor (on the heat exchanger)', kind='airgradient', x=1.5, y=0.66, elev=0.74, src='tour', label=True, ev='t0339_B: the white monitor on the heat exchanger')
add(g, 'Carton on the heat exchanger ("this side up")', **B(0.24, 0.2, 0.32), x=1.62, y=0.45, elev=0.74, ev='t0339_B')
add(g, 'Papers on the heat exchanger', kind='sheet', opts=dict(w=0.22, d=0.28, n=2), x=1.3, y=0.68, elev=0.74, rot=10, ev='t0339_B')
desk = S(0.6, 0.42, 1.1, 0.76, 0.74, 'down')
add(g, 'Consumables desk (sit-stand, light wood top)', kind='deskTable', opts=dict(w=1.1, d=0.76, h=0.74, top='#d9c29a', legs='#8a929b', base='sitstand'), x=desk.x, y=desk.y, label=True, ev='t0313_B, t0329_B')
for u, v, nm, spec in [
    (-0.5, -0.2, 'Black hard case', dict(kind='caseBox', opts=dict(w=0.42, d=0.3, h=0.14))),
    (-0.42, 0.12, 'Blue air hose', dict(kind='cableCoil', opts=dict(d=0.28, color='#3b82f6', t=0.03))),
    (-0.15, -0.22, 'IFA-8765 carton', B(0.16, 0.14, 0.32, label='#f4f4f2')),
    (0.0, -0.24, 'IFA-8765 carton 2', B(0.16, 0.14, 0.32, label='#f4f4f2')),
    (0.15, -0.24, 'IFA-8765 carton 3', B(0.16, 0.14, 0.32, label='#f4f4f2')),
    (0.08, 0.05, 'AMAZEMET bottle', bottle(0.085, 0.2, cap='#1f3a8a', label='#1f3a8a', kind='square')),
    (0.18, 0.02, 'Boron nitride spray can', dict(kind='can', opts=dict(d=0.065, h=0.22, body='#f4f4f2', cap='#9aa1a9'))),
    (0.35, -0.12, 'Ear defenders', dict(kind='printedPart', opts=dict(w=0.18, d=0.1, h=0.16, color='#17191c', kind='gripper'))),
    (0.5, -0.1, 'Ear defenders 2', dict(kind='printedPart', opts=dict(w=0.18, d=0.1, h=0.16, color='#17191c', kind='gripper'))),
    (-0.25, 0.2, 'Orange-handled hacksaw', dict(kind='tool', opts=dict(kind='screwdriver', color='#e8772e', l=0.34))),
    (-0.05, 0.25, 'Zip bags of parts', dict(kind='bag', opts=dict(w=0.3, d=0.2, h=0.05, color='#dfe6ee'))),
    (0.25, 0.22, 'Box of nitrile gloves', B(0.24, 0.12, 0.09, '#1f2226', label='#e8772e')),
    (0.42, 0.18, 'Powder bag ("G")', dict(kind='bag', opts=dict(w=0.22, d=0.16, h=0.08, color='#f4f4f2', opacity=1))),
    (0.52, 0.28, 'Respirator mask', dict(kind='printedPart', opts=dict(w=0.14, d=0.1, h=0.08, color='#2b2e33'))),
    (-0.08, 0.05, 'White box, small', B(0.11, 0.09, 0.06, '#f4f4f2')),
    (0.3, -0.28, 'Roll of filter paper', dict(kind='bottle', opts=dict(d=0.07, h=0.22, body='#fafafa', cap='#fafafa', kind='jar'))),
]:
    on(g, desk, u, v, nm, ev='t0329_B', **spec)
on(g, desk, -0.45, 0.0, 'Clamp-lid pail under the desk', elev=0, kind='bucket', opts=dict(d=0.3, h=0.36, body='#1f2226', lid='#1f2226'), ev='t0313_B, t0317_B')
on(g, desk, 0.05, -0.05, 'Carton of tape rolls under the desk', elev=0, **B(0.42, 0.32, 0.25, open=True), ev='t0339_B')
on(g, desk, 0.45, -0.1, 'AMAZEMET carton under the desk', elev=0, **B(0.4, 0.35, 0.3), ev='#288 photos, t0313_B')
add(g, 'Hoses and cables from the heat exchanger to the drops', kind='cableCoil', opts=dict(d=0.45, color='#24272c', t=0.06), x=1.75, y=0.25, ev='t0345_B')
add(g, 'Open carton beside the heat exchanger', **B(0.45, 0.35, 0.3, open=True), x=1.0, y=1.25, rot=-20, ev='t0313_B, t0317_B')
add(g, 'Red office chair', kind='officeChair', opts=dict(seat='#a61e24', back='#1f2226'), x=3.2 * F, y=4.0 * F, rot=160, ev='t0313_A, t0317_A')
add(g, 'Powder storage cabinet (steel)', kind='cabinet', opts=dict(w=0.91, d=0.51, h=1.9), x=0.85 * F, y=4.2 * F, facing='right', src='tour', label=True, ev='t0353_A, t0357_A')
# the floor at the rePowder, drawn from the sidecar in Mark A's frame (world.js): the mat (8.86 mm, measured; its edges
# are the refined model's assumption, so dashed), the walkway line and Mark A (measured). The keep-out zones under the
# cone (and Audrey's stay-out right of the couplings) are in the sidecar, not drawn: too small for the room's views
add(g, 'Antistatic floor mat (8.86 mm), edges estimated', kind='repowderMat', sidecar=SIDECAR, x=MARK_A[0], y=MARK_A[1], src='repowder', est=True,
    ev="Audrey (item 2): 8.86 mm thick, from Mark A forward; the edges are the refined model's (room.mat, open); t0313_B shows a dark mat there")
add(g, 'Walkway line 400 mm in front of Mark A, and Mark A', kind='repowderWalkway', sidecar=SIDECAR, x=MARK_A[0], y=MARK_A[1], src='repowder',
    opts=dict(x0=round(-MARK_A[0] * 1000), x1=round((BX - MARK_A[0]) * 1000)),
    ev="Audrey (F1): nothing fixed may stand more than 400 mm in front of Mark A; wall to wall as in the refined model, clipped to the tour's walls")

add(g, 'Vacuum pump box', kind='crate', opts=dict(w=0.3, d=0.22, h=0.2, m='grey'), x=4.03, y=0.3, src='tour', ev='t0297_B, t0309_B: on the floor between the atomizer and the cylinders')
add(g, 'Big grey trash can with liner', kind='trashCan', opts=dict(d=0.56, h=0.69, color='#6b7076'), x=12.0 * F + DX, y=4.4 * F, ev='t0301_A, t0309_A')
add(g, 'Black backpack', kind='backpack', x=11.0 * F + DX, y=3.2 * F, rot=20, ev='t0297_A, t0309_A')
prep = S(7.25 * F, 8.85 * F, 1.52, 0.76, 0.76, 'up')
add(g, 'Prep table (white top)', kind='deskTable', opts=dict(w=1.52, d=0.76, h=0.76, top='#f4f4f2', legs='#c5cad0'), x=prep.x, y=prep.y, facing='up', label=True, ev='t0365_A, t0381_B')
on(g, prep, -0.05, 0.02, 'A&D HR-100A balance with breeze break', glb='lw_balance_hr100a.glb', up='z', src='labware', label=True, seq=1, ev='t0381_B')
on(g, prep, -0.05, 0.02, 'Powder doser (auger, servos and mounting plate)', elev=0.76 + 0.2, glb='full_assembly_165.glb', scale=0.001, src='doser', label=True, seq=2,
   ev='t0365_A, t0381_B: the doser stands on the prep table inside the enclosure')
on(g, prep, -0.05, 0.02, 'Doser frame (blue printed uprights and bridge)', kind='printedPart', opts=dict(w=0.34, d=0.3, h=0.52, color='#2f6fe0', kind='rack'), ev='t0381_B')
on(g, prep, 0.35, -0.15, 'Doser camera pole', kind='printedPart', opts=dict(w=0.025, d=0.025, h=0.45, color='#17191c'), ev='t0381_B')
on(g, prep, 0.45, 0.15, 'Doser control board', kind='pcbBoard', opts=dict(w=0.1, d=0.07), ev='t0381_B')
on(g, prep, 0.55, -0.12, 'Wood block', kind='printedPart', opts=dict(w=0.18, d=0.07, h=0.07, color='#d9b27c'), rot=25, ev='t0381_B')
for k in range(4):
    on(g, prep, -0.42 + 0.035 * k, 0.12 + 0.012 * k, f'20 mL vial with powder ({k + 1})', glb='lw_vial_20ml_powder.glb', up='z', src='labware', tint={'cap': '#c0262d'}, ev='t0381_B')
on(g, prep, -0.6, -0.2, 'Wire spool and USB hub', kind='printedPart', opts=dict(w=0.08, d=0.08, h=0.05, color='#1f2226', look='device'), ev='t0381_B')
on(g, prep, 0.15, 0.25, 'Tweezers and probe', kind='tool', opts=dict(kind='marker', color='#c5cad0', l=0.16), ev='t0381_B')
t2 = S(3.05 * F, 8.85 * F, 1.2, 0.6, 0.74, 'up')
add(g, 'Work table 2 (white top)', kind='deskTable', opts=dict(w=1.2, d=0.6, h=0.74, top='#efe9dc', legs='#c5cad0'), x=t2.x, y=t2.y, facing='up', ev='t0389_B, t0401_B')
for u, v, nm, spec in [
    (-0.35, -0.05, 'Gilson pipette-tip carton', B(0.3, 0.24, 0.16, '#f4f4f2', label='#2563eb')),
    (0.1, 0.05, 'Purple tool case', dict(kind='caseBox', opts=dict(w=0.24, d=0.12, h=0.06, color='#6b2a8a'))),
    (0.25, -0.1, 'Flashlight', dict(kind='tool', opts=dict(kind='flashlight', color='#1f2226', l=0.25))),
    (0.0, -0.15, 'Screwdriver', dict(kind='tool', opts=dict(kind='screwdriver', color='#1f2226', l=0.22))),
    (0.35, 0.12, 'Black marker pens', dict(kind='tool', opts=dict(kind='marker', color='#1f2226', l=0.14))),
    (-0.1, 0.2, 'Printed sheets', dict(kind='sheet', opts=dict(n=3))),
    (0.48, -0.12, 'Insulated bottle (black)', bottle(0.075, 0.24, body='#1f2226', cap='#3f444b')),
    (0.48, 0.12, 'Wash bottle, blue', bottle(0.07, 0.18, body='#9fd0f0', cap='#2563eb', kind='wash')),
    (-0.5, 0.18, 'White cup', dict(kind='tub', opts=dict(d=0.08, h=0.09, body='#f4f4f2', lid='#f4f4f2'))),
]:
    on(g, t2, u, v, nm, ev='t0385_A, t0389_B', **spec)
on(g, t2, 0.3, 0.05, 'White bucket under table 2', elev=0, kind='bucket', opts=dict(d=0.28, h=0.36, body='#f4f4f2', lid='#f2c230'), ev='t0401_B')
add(g, 'Purple office chair', kind='officeChair', opts=dict(seat='#6b2a6a', back='#6b2a6a'), x=3.3 * F, y=7.0 * F, rot=200, ev='t0389_B, t0393_B')
add(g, 'Black drafting stool holding the power strip', kind='stool', x=13.3 * F + DX, y=9.6 * F, src='tour', ev='#288 photos')
add(g, 'Quest Dual 155 dehumidifier (on the roof)', kind='dehumidifier', opts=dict(w=0.81, d=0.43, h=0.47, rods=0.5), x=10.8 * F + DX, y=2.4 * F, elev=3.3, src='tour', est=True, ev='w02MRlZhpNk thumbnail')
add(g, 'Enclosure camera picam-ot2 (offline since 11-09)', kind='camera', opts=dict(cone=0.0, fov=95, tilt=-38), x=13.55 * F + DX, y=9.85 * F, elev=3.05, rot=-126, src='tour', est=True, wall=True, ev='10/01 frame')

# ============================================================================ 2. the PiPER corner
g = group('piper', 'The PiPER corner', 'Arm cell on its pine table, the H2D, and the AprilTag bench', cam=[4.7, 2.9, 4.9], at=[1.3, 0.85, 4.45], fov=50, drift=-10)
cell = S(2.1 * F, 15.95 * F, 1.22, 1.22, 0.78, 'right')
add(g, 'Pine X-leg table under the cell', kind='pineTable', opts=dict(w=1.22, d=1.22, h=0.76), x=cell.x, y=cell.y, facing='right', src='tour', ev='t0429_A, t0457_A')
add(g, 'Plywood top', kind='bin', opts=dict(w=1.22, d=1.22, h=0.019, m='plywood'), x=cell.x, y=cell.y, elev=0.76, facing='right', src='tour', ev='t0457_A')
add(g, 'PVC-and-canvas arm cell (50 in)', kind='pvcCell', opts=dict(s=1.278, left=False), x=cell.x, y=cell.y, elev=0.78, facing='right', src='tour', label=True, ev='t0425_A, t0441_A, t0449_A')
on(g, cell, -0.02, -0.03, 'AgileX PiPER arm', glb='piper_rest.glb', rot=-40, src='piper', label=True, ev='t0429_A')
on(g, cell, -0.35, 0.18, 'Bambu Lab A1 mini "Thumbelina"', glb='a1mini.glb', up='z', rot=45, src='lab', label=True, ev='h5TJ0nLUljU 11-29 frame')
on(g, cell, -0.24, -0.33, 'AMS lite with four spools', kind='amsLite', rot=45, src='tour', ev='t0453_A')
on(g, cell, 0.0, -0.5, 'Plywood box', kind='bin', opts=dict(w=0.5, d=0.22, h=0.16, m='plywood'), src='tour', ev='t0453_A')
on(g, cell, 0.27, -0.34, 'Large open carton', kind='carton', rot=10, src='tour', ev='t0453_A')
on(g, cell, -0.08, 0.3, 'Black mock-up of the CubXL deck', kind='mockDeck', rot=15, src='tour', ev='t0457_A')
on(g, cell, -0.45, 0.46, 'Pink bin', kind='bin', opts=dict(w=0.2, d=0.14, h=0.07, m='pink'), rot=80, src='tour', ev='11-29 frame')
on(g, cell, 0.1, 0.06, 'Blue build plate', kind='bin', opts=dict(w=0.2, d=0.09, h=0.03, m='bluePlate'), rot=25, src='tour', ev='11-29 frame')
on(g, cell, 0.53, 0.03, 'Black tray', kind='bin', opts=dict(w=0.05, d=0.3, h=0.06, m='black'), src='tour', ev='11-29 frame')
on(g, cell, 0.23, 0.24, 'Plywood offcut', kind='bin', opts=dict(w=0.33, d=0.2, h=0.02, m='plywood'), src='tour', ev='11-29 frame')
on(g, cell, 0.47, -0.56, 'Pi 5 board', kind='bin', opts=dict(w=0.09, d=0.06, h=0.02, m='pcb'), src='tour', ev='11-29 frame')
on(g, cell, 0.12, 0.45, 'Red parts tray', kind='printedPart', opts=dict(w=0.12, d=0.08, h=0.03, color='#c0262d'), ev='t0457_A')
on(g, cell, -0.2, 0.42, 'Blue printed gripper part', kind='printedPart', opts=dict(w=0.08, d=0.06, h=0.05, color='#2f6fe0', kind='gripper'), ev='t0457_A')
for k, (dz, r) in enumerate([(0.62, -135), (-0.62, -45)]):
    on(g, cell, 0.61, dz, f'Cell camera {k + 1} (Pi camera on its post)', elev=0.78 + 1.18, kind='camera', opts=dict(cone=0.0, fov=90, tilt=-30), rot=r, src='tour', wall=True, ev='robot-arms#38')
    on(g, cell, 0.5, dz * 0.8, f'Pi 5 for cell camera {k + 1}', kind='pi', src='tour', ev='robot-arms#38')
on(g, cell, 0.6, 0.6, 'Yellow E-stop on the front-right leg', elev=0.45, kind='bin', opts=dict(w=0.08, d=0.08, h=0.08, m='yellow'), src='tour', wall=True, ev='t0457_A')
# measured in the corner stretch (control points: the pillar's two edges, the cell's E-stop leg and front post): the
# bench's left end is just right of the pillar and its front about 0.8 m off the enclosure face
h2b = S(2.565, 3.6, 1.29, 0.68, 0.91, 'down')
add(g, 'Black-top bench with wood cabinet (H2D bench)', kind='labBench', opts=dict(w=1.29, d=0.68, h=0.91, base='woodCab'), x=h2b.x, y=h2b.y, src='tour', ev='t0413_A, t0415_B, t0417_A')
on(g, h2b, -0.36, -0.03, 'Bambu Lab H2D "Théoden"', kind='h2dPrinter', opts=dict(w=0.492, h=0.626, d=0.515), src='new', label=True,
   ev='t0417_A, t0425_A, t0423_B: black body, light-grey front frame round a big window; size from lab-models bambu_h2d.step')
on(g, h2b, -0.36, -0.03, 'AMS 2 Pro on the H2D', elev=0.91 + 0.626, kind='amsTop', opts=dict(w=0.38, d=0.27, h=0.2), ev='t0425_A')
for u, v, nm, spec in [
    (0.1, 0.05, 'White printed stand, blue tape', dict(kind='printedPart', opts=dict(w=0.18, d=0.16, h=0.2, color='#f4f4f2', kind='stand'))),
    (0.3, 0.2, 'Bambu accessory box', B(0.14, 0.12, 0.08, '#f4f4f2', label='#e8772e')),
    (0.42, 0.0, 'Bambu accessory box, flat', B(0.2, 0.14, 0.05, '#f4f4f2', label='#e8772e')),
    (0.55, -0.15, 'White box', B(0.09, 0.09, 0.09, '#f4f4f2')),
    (0.22, 0.27, 'Red-handled cutters', dict(kind='tool', opts=dict(kind='pliers', color='#c0262d', l=0.16))),
]:
    on(g, h2b, u, v, nm, ev='t0417_A', **spec)
add(g, 'Tall carton beside the H2D bench', **B(0.42, 0.42, 1.02), x=3.45, y=3.62, rot=5, ev='t0417_A, t0419_B')
add(g, 'Blue two-drawer cabinet', kind='fileCabinet', opts=dict(w=0.42, d=0.5, h=0.95), x=0.9, y=4.0, facing='right',
    ev='t0415_B, t0419_B, t0427_B; where and how tall from the PiPER corner\'s SfM points (blue, x 0.7-1.1, y 3.9-4.1, up to 1.0 m) and the posed t0424_B, t0428_B, t0432_B')
add(g, 'Small translucent bin', kind='trashCan', opts=dict(d=0.25, h=0.3, color='#dfe6ee', bag=None, square=True), x=1.72, y=4.3, ev='t0415_B, t0433_A')
add(g, 'Black step stool', kind='sideTable', opts=dict(w=0.42, d=0.32, h=0.42, top='#1f2226'), x=2.0, y=4.5, rot=15, ev='t0415_B, t0469_A')
add(g, 'Black power supply on the conduit', kind='caseBox', opts=dict(w=0.16, d=0.1, h=0.28, handle=False), x=3.05, y=BY + 0.08, elev=1.35, wall=True, ev='t0423_B')
atb = S(6.4 * F, 16.95 * F, 1.29, 0.68, 0.9, 'up')
add(g, 'Black-top bench on wood open shelves (AprilTag bench)', kind='shelfBench', opts=dict(w=1.29, d=0.68, h=0.9), x=atb.x, y=atb.y, facing='up', label=True, ev='t0461_A, t0465_A')
for u, v, nm, spec in [
    (-0.15, 0.05, 'AprilTag sheet', dict(kind='sheet', opts=dict(w=0.43, d=0.28, color='#f7f7f7', n=2))),
    (0.25, -0.05, 'White acrylic plate', dict(kind='sheet', opts=dict(w=0.3, d=0.3, color='#eef2f5'))),
    (-0.45, 0.12, 'Blue printed gripper finger', dict(kind='printedPart', opts=dict(w=0.1, d=0.07, h=0.06, color='#2f6fe0', kind='gripper'))),
    (-0.38, -0.12, 'Blue printed gripper finger 2', dict(kind='printedPart', opts=dict(w=0.1, d=0.07, h=0.06, color='#2f6fe0', kind='gripper'))),
    (-0.2, -0.2, 'Blue tag-cube collar', dict(kind='printedPart', opts=dict(w=0.06, d=0.06, h=0.08, color='#2f6fe0'))),
    (0.1, 0.18, 'Scissors', dict(kind='tool', opts=dict(kind='scissors', color='#e8772e', l=0.18))),
    (0.45, 0.1, 'White rod on a blue holder', dict(kind='printedPart', opts=dict(w=0.2, d=0.05, h=0.05, color='#f4f4f2'))),
    (-0.5, -0.15, 'Blue printed mini robot arm (servo)', dict(kind='printedPart', opts=dict(w=0.16, d=0.1, h=0.18, color='#2f6fe0', kind='gripper'))),
    (-0.05, 0.05, 'Blue printed mini robot arm (servo), second', dict(kind='printedPart', opts=dict(w=0.16, d=0.1, h=0.18, color='#2f6fe0', kind='gripper'))),
    (-0.25, 0.2, 'Power adapter', dict(kind='printedPart', opts=dict(w=0.06, d=0.05, h=0.03, color='#1f2226'))),
    (0.15, -0.15, 'Gripper-sleeve carton', B(0.06, 0.04, 0.14, '#f4f4f2', label='#2563eb')),
    (0.35, -0.2, 'Black parts', dict(kind='printedPart', opts=dict(w=0.08, d=0.05, h=0.04, color='#17191c'))),
    (-0.05, -0.22, 'AprilTag cube collar (A)', dict(glb='tag_collar.glb', up='z', src='arms_tag')),
]:
    on(g, atb, u, v, nm, ev='t0461_A', **spec)
for k, (u, v, e, nm, spec) in enumerate([
    (-0.2, 0.0, 0.45, 'F-clamp (orange)', dict(kind='clamp', opts=dict(l=0.3))),
    (0.0, 0.05, 0.45, 'F-clamp (orange) 2', dict(kind='clamp', opts=dict(l=0.3))),
    (0.15, -0.05, 0.45, 'F-clamp (black)', dict(kind='clamp', opts=dict(l=0.25, color='#1f2226'))),
    (0.3, 0.0, 0.1, 'PVC pipe offcuts', dict(kind='pipeBundle', opts=dict(l=0.55, n=6))),
    (-0.35, 0.0, 0.1, 'Carton (lower shelf)', B(0.34, 0.3, 0.14)),
    (-0.4, 0.0, 0.45, 'Carton (middle shelf)', B(0.28, 0.25, 0.12, '#c9a678')),
]):
    on(g, atb, u, v, nm, elev=e, ev='t0465_A, t0469_A', **spec)
add(g, 'Atomizer transformer', kind='genericUnit', opts=dict(w=0.85, d=0.55, h=0.8, m='grey'), x=0.5, y=3.5, src='tour', est=True, ev='robot-arms#2, 10-09 cell frames; t0424_B, t0427_B show a light grey top behind the blue cabinet')

# ============================================================================ 3. the closet wall and the entrance
g = group('entrance', 'By the entrance', 'Balance table, ladder, cartons and coats along CB158', cam=[5.6, 3.0, 6.3], at=[2.9, 0.8, 8.5], fov=50, drift=-10)
# t0169_B (SfM pose) sees the board's north edge ~0.2 m from the closet's corner: board and table sit at y ~6.5, not 7.85
bt = S(X158 + 0.31, 6.55, 1.2, 0.6, 0.74, 'right')
add(g, 'White work table with the analytical balance', kind='deskTable', opts=dict(w=1.2, d=0.6, h=0.74, top='#efe9dc', legs='#f4f4f2'), x=bt.x, y=bt.y, facing='right', label=True, ev='t0505_A, t0529_A')
on(g, bt, 0.35, 0.0, 'Analytical balance with draft shield', kind='analyticalBalance', label=True, ev='t0529_A')
on(g, bt, -0.1, 0.1, 'Network cable and small parts', kind='cableCoil', opts=dict(d=0.18, color='#2563eb', t=0.03), ev='t0173_B')
on(g, bt, -0.4, -0.1, 'Clear bag of parts', kind='bag', opts=dict(w=0.2, d=0.15, h=0.04), ev='t0529_A')
on(g, bt, 0.1, 0.2, 'Black remote / meter', kind='printedPart', opts=dict(w=0.05, d=0.12, h=0.02, color='#1f2226'), ev='t0529_A')
on(g, bt, 0.25, -0.2, 'Orange lanyard', kind='tool', opts=dict(kind='marker', color='#e8772e', l=0.12, look='lanyard'), ev='t0529_A')
add(g, 'Maroon office chair', kind='officeChair', opts=dict(seat='#6e1f2c', back='#6e1f2c'), x=X158 + 0.95, y=6.65, rot=-100, ev='t0505_A, t0529_A')
# t0503_B-t0505_B look at CB158's wall: from the balance table's end toward the entrance, the small "On Dasher" carton
# with the brown paper in front of it, the Bambu carton with the ladder leaning on the wall behind it, then open cartons
# (one with a closed carton tipped into it) up to the foam boards and the empty hook rail (t0509_B-t0519_B). In
# t0497_B-t0501_B the floor in front of the entrance door is clear. The door hinges on this side, at x 3.11 m, and its
# 1.16 m leaf sweeps x 3.11-4.27 m, y 8.41-9.57 m: nothing below stands there. Until 3 December the pile reached 1.35 m
# out from CB158's wall and almost to the entrance wall, inside that sweep.
add(g, 'Aluminium step ladder', kind='ladder', opts=dict(h=1.8, w=0.48), x=X158 + 0.12, y=7.93, facing='right', ev='t0505_B, t0509_A, t0517_A')
for k, (dx, dy, e, w, d, h, op, rot) in enumerate([(0.25, 8.45, 0, 0.5, 0.4, 0.4, True, 86),   # against the wall, the closed one on it
                                                   (0.74, 8.19, 0.45, 0.45, 0.35, 0.3, True, 0),   # on carton 3
                                                   (0.74, 8.19, 0, 0.45, 0.4, 0.45, True, 0),      # its far side ends 1.2 m short of the door's hinge line
                                                   (0.25, 8.44, 0.4, 0.6, 0.4, 0.35, False, 90),
                                                   (0.34, 8.98, 0, 0.4, 0.3, 0.25, True, 90)]):    # in front of the foam boards
    add(g, f'Shipping carton {k + 1}', **B(w, d, h, open=op), x=X158 + dx, y=dy, elev=e, rot=rot, ev='t0497_A, t0501_A, t0503_B, t0505_A')
fx('Whiteboard "Robot Arm Workflow" on CB158, above the balance table', kind='wallBoard', opts=dict(w=1.6, h=1.0), x=X158 + 0.012, y=6.52, elev=1.05, facing='right')
add(g, 'Bambu Lab printer carton ("Make anything at home")', **B(0.48, 0.45, 0.5, open=True, print='#2a2d31'), x=X158 + 0.6, y=7.73, rot=8, ev='t0503_B, t0505_B')
add(g, 'Brown packing paper', kind='bag', opts=dict(w=0.35, d=0.3, h=0.25, color='#8a6a48', opacity=1), x=X158 + 0.54, y=7.32, ev='t0503_B, t0505_B')
add(g, 'Small carton ("On Dasher!")', **B(0.3, 0.22, 0.2), x=X158 + 0.17, y=7.42, rot=-8, ev='t0503_B, t0505_B')
add(g, 'White 5-gallon jug, red label', kind='jug', opts=dict(w=0.26, d=0.26, h=0.48, body='#f4f4f2', cap='#1f2226', label='#c0262d'), x=4.55, y=L - 0.3, ev='t0497_A, t0501_A, t0525_A')
add(g, 'Cardboard tube leaning in the corner', kind='tube', opts=dict(l=1.6, d=0.08, lean=0.15), x=2.72, y=L - 0.2, facing='up', ev='t0049_B, t0521_B')
add(g, 'Cardboard tube leaning in the corner (second)', kind='tube', opts=dict(l=1.45, d=0.07, color='#a87d4e', lean=0.13), x=2.8, y=L - 0.16, facing='up', ev='t0521_B')
add(g, 'Black foam boards leaning on the wall', kind='panel', opts=dict(w=0.5, h=0.6, n=3, lean=0.1), x=2.72, y=L - 0.62, facing='right', ev='t0521_B, t0533_B')
add(g, 'White lab coat', kind='coat', opts=dict(color='#f4f4f2', h=1.0), x=2.78, y=L - 0.12, elev=1.66, facing='up', wall=True, ev='t0013_B, t0533_A')
add(g, 'Black coat', kind='coat', opts=dict(color='#1f2226', h=1.05, w=0.5), x=2.98, y=L - 0.12, elev=1.66, facing='up', wall=True, ev='t0013_B, t0533_A')
add(g, 'Black office chair', kind='officeChair', opts=dict(seat='#24272c', back='#24272c'), x=3.9, y=8.15, rot=160, ev='t0497_A')

# ============================================================================ 4. the L-desk corner: OT-2, CubXL, PCs and the shelves
g = group('desk', 'The L-desk corner', 'OT-2, CubXL + EZstat Pro, the lab PCs, and the open shelves', cam=[3.6, 2.7, 6.6], at=[6.6, 1.1, 8.6], fov=48, drift=10)
runB = S(15.1 * F + 7.85 * F / 2, L - 2.625 * F / 2, 7.85 * F, 2.625 * F, DESK_H, 'up')
runA = S(W - 0.4, 22.25 * F + 9.13 * F / 2, 9.13 * F, 0.8, DESK_H, 'left')
add(g, 'Opentrons OT-2 (blacked out with cardboard)', kind='ot2Blackout', opts=dict(w=0.624, h=0.662, d=0.567), x=17.5 * F, y=L - 0.33, elev=DESK_H, facing='up', src='new', label=True,
    ev="t0001_A, t0013_B, t0537_A: the black cardboard box round the robot, its back flap open, the router on top; envelope from Opentrons' STEP")
add(g, 'White tray beside the OT-2', kind='box', opts=dict(w=0.45, d=0.3, h=0.07, color='#f4f4f2'), x=16.0 * F, y=L - 0.38, elev=DESK_H, facing='up', rot=-8, ev='t0013_A, t0535_B, t0537_A')
add(g, 'Black tube rack on the white tray', kind='printedPart', opts=dict(w=0.12, d=0.08, h=0.04, color='#1f2226'), x=16.0 * F + 0.05, y=L - 0.4, elev=DESK_H + 0.07, facing='up', ev='t0535_B')
add(g, 'Black divider strip on the white tray', kind='printedPart', opts=dict(w=0.4, d=0.04, h=0.015, color='#1f2226'), x=16.0 * F, y=L - 0.48, elev=DESK_H + 0.07, facing='up', rot=-8, ev='t0535_B')
for k, (dx, nm) in enumerate([(0.0, 'Paper slips (teal)'), (0.25, 'Paper slips 2'), (0.5, 'Sticky notes')]):
    add(g, nm, kind='sheet', opts=dict(w=0.12, d=0.08, color='#bfe6e0'), x=15.6 * F + dx, y=L - 0.12 - 0.05 * k, elev=DESK_H, facing='up', ev='t0001_A, t0537_A')
add(g, 'Small white cup', kind='tub', opts=dict(d=0.06, h=0.07, body='#f4f4f2', lid='#f4f4f2'), x=15.3 * F, y=L - 0.2, elev=DESK_H, ev='t0013_A')
add(g, 'Tip-rack box', kind='box', opts=dict(w=0.13, d=0.09, h=0.07, color='#f4f4f2', label='#2563eb'), x=19.0 * F, y=L - 0.62, elev=DESK_H, rot=10, ev='t0017_A')
pcs = S(21.2 * F, L - 0.45, 1.6, 0.6, DESK_H, 'up')
on(g, pcs, 0.0, 0.05, 'Monitor (facing the room)', kind='monitor', opts=dict(w=0.6), src='tour', label=True, ev='t0021_A, t0053_A')
on(g, pcs, 0.55, -0.05, 'Monitor 2', kind='monitor', opts=dict(w=0.55), rot=-25, src='tour', ev='t0021_A')
on(g, pcs, 0.0, 0.25, 'Keyboard', kind='keyboard', ev='t0021_A')
on(g, pcs, 0.3, 0.27, 'Mouse', kind='mouse', ev='t0021_A')
on(g, pcs, -0.55, -0.02, 'PC tower (CAEDM workstation)', kind='pcTower', src='tour', ev='robot-arms#2 photo B, t0053_A')
on(g, pcs, -0.55, -0.02, 'Box on the tower', elev=DESK_H + 0.42, **B(0.22, 0.3, 0.12), ev='robot-arms#2 photo B')
on(g, pcs, 0.15, -0.05, 'PC tower (EZstat Windows 7 PC)', kind='pcTower', src='tour', ev='t0021_A')
add(g, 'CubXL liquid handler (PROVerXL 4030 frame)', glb='cubxl.glb', up='z', x=W - 0.42, y=28.0 * F, elev=DESK_H, facing='left', src='lab', label=True, ev='t0033_A, t0057_B')
add(g, 'EZstat Pro potentiostat', kind='potentiostat', x=W - 0.42 + 0.02, y=28.0 * F - 0.53, elev=DESK_H, facing='left', src='tour', label=True, ev='#133 photos')
add(g, 'CubXL Pi 5', kind='pi', x=W - 0.2, y=28.0 * F + 0.3, elev=DESK_H, facing='left', src='tour', ev='#133')
add(g, 'CubXL deck camera', kind='camera', opts=dict(cone=0.0, fov=100, tilt=-70), x=W - 0.72, y=28.0 * F, elev=DESK_H + 0.62, facing='left', rot=180, src='tour', wall=True, ev='#133')
for u, v, nm, spec in [
    (-1.15, 0.05, 'Carton on run A (by the whiteboard)', B(0.36, 0.3, 0.26, open=True)),
    (-0.85, 0.1, 'Carton on run A, small', B(0.24, 0.2, 0.18)),
    (-0.45, 0.05, 'White acrylic sheet', dict(kind='sheet', opts=dict(w=0.4, d=0.3, color='#eef2f5'))),
    (-0.2, 0.0, 'Pink-and-purple kit box', B(0.3, 0.2, 0.08, '#9b3d8c')),
    (0.05, 0.08, 'Media bottle 1 (GL45, blue cap)', dict(glb='lw_media_bottle_gl45.glb', up='z', src='labware', fit=[0.085, 0.2, 0.085])),
    (0.14, 0.05, 'Media bottle 2 (GL45, blue cap)', dict(glb='lw_media_bottle_gl45.glb', up='z', src='labware', fit=[0.085, 0.2, 0.085])),
    (0.32, 0.05, 'Lab balance (white, with pan)', dict(kind='benchScale', opts=dict(w=0.22, d=0.32, h=0.11, pan=True, color='#f4f4f2'))),
    (-0.62, 0.12, 'Teal box', B(0.12, 0.1, 0.1, '#3fb7c9')),
    (-0.05, 0.25, 'Black-and-red electronics box', dict(kind='caseBox', opts=dict(w=0.16, d=0.08, h=0.05, color='#1f2226', handle=False))),
    (0.22, -0.05, 'White printed frame', dict(kind='printedPart', opts=dict(w=0.1, d=0.08, h=0.08, color='#f4f4f2', kind='rack'))),
    (0.12, 0.32, 'Blue USB drives', dict(kind='printedPart', opts=dict(w=0.06, d=0.02, h=0.01, color='#2563eb'))),
    (0.5, 0.15, 'Orange tip box', B(0.13, 0.09, 0.08, '#e8772e')),
    (0.6, 0.12, 'Blue screwdriver', dict(kind='tool', opts=dict(kind='screwdriver', color='#2563eb', l=0.2))),
    (0.28, 0.3, 'Blue label tape', dict(kind='tool', opts=dict(kind='tape', color='#2563eb'))),
]:
    on(g, runA, u, v, nm, ev='t0033_A, t0057_B', **spec)
add(g, 'Grey bin under run A', kind='bin', opts=dict(w=0.55, d=0.4, h=0.3, m='greyDark'), x=W - 0.4, y=24.0 * F, src='tour', ev='t0029_A')
add(g, 'Open wood shelf unit under run A', kind='woodShelf', opts=dict(w=0.9, d=0.45, h=0.75), x=W - 0.3, y=26.5 * F, facing='left', ev='t0029_A')
for k, (dy, e, nm, spec) in enumerate([(-0.25, 0.06, 'Carton (under run A)', B(0.35, 0.3, 0.2)), (0.2, 0.06, 'Poly bags (under run A)', dict(kind='bag', opts=dict(w=0.35, d=0.3, h=0.12))),
                                       (-0.2, 0.42, 'Bubble-wrap bag', dict(kind='bag', opts=dict(w=0.3, d=0.3, h=0.1, color='#eef2f5'))), (0.2, 0.42, 'Carton of parts', B(0.3, 0.3, 0.16, open=True))]):
    add(g, nm, x=W - 0.32, y=26.5 * F + dy, elev=e, facing='left', ev='t0029_A', **spec)
add(g, 'Black office chair (corner)', kind='officeChair', opts=dict(seat='#24272c', back='#24272c', mesh=True), x=6.25, y=8.65, rot=200, ev='t0021_A')
add(g, 'Black office chair 2 (corner)', kind='officeChair', opts=dict(seat='#24272c', back='#24272c'), x=6.75, y=7.85, rot=250, ev='t0021_A, t0029_A')
add(g, 'Black lab stool with foot ring', kind='labStool', x=6.0, y=8.05, ev='t0025_A')
# the open shelves over run A: two bays, a lower and an upper board (t0037_B, t0057_B, t0060_B, t0062_B, t0485_B). The
# items were listed for three 0.8 m bays; bay 1's now spread over the 1.11 m first bay, bays 2 and 3's over the 0.89 m second
SHX = W - 0.18          # shelf front-to-back centre
lo, up = SH_LO + 0.025, SH_LO + SH_H / 2 + 0.025
y0 = SH_Y0 + 0.04       # bay 1 starts by the whiteboard
_bay = lambda dy: dy * 1.07 / 0.8 if dy < 0.8 else 1.11 + (dy - 0.8) * 0.8 / 1.6
shelf = [
    # bay 1 (y0 .. y0+0.8)
    (0.05, up, 'Mason jar', bottle(0.08, 0.13, body='#e7dcc8', cap='#c9a54a', kind='jar', opacity=0.7)),
    (0.2, up, 'Zip bag of tools', dict(kind='bag', opts=dict(w=0.25, d=0.2, h=0.08, color='#7d8aa0'))),
    (0.38, up, 'Aerosol can', dict(kind='can', opts=dict(d=0.065, h=0.2, body='#e6e2da', cap='#3f444b'))),
    (0.48, up, 'Wash bottle, green cap', bottle(0.07, 0.2, cap='#2f7d4a', kind='wash')),
    (0.6, up, 'Tub, blue lid', dict(kind='tub', opts=dict(d=0.13, h=0.11, body='#f4f4f2', lid='#2563eb'))),
    (0.05, lo, 'Pipe fittings', dict(kind='printedPart', opts=dict(w=0.12, d=0.1, h=0.06, color='#b9bec3'))),
    (0.18, lo, 'Metal parts', dict(kind='printedPart', opts=dict(w=0.1, d=0.08, h=0.05, color='#9aa1a9'))),
    (0.36, lo, 'Wash bottle, red cap', bottle(0.07, 0.19, cap='#c0262d', kind='wash')),
    (0.45, lo, 'Pink bag', dict(kind='bag', opts=dict(w=0.12, d=0.1, h=0.1, color='#d98bb5'))),
    (0.55, lo, 'Tall HDPE bottle', bottle(0.085, 0.26)),
    (0.64, lo, 'White bottle, blue label', bottle(0.06, 0.16, label='#2563eb')),
    (0.72, lo, 'Yellow-capped vial', bottle(0.03, 0.06, cap='#f2c230')),
    # bay 2
    (0.9, up, 'Black filament bag', dict(kind='bag', opts=dict(w=0.25, d=0.2, h=0.1, color='#1f2226', opacity=1))),
    (1.07, up, 'Black printed rack', dict(kind='printedPart', opts=dict(w=0.14, d=0.14, h=0.12, color='#17191c', kind='rack'))),
    (1.22, up, 'Black printed rack 2', dict(kind='printedPart', opts=dict(w=0.14, d=0.14, h=0.12, color='#17191c', kind='rack'))),
    (1.33, up, 'White box', B(0.08, 0.06, 0.08, '#f4f4f2')),
    (1.48, up, 'Carton ("this side up")', B(0.2, 0.16, 0.24)),
    (0.88, lo, 'Chemical box, red label', B(0.12, 0.1, 0.06, '#f4f4f2', label='#c0262d')),
    (0.98, lo, 'Amber glass bottle', bottle(0.06, 0.13, body='#6b3a12', cap='#1f2226', kind='amber')),
    (1.1, lo, 'Chemical bottle, red cap', bottle(0.1, 0.2, cap='#c0262d', label='#c0262d')),
    (1.2, lo, 'Carton, orange label', B(0.24, 0.2, 0.11, label='#e8772e')),
    (1.33, lo, 'Wire coil', dict(kind='tub', opts=dict(d=0.08, h=0.08, body='#9aa1a9', lid='#9aa1a9'))),
    (1.42, lo, 'White tray', dict(kind='tub', opts=dict(d=0.12, h=0.04, body='#f4f4f2', lid='#f4f4f2'))),
    (1.52, lo, 'Gallon jug (translucent)', dict(kind='jug', opts=dict(w=0.15, d=0.15, h=0.27))),
    # bay 3
    (1.75, up, 'Yellow powder pouch', dict(kind='bag', opts=dict(w=0.12, d=0.06, h=0.2, color='#e9c46a', opacity=1))),
    (1.88, up, 'Yellow powder pouch 2', dict(kind='bag', opts=dict(w=0.12, d=0.06, h=0.2, color='#e9c46a', opacity=1))),
    (1.8, lo, 'Small parts', dict(kind='printedPart', opts=dict(w=0.08, d=0.06, h=0.04, color='#9aa1a9'))),
]
for dy, e, nm, spec in shelf:
    add(g, nm, x=SHX, y=y0 + _bay(dy), elev=e, facing='left', ev='t0037_B, t0057_B, t0062_B', **spec)

# ============================================================================ 5. the benches in front of the whiteboard
g = group('board', 'In front of the whiteboard', 'Two black-top benches on open wood shelves, and what is on and under them', cam=[4.4, 2.5, 4.4], at=[7.2, 0.8, 5.6], fov=46, drift=-8)
BD = 0.61      # depth: 24 in, not 30: from the walk frames posed by three models (B/2, B/0, J), the benches' fronts and
               # what is on them sit 0.2-0.3 m farther from the camera than a 0.76 m bench put them (t0078_B, t0124_B, t0141_A)
b1 = S(W - BD / 2, 5.12, 1.15, BD, 0.91, 'left')
b2 = S(W - BD / 2, 6.27, 1.15, BD, 0.91, 'left')
add(g, 'Black-top bench on wood open shelves (1)', kind='shelfBench', opts=dict(w=1.15, d=BD, h=0.91), x=b1.x, y=b1.y, facing='left', label=True, ev='t0141_A, t0153_A')
add(g, 'Black-top bench on wood open shelves (2)', kind='shelfBench', opts=dict(w=1.15, d=BD, h=0.91), x=b2.x, y=b2.y, facing='left', ev='t0141_A, t0201_A')
for surf, u, v, nm, spec in [
    (b1, 0.4, -0.05, 'Open carton', B(0.38, 0.3, 0.26, open=True)),
    (b1, 0.05, -0.1, 'Open carton 2', B(0.34, 0.28, 0.22, open=True)),
    (b1, -0.3, 0.1, 'Zip bags of parts', dict(kind='bag', opts=dict(w=0.25, d=0.2, h=0.05))),
    (b1, -0.25, 0.25, 'Orange case', dict(kind='caseBox', opts=dict(w=0.16, d=0.06, h=0.04, color='#e8772e', handle=False))),
    (b1, -0.05, 0.25, 'White tag card', dict(kind='sheet', opts=dict(w=0.12, d=0.08))),
    (b1, -0.45, -0.15, 'Carton with label', B(0.26, 0.22, 0.2, label='#f4f4f2')),
    (b2, -0.35, -0.05, 'Open carton 3', B(0.36, 0.3, 0.24, open=True)),
    (b2, -0.1, 0.1, 'White printed stand', dict(kind='printedPart', opts=dict(w=0.26, d=0.18, h=0.14, color='#f4f4f2', kind='stand'))),
    (b2, 0.05, 0.25, 'Blue printed disc', dict(kind='printedPart', opts=dict(w=0.12, h=0.03, color='#2f6fe0', kind='disc'))),
    (b2, 0.02, 0.22, 'Blue printed gripper', dict(kind='printedPart', opts=dict(w=0.12, d=0.08, h=0.07, color='#2f6fe0', kind='gripper'))),
    (b2, -0.18, 0.28, 'Blue printed bracket', dict(kind='printedPart', opts=dict(w=0.05, d=0.05, h=0.08, color='#2f6fe0'))),
    (b1, 0.25, 0.22, 'Open carton (FRAGILE)', B(0.3, 0.24, 0.2, open=True, label='#c0262d')),   # open, tubes inside: t0076_B, t0141_A
    (b1, -0.1, 0.2, 'Carton with hazard label', B(0.24, 0.2, 0.22, open=True, label='#f4f4f2')),
    (b1, 0.45, 0.22, 'Amazon paper mailer', dict(kind='bag', opts=dict(w=0.3, d=0.22, h=0.06, color='#b68a58', opacity=1))),
]:
    on(g, surf, u, v * BD / 0.76, nm, ev='t0077_A, t0081_A, t0117_A, t0141_A', **spec)
for surf, u, e, nm, spec in [
    (b1, -0.35, 0.45, 'Yellow padded envelope', dict(kind='bag', opts=dict(w=0.25, d=0.18, h=0.03, color='#e9c46a', opacity=1))),
    (b1, -0.05, 0.45, 'Poly bags', dict(kind='bag', opts=dict(w=0.3, d=0.25, h=0.1))),
    (b1, 0.3, 0.45, 'White funnel (large)', dict(kind='funnel', opts=dict(d=0.25, h=0.28))),
    (b1, -0.3, 0.1, 'Bubble-wrap bags', dict(kind='bag', opts=dict(w=0.3, d=0.3, h=0.12, color='#eef2f5'))),
    (b1, 0.1, 0.1, 'Flat carton', B(0.32, 0.25, 0.08, '#c9a678')),
    (b1, 0.4, 0.1, 'Poly-bagged tubes', dict(kind='bag', opts=dict(w=0.2, d=0.25, h=0.15))),
    (b2, -0.35, 0.45, 'Yellow padded envelope 2', dict(kind='bag', opts=dict(w=0.25, d=0.18, h=0.03, color='#e9c46a', opacity=1))),
    (b2, 0.0, 0.45, 'Zip bags', dict(kind='bag', opts=dict(w=0.3, d=0.25, h=0.08))),
    (b2, 0.35, 0.45, 'Carton (middle shelf)', B(0.28, 0.25, 0.12)),
    (b2, -0.3, 0.1, 'White tote', dict(kind='tote', opts=dict(w=0.35, d=0.3, h=0.2, color='#f4f4f2', lid=False))),
    (b2, 0.15, 0.1, 'Bags of parts', dict(kind='bag', opts=dict(w=0.3, d=0.3, h=0.12))),
    (b1, -0.1, 0.45, 'Clear acrylic box with a printed part', dict(kind='box', opts=dict(w=0.16, d=0.16, h=0.2, color='#dfe6ee'))),
    (b1, -0.45, 0.45, 'Black rubber mat with a white plate', dict(kind='sheet', opts=dict(w=0.3, d=0.25, color='#1f2226', n=2))),
    (b1, 0.12, 0.45, 'Clear printed lattice parts', dict(kind='printedPart', opts=dict(w=0.12, d=0.06, h=0.1, color='#e6e8f0', kind='rack'))),
    (b1, 0.2, 0.45, 'Carton tray of capped vials', dict(kind='rackVials', opts=dict(n=5, pitch=0.03, cap='#3f444b'))),
    (b2, -0.42, 0.45, 'Stack of white boxes', B(0.2, 0.15, 0.18, '#f4f4f2')),
    (b2, -0.18, 0.45, 'Blue Pololu box', B(0.22, 0.15, 0.12, '#1f4fa8')),
    (b2, 0.12, 0.45, 'Carton with an orange label (electronics)', B(0.3, 0.24, 0.14, open=True, label='#e8772e')),
    (b2, -0.3, 0.1, 'White plastic tray with a funnel', dict(kind='tote', opts=dict(w=0.4, d=0.3, h=0.08, color='#f4f4f2', lid=False))),
]:
    on(g, surf, u, 0.0, nm, elev=e, ev='t0089_A, t0105_A, t0145_A', **spec)
on(g, b2, 0.42, 0.05, 'Bambu Lab A1 mini (on the whiteboard bench)', glb='a1mini.glb', up='z', rot=0, src='lab', label=True,
   ev='t0033_B, t0079_B: white base with its screen, the Z column, a blue spool, the A1 mini toolhead; at the bench\'s far end, y 6.45-6.85 by rays from the SfM-posed t0080_B')
add(g, 'Big grey trash can with black liner', kind='trashCan', opts=dict(d=0.56, h=0.8, color='#5f6369', dolly=True), x=W - 0.5, y=3.64, ev='t0157_A, t0161_A; rim measured in t0209_B (posed)')
add(g, 'Yellow Class D extinguisher', kind='extinguisher', x=W - 0.15, y=4.0, facing='left', src='tour', label=True, ev='t0157_A, gripper cam 11-05; right of the big can in t0489_B')

# ============================================================================ 6. the island
g = group('island', 'The island', 'Two black-top benches either side of a raised wood shelf, mid-room', cam=[7.0, 2.6, 8.7], at=[4.6, 0.9, 6.2], fov=50, drift=-8)
# the island runs north-south (along y), a raised wood shelf down its middle and a black-top bench on each side: t0485_B
# looks across it from the west (the run A shelves and the page-right whiteboard behind it), t0169_B and t0189_B along it
# from its south-east (the H2D, the PiPER cell and the enclosure ahead). The SPARC box is at the shelf's north end in both.
# Placed from posed frames (2 Dec): in t0169_B (pose from the phone-B SfM model, sfm_align.py, which fits the door
# 154-2 landmarks to 3 px) the raised shelf's south end is at about (5.34, 6.23) and the SPARC box near its north end at
# about (5.07, 4.08), so the shelf runs north-south at x ~5.2; the walkers pass along its east side at x 6.3-6.7
# (t0193-t0225). t0489_B's single-frame pose reads its north end further south, but that pose is the least reliable
# (27 px against the SfM model). It was at x 4.6, y 6.45 before.
# The black-top bench with the vise is a separate table east of the island, with floor between them, not a second
# bench against the shelf: rays from t0169_B, t0189_B and t0191_B (all three posed by the joint SfM model) put its west
# edge at x 5.93-6.00, its wood-trimmed east edge at x 6.45-6.55, its vise end at y 4.68-4.75 and its south end near
# y 6.05, while the raised shelf's east edge lands at x 5.30-5.39 (1.03 m high). The orange pouch on it lands at
# (6.08, 5.52) in both t0169_B and t0189_B, the label printer at (6.27, 5.05) in both t0189_B and t0191_B. In the gap
# a black chair stands at (5.64, 5.96) (t0169_B, t0189_B) and the blue two-drawer cabinet north of it.
isl = S(5.2, 4.95, 2.6, 1.52, 0.9, 'right')     # width along y; front = east
add(g, 'Island: a raised wood shelf and a black-top bench', kind='islandBench', opts=dict(w=2.6, dB=0.6, dW=0.32, sides=[-1]), x=isl.x, y=isl.y, facing='right', label=True, est=True, ev='t0169_B, t0189_B, t0485_B')
east = S(6.25, 5.37, 1.4, 0.6, 0.9, 'right')    # u: north along the bench, v: east
add(g, 'Black-top bench with the vise (east of the island)', kind='islandBench', opts=dict(w=1.4, dB=0.6, sides=[0], shelf=False), x=east.x, y=east.y, facing='right', ev='t0169_B, t0189_B, t0191_B')
west = S(*isl.at(0, -0.46), 2.6, 0.6, 0.9, 'right')
mid = S(*isl.at(0, 0), 2.6, 0.32, 1.03, 'right')
for surf, u, v, nm, spec in [
    (east, 0.6, 0.12, 'Bench vise (orange handle)', dict(kind='printedPart', opts=dict(w=0.22, d=0.14, h=0.16, color='#6b7076'))),
    (east, 0.32, 0.02, 'Label printer (white)', dict(kind='printedPart', opts=dict(w=0.18, d=0.08, h=0.05, color='#f4f4f2'))),
    (east, 0.42, 0.2, 'Scissors', dict(kind='tool', opts=dict(kind='scissors', color='#e8772e', l=0.18))),
    (east, 0.17, -0.1, 'Blue printed fixture', dict(kind='printedPart', opts=dict(w=0.12, d=0.08, h=0.1, color='#2f6fe0', kind='gripper'))),
    (east, 0.03, -0.2, 'Blue printed part', dict(kind='printedPart', opts=dict(w=0.08, d=0.06, h=0.04, color='#2f6fe0'))),
    (east, 0.25, -0.2, 'Foil bags', dict(kind='bag', opts=dict(w=0.2, d=0.15, h=0.03, color='#c5cad0', opacity=1))),
    (east, -0.15, -0.17, 'Orange pouch', dict(kind='bag', opts=dict(w=0.1, d=0.07, h=0.02, color='#e8772e', opacity=1))),
    (east, -0.3, 0.1, 'Black parts box', B(0.12, 0.08, 0.04, '#1f2226')),
    (west, 0.9, 0.05, 'Blue plastic case', dict(kind='caseBox', opts=dict(w=0.32, d=0.24, h=0.11, color='#2f6fbf'))),
    (west, 0.45, -0.1, 'Blue printed spiral', dict(kind='printedPart', opts=dict(w=0.1, h=0.04, color='#2f6fe0', kind='disc'))),
    (west, 0.1, 0.1, 'Sheet-metal tray of rods', dict(kind='box', opts=dict(w=0.2, d=0.16, h=0.12, color='#b9bec3', open=True))),
    (west, -0.35, -0.1, 'Handheld meter (white, blue)', dict(kind='printedPart', opts=dict(w=0.18, d=0.08, h=0.05, color='#f4f4f2'))),
    (west, -0.8, 0.1, 'Red tag', dict(kind='sheet', opts=dict(w=0.06, d=0.04, color='#c0262d'))),
    (west, -1.0, -0.12, 'Foil bags (west)', dict(kind='bag', opts=dict(w=0.18, d=0.14, h=0.03, color='#c5cad0', opacity=1))),
    (mid, 1.05, 0.0, 'SPARC nitrogen regulator box', dict(kind='regulatorBox')),
    (mid, 1.25, 0.0, 'Blue Ethernet cable coil', dict(kind='cableCoil', opts=dict(d=0.3, color='#2563eb'))),
    (mid, 0.55, 0.0, 'Parts tray (clear)', dict(kind='box', opts=dict(w=0.28, d=0.2, h=0.04, color='#dfe6ee', open=True))),
    (mid, 0.15, 0.0, 'Papers', dict(kind='sheet', opts=dict(w=0.28, d=0.36, n=3))),
    (mid, -0.25, 0.0, 'Papers 2', dict(kind='sheet', opts=dict(w=0.26, d=0.33, n=2, color='#f4efe1'))),
    (mid, -0.65, 0.0, 'Manila folder', dict(kind='sheet', opts=dict(w=0.3, d=0.23, color='#e9d9a6'))),
]:
    on(g, surf, u, v, nm, ev='t0169_B, t0189_B, t0485_B', **spec)
for u, e, nm, spec in [(0.8, 0.07, 'Carton under the raised shelf', B(0.4, 0.28, 0.3)), (0.0, 0.07, 'Carton under the raised shelf 2', B(0.36, 0.28, 0.28)),
                       (0.92, 0.52, 'Box of supplies', B(0.3, 0.26, 0.2, '#f4f4f2')), (0.5, 0.52, 'Poly bags (under the shelf)', dict(kind='bag', opts=dict(w=0.3, d=0.25, h=0.12)))]:
    on(g, mid, u, 0.0, nm, elev=e, ev='t0169_B, t0485_B', **spec)
# the cabinet's top lands 0.86-0.93 m high if it stands in the gap (rays from t0169_B and t0189_B), and the bench hides its
# lower half from both; t0477_B looks down at its drawer front with the bench behind it
add(g, 'Blue two-drawer cabinet with a black glove bag', kind='fileCabinet', opts=dict(w=0.38, d=0.45, h=0.86), x=5.62, y=4.88, facing='down', ev='t0169_B, t0189_B, t0477_B')
add(g, 'Black glove bag on the blue cabinet', kind='bag', opts=dict(w=0.22, d=0.16, h=0.07, color='#1f2226', opacity=1), x=5.62, y=4.88, elev=0.86, ev='t0169_B, t0477_B')
add(g, 'Carton of blue printed parts (floor)', **B(0.35, 0.3, 0.2, open=True), x=5.68, y=4.36, rot=-15, ev='t0477_B')
# below the vise: its drawers face east under the bench's north end (t0189_B; t0181_B from close by)
add(g, 'Black drawer cabinet under the vise end', kind='fileCabinet', opts=dict(w=0.45, d=0.5, h=0.78, color='#2a2d31', n=4), x=6.25, y=4.95, facing='right', ev='t0181_B, t0189_B')
add(g, 'Black mesh office chair (between the island and the bench)', kind='officeChair', opts=dict(mesh=True), x=5.62, y=6.06, rot=200, ev='t0169_B, t0189_B')
add(g, 'Black lab stool with foot ring (bench, south end)', kind='labStool', opts=dict(back='pad'), x=6.3, y=6.3, ev='t0181_B')
for nm, (u, v), kind, opts, r in [
    ('Black lab stool with foot ring (island, west)', (-0.2, -1.0), 'labStool', dict(back='pad'), 0),
    ('Grey office chair (island, west)', (0.7, -1.05), 'officeChair', dict(seat='#5b6168', back='#5b6168', arms=False), -90),
]:
    x_, y_ = isl.at(u, v)
    add(g, nm, kind=kind, opts=opts, x=x_, y=y_, rot=r, ev='t0169_B, t0181_B, t0473_A, t0485_B')
bx_, by_ = isl.at(-1.45, 0.75)
add(g, 'Black backpack with a jacket (floor)', kind='backpack', x=bx_, y=by_, rot=70, ev='t0181_B')
sx_, sy_ = isl.at(-0.2, -1.6)
add(g, 'White side table', kind='sideTable', opts=dict(w=0.55, d=0.55, h=0.45), x=sx_, y=sy_, ev='t0473_A')
add(g, 'Yellow-and-black cable ramp', kind='cableRamp', opts=dict(l=0.9), x=3.4, y=5.0, rot=75, ev='t0169_B, t0409_A')

# ============================================================================ 7. the sink counter and door 154-2
g = group('sink', 'The sink counter', 'Tools on the counter; bins and a chair by door 154-2', cam=[4.6, 2.6, 3.9], at=[7.2, 0.9, 1.5], fov=46, drift=-8)
snk = S(W - 0.38, 1.615, 2.99, 0.76, 0.91, 'left')
for u, v, nm, spec in [
    (-0.75, 0.0, 'Black touchscreen on a stand', dict(kind='laptop', opts=dict(w=0.22, d=0.15, color='#1f2226'))),
    (-0.5, 0.15, 'Red-and-white sticker sheet', dict(kind='sheet', opts=dict(w=0.2, d=0.15, color='#c0262d'))),
    (-0.68, 0.22, 'Kimtech wipes box', B(0.12, 0.22, 0.1, '#f4f4f2', label='#2f9e7a', look='tissue')),
    (-0.45, -0.18, 'Phone on the counter', dict(kind='printedPart', opts=dict(w=0.08, d=0.16, h=0.01, color='#111111'))),
    (0.25, -0.15, 'Batteries (green)', dict(kind='tool', opts=dict(kind='marker', color='#2f9e4a', l=0.06))),
    (0.7, 0.2, 'Rag by the faucet', dict(kind='bag', opts=dict(w=0.15, d=0.12, h=0.03, color='#f4f4f2', opacity=1))),
    (-0.05, 0.3, 'Blue printed stand', dict(kind='printedPart', opts=dict(w=0.08, d=0.08, h=0.08, color='#2f6fe0', kind='stand'))),
    (-0.35, -0.05, 'White cable coil', dict(kind='cableCoil', opts=dict(d=0.2, color='#f4f4f2', t=0.02))),
    (-0.2, 0.2, 'Blue tape dispenser', dict(kind='printedPart', opts=dict(w=0.12, d=0.06, h=0.08, color='#2563eb', look='device'))),
    (-0.1, -0.1, 'Green tape roll', dict(kind='tool', opts=dict(kind='tape', color='#2f7d4a'))),
    (0.05, 0.1, 'Orange-handled cutters', dict(kind='tool', opts=dict(kind='pliers', color='#e8772e', l=0.2))),
    (0.15, 0.0, 'Orange-handled cutters 2', dict(kind='tool', opts=dict(kind='pliers', color='#e8772e', l=0.18))),
    (0.0, -0.18, 'Snack packet', dict(kind='bag', opts=dict(w=0.15, d=0.1, h=0.12, color='#f4f4f2', opacity=1))),
    (0.35, 0.2, 'Green-handled screwdriver', dict(kind='tool', opts=dict(kind='screwdriver', color='#2f7d4a', l=0.22))),
    (0.45, 0.1, 'Green-handled screwdriver 2', dict(kind='tool', opts=dict(kind='screwdriver', color='#2f7d4a', l=0.2))),
    (-0.6, -0.2, 'Black pen tray', dict(kind='printedPart', opts=dict(w=0.12, d=0.06, h=0.03, color='#1f2226'))),
    (0.6, -0.1, 'Clear bag of parts', dict(kind='bag', opts=dict(w=0.15, d=0.12, h=0.04))),
]:
    on(g, snk, u, v, nm, ev='t0237_A', **spec)
add(g, 'Black mesh drafting chair by door 154-2', kind='labStool', opts=dict(back=True, h=0.72), x=6.59, y=0.62, rot=200, ev='t0209_A, t0213_B; floor point measured in t0209_B')
add(g, 'Grey square bin by door 154-2', kind='trashCan', opts=dict(d=0.3, h=0.45, color='#8a929b', square=True, bag=None), x=5.68, y=0.33, ev='t0213_A, t0229_B; measured in t0209_B (x 5.54-5.79)')
add(g, 'Grey square bin by door 154-2 (second)', kind='trashCan', opts=dict(d=0.3, h=0.42, color='#a3a9b0', square=True, bag=None), x=5.4, y=0.24, ev='t0229_B, t0233_B')


# ============================================================================ write
# one walk frame per area, shown as an inset while that area fills (copies in populate/photos/, 560 x 315)
PHOTOS = {'enclosure': ('t0317_B', '1:45'), 'piper': ('t0415_B', '2:18'), 'entrance': ('t0503_B', '2:47'), 'desk': ('t0021_B', '0:07'),
          'board': ('t0201_B', '1:07'), 'island': ('t0173_B', '0:57'), 'sink': ('t0237_B', '1:19')}


# short names for the floor plan's labels
SHORT = {
    'AMAZEMET rePowder ultrasonic atomizer': 'rePowder atomizer', 'Argon cylinder 1 (5N), brass regulator': 'Gas cylinders',
    'Nilfisk CFM 118EXP ATEX vacuum': 'ATEX vacuum', 'Heat exchanger (black AMAZEMET cabinet)': 'Heat exchanger',
    'AirGradient ONE air monitor (on the heat exchanger)': 'AirGradient', 'Consumables desk (sit-stand, light wood top)': 'Consumables desk',
    'Powder storage cabinet (steel)': 'Powder cabinet', 'Prep table (white top)': 'Prep table + doser',
    'A&D HR-100A balance with breeze break': 'HR-100A balance', 'Powder doser (auger, servos and mounting plate)': 'Powder doser',
    'PVC-and-canvas arm cell (50 in)': 'PiPER cell', 'AgileX PiPER arm': 'PiPER arm', 'Bambu Lab A1 mini "Thumbelina"': 'A1 mini',
    'Bambu Lab H2D "Théoden"': 'H2D', 'Black-top bench on wood open shelves (AprilTag bench)': 'AprilTag bench',
    'White work table with the analytical balance': 'Balance table', 'Analytical balance with draft shield': 'Analytical balance',
    'Opentrons OT-2 (blacked out with cardboard)': 'OT-2', 'Monitor (facing the room)': 'Lab PCs',
    'CubXL liquid handler (PROVerXL 4030 frame)': 'CubXL', 'EZstat Pro potentiostat': 'EZstat Pro',
    'Black-top bench on wood open shelves (1)': 'Whiteboard benches', 'Bambu Lab A1 mini (on the whiteboard bench)': 'A1 mini (2nd)',
    'Yellow Class D extinguisher': 'Class D extinguisher', 'Island: a raised wood shelf and a black-top bench': 'Island',
    'Atomizer enclosure, 17 × 10.3 ft, at least 10.5 ft tall': 'Atomizer enclosure',
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for it in ITEMS:
        if it['name'] in SHORT:
            it['short'] = SHORT[it['name']]
    for gr in GROUPS:
        if gr['id'] in PHOTOS:
            gr['photo'] = dict(frame=PHOTOS[gr['id']][0], t=PHOTOS[gr['id']][1])
    meta = dict(title='BYU Vertical Cloud Lab · CB154', subtitle='Every freestanding object from the 30 November walk, as its own 3-D asset',
                introA='The empty lab', introB='CB154 · walls, doors and built-ins only')
    out = dict(meta=meta, groups=GROUPS, fixtures=FIXTURES, items=ITEMS)
    json.dump(out, open(os.path.join(here, 'inventory.json'), 'w'), indent=1)
    with open(os.path.join(here, 'inventory.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['id', 'name', 'group', 'x_m', 'y_m', 'elev_m', 'asset', 'source', 'estimated', 'evidence'])
        for it in FIXTURES + ITEMS:
            wr.writerow([it['id'], it['name'], it['group'], it['x'], it['y'], it['elev'], it.get('glb', it.get('kind', '')).replace('../populate/assets/', ''),
                         it['source']['label'], 'yes' if it['est'] else '', it['ev']])
    n_cad = sum(1 for it in ITEMS if it['source']['cad'])
    print(f'{len(ITEMS)} objects in {len(GROUPS)} groups ({n_cad} from existing CAD), {len(FIXTURES)} fixtures')


if __name__ == '__main__':
    main()
