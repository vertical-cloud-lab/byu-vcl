"""The rePowder before and after one update of the model, side by side in 3-D: the parts whose shape or place changed
drawn solid, everything else see-through, the new readings as red points, the items left open (the top door swing bolt
and the chamber's rounded end) in orange outline, and Mark A as a cross on the floor. A part counts as changed when it
is new, gone, or its bounding box or volume moved by more than 0.5 mm (mm^3 scaled).

    xvfb-run -a python3 repowder/render_changes.py --before e80a925   -> out/repowder_model/changes_{front,right,cone}.png

Written for Audrey's Dec 30 answers (PR 318, 2027-01-02): the hose loop's far leg, the stay-out zone, the left rail,
the compressed-air line (E3) and the touchscreen's arm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_dims import OUT, load_model  # noqa: E402

SIZE = (900, 760)
VIEWS = {   # Mark A's frame: eye, look-at (mm), view angle
    "front": ((-1100.0, -2700.0, 1900.0), (-60.0, 250.0, 950.0), 40.0),
    "right": ((1500.0, -1500.0, 1450.0), (120.0, 60.0, 820.0), 38.0),
    "cone": ((700.0, -950.0, 560.0), (60.0, 40.0, 240.0), 36.0),
}
OPEN = ("clamp0", "clamp_body0", "viewport_flange", "chamber")   # open items, outlined
ORANGE = (0.95, 0.50, 0.05)


def all_parts(M):
    """{name: Part} of the machine (cup off), the stay-out zone and the room's compressed-air drop."""
    ps = M.parts(cup=False) if "cup" in M.parts.__code__.co_varnames else M.parts()
    out = {p.name: p for p in ps if p.group != "utilities" and p.name != "floor"}
    for p in M.zone_parts() if hasattr(M, "zone_parts") else []:
        out[p.name] = p
    for p in M.room_parts() if hasattr(M, "room_parts") else []:
        if p.name == "room_air_drop":
            out[p.name] = p
    return out


def signature(p):
    b = p.shape.BoundingBox()
    try:
        vol = p.shape.Volume()
    except Exception:   # noqa: BLE001 - compounds of faces have none
        vol = 0.0
    return np.array([b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax, vol / 1000.0])


def changed(old: dict, new: dict, ax_old: float, ax_new: float) -> list[str]:
    names = []
    for n in sorted(set(old) | set(new)):
        if n not in old or n not in new:
            names.append(n)
            continue
        a, b = signature(old[n]), signature(new[n])
        a[:2] -= ax_old
        b[:2] -= ax_new
        if np.abs(a - b).max() > 0.5:
            names.append(n)
    return names


def readings_dec30(now) -> list:
    """Audrey's Dec 30 readings as points in Mark A's frame: the A1 tape's end (the far leg's near side), the left
    rail's inside face, the stay-out zone's edge on the floor, and the touchscreen's wall plate top (x estimated)."""
    d = now.dim
    return [(d("couplings.loop_far_near_r"), 0.0, 270.0), (d("rails.inside_x")[0], d("rails.front_y"), d("rails.z")[1]),
            (d("zones.stay_out_x")[0], d("zones.stay_out_y")[0], 0.0),
            (d("touchscreen.plate_x"), d("cabinet.front_y") - 8.0, d("touchscreen.plate_top_z"))]


def draw(M, parts: dict, solid: set, view: str, title: str, lines: list[str], ax0: float, points: list):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=list(SIZE))
    pl.set_background("white")
    for name, p in parts.items():
        mesh = M.tess(p.shape, max(p.tol, 0.5))
        if mesh is None:
            continue
        mesh = mesh.translate((-ax0, 0.0, 0.0), inplace=False)
        if name in solid:
            zone = p.group == "zones"
            pl.add_mesh(mesh, color=p.color, opacity=0.45 if zone else 1.0, smooth_shading=True, specular=0.2,
                        show_edges=False)
            if zone:
                pl.add_mesh(mesh.extract_feature_edges(30.0), color=p.color, line_width=2)
        elif name in OPEN and name != "chamber":
            pl.add_mesh(mesh, color=ORANGE, opacity=0.35, smooth_shading=True)
        else:
            pl.add_mesh(mesh, color=p.color, opacity=0.10, smooth_shading=True, specular=0.0)
    if "chamber" in parts:   # the rounded end's tip, open: a vertical orange line at its drawn x
        tip = float(M.CH_RIGHT) - ax0
        pl.add_mesh(pv.Line((tip, 0.0, float(M.CH_BOTTOM)), (tip, 0.0, float(M.CH_TOP))), color=ORANGE, line_width=4)
    pl.add_mesh(pv.Plane(center=(0, 200, -1), i_size=2600, j_size=2600), color=(0.93, 0.93, 0.92))
    pl.add_mesh(pv.Box(bounds=(-60, 60, -6, 6, 0, 1.5)), color=(0.85, 0.75, 0.30))
    pl.add_mesh(pv.Box(bounds=(-6, 6, -60, 60, 0, 1.5)), color=(0.85, 0.75, 0.30))
    for pt in points:
        pl.add_mesh(pv.Sphere(radius=10, center=pt), color=(0.85, 0.05, 0.05))
    eye, at, angle = VIEWS[view]
    pl.camera.position, pl.camera.focal_point, pl.camera.up = eye, at, (0, 0, 1)
    pl.camera.view_angle = angle
    pl.add_text(title, position="upper_left", font_size=11, color="black")
    pl.add_text("\n".join(lines), position="lower_left", font_size=8, color=(0.2, 0.2, 0.2))
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def main(argv):
    from PIL import Image
    rev = argv[argv.index("--before") + 1] if "--before" in argv else "e80a925"
    now, old = load_model(), load_model(rev)
    ax_new, ax_old = float(now.MARK_A[0]), float(old.MARK_A[0]) if hasattr(old, "MARK_A") else 288.0
    pn, po = all_parts(now), all_parts(old)
    ch = changed(po, pn, ax_old, ax_new)
    print("changed parts:", ch)
    solid = set(ch)
    legend = ["solid: changed (" + ", ".join(ch) + ")", "see-through: unchanged; orange: still open (top door bolt, "
              "round end's tip at x 62)", "red: Dec 30 readings; cross: Mark A"]
    wrap = []
    for line in legend:   # keep each line inside the panel
        while len(line) > 110:
            cut = line.rfind(", ", 0, 110)
            wrap.append(line[:cut + 1])
            line = "   " + line[cut + 2:]
        wrap.append(line)
    OUT.mkdir(parents=True, exist_ok=True)
    for view in VIEWS:
        a = draw(old, po, solid, view, f"before ({rev}): Audrey's Dec 29 readings", wrap, ax_old, [])
        b = draw(now, pn, solid, view, "now: with her Dec 30 answers", wrap, ax_new, readings_dec30(now))
        sbs = Image.new("RGB", (SIZE[0] * 2 + 12, SIZE[1]), (255, 255, 255))
        sbs.paste(Image.fromarray(a[:, :, :3]), (0, 0))
        sbs.paste(Image.fromarray(b[:, :, :3]), (SIZE[0] + 12, 0))
        path = OUT / f"changes_{view}.png"
        sbs.save(path, optimize=True)
        print(path, sbs.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
