"""The rePowder before and after PR 318's refinement (2026-12-31), side by side in 3-D: the parts whose place or size the
readings now fix drawn solid, everything else see-through, the readings as red points, Mark A as a cross on the floor.

    xvfb-run -a python3 repowder/render_compare.py --before 0f56c89   -> out/repowder_model/compare_{front,cone}.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_dims import OUT, load_model  # noqa: E402

SIZE = (900, 760)
VIEWS = {   # Mark A's frame: eye, look-at (mm)
    "front": ((-1500.0, -2300.0, 1500.0), (-150.0, 150.0, 700.0)),
    "cone": ((650.0, -900.0, 520.0), (40.0, 40.0, 260.0)),
}
CUP = ("flange_clamp", "flange_clamp_b", "container", "container_handle", "splash_plate")


def readings_mark_a(now) -> list:
    """The readings as points in Mark A's frame (red dots)."""
    d = now.dim
    pts = [(0.0, 0.0, d("cone.kf_face_z")), (0.0, d("chamber.front_y"), d("chamber.underside_z")),
           tuple(d("lid.knob")), (d("rails.inside_x")[0], d("rails.front_y"), d("rails.z")[1]),
           (d("rails.inside_x")[1], d("rails.front_y"), d("rails.z")[1]), (0.0, d("cabinet.front_y"), d("cabinet.underside_z")),
           (d("couplings.edge_r"), 0.0, d("cone.kf_face_z") - d("couplings.bottom_below_face")),
           (0.0, d("handles.y"), d("chamber.underside_z") - d("handles.drop"))]
    return pts


def draw(M, now, view: str, title: str, ax0: float):
    import pyvista as pv
    pl = pv.Plotter(off_screen=True, window_size=list(SIZE))
    pl.set_background("white")
    parts = M.parts(cup=False) if "cup" in M.parts.__code__.co_varnames else [p for p in M.parts() if p.name not in CUP]
    for p in parts:
        if p.group == "utilities" or p.name == "floor":
            continue
        mesh = M.tess(p.shape, max(p.tol, 0.5))
        if mesh is None:
            continue
        mesh = mesh.translate((-ax0, 0.0, 0.0), inplace=False)
        solid = now.part_status(p.name) in ("measured", "partly")
        pl.add_mesh(mesh, color=p.color, opacity=1.0 if solid else 0.12, smooth_shading=True,
                    specular=0.2 if solid else 0.0)
    for name, r in M.pipe_routes().items():
        if name in ("argon", "vacuum", "water_supply", "water_return"):
            continue
        tube = pv.Spline(np.array(r["pts"], float) - np.array([ax0, 0, 0]), 120).tube(radius=r["r"])
        pl.add_mesh(tube, color=r["color"], opacity=1.0 if name == "tower_cable" else 0.15)
    pl.add_mesh(pv.Plane(center=(0, 200, -1), i_size=2600, j_size=2600), color=(0.93, 0.93, 0.92))
    pl.add_mesh(pv.Box(bounds=(-60, 60, -6, 6, 0, 1.5)), color=(0.85, 0.75, 0.30))
    pl.add_mesh(pv.Box(bounds=(-6, 6, -60, 60, 0, 1.5)), color=(0.85, 0.75, 0.30))
    for p in readings_mark_a(now):
        pl.add_mesh(pv.Sphere(radius=9, center=p), color=(0.85, 0.05, 0.05))
    eye, at = VIEWS[view]
    pl.camera.position, pl.camera.focal_point, pl.camera.up = eye, at, (0, 0, 1)
    pl.camera.view_angle = 30.0 if view == "front" else 34.0
    pl.add_text(title, position="upper_left", font_size=11, color="black")
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def main(argv):
    from PIL import Image
    rev = argv[argv.index("--before") + 1] if "--before" in argv else "0f56c89"
    now, old = load_model(), load_model(rev)
    OUT.mkdir(parents=True, exist_ok=True)
    for view in VIEWS:
        a = draw(old, now, view, f"before ({rev}): the videos' fit", 288.0)
        b = draw(now, now, view, "now: refined with Audrey's Dec 29 readings", float(now.MARK_A[0]))
        sbs = Image.new("RGB", (SIZE[0] * 2 + 12, SIZE[1]), (255, 255, 255))
        sbs.paste(Image.fromarray(a[:, :, :3]), (0, 0))
        sbs.paste(Image.fromarray(b[:, :, :3]), (SIZE[0] + 12, 0))
        path = OUT / f"compare_{view}.png"
        sbs.save(path, optimize=True)
        print(path, sbs.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
