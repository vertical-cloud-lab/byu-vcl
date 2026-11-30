#!/usr/bin/env python3
"""Draws frames of a cooked bundle with PyVista: a look at exactly what goes to Unreal, before any GPU is rented.

    xvfb-run -a python unreal/replay.py BUNDLE_DIR OUT_DIR FRAME [FRAME ...] [--size 960x540]

Reads only the bundle (meshes.glb, scene.json, anim.bin), places every object from its Unreal key the way
ue/build_scene.py will, and looks through the bundle's camera key. Put next to the stage-1 frame with the same
number, the picture should show the same things in the same places with the same colours; only the shading
differs (this uses PR 318's light kit without its per-part ambient settings). check.py compares the numbers;
this is for eyes: a part missing, a wrong colour or a hole in a mesh shows here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ue"))
import uemath  # noqa: E402
from check import read_glb, at  # noqa: E402

F = np.diag([1.0, -1.0, 1.0])


def srgb(c):
    c = np.clip(np.asarray(c, float), 0.0, 1.0)
    return tuple(np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("out")
    ap.add_argument("frames", nargs="+", type=int)
    ap.add_argument("--size", default="960x540")
    a = ap.parse_args()
    import pyvista as pv
    import vtk
    bun, out = Path(a.bundle), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sc = json.loads((bun / "scene.json").read_text())
    anim = np.frombuffer((bun / "anim.bin").read_bytes(), "<f8")
    meshes = read_glb(bun / "meshes.glb")
    size = tuple(int(v) for v in a.size.split("x"))
    XS, CS = sc["xf_stride"], sc["cam_stride"]
    c0 = sc["camera"]
    CK = anim[c0["offset"]:c0["offset"] + c0["count"] * CS].reshape(-1, CS)
    polys = {}
    for f in a.frames:
        pl = pv.Plotter(off_screen=True, window_size=size, lighting="none")
        kit = vtk.vtkLightKit()
        kit.SetKeyLightElevation(50.0)
        kit.SetKeyLightAzimuth(-25.0)
        kit.SetKeyLightIntensity(0.85)
        kit.SetKeyToFillRatio(2.6)
        kit.SetKeyToHeadRatio(6.0)
        kit.SetKeyToBackRatio(4.0)
        kit.AddLightsToRenderer(pl.renderer)
        pl.set_background(sc.get("background") or "#eef1f4")
        pl.enable_anti_aliasing("fxaa")
        pl.enable_depth_peeling(number_of_peels=4, occlusion_ratio=0.0)
        shown = 0
        for o in sc["objects"]:
            v = o["vis"]
            if v is not None and not v[at(np.array([x[0] for x in v]), f)][1]:
                continue
            m = sc["xf"][o["xf"]]
            K = anim[m["offset"]:m["offset"] + m["count"] * XS].reshape(-1, XS)
            k = K[max(at(K[:, 0], f), 0)]
            # the Unreal key, through Unreal's own roll / pitch / yaw, back into the record's frame
            R = np.array(uemath.matrix_from_rotator(*uemath.rotator(list(k[4:13])))).reshape(3, 3)
            M = np.eye(4)
            M[:3, :3] = F @ (R * k[13:16][None, :]) @ F
            M[:3, 3] = (k[1:4] @ F) * 10.0
            poly = polys.get(o["mesh"])
            if poly is None:
                pos, tri, nrm = meshes[o["mesh"]]
                faces = np.hstack([np.full((len(tri), 1), 3, np.int64), tri.astype(np.int64)]).ravel()
                poly = polys[o["mesh"]] = pv.PolyData(pos, faces)
                poly.point_data["Normals"] = nrm
            mat = sc["materials"][o["mat"]]
            col = mat["color"]
            if o.get("color"):
                ck = o["color"]
                col = ck[max(at(np.array([x[0] for x in ck]), f), 0)][1:4]
            op = 1.0
            if o["kind"] == "translucent":
                if o.get("opacity"):
                    ks = np.array(o["opacity"], float)
                    op = float(np.interp(f, ks[:, 0], ks[:, 1]))
                else:
                    op = float(mat["opacity"])
            actor = pl.add_mesh(poly, color=srgb(col), opacity=op, smooth_shading=True, ambient=0.75 if mat["emissive"] > 0 else 0.3,
                                diffuse=0.75, specular=0.1 + 0.25 * mat["metallic"], specular_power=20.0)
            actor.user_matrix = M
            shown += 1
        k = CK[max(at(CK[:, 0], f), 0)]
        R = np.array(k[4:13]).reshape(3, 3)
        eye = (k[1:4] @ F) * 10.0
        fwd, up = R[:, 0] @ F, R[:, 2] @ F
        pl.camera_position = [tuple(eye), tuple(eye + fwd * 1000.0), tuple(up)]
        pl.camera.view_angle = float(k[14])
        pl.renderer.ResetCameraClippingRange()
        dst = out / f"{sc['name']}_{f:05d}.png"
        pl.screenshot(str(dst))
        pl.close()
        print(f"replay: {dst} ({shown} objects shown)", flush=True)


if __name__ == "__main__":
    main()
