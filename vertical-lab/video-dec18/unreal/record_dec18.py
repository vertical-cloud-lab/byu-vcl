"""Records the Dec 18 video's scene for Unreal (issue 577): the hosted animatic's lab (animatic.py's Anim, posed for
any time t by shots_program.Program.at) written out frame by frame in the record format of PR 488's LPBF pipeline
(lpbf-videos/lpbfvid/record.py at f26817e), which lpbf-videos/unreal/cook.py turns into an Unreal bundle.

Run inside the animatic's scene server (animatic.py serve), so the 8-minute scene build happens once:

    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"unreal\"); import record_dec18 as R; R.run(A, \"/tmp/vid/rec\")"}'

One record per storyboard part (shots.json): dec18_s1 (S1), dec18_s2 (S2a-f), dec18_s3, dec18_s4, dec18_s5, each
numbered from its own frame 0 (global frame = part start + local frame). Every Scene actor is recorded with its mesh,
group matrix, visibility, opacity and colour on every frame, and the camera's eye, focal point, up and view angle,
exactly as lpbfvid/record.py's Recorder reads PR 318's Scene. What the Scene does not hold is recorded beside it in
index.json's "lights": the S4 day/night factor the program puts on VTK's light kit, and the S2c melt glow light.

Surface hints (metal, roughness, glow) come from the actor names and the scene's own colours (colour_coding.py's
palette is already in them), as cook.py's own rule does for unhinted actors, plus the few name rules below.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FPS = 30


class Recorder:
    """lpbf-videos/lpbfvid/record.py's Recorder (PR 488, f26817e), with the record's name passed in (one Scene,
    several records) and a hint table."""

    def __init__(self, sc, name, root, hints=None):
        self.sc, self.name = sc, name
        self.dir = Path(root) / name
        self.hints = hints or {}
        self.frame = 0
        self.cam: list = []
        self.groups: dict[str, int] = {}
        self.gkeys: dict[int, list] = {}
        self.glast: dict[int, bytes] = {}
        self.actors: dict[str, dict] = {}
        self.mesh_arrays: dict[str, np.ndarray] = {}
        self.mesh_ids: dict[tuple, int] = {}
        self.n_mesh = 0

    def _mesh(self, actor):
        import pyvista as pv
        data = actor.GetMapper().GetInput()
        key = (id(data), data.GetMTime())
        if key in self.mesh_ids:
            return self.mesh_ids[key]
        m = pv.wrap(data)
        kind = "mesh"
        if m.n_cells and m.n_faces_strict == 0 and m.n_verts:
            kind = "points"
            v, f = np.asarray(m.points, np.float32), np.zeros((0, 3), np.int32)
        else:
            if not m.is_all_triangles:
                m = m.triangulate()
            v = np.asarray(m.points, np.float32)
            f = (np.asarray(m.faces, np.int64).reshape(-1, 4)[:, 1:].astype(np.int32) if m.n_cells
                 else np.zeros((0, 3), np.int32))
        k = self.n_mesh
        self.n_mesh += 1
        self.mesh_arrays[f"m{k}v"] = v
        self.mesh_arrays[f"m{k}f"] = f
        self.mesh_ids[key] = (k, kind)
        return k, kind

    def _actor(self, name, actor):
        prop = actor.GetProperty()
        rec = dict(name=name, color=[float(c) for c in prop.GetColor()], specular=float(prop.GetSpecular()),
                   specular_power=float(prop.GetSpecularPower()), ambient=float(prop.GetAmbient()),
                   point_size=float(prop.GetPointSize()), meshes=[], vis=[], colors=[], first=self.frame)
        h = self.hints.get(name)
        if h:
            rec["hint"] = h
        self.actors[name] = rec
        rec["_mesh_id"] = None
        rec["_vis"] = None
        rec["_col"] = None
        rec["_grp"] = None
        return rec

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

    def save(self, size, extra=None):
        self.dir.mkdir(parents=True, exist_ok=True)
        arrays = dict(self.mesh_arrays)
        arrays["cam"] = np.asarray(self.cam, np.float64)
        for gid, keys in self.gkeys.items():
            arrays[f"g{gid}f"] = np.asarray([k[0] for k in keys], np.int32)
            arrays[f"g{gid}m"] = np.asarray([k[1] for k in keys], np.float32)
        np.savez_compressed(self.dir / "data.npz", **arrays)
        actors = [{k: v for k, v in rec.items() if not k.startswith("_")} for rec in self.actors.values()]
        index = dict(name=self.name, fps=FPS, size=list(size), n_frames=self.frame, units="mm, z up",
                     background=None, groups={g: i for g, i in self.groups.items()}, actors=actors,
                     recorder="vertical-lab/video-dec18/unreal/record_dec18.py (lpbfvid/record.py's Recorder)")
        index.update(extra or {})
        (self.dir / "index.json").write_text(json.dumps(index))
        tris = sum(len(v) for k, v in self.mesh_arrays.items() if k.endswith("f"))
        return dict(dir=str(self.dir), frames=self.frame, actors=len(actors), meshes=self.n_mesh, triangles=int(tris),
                    mb=round((self.dir / "data.npz").stat().st_size / 1e6, 1))


METAL = ("steel", "stainless", "alu", "chrome", "rail", "bolt", "screw", "frame", "rack", "upright", "shelf", "post",
         "pipe", "duct", "column", "beam", "strut", "profile", "extrusion", "tube")


def hints_for(sc):
    """Per-actor surface hints for cook.py: metal for bare metal parts by name (grey and unsaturated only, so a
    painted part keeps its paint), glass smooth, the trails and the melt glow lit."""
    out = {}
    for name, actor in sc.actors.items():
        low = name.lower()
        r, g, b = actor.GetProperty().GetColor()
        sat = max(r, g, b) - min(r, g, b)
        h = {}
        if name.startswith("dec18_trail"):
            h = dict(rough=0.6, metal=0.0, emit=0.6)
        elif name == "dec18_glow":
            h = dict(rough=0.5, metal=0.0, emit=1.0)
        elif any(w in low for w in ("glass", "window", "acrylic", "polycarb", "visor", "shield")):
            h = dict(rough=0.08, metal=0.0)
        elif sat < 0.08 and max(r, g, b) > 0.35 and any(w in low for w in METAL):
            h = dict(rough=0.38, metal=0.8)
        if h:
            out[name] = h
    return out


def parts(single=True):
    """[(record name, first frame, end frame)]: the whole video as one record "dec18" (one Unreal build, rendered
    in ranges), or one record per storyboard part."""
    s = json.loads((HERE.parent / "shots.json").read_text())
    if single:
        return [("dec18", int(s["shots"][0]["frames"][0]), int(s["shots"][-1]["frames"][1]))]
    return [(f"dec18_{sh['id'].lower()}", int(sh["frames"][0]), int(sh["frames"][1])) for sh in s["shots"]]


def run(A, root, only=None, f_limit=None, size=(1920, 1080), single=True):
    """Record every part (or only those named) into root/<name>/. f_limit: at most this many frames a part (tests)."""
    P = A.program or A.load_program()
    sc = A.sc
    hints = hints_for(sc)
    lights0 = [(lt, i0) for lt, i0, _ in P.lights]
    done = []
    shots = json.loads((HERE.parent / "shots.json").read_text())["shots"]
    for name, a, b in parts(single):
        if only and name not in only:
            continue
        if f_limit:
            b = min(b, a + int(f_limit))
        rec = Recorder(sc, name, root, hints)
        day, glow = [], []
        t0 = time.time()
        for n in range(a, b):
            t = n / FPS
            P.at(t)
            rec.record(1)
            lt, i0 = lights0[0]
            day.append(round(lt.GetIntensity() / i0, 5) if i0 else 1.0)
            glow.append(round(P.glow_light.GetIntensity(), 4))
        extra = dict(frame0=a, shots=[[sh["id"], int(sh["frames"][0]) - a, int(sh["frames"][1]) - a] for sh in shots],
                     lights=dict(
            day=[[i, v] for i, v in enumerate(day) if i == 0 or v != day[i - 1]],
            glow=[[i, v] for i, v in enumerate(glow) if i == 0 or v != glow[i - 1]],
            glow_light=dict(pos_mm=list(P.glow_light.GetPosition()), focal_mm=list(P.glow_light.GetFocalPoint()),
                            color=list(P.glow_light.GetDiffuseColor()), cone_deg=P.glow_light.GetConeAngle())),
            hints=len(hints))
        info = rec.save(size, extra)
        info.update(seconds=round(time.time() - t0, 1), frame0=a, frame1=b)
        done.append(info)
        print(json.dumps(info), flush=True)
    return done
