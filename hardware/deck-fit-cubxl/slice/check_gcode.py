#!/usr/bin/env python3
"""Check the sliced plates from their G-code, and draw them (issue #354, deck fit).

Bambu Studio's CLI here can't render its own plate images (its GLFW wants Wayland), so this reads
the toolpaths instead:

  - the header and config: printer, nozzle, filament, plate type and temperatures, layers, time;
  - every object's outer-wall extent at chosen heights, plus the 0.42 mm line width, against the
    CAD: the v3 key's pill (10.4 mm), its side spring's bump (10.62 mm across), the barb tips
    (11.62 mm), the nubs; the ears' footprints;
  - the barb's retention ramp as printed (stair-stepped by the layers) against the CAD line;
  - everything inside the A1 mini's 180 x 180 mm bed.

Writes gcode_check.txt and ../img/plate_keys.png, ../img/plate_ears.png, ../img/barb_as_sliced.png.

    python slice/check_gcode.py <keys plate_1.gcode> <ears plate_1.gcode>
"""
from __future__ import annotations

import io
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
from build_v3 import P  # noqa: E402

LW = 0.42          # outer wall line width (G-code config, checked below)
out = io.StringIO()


def say(*a):
    print(*a)
    print(*a, file=out)


def parse(path):
    """Extrusion segments (x0, y0, x1, y1, z, feature, object) and the config block."""
    cfg, segs = {}, []
    x = y = z = 0.0
    feat, obj = "", None
    rel_e = True
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("; ") and " = " in line[:80]:
            k, _, v = line[2:].partition(" = ")
            cfg.setdefault(k.strip(), v.strip())
            continue
        if line.startswith("; FEATURE:"):
            feat = line.split(":", 1)[1].strip()
            continue
        if line.startswith("; Z_HEIGHT:"):
            z = float(line.split(":")[1])
            continue
        m = re.match(r"; start printing object, unique label id: (\d+)", line)
        if m:
            obj = int(m.group(1))
            continue
        if line.startswith("; stop printing object"):
            obj = None
            continue
        if line.startswith("M82"):
            rel_e = False
        c = line.split(";")[0].split()
        if not c or c[0] not in ("G0", "G1", "G2", "G3"):
            continue
        w = {t[0]: float(t[1:]) for t in c[1:] if t[0] in "XYZEIJ" and len(t) > 1}
        nx, ny = w.get("X", x), w.get("Y", y)
        e = w.get("E", 0.0)
        if c[0] in ("G2", "G3") and ("I" in w or "J" in w):
            cx, cy = x + w.get("I", 0.0), y + w.get("J", 0.0)
            r = math.hypot(x - cx, y - cy)
            a0 = math.atan2(y - cy, x - cx)
            a1 = math.atan2(ny - cy, nx - cx)
            if c[0] == "G2":          # clockwise
                if a1 >= a0:
                    a1 -= 2 * math.pi
            else:
                if a1 <= a0:
                    a1 += 2 * math.pi
            n = max(2, int(abs(a1 - a0) / math.radians(5)) + 1)
            pts = [(cx + r * math.cos(a0 + (a1 - a0) * t / n), cy + r * math.sin(a0 + (a1 - a0) * t / n)) for t in range(n + 1)]
        else:
            pts = [(x, y), (nx, ny)]
        if e > 0 and rel_e and obj is not None:
            for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
                segs.append((xa, ya, xb, yb, z, feat, obj))
        x, y = nx, ny
    return cfg, segs


def header(path):
    h = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("; HEADER_BLOCK_END"):
            break
        if ":" in line and line.startswith("; "):
            k, _, v = line[2:].partition(":")
            h[k.strip()] = v.strip()
    return h


def extent(segs, obj, z, feats=("Outer wall",), ybox=None, xbox=None):
    """Outer-wall extents (x0, x1, y0, y1) of one object on the layer at height z (+ line width)."""
    pts = []
    for s in segs:
        if s[6] != obj or abs(s[4] - z) > 1e-6 or s[5] not in feats:
            continue
        p0, p1 = np.array(s[0:2]), np.array(s[2:4])
        t0, t1 = 0.0, 1.0
        for ax_, box_ in ((0, xbox), (1, ybox)):      # clip the segment to the boxes
            if box_ is None:
                continue
            d = p1[ax_] - p0[ax_]
            for lim, sgn in ((box_[0], 1), (box_[1], -1)):
                if abs(d) < 1e-12:
                    if sgn * (p0[ax_] - lim) < 0:
                        t0, t1 = 1.0, 0.0
                    continue
                t = (lim - p0[ax_]) / d
                if sgn * d > 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
        if t0 <= t1:
            pts += [tuple(p0 + t0 * (p1 - p0)), tuple(p0 + t1 * (p1 - p0))]
    if not pts:
        return None
    a = np.array(pts)
    return a[:, 0].min() - LW / 2, a[:, 0].max() + LW / 2, a[:, 1].min() - LW / 2, a[:, 1].max() + LW / 2


def layers(segs, obj=None):
    return sorted({s[4] for s in segs if obj is None or s[6] == obj})


def nearest(zs, z):
    return min(zs, key=lambda q: abs(q - z))


def plate_summary(name, path, cfg, segs, h):
    say(f"== {name}: {pathlib.Path(path).name}")
    say(f"  {h.get('BambuStudio', '') or 'Bambu Studio'}; {h.get('model printing time', '')}; "
        f"layers {h.get('total layer number')}; filament {h.get('total filament weight [g]')} g; max z {h.get('max_z_height')}")
    keys = ["printer_model", "nozzle_diameter", "filament_type", "filament_settings_id", "print_settings_id", "curr_bed_type",
            "textured_plate_temp", "nozzle_temperature", "layer_height", "initial_layer_print_height", "wall_loops",
            "sparse_infill_density", "sparse_infill_pattern", "enable_support", "brim_type", "outer_wall_line_width",
            "elefant_foot_compensation"]
    for k in keys:
        if k in cfg:
            say(f"  {k:28s} {cfg[k]}")
    a = np.array([(s[0], s[1]) for s in segs] + [(s[2], s[3]) for s in segs])
    say(f"  extrusions span x {a[:, 0].min():.1f}..{a[:, 0].max():.1f}, y {a[:, 1].min():.1f}..{a[:, 1].max():.1f} mm "
        f"(bed 0..180): {'inside' if a.min() >= 0 and a.max() <= 180 else 'OUTSIDE'}")
    assert float(cfg["outer_wall_line_width"]) == LW


def check_keys(path):
    cfg, segs = parse(path)
    h = header(path)
    plate_summary("v3 keys", path, cfg, segs, h)
    ids = [int(t) for t in h["model label id"].split(",")]
    hts = [float(t) for t in h["object max height"].split(",")]
    kz = -P["key_bottom"]                      # key frame z = bed z - 15
    zs = layers(segs)
    bt, ta = P["barb_top"], math.tan(math.radians(P["ramp_deg"]))
    rows = []
    for oid, ht in zip(ids, hts):
        kind = "T" if ht < 16.9 else "V"
        o = [s for s in segs if s[6] == oid]
        a = np.array([(s[0], s[1]) for s in o])
        cx, cy = (a[:, 0].min() + a[:, 0].max()) / 2, (a[:, 1].min() + a[:, 1].max()) / 2
        # pill, well clear of the bump (|y| > 4) and of the spring's cut: at key z = -3
        zp = nearest(zs, kz - 3.0)
        e_all = extent(segs, oid, zp)
        e_pill = extent(segs, oid, zp, ybox=(cy - 12, cy - 4))
        e_bump = extent(segs, oid, zp, ybox=(cy - 1.5, cy + 1.5))
        # the barb tips: key z = barb tip - 0.1
        z_tip = bt - P["barb_u"] / ta
        zb = nearest(zs, kz + z_tip - P["barb_flat"] / 2)
        e_barb = extent(segs, oid, zb, ybox=(cy + P["barb_y"][0] + 0.3, cy + P["barb_y"][1] - 0.3))
        # the nub, 1 mm above the key's top face
        zn = nearest(zs, kz + 1.0)
        e_nub = extent(segs, oid, zn)
        rows.append((oid, kind, cx, cy, e_all, e_pill, e_bump, e_barb, e_nub, zp, zb, zn))
    say("  per key (outer-wall extent + 0.42 mm line width, mm):")
    say(f"  {'id':>4s} {'key':3s} {'center x, y':>14s} {'pill x':>7s} {'pill y':>7s} {'at bump':>8s} {'barbs':>7s} {'nub x':>6s} {'nub y':>6s}")
    for oid, kind, cx, cy, e_all, e_pill, e_bump, e_barb, e_nub, zp, zb, zn in rows:
        say(f"  {oid:4d} {kind:3s} {cx:6.1f},{cy:6.1f} {e_pill[1] - e_pill[0]:7.3f} {e_all[3] - e_all[2]:7.3f} "
            f"{e_bump[1] - e_bump[0]:8.3f} {e_barb[1] - e_barb[0]:7.3f} {e_nub[1] - e_nub[0]:6.3f} {e_nub[3] - e_nub[2]:6.3f}")
    oid, kind, cx, cy, e_all, e_pill, e_bump, e_barb, e_nub, zp, zb, zn = rows[0]
    say(f"  heights used: pill and bump at bed z {zp:.2f} (key z {zp - kz:.2f}), barb tips at {zb:.2f} "
        f"(key z {zb - kz:.2f}), nub at {zn:.2f}")
    say(f"  CAD: pill 10.400 x 24.800, across the bump {P['pill_w'] / 2 + P['bump_h'] + P['pill_w'] / 2:.3f}, "
        f"barbs {2 * (P['arm_out'] + P['barb_u']):.3f}; nub A/B: T 6.80/7.53, V 6.85/7.57 (A is along y, B across)")
    return segs, rows, cfg


def barb_profile(segs, rows, zs_all):
    """For the first key: the +x barb's outer edge per layer (key frame) vs the CAD ramp."""
    oid, kind, cx, cy = rows[0][:4]
    kz = -P["key_bottom"]
    prof = []
    for z in zs_all:
        zk = z - kz
        if not (-11.6 <= zk <= -7.8):
            continue
        e = extent(segs, oid, z, ybox=(cy + P["barb_y"][0] + 0.3, cy + P["barb_y"][1] - 0.3), xbox=(cx + 2.0, cx + 9))
        if e:
            prof.append((zk, e[1] - cx))
    return prof


def check_ears(path):
    cfg, segs = parse(path)
    h = header(path)
    plate_summary("stance ears", path, cfg, segs, h)
    ids = [int(t) for t in h["model label id"].split(",")]
    zs = layers(segs)
    names = h.get("model label id", "")
    say("  per ear: footprint (first layer, + 0.5 mm first-layer line width) and the triangle pocket at z 1.0")
    say("  (the hole's wall center line, less one 0.42 mm line width); CAD pocket A 6.85 (corner to flat), B 7.57:")
    for oid, ht in zip(ids, [float(t) for t in h["object max height"].split(",")]):
        first = [(s[0], s[1]) for s in segs if s[6] == oid and abs(s[4] - zs[0]) < 1e-6]
        a = np.array(first)
        fx, fy = a[:, 0].max() - a[:, 0].min() + 0.5, a[:, 1].max() - a[:, 1].min() + 0.5
        z1 = nearest(zs, 1.0)
        # split the layer's outer wall into its loops (consecutive moves that join up); the pocket's
        # loop is the smallest one
        loops, cur = [], []
        for sg in (s_ for s_ in segs if s_[6] == oid and abs(s_[4] - z1) < 1e-6 and s_[5] == "Outer wall"):
            if cur and math.hypot(sg[0] - cur[-1][2], sg[1] - cur[-1][3]) > 1e-3:
                loops.append(cur)
                cur = []
            cur.append(sg)
        if cur:
            loops.append(cur)
        boxes = []
        for lp in loops:
            q = np.array([(g[0], g[1]) for g in lp] + [(g[2], g[3]) for g in lp])
            w_, h_ = q[:, 0].max() - q[:, 0].min(), q[:, 1].max() - q[:, 1].min()
            if min(w_, h_) > 3.0:                     # skip seams and wipes
                boxes.append((w_, h_))
        bx, by = min(boxes, key=lambda t: t[0] * t[1])
        dx, dy = bx - LW, by - LW
        kind = "tip rack ear" if ht > 20 else "vial holder ear"
        say(f"  {oid:4d} {kind:16s} footprint {min(fx, fy):.2f} x {max(fx, fy):.2f} mm, {ht:.1f} tall; "
            f"pocket {min(dx, dy):.2f} x {max(dx, dy):.2f}")
    return segs, cfg


def draw(segs, fname, title, zsel=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    INK, INK2 = "#191919", "#666666"
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    ax.add_patch(plt.Rectangle((0, 0), 180, 180, facecolor="#f7f7f7", edgecolor=INK2, lw=1))
    cols = {"Outer wall": "#257de0", "Inner wall": "#00b894", "Sparse infill": "#f2a600",
            "Internal solid infill": "#f2a600", "Top surface": "#ee7fac", "Bottom surface": "#f47230"}
    zs = sorted({s[4] for s in segs})
    zmax = zs[-1]
    for f, c in cols.items():
        lines = [((s[0], s[1]), (s[2], s[3])) for s in segs if s[5] == f and (zsel is None or abs(s[4] - zsel) < 1e-6)]
        if lines:
            ax.add_collection(LineCollection(lines, colors=c, linewidths=0.5, label=f))
    ax.set_xlim(-5, 185)
    ax.set_ylim(-5, 185)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10, color=INK)
    ax.set_xlabel("bed x (mm)", color=INK)
    ax.set_ylabel("bed y (mm)", color=INK)
    ax.legend(fontsize=7.5, loc="upper right", frameon=False)
    ax.tick_params(colors=INK2)
    fig.tight_layout()
    fig.savefig(fname, dpi=150)
    plt.close(fig)


def draw_barb(prof, fname):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, INK2 = "#191919", "#666666"
    ta, tl = math.tan(math.radians(P["ramp_deg"])), math.tan(math.radians(P["lead_deg"]))
    ao, u, bt = P["arm_out"], P["barb_u"], P["barb_top"]
    z_tip = bt - u / ta
    z_flat = z_tip - P["barb_flat"]
    z_bot = z_flat - u / tl
    cad_x = [ao, ao, ao + u, ao + u, ao, ao]
    cad_z = [-7.8, bt, z_tip, z_flat, z_bot, -11.6]
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    ax.add_patch(plt.Rectangle((P["slot_w"] / 2, -P["deck_t"]), 1.2, 2.0, facecolor="#d9d9d9", edgecolor=INK2, lw=0.8))
    ax.text(P["slot_w"] / 2 + 0.6, -8.0 - 0.2, "deck", ha="center", fontsize=9, color=INK)
    ax.plot(cad_x, cad_z, color=INK, lw=1.2, ls="--", label="CAD (barb, unloaded)")
    # each layer's outer edge is a vertical face from the layer's bottom to its top (z = layer top)
    hh = float(P.get("_layer_h", 0.12))
    px, pz = [], []
    for z, x in prof:
        if x < P["arm_out"] - 0.05:          # above the arm: the chamfer, not the barb
            continue
        px += [x, x]
        pz += [z - hh, z]
    ax.plot(px, pz, color="#257de0", lw=2, label="as sliced: each layer's outer edge")
    ax.axhline(-P["deck_t"], color=INK2, lw=0.8, ls=":")
    ax.set_xlim(4.4, 6.8)
    ax.set_ylim(-11.8, -7.6)
    ax.set_aspect("equal")
    ax.set_xlabel("x, out from the key's center line (mm)", color=INK)
    ax.set_ylabel("height, deck top = 0 (mm)", color=INK)
    ax.set_title("v3 barb as sliced (0.12 mm layers) vs CAD", fontsize=10, color=INK)
    ax.legend(fontsize=8, loc="lower left", frameon=False)
    ax.tick_params(colors=INK2)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(fname, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    kpath, epath = sys.argv[1], sys.argv[2]
    img = HERE.parent / "img"
    segs_k, rows, cfg_k = check_keys(kpath)
    zs_all = sorted({s[4] for s in segs_k})
    prof = barb_profile(segs_k, rows, zs_all)
    say("  first key's +x barb, outer edge per layer (key z: x from the key's center line):")
    say("   " + ", ".join(f"{z:.2f}: {x:.3f}" for z, x in prof))
    ta = math.tan(math.radians(P["ramp_deg"]))
    # the layer that holds the deck's bottom edge: its top (the G-code z) is the first one at or
    # above key z -9.0; it spans one layer height below that
    hl = min(b_ - a_ for a_, b_ in zip(zs_all, zs_all[1:]) if b_ - a_ > 1e-6)
    at9 = [(z, x) for z, x in prof if z - hl - 1e-6 <= -P["deck_t"] <= z + 1e-6]
    if at9:
        z9, x9 = at9[0]
        cad = lambda z: P["arm_out"] + (P["barb_top"] - z) * ta     # noqa: E731
        say(f"  the layer that holds the deck's bottom edge (key z -9.0) spans key z {z9 - hl:.2f} to {z9:.2f}: its barb "
            f"reaches x {x9:.3f} (CAD {cad(z9 - hl / 2):.3f} at the layer's mid-height, {cad(-P['deck_t']):.3f} at -9.0); "
            f"slot edge {P['slot_w'] / 2:.3f}, so the edge holds the barb {x9 - P['slot_w'] / 2:.3f} mm in "
            f"(CAD {cad(-P['deck_t']) - P['slot_w'] / 2:.3f})")
    say("")
    segs_e, cfg_e = check_ears(epath)
    (HERE / "gcode_check.txt").write_text(out.getvalue())
    draw(segs_k, img / "plate_keys.png", "v3 keys plate (A1 mini, PLA, 0.12 mm): all layers")
    draw(segs_e, img / "plate_ears.png", "Stance ears plate (A1 mini, PLA, 0.20 mm): all layers")
    draw_barb(prof, img / "barb_as_sliced.png")
