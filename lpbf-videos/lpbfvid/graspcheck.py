"""Whether each grasp an arm records closes on the part it names: the audits' reach check for grasps (ARM_AUDIT=1).

PR 318's audit (collide.Auditor) lets the gripper touch the part it is taking for a few seconds round a grasp, but it
never asks whether it does: a grasp planned on a part that has since moved (PR 318's measured model at e80a925 put the
rePowder's cup 50 mm lower) closes on air and passes, and an IK solve only fails when the pose is out of the arm's
reach. This wraps each arm's events list (robot.Robot.events), and at every "grasp" appended to it measures the
shortest distance (FCL) from what the arm takes things with to the meshes of the group the grasp names and that
group's own parts. More than TOL mm is a miss. What it takes things with: the gripper's parts (collide's, placed at the
arm's joints and closing), every mesh drawn on the gripper's own groups (video 4b's plate fingers sit on the
fingertips), what the arm holds, and a tool it let go of in the same frame (PR 318's tong, which takes the cups: the
arm's hold passes from the tong to the cup as the tong shuts on it).

    grasps = graspcheck.GraspCheck(sc)                  # once the arms are made (every robot in sc.robots)
    ...
    grasps.save(NAME)                                   # -> out/collisions/<NAME>_grasps.json and a summary line
"""
from __future__ import annotations

import json
import math

import fcl
import numpy as np

import collide          # PR 318's (lpbfvid.base puts its tree on the path)

from . import base

TOL = 2.0               # mm: a grasp whose gripper is further than this from its part closes on air


class _Events(list):
    """A robot's events list that tells the check about each event as it is appended."""

    def __init__(self, items, cb):
        super().__init__(items)
        self._cb = cb

    def append(self, ev):
        super().append(ev)
        self._cb(ev)


class GraspCheck:
    def __init__(self, sc, robots=None, fps=None):
        self.sc = sc
        robots = list(getattr(sc, "robots", ())) if robots is None else robots
        self.fps = fps or base.FPS
        self.rows: list[dict] = []
        self.checkers: dict[int, collide.Checker] = {}
        self.released: dict[int, tuple[int, str]] = {}       # robot -> (frame, group) of its last release
        for rb in robots:
            rb.events = _Events(rb.events, lambda ev, rb=rb: self._on(rb, ev))

    def _checker(self, rb):
        chk = self.checkers.get(id(rb))
        if chk is None:
            chk = self.checkers[id(rb)] = collide.Checker(rb)
        return chk

    def _on(self, rb, ev):
        if len(ev) < 3 or not ev[2]:
            return
        sc, n, grp = self.sc, ev[0], ev[2]
        if ev[1] == "release":
            self.released[id(rb)] = (n, grp)
            return
        if ev[1] != "grasp":
            return
        chk = self._checker(rb)
        chk.world.refresh()
        chk.arm.place(sc.world(rb.root), rb.q, rb.close)
        sub = collide._subtree(sc, grp)
        tools = set()                                     # what else the arm takes things with, by group
        if rb.held is not None:
            tools |= collide._subtree(sc, rb.held[0])
        rel = self.released.get(id(rb))
        if rel is not None and rel[0] == n:
            tools |= collide._subtree(sc, rel[1])
        tools -= sub
        prefix = getattr(rb, "prefix", "") + "_gr_"
        targets, effectors = [], list(chk.arm.grip.values())
        for b in chk.world.bodies.values():
            if not collide._visible(sc, b.name):
                continue
            mine = b.group in tools or (prefix != "_gr_" and b.group.startswith(prefix))
            if b.group in sub or mine:
                b.ensure()
                b.place(sc.world(b.group))
                (targets if b.group in sub else effectors).append(b)
        best = (math.inf, None, None)
        req = fcl.DistanceRequest()
        for e in effectors:
            for t in targets:
                res = fcl.DistanceResult()
                d = fcl.distance(e.obj, t.obj, req, res)
                if d < best[0]:
                    best = (d, e.name, t.name)
        d, gpart, tname = best
        tcp = np.asarray(rb.tcp_world())[:3, 3]
        self.rows.append(dict(frame=int(n), seconds=round(n / self.fps, 2), arm=getattr(rb, "prefix", ""), part=grp,
                              gap_mm=None if not math.isfinite(d) else round(max(d, 0.0), 1),
                              miss=not (math.isfinite(d) and d <= TOL),
                              taken_with=gpart, nearest=tname, part_meshes=len(targets),
                              tcp_world=[round(float(v), 1) for v in tcp]))

    def report(self, name):
        misses = [r for r in self.rows if r["miss"]]
        return dict(clip=name, grasps=len(self.rows), misses=len(misses), tol_mm=TOL, rows=self.rows,
                    method="at each grasp an arm records (robot.Robot.events), the shortest FCL distance from what "
                           "the arm takes things with (the gripper's parts at the arm's joints and closing, the meshes "
                           "drawn on the gripper's groups, what it holds, and a tool it let go of in the same frame) "
                           "to the visible meshes of the group the grasp names and its sub-groups; more than tol_mm "
                           "is a miss (the gripper closes on air)")

    def save(self, name):
        rep = self.report(name)
        out = base.OUT / "collisions" / f"{name}_grasps.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, indent=1) + "\n")
        worst = max((r["gap_mm"] or 0.0 for r in self.rows), default=0.0)
        print(f"{name}: grasps: {rep['grasps']} checked, {rep['misses']} more than {TOL:.0f} mm from their part "
              f"(largest gap {worst:.1f} mm) -> {out}", flush=True)
        for r in rep["rows"]:
            if r["miss"]:
                print(f"  miss at frame {r['frame']} ({r['seconds']} s): {r['arm']} on {r['part']}, "
                      f"{r['gap_mm']} mm from {r['nearest']}", flush=True)
        return rep
