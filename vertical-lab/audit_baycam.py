"""collide.py's arm audit of a clip with the bays' overhead cameras in it, and how close the arm comes to them (#303;
PR #321's audit_baycam.py of round 5, ported onto today's code in round 21).

services.py checks a bay unit against reach.py's poses (bay_arm_clearance()). This checks the units along a clip's own
arm paths: every frame of every arm move is checked against them with everything else (collide.Auditor), and the
closest approach of the arm, its gripper and whatever it holds to any bay-camera part is measured (FCL distance on the
same meshes). No frames are rendered.

    ARM_AUDIT=1 ARM_AUDIT_TAG=baycam xvfb-run -a python3 audit_baycam.py animate.py workflow
        # -> out/collisions/<clip>_baycam.json: the clip's audit, with a "bay_camera" section added (PR #321's usage)
    ARM_AUDIT=1 VLAB_ONLY_TRAYS=B xvfb-run -a python3 audit_baycam.py audit_mir.py alloy_charge.py
        # with audit_mir.py in the chain, and no tag: one pass gives out/collisions/<clip>.json (the clip's own audit,
        # as it writes it), <clip>_mir.json (the MiR250 bodies) and <clip>_baycam.json (the audit with the section)

What changed from PR #321's version. Then no clip but services.py's own had the camera, so the script added one. Since
round 14, setup_lab.build hangs two units from each bay's roof (setup_lab.add_bay_cams), so every clip built on it has
them already, and its own audit already checks the arm against them: for those the script adds nothing and only
measures. A clip on a floor of its own with no bay camera (group "baycam": chapters 2 and 3) still gets them before its
first step, at both Shuttles' bays as the lab has them (BAYCAM_BAYS=1: Shuttle 1's only, as PR #321's did). The clip
doesn't draw them, so its video doesn't show them; the check says whether its arm paths would clear them. The
"bay_camera" section says which it was.
"""
from __future__ import annotations

import json
import os
import runpy
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.chdir(HERE)
if not os.environ.get("ARM_AUDIT"):
    sys.exit("set ARM_AUDIT=1 (and ARM_AUDIT_TAG=baycam, so the clip's own audit isn't overwritten)")
import scene  # noqa: E402
import services  # noqa: E402

CAM = ("baycam",)            # services.bay_groups: baycam, baycamrig, ...pan, ...head, baycamf..., and "2" at Shuttle 2
BAYS = int(os.environ.get("BAYCAM_BAYS", "2"))     # for a clip without them: 2 = both Shuttles' bays, 1 = Shuttle 1's
# round 21 (V4, #518): BAYCAM_STEPS=<mm> also records, for every sub-step, the nearest approach under that many mm (the
# report's "steps_under_mm", and a line printed per sub-step), to find which move to change
STEPS_MM = float(os.environ.get("BAYCAM_STEPS", "0") or 0)


def cam_groups(sc) -> list[str]:
    return sorted({g for g in sc.group_of.values() if g.startswith(CAM)})


class Clearance:
    """A frame hook, after collide.Auditor's: the least distance from any arm's links, gripper parts and held bodies
    to any visible bay-camera body, with the frame it happens in. The auditor has placed all of them for this frame.
    A pair is only measured when its boxes are nearer than the least so far, so it costs little."""

    def __init__(self):
        self.best = dict(mm=float("inf"))
        self.frames = self.measured = 0
        self.steps: list[dict] = []          # BAYCAM_STEPS: each sub-step's nearest approach under STEPS_MM
        self._step = None

    def __call__(self, sc):
        import collide
        import fcl
        aud, world = sc.auditor, getattr(sc, "_collide_world", None)
        if aud is None or world is None:
            return
        self.frames += 1
        cams = [b for b in world.bodies.values() if b.group.startswith(CAM) and b.tf is not None
                and collide._visible(sc, b.name)]
        if not cams:
            return
        boxes = [b.box(b.tf) for b in cams]
        for rb in getattr(sc, "robots", []):
            chk = aud.checkers.get(rb.prefix)
            if chk is None:
                continue
            parts = [("arm " + b.name, b) for b in chk.arm.links.values()] + \
                    [("gripper " + b.name, b) for b in chk.arm.grip.values()] + \
                    [("held " + b.name, b) for b in chk.held_bodies if collide._visible(sc, b.name)]
            if STEPS_MM > 0:
                k = len(sc.substeps)                     # the sub-step this frame belongs to
                if self._step is None or self._step["step"] != k:
                    if self._step is not None and self._step["mm"] != float("inf"):
                        self._step["frames"] = sc.n - self._step["first"]      # the sub-step's length, to name the move
                    self._step = dict(step=k, label=sc.label, caption=sc.caption[:90], mm=float("inf"), first=sc.n)
                cur = self._step
            for what, a in parts:
                if a.tf is None:
                    continue
                alo, ahi = a.box(a.tf)
                for c, (clo, chi) in zip(cams, boxes):
                    gap = float(np.linalg.norm(np.maximum(0.0, np.maximum(alo - chi, clo - ahi))))
                    lim = max(self.best["mm"], min(STEPS_MM, cur["mm"])) if STEPS_MM > 0 else self.best["mm"]
                    if gap >= lim:
                        continue
                    c.ensure()
                    d = float(fcl.distance(a.obj, c.obj, fcl.DistanceRequest(), fcl.DistanceResult()))
                    self.measured += 1
                    if d < self.best["mm"]:
                        self.best = dict(mm=d, frame=sc.n, label=sc.label, arm=rb.prefix, part=what, camera=c.name,
                                         camera_group=c.group)
                    if STEPS_MM > 0 and d < min(STEPS_MM, cur["mm"]):
                        if cur["mm"] == float("inf"):
                            self.steps.append(cur)
                        cur.update(mm=round(d, 1), frame=sc.n, arm=rb.prefix, part=what, camera=c.name)


_init, _step, _save, state = scene.Scene.__init__, scene.Scene.step, scene.Scene.save, {}


def init(self, *a, **k):
    _init(self, *a, **k)
    state[id(self)] = dict(clr=Clearance(), added=None)
    self.frame_hooks.append(state[id(self)]["clr"])          # after the auditor's own hook (Scene.__init__ adds it first)


def step(self, *a, **k):
    st = state.get(id(self))
    if st is not None and st["added"] is None:               # before the clip's first step: its scene is built
        if cam_groups(self):
            st["added"] = False
            print(f"{self.name}: the bay cameras are in this scene already ({', '.join(cam_groups(self))})", flush=True)
        else:
            services.add_bay_camera(self)                    # collide.World.refresh() picks its actors up
            st["added"] = "at Shuttle 1's bay (services.add_bay_camera)"
            if BAYS == 2:                                    # as setup_lab.add_bay_cams hangs them: both bays
                import setup_lab
                services.add_bay_camera(self, x=setup_lab.X2, tag="2")
                st["added"] = "at both Shuttles' bays, where setup_lab.add_bay_cams hangs them"
            print(f"{self.name}: bay cameras added {st['added']}", flush=True)
    return _step(self, *a, **k)


def save(self):
    rep = _save(self)
    st = state.pop(id(self), None)
    if st is None or not isinstance(rep, dict):
        return rep
    tag = os.environ.get("ARM_AUDIT_TAG", "")
    # <clip>_baycam.json with the tag "baycam" (the auditor's own file, written again with the section) or with no tag
    # (beside the clip's own <clip>.json, which is left as the auditor wrote it); <clip>_<tag>_baycam.json otherwise
    path = HERE / "out" / "collisions" / f"{self.name}{'_' + tag if tag not in ('', 'baycam') else ''}_baycam.json"
    clr, groups = st["clr"], cam_groups(self)

    def cam_runs(runs):
        """The runs that name a bay-camera group or body anywhere: an arm run's pairs give the other's group and its
        "bodies" the meshes; a mover run's pairs give the moving body, the other body and its group."""
        return [r for r in runs if any("baycam" in str(v) for q in r.get("pairs", []) for v in q.values())
                or any("baycam" in str(b) for b in r.get("bodies", []))]
    arm_runs = cam_runs(rep.get("runs", []))
    mv_runs = cam_runs((rep.get("movers") or {}).get("runs", []))
    best = dict(clr.best)
    if best["mm"] == float("inf"):
        best = None
    else:
        best["mm"] = round(best["mm"], 1)
    rep["bay_camera"] = dict(
        in_scene=(f"added by audit_baycam.py {st['added']}: this clip's own scene has none" if st["added"]
                  else "already in the clip's scene (setup_lab.add_bay_cams, since round 14)"),
        groups=groups,
        bodies=sum(1 for g in self.group_of.values() if g.startswith(CAM)),
        arm_frames_in_collision_with_it=sum(r["frames"] for r in arm_runs),
        mover_frames_in_collision_with_it=sum(r["frames"] for r in mv_runs),
        closest_approach=best,
        frames_measured=clr.frames,
        distance_queries=clr.measured,
        **({"steps_under_mm": dict(mm=STEPS_MM, steps=clr.steps)} if STEPS_MM > 0 else {}),
        method="FCL distance between each arm link, gripper part and held body and each visible bay-camera body, "
               "every checked frame, on the meshes collide.py checks (arm links decimated to 8000 triangles); a "
               "negative or zero distance would be a collision, which the audit above counts",
        by="audit_baycam.py (round 21)")
    path.write_text(json.dumps(rep, indent=1) + "\n")
    b = rep["bay_camera"]
    for t in clr.steps:
        print(f"{self.name}: sub-step {t['step']} ({t['label']}, frames {t['first']}+{t.get('frames', '?')}) nearest "
              f"{t['mm']} mm at frame {t['frame']}: {t['part']} "
              f"to {t['camera']} | {t['caption']}", flush=True)
    print(f"{self.name}: bay cameras ({len(groups)} groups, {b['bodies']} bodies): {b['arm_frames_in_collision_with_it']} "
          f"arm frames and {b['mover_frames_in_collision_with_it']} mover frames in collision with them; closest "
          f"approach {best} -> {path.relative_to(HERE)}", flush=True)
    return rep


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    scene.Scene.__init__, scene.Scene.step, scene.Scene.save = init, step, save
    script, sys.argv = sys.argv[1], sys.argv[1:]
    runpy.run_path(script, run_name="__main__")
