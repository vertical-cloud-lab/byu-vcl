#!/usr/bin/env python3
"""Cooks a scene record (lpbfvid/record.py) into the bundle that the Unreal build script reads.

    python unreal/cook.py RECORD_DIR BUNDLE_DIR [--look unreal/look.json] [--feature-angle 35] [--no-split-files]

RECORD_DIR holds index.json and data.npz, written by a stage-1 script run with LPBF_RECORD=... (the same record
blender/render_record.py reads). Nothing is added, moved or left out: every recorded actor becomes one Unreal
object with the same mesh, the same colour and the same world matrix on every frame, and the camera keeps its
recorded eye, focal point, up vector and vertical view angle on every frame.

BUNDLE_DIR gets
  meshes.glb     every distinct mesh once, with normals split at the feature angle (PR 318's own shading rule),
                 plus a calibration box the build script measures after import (ue/uemath.py)
  meshes/*.glb   the same meshes one per file (a fallback if the importer will not split meshes.glb)
  scene.json     objects, materials, visibility, opacity and colour keys, camera cuts, where the keys are
  anim.bin       float64, little-endian: transform keys and camera keys

Why objects are split. Unreal lights and shadows opaque surfaces properly and see-through ones only roughly, so a
part that fades in and then stays must not remain a see-through object for the rest of the video. Each recorded
actor therefore becomes up to two objects per mesh it ever carries: an opaque one, shown on the frames where the
record draws it at full opacity, and a see-through one, shown on the frames where the record draws it partly
transparent, with the recorded opacity. Exactly one of them is visible on any frame the record shows the actor.

Units: the record is millimetres, right-handed, z up. Keys are written in Unreal's frame (centimetres,
left-handed, z up; y is negated), see ue/uemath.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "ue"))
import uemath  # noqa: E402

F = np.diag([1.0, -1.0, 1.0])            # record axes -> Unreal axes (handedness)
MM_TO_CM = 0.1
XF_STRIDE = 16                           # frame, location 3, rotation 9 (row-major), scale 3
CAM_STRIDE = 15                          # frame, location 3, rotation 9, focal length (mm), vertical view angle (deg)
SENSOR_HEIGHT = 20.25                    # mm, with a 36 mm sensor width: 16:9


def lin(c):
    """sRGB 0-1 -> linear."""
    c = float(c)
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def at(frames, f):
    return int(np.searchsorted(frames, f, side="right")) - 1


# ----------------------------------------------------------------------------------------------------- meshes
def split_normals(v, f, angle):
    """Vertices, triangles and unit normals with vertices split wherever faces meet at more than `angle` degrees."""
    import pyvista as pv
    faces = np.hstack([np.full((len(f), 1), 3, np.int64), f.astype(np.int64)]).ravel()
    m = pv.PolyData(np.asarray(v, float), faces)
    m = m.compute_normals(cell_normals=False, point_normals=True, split_vertices=True, feature_angle=angle,
                          consistent_normals=False, auto_orient_normals=False)
    pts = np.asarray(m.points, np.float32)
    tri = np.asarray(m.faces, np.int64).reshape(-1, 4)[:, 1:].astype(np.uint32)
    n = np.asarray(m.point_data["Normals"], np.float32)
    ln = np.linalg.norm(n, axis=1)
    bad = ~np.isfinite(ln) | (ln < 1e-6)
    n[bad] = (0.0, 0.0, 1.0)
    ln[bad] = 1.0
    n /= ln[:, None]
    return pts, tri, n


def octahedra(points, r):
    """A point cloud as small octahedra of radius r (the record's powder and sparks are drawn as dots)."""
    p = np.asarray(points, np.float32)
    off = np.array([[r, 0, 0], [-r, 0, 0], [0, r, 0], [0, -r, 0], [0, 0, r], [0, 0, -r]], np.float32)
    tri = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]], np.int32)
    v = (p[:, None, :] + off[None, :, :]).reshape(-1, 3)
    f = (tri[None, :, :] + (np.arange(len(p), dtype=np.int32) * 6)[:, None, None]).reshape(-1, 3)
    return v, f


def to_gltf(v):
    """Record axes (z up, mm) -> glTF axes (y up, metres): a rotation, so triangles keep their winding."""
    v = np.asarray(v, np.float32)
    return np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]).astype(np.float32)


def write_glb(path, meshes):
    """meshes: [(name, positions mm, triangles, normals)] -> one .glb, one node and one mesh per entry."""
    chunks, views, accessors, gmeshes, nodes = [], [], [], [], []
    offset = 0

    def view(arr, target):
        nonlocal offset
        b = arr.tobytes()
        pad = (-len(b)) % 4
        views.append(dict(buffer=0, byteOffset=offset, byteLength=len(b), target=target))
        chunks.append(b + b"\0" * pad)
        offset += len(b) + pad
        return len(views) - 1

    for name, v, f, n in meshes:
        pos = (to_gltf(v) * 0.001).astype("<f4")
        nrm = to_gltf(n).astype("<f4")
        idx = np.asarray(f, "<u4").ravel()
        a0 = len(accessors)
        accessors.append(dict(bufferView=view(pos, 34962), componentType=5126, count=len(pos), type="VEC3",
                              min=[float(x) for x in pos.min(0)], max=[float(x) for x in pos.max(0)]))
        accessors.append(dict(bufferView=view(nrm, 34962), componentType=5126, count=len(nrm), type="VEC3"))
        accessors.append(dict(bufferView=view(idx, 34963), componentType=5125, count=len(idx), type="SCALAR"))
        gmeshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=a0, NORMAL=a0 + 1), indices=a0 + 2,
                                                        mode=4)]))
        nodes.append(dict(name=name, mesh=len(gmeshes) - 1))
    doc = dict(asset=dict(version="2.0", generator="byu-vcl lpbf-videos/unreal/cook.py"), scene=0,
               scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=gmeshes, accessors=accessors,
               bufferViews=views, buffers=[dict(byteLength=offset)])
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    binary = b"".join(chunks)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(binary)))
        fh.write(struct.pack("<I4s", len(js), b"JSON"))
        fh.write(js)
        fh.write(struct.pack("<I4s", len(binary), b"BIN\0"))
        fh.write(binary)


def calibration_box():
    x, y, z = uemath.CALIB_MM
    v = np.array([[0, 0, 0], [x, 0, 0], [x, y, 0], [0, y, 0], [0, 0, z], [x, 0, z], [x, y, z], [0, y, z]], np.float32)
    f = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                  [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], np.int32)
    return v, f


# ------------------------------------------------------------------------------------------------- transforms
def decompose(M):
    """(n, 4, 4) record matrices -> ideal Unreal keys: location (n, 3) cm, rotation (n, 9), scale (n, 3).

    M = T R S with S diagonal: a matrix with shear would not survive as an Unreal transform, so shear is measured
    and returned as the worst off-diagonal of R^T R for the caller to report."""
    M = np.asarray(M, float).reshape(-1, 4, 4)
    L = M[:, :3, :3]
    s = np.linalg.norm(L, axis=1)                             # column lengths
    s = np.where(s < 1e-12, 1e-12, s)
    R = L / s[:, None, :]
    det = np.linalg.det(R)
    neg = det < 0                                             # mirrored: flip the local x axis, negative x scale
    R[neg, :, 0] *= -1.0
    s[neg, 0] *= -1.0
    shear = float(np.abs(np.einsum("nij,nik->njk", R, R) - np.eye(3)).max()) if len(R) else 0.0
    Rue = F[None] @ R @ F[None]
    loc = (M[:, :3, 3] * MM_TO_CM) @ F
    return loc, Rue.reshape(-1, 9), s, shear


def camera_keys(cam):
    """Record camera rows [frame, eye, focal point, up, view angle] -> (n, CAM_STRIDE) keys in Unreal's frame.

    Unreal's camera looks along its local +X with +Y to the right and +Z up."""
    out = np.zeros((len(cam), CAM_STRIDE))
    for i, c in enumerate(cam):
        eye, foc, up = c[1:4] @ F, c[4:7] @ F, c[7:10] @ F
        fwd = foc - eye
        fwd /= np.linalg.norm(fwd)
        right = np.cross(up, fwd)
        if np.linalg.norm(right) < 1e-9:                      # looking along the up vector: any right will do
            right = np.cross([0.0, 1.0, 0.0] if abs(fwd[1]) < 0.9 else [1.0, 0.0, 0.0], fwd)
        right /= np.linalg.norm(right)
        upv = np.cross(fwd, right)
        R = np.column_stack([fwd, right, upv])
        out[i, 0] = c[0]
        out[i, 1:4] = eye * MM_TO_CM
        out[i, 4:13] = R.ravel()
        out[i, 13] = uemath.focal_length(float(c[10]), SENSOR_HEIGHT)
        out[i, 14] = float(c[10])
    return out


def find_cuts(cam, n_frames):
    """Frames where the camera jumps instead of moving: a step far larger than the steps on either side of it.

    Each cut starts a new shot in the Level Sequence, so the renderer drops its history there instead of smearing
    the old view into the new one."""
    cuts = [0]
    f = cam[:, 0].astype(int)
    eye, foc = cam[:, 1:4], cam[:, 4:7]
    d = np.linalg.norm(np.diff(eye, axis=0), axis=1) + np.linalg.norm(np.diff(foc, axis=0), axis=1)
    for i in range(len(d)):
        before = d[i - 1] if i > 0 else 0.0
        after = d[i + 1] if i + 1 < len(d) else 0.0
        if d[i] > 150.0 and d[i] > 6.0 * max(before, after, 1.0):
            cuts.append(int(f[i + 1]))
    return sorted(set(c for c in cuts if 0 <= c < n_frames))


# ---------------------------------------------------------------------------------------------------- objects
def runs(steps, n_frames):
    """[(frame, value)] -> [(start, end, value)] covering 0..n_frames (end exclusive); before the first step: None."""
    out = []
    steps = sorted(steps, key=lambda s: s[0])
    if not steps or steps[0][0] > 0:
        out.append((0, steps[0][0] if steps else n_frames, None))
    for i, s in enumerate(steps):
        end = steps[i + 1][0] if i + 1 < len(steps) else n_frames
        if end > s[0]:
            out.append((s[0], end, s[1]))
    return out


def vis_keys(ranges, n_frames):
    """Visible [start, end) ranges -> [[frame, 0 or 1]] starting at frame 0, merged."""
    ranges = sorted(ranges)
    merged = []
    for a, b in ranges:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    keys = []
    if not merged or merged[0][0] > 0:
        keys.append([0, 0])
    for a, b in merged:
        keys.append([a, 1])
        if b < n_frames:
            keys.append([b, 0])
    return keys


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("record")
    ap.add_argument("bundle")
    ap.add_argument("--look", default=str(HERE / "look.json"))
    ap.add_argument("--feature-angle", type=float, default=35.0)
    ap.add_argument("--no-split-files", action="store_true", help="skip meshes/*.glb")
    ap.add_argument("--point-mm", type=float, default=None, help="radius of a drawn point (default: from look.json)")
    a = ap.parse_args()

    rec, out = Path(a.record), Path(a.bundle)
    idx = json.loads((rec / "index.json").read_text())
    D = np.load(rec / "data.npz")
    look = json.loads(Path(a.look).read_text())
    N = int(idx["n_frames"])
    out.mkdir(parents=True, exist_ok=True)

    GF = {int(k[1:-1]): np.asarray(D[k]) for k in D.files if k[0] == "g" and k.endswith("f")}
    GM = {int(k[1:-1]): np.asarray(D[k], float).reshape(-1, 4, 4) for k in D.files if k[0] == "g" and k.endswith("m")}
    CAM = np.asarray(D["cam"], float)

    anim: list[np.ndarray] = []
    cursor = 0

    starts: dict[int, np.ndarray] = {}

    def push(arr):
        nonlocal cursor
        arr = np.asarray(arr, "<f8").ravel()
        anim.append(arr)
        starts[cursor] = arr
        cursor += len(arr)
        return cursor - len(arr)

    def anim_at(offset, n):
        return starts[offset][:n]

    # ---- transform key sets, one per distinct group timeline
    xf_sets: dict[tuple, int] = {}
    xf_meta: list[dict] = []
    worst_shear = 0.0

    def xf_set(groups):
        nonlocal worst_shear
        key = tuple((int(f), int(g)) for f, g in groups)
        if key in xf_sets:
            return xf_sets[key]
        frames, mats = [], []
        for i, (f0, g) in enumerate(key):
            f1 = key[i + 1][0] if i + 1 < len(key) else N
            if g not in GF:
                continue
            gf, gm = GF[g], GM[g]
            j = max(at(gf, f0), 0)
            frames.append(max(f0, 0) if i else 0)
            mats.append(gm[j])
            for jj in range(j + 1, len(gf)):
                if gf[jj] >= f1:
                    break
                if gf[jj] > f0:
                    frames.append(int(gf[jj]))
                    mats.append(gm[jj])
        if not frames:
            frames, mats = [0], [np.eye(4)]
        loc, rot, scale, shear = decompose(np.asarray(mats))
        worst_shear = max(worst_shear, shear)
        keys = np.column_stack([np.asarray(frames, float), loc, rot, scale])
        # drop keys that repeat the one before
        keep = np.ones(len(keys), bool)
        keep[1:] = np.abs(np.diff(keys[:, 1:], axis=0)).max(axis=1) > 1e-9
        keys = keys[keep]
        xf_meta.append(dict(offset=push(keys), count=int(len(keys))))
        xf_sets[key] = len(xf_meta) - 1
        return xf_sets[key]

    # ---- meshes, distinct by content
    mesh_of_hash: dict[str, str] = {}
    mesh_name: dict[tuple, str] = {}        # (record mesh k, kind, point radius) -> glb mesh name
    glb: list[tuple] = []
    mesh_box: dict[str, tuple] = {}         # glb mesh name -> (min, max) in the mesh's own frame, mm
    point_mm = a.point_mm if a.point_mm is not None else float(look.get("point_radius_mm", 0.8))

    def mesh(k, kind, point_size):
        r = round(point_mm * max(point_size, 1.0) / 5.0, 3) if kind == "points" else 0.0
        key = (k, kind, r)
        if key in mesh_name:
            return mesh_name[key]
        v, f = np.asarray(D[f"m{k}v"], np.float32), np.asarray(D[f"m{k}f"], np.int32)
        if kind == "points":
            if len(v) == 0:
                mesh_name[key] = None
                return None
            v, f = octahedra(v, r)
        if len(f) == 0 or len(v) == 0:
            mesh_name[key] = None
            return None
        h = hashlib.sha1(v.tobytes() + f.tobytes()).hexdigest()
        if h not in mesh_of_hash:
            pts, tri, nrm = split_normals(v, f, 180.0 if kind == "points" else a.feature_angle)
            if len(tri) == 0:
                mesh_of_hash[h] = None
            else:
                mesh_of_hash[h] = f"m{len(glb):05d}"
                glb.append((mesh_of_hash[h], pts, tri, nrm))
                mesh_box[mesh_of_hash[h]] = (pts.min(0).astype(float), pts.max(0).astype(float))
        mesh_name[key] = mesh_of_hash[h]
        return mesh_name[key]

    # ---- materials, distinct by value
    mat_ids: dict[tuple, int] = {}
    materials: list[dict] = []
    metal_words = tuple(look["metal_words"])
    emissive_keys = set(look["emissive_keys"])
    opacity_scale = look["opacity_scale"]
    smooth_keys = set(look["smooth_keys"])

    def surface(actor):
        """roughness, metallic, emissive strength and the hint's material key, as blender/render_record.py derives
        them, except that only the keys PR 441 really makes emissive glow (its emissiveIntensity is 1 for all)."""
        h = actor.get("hint") or {}
        s = min(1.0, math.sqrt(max(actor.get("specular", 0.0), 0.0) / 0.30))
        rough = h.get("rough", 0.78 - 0.42 * s)
        metal = h.get("metal", 0.0)
        key = h.get("mat", "")
        if not h and s > 0.75 and any(w in actor["name"].lower() for w in metal_words):
            metal = 0.85
        emit = 0.0
        if h:
            if key in emissive_keys:
                emit = float(h.get("emit", 1.0))
        elif actor.get("ambient", 0.0) >= 0.7:
            emit = 1.0
        if key in smooth_keys:
            rough = 0.08
        return float(min(0.95, max(0.08, rough))), float(metal), float(emit), key

    def material(kind, color, rough, metal, emit, key, opacity):
        t = (kind, tuple(round(lin(c), 5) for c in color), round(rough, 3), round(metal, 3), round(emit, 3),
             key if kind == "translucent" else "", None if opacity is None else round(opacity, 4))
        if t not in mat_ids:
            mat_ids[t] = len(materials)
            materials.append(dict(id=len(materials), kind=kind, color=list(t[1]), roughness=t[2], metallic=t[3],
                                  emissive=t[4], key=key, opacity=t[6]))
        return mat_ids[t]

    # ---- objects
    objects: list[dict] = []
    skipped = dict(never_shown=0, no_mesh=0)
    n_dyn_color = 0
    for actor in idx["actors"]:
        kind = actor.get("kind", "mesh")
        if not actor["meshes"] or not actor["vis"]:
            skipped["no_mesh" if not actor["meshes"] else "never_shown"] += 1
            continue
        rough, metal, emit, key = surface(actor)
        scale_op = float(opacity_scale.get(key, 1.0))
        # the state on every run of frames: (visible, opacity)
        vruns = runs([(v[0], (bool(v[1]), float(v[2]))) for v in actor["vis"]], N)
        mruns = runs([(m[0], int(m[1])) for m in actor["meshes"]], N)
        colors = sorted(actor.get("colors") or [], key=lambda c: c[0])
        first_shown = next((s for s, e, st in vruns if st and st[0] and st[1] > 0.02), None)
        if first_shown is None:
            skipped["never_shown"] += 1
            continue
        base_color = list(actor["color"])
        dyn_color = None
        if colors:
            before = [c for c in colors if c[0] <= first_shown]
            if before:
                base_color = list(before[-1][1:4])
            later = [c for c in colors if c[0] > first_shown]
            if later:
                dyn_color = [[int(first_shown), *[lin(x) for x in base_color]]] + \
                            [[int(c[0]), *[lin(x) for x in c[1:4]]] for c in later]
                n_dyn_color += 1
        xf = xf_set(actor.get("groups") or [[0, 0]])
        for ms, me, k in mruns:
            if k is None:
                continue
            name = mesh(k, kind, float(actor.get("point_size", 5.0)))
            if name is None:
                continue
            opaque, clear, op_steps = [], [], []
            for vs, ve, st in vruns:
                s0, e0 = max(vs, ms), min(ve, me)
                if e0 <= s0 or not st or not st[0] or st[1] <= 0.02:
                    continue
                if st[1] >= 0.999:
                    opaque.append((s0, e0))
                else:
                    clear.append((s0, e0))
                    op_steps.append((s0, min(1.0, st[1] * scale_op)))
            label = actor["name"]
            if opaque:
                objects.append(dict(label=label, mesh=name, kind="opaque", xf=xf, vis=vis_keys(opaque, N),
                                    mat=material("opaque", base_color, rough, metal, emit, key, None),
                                    color=dyn_color))
            if clear:
                values = sorted(set(round(v, 4) for _, v in op_steps))
                o = dict(label=label, mesh=name, kind="translucent", xf=xf, vis=vis_keys(clear, N), color=dyn_color)
                if len(values) == 1:
                    o["mat"] = material("translucent", base_color, rough, metal, emit, key, values[0])
                    o["opacity"] = None
                else:
                    # keys that read as steps under linear interpolation: hold the old value up to the frame before
                    o["mat"] = material("translucent", base_color, rough, metal, emit, key, None)
                    keys, last = [], None
                    for f0, v in op_steps:
                        if last is not None and f0 - 1 > last[0] and abs(v - last[1]) > 1e-6:
                            keys.append([f0 - 1, last[1]])
                        if last is None or abs(v - last[1]) > 1e-6 or not keys:
                            keys.append([f0, round(v, 4)])
                        last = (f0, v)
                    o["opacity"] = keys
                objects.append(o)
    for i, o in enumerate(objects):
        o["id"] = i
        o["static"] = xf_meta[o["xf"]]["count"] == 1
        if all(v[1] == 1 for v in o["vis"]) and len(o["vis"]) == 1:
            o["vis"] = None                                    # shown on every frame: no visibility track

    # ---- where the scene is: the box around every object at its first key (Unreal's frame, cm), for the ground
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for o in objects:
        m = xf_meta[o["xf"]]
        k = anim_at(m["offset"], XF_STRIDE)
        a0, a1 = mesh_box[o["mesh"]]
        corners = np.array([[x, y, z] for x in (a0[0], a1[0]) for y in (a0[1], a1[1]) for z in (a0[2], a1[2])])
        q = corners @ F * MM_TO_CM                                   # mesh-local, ideal frame
        w = (q * k[13:16]) @ k[4:13].reshape(3, 3).T + k[1:4]
        lo, hi = np.minimum(lo, w.min(0)), np.maximum(hi, w.max(0))
    bounds = dict(min=[float(v) for v in lo], max=[float(v) for v in hi]) if objects else None

    # ---- camera
    cam = camera_keys(CAM)
    cam_offset = push(cam)
    cuts = find_cuts(CAM, N)

    # ---- write
    cv, cf = calibration_box()
    cp, ct, cn = split_normals(cv, cf, 35.0)
    glb_all = [("calib", cp, ct, cn)] + glb
    write_glb(out / "meshes.glb", glb_all)
    if not a.no_split_files:
        (out / "meshes").mkdir(exist_ok=True)
        for m in glb_all:
            write_glb(out / "meshes" / f"{m[0]}.glb", [m])
    data = np.concatenate(anim) if anim else np.zeros(0)
    (out / "anim.bin").write_bytes(data.astype("<f8").tobytes())
    tris = int(sum(len(m[2]) for m in glb))
    scene = dict(
        name=idx["name"], fps=idx["fps"], size=idx["size"], n_frames=N, background=idx.get("background") or "#eef1f4",
        units="keys: cm, left-handed, z up (Unreal); see ue/uemath.py", sensor=[SENSOR_HEIGHT * 16 / 9, SENSOR_HEIGHT],
        xf_stride=XF_STRIDE, cam_stride=CAM_STRIDE, calib=dict(mesh="calib", ideal=list(uemath.CALIB_IDEAL)),
        meshes=[m[0] for m in glb], triangles=tris, materials=materials, xf=xf_meta, objects=objects,
        camera=dict(offset=cam_offset, count=int(len(cam))), cuts=cuts, bounds=bounds, look=look,
    )
    (out / "scene.json").write_text(json.dumps(scene, separators=(",", ":")))
    n_op = sum(1 for o in objects if o["kind"] == "opaque")
    n_moving = sum(1 for o in objects if not o["static"])
    print(f"cook: {out}: {N} frames, {len(objects)} objects ({n_op} opaque, {len(objects) - n_op} see-through, "
          f"{n_moving} moving, {n_dyn_color} with colour keys), {len(glb)} meshes, {tris} triangles, "
          f"{len(materials)} materials, {len(xf_meta)} transform sets, {sum(x['count'] for x in xf_meta)} transform keys, "
          f"{len(cam)} camera keys, cuts at {cuts}; skipped {skipped}; "
          f"glb {(out / 'meshes.glb').stat().st_size / 1e6:.1f} MB, anim {(out / 'anim.bin').stat().st_size / 1e6:.1f} MB",
          flush=True)
    if worst_shear > 1e-3:
        print(f"cook: WARNING: a recorded matrix has shear ({worst_shear:.4f}); Unreal transforms cannot hold it", flush=True)


if __name__ == "__main__":
    main()
