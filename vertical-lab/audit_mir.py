"""collide.py's audit of a clip with warehouse.MirCheck added for every MiR250 in it (#303; PR #321's audit_mir.py of
round 5, ported onto today's code in round 21): the MiR250's own body, cabinet, carriers and whatever stands on them,
against everything visible, every frame, at any depth. collide.py's arm check leaves out the base the arm rides on;
its movers check (round 11) does see the base, but only a new contact deeper than 1.5 mm.

    ARM_AUDIT=1 VLAB_ONLY_TRAYS=B xvfb-run -a python3 audit_mir.py alloy_charge.py
    ARM_AUDIT=1 xvfb-run -a python3 audit_mir.py alloy_print.py
    ARM_AUDIT=1 xvfb-run -a python3 audit_mir.py animate.py workflow
        # -> out/collisions/<clip>.json (the arms and the movers, as the clip's own audit writes it)
        #    and out/collisions/<clip>_mir.json (the MiR250 bodies)
    ARM_AUDIT_TAG=x ...                     # -> <clip>_x.json and <clip>_x_mir.json, the committed audits left alone
    ARM_AUDIT=1 ... python3 audit_baycam.py audit_mir.py alloy_charge.py     # both audits in one pass (audit_baycam.py)

No frames are rendered. Use a clip's own VLAB_ONLY_TRAYS and VIZ3D_FPS (render_r16.py's job table), so the frames are
the ones its video has.

What changed from PR #321's version: the units are found in the scene instead of being named ("amr" with the arm "ur"
then). A unit is any group that carries props.mir250()'s body (setup_lab.Unit's "unit0", alloy_atomize.Mir's "amr" and
"amrB", icpms.py's and animate.py's "amr"), and its arm is the robot whose base stands on it. A parked unit whose arm
the clip doesn't drive (it isn't in sc.robots, so collide.py doesn't check it) is checked whole, arm included. They are
looked for again every frame, so a unit that comes in later is checked from then on. A clip that checks its own
MiR250s (chapter 5's alloy_workflow.py, warehouse.py) is left to it: its own check writes the same file.

Round 21 (V5): ALLOW names the contacts a clip is designed to make with a part a unit carries, one by one: today only
atom_container's stripper, where the bar on MiR250 1 holds the used head's ferrule and the head falls into the can
beside it. An entry covers one clip, one step, one unit and its named pairs, only while the other body is free (in no
group: let go, not carried) and only to collide.DEPTH_MM (1.5 mm) deep; every other contact in the same frame still
counts. What it allows is reported apart, under "allowed", with the deepest reading.
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.chdir(HERE)
if not os.environ.get("ARM_AUDIT"):
    sys.exit("set ARM_AUDIT=1")
import scene  # noqa: E402
import warehouse as WH  # noqa: E402

BODY = "amr body"            # props.mir250()'s first mesh: every unit is drawn with it, named "<group>/amr body"

# round 21 (V5, PR #318). Sterling, 2026-12-06: "If that is the designed strip, give audit_mir.py a narrow, named
# allowance for it rather than a general one". Each entry: the clip, its step's label, the unit, and (the unit's part,
# the other body's group) pairs; see the docstring for the rest of the conditions.
ALLOW = {
    "atom_container's stripper": dict(
        clip="atom_container", label="4/8", unit="amr",    # "4/6" until 2026-12-24, when the clip got the new cup's steps
        pairs=(("atc head stripper bar (ours)", "atc head1"), ("atc head waste can (ours)", "atc head1")),
        why="atom_container.py's step 4/8 with atom_brush.py's stripper: the brush's shaft drops into the 20 mm slot "
            "of a bar across the waste can's mouth and pulls back; 3 mm into the pull the bar stops the head's 22 mm "
            "ferrule, the head comes off the spigot and rests against the bar until it falls into the can. The bar "
            "and the can ride on MiR250 1 ('amr'), so the freed head touches parts that unit carries, by design "
            "(Q2's 23 frames, PR #540: 22 against the bar, one landing in the can)"),
}


def units(sc) -> dict[str, str | None]:
    """{a MiR250's group: its arm's prefix} for the scene as it is now. None for a unit with no arm among the clip's
    robots: a unit without one, or a parked unit whose arm the clip took off sc.robots (alloy_charge.py keeps only the
    working unit's). collide.py doesn't check such an arm, so here it is checked with the rest of its unit."""
    groups = {g for n, g in sc.group_of.items() if n == f"{g}/{BODY}"}
    out: dict[str, str | None] = {g: None for g in sorted(groups)}
    for rb in getattr(sc, "robots", []):
        g = rb.root
        for _ in range(32):                     # up the arm's parents: root -> (cabinet ->) the unit's group
            if g in groups or g not in sc.parent:
                break
            g = sc.parent[g]
        if g in groups:
            out[g] = rb.prefix
    return out


class AutoMirCheck(WH.MirCheck):
    """warehouse.MirCheck for whatever MiR250s the scene has, found each frame."""

    __doc__ = WH.MirCheck.__doc__               # the report's "method" is the check's own description

    def __init__(self, sc):
        super().__init__(sc, ())
        self.off = False
        self.seen: dict[str, str | None] = {}

    def __call__(self, sc):
        if self.off:
            return
        if any(isinstance(h, WH.MirCheck) and h is not self for h in sc.frame_hooks):
            self.off = True                     # the clip checks its own units (alloy_workflow.py, warehouse.py)
            print(f"{sc.name}: this clip has its own MiR250 check; audit_mir.py adds nothing", flush=True)
            return
        found = units(sc)
        if found != self.seen:
            self.seen = found
            self.names = tuple(found)
            self.arms = {g: p for g, p in found.items() if p is not None}
            print(f"{sc.name}: MiR250 units at frame {sc.n}: "
                  + (", ".join(f"{g} (arm {p})" if p else f"{g} (no working arm)" for g, p in found.items())
                     or "none"),
                  flush=True)
        if self.names:
            super().__call__(sc)
            self.allow(sc)
        else:
            self.frames.append(dict(n=sc.n, label=sc.label, hits=[]))

    def allow(self, sc):
        """Move this frame's hits that an ALLOW entry covers to the frame's "allowed", each with its depth."""
        fr = self.frames[-1]
        rules = {k: r for k, r in ALLOW.items() if r["clip"] == sc.name and r["label"] == fr["label"]}
        if not rules or not fr["hits"]:
            return
        import collide
        world = sc._collide_world
        keep, ok = [], []
        for unit, part, other, group in fr["hits"]:
            name = next((k for k, r in rules.items() if r["unit"] == unit and (part, group) in r["pairs"]
                         and group not in sc.parent), None)          # in no group: let go, not carried
            d = None
            if name is not None:
                mine = collide._subtree(sc, unit)
                bx = next((b for n, b in world.bodies.items() if n.split("/", 1)[-1] == part and b.group in mine),
                          None)
                by = world.bodies.get(other)
                if bx is not None and by is not None:
                    d = collide.depth(bx, by, upto=collide.DEPTH_MM)
            if d is not None and d <= collide.DEPTH_MM:
                ok.append((unit, part, group, d, name))
            else:
                keep.append((unit, part, other, group))
        fr["hits"], fr["allowed"] = keep, ok

    def save(self):
        if self.off:
            return None
        rep = super().save()
        # which units were checked, and with which arm left to collide.py's own check
        import json
        tag = os.environ.get("ARM_AUDIT_TAG", "")
        path = WH.OUT / "collisions" / f"{self.sc.name}{'_' + tag if tag else ''}_mir.json"
        rep["units"] = {g: (f"its arm {p} is left to collide.py's arm check" if p else
                            "no arm among the clip's robots: all of it is checked here, a parked arm included")
                        for g, p in self.seen.items()}
        rep["by"] = "audit_mir.py (round 21): the units found in the scene (a group with props.mir250()'s body)"
        allowed = []                            # round 21 (V5): what ALLOW covered, in runs as MirCheck.save's
        for prev, fr in zip([None] + self.frames[:-1], self.frames):
            got = fr.get("allowed") or []
            if not got:
                continue
            key = sorted({(u, p, o, k) for u, p, o, _, k in got})
            deep = max(d for _, _, _, d, _ in got)
            r = allowed[-1] if allowed else None
            if r and r["_key"] == key and r["label"] == fr["label"] and prev and prev["n"] == r["last_frame"]:
                r["last_frame"], r["frames"] = fr["n"], r["frames"] + 1
                r["deepest_mm"] = max(r["deepest_mm"], deep)
            else:
                allowed.append(dict(allowance=key[0][3], label=fr["label"], first_frame=fr["n"], last_frame=fr["n"],
                                    frames=1, deepest_mm=deep, _key=key,
                                    pairs=[dict(unit=u, part=p, other=o) for u, p, o, _ in key]))
        for r in allowed:
            r.pop("_key")
        mine = {k: dict(r, pairs=[list(pr) for pr in r["pairs"]]) for k, r in ALLOW.items() if r["clip"] == self.sc.name}
        if mine or allowed:
            import collide
            rep["allowances"] = mine
            rep["allowance_rule"] = (f"a named pair, in its step, on its unit, while the other body is in no group, "
                                     f"no deeper than collide.DEPTH_MM ({collide.DEPTH_MM:g} mm) by collide.depth")
            rep["frames_allowed"] = sum(r["frames"] for r in allowed)
            rep["allowed"] = allowed
            print(f"{self.sc.name}: {rep['frames_allowed']} frames of named, designed contact allowed "
                  f"({', '.join(sorted({r['allowance'] for r in allowed})) or 'none'}), deepest "
                  f"{max([r['deepest_mm'] for r in allowed] or [0.0]):g} mm", flush=True)
        path.write_text(json.dumps(rep, indent=1) + "\n")
        return rep


_init, _save, checks = scene.Scene.__init__, scene.Scene.save, {}


def init(self, *a, **k):
    _init(self, *a, **k)
    checks[id(self)] = AutoMirCheck(self)
    self.frame_hooks.append(checks[id(self)])


def save(self):
    out = _save(self)
    if id(self) in checks:
        checks.pop(id(self)).save()
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    scene.Scene.__init__, scene.Scene.save = init, save
    script = Path(sys.argv[1]).stem + ".py"          # "alloy_print" or "alloy_print.py", as PR #321's took it
    sys.argv = [script] + sys.argv[2:]
    runpy.run_path(script, run_name="__main__")
