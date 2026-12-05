"""Records any PyVista plotter's scene in lpbfvid/record.py's format, so blender/render_record.py and
blender/export_record.py read it unchanged. Video 1 uses it: DAL's build animation draws on its own Stage, not on
PR 318's Scene, so record.py cannot see it.

    rec = VtkRecorder(plotter, root, name, fps)
    ... rec.record(n) after each frame's state is applied (n: how many video frames that state is held for) ...
    rec.save()

Every visible surface actor is one record actor with a group of its own, whose matrix is the actor's user matrix.
Feature-edge lines and points are left out (Blender and Unreal draw their own edges and effects). Units stay
millimetres, z up.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


class VtkRecorder:
    def __init__(self, plotter, root, name, fps, size):
        self.pl, self.name, self.fps, self.size = plotter, name, fps, list(size)
        self.dir = Path(root) / name
        self.frame = 0
        self.cam: list = []
        self.actors: dict[str, dict] = {}         # the actor's C++ address -> record entry
        self.gkeys: dict[int, list] = {}
        self.glast: dict[int, bytes] = {}
        self.mesh_arrays: dict[str, np.ndarray] = {}
        self.mesh_of: dict[tuple, int] = {}        # (C++ address, mtime) -> mesh index
        self.keep: dict[str, object] = {}
        self.n_mesh = 0
        self.label_of = None                       # optional: actor -> a name for it (the audit's report reads it)

    def _mesh(self, data):
        import pyvista as pv
        # the C++ object, not id(): DAL's Stage keeps no Python reference to its meshes, so VTK hands back a new
        # wrapper (a new id) on every GetInput()
        key = (data.__this__, data.GetMTime())
        self.keep.setdefault(data.__this__, data)                  # hold it, so its address is not reused
        if key in self.mesh_of:
            return self.mesh_of[key]
        m = pv.wrap(data)
        try:
            m = m.extract_surface() if not isinstance(m, pv.PolyData) else m
            if m.n_cells and not m.is_all_triangles:
                m = m.triangulate()
        except Exception:  # noqa: BLE001
            return None
        faces = np.asarray(m.faces, np.int64)
        if not m.n_points or not len(faces):
            self.mesh_of[key] = None
            return None
        k = self.n_mesh
        self.n_mesh += 1
        self.mesh_arrays[f"m{k}v"] = np.asarray(m.points, np.float32)
        self.mesh_arrays[f"m{k}f"] = faces.reshape(-1, 4)[:, 1:].astype(np.int32)
        self.mesh_of[key] = k
        return k

    def record(self, n=1):
        f = self.frame
        c = self.pl.camera
        self.cam.append([f, *map(float, c.position), *map(float, c.focal_point), *map(float, c.up), float(c.view_angle)])
        for actor in list(self.pl.renderer.actors.values()):
            if not hasattr(actor, "GetMapper") or actor.GetMapper() is None:
                continue
            data = actor.GetMapper().GetInput()
            if data is None or data.GetNumberOfPoints() == 0:
                continue
            aid = actor.__this__
            rec = self.actors.get(aid)
            if rec is None:
                prop = actor.GetProperty()
                if prop.GetRepresentation() != 2:                 # wireframe / points: not a surface
                    self.actors[aid] = rec = dict(skip=True)
                else:
                    rec = dict(name=f"a{len(self.actors):04d}", color=[float(v) for v in prop.GetColor()],
                               specular=float(prop.GetSpecular()), specular_power=float(prop.GetSpecularPower()),
                               ambient=float(prop.GetAmbient()), point_size=1.0, meshes=[], vis=[], colors=[],
                               first=f, groups=[[f, len(self.actors)]], _mesh=None, _vis=None, _col=None, _actor=actor)
                    if self.label_of is not None:
                        lab = self.label_of(actor)
                        if lab:
                            rec["label"] = str(lab)
                    self.actors[aid] = rec
            if rec.get("skip"):
                continue
            gid = rec["groups"][0][1]
            k = self._mesh(data)
            if k is None:
                continue
            if rec["_mesh"] != k:
                rec["_mesh"] = k
                rec["meshes"].append([f, k])
            prop = actor.GetProperty()
            vis = (bool(actor.GetVisibility()), round(float(prop.GetOpacity()), 4))
            if rec["_vis"] != vis:
                rec["_vis"] = vis
                rec["vis"].append([f, int(vis[0]), vis[1]])
            col = tuple(round(float(v), 4) for v in prop.GetColor())
            if rec["_col"] != col:
                rec["_col"] = col
                rec["colors"].append([f, *col])
            am = actor.GetMatrix()                                    # the user matrix with any position or scale
            m = np.array([[am.GetElement(i, j) for j in range(4)] for i in range(4)], np.float32)
            b = m.tobytes()
            if self.glast.get(gid) != b:
                self.glast[gid] = b
                self.gkeys.setdefault(gid, []).append((f, m.ravel().copy()))
        self.frame += n

    def save(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        arrays = dict(self.mesh_arrays)
        arrays["cam"] = np.asarray(self.cam, np.float64)
        for gid, keys in self.gkeys.items():
            arrays[f"g{gid}f"] = np.asarray([k[0] for k in keys], np.int32)
            arrays[f"g{gid}m"] = np.asarray([k[1] for k in keys], np.float32)
        np.savez_compressed(self.dir / "data.npz", **arrays)
        actors = [{k: v for k, v in r.items() if not k.startswith("_")} for r in self.actors.values()
                  if not r.get("skip") and r["meshes"]]
        groups = {a["name"]: a["groups"][0][1] for a in actors}
        index = dict(name=self.name, fps=self.fps, size=self.size, n_frames=self.frame, units="mm, z up",
                     background=None, groups=groups, actors=actors)
        (self.dir / "index.json").write_text(json.dumps(index))
        print(f"record: {self.dir} ({self.frame} frames, {len(actors)} actors, {self.n_mesh} meshes, "
              f"{(self.dir / 'data.npz').stat().st_size / 1e6:.1f} MB)", flush=True)
