"""Records a video's scene so Blender can re-render it (stage 2): every mesh once, then, frame by frame, what
moved, what was shown and where the camera was.

    LPBF_RECORD=out/record LPBF_RECORD_ONLY=1 xvfb-run -a python video3_robots.py

writes out/record/<scene name>/{index.json, data.npz}. With LPBF_RECORD_ONLY=1 nothing is drawn or encoded: the
script's own timeline runs (drives, IK, doors) and only the record is written, in a minute or two. Without it the
video is rendered as usual and recorded on the way.

The record is exactly what PR 318's Scene holds: per actor a mesh, colour, opacity and group; per group a 4 x 4
world matrix; the camera's eye, focal point, up and vertical view angle. blender/render_record.py reads it.
Units stay millimetres, z up; the Blender script scales to metres.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

ONLY = bool(os.environ.get("LPBF_RECORD_ONLY"))


class Recorder:
    def __init__(self, sc, root):
        self.sc = sc
        self.dir = Path(root) / sc.name
        self.frame = 0
        self.cam: list = []
        self.groups: dict[str, int] = {}
        self.gkeys: dict[int, list] = {}
        self.glast: dict[int, bytes] = {}
        self.actors: dict[str, dict] = {}
        self.mesh_arrays: dict[str, np.ndarray] = {}
        self.n_mesh = 0

    # ------------------------------------------------------------------ meshes
    def _mesh(self, actor):
        import pyvista as pv
        data = actor.GetMapper().GetInput()
        m = pv.wrap(data)
        kind = "mesh"
        if m.n_cells and m.n_faces == 0 and m.n_verts:        # a point cloud (powder, sparks)
            kind = "points"
            v, f = np.asarray(m.points, np.float32), np.zeros((0, 3), np.int32)
        else:
            if not m.is_all_triangles:
                m = m.triangulate()
            v = np.asarray(m.points, np.float32)
            f = np.asarray(m.faces, np.int64).reshape(-1, 4)[:, 1:].astype(np.int32) if m.n_cells else np.zeros((0, 3), np.int32)
        k = self.n_mesh
        self.n_mesh += 1
        self.mesh_arrays[f"m{k}v"] = v
        self.mesh_arrays[f"m{k}f"] = f
        return k, kind

    def _actor(self, name, actor):
        prop = actor.GetProperty()
        rec = dict(name=name, color=[float(c) for c in prop.GetColor()], specular=float(prop.GetSpecular()),
                   specular_power=float(prop.GetSpecularPower()), ambient=float(prop.GetAmbient()),
                   point_size=float(prop.GetPointSize()), meshes=[], vis=[], colors=[], first=self.frame)
        hint = getattr(self.sc, "hints", {}).get(name)
        if hint:
            rec["hint"] = hint
        self.actors[name] = rec
        rec["_mesh_id"] = None
        rec["_vis"] = None
        rec["_col"] = None
        rec["_grp"] = None
        return rec

    # ------------------------------------------------------------------ one frame (or one held frame, n long)
    def record(self, n=1):
        sc, f = self.sc, self.frame
        eye, foc, up = sc.cam
        self.cam.append([f, *map(float, eye), *map(float, foc), *map(float, up), float(sc.view_angle)])
        worlds: dict[str, np.ndarray] = {}
        for name, actor in sc.actors.items():
            rec = self.actors.get(name) or self._actor(name, actor)
            g = sc.group_of[name]
            if g not in worlds:
                worlds[g] = np.asarray(sc.world(g), np.float32)
            gid = self.groups.setdefault(g, len(self.groups))
            if rec["_grp"] != gid:
                rec["_grp"] = gid
                rec.setdefault("groups", []).append([f, gid])
            data = actor.GetMapper().GetInput()
            mid = (id(data), data.GetMTime())
            if rec["_mesh_id"] != mid:
                rec["_mesh_id"] = mid
                k, kind = self._mesh(actor)
                rec["meshes"].append([f, k])
                rec["kind"] = kind
            # visibility and opacity, as Scene.apply() works them out
            a = sc.alpha[name]
            op = sc.base_alpha[name]
            role, gh = sc.cutrole.get(name), sc.ghost_of.get(name)
            if role or gh is not None:
                cf = sc.cut_f.get(g, sc.cut_f.get("*", 1.0))
                if role:
                    a *= cf if role == "half" else 1.0 - cf
                if gh is not None:
                    op = 1.0 + (gh - 1.0) * cf
            vis = (bool(a > 0.02), round(float(min(1.0, op * a)), 4))
            if rec["_vis"] != vis:
                rec["_vis"] = vis
                rec["vis"].append([f, int(vis[0]), vis[1]])
            col = sc.color.get(name)
            if col is not None:
                col = tuple(round(float(c), 4) for c in col)
                if rec["_col"] != col:
                    rec["_col"] = col
                    rec["colors"].append([f, *col])
        for g, w in worlds.items():
            gid = self.groups[g]
            key = w.tobytes()
            if self.glast.get(gid) != key:
                self.glast[gid] = key
                self.gkeys.setdefault(gid, []).append((f, w.ravel().copy()))
        self.frame += n

    def save(self, fps, size):
        self.dir.mkdir(parents=True, exist_ok=True)
        arrays = dict(self.mesh_arrays)
        arrays["cam"] = np.asarray(self.cam, np.float64)
        for gid, keys in self.gkeys.items():
            arrays[f"g{gid}f"] = np.asarray([k[0] for k in keys], np.int32)
            arrays[f"g{gid}m"] = np.asarray([k[1] for k in keys], np.float32)
        np.savez_compressed(self.dir / "data.npz", **arrays)
        actors = [{k: v for k, v in rec.items() if not k.startswith("_")} for rec in self.actors.values()]
        index = dict(name=self.sc.name, fps=fps, size=list(size), n_frames=self.frame, units="mm, z up",
                     background=getattr(self.sc, "_bg", None), groups={g: i for g, i in self.groups.items()}, actors=actors)
        (self.dir / "index.json").write_text(json.dumps(index))
        tris = sum(len(v) for k, v in self.mesh_arrays.items() if k.endswith("f"))
        print(f"record: {self.dir} ({self.frame} frames, {len(actors)} actors, {self.n_mesh} meshes, {tris} triangles, "
              f"{(self.dir / 'data.npz').stat().st_size / 1e6:.1f} MB)", flush=True)


def install(scene_mod, root):
    """Wrap PR 318's Scene so every snap is recorded (and, with LPBF_RECORD_ONLY, not drawn)."""
    Scene = scene_mod.Scene
    if getattr(Scene, "_recorded", False):
        return
    init0, snap0, save0 = Scene.__init__, Scene.snap, Scene.save
    if ONLY:
        scene_mod.encoder = lambda *a, **k: None          # no ffmpeg: nothing is encoded

    def __init__(self, *a, **k):
        init0(self, *a, **k)
        self._recorder = Recorder(self, root)

    def snap(self, n=1):
        self._recorder.record(n)
        if ONLY:
            self.n += n
            return None
        return snap0(self, n)

    def save(self):
        self._recorder.save(scene_mod.FPS, self.size)
        if ONLY:
            self.pl.close()
            print(f"{self.name}: {self.n} frames recorded, {self.n / scene_mod.FPS:.1f} s (not rendered)", flush=True)
            return None
        return save0(self)

    Scene.__init__, Scene.snap, Scene.save = __init__, snap, save
    Scene._recorded = True
