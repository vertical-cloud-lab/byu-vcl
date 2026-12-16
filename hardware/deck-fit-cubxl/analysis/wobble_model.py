#!/usr/bin/env python3
"""Why the CubXL tip rack and 9-vial holder still wobble, and what each fix buys (issue #354).

Both parts are Cubware's originals (Ursa-Laboratories/Cubware @ 0d9e2db, fetched and checked by
sha256), clipped to the deck with the 2026-11-23 keys: the 3-dot key (10.4 mm pill, v2_1 latch)
with the T or V triangle nub. This script

  1. reads the parts' footprints, key pockets and heights from Cubware's files, and the deck's
     slot grid from PandaDeck.step;
  2. works out the latch's free play, stiffness and pop-out force from the barb's geometry and the
     arm stiffness from the capper v2 FEA (7.4 N/mm per arm), for the deck as measured (9.0 mm) and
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

# ---- the deck, as measured --------------------------------------------------------------------
DECK_T = 9.0          # Ben, 2026-11-19 (hardware/vial-stirrer-cubxl/under-deck); Cubware's STEP: 10.0
SLOT_W = 10.5         # the 9.8 mm keys measured 0.7 mm narrower than the slots (Ben, 2026-11-20)
SLOT_L = (25.0, 25.5) # Cubware's 25.0; 25.5 if the slots are as oversize in length as in width (not measured)

# ---- keys ---------------------------------------------------------------------------------------
PILL_W, PILL_L, PILL_H = 10.4, 24.8, 5.9   # 3-dot key: full width from the top face down to 5.65-5.9 mm
K_ARM_V21 = 7.4       # N/mm per latch arm at the barb (capper v2 FEA, arm 1.3 mm thick)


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


LATCH_NOW = dict(x0=4.9, barb_top=-8.85, ramp_deg=30.0, u=0.85, k_arm=K_ARM_V21)       # v2_1 / 3-dot key
# v3: arms 1.7 mm thick (stiffness x (1.7/1.3)^3 = 2.24), their outer face 0.21 mm further out, the
# ramp 0.35 mm higher and at 35 degrees, so it meets the 10.5 mm slot's edge 8.70 mm down: 0.30 mm
# into a 9.0 mm deck. Built by cad/build_v3.py; the arm stiffness is checked there by FEA.
LATCH_V3 = dict(x0=5.11, barb_top=-8.50, ramp_deg=35.0, u=0.70, k_arm=K_ARM_V21 * (1.7 / 1.3) ** 3)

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
    """Plan outlines at z = 0.5 mm (shapely), key pocket centres and heights of both parts."""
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
    return dict(label=label, light=d(pos, 0.25) - d(neg, -0.25), at1=(d(pos, 1.0) - d(neg, -1.0)) / 2,
                at2=(d(pos, 2.0) - d(neg, -2.0)) / 2, f_pop=f_pop, pos=pos, neg=neg,
                curve=(np.r_[-fs[::-1], fs[1:]], np.r_[[r[1] for r in neg][::-1], [r[1] for r in pos][1:]]))


def main():
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(tempfile.gettempdir()) / "cubware-0d9e2db"
    src = fetch(cache)
    cols, rows, slot_len_cad = deck_grid(src["PandaDeck.step"])
    fp = footprints(src)

    say("CubXL deck parts: where the wobble comes from (issue #354)")
    say(f"Cubware @ {CUBWARE[:7]}, sha256 checked. Deck: {DECK_T} mm thick (Ben's measurement; Cubware: 10.0), "
        f"slots {SLOT_W} mm wide (measured), {slot_len_cad} long in the CAD.")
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
                  ("today, 10.0 mm deck (as drawn)", latch(10.0, SLOT_W, **LATCH_NOW)),
                  ("today, 9.0 mm deck, mu 0.3", latch(DECK_T, SLOT_W, mu=0.3, **LATCH_NOW)),
                  ("v3, 9.0 mm deck", latch(DECK_T, SLOT_W, **LATCH_V3)),
                  ("v3, 9.0 mm deck, mu 0.3", latch(DECK_T, SLOT_W, mu=0.3, **LATCH_V3)),
                  ("v3, 10.45 mm slot", latch(DECK_T, 10.45, **LATCH_V3))):
        say(f"  {nm:32s} ramp meets the slot edge {-L['z_cross']:.2f} mm down: "
            + (f"free lift {L['play']:.3f} mm" if L["play"] > 0 else f"preload {L['preload']:.1f} N/key")
            + f", then {L['k_v']:.1f} N/mm per key; lets go at {L['f_pop']:.1f} N/key; catches decks up to {L['catches_to']:.2f} mm")
    say("")

    now = latch(DECK_T, SLOT_W, **LATCH_NOW)
    v3 = latch(DECK_T, SLOT_W, **LATCH_V3)
    K_now = dict(play=now["play"], k_v=now["k_v"], f_pop=now["f_pop"])
    K_v3 = dict(play=v3["play"], k_v=v3["k_v"], f_pop=v3["f_pop"])
    RIBS = dict(pill=SLOT_W, side_pre=0.03, k_side=4000.0)     # crush ribs: no side play, ribs as stiff springs

    parts = {
        # name: (H of the push, weight N, cg height, footprint half-width for outriggers)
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

        def roll(keys, extra_x=None, pad=None, label=""):
            xx, ww = x0, ws
            if extra_x is not None:          # a flange out to extra_x (mm from the key line), at the part's length
                lo, hi = min(x0[0], extra_x[0]), max(x0[-1], extra_x[1])
                xx = np.arange(lo, hi + 1e-6, 0.25)
                ww = np.interp(xx, x0, ws, left=0, right=0)
                ww = np.where((xx < x0[0]) | (xx > x0[-1]), extra_x[2], ww)
            bd = Body(label, xx, ww, P["H"], P["W"], P["zcg"], keys=keys, deck_t=DECK_T)
            if pad is not None:
                kpp, t0, frac = pad           # stiffness per mm^2 (N/mm/mm^2), free thickness, area fraction
                bd.pad_k = kpp * frac * ww * 0.25
                bd.pad_t = t0
            return run(label, bd)

        key_now = Key(x=0.0, n=n, pill=PILL_W, slot=SLOT_W, h=PILL_H, **K_now)
        key_v3 = Key(x=0.0, n=n, pill=PILL_W, slot=SLOT_W, h=PILL_H, **K_v3)
        half = (b[2] - b[0]) / 2
        Lpart = b[3] - b[1]
        ear = (0.0, 25.0 + 6.5, 40.0)    # a flange into the next column: 6.5 mm past that slot's centre, 40 mm long at each key
        cases = [
            ("Today: 3-dot key, 9.0 mm deck", roll([key_now])),
            ("Today's key on a 10.0 mm deck (as drawn)", roll([replace(key_now, **{k: v for k, v in latch(10.0, SLOT_W, **LATCH_NOW).items() if k in ('play', 'k_v', 'f_pop')})])),
            ("0.5 mm shim or TPU sheet under the part", roll([replace(key_now, play=now["play"] - 0.5)])),
            ("1.6 mm PU foam tape under the whole part", roll([key_now], pad=(0.2, 1.6, 1.0))),
            ("A. v3 latch (preloaded on 9.0 mm)", roll([key_v3])),
            ("A + crush ribs (no side play)", roll([replace(key_v3, **RIBS)])),
            ("B. 2 more keys, next column (today's latch)", roll([key_now, replace(key_now, x=25.0)], extra_x=(0.0, 31.5, 2 * 40.0))),
            ("B + v3 latch", roll([key_v3, replace(key_v3, x=25.0)], extra_x=(0.0, 31.5, 2 * 40.0))),
            ("B + v3 latch + crush ribs", roll([replace(key_v3, **RIBS), replace(key_v3, x=25.0, **RIBS)], extra_x=(0.0, 31.5, 2 * 40.0))),
            ("Outriggers to +-31.5 mm, no new keys, v3 latch", roll([key_v3], extra_x=(-31.5, 31.5, 2 * 40.0))),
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
    say("lets go = the push at which a key's barbs release (blank: not up to 5 N). Keys glued or pressed into the part.\n")
    for name, (cases, pitch) in results.items():
        say(f"{name}, across the key line (roll):")
        say(f"  {'case':50s} {'light':>7s} {'1 N':>7s} {'2 N':>7s} {'lets go':>8s}")
        for lab, r in cases:
            fp_ = f"{r['f_pop']:.1f} N" if r["f_pop"] is not None else ""
            say(f"  {lab:50s} {r['light']:7.2f} {r['at1']:7.2f} {r['at2']:7.2f} {fp_:>8s}")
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
            ("0.5 mm shim or TPU sheet under the part", "0.5 mm shim / TPU sheet"),
            ("A. v3 latch (preloaded on 9.0 mm)", "A: v3 latch"),
            ("A + crush ribs (no side play)", "A + no side play"),
            ("B + v3 latch", "B: keys in x and y + v3")]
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
        ax.set_title(f"{name}: sideways push at the top, across the key line", fontsize=10, color=INK)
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
