#!/usr/bin/env python3
"""Checks a cooked bundle against the record it came from, without Unreal.

    python unreal/check.py RECORD_DIR BUNDLE_DIR [--samples 400]

There is no Unreal on a GitHub runner, so this replays what the Unreal build script will do, with the same
plain-Python maths it uses (ue/uemath.py), and compares the result with the record:

  1. Geometry and motion. For sampled objects and frames, mesh vertices are read back from meshes.glb, pushed
     through a mesh importer (the expected one, then four others that permute, mirror or rescale the axes), and
     placed with the object's key as the build script would place it: calibration read off the imported
     calibration box, key corrected, rotation turned into Unreal's roll / pitch / yaw and back. The world position
     must match the record's own matrix times the record's own vertex. For a rigid piece cut out of a mesh that
     changes (cook.py), the record's own vertex is that vertex in the mesh version the record shows on that frame.
  2. Camera. Every camera key's position, viewing direction, up vector and view angle must match the record.
  3. What is shown. On sampled frames, every recorded actor must be shown by exactly one object when the record
     shows it and by none when it does not, with the record's opacity and the mesh it carries on that frame.

Exit code 0 only if every check passes. Tolerance: 0.02 mm for positions, 1e-6 for directions.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "ue"))
import uemath  # noqa: E402

F = np.diag([1.0, -1.0, 1.0])

# q' = a P q for the importers tried: (a, [(source axis, sign) for each actual axis])
IMPORTERS = {
    "expected": (1.0, [(0, 1.0), (1, 1.0), (2, 1.0)]),
    "y mirrored": (1.0, [(0, 1.0), (1, -1.0), (2, 1.0)]),
    "x and y swapped": (1.0, [(1, 1.0), (0, 1.0), (2, 1.0)]),
    "cycled, metres": (0.01, [(1, 1.0), (2, 1.0), (0, 1.0)]),
    "x forward": (1.0, [(1, -1.0), (0, 1.0), (2, 1.0)]),
}


def read_glb(path):
    """{mesh name: (positions in the record's frame, mm; triangles)}"""
    b = Path(path).read_bytes()
    magic, version, _ = struct.unpack_from("<4sII", b, 0)
    assert magic == b"glTF" and version == 2
    jl, _ = struct.unpack_from("<I4s", b, 12)
    doc = json.loads(b[20:20 + jl])
    bin0 = 20 + jl + 8
    out = {}
    for m in doc["meshes"]:
        p = m["primitives"][0]

        def acc(i):
            a = doc["accessors"][i]
            v = doc["bufferViews"][a["bufferView"]]
            n = {"VEC3": 3, "SCALAR": 1}[a["type"]]
            dt = {5126: "<f4", 5125: "<u4"}[a["componentType"]]
            return np.frombuffer(b, dt, a["count"] * n, bin0 + v["byteOffset"]).reshape(-1, n)
        g = acc(p["attributes"]["POSITION"]).astype(float)
        nrm = acc(p["attributes"]["NORMAL"]).astype(float)
        pos = np.column_stack([g[:, 0], -g[:, 2], g[:, 1]]) * 1000.0          # glTF (y up, m) -> record (z up, mm)
        out[m["name"]] = (pos, acc(p["indices"]).reshape(-1, 3), np.column_stack([nrm[:, 0], -nrm[:, 2], nrm[:, 1]]))
    return out


def importer(points_mm, a, P):
    """What an importer with q' = a P q hands Unreal for these mesh-local points."""
    q = points_mm @ F * 0.1                                # the ideal frame
    out = np.zeros_like(q)
    for i, (j, sg) in enumerate(P):
        out[:, i] = a * sg * q[:, j]
    return out


def at(frames, f):
    return int(np.searchsorted(frames, f, side="right")) - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("bundle")
    ap.add_argument("--samples", type=int, default=400)
    a = ap.parse_args()
    rec, bun = Path(a.record), Path(a.bundle)
    idx = json.loads((rec / "index.json").read_text())
    D = np.load(rec / "data.npz")
    sc = json.loads((bun / "scene.json").read_text())
    anim = np.frombuffer((bun / "anim.bin").read_bytes(), "<f8")
    meshes = read_glb(bun / "meshes.glb")
    N = sc["n_frames"]
    rng = np.random.default_rng(444)
    fails = []
    GF = {int(k[1:-1]): np.asarray(D[k]) for k in D.files if k[0] == "g" and k.endswith("f")}
    GM = {int(k[1:-1]): np.asarray(D[k], float).reshape(-1, 4, 4) for k in D.files if k[0] == "g" and k.endswith("m")}
    actors = {x["name"]: x for x in idx["actors"]}

    def keys(o):
        m = sc["xf"][o["xf"]]
        return anim[m["offset"]:m["offset"] + m["count"] * sc["xf_stride"]].reshape(-1, sc["xf_stride"])

    def record_matrix(actor, f):
        groups = actor.get("groups") or [[0, 0]]
        g = groups[max(at(np.array([x[0] for x in groups]), f), 0)][1]
        return GM[g][max(at(GF[g], f), 0)]

    v0_index: dict[str, dict] = {}

    def record_points(o, actor, p, f):
        """The record's own positions (mesh-local, mm) at frame f of the bundle vertices p of object o."""
        if o.get("piece") is None or o.get("piece") == "loose":
            return p
        tree = v0_index.get(actor["name"])
        if tree is None:
            from scipy.spatial import cKDTree
            tree = v0_index[actor["name"]] = cKDTree(np.asarray(D[f"m{actor['meshes'][0][1]}v"], float))
        dist, ids = tree.query(p)
        if dist.max() > 1e-3:
            fails.append(f"'{o['label']}': a piece's vertex is {dist.max():.4f} mm from any vertex of the record's mesh")
        k = actor["meshes"][max(at(np.array([m[0] for m in actor["meshes"]]), f), 0)][1]
        return np.asarray(D[f"m{k}v"], float)[ids]

    # ---- 1. geometry and motion, under each importer
    calib_pts = meshes["calib"][0]
    worst = {}
    moving = [o for o in sc["objects"] if not o["static"]]
    static = [o for o in sc["objects"] if o["static"]]
    picks = [moving[i] for i in rng.choice(len(moving), min(a.samples // 2, len(moving)), replace=False)] if moving else []
    picks += [static[i] for i in rng.choice(len(static), min(a.samples // 2, len(static)), replace=False)] if static else []
    for label, (ia, iP) in IMPORTERS.items():
        cq = importer(calib_pts, ia, iP)
        try:
            ca, cP = uemath.calibrate(cq.min(0), cq.max(0))
        except ValueError as e:
            fails.append(f"calibration under '{label}': {e}")
            continue
        if abs(ca - ia) > 1e-6 * ia or [tuple(p) for p in cP] != [tuple(p) for p in iP]:
            fails.append(f"calibration under '{label}' read a={ca}, P={cP}; the importer was a={ia}, P={iP}")
            continue
        if (label == "expected") != uemath.is_identity(ca, cP):
            fails.append(f"is_identity is wrong under '{label}'")
        err = 0.0
        for o in picks:
            pos = meshes[o["mesh"]][0]
            p = pos[rng.choice(len(pos), min(8, len(pos)), replace=False)]
            q = importer(p, ia, iP)
            K = keys(o)
            actor = actors[o["label"]]
            for f in sorted(set([0, N - 1] + [int(x) for x in rng.integers(0, N, 6)])):
                k = K[max(at(K[:, 0], f), 0)]
                rot, scale = uemath.correct(list(k[4:13]), list(k[13:16]), ca, cP)
                roll, pitch, yaw = uemath.rotator(rot)
                rot2 = uemath.matrix_from_rotator(roll, pitch, yaw)
                M = record_matrix(actor, f)
                pr = record_points(o, actor, p, f)
                truth = (np.c_[pr, np.ones(len(pr))] @ M.T)[:, :3] @ F * 0.1
                got = np.array([uemath.apply_actor(list(k[1:4]), rot2, scale, list(qq)) for qq in q])
                err = max(err, float(np.abs(got - truth).max()) * 10.0)           # mm
        worst[label] = err
        if err > 0.02:
            fails.append(f"positions are off by up to {err:.4f} mm under importer '{label}'")
    print("1. geometry and motion, worst error in mm by importer:", {k: round(v, 5) for k, v in worst.items()},
          f"({len(picks)} objects)")

    # ---- 2. camera
    CAM = np.asarray(D["cam"], float)
    c0 = sc["camera"]
    CK = anim[c0["offset"]:c0["offset"] + c0["count"] * sc["cam_stride"]].reshape(-1, sc["cam_stride"])
    cam_err = dict(position_mm=0.0, direction=0.0, up=0.0, view_angle=0.0)
    if len(CK) != len(CAM):
        fails.append(f"{len(CK)} camera keys for {len(CAM)} recorded camera rows")
    for c, k in zip(CAM, CK):
        roll, pitch, yaw = uemath.rotator(list(k[4:13]))
        R = np.array(uemath.matrix_from_rotator(roll, pitch, yaw)).reshape(3, 3)
        fwd_ue, up_ue = R[:, 0], R[:, 2]
        eye, foc, up = c[1:4], c[4:7], c[7:10]
        fwd = (foc - eye) / np.linalg.norm(foc - eye)
        upo = up - fwd * (up @ fwd)
        upo /= np.linalg.norm(upo)
        cam_err["position_mm"] = max(cam_err["position_mm"], float(np.abs(k[1:4] @ F * 10.0 - eye).max()))
        cam_err["direction"] = max(cam_err["direction"], float(np.abs(fwd_ue @ F - fwd).max()))
        cam_err["up"] = max(cam_err["up"], float(np.abs(up_ue @ F - upo).max()))
        va = 2 * np.degrees(np.arctan(sc["sensor"][1] / 2 / k[13]))
        cam_err["view_angle"] = max(cam_err["view_angle"], abs(va - c[10]), abs(k[14] - c[10]))
        if int(k[0]) != int(c[0]):
            fails.append(f"camera key at frame {k[0]} for the record's frame {c[0]}")
            break
    print("2. camera, worst errors:", {k: float(f"{v:.3g}") for k, v in cam_err.items()}, f"({len(CK)} keys, cuts {sc['cuts']})")
    if cam_err["position_mm"] > 0.02 or cam_err["direction"] > 1e-6 or cam_err["up"] > 1e-6 or cam_err["view_angle"] > 1e-6:
        fails.append(f"camera keys do not match the record: {cam_err}")

    # ---- 3. what is shown
    by_label: dict[str, list] = {}
    for o in sc["objects"]:
        by_label.setdefault(o["label"], []).append(o)
    scale_op = sc["look"].get("opacity_scale", {})
    record_mesh = {}

    def mesh_points(k, kind):
        key = (k, kind)
        if key not in record_mesh:
            record_mesh[key] = np.asarray(D[f"m{k}v"], float)
        return record_mesh[key]

    frames = sorted(set([0, N - 1] + [int(x) for x in rng.integers(0, N, 40)] + list(sc["cuts"])))
    shown_checks = bad = 0
    for f in frames:
        for name, actor in actors.items():
            vis = actor["vis"]
            st = vis[at(np.array([v[0] for v in vis]), f)] if vis and vis[0][0] <= f else None
            want = bool(st and st[1] and st[2] > 0.02)
            mk = None
            if actor["meshes"] and actor["meshes"][0][0] <= f:
                mk = actor["meshes"][at(np.array([m[0] for m in actor["meshes"]]), f)][1]
            empty = mk is None or len(D[f"m{mk}f"]) == 0 and actor.get("kind") != "points" or len(D[f"m{mk}v"]) == 0
            if empty:
                want = False
            vis_objs = []
            for o in by_label.get(name, []):
                v = o["vis"]
                on = True if v is None else bool(v[at(np.array([x[0] for x in v]), f)][1])
                if on:
                    vis_objs.append(o)
            shown_checks += 1
            # an actor cut into rigid pieces is shown by one object per piece; otherwise by one object
            piece_ids = sorted(set(str(o.get("piece")) for o in by_label.get(name, [])))
            n_want = (len(piece_ids) if piece_ids != ["None"] else 1) if want else 0
            if len(vis_objs) != n_want or (want and sorted(str(o.get("piece")) for o in vis_objs) != piece_ids):
                bad += 1
                if bad <= 5:
                    fails.append(f"frame {f}: '{name}' is shown by {len(vis_objs)} objects, the record says {n_want}")
                continue
            if not want:
                continue
            if piece_ids != ["None"]:
                for o in vis_objs:
                    if (o["kind"] == "opaque") != (float(st[2]) >= 0.999):
                        fails.append(f"frame {f}: a piece of '{name}' is {o['kind']} at recorded opacity {st[2]}")
                continue
            o = vis_objs[0]
            opacity = float(st[2])
            if (o["kind"] == "opaque") != (opacity >= 0.999):
                fails.append(f"frame {f}: '{name}' is {o['kind']} at recorded opacity {opacity}")
            elif o["kind"] == "translucent":
                key = (actor.get("hint") or {}).get("mat", "")
                want_op = min(1.0, opacity * float(scale_op.get(key, 1.0)))
                if o["opacity"] is None:
                    got_op = sc["materials"][o["mat"]]["opacity"]
                else:
                    ks = np.array(o["opacity"], float)
                    got_op = float(np.interp(f, ks[:, 0], ks[:, 1]))
                if abs(got_op - want_op) > 2e-4:
                    fails.append(f"frame {f}: '{name}' opacity {got_op}, the record says {want_op}")
            if actor.get("kind") != "points":
                a_pts, b_pts = mesh_points(mk, "mesh"), meshes[o["mesh"]][0]
                if np.abs(a_pts.min(0) - b_pts.min(0)).max() > 0.02 or np.abs(a_pts.max(0) - b_pts.max(0)).max() > 0.02:
                    fails.append(f"frame {f}: '{name}' carries a mesh with other bounds than the record's mesh {mk}")
    print(f"3. what is shown: {shown_checks} actor-frames checked on {len(frames)} frames, {bad} wrong")

    # ---- totals
    rec_tris = sum(len(D[f"m{m[1]}f"]) for x in idx["actors"] for m in x["meshes"][:1])
    print(f"record: {len(actors)} actors, {rec_tris} triangles in their first meshes; bundle: {len(sc['objects'])} objects, "
          f"{len(sc['meshes'])} distinct meshes, {sc['triangles']} triangles")
    if fails:
        print("FAILED:")
        for x in fails[:30]:
            print("  -", x)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
