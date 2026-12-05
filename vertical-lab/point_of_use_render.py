"""The figures for point_of_use.py (notes/point_of_use.md).

    python3 point_of_use.py                  # report -> out/point_of_use.json
    python3 point_of_use.py plan             # out/point_of_use_plan.png: the floor from above, no 3-D build
    VLAB_ONLY_TRAYS= xvfb-run -a python3 point_of_use.py top    # out/point_of_use_top.png: the lab from above
    xvfb-run -a python3 point_of_use.py sheet  # out/point_of_use_props.png: the new props one by one
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np

import point_of_use as PU
import safety as S
import safety_other as SO

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
INK, INK2, SURF = "#1d1d1b", "#55554f", "#fbfbf9"
GREEN, TEAL, RED, BLUE, YEL, GREY = "#0f8a4a", "#0e8f8a", "#c8201a", "#2f6db5", "#e8c20e", "#8a8a84"
EXTENT = (-13100.0, 13100.0, -13200.0, 4200.0)        # the plan's frame, mm

# the numbered legend: (key in PU.WATER or PU.ITEMS, short label)
SYMBOL = {"g1902": ("P", GREEN, 15), "sink": ("o", TEAL, 11), "bottles": ("d", "#7ccf9b", 10),
          "board": ("s", BLUE, 11), "wallboard": ("s", BLUE, 8), "esd": ("s", "#222222", 11),
          "spill": ("o", YEL, 10), "sand": ("s", RED, 9), "estop": ("X", RED, 10), "wallestop": ("X", RED, 9),
          "mat": ("s", "#f2f2f2", 9), "crossing": ("|", "#ffffff", 1)}


def numbered() -> list:
    """[(n, key, kind, x, y, label)]: the new things on the floor, numbered for the figures' legend."""
    out = []
    n = 0
    for key, v in list(PU.WATER.items()) + list(PU.ITEMS.items()):
        kind, x, y = v[0], v[1], v[2]
        if key == "fume hood" or kind == "crossing":
            continue
        n += 1
        out.append((n, key, kind, x, y))
    return out


def _walk_nearest():
    f = PU._field([tp for k, kind, tp in PU.water_units("ansi")])
    return f


def overlay(ax, fig, legend_ax=None, field=True, labels=True):
    """What both figures draw over the floor: the walk to the nearest G1902 (contours at 5 s and 10 s), each G1902's
    55 ft (16.8 m, 10 s) radius and its 3 m 'immediately adjacent' circle, the hazards, the new things numbered, the
    aisle, the people's door and the walks from the north row's hazards that no longer cross the aisle."""
    import matplotlib.patheffects as pe
    from matplotlib.patches import Circle, Rectangle
    halo = [pe.withStroke(linewidth=3.2, foreground="white")]
    rep = json.loads((OUT / "point_of_use.json").read_text())
    units = PU.water_units("ansi")
    if field:
        dist, x0, y0, block = _walk_nearest()
        reach = SO.checked((dist, x0, y0, block))
        d = np.where(reach, dist, np.nan).T / 1000.0
        xs = x0 + np.arange(dist.shape[0]) * 100.0
        ys = y0 + np.arange(dist.shape[1]) * 100.0
        cs = ax.contour(xs, ys, d, levels=[PU.WALK_ADJ / 1000.0, PU.WALK_10S / 2000.0, PU.WALK_10S / 1000.0],
                        colors=[GREEN, "#c98a00", RED], linewidths=[1.6, 1.4, 2.0], linestyles=["-", "--", "-"],
                        zorder=6)
        ax.clabel(cs, fmt={PU.WALK_ADJ / 1000.0: "3 m", PU.WALK_10S / 2000.0: "5 s (8.4 m)",
                           PU.WALK_10S / 1000.0: "10 s (16.8 m)"}, fontsize=10, inline=True)
    for k, kind, (tx, ty) in units:
        ax.add_patch(Circle((tx, ty), PU.WALK_10S, fill=False, ec=GREEN, lw=1.6, ls=(0, (7, 5)), alpha=0.85,
                            zorder=5))
        ax.add_patch(Circle((tx, ty), PU.WALK_ADJ, fill=True, fc=GREEN, alpha=0.10, ec=GREEN, lw=1.4, zorder=5))
        ax.text(tx, ty + PU.WALK_10S - 450, f"{k}: 55 ft (16.8 m) in a straight line", color=GREEN, ha="center",
                va="top", fontsize=9.5, zorder=7, path_effects=halo, clip_on=True)
    a = PU.AISLE
    ax.add_patch(Rectangle((a[0], a[2]), a[1] - a[0], a[3] - a[2], fill=False, ec=BLUE, lw=1.0, ls=(0, (4, 3)),
                           zorder=4))
    ax.text(a[0] + 250, a[3] - 250, "aisle: MiR250s drive here", color=BLUE, fontsize=10, va="top", zorder=7,
            path_effects=halo)
    dx0, dx1 = PU.DOOR["x"]
    ax.add_patch(Rectangle((dx0, PU.WALL_S - 120), dx1 - dx0, 240, fc="#6b4f2a", ec="none", zorder=7))
    ax.text((dx0 + dx1) / 2, PU.WALL_S + 300, "people's door (ours)", ha="center", va="bottom", fontsize=10,
            color=INK, zorder=8, path_effects=halo)
    ax.plot([EXTENT[0], EXTENT[1]], [PU.WALL_S, PU.WALL_S], color=INK2, lw=2.0, zorder=3)
    # the hazards
    mk = {"strong": ("D", RED), "capped": ("D", "#e06a1a"), "irritant": ("^", "#e06a1a"), "powder": ("^", "#7a6a55"),
          "hot": ("^", RED), "cryogen": ("^", BLUE)}
    for hk, v in rep["water"].items():
        m, c = mk[v["cls"]]
        ax.plot(*v["at"], marker=m, color=c, ms=9, mec="white", mew=1.2, zorder=9, ls="none")
        if labels:
            ax.text(v["at"][0] + 180, v["at"][1] + 150, hk, fontsize=8.5, color=c, zorder=9, path_effects=halo)
    # the walks from the north row's hazards to the nearest G1902 that doesn't need the aisle
    fields = {k: PU._field([tp]) for k, kind, tp in units}
    for hk, v in rep["water"].items():
        if not rep["water"][hk]["pr318_crosses_aisle"]:
            continue
        kk = v["nearest_no_crossing"]
        p = PU.trace(fields[kk], *v["at"])
        if p:
            ax.plot([q[0] for q in p], [q[1] for q in p], color=GREEN, lw=1.3, alpha=0.9, zorder=8,
                    ls=(0, (2, 2)))
    # the new things, numbered
    rows = numbered()
    for n, key, kind, x, y in rows:
        m, c, s = SYMBOL[kind]
        ax.plot(x, y, marker=m, color=c, ms=s, mec=INK, mew=0.9, zorder=10, ls="none")
        ax.text(x + 160, y - 160, str(n), fontsize=10.5, fontweight="bold", color=INK, zorder=11, va="top",
                path_effects=halo)
    if legend_ax is not None:
        legend_ax.axis("off")
        lines = []
        for n, key, kind, x, y in rows:
            what = (PU.WATER.get(key) or PU.ITEMS.get(key))[4]
            lines.append((n, key, kind, what))
        y = 1.0
        legend_ax.text(0.0, y, "New on the floor (numbered on the plan)", fontsize=12.5, fontweight="bold",
                       color=INK, va="top", transform=legend_ax.transAxes)
        y -= 0.035
        for n, key, kind, what in lines:
            m, c, s = SYMBOL[kind]
            legend_ax.plot([0.02], [y - 0.008], marker=m, color=c, ms=min(s, 11), mec=INK, mew=0.8,
                           transform=legend_ax.transAxes, clip_on=False)
            legend_ax.text(0.07, y, f"{n}  {key}", fontsize=10.2, color=INK, va="top", transform=legend_ax.transAxes,
                           fontweight="bold")
            y -= 0.0245
        y -= 0.015
        for txt, c in (("Hazards: red diamond, a strong acid or caustic opened; orange diamond, a corrosive handled "
                        "capped; triangles, irritants, powder, hot work", INK2),
                       ("Green dashed circles: 55 ft (16.8 m) round each G1902, ANSI Z358.1's 10 s in a straight "
                        "line; shaded: 3 m, 'immediately adjacent'", GREEN),
                       ("Contours: the walk round the machines to the nearest G1902: 3 m, 5 s (8.4 m), 10 s "
                        "(16.8 m)", INK2),
                       ("Dotted green: the north row's walks to a G1902 that don't cross the aisle (with PR #318's "
                        "one unit they all did)", GREEN)):
            import textwrap
            for ln in textwrap.wrap(txt, 52):
                legend_ax.text(0.0, y, ln, fontsize=9.6, color=c, va="top", transform=legend_ax.transAxes)
                y -= 0.021
            y -= 0.008


def plan() -> str:
    """out/point_of_use_plan.png: the round-16 floor's machines as rectangles, the walk field and everything new."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    import safety_render as SR
    if not (OUT / "point_of_use.json").exists():
        PU.report()
    fl = SR.floor()
    fig = plt.figure(figsize=(24.0, 13.6), dpi=100)
    fig.patch.set_facecolor(SURF)
    ax = fig.add_axes([0.02, 0.04, 0.70, 0.88])
    lg = fig.add_axes([0.735, 0.04, 0.26, 0.88])
    ax.set_facecolor(SURF)
    for k, (a, b, c, d) in fl["machines"].items():
        ax.add_patch(Rectangle((a, c), b - a, d - c, fc="#d7d7d2" if not k.startswith("charger") else "#ebebe7",
                               ec=GREY, lw=0.8, zorder=2))
        ax.text((a + b) / 2, (c + d) / 2, {"vlm": "Shuttle 1", "vlm2": "Shuttle 2"}.get(k, k), ha="center",
                va="center", fontsize=8, color=INK2, zorder=3)
    for k, (a, b, c, d) in SR.RACKING.items():
        ax.add_patch(Rectangle((a, c), b - a, d - c, fc="#dfe5ef", ec="#9aa7bd", lw=0.8, zorder=2))
    for st, k, x, y, f, what, ex in SO.PLACES:
        if k == "shower":
            continue
        ax.plot(x, y, marker={"abc": "s", "o2": "^", "o2wall": "v"}[k], color={"abc": RED, "o2": "#3a6fb0",
                                                                             "o2wall": "#6b4fb0"}[k],
                ms=6, mec="white", mew=0.6, zorder=6, ls="none")
    for st, k, x, y, f, what in S.PLACES:
        if k in ("b570", "680r"):
            ax.plot(x, y, marker="o", color=YEL, ms=6, mec=INK2, mew=0.6, zorder=6, ls="none")
    k = PU.WATER["fume hood"]
    ax.plot(k[1], k[2], marker="P", color=GREEN, ms=15, mec=INK, mew=0.9, zorder=10, ls="none")
    ax.text(k[1] - 200, k[2] - 250, "fume hood G1902 (PR #318)", fontsize=9.5, color=GREEN, ha="right", va="top",
            zorder=10)
    overlay(ax, fig, lg)
    ax.set_xlim(EXTENT[0], EXTENT[1])
    ax.set_ylim(EXTENT[2], EXTENT[3])
    ax.set_aspect("equal")
    ax.set_xlabel("x, mm (along the aisle)", color=INK2)
    ax.set_ylabel("y, mm", color=INK2)
    rep = json.loads((OUT / "point_of_use.json").read_text())
    r = rep["reach"]
    fig.suptitle(f"Point-of-use safety on the round-16 floor: 3 G1902s (was 1 on the floor), 2 sinks, 4 ESD points, "
                 f"{sum(1 for v in PU.ITEMS.values() if v[0] in ('estop', 'wallestop'))} e-stops; farthest walk to a "
                 f"G1902 {r['this']['worst_m']} m (was {r['pr318']['worst_m']}), {r['this']['within_5s_pct']:.0f} % of "
                 f"the floor within 5 s (was {r['pr318']['within_5s_pct']:.0f} %)", fontsize=14.5, color=INK, x=0.02,
                 ha="left", y=0.975)
    path = OUT / "point_of_use_plan.png"
    fig.savefig(path, facecolor=SURF)
    plt.close(fig)
    print("->", path.relative_to(HERE))
    return str(path)


def top() -> str:
    """out/point_of_use_top.png: setup_lab.build (the trays' instruments left out, the Shuttles clad) with everything
    new, from straight above in parallel projection, what hangs overhead hidden (cable trays, lights, the roof steel,
    the gas line), with the plan's overlay drawn on it at its own scale."""
    os.environ.setdefault("VLAB_ONLY_TRAYS", "")
    os.environ.setdefault("VIZ3D_SIZE", "2620x1740")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import lab
    import setup_lab as SL
    if not (OUT / "point_of_use.json").exists():
        PU.report()
    data = lab.meshes()
    idata = SL.load_all()
    sc, L, F, items, rigs, units, util, ulabel, vp = SL.build(data, idata, mp4=False, name="point_of_use_top")
    sc.apply()
    hidden = 0
    for nm, act in sc.actors.items():
        b = act.GetBounds()
        drops = any(k in nm for k in ("argon line", "dock supply line"))     # overhead runs with drops to the floor
        if (b[4] > 2300.0 or drops) and sc.alpha.get(nm, 1.0) > 0.0:
            sc.alpha[nm] = 0.0
            hidden += 1
    print(f"point_of_use top: {hidden} overhead actors hidden", flush=True)
    W, H = sc.size
    cx, cy = (EXTENT[0] + EXTENT[1]) / 2, (EXTENT[2] + EXTENT[3]) / 2
    half_h = (EXTENT[3] - EXTENT[2]) / 2
    half_w = half_h * W / H
    sc.cam = [(cx, cy, 80000.0), (cx, cy, 0.0), (0, 1, 0)]
    sc.view_angle = 20.0
    cam = sc.pl.renderer.GetActiveCamera()
    cam.ParallelProjectionOn()
    cam.SetParallelScale(half_h)
    sc.render_base()
    cam.ParallelProjectionOn()
    cam.SetParallelScale(half_h)
    img = sc.render_base()
    sc.pl.close()
    ext = (cx - half_w, cx + half_w, cy - half_h, cy + half_h)
    (HERE / ".cache").mkdir(exist_ok=True)              # the safety batch's own overlay (point_of_use_batch.top) reuses
    np.save(HERE / ".cache" / "point_of_use_top_img.npy", np.asarray(img))      # the render
    (HERE / ".cache" / "point_of_use_top_ext.json").write_text(json.dumps(list(ext)))
    fig = plt.figure(figsize=(26.0, 13.6), dpi=100)
    fig.patch.set_facecolor(SURF)
    ax = fig.add_axes([0.01, 0.03, 0.735, 0.90])
    lg = fig.add_axes([0.755, 0.03, 0.24, 0.90])
    ax.imshow(img, extent=ext, origin="upper", zorder=1, interpolation="lanczos")
    overlay(ax, fig, lg, field=True, labels=True)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    rep = json.loads((OUT / "point_of_use.json").read_text())
    r = rep["reach"]
    fig.suptitle("The lab from above (setup_lab.build, parallel projection, what hangs overhead hidden) with #452's "
                 "emergency water, gowning, spill, sand and e-stop props numbered (the safety batch's are drawn too: "
                 "out/safety_top.png numbers them), and ANSI Z358.1's travel radii round each "
                 f"G1902: farthest walk {r['this']['worst_m']} m, every work point within 10 s without crossing the "
                 "aisle", fontsize=14.5, color=INK, x=0.01, ha="left", y=0.985, wrap=True)
    path = OUT / "point_of_use_top.png"
    fig.savefig(path, facecolor=SURF)
    plt.close(fig)
    print("->", path.relative_to(HERE))
    return str(path)


def sheet() -> str:
    """out/point_of_use_props.png: each new prop alone, from the front-left."""
    os.environ.setdefault("VIZ3D_SIZE", "900x900")
    from PIL import Image, ImageDraw
    from scene import Scene, font
    import safety_render as SR
    entries = [("Guardian G1902 (the west end's)", "g1902", None), ("hand-wash sink, drench hose", "sink", None),
               ("PPE board at the door", "board", "entrance"), ("powder area's clean-side board", "board",
                                                                 "powder_clean"),
               ("dirty-side ESD stand", "esd", None), ("machining cell's board", "board", "machining"),
               ("fume hood's splash board", "wallboard", None), ("eyewash bottles (supplemental)", "bottles", None),
               ("metal-powder spill kit", "spill", "spill_powder"), ("chemical spill kit", "spill", "spill_chem"),
               ("dry-sand bin", "sand", None), ("e-stop station", "estop", None)]
    tiles = []
    for title, kind, role in entries:
        parts = PU.props(kind, role)
        sc = Scene("pou_prop", title, size=(900, 900), gif=False, mp4=False)
        for name, (mesh, mat) in parts.items():
            sc.add(f"p/{name}", mesh, S.colour(mat), "p", opacity=S.MATS[mat][3], specular=S.MATS[mat][4])
        sc.add("p/floor", PU._box(-1400, 1400, -1600, 900, -12, 0), (0.86, 0.86, 0.84), "p")
        b = np.array([m.bounds for m, _ in parts.values()])
        lo, hi = b[:, [0, 2, 4]].min(0), b[:, [1, 3, 5]].max(0)
        c = (lo + hi) / 2
        r = float(np.linalg.norm(hi - lo)) / 2
        sc.cam = [tuple(c + np.array([-0.9, -1.6, 0.75]) * r * 2.1), tuple(c), (0, 0, 1)]
        sc.view_angle = 30.0
        tiles.append((Image.fromarray(sc.render_base()), title))
        sc.pl.close()
    cols = 4
    rows = math.ceil(len(tiles) / cols)
    tw = th = 450
    img = Image.new("RGB", (cols * tw, rows * (th + 40) + 70), SURF)
    d = ImageDraw.Draw(img)
    d.text((16, 14), "The new props (simple stand-ins drawn to read in the lab; the G1902 is safety_other's model)",
           font=font(26, bold=True), fill=INK)
    for i, (im, title) in enumerate(tiles):
        r_, c_ = divmod(i, cols)
        img.paste(im.resize((tw, th)), (c_ * tw, 60 + r_ * (th + 40)))
        d.text((c_ * tw + 10, 60 + r_ * (th + 40) + th + 4), title, font=font(19, bold=True), fill=INK)
    path = OUT / "point_of_use_props.png"
    img.save(path, optimize=True)
    print("->", path.relative_to(HERE))
    return str(path)


def main(what: str):
    if what == "report":
        PU.report()
    elif what == "plan":
        plan()
    elif what == "top":
        top()
    elif what == "sheet":
        sheet()
    elif what == "all":
        PU.report()
        plan()
    else:
        raise SystemExit(f"unknown: {what}")
