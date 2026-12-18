#!/usr/bin/env python3
"""Cooks a scene record (lpbfvid/record.py) into the bundle that the Unreal build script reads.

    python unreal/cook.py RECORD_DIR BUNDLE_DIR [--look unreal/look.json] [--feature-angle 35] [--no-split-files]

RECORD_DIR holds index.json and data.npz, written by a stage-1 script run with LPBF_RECORD=... (the same record
blender/render_record.py reads). Nothing is added, moved or left out: every recorded actor becomes one Unreal
object with the same mesh, the same colour and the same world matrix on every frame, and the camera keeps its
recorded eye, focal point, up vector and vertical view angle on every frame.

BUNDLE_DIR gets
  meshes.glb     every distinct mesh once, with normals split at the feature angle (PR 318's own shading rule),
                 plus a calibration box the build script measures after import (ue/uemath.py); a recorded
                 point cloud (powder, spray) becomes one small tetrahedron per point
  meshes/*.glb   the same meshes one per file (a fallback if the importer will not split meshes.glb)
  scene.json     objects, materials, visibility, opacity and colour keys, camera cuts, where the keys are
  anim.bin       float64, little-endian: transform keys and camera keys

Why objects are split. Unreal lights and shadows opaque surfaces properly and see-through ones only roughly, so a
part that fades in and then stays must not remain a see-through object for the rest of the video. Each recorded
actor therefore becomes up to two objects per mesh it ever carries: an opaque one, shown on the frames where the
record draws it at full opacity, and a see-through one, shown on the frames where the record draws it partly
transparent, with the recorded opacity. Exactly one of them is visible on any frame the record shows the actor.

Meshes that change. Some recorded actors get a new mesh on many frames with the same triangles and moved
vertices: PR 318's multi-doser is drawn as one merged mesh per colour, and its carousel, gate and slide move inside
those meshes. Sending every version would be 130 million triangles for video 4's powder half. Instead each such mesh
is cut into its connected pieces, and every piece whose vertices move as one rigid body (to 0.02 mm, on every
version) becomes its own object with that motion as transform keys. Pieces that share a motion are kept together.
What really deforms (the powder pool, the melt track) stays a sequence of meshes, shown one at a time.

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


def grains(points, r):
    """A point cloud as small tetrahedra of radius r: the record draws powder and spray as dots a few pixels
    across, and four faces are enough for a grain that small."""
    p = np.asarray(points, np.float32)
    k = r / np.sqrt(3.0)
    off = np.array([[k, k, k], [k, -k, -k], [-k, k, -k], [-k, -k, k]], np.float32)
    tri = np.array([[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]], np.int32)
    v = (p[:, None, :] + off[None, :, :]).reshape(-1, 3)
    f = (tri[None, :, :] + (np.arange(len(p), dtype=np.int32) * 4)[:, None, None]).reshape(-1, 3)
    return v, f


def rigid_groups(vs, f, tol=0.02):
    """Cut a mesh that moves from version to version into rigid bodies.

    vs: (V, n, 3) vertices of V versions that share the triangles f. -> (groups, loose): groups is a list of
    (vertex ids, (V, 4, 4) matrices) with version k = matrix k applied to version 0, each matching every vertex of
    the group to `tol` mm on every version; loose is the ids of the vertices that fit no rigid motion."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    V, n = vs.shape[0], vs.shape[1]
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    g = coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), shape=(n, n))
    nc, lab = connected_components(g, directed=False)
    order = np.argsort(lab, kind="stable")
    bounds = np.searchsorted(lab[order], np.arange(nc + 1))
    comps = sorted((order[bounds[c]:bounds[c + 1]] for c in range(nc)), key=len, reverse=True)
    models: list[list] = []                       # [R (V, 3, 3), t (V, 3), [vertex ids]]
    loose = []

    def residual(R, t, ids):
        A = vs[0, ids].astype(float)
        worst = 0.0
        for a0 in range(0, V, 64):                # in slabs, to bound memory
            B = vs[a0:a0 + 64][:, ids].astype(float)
            P = np.einsum("vij,mj->vmi", R[a0:a0 + 64], A) + t[a0:a0 + 64, None, :]
            worst = max(worst, float(np.abs(P - B).max()))
            if worst > tol:
                break
        return worst

    for ids in comps:
        hit = None
        for m in models:
            if residual(m[0], m[1], ids[:: max(1, len(ids) // 200)]) <= tol and residual(m[0], m[1], ids) <= tol:
                hit = m
                break
        if hit is not None:
            hit[2].append(ids)
            continue
        A = vs[0, ids].astype(float)
        ca = A.mean(0)
        A0 = A - ca
        R = np.zeros((V, 3, 3))
        t = np.zeros((V, 3))
        for a0 in range(0, V, 64):
            B = vs[a0:a0 + 64][:, ids].astype(float)
            cb = B.mean(1)
            H = np.einsum("mi,vmj->vij", A0, B - cb[:, None, :])
            U, _, Vt = np.linalg.svd(H)
            Vm = Vt.transpose(0, 2, 1)
            d = np.sign(np.linalg.det(Vm @ U.transpose(0, 2, 1)))
            D = np.zeros((len(B), 3, 3))
            D[:, 0, 0] = D[:, 1, 1] = 1.0
            D[:, 2, 2] = d
            Rk = Vm @ D @ U.transpose(0, 2, 1)
            R[a0:a0 + 64] = Rk
            t[a0:a0 + 64] = cb - np.einsum("vij,j->vi", Rk, ca)
        if residual(R, t, ids) <= tol:
            models.append([R, t, [ids]])
        else:
            loose.append(ids)
    groups = []
    for R, t, parts in models:
        M = np.tile(np.eye(4), (V, 1, 1))
        M[:, :3, :3] = R
        M[:, :3, 3] = t
        groups.append((np.sort(np.concatenate(parts)), M))
    return groups, (np.sort(np.concatenate(loose)) if loose else np.zeros(0, np.int64))


def submesh(v, f, ids):
    """The vertices `ids` of a mesh and the triangles that lie wholly in them, re-indexed."""
    remap = np.full(len(v), -1, np.int64)
    remap[ids] = np.arange(len(ids))
    keep = (remap[f] >= 0).all(axis=1)
    return v[ids], remap[f[keep]].astype(np.int32)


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
    reach = np.linalg.norm(foc - eye, axis=1)                 # how far the camera stands from what it looks at
    for i in range(len(d)):
        before = d[i - 1] if i > 0 else 0.0
        after = d[i + 1] if i + 1 < len(d) else 0.0
        scale = max(min(reach[i], reach[i + 1]), 1.0)
        # a jump: more than 8 % of the viewing distance in one frame, and six times the steps around it
        if d[i] > 0.08 * scale and d[i] > 6.0 * max(before, after, 0.002 * scale):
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
    ap.add_argument("--rigid-min", type=int, default=3, help="actors with at least this many mesh versions are cut "
                                                             "into rigid pieces where their vertices allow it")
    ap.add_argument("--rigid-tol", type=float, default=0.02, help="mm: how closely a piece must follow a rigid motion")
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

    def xf_set(groups, local=None):
        """The transform keys of an actor that follows the record's groups `groups` ([[frame, group id]]).
        local = (frames, (n, 4, 4) matrices, tag): a further motion inside the actor's own frame, stepped at
        those frames (a rigid piece of a mesh that changes), applied before the group's matrix."""
        nonlocal worst_shear
        key = tuple((int(f), int(g)) for f, g in groups)
        full_key = key if local is None else (key, local[2])
        if full_key in xf_sets:
            return xf_sets[full_key]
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
        if local is not None:
            lf, lm = np.asarray(local[0]), np.asarray(local[1], float)
            gfr, gms = np.asarray(frames), np.asarray(mats, float)
            allf = sorted(set(frames) | set(int(x) for x in lf))
            mats = [gms[max(at(gfr, f), 0)] @ lm[max(at(lf, f), 0)] for f in allf]
            frames = allf
        loc, rot, scale, shear = decompose(np.asarray(mats))
        worst_shear = max(worst_shear, shear)
        keys = np.column_stack([np.asarray(frames, float), loc, rot, scale])
        # drop keys that repeat the one before
        keep = np.ones(len(keys), bool)
        keep[1:] = np.abs(np.diff(keys[:, 1:], axis=0)).max(axis=1) > 1e-9
        keys = keys[keep]
        xf_meta.append(dict(offset=push(keys), count=int(len(keys))))
        xf_sets[full_key] = len(xf_meta) - 1
        return xf_sets[full_key]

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
            v, f = grains(v, r)
        mesh_name[key] = mesh_arrays(v, f, 180.0 if kind == "points" else a.feature_angle)
        return mesh_name[key]

    def mesh_arrays(v, f, angle=None):
        """A glb mesh name for these vertices and triangles (None if there is nothing to draw); equal meshes share one."""
        if len(f) == 0 or len(v) == 0:
            return None
        v, f = np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.int32)
        h = hashlib.sha1(v.tobytes() + f.tobytes()).hexdigest()
        if h not in mesh_of_hash:
            pts, tri, nrm = split_normals(v, f, a.feature_angle if angle is None else angle)
            if len(tri) == 0:
                mesh_of_hash[h] = None
            else:
                mesh_of_hash[h] = f"m{len(glb):05d}"
                glb.append((mesh_of_hash[h], pts, tri, nrm))
                mesh_box[mesh_of_hash[h]] = (pts.min(0).astype(float), pts.max(0).astype(float))
        return mesh_of_hash[h]

    # ---- materials, distinct by value
    mat_ids: dict[tuple, int] = {}
    materials: list[dict] = []
    metal_words = tuple(look["metal_words"])
    room_glow = {k: set(v) for k, v in look["glow_only"].items()}       # actor-name prefix -> the keys that glow
    opacity_scale = look["opacity_scale"]
    smooth_keys = set(look["smooth_keys"])

    def surface(actor):
        """roughness, metallic, emissive strength and the hint's material key, as blender/render_record.py derives
        them, with one exception. The room's hints carry PR 441's emissiveIntensity, which is 1 for every material
        there, lit or not (its emissive colour is black for all but two). So for the room, only the keys look.json
        lists glow; every other hint's `emit` is used as it is (the melt, the laser beam and its spot)."""
        h = actor.get("hint") or {}
        s = min(1.0, math.sqrt(max(actor.get("specular", 0.0), 0.0) / 0.30))
        rough = h.get("rough", 0.78 - 0.42 * s)
        metal = h.get("metal", 0.0)
        key = h.get("mat", "")
        if not h and s > 0.75 and any(w in actor["name"].lower() for w in metal_words):
            metal = 0.85
        emit = 0.0
        if h:
            emit = float(h.get("emit", 0.0))
            for prefix, keys in room_glow.items():
                if actor["name"].startswith(prefix) and key not in keys:
                    emit = 0.0
        elif actor.get("ambient", 0.0) >= 0.7:
            emit = 1.0
        if key in smooth_keys:
            rough = 0.08
        return float(min(0.95, max(0.08, rough))), float(metal), float(emit), key

    def material(kind, color, rough, metal, emit, key, opacity, linear=None):
        """linear: a colour already in linear values (one step of an actor's colour keys), used instead of `color`."""
        col = tuple(round(float(c), 5) for c in linear) if linear is not None else tuple(round(lin(c), 5) for c in color)
        t = (kind, col, round(rough, 3), round(metal, 3), round(emit, 3),
             key if kind == "translucent" else "", None if opacity is None else round(opacity, 4))
        if t not in mat_ids:
            mat_ids[t] = len(materials)
            materials.append(dict(id=len(materials), kind=kind, color=list(t[1]), roughness=t[2], metallic=t[3],
                                  emissive=t[4], key=key, opacity=t[6]))
        return mat_ids[t]

    # ---- objects
    objects: list[dict] = []
    split_stats: list[tuple] = []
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
                # keys that read as steps under linear interpolation: the old colour is held to the frame before
                steps = [[int(first_shown), *[lin(x) for x in base_color]]] + \
                        [[int(c[0]), *[lin(x) for x in c[1:4]]] for c in later]
                dyn_color = [steps[0]]
                for prev, cur in zip(steps[:-1], steps[1:]):
                    if cur[0] - 1 > prev[0]:
                        dyn_color.append([cur[0] - 1, *prev[1:]])
                    dyn_color.append(cur)
                n_dyn_color += 1
        groups_tl = actor.get("groups") or [[0, 0]]
        xf = xf_set(groups_tl)
        # pieces: [(xf set, [(start, end, glb mesh name)])]. Normally one piece, the actor's own mesh versions.
        pieces = None
        versions = [m for m in actor["meshes"]]
        if kind == "mesh" and len(versions) >= a.rigid_min:
            ks = [int(m[1]) for m in versions]
            f0 = np.asarray(D[f"m{ks[0]}f"], np.int32)
            n0 = len(D[f"m{ks[0]}v"])
            if len(f0) and all(len(D[f"m{k}v"]) == n0 and np.array_equal(D[f"m{k}f"], f0) for k in ks[1:]):
                vs = np.stack([np.asarray(D[f"m{k}v"], np.float32) for k in ks])
                rgroups, loose = rigid_groups(vs, f0, a.rigid_tol)
                vframes = [int(m[0]) for m in versions]
                life = [(int(versions[0][0]), N)]
                pieces = []
                for gi, (ids, mats) in enumerate(rgroups):
                    sv, sf = submesh(vs[0], f0, ids)
                    nm = mesh_arrays(sv, sf)
                    if nm is None:
                        continue
                    still = bool(np.abs(mats - np.eye(4)).max() < 1e-9)
                    pxf = xf if still else xf_set(groups_tl, (vframes, mats, (actor["name"], gi)))
                    pieces.append((pxf, [(life[0][0], N, nm)], gi))
                if len(loose):
                    runs_ = []
                    for (ms, me, k), vk in zip([r for r in mruns if r[2] is not None], vs):
                        sv, sf = submesh(vk, f0, loose)
                        runs_.append((ms, me, mesh_arrays(sv, sf)))
                    pieces.append((xf, runs_, "loose"))
                split_stats.append((actor["name"], len(versions), len(rgroups), int(len(loose)), n0))
        if pieces is None:
            pieces = [(xf, [(ms, me, None if k is None else mesh(k, kind, float(actor.get("point_size", 5.0))))
                            for ms, me, k in mruns], None)]
        for xf, ms, me, name, piece in [(pxf, r[0], r[1], r[2], tag) for pxf, rr, tag in pieces for r in rr]:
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
            obj_color = None
            if dyn_color:                     # only the colour keys that fall in this object's own frames
                inside = [c for c in dyn_color if ms <= c[0] < me]
                before_ = [c for c in dyn_color if c[0] < ms]
                obj_color = ([[int(ms), *before_[-1][1:]]] if before_ and (not inside or inside[0][0] > ms) else []) + inside
                if len(obj_color) <= 1:       # one colour throughout: a plain material
                    static_color = obj_color[0][1:] if obj_color else None
                    obj_color = None
                else:
                    static_color = None
            else:
                static_color = None
            if opaque:
                objects.append(dict(label=label, mesh=name, kind="opaque", xf=xf, vis=vis_keys(opaque, N),
                                    mat=material("opaque", base_color, rough, metal, emit, key, None, static_color),
                                    color=obj_color, piece=piece))
            if clear:
                values = sorted(set(round(v, 4) for _, v in op_steps))
                o = dict(label=label, mesh=name, kind="translucent", xf=xf, vis=vis_keys(clear, N), color=obj_color,
                         piece=piece)
                if len(values) == 1:
                    o["mat"] = material("translucent", base_color, rough, metal, emit, key, values[0], static_color)
                    o["opacity"] = None
                else:
                    # keys that read as steps under linear interpolation: hold the old value up to the frame before
                    o["mat"] = material("translucent", base_color, rough, metal, emit, key, None, static_color)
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
    for name, nv, ng, nl, n0 in split_stats:
        print(f"cook:   '{name}': {nv} mesh versions of {n0} vertices -> {ng} rigid pieces with keys"
              + (f", {nl} vertices still change shape (kept as {nv} meshes)" if nl else ""), flush=True)
    if worst_shear > 1e-3:
        print(f"cook: WARNING: a recorded matrix has shear ({worst_shear:.4f}); Unreal transforms cannot hold it", flush=True)


if __name__ == "__main__":
    main()
