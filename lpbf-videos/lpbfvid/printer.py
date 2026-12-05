"""The desktop LPBF printer of digital-alloy-lab PR 266 (cad/lpbf_low.py), in PR 318's Scene.

lpbfvid.build_printer runs the model's own build() once and caches the tessellated parts; this module adds them
to a Scene with the model's own motion groups, so nothing about the machine is redrawn here.

    pr = printer.Printer(sc, "lpbf", at=T((x, y, top_of_bench + printer.FOOT)) @ R((0, 0, 1), heading))
    pr.set(gdoor=515, door=95, piston=8)          # the model's MOTION groups, same units and ranges
    pr.to(recoater=206)                           # -> update(u) for Scene.step
    pr.names("Laser guard panels")                # actor names by part-name substring
    pr.module_group("rack")                       # the three modules are separate groups: rack, process, gas

Printer frame (the model's): mm, origin at the centre of the build plate's top face, +X the recoat direction, +Y
the back, +Z up; the front (chamber door, guard door) is -Y. The modules stand on a surface at z = -FOOT.

Motion groups (lpbf_low.MOTION): recoater tx 0..206, piston tz -42..+8, door rx 0..95 deg (drops down about its
bottom hinge), gdoor tx 0..515 (guard door slides right), cartridge ty -125..0 (reservoir out to the front),
drawer ty -120..0 (cover-slide drawer), zstage tz -45..0, module 0..~414 along the build module's exit path.
"""
from __future__ import annotations

import math
import pickle

import numpy as np

from . import base
from .base import R, T

FOOT = 212.0                 # the surface the modules stand on is 212 mm below the powder plane (lpbf_low.Z_TRAY)
MODULES = ("rack", "process", "gas")
# the model's material keys that are bare metal, with a roughness for the Blender re-render (stage 2)
METALS = {"al6061": 0.38, "mic6": 0.42, "ss316l": 0.3, "ss304": 0.3, "ss174ph": 0.3, "steel": 0.35,
          "brass": 0.3}
# plan extents of each module in the printer frame, mm (x0, x1, y0, y1): rack frame, process base plate, gas base plate
EXTENT = dict(rack=(-990.0, -430.0, -300.0, 300.0), process=(-420.0, 310.0, -265.0, 215.0), gas=(400.0, 990.0, -250.0, 300.0))


def load(fasteners=False):
    path = base.CACHE / ("printer-fasteners.pkl" if fasteners else "printer.pkl")
    if not path.exists():
        raise SystemExit(f"{path} is missing: python -m lpbfvid.build_printer" + (" --fasteners" if fasteners else ""))
    with open(path, "rb") as fh:
        return pickle.load(fh)


class Printer:
    def __init__(self, sc, name="lpbf", at=None, tray=False, fasteners=False, skip=(), data=None):
        d = data or load(fasteners)
        self.sc, self.name, self.meta = sc, name, d["meta"]
        self.parts = []                                   # dicts: name, actor, group, module, step, tags
        sc.gmat[name] = np.eye(4) if at is None else np.asarray(at, float)
        for mod in MODULES + ("tray",):
            sc.parent[f"{name}:{mod}"] = name
            sc.gmat[f"{name}:{mod}"] = np.eye(4)
        self._mgroups: dict[str, tuple[str, bool]] = {}   # scene group -> (motion group, in_module)
        for i, p in enumerate(d["parts"]):
            mod = p["module"]
            if (mod == "tray" or "context" in p["tags"]) and not tray:
                continue
            if any(s in p["name"] for s in skip):
                continue
            in_mod = "in_module" in p["tags"]
            g = p["group"]
            if in_mod or g:
                grp = f"{name}:{mod}:{'mod' if in_mod else 'fix'}:{g or '-'}"
                sc.parent[grp] = f"{name}:{mod}"
                self._mgroups[grp] = (g, in_mod)
            else:
                grp = f"{name}:{mod}"
            actor = f"{name}/{i:03d} {p['name']}"
            kw = {}
            c = base.rgb(p["color"])
            if p["mat"] in METALS:
                kw["specular"] = 0.5
            sc.add(actor, base.poly(p["v"], p["f"]), c, grp, opacity=p["opacity"], **kw)
            metal = p["mat"] in METALS
            sc.__dict__.setdefault("hints", {})[actor] = dict(metal=0.9 if metal else 0.0, rough=METALS.get(p["mat"], 0.5),
                                                              emit=0.0, mat=p["mat"])
            self.parts.append(dict(name=p["name"], actor=actor, group=grp, module=mod, step=p["step"], tags=p["tags"],
                                   motion=g, explode=p["explode"]))
        self.state = {k: 0.0 for k in self.meta["motion"]}
        self.set()

    # ------------------------------------------------------------------ parts
    def names(self, *subs, module=None, step=None):
        """Actor names whose part name contains any of `subs` (all parts if none given)."""
        out = []
        for p in self.parts:
            if module is not None and p["module"] != module:
                continue
            if step is not None and p["step"] != step:
                continue
            if not subs or any(s in p["name"] for s in subs):
                out.append(p["actor"])
        return out

    def show(self, names, a=1.0):
        for n in names:
            self.sc.alpha[n] = a

    def module_group(self, mod):
        return f"{self.name}:{mod}"

    def place_module(self, mod, M):
        """Move one module (rack / process / gas) relative to its place in the machine."""
        self.sc.gmat[f"{self.name}:{mod}"] = np.asarray(M, float)

    def world(self, p=(0.0, 0.0, 0.0)):
        """A point in the printer frame -> world."""
        return (self.sc.world(self.name) @ np.array([*p, 1.0]))[:3]

    def frame(self):
        return self.sc.world(self.name)

    # ------------------------------------------------------------------ motion (lpbf_low.part_location, as matrices)
    def _group_matrix(self, g, v):
        kind = self.meta["motion"][g]["kind"]
        if kind == "tx":
            return T((v, 0, 0))
        if kind == "ty":
            return T((0, v, 0))
        if kind == "tz":
            return T((0, 0, v))
        if kind == "rx":
            hy, hz = self.meta["door_hinge"]
            return R((1, 0, 0), v, (0.0, hy, hz))
        if kind == "path":
            return T(self._path_point(v))
        raise ValueError(g)

    def _path_point(self, s):
        path = self.meta["module_path"]
        for a, b in zip(path[:-1], path[1:]):
            d = math.dist(a, b)
            if s <= d or b == path[-1]:
                t = 0.0 if d == 0 else min(max(s / d, 0.0), 1.0)
                return tuple(a[k] + t * (b[k] - a[k]) for k in range(3))
            s -= d
        return tuple(path[-1])

    def set(self, **state):
        self.state.update({k: float(v) for k, v in state.items()})
        st = self.state
        for grp, (g, in_mod) in self._mgroups.items():
            M = np.eye(4)
            if g == "zstage":
                v = st.get("zstage", 0.0) + st.get("piston", 0.0)
                M = T((0, 0, v))
            elif g and st.get(g, 0.0) != 0.0:
                M = self._group_matrix(g, st[g])
            if in_mod and st.get("module", 0.0) != 0.0:
                M = self._group_matrix("module", st["module"]) @ M
            self.sc.gmat[grp] = M

    def to(self, **target):
        """update(u) that moves the named motion groups from where they are to `target`."""
        start = {}

        def up(u):
            if not start:
                start.update({k: self.state.get(k, 0.0) for k in target})
            self.set(**{k: start[k] + (v - start[k]) * u for k, v in target.items()})
            if u >= 1.0:
                start.clear()
        return up

    @property
    def module_path_length(self):
        return float(self.meta["motion"]["module"]["hi"])
