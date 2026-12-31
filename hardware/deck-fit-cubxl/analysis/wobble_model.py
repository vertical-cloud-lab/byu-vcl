#!/usr/bin/env python3
"""Why the CubXL tip rack and 9-vial holder still wobble, and what each fix buys (issue #354).

Both parts are Cubware's originals (Ursa-Laboratories/Cubware @ 0d9e2db, fetched and checked by
sha256), clipped to the deck with the 2026-11-23 keys: the 3-dot key (10.4 mm pill, v2_1 latch)
with the T or V triangle nub. This script

  1. reads the parts' footprints, key pockets and heights from Cubware's files, and the deck's
     slot grid from PandaDeck.step;
  2. works out the latch's free play, stiffness and pop-out force from the barb's geometry and the
     arm stiffness from the capper v2 FEA (7.4 N/mm per arm), for the 9.0 mm deck Ben gives and
     as drawn (10.0 mm);
  3. pushes each part sideways at its top (the tip rack's top plate, 66 mm; a 20 mL vial's cap in
     the holder, 79 mm) with rocking.py, for today's keys and for each fix, across the key line
     (roll) and along it (pitch);
  4. writes wobble_model_output.txt and ../img/wobble_model.png.

    python analysis/wobble_model.py [cache_dir]

Needs numpy, scipy, matplotlib, trimesh and cadquery (for the STEP files).
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import pathlib
import re
import sys
import tempfile
import urllib.parse
import urllib.request
import warnings
from dataclasses import replace

import numpy as np

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rocking import Body, Key, solve_path  # noqa: E402

CUBWARE = "0d9e2db638fa7eec6f5097e1e85c195a9205a3a8"     # the commit the 11-23 keys were sized against
FILES = {"TipRack.stl": ("cubxl_plus/labware/tip_rack_holder/TipRack.stl", "4a7e64a91d1cf57d"),
         "9VialHolder.step": ("cubxl_plus/labware/vial_holder/9VialHolder.step", "cbc3cc531f3efd05"),
         "PandaDeck.step": ("cubxl_plus/deck/polycarbonate_deck/PandaDeck.step", "aeb1e651316e381f")}

# ---- the deck, as Ben gives it --------------------------------------------------------------------
DECK_T = 9.0          # Ben's "the 9 mm deck" (PR #348, 2026-11-19), not yet a caliper reading; Cubware's STEP: 10.0
SLOT_W = 10.5         # the 9.8 mm keys measured 0.7 mm narrower than the slots (Ben, 2026-11-20)
SLOT_L = (25.0, 25.5) # Cubware's 25.0; 25.5 if the slots are as oversize in length as in width (not measured)

# ---- keys ---------------------------------------------------------------------------------------
PILL_W, PILL_L, PILL_H = 10.4, 24.8, 5.7   # 3-dot key: full width down to 5.7 mm, then a 45-degree flare to 9.8 at 6.0
K_ARM_V21 = 7.4       # N/mm per latch arm at the barb (capper v2 FEA, arm 1.3 mm thick)
VIAL_N = 0.023 * 9.81 # a capped, empty 20 mL glass vial: about 23 g (an estimate)
VIAL_ZCG = 45.0       # its center of mass, mm above the deck: it stands on the holder's 18 mm seat, 61 mm tall


def latch(deck_t, slot_w, x0, barb_top, ramp_deg, u, k_arm, mu=0.0):
    """Free play (mm, negative = preload), vertical stiffness (N/mm per key, two arms), the pull at
    which the barbs let go (N per key) and the thickest deck the barbs still catch, for a 30-degree
    style ramp barb: protrusion 0 at (x0, barb_top), growing outward at ramp_deg from vertical going
    down, to x0 + u. Key frame: z = 0 is the key's top face (the deck top when seated)."""
    ta = math.tan(math.radians(ramp_deg))
    edge = slot_w / 2
    z_cross = barb_top - (edge - x0) / ta          # where the ramp passes the slot's edge
    z_tip = barb_top - u / ta
    play = -z_cross - deck_t                         # lift before the ramp meets the deck's bottom edge
    k_v = 2 * k_arm * ta * ta
    f_h = k_arm * (x0 + u - edge)                    # arm force with the deck edge at the barb's tip
    f_pop = 2 * f_h * (ta + mu) / (1 - mu * ta)
    return dict(play=play, k_v=k_v, f_pop=f_pop, catches_to=-z_tip, z_cross=z_cross,
                preload=max(0.0, -play) * k_v)


# The 3-dot key's ramp as built (capper v2 build.py at ba2cc23): it starts at min(barb_top, arm_top)
# = -8.9 and ends at the tip, barb_top - u / tan(30 deg) = -10.322, so it runs at 30.9 degrees from
# vertical, not 30 (sectioning the 11-23 STL agrees; found by an independent review, 2026-12-16).
_Z0, _ZTIP = -8.9, -8.85 - 0.85 / math.tan(math.radians(30.0))
LATCH_NOW = dict(x0=4.9, barb_top=_Z0, ramp_deg=math.degrees(math.atan(0.85 / (_Z0 - _ZTIP))), u=0.85,
                 k_arm=K_ARM_V21)                                                       # v2_1 / 3-dot key
# v3 (cad/build_v3.py): arms 1.4 mm thick and taller, their outer face 0.21 mm further out, the ramp
# 0.40 mm higher and at 35 degrees, so it meets the 10.5 mm slot's edge 8.65 mm down, inside a 9.0 mm
# deck. Arm and side-spring stiffness from fea/run_fea_v3.py (fea/fea_v3_results.json).
sys.path.insert(0, str(HERE.parent / "cad"))
from build_v3 import P as V3  # noqa: E402
FEA = json.loads((HERE.parent / "fea" / "fea_v3_results.json").read_text())
LATCH_V3 = dict(x0=V3["arm_out"], barb_top=V3["barb_top"], ramp_deg=V3["ramp_deg"], u=V3["barb_u"],
                k_arm=FEA["arm"]["k_N_per_mm"])
SPRING_V3 = dict(spring_h=V3["bump_h"], k_spring=FEA["spring"]["k_N_per_mm"], spring_z=sum(V3["bump_z"]) / 2)



def seat_release(L, lead_deg, mu, spring_N=0.0):
    """Peak push to seat one key and peak pull to release it (N).
    Seat: the barbs' lead-in at the slot's top edge; with a side spring, also its bump's lead-in
    (34 degrees, cad/build_v3.py), which meets the edge while the barb tips already rub the walls,
    plus the spring's friction on the pill's other face. Release: the barbs' ramps on the deck's
    bottom edge, plus the spring's friction on both faces (the bump stays in the slot meanwhile)."""
    tl = math.tan(math.radians(lead_deg))
    d_tip = L["x0"] + L["u"] - SLOT_W / 2
    f_lead = 2 * L["k_arm"] * d_tip * (tl + mu) / (1 - mu * tl)
    f_pop = latch(DECK_T, SLOT_W, mu=mu, **L)["f_pop"]
    if not spring_N:
        return f_lead, f_pop
    tb = (V3["bump_h"] + 0.02) / V3["bump_lead"]
    f_bump = spring_N * (tb + mu) / (1 - mu * tb) + mu * spring_N + 2 * mu * L["k_arm"] * d_tip
    return max(f_lead, f_bump), f_pop + 2 * mu * spring_N


out = io.StringIO()


def say(*a):
    print(*a)
    print(*a, file=out)


def fetch(cache: pathlib.Path):
    cache.mkdir(parents=True, exist_ok=True)
    paths = {}
    for name, (path, sha) in FILES.items():
        f = cache / name
        if not f.exists():
            url = f"https://raw.githubusercontent.com/Ursa-Laboratories/Cubware/{CUBWARE}/" + urllib.parse.quote(path)
            urllib.request.urlretrieve(url, f)
        got = hashlib.sha256(f.read_bytes()).hexdigest()
        if not got.startswith(sha):
            sys.exit(f"{name}: sha256 {got[:16]} is not the pinned {sha}")
        paths[name] = f
    return paths


def deck_grid(path):
    """Slot columns (x) and rows (y) from the R5 slot-end circles in Cubware's deck STEP (mm)."""
    txt = path.read_text()
    ent = dict(re.findall(r"#(\d+)\s*=\s*([^;]*);", txt, re.S))
    xs, ys = set(), set()
    for v in ent.values():
        m = re.match(r"\s*CIRCLE\s*\(\s*'[^']*'\s*,\s*#(\d+)\s*,\s*([-\d.Ee+]+)\s*\)", v)
        if m and abs(float(m.group(2)) * 1000 - 5.0) < 1e-6:
            a = re.search(r"AXIS2_PLACEMENT_3D\s*\(\s*'[^']*'\s*,\s*#(\d+)", ent[m.group(1)])
            pm = re.search(r"CARTESIAN_POINT\s*\(\s*'[^']*'\s*,\s*\(([^)]*)\)", ent[a.group(1)])
            x, y, _ = [float(t) * 1000 for t in pm.group(1).split(",")]
            xs.add(round(x, 3))
            ys.add(round(y, 3))
    ends = sorted(ys)
    rows = [round((ends[i] + ends[i + 1]) / 2, 3) for i in range(0, len(ends), 2)]
    slot_len = round(ends[1] - ends[0] + 10.0, 3)
    return sorted(xs), rows, slot_len


def footprints(src):
    """Plan outlines at z = 0.5 mm (shapely), key pocket centers and heights of both parts."""
    import trimesh

    tip = trimesh.load(src["TipRack.stl"])                   # 21 x 66 x 138, +y up
    tip.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    tip.apply_translation([0, 0, -tip.bounds[0][2]])
    stl = src["9VialHolder.step"].with_suffix(".meshed.stl")
    if not stl.exists():
        import cadquery as cq
        cq.exporters.export(cq.importers.importStep(str(src["9VialHolder.step"])), str(stl),
                            tolerance=0.02, angularTolerance=0.1)
    vh = trimesh.load(stl)
    res = {}
    for name, m in (("tip rack", tip), ("9-vial holder", vh)):
        s = m.section(plane_origin=[0, 0, 0.5], plane_normal=[0, 0, 1])
        pg = s.to_2D(to_2D=np.eye(4))[0].polygons_full
        outline = max(pg, key=lambda p: p.area)
        pockets = sorted(((round(h.centroid.x, 2), round(h.centroid.y, 2)) for h in outline.interiors),
                         key=lambda c: c[1])
        res[name] = dict(mesh=m, outline=outline, pockets=pockets, height=float(m.bounds[1][2]))
    return res


def chord_weights(outline, xs, axis):
    """Length of the footprint along the other axis at each sample position (mm)."""
    from shapely.geometry import LineString
    b = outline.bounds
    w = []
    for x in xs:
        if axis == "x":
            ln = LineString([(x, b[1] - 1), (x, b[3] + 1)])
        else:
            ln = LineString([(b[0] - 1, x), (b[2] + 1, x)])
        w.append(outline.buffer(0).intersection(ln).length)
    return np.array(w)


def run(label, body, fmax=5.0):
    fs = np.r_[0.0, 0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, fmax]
    pos = solve_path(body, fs)
    neg = solve_path(body, -fs)
    pop = [r[0] for r in pos + neg if r[4]]
    f_pop = min(abs(f) for f in pop) if pop else None
    d = lambda rows, f: next(r[1] for r in rows if abs(r[0] - f) < 1e-9)
    # the push (either way) at which the top has moved more than 0.2 mm from where it rests
    u0 = pos[0][1]
    starts = [next((abs(r[0]) for r in rows if abs(r[1] - u0) > 0.2), None) for rows in (pos, neg)]
    starts = [x for x in starts if x is not None]
    moves_at = min(starts) if starts else None
    return dict(label=label, light=d(pos, 0.25) - d(neg, -0.25), at1=(d(pos, 1.0) - d(neg, -1.0)) / 2, moves_at=moves_at,
                at2=(d(pos, 2.0) - d(neg, -2.0)) / 2, f_pop=f_pop, pos=pos, neg=neg,
                curve=(np.r_[-fs[::-1], fs[1:]], np.r_[[r[1] for r in neg][::-1], [r[1] for r in pos][1:]]))


def main():
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(tempfile.gettempdir()) / "cubware-0d9e2db"
    src = fetch(cache)
    cols, rows, slot_len_cad = deck_grid(src["PandaDeck.step"])
    fp = footprints(src)

    say("CubXL deck parts: where the wobble comes from (issue #354)")
    say(f"Cubware @ {CUBWARE[:7]}, sha256 checked. Deck: {DECK_T} mm thick (Ben's figure, PR #348; Cubware: 10.0), "
        f"slots {SLOT_W} mm wide (Ben measured), {slot_len_cad} long in the CAD.")
    say(f"Slot grid from PandaDeck.step: {len(cols)} columns {cols[1] - cols[0]:.1f} mm apart (x), "
        f"{len(rows)} rows {abs(rows[1] - rows[0]):.1f} mm apart (y); every slot's long axis is along y.\n")

    for name, d in fp.items():
        b = d["outline"].bounds
        ky = [p[1] for p in d["pockets"]]
        say(f"{name}: footprint {b[2] - b[0]:.1f} x {b[3] - b[1]:.1f} mm, {d['outline'].area:.0f} mm^2, "
            f"{d['height']:.1f} mm tall; key pockets at {d['pockets']}: one line, {abs(ky[1] - ky[0]):.1f} mm apart "
            f"({abs(ky[1] - ky[0]) / abs(rows[1] - rows[0]):.0f} rows)")
    say("")

    say("The latch on today's key (v2_1 barbs, 3-dot pill) and the proposed v3 latch:")
    for nm, L in (("today, 9.0 mm deck", latch(DECK_T, SLOT_W, **LATCH_NOW)),
                  ("today, 10.0 mm deck, 10.5 slot", latch(10.0, SLOT_W, **LATCH_NOW)),
                  ("today, as drawn (10.0 deck, 10.0 slot)", latch(10.0, 10.0, **LATCH_NOW)),
                  ("today, 9.0 mm deck, mu 0.3", latch(DECK_T, SLOT_W, mu=0.3, **LATCH_NOW)),
                  ("v3, 9.0 mm deck", latch(DECK_T, SLOT_W, **LATCH_V3)),
                  ("v3, 9.0 mm deck, mu 0.3", latch(DECK_T, SLOT_W, mu=0.3, **LATCH_V3)),
                  ("v3, 8.8 mm deck", latch(8.8, SLOT_W, **LATCH_V3)),
                  ("v3, 9.2 mm deck", latch(9.2, SLOT_W, **LATCH_V3)),
                  ("v3, 10.45 mm slot", latch(DECK_T, 10.45, **LATCH_V3)),
                  ("v3, 10.6 mm slot", latch(DECK_T, 10.6, **LATCH_V3))):
        say(f"  {nm:32s} ramp meets the slot edge {-L['z_cross']:.2f} mm down: "
            + (f"free lift {L['play']:.3f} mm" if L["play"] > 0 else f"preload {L['preload']:.1f} N/key")
            + f", then {L['k_v']:.1f} N/mm per key; lets go at {L['f_pop']:.1f} N/key; catches decks up to {L['catches_to']:.2f} mm")
    sp = FEA["spring"]
    N_sp = sp["k_N_per_mm"] * (V3["bump_h"] - (SLOT_W - PILL_W))     # the bump pressed in 0.12 mm
    for nm, L, lead, Ns in (("today", LATCH_NOW, 30.0, 0.0), ("v3 (A)", LATCH_V3, V3["lead_deg"], N_sp)):
        f = [seat_release(L, lead, mu, Ns) for mu in (0.0, 0.3)]
        say(f"  {nm:32s} one key: seat {f[0][0]:.1f} N (no friction) to {f[1][0]:.1f} N (mu 0.3), "
            f"release {f[0][1]:.1f} to {f[1][1]:.1f} N" + (" (with the side spring's friction)" if Ns else ""))
    say(f"  v3 side spring: {sp['k_N_per_mm']:.0f} N/mm (FEA); bump {V3['bump_h']} mm proud, so {sp['deflection_mm']:.2f} mm in "
        f"a 10.5 mm slot: {sp['F_N']:.1f} N (10.45-10.55 mm: {sp['k_N_per_mm'] * (sp['deflection_mm'] - 0.05):.1f}-"
        f"{sp['k_N_per_mm'] * (sp['deflection_mm'] + 0.05):.1f} N), peak strain {sp['beam_peak_strain_pct']:.2f} %")
    ar = FEA["arm"]
    say(f"  v3 latch arm: {ar['k_N_per_mm']:.2f} N/mm at the barb (FEA; v2_1: 7.4), root strain {ar['root_peak_strain_pct']:.2f} % "
        f"at the full {ar['deflection_mm']:.2f} mm, {ar['root_peak_strain_pct'] * latch(DECK_T, SLOT_W, **LATCH_V3)['preload'] / (2 * ar['k_N_per_mm'] * math.tan(math.radians(V3['ramp_deg']))) / ar['deflection_mm']:.2f} % seated")
    say("")

    now = latch(DECK_T, SLOT_W, **LATCH_NOW)
    v3 = latch(DECK_T, SLOT_W, **LATCH_V3)
    K_now = dict(play=now["play"], k_v=now["k_v"], f_pop=now["f_pop"])
    K_v3 = dict(play=v3["play"], k_v=v3["k_v"], f_pop=v3["f_pop"])
    # crush ribs on the pill's long faces: once crushed by the first insertion they fit the slot with no
    # clearance and little preload (ribs as stiff contacts); each insertion shaves them, so also "worn"
    RIBS = dict(pill=SLOT_W, side_pre=0.0, k_side=2000.0)
    RIBS_WORN = dict(pill=SLOT_W - 0.04, side_pre=0.0, k_side=2000.0)

    parts = {
        # name: (H of the push, weight N, cg height, footprint half-width for outriggers)
        # weights are estimates for the empty printed parts (the holder's solid volume is 163 cm^3,
        # 203 g of solid PLA; printed with infill, about 120 g); they matter only below the push at
        # which the part tips on its own weight, W * half-width / H
        "tip rack": dict(H=66.0, W=0.45, zcg=30.0),
        "9-vial holder": dict(H=79.0, W=1.2, zcg=15.0),
    }
    results = {}
    for name, d in fp.items():
        P = parts[name]
        o = d["outline"]
        b = o.bounds
        ky = [p[1] for p in d["pockets"]]
        kx = float(np.mean([p[0] for p in d["pockets"]]))
        # ---- roll: section across the key line, x measured from the key line ----
        xs = np.arange(b[0], b[2] + 1e-6, 0.25)
        ws = chord_weights(o, xs, "x")
        x0 = xs - kx
        n = len(d["pockets"])

        def roll(keys, extra_x=None, pad=None, label="", W=None, zcg=None):
            xx, ww = x0, ws
            if extra_x is not None:          # a flange out to extra_x (mm from the key line), at the part's length
                lo, hi = min(x0[0], extra_x[0]), max(x0[-1], extra_x[1])
                xx = np.arange(lo, hi + 1e-6, 0.25)
                ww = np.interp(xx, x0, ws, left=0, right=0)
                ww = np.where((xx < x0[0]) | (xx > x0[-1]), extra_x[2], ww)
            bd = Body(label, xx, ww, P["H"], W or P["W"], zcg or P["zcg"], keys=keys, deck_t=DECK_T)
            if pad is not None:
                kpp, t0, frac = pad           # stiffness per mm^2 (N/mm/mm^2), free thickness, area fraction
                bd.pad_k = kpp * frac * ww * 0.25
                bd.pad_t = t0
            return run(label, bd)

        key_now = Key(x=0.0, n=n, pill=PILL_W, slot=SLOT_W, h=PILL_H, **K_now)
        key_v3 = Key(x=0.0, n=n, pill=PILL_W, slot=SLOT_W, h=-V3["pill_bottom"], **K_v3)
        key_A = replace(key_v3, **SPRING_V3)
        L_ear = 34.0 if name == "tip rack" else 30.0       # the ears' plate lengths (cad/build_v3.py)
        ear = (0.0, 25.0 + V3["ear_out"], L_ear)           # an ear on +x: plate to 6.5 mm past the next column's slot center
        ears2 = (-25.0 - V3["ear_out"], 25.0 + V3["ear_out"], L_ear)
        cases = [
            ("Today: 3-dot key, 9.0 mm deck", roll([key_now])),
            ("Today's key on a 10.0 mm deck (as drawn)", roll([replace(key_now, **{k: v for k, v in latch(10.0, SLOT_W, **LATCH_NOW).items() if k in ('play', 'k_v', 'f_pop')})])),
            # the shim lifts the part and its keys 0.5 mm: 0.5 mm less free lift, and 0.5 mm less pill in the slot
            ("0.5 mm shim or TPU sheet under the part", roll([replace(key_now, play=now["play"] - 0.5, h=PILL_H - 0.5)])),
            # foam: an assumed 0.2 N/mm per mm^2 at 1.6 mm (0.32 MPa), linear; real foam stiffens near full
            # compression, so the force to crush it to the latch is an order of magnitude only
            ("1.6 mm PU foam tape under the whole part", roll([key_now], pad=(0.2, 1.6, 1.0))),
            ("Crush ribs on today's key, as crushed", roll([replace(key_now, **RIBS)])),
            ("Crush ribs on today's key, worn 0.02 a side", roll([replace(key_now, **RIBS_WORN)])),
            ("Stance ear on today's keys (3 keys)", roll([key_now, replace(key_now, x=25.0, n=1)], extra_x=ear)),
            ("v3 latch alone (no side spring)", roll([key_v3])),
            ("A. v3 key: latch + side spring", roll([key_A])),
            ("B. A + a stance ear (3 keys)", roll([key_A, replace(key_A, x=25.0, n=1)], extra_x=ear)),
            ("A + an ear each side (4 keys)", roll([key_A, replace(key_A, x=25.0, n=1), replace(key_A, x=-25.0, n=1)], extra_x=ears2)),
        ]
        if name == "9-vial holder":       # with its vials in, the holder is about 2.7 times as heavy
            Wl = P["W"] + 9 * VIAL_N
            zl = (P["W"] * P["zcg"] + 9 * VIAL_N * VIAL_ZCG) / Wl
            cases += [
                ("Today, with 9 capped vials (+2.0 N)", roll([key_now], W=Wl, zcg=zl)),
                ("A, with 9 capped vials", roll([key_A], W=Wl, zcg=zl)),
                ("B, with 9 capped vials", roll([key_A, replace(key_A, x=25.0, n=1)], extra_x=ear, W=Wl, zcg=zl)),
            ]
        # ---- pitch: section along the key line, y measured from the part's middle ----
        ys = np.arange(b[1], b[3] + 1e-6, 0.25)
        wy = chord_weights(o, ys, "y")
        ymid = (b[1] + b[3]) / 2
        y0 = ys - ymid
        pitch = []
        for sl in SLOT_L:
            for lab, K in (("today", K_now), ("v3", K_v3)):
                keys = [Key(x=yk - ymid, n=1, pill=PILL_L, slot=sl, h=DECK_T, **K) for yk in ky]
                bd = Body("pitch", y0, wy, P["H"], P["W"], P["zcg"], keys=keys, deck_t=DECK_T)
                pitch.append((f"pitch, {lab} latch, slot {sl} long", run("pitch", bd)))
        results[name] = (cases, pitch)

    say("Sideways push at the top (tip rack: its top plate, 66 mm; vial holder: a 20 mL vial's cap, 79 mm).")
    say("light = movement at the top, peak to peak, as a 0.25 N touch goes from one side to the other;")
    say("1 N / 2 N = movement each way under a 1 N / 2 N push (2 N is about a firm fingertip);")
    say("moves at = the smallest push, either way, that moves the top more than 0.2 mm (tested at 0.1, 0.25, 0.5, 1, 1.5,")
    say("2, 3, 4 and 5 N); lets go = the push at which a key's barbs release (blank: not up to 5 N).")
    say("Keys glued or pressed into the part.\n")
    for name, (cases, pitch) in results.items():
        say(f"{name}, across the key line (roll):")
        say(f"  {'case':50s} {'light':>7s} {'1 N':>7s} {'2 N':>7s} {'moves at':>9s} {'lets go':>8s}")
        for lab, r in cases:
            fp_ = f"{r['f_pop']:.1f} N" if r["f_pop"] is not None else ""
            mv = f"{r['moves_at']:.2f} N" if r["moves_at"] is not None else "> 5 N"
            say(f"  {lab:50s} {r['light']:7.2f} {r['at1']:7.2f} {r['at2']:7.2f} {mv:>9s} {fp_:>8s}")
        say(f"{name}, along the key line (pitch and slide):")
        for lab, r in pitch:
            fp_ = f"{r['f_pop']:.1f} N" if r["f_pop"] is not None else ""
            say(f"  {lab:50s} {r['light']:7.2f} {r['at1']:7.2f} {r['at2']:7.2f} {fp_:>8s}")
        say("")

    (HERE / "wobble_model_output.txt").write_text(out.getvalue())
    plot(results, fp, cols, rows)


def plot(results, fp, cols, rows):
    """Push against movement at the top, across the key line, for the cases that matter.
    Colors: the dataviz reference palette in its fixed order (validated: scripts in the dataviz
    skill), text in neutral inks; the table in wobble_model_output.txt is the text view."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    show = [("Today: 3-dot key, 9.0 mm deck", "today's keys"),
            ("0.5 mm shim or TPU sheet under the part", "0.5 mm shim or TPU sheet"),
            ("Stance ear on today's keys (3 keys)", "stance ear, today's keys"),
            ("A. v3 key: latch + side spring", "A: v3 key"),
            ("B. A + a stance ear (3 keys)", "B: v3 keys + stance ear")]
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.edgecolor": INK2})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for ax, (name, (cases, _)) in zip(axes, results.items()):
        for (lab, short), col in zip(show, colors):
            r = dict(cases)[lab]
            f, u = r["curve"]
            ax.plot(u, f, "-o", lw=2, ms=6, color=col, label=short, markeredgecolor="white", markeredgewidth=1)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_xlabel("movement at the top (mm)")
        ax.set_title(f"{name}, empty: sideways push at the top, across the key line", fontsize=10, color=INK)
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.set_xlim(-1.8, 1.8)
    axes[0].set_ylabel("push at the top (N)")
    axes[0].legend(fontsize=9, loc="lower right", frameon=False)
    fig.text(0.01, 0.01, "Quasi-static model (analysis/rocking.py); keys taken as glued into the part. "
             "Values: analysis/wobble_model_output.txt.", fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(HERE.parent / "img" / "wobble_model.png", dpi=150)

if __name__ == "__main__":
    main()
