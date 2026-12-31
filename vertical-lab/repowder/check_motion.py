"""Collision check of the rePowder's moving parts (PR 318, 2026-12-31): every joint in model.joints() swept from shut
(0) to open (1), its parts tested against every other part of the machine on their triangle meshes with FCL.

A pair already in contact when everything is shut is "as built" (a lid on its seat, a loop on its keeper, a bolt in
its housing); a pair that comes into contact only during the sweep is an interference. Both are listed, so an
as-built contact that shouldn't be there (the lid in the measured cabinet front) shows too.

    python3 repowder/check_motion.py                      # the model now, cup off (as at the machine)
    python3 repowder/check_motion.py --cup                # with the cup on, as the scenes draw it
    python3 repowder/check_motion.py --before 0f56c89     # the model before the refinement, the same way
        -> out/repowder_model/check_motion[_cup][_<rev>].json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_dims import OUT, load_model  # noqa: E402

STEPS = 31
SKIP_GROUPS = {"utilities"}               # the cylinder, pump, heat exchanger and air unit stand clear on the floor
# the ultrasonic stack rides the door, as the scenes parent it (alloy_atomize.load_rp: stack -> door)
RIDES = {"door": ("connector", "plate", "upper_sonotrode", "sonotrode", "booster", "transducer", "stack_cover")}


def fcl_model(mesh):
    import fcl
    tri = mesh.triangulate()
    f = tri.faces.reshape(-1, 4)[:, 1:]
    m = fcl.BVHModel()
    m.beginModel(len(tri.points), len(f))
    m.addSubModel(np.asarray(tri.points, float), np.asarray(f, np.int32))
    m.endModel()
    return m, np.asarray(tri.points, float)


def run(M, cup: bool) -> dict:
    import fcl
    import inspect
    every = M.parts(cup=cup) if "cup" in inspect.signature(M.parts).parameters else M.parts()   # older: no cup flag
    parts = [p for p in every if p.group not in SKIP_GROUPS and p.name != "floor"]
    joints = M.joints()
    owner = {}
    for jn, j in joints.items():
        for pn in (*j["parts"], *RIDES.get(jn, ())):
            owner[pn] = jn
    objs = {}
    for p in parts:
        mesh = M.tess(p.shape, max(p.tol, 0.3))
        if mesh is None or mesh.n_points == 0:
            continue
        model, pts = fcl_model(mesh)
        objs[p.name] = (fcl.CollisionObject(model, fcl.Transform()), pts)

    def family(jn):
        out = {jn}
        while joints[jn].get("parent"):
            jn = joints[jn]["parent"]
            out.add(jn)
        return out

    def place(values):
        for name, (o, _) in objs.items():
            jn = owner.get(name)
            m = M.joint_world(jn, values) if jn else np.eye(4)
            o.setTransform(fcl.Transform(m[:3, :3], m[:3, 3]))

    def touching(a, b):
        req, res = fcl.CollisionRequest(), fcl.CollisionResult()
        return fcl.collide(objs[a][0], objs[b][0], req, res) > 0

    def gap(a, b):
        req, res = fcl.DistanceRequest(), fcl.DistanceResult()
        return float(fcl.distance(objs[a][0], objs[b][0], req, res))

    place({})
    names = list(objs)
    rest = set()
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if touching(a, b):
                rest.add(tuple(sorted((a, b))))
    report = {"cup": cup, "steps": STEPS, "as_built_contacts": sorted(map(list, rest)), "joints": {}}
    for jn, j in joints.items():
        movers = [n for n in (*j["parts"], *RIDES.get(jn, ())) if n in objs]
        if not movers:
            continue
        fam = family(jn)
        others = [n for n in names if n not in movers and owner.get(n) not in fam - {jn}]
        new, kept, closest = {}, set(), {}
        for k in range(STEPS):
            v = k / (STEPS - 1)
            vals = {f: v for f in fam}
            place(vals)
            for a in movers:
                for b in others:
                    pair = tuple(sorted((a, b)))
                    hit = touching(a, b)
                    if hit and pair in rest:
                        kept.add(pair)
                    elif hit:
                        new.setdefault(f"{a} / {b}", []).append(round(v, 3))
                    elif k in (0, STEPS // 2, STEPS - 1) or k % 5 == 0:
                        d = gap(a, b)
                        if d < closest.get(b, (1e9,))[0]:
                            closest[b] = (round(d, 1), round(v, 3))
        near = sorted(((d, v, b) for b, (d, v) in closest.items()))[:3]
        report["joints"][jn] = {
            "parts": movers, "deg_or_mm": j.get("deg", j.get("vec")),
            "interferences": {k: [min(vs), max(vs)] for k, vs in new.items()},
            "as_built_contacts_held": sorted(" / ".join(p) for p in kept),
            "closest_clear": [dict(part=b, mm=d, at=v) for d, v, b in near],
        }
    place({})
    return report


def main(argv):
    rev = argv[argv.index("--before") + 1] if "--before" in argv else None
    cup = "--cup" in argv
    M = load_model(rev)
    rep = run(M, cup)
    rep["model"] = rev or "now"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"check_motion{'_cup' if cup else ''}{'_' + rev if rev else ''}.json"
    path.write_text(json.dumps(rep, indent=1))
    n = sum(len(j["interferences"]) for j in rep["joints"].values())
    print(f"{path.name}: {len(rep['joints'])} joints, {n} interference pair(s)")
    for jn, j in rep["joints"].items():
        print(f"  {jn:13s} interferences: {j['interferences'] or 'none'}; closest: "
              + ", ".join(f"{c['part']} {c['mm']} mm" for c in j["closest_clear"]))
    print("  as built, touching:", "; ".join(" / ".join(p) for p in rep["as_built_contacts"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
