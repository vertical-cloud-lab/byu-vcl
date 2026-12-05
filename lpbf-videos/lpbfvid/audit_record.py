"""Collision audit of a recorded scene (lpbfvid/record.py's format), for video 1.

Videos 2 to 4 draw on PR 318's Scene, so PR 318's own audit runs on them (ARM_AUDIT=1: collide.Auditor, the arms and
what they hold, and collide.Movers, everything else that moves). Video 1 draws on DAL PR 266's own stage, which that
audit can't see. So video 1 is recorded (lpbfvid/vtkrecord.py, the stage-2 record) and the record is replayed here,
frame by frame, into a stand-in for PR 318's Scene and handed to the same collide.Movers, unchanged:

    xvfb-run -a python video1_build.py all --record out/record --record-only       # every chapter's record, not drawn
    python -m lpbfvid.audit_record out/record/v1_kit [out/record/v1_chamber ...]   # -> out/collisions/<name>.json

Movers' rules (PR 318's round 11): a group "moves" in a frame when its matrix changed; groups that moved by the same
rigid motion are one cluster and aren't checked against each other; every visible body of a moving group is checked
against every other visible body; the contacts a group had at its last pose before it started moving are its
baseline and left out while it keeps moving; a new contact counts when collide.depth puts it deeper than 1.5 mm. In
video 1 every part is its own group, and a sub-assembly that moves moves all its parts by one motion, so a part
seated in another (a screw in its hole, a bearing on its journal) is either in the same cluster or in its baseline.

What a moving part may touch on purpose, and so is reported apart (``expected``, by kind) rather than as a collision:
in the machining chapters, DAL's render_build.machine_op draws each operation as three stage extras under one key, the
finished part (``<key>``), the stock still to come off (``<key>-rest``, re-meshed every frame) and a schematic cutter
(``<key>-tool``) riding the cut plane in a zigzag; render_machining adds the fixtures (``fx-*``) that hold the part.
The labels come from video1_build.py (DAL's part names and stage keys). Kinds:

    cut       the cutter in the stock it removes: the machining itself
    overcut   the cutter past the removed volume's footprint into the finished part's walls: DAL's cutter is sized
              from the removed volume's smallest extent (3-16 mm) and its zigzag keeps only min(6 mm, a quarter of the
              extent) from the edges, so its side reaches into the part it is cutting. A drawing approximation (a real
              tool path stays in the removed volume), and DAL PR 266's to change, not ours
    stock     the finished part against the stock still on it (they share the cut plane by construction), or two
              operations' extras on one workpiece against each other
    weld      the welding torch at the joint it welds
    tool      the cutter's own pieces (holder, flutes) against each other
    fixture   a fixture against the part it holds, or the stock on it

A part that changes its mesh (the stock as it is cut) is re-read when it does.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

from . import base   # noqa: F401  (puts PR 318's vertical-lab on sys.path)

import collide        # noqa: E402  (PR 318)
import pyvista as pv  # noqa: E402

OUT = base.OUT / "collisions"


def _role(label):
    """(op key, role) of a machining extra's label: role 'tool', 'rest', 'part' or 'fixture'; None for anything else."""
    if not label.startswith("extra:"):
        return None
    k = label[len("extra:"):]
    if k.startswith("fx-"):
        return ("fx", "fixture")
    if k == "torch":
        return ("torch", "torch")
    for suf in ("tool", "rest"):
        if k.endswith("-" + suf):
            return (k[: -len(suf) - 1], suf)
    if k.startswith(("ch-", "m-", "h", "J:", "FR-")) or k in ("part",):
        return (k, "part")
    return None


def kind(a, b):
    """The machining kind of a contact between labels a and b (see the module's docstring), or None: a collision."""
    ra, rb = _role(a), _role(b)
    if ra is None or rb is None:
        return None
    roles = {ra[1], rb[1]}
    # one workpiece can carry several operations' extras at once (a flange and its spigot, cut from one blank), so a
    # cutter in another operation's stock is still that workpiece being cut
    if roles == {"tool"}:
        return "tool"
    if roles == {"tool", "rest"}:
        return "cut"
    if roles == {"tool", "part"}:
        return "overcut"
    if roles == {"part", "rest"} or roles == {"part"} or roles == {"rest"}:
        return "stock"
    if "torch" in roles and roles & {"part", "rest"}:
        return "weld"
    if "fixture" in roles and roles & {"part", "rest", "tool", "fixture"}:
        return "fixture"
    return None


class _Mapper:
    __slots__ = ("data",)

    def __init__(self, data):
        self.data = data

    def GetMapper(self):
        return self

    def GetInput(self):
        return self.data


class Replay:
    """The attributes collide.Movers reads from a Scene, set frame by frame from a record."""

    def __init__(self, root):
        root = Path(root)
        self.index = json.loads((root / "index.json").read_text())
        self.data = np.load(root / "data.npz")
        self.name = self.index["name"]
        self.n_frames = int(self.index["n_frames"])
        self.fps = float(self.index["fps"])
        self.gname = {int(v): k for k, v in self.index["groups"].items()} if isinstance(self.index["groups"], dict) \
            else {}
        self.actors, self.group_of, self.alpha, self.base_alpha = {}, {}, {}, {}
        self.cutrole, self.ghost_of, self.parent, self.gmat = {}, {}, {}, {}
        self.fluids, self.soft = set(), set()
        self.n, self.label = 0, ""
        self.recs = [a for a in self.index["actors"] if a.get("kind", "mesh") != "points"]
        self.label_of = {a["name"]: a.get("label", "") for a in self.recs}
        self._mesh_cache = {}
        self._cur_mesh = {}
        self.gkeys = {}
        for k in self.data.files:
            if k.startswith("g") and k.endswith("f"):
                gid = int(k[1:-1])
                self.gkeys[gid] = (self.data[k], self.data[f"g{gid}m"].reshape(-1, 4, 4).astype(float))

    @staticmethod
    def _at(keys, f):
        """The entry of a [[frame, ...], ...] list in force at frame f (None before the first)."""
        cur = None
        for k in keys:
            if k[0] > f:
                break
            cur = k
        return cur

    def _mesh(self, k):
        m = self._mesh_cache.get(k)
        if m is None:
            v = self.data[f"m{k}v"].astype(float)
            fc = self.data[f"m{k}f"].astype(np.int64)
            faces = np.hstack([np.full((len(fc), 1), 3, np.int64), fc]).ravel()
            m = self._mesh_cache[k] = pv.PolyData(v, faces)
        return m

    def frame(self, f):
        """Set the stand-in to frame f."""
        self.n = f
        for a in self.recs:
            nm = a["name"]
            mk = self._at(a["meshes"], f)
            if mk is None:
                self.alpha[nm] = 0.0
                continue
            if self._cur_mesh.get(nm) != mk[1]:
                self._cur_mesh[nm] = mk[1]
                self.actors[nm] = _Mapper(self._mesh(mk[1]))
            gk = self._at(a.get("groups") or [[0, 0]], f)
            gid = int(gk[1])
            g = self.gname.get(gid, f"g{gid}")
            self.group_of[nm] = g
            keys = self.gkeys.get(gid)
            if keys is not None:
                fr, mats = keys
                i = int(np.searchsorted(fr, f, side="right")) - 1
                self.gmat[g] = mats[max(i, 0)]
            else:
                self.gmat.setdefault(g, np.eye(4))
            vk = self._at(a["vis"], f)
            self.alpha[nm] = (float(vk[2]) if vk[1] else 0.0) if vk is not None else 1.0
            self.base_alpha[nm] = 1.0


def audit(root, every=1):
    rp = Replay(root)
    mv = collide.Movers(rp)
    t0 = time.time()
    for f in range(0, rp.n_frames, every):
        rp.frame(f)
        mv(rp)
    rep = mv.report()
    # split the machining's own contacts from collisions, pair by pair: a run is a collision if any pair in it is
    lab = rp.label_of
    runs, exp, kinds = [], [], {}
    for r in rep["runs"]:
        coll = False
        for p in r["pairs"]:
            p["body_label"], p["other_label"] = lab.get(p["body"], ""), lab.get(p["other"], "")
            p["kind"] = kind(p["body_label"], p["other_label"])
            coll |= p["kind"] is None
            if p["kind"]:
                k = kinds.setdefault(p["kind"], dict(frames=0, deepest_mm=0.0))
                k["frames"] += r["frames"]
                k["deepest_mm"] = max(k["deepest_mm"], float(p.get("depth_mm") or 0.0))
        if coll:
            r["pairs"] = [p for p in r["pairs"] if p["kind"] is None] + [p for p in r["pairs"] if p["kind"]]
        (runs if coll else exp).append(r)
    out = dict(clip=rp.name, frames=rp.n_frames, fps=rp.fps, every=every, frames_checked=rep["frames_checked"],
               frames_moving=rep["frames_moving"],
               frames_with_collisions=sum(r["frames"] for r in runs), runs=runs,
               expected_frames=sum(r["frames"] for r in exp), expected_kinds=kinds, expected=exp,
               fcl_pairs_checked=rep["fcl_pairs_checked"], seconds=round(time.time() - t0, 1), rules=rep["rules"],
               method="lpbfvid.audit_record: the stage-2 record replayed into PR 318's collide.Movers, every frame")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{rp.name}.json"
    path.write_text(json.dumps(out, indent=1))
    print(f"{rp.name}: {out['frames_with_collisions']} of {rp.n_frames} frames with collisions "
          f"({len(runs)} runs), {out['expected_frames']} with only the machining's own contacts "
          f"({', '.join(k + ' ' + str(v['frames']) for k, v in kinds.items())}); "
          f"{out['seconds']} s -> {path}", flush=True)
    for r in runs[:40]:
        p = r["pairs"][0]
        print(f"   frames {r['first_frame']}-{r['last_frame']} ({r['frames']}): {p['body_label'] or p['body']} into "
              f"{p['other_label'] or p['other']}, {p['depth_mm']} mm", flush=True)
    return out


if __name__ == "__main__":
    for root in sys.argv[1:]:
        audit(root)
