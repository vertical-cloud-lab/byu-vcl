"""Round 18 (#303, PR #318): the lab's own floor props for the clips that build a floor of their own.

`setup_lab.build` draws the safety PR's Class D units (#379: `safety.PLACES`), the building's other safety assets
(`safety_other.PLACES`: showers, O2 monitors, ABC units on the racking), #452's point-of-use items
(`point_of_use.WATER`, `ITEMS`), the safety batch's 74 props and 16 zones (`point_of_use_batch.ENTRIES`, `ZONES`) and
the powder point by the rePowder (`powder_point.parts`). Chapters 2 and 3 stand on `animate.Lab` / `setup_lab.TwoLab`
and the turnaround on `atom_base.build`, which never drew any of them (round 16: "Chapters 2 and 3 and the turnaround
build their own floor ... which never drew the stations setup_lab.Floor adds"), so in chapter 3 the gap between the
Shuttles and the floor by the Aconity, where the lab has a B570 post with its kit board, were empty.

This draws them prop by prop (not the merged meshes `floor_meshes` caches), so a scene can take only the props on the
floor it has: `keep(x, y)` on each prop's anchor, and never the ones hung on what these scenes don't draw (the
racking, the walls, the roof). Every prop is a static part of the scene, so each clip's own audit checks it.

    import lab_props
    lab_props.add(sc, lambda x, y: -9000 < x < 9000 and -5300 < y < 1700)     # -> the actors added

VLAB_LAB_PROPS=0 leaves them out (the clips as they were).
"""
from __future__ import annotations

import os

import numpy as np

# kinds that hang on what the own-floor scenes don't draw: the racking and walls (exit signs, horn/strobes, the gallery
# glazing, the doors, wall cases and ABC units on the racking, the electrical bay in rack N), the roof (hydrogen heads,
# the Shuttles' vent fans, the exhaust headers that cross at 2.7 m); safety_other's ABC units and O2 monitors on the
# racking ("abc", "o2wall")
SKIP_BATCH = {"exitsign", "hornstrobe", "glazing", "door", "abcwall", "elecbay", "headers", "h2", "roofbox", "dome"}
SKIP_OTHER = {"abc", "o2wall"}
SKIP_POU = {"wallboard", "wallestop", "crossing"}


def _on() -> bool:
    return os.environ.get("VLAB_LAB_PROPS", "1") != "0"


def parts(keep, rects: list | None = None, below: float | None = None) -> dict:
    """{material: [PolyData, ...]} in the world, of every prop whose anchor (x, y) keep() accepts. rects (round 19): if
    given a list, each prop's plan box is appended to it as (label, (x0, x1, y0, y1), top z), for a check that works in
    plan (floor_clean_people's person)."""
    import point_of_use as PU
    import point_of_use_batch as PB
    import safety as S
    import safety_other as SO
    from scene import T, R
    by: dict = {}
    cur: dict = {}

    def put(mesh, mat):
        by.setdefault(mat, []).append(mesh)
        # the plan box leaves out what lies on the floor (a B570's 1 mm KEEP CLEAR marking runs 935 mm out in front of
        # its post, a bond plate is 3 mm): floor to walk and drive on, as collide.Movers' FLOOR_MM has it
        if rects is not None and mesh.n_points and mesh.bounds[5] > 6.0 and (below is None or mesh.bounds[4] < below):
            b = mesh.bounds
            lo, hi = cur.setdefault("lo", [b[0], b[2], b[4]]), cur.setdefault("hi", [b[1], b[3], b[5]])
            lo[:] = [min(lo[0], b[0]), min(lo[1], b[2]), min(lo[2], b[4])]
            hi[:] = [max(hi[0], b[1]), max(hi[1], b[3]), max(hi[2], b[5])]

    def done(label):
        if rects is not None and cur:
            rects.append((label, (cur["lo"][0], cur["hi"][0], cur["lo"][1], cur["hi"][1]), cur["hi"][2]))
        cur.clear()

    # #379's Class D units (safety.floor_parts, filtered)
    built = {}
    for station, kind, x, y, face, _ in S.PLACES:
        if not keep(x, y):
            continue
        if kind not in built:
            built[kind] = {"b570": lambda: S.post_parts(True, "lab"), "680r": S.w680r_parts,
                           "pail": S.pail_parts}[kind]()
        M = T((x, y, 0.0)) @ R((0, 0, 1), 0.0 if face < 0 else 180.0)
        for name, (mesh, mat) in built[kind].items():
            put(mesh.transform(M, inplace=False), mat)
        done(f"{station} {kind}")
    # the building's other assets (safety_other.floor_parts, filtered): showers, O2 posts; not what hangs on the racking
    built = {}
    for st, kind, x, y, face, _, ex in SO.PLACES:
        if kind in SKIP_OTHER or (ex.get("icpms") and not SO.ICPMS_ON_FLOOR) or not keep(x, y):
            continue
        key = (kind, ex.get("gas"))
        if key not in built:
            built[key] = {"shower": lambda: {**SO.shower_parts("lab"), **SO.mixer_parts()},
                          "o2": lambda: SO.o2_post_parts(ex["gas"], True)}[kind]()
        M = T((x, y, 0.0)) @ SO._rot(face)
        for name, (mesh, mat) in built[key].items():
            put(mesh.transform(M, inplace=False), mat)
        if kind == "shower":
            pvm = S._pv()
            z0 = 2560.0 + SO.MIXER["cab"][1] + 300.0
            feeds = [pvm.Cylinder(center=(x_, 0.0, (z0 + SO.ROOF_Z) / 2), direction=(0, 0, 1), radius=17.0,
                                  height=SO.ROOF_Z - z0, resolution=12).triangulate() for x_ in (-90.0, 90.0)]
            put(S._merge(feeds).transform(M, inplace=False), "galv")
        done(f"{st} {kind}")
    # #452's point-of-use units and items (point_of_use.floor_parts, filtered)
    cache: dict = {}
    entries = [(k, v[0], v[1], v[2], v[3], None) for k, v in PU.WATER.items()]
    entries += [(k, v[0], v[1], v[2], v[3], v[5]) for k, v in PU.ITEMS.items()]
    for key, kind, x, y, face, role in entries:
        if key == "fume hood" or (key == "east end" and SO.ICPMS_ON_FLOOR) or kind in SKIP_POU or not keep(x, y):
            continue
        ck = (kind, role)
        if ck not in cache:
            cache[ck] = PU.props(kind, role)
        M = T((x, y, 0.0)) @ SO._rot(face)
        for name, (mesh, mat) in cache[ck].items():
            put(mesh.transform(M, inplace=False), mat)
        done(key)
    # the safety batch (point_of_use_batch.floor_parts, filtered; no zones' tape: it marks the lab's own floor plan)
    if PB.ON:
        PB._mats()
        for key, e in PB.ENTRIES.items():
            if e["kind"] in SKIP_BATCH or e["kind"] in PB.WORLD_KINDS or not keep(e["x"], e["y"]):
                continue
            if e["kind"] == "wallcase" and not e.get("post"):
                continue                       # a wall case hangs on a wall or the racking unless it has its own post
            M = T((e["x"], e["y"], 0.0)) @ SO._rot(e["face"])
            for name, (mesh, mat) in PB.BUILDERS[e["kind"]](e).items():
                put(mesh.transform(M, inplace=False), mat)
            done(key)
    return by


def add(sc, keep, group: str = "util", powder_point: bool = False, M=None) -> list:
    """The props keep() accepts, merged by material, added to `sc` in `group`. -> the actor names. powder_point: also
    #369's powder point by the rePowder (powder_point.parts), as setup_lab.Floor draws it. M (round 19): a 4 x 4 taking
    the lab's world to the scene's frame, for a scene drawn in a frame of its own (the machining cell's, origin at its
    arm's pedestal); keep() still takes the props' world anchors."""
    if not _on():
        return []
    import safety as S
    Mx = None if M is None else np.asarray(M, float)
    names = []
    for mat, ms in parts(keep).items():
        m = S._merge(ms).clean().triangulate()
        if Mx is not None:
            m = m.transform(Mx, inplace=False)
        nm = f"labprops/{mat}"
        sc.add(nm, m, S.colour(mat), group, specular=S.MATS[mat][4])
        names.append(nm)
    if powder_point:
        import powder_point as PP
        for nm, (mesh, col, op) in PP.parts().items():
            if Mx is not None:
                mesh = mesh.transform(Mx, inplace=False)
            sc.add(f"powder_point/{nm}", mesh, col, group, opacity=op, specular=0.3)
            names.append(f"powder_point/{nm}")
    return names


def rects(keep, min_top: float = 6.0, below: float | None = None) -> list:
    """[(label, (x0, x1, y0, y1)), ...]: the plan box of each prop keep() accepts that stands more than min_top mm off
    the floor (a 3 mm bond plate is floor to walk or drive on, as collide.Movers' FLOOR_MM has it); powder point not
    included (powder_point.RECT is its own). below: only the parts that start lower than that (mm), e.g. a MiR250 and
    its cabinet's 780 mm, so a sign over it doesn't count."""
    out: list = []
    parts(keep, rects=out, below=below)
    return [(k, r) for k, r, top in out if top > min_top]


def box(x0: float, x1: float, y0: float, y1: float):
    """keep() for an axis-aligned part of the floor."""
    return lambda x, y: x0 <= x <= x1 and y0 <= y <= y1


if __name__ == "__main__":       # what a box would take: the props by module, without building a scene
    import sys
    b = [float(v) for v in sys.argv[1:5]] if len(sys.argv) >= 5 else [-9000.0, 9000.0, -5300.0, 1700.0]
    p = parts(box(*b))
    print({k: sum(m.n_cells for m in v) for k, v in p.items()})
