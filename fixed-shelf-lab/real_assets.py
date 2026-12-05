"""The lab's real equipment models in the fixed-shelf film, reused from PR #318 (issue 505).

Sterling on #505 (2026-12-05): "Reuse the real assets wherever applicable." The first cut drew every instrument, arm and
person as boxes and rods. ``install()`` swaps in PR #318's models, from its ``vertical-lab/`` at commit cf85d25, so
the shots in ``film.py`` draw them without other changes:

* **Opentrons OT-2:** Opentrons' own reference STEP, fetched and hash-checked by PR #318's ``lab_models/vendor.py``.
* **Bambu Lab A1 mini and H2D, the CubXL:** the lab's CadQuery models (``lab_models/equipment.py``, from vendor
  drawings and specs), tessellated by PR #318's ``lab.py``.
* **A&D HR-202i balance:** ``lab_models/labware.py`` (the multi-doser's balance).
* **The gantry arm:** a UR12e (UR's 2025 name for the UR10e, whose meshes it uses) with a Robotiq 2F-85 and a RealSense
  D405 on the wrist: PR #318's ``ur_arm.py``, the makers' own ROS 2 descriptions, posed by its closed-form IK.
* **People:** PR #318's ``people.py``, MakeHuman's CC0 body, skinned and posed every frame. The technician wears a
  hi-vis coat and a full-body harness (the harness straps are drawn here).
* **Kardex Shuttle XP 500 and the MiR250:** ``vlm.py`` and ``props.py``, for the comparison shots (``vlm_asm``).

Still drawn from dimensions, not vendor CAD: the truck (no CAD is public; ``geom.truck_parts`` follows Crown's SP 1500
spec sheet), the racks, pallets and gantries (the concept itself), and the SO-101s on the pallets.

The models are fetched once into ``/tmp/vl`` (``ensure_vl``: ``git archive cf85d25 vertical-lab`` from this checkout)
and tessellated into PR #318's own cache there. Filler pallets use decimated copies (``LOD``).
"""
from __future__ import annotations

import functools
import hashlib
import math
import os
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyvista as pv

import geom as G
from geom import Asm, T

HERE = Path(__file__).resolve().parent
PIN = "cf85d25"                                          # PR #318's head, 2026-12-02 (round 20)
VL = Path(os.environ.get("FSL_VL", "/tmp/vl")) / "vertical-lab"
CACHE = Path(os.environ.get("FSL_CACHE", "/tmp/fsl/cache"))
UR = "ur10e"                                             # the UR12e: same arm, re-rated (ur_arm.py)
LOD = {"hero": None, "near": 6000, "far": 1500}          # triangles per instrument (None: as tessellated)


def ensure_vl() -> Path:
    """PR #318's vertical-lab/ at the pinned commit, extracted once from this checkout's history."""
    if not (VL / "lab.py").exists():
        VL.parent.mkdir(parents=True, exist_ok=True)
        repo = HERE.parent
        try:
            subprocess.run(["git", "-C", str(repo), "cat-file", "-e", PIN], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            subprocess.run(["git", "-C", str(repo), "fetch", "origin", "claude/issue-303-20261103-1736"], check=True)
        arch = subprocess.run(["git", "-C", str(repo), "archive", PIN, "vertical-lab"], check=True,
                              capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", str(VL.parent)], input=arch, check=True)
    for p in (VL, VL / "lab_models"):
        if str(p) not in sys.path:
            sys.path.append(str(p))
    return VL


# ---------------------------------------------------------------- colours as geom materials
def mat_for(rgb, opacity=1.0, spec=0.3) -> str:
    """Register a colour as a geom material (geom.MAT) and return its name."""
    r, g, b = (round(float(c), 3) for c in rgb)
    op, sp = round(float(opacity), 2), round(float(spec), 2)
    name = f"rm_{r:.3f}_{g:.3f}_{b:.3f}_{op:.2f}_{sp:.2f}"
    if name not in G.MAT:
        G.MAT[name] = ((r, g, b), sp, op, True)
    return name


def _decimate(m: pv.PolyData, target: int | None) -> pv.PolyData:
    if m.n_lines or m.n_verts:                           # stray edges and points from the STEP: polygons only
        m = pv.PolyData(np.asarray(m.points).copy(), np.asarray(m.faces).copy())
    m = m.triangulate()
    if target is None or m.n_cells <= target or m.n_cells < 200:
        return m
    try:
        out = m.decimate(1.0 - target / m.n_cells)
        return out if out.n_cells else m
    except Exception:                                    # noqa: BLE001  (a degenerate piece: keep it)
        return m


def _cached(key: str, build):
    CACHE.mkdir(parents=True, exist_ok=True)
    src = (HERE / "real_assets.py").read_bytes()
    path = CACHE / f"{key}_{PIN}_{hashlib.sha256(src).hexdigest()[:10]}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    data = build()
    tmp = path.with_suffix(f".{os.getpid()}.part")
    tmp.write_bytes(pickle.dumps(data))
    tmp.replace(path)
    return data


# ---------------------------------------------------------------- equipment
@functools.lru_cache(maxsize=None)
def _lab():
    ensure_vl()
    import lab                                           # PR #318's lab.py (caches its tessellation under /tmp/vl)
    return lab.meshes()


def _balance_entries():
    ensure_vl()
    import labware
    import lab
    m = labware.balance_hr202i()
    return lab._model_entries(m, "eq_balance", 0.4)


@functools.lru_cache(maxsize=None)
def _pieces(key: str, lod: str):
    """[(mesh in metres, rgb, opacity, spec)] with the model's footprint corner at the origin, front towards -y."""
    def build():
        if key == "balance":
            entries = _balance_entries()
        elif key == "cubxl":
            eq = _lab()["equipment"]
            entries = {}
            for piece in ("frame", "gantry", "carriage", "tools"):
                entries.update(eq[f"cubxl_{piece}"][0])
        else:
            entries = _lab()["equipment"][key][0]
        items = [(e["mesh"], e["color"], e.get("opacity", 1.0), e.get("specular", 0.3)) for e in entries.values()
                 if e["mesh"].n_points]
        pts = np.vstack([np.asarray(m.points) for m, *_ in items])
        lo = pts.min(0)
        n_all = sum(m.n_cells for m, *_ in items)
        out = []
        for m, col, op, sp in items:
            mm = m.translate(-lo, inplace=False).scale(0.001, inplace=False)
            tgt = None if LOD[lod] is None else max(60, int(LOD[lod] * m.n_cells / max(n_all, 1)))
            out.append((_decimate(mm, tgt), tuple(col), float(op), float(sp)))
        return out
    return _cached(f"eq_{key}_{lod}", build)


def equip(key: str, lod: str = "near", M=None) -> Asm:
    """A real instrument as a geom Asm (metres, footprint corner at the origin)."""
    a = Asm()
    for m, col, op, sp in _pieces(key, lod):
        a.add(mat_for(col, op, sp), m if M is None else m.transform(M, inplace=False))
    return a


def size(key: str) -> np.ndarray:
    pts = np.vstack([np.asarray(m.points) for m, *_ in _pieces(key, "far")])
    return pts.max(0) - pts.min(0)


# geom's builders, replaced: each keeps its signature and the extras the shots rely on (the vial rack in the OT-2's
# slot, the A1 mini's side spool), with the real body in place of the boxes
_ORIG = {}
_LOD_NOW = {"v": "hero"}


def lod(level: str):
    """Use this level of detail for instruments built until the next call ("hero", "near", "far")."""
    _LOD_NOW["v"] = level


def ot2(with_rack=True):
    a = equip("ot2", _LOD_NOW["v"])
    if with_rack:
        a.extend(G.vial_rack(), T(0.30, 0.14, 0.10))
    return a


def a1mini(spool="spool_a", side_spool=False):
    a = equip("a1mini", _LOD_NOW["v"])
    if side_spool:
        # the hero pallet's spool holder at the front right, where the technician reaches it from the platform
        a.box("grey", 0.36, 0.39, 0.04, 0.10, 0.0, 0.20)
        a.cyl("grey", (0.405, 0.12, 0.18), (1, 0, 0), 0.012, 0.09, 10)
        if spool:
            a.extend(G.spool_mesh(spool), T(0.37, 0.12, 0.18))
    return a


def balance():
    return equip("balance", _LOD_NOW["v"])


def h2d():
    return equip("h2d", _LOD_NOW["v"])


def cubxl(slot_rack=False):
    # the real CubXL is 1015 x 605 mm: turned a quarter so it runs front to back on a 48 in pallet
    s = size("cubxl")
    M = T(s[1], 0, 0) @ G.Rz(math.pi / 2)
    a = equip("cubxl", _LOD_NOW["v"], M)
    if slot_rack:
        a.extend(G.vial_rack(), T(0.10, 0.06, 0.15))
    return a


# ---------------------------------------------------------------- the UR12e on the gantry
def _ur():
    ensure_vl()
    import ur_arm
    return ur_arm


def _mm_to_m():
    S = np.eye(4)
    S[:3, :3] *= 0.001
    return S


class RealArm:
    """A UR12e + Robotiq 2F-85 + D405, posed by UR's closed-form IK. Drop-in for world.ArmActor on UR-sized ArmGeoms
    (the gantry arms); ``pose(J, open_)`` takes the procedural solver's base, tool point and tool direction."""

    SEED_DOWN = np.array([0.0, -2.0, -1.6, -1.1, 1.5708, 0.0])
    SEED_UP = np.array([0.0, -1.2, 1.6, -1.9, -1.5708, 0.0])

    def __init__(self, st, geo, mats=None, gripper=True):
        self.g = geo
        ur = self.ur = _ur()
        self.links = {}
        for link, parts in ur.arm_meshes(UR).items():
            self.links[link] = [st.p.add_mesh(m, color=c, smooth_shading=True, show_scalar_bar=False, ambient=0.24,
                                              diffuse=0.82, specular=0.35 * s * s, specular_power=12 + 68 * s)
                                for m, c, s in parts]
        self.grip = {}
        if gripper:
            for part, parts in ur.gripper_meshes().items():
                self.grip[part] = [st.p.add_mesh(m, color=c, smooth_shading=True, show_scalar_bar=False,
                                                 ambient=0.24, diffuse=0.82, specular=0.35 * s * s,
                                                 specular_power=12 + 68 * s) for m, c, s in parts]
        self.q = None
        self.visible = True

    def _base(self, B, up):
        R = np.eye(4)
        if not up:                                       # hanging from the carriage: the base's z points down
            R[:3, :3] = np.diag([1.0, -1.0, -1.0])
        return T(*B) @ R

    def pose(self, J, open_=0.5):
        ur = self.ur
        up = bool(self.g.up)
        Mb = self._base(J["B"], up)
        td = np.asarray(J["td"], float)
        td = td / (np.linalg.norm(td) or 1.0)
        ref = np.array([0.0, 0.0, 1.0]) if abs(td[2]) < 0.95 else np.array([1.0, 0.0, 0.0])
        x = np.cross(ref, td)
        x /= np.linalg.norm(x)
        y = np.cross(td, x)
        Tw = np.eye(4)
        Tw[:3, 0], Tw[:3, 1], Tw[:3, 2], Tw[:3, 3] = x, y, td, J["T"]
        Tb = np.linalg.inv(Mb) @ Tw
        Tb[:3, 3] *= 1000.0
        seed = self.q if self.q is not None else (self.SEED_UP if up else self.SEED_DOWN)
        try:
            q = ur.ik(UR, Tb, seed)
            if self.q is not None and np.max(np.abs(q - self.q)) > 2.0:      # a flip: stay on the seed's branch
                q2 = ur.ik(UR, Tb, self.q)
                q = q2
            self.q = q
        except ValueError:
            if self.q is None:
                self.q = seed.copy()
        F = ur.fk(UR, self.q)
        S = Mb @ _mm_to_m()
        for link, actors in self.links.items():
            vm = pv.vtkmatrix_from_array(S @ F[link])
            for a in actors:
                a.SetUserMatrix(vm)
        if self.grip:
            close = float(np.clip(1.0 - open_ * 1.6, 0.0, 1.0))
            Gf = ur.gripper_fk(close)
            for part, actors in self.grip.items():
                Mp = S @ F["tool0"] @ Gf.get(part, np.eye(4))
                vm = pv.vtkmatrix_from_array(Mp)
                for a in actors:
                    a.SetUserMatrix(vm)

    def show(self, v=True):
        for actors in list(self.links.values()) + list(self.grip.values()):
            for a in actors:
                a.SetVisibility(bool(v))


# ---------------------------------------------------------------- people
class _Shim:
    """The bits of PR #318's Scene that people.Person uses, drawing into a fixed-shelf Stage. Person works in mm on a
    floor at z = 0; ``origin`` (metres, world) is where that floor's origin is, so a person can stand on the truck's
    platform."""

    def __init__(self, st):
        self.st = st
        self.actors, self.group_of, self.alpha, self.gmat, self.parent = {}, {}, {}, {}, {}
        self.origin = np.zeros(3)

    def add(self, name, poly, color, group="static", opacity=1.0, shown=True, **kw):
        sp = kw.get("specular", 0.2)
        a = self.st.p.add_mesh(poly, color=color, opacity=opacity, smooth_shading=True, show_scalar_bar=False,
                               ambient=0.26, diffuse=0.80, specular=0.35 * sp * sp, specular_power=12 + 68 * sp)
        self.actors[name] = a
        self.group_of[name] = group
        self.alpha[name] = 1.0 if shown else 0.0
        self.gmat.setdefault(group, np.eye(4))
        return a

    def set_mesh(self, name, poly):
        self.actors[name].GetMapper().SetInputData(poly)

    def world(self, group):
        m = self.gmat.get(group, np.eye(4))
        g = group
        while g in self.parent:
            g = self.parent[g]
            m = self.gmat.get(g, np.eye(4)) @ m
        return m

    def apply(self, visible=True):
        S = T(*self.origin) @ _mm_to_m()
        for name, a in self.actors.items():
            a.SetUserMatrix(pv.vtkmatrix_from_array(S @ self.world(self.group_of[name])))
            a.SetVisibility(bool(visible and self.alpha[name] > 0.01))


HIVIS = (0.86, 0.93, 0.20)
NAVY = (0.20, 0.24, 0.33)


class RealPerson:
    """Drop-in for world.PersonActor: a MakeHuman body (PR #318's people.Person). ``place(M, hands)``: M is the person's
    frame (feet, facing +x, as the procedural one); hands are two world points (right, left) or None."""

    def __init__(self, st, harness=False, vest=True, shirt="shirt"):
        ensure_vl()
        import people
        self.sh = _Shim(st)
        coat = HIVIS if vest else (0.95, 0.95, 0.94)
        self.p = people.Person(self.sh, name=f"p{id(self)}", coat=coat, trousers=NAVY)
        self.harness = None
        if harness:
            self.harness = [st.p.add_mesh(m, color=(0.98, 0.42, 0.06), smooth_shading=False, ambient=0.3,
                                          diffuse=0.8, show_scalar_bar=False) for m in _harness_meshes()]
        self.M = np.eye(4)
        self.visible = True

    def place(self, M, hands=None, look=None, phase=0.0, amp=0.0):
        self.M = np.asarray(M, float)
        o = self.M[:3, 3]
        hd = math.degrees(math.atan2(self.M[1, 0], self.M[0, 0])) - 90.0
        self.sh.origin = o.copy()
        hs = {"l": None, "r": None}
        if hands is not None:
            hs = {"r": (np.asarray(hands[0], float) - o) * 1000.0, "l": (np.asarray(hands[1], float) - o) * 1000.0}
        kw = dict(x=0.0, y=0.0, hd=hd, hands=hs, phase=phase, amp=amp)
        if look is not None:
            kw["look"] = (np.asarray(look, float) - o) * 1000.0
        elif hands is not None:
            kw["look"] = (hs["r"] + hs["l"]) / 2.0
        else:
            kw["look"] = None
        self.p.set(**kw)
        self.sh.apply(self.visible)
        if self.harness:
            vm = pv.vtkmatrix_from_array(self.M)
            for a in self.harness:
                a.SetUserMatrix(vm)
                a.SetVisibility(self.visible)

    def show(self, v=True):
        self.visible = bool(v)
        self.sh.apply(self.visible)
        if self.harness:
            for a in self.harness:
                a.SetVisibility(self.visible)


def _harness_meshes():
    """A full-body harness drawn round the MakeHuman body in its frame (metres, facing +x): shoulder straps, chest
    strap, waist belt, leg loops and the D-ring between the shoulder blades."""
    out = []

    def band(z, rx, ry, w=0.035, n=36):
        t = np.linspace(0, 2 * np.pi, n)
        pts = np.c_[rx * np.cos(t), ry * np.sin(t), np.full(n, z)]
        return pv.Spline(pts, n * 2).tube(radius=w / 2, n_sides=6)

    out.append(band(1.02, 0.135, 0.175))                 # waist belt
    out.append(band(1.30, 0.135, 0.175, 0.03))           # chest strap
    for s in (-1, 1):                                    # shoulder straps, front and back
        f = np.array([[0.13, s * 0.09, 1.02], [0.14, s * 0.10, 1.30], [0.06, s * 0.12, 1.47], [-0.08, s * 0.10, 1.44],
                      [-0.13, s * 0.06, 1.33], [-0.12, s * 0.09, 1.02]])
        out.append(pv.Spline(f, 40).tube(radius=0.016, n_sides=6))
        leg = np.array([[0.05, s * 0.10, 0.83], [0.0, s * 0.165, 0.80], [-0.07, s * 0.10, 0.84], [0.0, s * 0.04, 0.86],
                        [0.05, s * 0.10, 0.83]])
        out.append(pv.Spline(leg, 30).tube(radius=0.016, n_sides=6))
    out.append(pv.Cylinder(center=(-0.15, 0.0, 1.33), direction=(1, 0, 0), radius=0.03, height=0.012))
    return [m.triangulate() for m in out]


# ---------------------------------------------------------------- the VLM, for the comparison shots
@functools.lru_cache(maxsize=None)
def _vlm_pieces():
    def build():
        ents = _lab()["vlm"]
        out = []
        for e in ents.values():
            m = e["mesh"]
            if not m.n_points:
                continue
            out.append((_decimate(m.scale(0.001, inplace=False), max(200, m.n_cells // 3)), tuple(e["color"]),
                        float(e.get("opacity", 1.0)), float(e.get("specular", 0.3))))
        return out
    return _cached("vlm", build)


def vlm_asm(M=None) -> Asm:
    """One Kardex Shuttle XP 500 as PR #318 models it (metres, its own frame)."""
    a = Asm()
    for m, col, op, sp in _vlm_pieces():
        a.add(mat_for(col, op, sp), m if M is None else m.transform(M, inplace=False))
    return a


def vlm_bounds():
    pts = np.vstack([np.asarray(m.points) for m, *_ in _vlm_pieces()])
    return pts.min(0), pts.max(0)


# ---------------------------------------------------------------- install
def install():
    """Swap the real models into geom and world (idempotent)."""
    import world as W
    if _ORIG:
        return
    ensure_vl()
    _ORIG.update(ot2=G.ot2, a1mini=G.a1mini, balance=G.balance, h2d=G.h2d, cubxl=G.cubxl, ArmActor=W.ArmActor,
                 PersonActor=W.PersonActor)
    G.ot2, G.a1mini, G.balance, G.h2d, G.cubxl = ot2, a1mini, balance, h2d, cubxl
    orig_arm = W.ArmActor

    def arm_factory(st, geo, mats=("arm", "joint", "dark"), gripper=True):
        if geo.L1 >= 0.4:                                # the UR12e-sized gantry arms; SO-101s stay procedural
            return RealArm(st, geo, gripper=gripper)
        return orig_arm(st, geo, mats=mats, gripper=gripper)
    arm_factory._set = staticmethod(orig_arm._set)        # world.Truck and others call ArmActor._set(actor, M)
    W.ArmActor = arm_factory
    W.PersonActor = RealPerson
    orig_filler = W.filler

    def filler(kind, rng):                               # the racks' many pallets: decimated copies
        prev = _LOD_NOW["v"]
        lod("far")
        try:
            return orig_filler(kind, rng)
        finally:
            lod(prev)
    W.filler = filler


if __name__ == "__main__":
    ensure_vl()
    for k in ("ot2", "a1mini", "h2d", "cubxl", "balance"):
        for lv in ("near", "far"):
            ps = _pieces(k, lv)
            print(k, lv, len(ps), "meshes", sum(m.n_cells for m, *_ in ps), "tris", np.round(size(k), 3))
    print("vlm", len(_vlm_pieces()), "meshes", np.round(np.subtract(*vlm_bounds()[::-1]), 2))
