"""Re-register the rePowder model to the footage, before and after PR 318's refinement (2026-12-31).

1. The training-video frames in refs/repowder/ (register.py's picks): each frame's camera fitted alone to the model as
   built (camera only, so the model's dimensions are what is tested), with the model before and now.
2. Audrey's photo A (refs/repowder_photos/a_8176): Mark A and the flange-edge marks on the floor, the outlet's lowest
   edge, the couplings, the right front foot, the cabinet's bottom edge and the hose's far leg, each where the model
   (before or now) puts it; a pick on a part the model doesn't have is left out of that model's fit.
3. Overlays: each fitted model drawn over the photo, measured parts solid and the rest see-through
   (out/repowder_model/photo_a_overlay_{before,now}.jpg, and the two side by side).

    xvfb-run -a python3 repowder/check_fit.py --before 0f56c89      -> out/repowder_model/check_fit.json, overlays
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VLAB = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(VLAB))
from check_dims import OUT, load_model  # noqa: E402

PHOTOS = VLAB / "refs" / "repowder_photos"


def photo_anchors(M) -> dict:
    """Photo A's anchors in the model's frame for this model (now or before); None where it has no such part."""
    ax0 = float(M.MARK_A[0]) if hasattr(M, "MARK_A") else 288.0
    new = hasattr(M, "KF_FACE")
    a = {"mark a": (ax0, 0.0, 0.0)}
    if new:
        r = M.dim("cone.flange_od") / 2
        a["flange edge front"], a["flange edge back"] = (ax0, -r, 0.0), (ax0, r, 0.0)
        a["outlet bottom edge"] = ("circle", (ax0, 0.0, M.KF_FACE), r)
        a["coupling elbow"] = (M.COUPLING_X, 0.0, M.STUB_Z)
        a["coupling bottom"] = (M.COUPLING_X, 0.0, M.COUPLING_Z[0])
        a["right front foot"] = (M.FEET_X[1], M.FEET_Y[0], 0.0)
        # the pick is the 166 mm tape's end, the far leg's near side (Dec 30); before, loop_far_r was that number
        near = "couplings.loop_far_near_r" if "couplings.loop_far_near_r" in M.DIMS else "couplings.loop_far_r"
        far = ax0 + M.dim(near)
        a["hose far leg"] = ("line", (far, -80.0, 270.0), (far, 80.0, 270.0))   # the tape's end: y not known
    else:
        # the floor marks are the measured flange's edge (75.89); the videos' outlet ended in the valve (r 56 at 300)
        a["flange edge front"], a["flange edge back"] = (ax0, -37.95, 0.0), (ax0, 37.95, 0.0)
        a["outlet bottom edge"] = ("circle", (ax0, 0.0, M.VALVE_Z[0]), 56.0)
        a["coupling elbow"] = a["coupling bottom"] = a["hose far leg"] = None
        a["right front foot"] = (M.FEET_X[1], M.FEET_Y[0], 0.0)
    a["cabinet front bottom edge"] = ("line", (ax0 - 300.0, M.FR_Y[0], M.FR_Z[0]), (ax0 + 300.0, M.FR_Y[0], M.FR_Z[0]))
    return a


def fit_view(RG, anchors: dict, view: dict, size):
    """Fit a camera to the picks whose anchors exist; (camera, rms px, n picks, residuals by name)."""
    v = dict(view)
    v["points"] = {k: p for k, p in view.get("points", {}).items() if anchors.get(k) is not None}
    v["curves"] = {k: p for k, p in view.get("curves", {}).items() if anchors.get(k) is not None}
    an = {k: x for k, x in anchors.items() if x is not None}
    lens = view.get("lens")
    cam = (RG.fit_pose(an, v, size, (math.log(lens["focal_px"]), lens["k1"])) if lens else RG.fit_camera(an, v, size))
    r = RG.residuals(cam, an, v, size).reshape(-1, 2)
    names = list(v["points"]) + [f"{n} ({i + 1})" for n, uvs in v["curves"].items() for i in range(len(uvs))]
    return cam, RG.rms(r.ravel()), len(names), {n: round(float(np.hypot(*e)), 1) for n, e in zip(names, r)}


def video_rms(RG, IR, M) -> dict:
    """refs/repowder: each frame's camera-only fit to the model M as built."""
    from PIL import Image
    IR.M = M                                  # instruments_repowder.anchors reads the model through its global M
    p = dict(M.LID)
    out = {}
    for path in sorted((VLAB / "refs" / "repowder").glob("*.json")):
        if path.name == "fit.json":
            continue
        view = json.loads(path.read_text())
        size = Image.open(RG.frame_path("repowder", path.stem, view)).size
        an = IR.anchors(p, view.get("pose", {}))
        cam = RG.fit_camera(an, view, size)
        out[path.stem] = round(RG.rms(RG.residuals(cam, an, view, size)), 2)
    return out


def overlay(M, cam, size, photo: Path, out: Path, label: str):
    """Draw the model (cup off) with the fitted camera over the photo: measured parts solid, the rest see-through."""
    import pyvista as pv
    from PIL import Image, ImageDraw
    import register as RG
    R = RG.rodrigues(cam[:3])
    t = np.asarray(cam[3:6], float)
    C = -R.T @ t
    fwd, up = R.T @ np.array([0, 0, 1.0]), -(R.T @ np.array([0, 1.0, 0]))
    f = math.exp(cam[6])
    pl = pv.Plotter(off_screen=True, window_size=list(size))
    pl.set_background("black")
    status = getattr(M, "part_status", lambda n: "video")
    if "cup" in M.parts.__code__.co_varnames:
        parts = M.parts(cup=False)
    else:                                     # before: no cup flag; the cup is off in the photo, its valve wasn't
        parts = [p for p in M.parts() if p.name not in ("flange_clamp", "flange_clamp_b", "container",
                                                        "container_handle", "splash_plate")]
    for p in parts:
        if p.group == "utilities" or p.name == "floor":
            continue
        mesh = M.tess(p.shape, max(p.tol, 0.4))
        if mesh is None:
            continue
        solid = status(p.name) in ("measured", "partly")
        pl.add_mesh(mesh, color=p.color, opacity=1.0 if solid else 0.25, smooth_shading=True)
        if solid:
            pl.add_mesh(mesh.extract_feature_edges(40), color="yellow", line_width=1)
    pl.camera.position = tuple(C)
    pl.camera.focal_point = tuple(C + fwd * 1000.0)
    pl.camera.up = tuple(up)
    pl.camera.view_angle = math.degrees(2 * math.atan(size[1] / 2 / f))
    pl.camera.clipping_range = (10.0, 20000.0)
    img = pl.screenshot(return_img=True)
    pl.close()
    base = Image.open(photo).convert("RGB").resize(size)
    ren = Image.fromarray(img[:, :, :3])
    mask = Image.fromarray(((img[:, :, :3].sum(2) > 12) * 150).astype(np.uint8))
    comp = Image.composite(ren, base, mask)
    d = ImageDraw.Draw(comp)
    d.rectangle([0, 0, size[0], 44], fill=(20, 20, 24))
    d.text((12, 12), label, fill=(255, 255, 255))
    comp.save(out, quality=88)
    return out


def main(argv):
    import register as RG
    import instruments_repowder as IR
    from PIL import Image
    rev = argv[argv.index("--before") + 1] if "--before" in argv else None
    models = {"now": load_model()}
    if rev:
        models = {"before": load_model(rev), **models}
    res = {"before_rev": rev, "videos": {}, "photo_a": {}}
    for label, M in models.items():
        res["videos"][label] = video_rms(RG, IR, M)
    photo = PHOTOS / "a_8176.jpg"
    view = json.loads((PHOTOS / "a_8176.json").read_text())
    size = Image.open(photo).size
    OUT.mkdir(parents=True, exist_ok=True)
    shots = []
    for label, M in models.items():
        cam, rms, n, resid = fit_view(RG, photo_anchors(M), view, size)
        res["photo_a"][label] = dict(rms_px=round(rms, 2), picks=n, focal_px=round(math.exp(cam[6]), 1),
                                     residual_px=resid, camera=[float(c) for c in cam])
        shots.append(overlay(M, cam, size, photo, OUT / f"photo_a_overlay_{label}.jpg",
                             f"{'before' if label == 'before' else 'now'} ({rev if label == 'before' else 'refined'}):"
                             f" {n} picks, RMS {rms:.1f} px"))
    if "now" in models and hasattr(models["now"], "STUB_Z"):        # the elbow's height, fitted to photo A
        M = models["now"]
        best = []
        for z in np.arange(240.0, 421.0, 5.0):
            an = photo_anchors(M)
            an["coupling elbow"] = (M.COUPLING_X, 0.0, float(z))
            best.append((fit_view(RG, an, view, size)[1], float(z)))
        res["photo_a"]["elbow_z_fit"] = dict(z=min(best)[1], rms_px=round(min(best)[0], 2),
                                             assumed=float(M.STUB_Z), scan=[[z, round(r, 2)] for r, z in best])
    if len(shots) == 2:
        a, b = Image.open(shots[0]), Image.open(shots[1])
        sbs = Image.new("RGB", (a.width + b.width + 16, max(a.height, b.height)), (255, 255, 255))
        sbs.paste(a, (0, 0))
        sbs.paste(b, (a.width + 16, 0))
        sbs.thumbnail((1600, 1600))
        sbs.save(OUT / "photo_a_overlay_before_now.jpg", quality=86)
    (OUT / "check_fit.json").write_text(json.dumps(res, indent=1))
    for label in models:
        v = res["videos"][label]
        print(f"{label:6s} videos: " + ", ".join(f"{k} {x}" for k, x in v.items())
              + f"  (mean {np.mean(list(v.values())):.2f} px)")
        pa = res["photo_a"][label]
        print(f"{label:6s} photo A: {pa['picks']} picks, RMS {pa['rms_px']} px, f {pa['focal_px']}; {pa['residual_px']}")
    if "elbow_z_fit" in res["photo_a"]:
        e = res["photo_a"]["elbow_z_fit"]
        print(f"elbow height fitted to photo A: z {e['z']} (assumed {e['assumed']}), RMS {e['rms_px']} px")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
