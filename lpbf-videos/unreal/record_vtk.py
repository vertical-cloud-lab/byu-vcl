"""Records what a PyVista plotter draws, frame by frame, in the format of lpbfvid/record.py.

lpbfvid/record.py wraps PR 318's Scene, which videos 2 to 4 are built on. Video 1 drives digital-alloy-lab's own
render_build.py instead, with its own Stage and Scene classes, so that recorder never sees it. This one reads the
plotter itself, whatever put the actors there: on every frame, every vtkActor in the renderer with its mesh,
matrix, visibility, opacity and colour, and the camera's position, focal point, up vector and view angle.

    rec = PlotterRecorder(plotter, "video1_kit", "out/record", fps=30, size=(1920, 1080), hint=f)
    rec.record(n)        # after the scene is posed for a frame that is shown n times
    rec.hold(n)          # n more frames of the last one
    rec.save()           # out/record/video1_kit/{index.json, data.npz}

hint(actor) may return {"metal": 0-1, "rough": 0-1, "emit": 0-1, "mat": key} for an actor, or None.

What is left out, and why: actors that are only lines (render_build's dark feature-edge outlines, a drawing
device of the stage-1 look; Unreal shades the same edges with light instead). They are counted in index.json
("skipped_lines") so the omission is on record. Nothing else is dropped.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


class PlotterRecorder:
    def __init__(self, plotter, name, root, fps, size, hint=None, background=None):
        self.pl, self.name, self.fps, self.size = plotter, name, int(fps), tuple(size)
        self.dir = Path(root) / name
        self.hint = hint
        self.background = background
        self.frame = 0
        self.cam: list = []
        self.actors: dict[str, dict] = {}        # by the vtkActor's address
        self.order: list[str] = []
        self.keep: list = []                     # every actor seen stays referenced, so an address is never reused
        self.mesh_arrays: dict[str, np.ndarray] = {}
        self.n_mesh = 0
        self.gkeys: dict[int, list] = {}
        self.skipped_lines = 0
        self._line_addr: set[str] = set()

    # ------------------------------------------------------------------ meshes
    def _mesh(self, data):
        """-> (mesh index or None for a line set, kind)"""
        import pyvista as pv
        m = pv.wrap(data)
        n_lines = getattr(m, "n_lines", 0)
        n_polys = m.GetNumberOfPolys() + m.GetNumberOfStrips() if hasattr(m, "GetNumberOfPolys") else m.n_cells
        if n_polys == 0 and n_lines > 0:
            return None, "lines"
        kind = "mesh"
        if n_polys == 0 and m.n_points:
            kind = "points"
            v, f = np.asarray(m.points, np.float32), np.zeros((0, 3), np.int32)
        else:
            if not isinstance(m, pv.PolyData):
                m = m.extract_surface()
            if not m.is_all_triangles:
                m = m.triangulate()
            v = np.asarray(m.points, np.float32)
            f = (np.asarray(m.faces, np.int64).reshape(-1, 4)[:, 1:].astype(np.int32) if m.n_cells
                 else np.zeros((0, 3), np.int32))
        k = self.n_mesh
        self.n_mesh += 1
        self.mesh_arrays[f"m{k}v"] = v
        self.mesh_arrays[f"m{k}f"] = f
        return k, kind

    @staticmethod
    def _matrix(actor):
        import vtk
        m = vtk.vtkMatrix4x4()
        actor.ComputeMatrix()
        actor.GetMatrix(m)
        return np.array([[m.GetElement(i, j) for j in range(4)] for i in range(4)], np.float32)

    # ------------------------------------------------------------------ one frame, shown n times
    def record(self, n=1):
        f = self.frame
        ren = self.pl.renderer
        c = ren.GetActiveCamera()
        self.cam.append([f, *c.GetPosition(), *c.GetFocalPoint(), *c.GetViewUp(), float(c.GetViewAngle())])
        if c.GetParallelProjection():
            raise RuntimeError(f"{self.name}: frame {f} uses a parallel projection, which the record cannot hold")
        seen = set()
        col = ren.GetActors()
        col.InitTraversal()
        for _ in range(col.GetNumberOfItems()):
            actor = col.GetNextActor()
            addr = actor.GetAddressAsString("")
            if addr in self._line_addr:
                continue
            mapper = actor.GetMapper()
            data = mapper.GetInput() if mapper is not None else None
            if data is None:
                continue
            rec = self.actors.get(addr)
            mid = (data.GetAddressAsString(""), data.GetMTime())
            if rec is None:
                k, kind = self._mesh(data)
                if kind == "lines":
                    self._line_addr.add(addr)
                    self.keep.append(actor)
                    self.skipped_lines += 1
                    continue
                prop = actor.GetProperty()
                gid = len(self.order)
                rec = dict(name=f"{self.name}/a{gid:05d}", color=[float(x) for x in prop.GetColor()],
                           specular=float(prop.GetSpecular()), specular_power=float(prop.GetSpecularPower()),
                           ambient=float(prop.GetAmbient()), point_size=float(prop.GetPointSize()), meshes=[[f, k]],
                           vis=[], colors=[], first=f, groups=[[f, gid]], kind=kind,
                           _mid=mid, _vis=None, _col=None, _m=None, _gid=gid)
                h = self.hint(actor) if self.hint else None
                if h:
                    rec["hint"] = h
                    if h.get("label"):
                        rec["name"] = f"{self.name}/a{gid:05d} {h.pop('label')}"
                self.actors[addr] = rec
                self.order.append(addr)
                self.keep.append(actor)
                self.keep.append(data)
            elif rec["_mid"] != mid:
                rec["_mid"] = mid
                k, kind = self._mesh(data)
                if kind != "lines":
                    rec["meshes"].append([f, k])
                self.keep.append(data)
            seen.add(addr)
            prop = actor.GetProperty()
            vis = (bool(actor.GetVisibility()), round(float(prop.GetOpacity()), 4))
            if rec["_vis"] != vis:
                rec["_vis"] = vis
                rec["vis"].append([f, int(vis[0]), vis[1]])
            colr = tuple(round(float(x), 4) for x in prop.GetColor())
            if rec["_col"] is None:
                rec["_col"] = colr
            elif rec["_col"] != colr:
                rec["_col"] = colr
                rec["colors"].append([f, *colr])
            if vis[0]:                                   # a hidden actor's matrix is not on screen
                m = self._matrix(actor)
                key = m.tobytes()
                if rec["_m"] != key:
                    rec["_m"] = key
                    self.gkeys.setdefault(rec["_gid"], []).append((f, m.ravel().copy()))
        for addr, rec in self.actors.items():            # taken out of the renderer since the last frame
            if addr not in seen and rec["_vis"] is not None and rec["_vis"][0]:
                rec["_vis"] = (False, rec["_vis"][1])
                rec["vis"].append([f, 0, rec["_vis"][1]])
        self.frame += n

    def hold(self, n):
        self.frame += int(n)

    def save(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        arrays = dict(self.mesh_arrays)
        arrays["cam"] = np.asarray(self.cam, np.float64)
        for gid, keys in self.gkeys.items():
            arrays[f"g{gid}f"] = np.asarray([k[0] for k in keys], np.int32)
            arrays[f"g{gid}m"] = np.asarray([k[1] for k in keys], np.float32)
        np.savez_compressed(self.dir / "data.npz", **arrays)
        actors = [{k: v for k, v in self.actors[a].items() if not k.startswith("_")} for a in self.order]
        index = dict(name=self.name, fps=self.fps, size=list(self.size), n_frames=self.frame, units="mm, z up",
                     background=self.background, groups={str(i): i for i in range(len(self.order))}, actors=actors,
                     skipped_lines=self.skipped_lines, recorder="unreal/record_vtk.py")
        (self.dir / "index.json").write_text(json.dumps(index))
        tris = sum(len(v) for k, v in self.mesh_arrays.items() if k.endswith("f"))
        print(f"record: {self.dir} ({self.frame} frames, {len(actors)} actors, {self.n_mesh} meshes, {tris} triangles, "
              f"{self.skipped_lines} line actors left out, {(self.dir / 'data.npz').stat().st_size / 1e6:.1f} MB)", flush=True)
