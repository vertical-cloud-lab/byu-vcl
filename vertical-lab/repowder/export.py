"""Export the rePowder model for other projects (PR 318, 2026-12-31): STEP, GLB and the dimensions as JSON, all with
Mark A (the floor under the cone's axis) as the origin. See export/README.md for the frames and how to load them.

    python3 repowder/export.py        # -> repowder/export/
        repowder_machine.step   the machine as it stands (cup off), mm, z up, one named, colored solid per part
        repowder_cup.step       the optional cup (the videos' clamp, container and splash plate on the measured joint)
        repowder_room.step      the surroundings: floor, mat, walkway line, walls, ceiling, outlet, red switch
        repowder_zones.step     keep-out volumes from the readings (the handles' sweep, the cone's swing-out circle)
        repowder.glb            all four as top-level nodes (machine, cup, room, zones), glTF's meters and +Y up
        repowder_dims.json      dims.json, every part (group, status, color, box) and joint, the transforms
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402

OUT = HERE / "export"
# Mark A's frame from the model's: subtract MARK_A. glTF from Mark A's (meters, +Y up, +Z towards the operator).
A_FROM_MODEL = np.eye(4)
A_FROM_MODEL[:3, 3] = -M.MARK_A
MODEL_FROM_A = np.linalg.inv(A_FROM_MODEL)
GLTF_FROM_A = np.array([[0.001, 0, 0, 0], [0, 0, 0.001, 0], [0, -0.001, 0, 0], [0, 0, 0, 1.0]])


def groups() -> dict:
    """{group: [Part]} in the model's frame. The machine includes its pipe runs as hoses; the videos' valve, which
    the measured cone leaves no room for, is in no export (model.VIDEO_ONLY)."""
    every = M.parts(cup=True)
    machine = [p for p in every if p.name not in M.CUP_PARTS and p.name != "floor"]
    for name, r in M.pipe_routes().items():
        machine.append(M.Part(f"pipe_{name}", M.hose(r["pts"], r["r"]), r["color"], "pipes", tol=0.5, cut=False))
    cup = [p for p in every if p.name in M.CUP_PARTS and p.name not in M.VIDEO_ONLY]
    return {"machine": machine, "cup": cup, "room": M.room_parts(), "zones": M.zone_parts()}


def to_a(shape):
    import cadquery as cq
    return shape.moved(cq.Location(cq.Vector(*(-M.MARK_A))))


def write_step(name: str, parts, path: Path):
    import cadquery as cq
    assy = cq.Assembly(name=name)
    for p in parts:
        c = p.color
        assy.add(to_a(p.shape), name=p.name, color=cq.Color(c[0], c[1], c[2], float(p.opacity)))
    if hasattr(assy, "export"):
        assy.export(str(path))
    else:
        assy.save(str(path), exportType="STEP")


def write_glb(gs: dict, path: Path):
    import trimesh
    scene = trimesh.Scene()
    base = scene.graph.base_frame
    root = "repowder"
    scene.graph.update(frame_from=base, frame_to=root, matrix=GLTF_FROM_A)
    for g, parts in gs.items():
        scene.graph.update(frame_from=root, frame_to=g, matrix=np.eye(4))
        for p in parts:
            mesh = M.tess(to_a(p.shape), max(p.tol, 0.3))
            if mesh is None or mesh.n_points == 0:
                continue
            tri = mesh.triangulate()
            faces = tri.faces.reshape(-1, 4)[:, 1:]
            tm = trimesh.Trimesh(np.asarray(tri.points, float), faces, process=False)
            rgba = [*[float(c) for c in p.color], float(p.opacity)]
            mat = trimesh.visual.material.PBRMaterial(name=p.name, baseColorFactor=rgba, metallicFactor=0.1,
                                                      roughnessFactor=0.6,
                                                      alphaMode="BLEND" if p.opacity < 1 else "OPAQUE")
            tm.visual = trimesh.visual.TextureVisuals(material=mat)
            scene.add_geometry(tm, node_name=p.name, geom_name=p.name, parent_node_name=g)
    path.write_bytes(scene.export(file_type="glb"))


def box_a(shape) -> list:
    bb = to_a(shape).BoundingBox()
    return [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]


def joints_a() -> dict:
    out = {}
    for name, j in M.joints().items():
        d = {"kind": j["kind"], "parts": list(j["parts"]), "parent": j.get("parent")}
        if j["kind"] == "hinge":
            d["point"] = [round(float(v), 3) for v in (np.asarray(j["point"], float) - M.MARK_A)]
            d["axis"] = [round(float(v), 6) for v in j["axis"]]
            d["deg"] = float(j["deg"])
        else:
            d["vec"] = [round(float(v), 3) for v in j["vec"]]
        out[name] = d
    return out


def derived_dims(d: dict) -> dict:
    """Entries older readers of repowder_dims.json look up, worked out from the ones dims.json now keeps."""
    tip = d["chamber.round_tip_x"]
    return {"chamber.round_c_x": {
        "value": round(tip["value"] - d["chamber.depth"]["value"] / 2, 3), "status": tip["status"],
        "source": "derived: chamber.round_tip_x - chamber.depth / 2 (dims.json keeps the tip since Jan 2 2027)",
        "open": True, "derived": True}}


def main():
    OUT.mkdir(exist_ok=True)
    gs = groups()
    for g, parts in gs.items():
        write_step(f"repowder_{g}", parts, OUT / f"repowder_{g}.step")
        print(f"repowder_{g}.step: {len(parts)} parts, {(OUT / f'repowder_{g}.step').stat().st_size / 1e6:.1f} MB")
    write_glb(gs, OUT / "repowder.glb")
    print(f"repowder.glb: {(OUT / 'repowder.glb').stat().st_size / 1e6:.1f} MB")
    try:
        rev = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=HERE, capture_output=True,
                             text=True).stdout.strip()
    except OSError:
        rev = ""
    dims = json.loads(M.DIMS_PATH.read_text())
    data = {
        "_about": "The AMAZEMET rePowder at BYU as PR 318's model draws it (vertical-lab/repowder/model.py), refined "
                  "with Audrey Christiansen's Dec 29 2026 readings and her Dec 30 answers. Lengths in mm; positions in Mark A's frame: the "
                  "floor (bare concrete) under the cone's axis, x to the operator's right, y back into the machine, "
                  "z up. See README.md here.",
        "built_from_commit": rev, "model_sha1": M._source_hash(),
        "frames": {
            "mark_a": "origin: the floor under the cone's axis; x right, y back (away from the operator), z up; mm",
            "model": "repowder/model.py's own: origin on the floor under the furnace axis, the same axes; mm",
            "model_from_mark_a": MODEL_FROM_A.round(6).tolist(),
            "mark_a_from_model": A_FROM_MODEL.round(6).tolist(),
            "gltf_from_mark_a": GLTF_FROM_A.tolist(),
            "gltf_note": "repowder.glb follows glTF: meters, +Y up, +Z towards the operator (Mark A's -y). Its root node "
                         "'repowder' carries gltf_from_mark_a, so glTF loaders that apply node transforms (three.js, "
                         "Blender, trimesh's Scene.dump) give glTF coordinates; the meshes inside are in Mark A's mm.",
        },
        "groups": {g: [p.name for p in ps] for g, ps in gs.items()},
        "parts": {p.name: {"group": g, "status": M.part_status(p.name), "color": [round(c, 3) for c in p.color],
                           "opacity": p.opacity, "box_mark_a": box_a(p.shape)}
                  for g, ps in gs.items() for p in ps},
        "joints": joints_a(),
        "named_points_mark_a": {
            "kf_face_center": [0.0, 0.0, M.KF_FACE],
            "furnace_axis_floor": [round(-float(M.MARK_A[0]), 3), 0.0, 0.0],
            "crucible_datum": [round(-float(M.MARK_A[0]), 3), 0.0, M.Z_CR],
            "lid_knob_ball": [round(float(v), 2) for v in (M.knob_centre() - M.MARK_A)],
            "chamber_underside": [0.0, 0.0, M.CH_BOTTOM],
            "touchscreen_wall_pivot": [round(float(v), 2) for v in (M.HMI_P0 - M.MARK_A)],
            "touchscreen_elbow": [round(float(v), 2) for v in (M.HMI_P1 - M.MARK_A)],
            "touchscreen_head_pivot": [round(float(v), 2) for v in (M.HMI_P2 - M.MARK_A)],
            "touchscreen_center": [round(float(v), 2) for v in (M.HMI_C - M.MARK_A)],
        },
        "dims": {**dims["dims"], **derived_dims(dims["dims"])}, "sources": dims["sources"],
    }
    (OUT / "repowder_dims.json").write_text(json.dumps(data, indent=1) + "\n")
    print("repowder_dims.json:", len(data["parts"]), "parts,", len(data["joints"]), "joints")
    for f in sorted(OUT.glob("repowder*")):
        print(f"  {f.name:24s} {hashlib.sha256(f.read_bytes()).hexdigest()[:16]}  {f.stat().st_size / 1e6:6.2f} MB")


if __name__ == "__main__":
    main()
