"""Audrey's keep-out right of the rePowder cone's water couplings, checked on every audited frame.

digital-alloy-lab `atomizer-collection-cup/robot/readings.md` (branch claude/issue-646-20261223-1913), "What changes"
4, her answer of Dec 30: stay out of everything right of the couplings, from the couplings down to the floor. The
zone starts at the coupling's closest edge, 65.97 mm right of the cone's axis on the 0 deg line; both hoses hang in
it, and "no arm base, reach or stand can come in from the right, so the arm works from the left or the front".

The box checked is lpbfvid.atomizer.KEEP_OUT, in Mark A's frame (the floor under the cone's axis: x right, y back, z
up, mm). A frame counts when any vertex of a watched mesh is inside it: every part of an arm unit (the MiR250, its
cabinet, the arm, the gripper and anything parented to them, so what the arm holds and what rides on the cabinet)
and the lift under the container (lpbfvid.powdercan.add_lift). The machine's own parts, the cup among them, are not
watched: the zone is about what we bring to it. Vertices, not surfaces: a face could cross the box with no vertex in
it, which on these dense meshes is a fraction of a millimetre.

    ko = keepout.KeepOut(sc, atom, units=("arm1", "arm2"), extra=("v4a:lift", "v4a:rails"))
    sc.frame_hooks.append(ko)          # with ARM_AUDIT=1, beside collide.Auditor
    ...
    ko.save("video4a_powder")          # -> out/collisions/<name>_keepout.json, and a line printed
"""
from __future__ import annotations

import json

import numpy as np

from . import atomizer, base


class KeepOut:
    def __init__(self, sc, atom, units=("arm1", "arm2"), extra=()):
        self.sc, self.atom = sc, atom
        x0, x1, y0, y1, z0, z1 = atomizer.KEEP_OUT
        o = atom.origin + atomizer.M.MARK_A           # Mark A in the world (the model is only translated)
        self.lo = np.array([x0, y0, z0]) + o
        self.hi = np.array([x1, y1, z1]) + o
        self.units, self.extra = tuple(units), tuple(extra)
        self.roots = None
        self.pts = {}                                 # actor -> its mesh's points, in its group's frame
        self.frames = {}                              # frame -> {actor: (depth past x0, worst point in Mark A)}
        self.checked = 0
        # the other reading of its depth: the floor in front of the chamber too, out to the walkway line (counted only)
        self.strict_y0 = atomizer.KEEP_OUT_Y0_STRICT
        self.lo_strict = self.lo.copy()
        self.lo_strict[1] = self.strict_y0 + o[1]
        self.strict = {}                              # frame -> [actors]

    def _watched_groups(self):
        sc = self.sc
        roots = set(self.extra)
        for u in self.units:          # setup_lab.Unit's groups: u (the MiR), u_cab, u_classd, u_cb, uur_* (arm, gripper)
            roots |= {g for g in set(sc.group_of.values()) if g == u or g.startswith(u + "_") or g.startswith(u + "ur_")}
        return roots

    def _under(self, grp, roots):
        g = grp
        while True:
            if g in roots:
                return True
            if g not in self.sc.parent:
                return False
            g = self.sc.parent[g]

    def __call__(self, sc):
        if self.roots is None:
            self.roots = self._watched_groups()
        self.checked += 1
        hits = {}
        for n, a in sc.actors.items():
            if sc.alpha.get(n, 1.0) * sc.base_alpha.get(n, 1.0) <= 0.02:
                continue
            grp = sc.group_of.get(n)
            if grp is None or not self._under(grp, self.roots):
                continue
            Wm = sc.world(grp)
            if n not in self.pts:
                m = a.GetMapper()
                data = m.GetInput() if m is not None else None
                if data is None or data.GetNumberOfPoints() == 0:
                    self.pts[n] = None
                    continue
                import pyvista as pv
                self.pts[n] = np.asarray(pv.wrap(data).points, float)
            p = self.pts[n]
            if p is None:
                continue
            # the mesh's box first, all eight corners through the group's matrix
            lo, hi = p.min(0), p.max(0)
            corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
            cw = corners @ Wm[:3, :3].T + Wm[:3, 3]
            if np.any(cw.max(0) < self.lo_strict) or np.any(cw.min(0) > self.hi):
                continue
            pw = p @ Wm[:3, :3].T + Wm[:3, 3]
            if np.all((pw > self.lo_strict) & (pw < self.hi), axis=1).any():
                self.strict.setdefault(sc.n, []).append(n)
            inside = np.all((pw > self.lo) & (pw < self.hi), axis=1)
            if inside.any():
                q = pw[inside]
                k = int(np.argmax(q[:, 0]))
                hits[n] = (float(q[k, 0] - self.lo[0]), self.atom.from_world(q[k]).round(1).tolist())
        if hits:
            self.frames[sc.n] = hits

    def report(self, name):
        runs, cur = [], None
        for f in sorted(self.frames):
            if cur is not None and f == cur["last"] + 1:
                cur["last"] = f
            else:
                cur = dict(first=f, last=f, actors={})
                runs.append(cur)
            for n, (d, pt) in self.frames[f].items():
                best = cur["actors"].get(n)
                if best is None or d > best["depth_mm"]:
                    cur["actors"][n] = dict(depth_mm=round(d, 1), point_mark_a=pt, frame=f)
        fps = base.FPS
        for r in runs:
            r["seconds"] = [round(r["first"] / fps, 2), round((r["last"] + 1) / fps, 2)]
        strict_runs, cur = [], None
        for f in sorted(self.strict):
            if cur is not None and f == cur["last"] + 1:
                cur["last"] = f
            else:
                cur = dict(first=f, last=f, actors=set())
                strict_runs.append(cur)
            cur["actors"] |= set(self.strict[f])
        for r in strict_runs:
            r["seconds"] = [round(r["first"] / fps, 2), round((r["last"] + 1) / fps, 2)]
            r["actors"] = sorted(r["actors"])[:12]
        x0, x1, y0, y1, z0, z1 = atomizer.KEEP_OUT
        return dict(clip=name, frames_checked=self.checked, frames_in_zone=len(self.frames), runs=runs, fps=fps,
                    zone_mark_a=dict(x=[x0, x1], y=[y0, y1], z=[z0, z1]),
                    zone="Audrey's keep-out (digital-alloy-lab readings.md, change 4, Dec 30): everything right of the "
                         "cone's water couplings, from the couplings down to the floor, from 65.97 mm right of the "
                         "cone's axis; its depth, from the chamber's front face to the cabinet's front (the space under "
                         "the chamber where the couplings and hoses hang), is our reading (lpbfvid.atomizer.KEEP_OUT)",
                    strict_y0=self.strict_y0,
                    frames_in_strict_zone=len(self.strict), strict_runs=strict_runs,
                    watched="every part of the arm units " + ", ".join(self.units) + " and what they carry"
                            + (", and " + ", ".join(self.extra) if self.extra else ""),
                    method="a frame counts when a vertex of a watched mesh is inside the box; depth_mm is how far "
                           "the deepest such vertex is right of the zone's left face (x 65.97 in Mark A's frame)")

    def save(self, name):
        rep = self.report(name)
        out = base.OUT / "collisions" / f"{name}_keepout.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, indent=1) + "\n")
        worst = max((a["depth_mm"] for r in rep["runs"] for a in r["actors"].values()), default=0.0)
        print(f"{name}: keep-out: {rep['frames_in_zone']} of {rep['frames_checked']} frames with something of ours "
              f"right of the couplings under the chamber, {len(rep['runs'])} runs, deepest {worst:.1f} mm; "
              f"{rep['frames_in_strict_zone']} with the floor in front out to the walkway line -> {out}", flush=True)
        return rep
