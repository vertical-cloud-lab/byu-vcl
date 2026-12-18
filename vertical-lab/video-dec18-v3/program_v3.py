"""The vertical lab at any time t of the v3 Dec 18 video (issue 577), for ``ProgramV3(anim).at(t)``.

v3 = v2 through a time map (timemap_v3.py) plus three new 3D shots. Every v2 shot v3 keeps is posed by v2's own
program (``program_v2.ProgramV2``) at the v2 time the map gives, so its frames are v2's. The new ones:

* **H1b** (37.8-50.6 s) and **L3** (88.4-95.6 s): the lab's real atomizer, the AMAZEMET rePOWDER, cut in half. Its
  geometry is ``vertical-lab/repowder/model.py`` (the measured 45-degree plate and upper sonotrode, the stack through the
  chamber's left-wall door, the crucible in its induction coil, the sealing rod, the chamber with its 45-degree floor,
  the cabinet), with the model's own outlet (an estimate) replaced by the measured one: DAL's water-cooled cone and the
  stock glass collection cup (dal_outlet_v3.py). The melt drains from the crucible in a thin stream when the sealing
  rod lifts, lands on the vibrating plate, and leaves it as droplets that freeze in flight, slide down the 45-degree
  floor to the outlet and fall through the cone into the cup. Slowed down (0.22x) so the droplets can be followed.
* **L6a** (109.2-116.4 s): the wire EDM. The same build plate as L5, standing on edge, turned so its three E8 bars
  stand on end over PR 328's catch: a comb with one slot and one ejector pin per bar (``alloy_models.catch_comb``,
  PR 318 round 8 and PR 328, slots narrowed to fit this plate's 13 mm bar pitch). The wire cuts the bars free and
  each settles into its slot; the pin lifts one bar 65 mm and a UR10e on a MiR250 (the lab's unit, its 2F-85 with
  the specimen fingers) takes it by its upper grip end, level, lifts it clear and draws it out.

Run it in v1's scene server (../video-dec18/animatic.py serve) like v2's program:

    python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<abs>/video-dec18-v3\"); import importlib, program_v3 as P3; importlib.reload(P3); A.program = P3.ProgramV3(A)"}'
    python3 animatic.py send '{"cmd":"render","t0":88.4,"t1":95.6,"fps":30,"out":"/tmp/v3/lab_new"}'

Units mm, degrees and v3 seconds, in the scene's world frame.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "video-dec18-v2"
V1 = HERE.parent / "video-dec18"
VL = HERE.parent
for _p in (str(V1), str(VL), str(V2), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import program_v2 as P2  # noqa: E402
import timemap_v3 as TM  # noqa: E402
from scene import R, T, mix  # noqa: E402

FPS = 30
box, cylz, merge, spheres, cam, orbit, lerp = P2.box, P2.cylz, P2.merge, P2.spheres, P2.cam, P2.orbit, P2.lerp
smooth, ease, ramp, aim_frac, project = P2.smooth, P2.ease, P2.ramp, P2.aim_frac, P2.project
VIEW_ANGLE = P2.VIEW_ANGLE

# the new close-up sets, beyond v2's four (y 0 .. 24000), each in its own dark dome, hidden outside its shots
SET_RP = np.array([60000.0, 32000.0, 0.0])      # the rePOWDER's floor origin (its furnace axis on the floor)
SET_EDM = np.array([60000.0, 40000.0, 0.0])

SPAN3 = {s: (a, b) for s, a, b in TM.shots()}
SLOWMO = 0.22                                   # droplets at 0.22 x real speed (as #124 and alloy_atomize.py)
MELT = (1.0, 0.45, 0.10)                        # alloy_atomize.MELT
HOT, WARM, COOL = P2.HOT, P2.WARM, P2.COOL
COPPER_GLOW = (1.0, 0.62, 0.30)
GLASS_OPACITY = 0.30
POOL_LEVEL = 24.4         # mm: alloy_atomize.POOL_LEVEL, the Al-10Si run's charge in this crucible
ROD_LIFT = 12.0           # mm the sealing rod lifts to open the nozzle (#124)
# the model's own outlet, an estimate (short chute, valve, clamp, container, and the catch bowl and splash plate in
# it): replaced by DAL's measured cone and stock cup. The floor, the four slugs (melted here) and the utilities
# (argon cylinder, pump, heat exchanger, air unit: off to the sides) are left out.
RP_SKIP_PARTS = {"floor", "chute", "valve", "valve_handle", "container", "container_handle", "flange_clamp",
                 "flange_clamp_b", "splash_plate", "catch_bowl",
                 "hmi_arm", "hmi", "hmi_screen", "hmi_widgets"}     # the HMI on its swing arm: left out of the cutaway
RP_SKIP_GROUPS = {"utilities", "slug0", "slug1", "slug2", "slug3"}
FURNACE_CUT = ("crucible", "holder", "nozzle", "furnace", "side_ins", "top_ins", "bottom_ins", "coil", "hood", "tc")
CHAMBER_CUT = ("chamber", "door", "bowl", "splash", "container", "flange_clamp", "flange_clamp_b")


def _model():
    """vertical-lab/repowder/model.py, loaded once as alloy_atomize.py loads it (module name repowder_model)."""
    M = sys.modules.get("repowder_model")
    if M is None:
        spec = importlib.util.spec_from_file_location("repowder_model", VL / "repowder" / "model.py")
        M = importlib.util.module_from_spec(spec)
        sys.modules["repowder_model"] = M
        spec.loader.exec_module(M)
    return M


def lighter(c, k=0.45):
    return tuple(min(1.0, x + (1 - x) * k) for x in c)


def keyed(keys, t):
    """Catmull-Rom through keys [(t, value array)], clamped at the ends (the value's velocity is 0 at the first and
    last key, so a shot's camera starts and ends at rest only if it holds there)."""
    ts = [k[0] for k in keys]
    vs = [np.asarray(k[1], float) for k in keys]
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    t0, t1 = ts[i], ts[i + 1]
    u = (t - t0) / (t1 - t0)
    p0, p1 = vs[i], vs[i + 1]
    m0 = (vs[i + 1] - vs[i - 1]) / (ts[i + 1] - ts[i - 1]) * (t1 - t0) if i > 0 else np.zeros_like(p0)
    m1 = (vs[i + 2] - vs[i]) / (ts[i + 2] - ts[i]) * (t1 - t0) if i + 2 < len(ts) else np.zeros_like(p0)
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1


# ------------------------------------------------------------------------------------------------- the spray
FLYING, SLIDING, DROPPING = 0, 1, 2
DROP_R = 9.0              # alloy_atomize: a droplet's clearance off the walls (mm, as drawn)
SLIDE_V, DROP_V = 900.0, 1200.0


class Spray:
    """alloy_atomize.Particles' model (#124's ballistic droplets: gravity, drag, the chamber's walls, the upper
    sonotrode; down the 45-degree floor to the outlet, then down through the cone), run once over a shot at fixed
    1/30 s steps from a fixed seed, so at(t) is a lookup: every frame's points, each particle's age and state."""

    def __init__(self, M, t0, t1, emit, seed, warm=0.0, cup_top=None):
        self.M = M
        self.t0, self.t1 = t0, t1
        rng = np.random.default_rng(seed)
        n_f = int(round((t1 - t0) * FPS)) + 1
        n_w = int(round(warm * FPS))
        p = np.zeros((0, 3))
        v = np.zeros((0, 3))
        s = np.zeros(0, int)
        born = np.zeros(0)
        ident = np.zeros(0, int)
        nid = 0
        self.frames = []
        self.cup_top = cup_top or (lambda t: 30.0)
        xc = M.CH_X[1]
        chute_c = np.array([M.CHUTE_X, 0.0])
        outlet_r = 52.0 - DROP_R - 6.0
        upper_base = M.TIP + M.STACK_DIR * M.PLATE_T
        for f in range(-n_w, n_f):
            t = t0 + f / FPS
            n = int(emit(t))
            if n > 0:
                sp = rng.uniform(600, 1900, n)
                d = (M.STACK_DIR[None, :] * rng.uniform(0.35, 1.0, n)[:, None]
                     + M.PLATE_UP[None, :] * rng.uniform(-0.55, 0.9, n)[:, None]
                     + np.array([0, 1.0, 0])[None, :] * rng.uniform(0.05, 1.0, n)[:, None])
                d /= np.linalg.norm(d, axis=1)[:, None]
                q = M.IMPACT[None, :] + rng.normal(0, 2.5, (n, 3))
                q[:, 1] = np.abs(q[:, 1]) + 1.0
                p = np.vstack([p, q])
                v = np.vstack([v, d * sp[:, None]])
                s = np.r_[s, np.zeros(n, int)]
                born = np.r_[born, np.full(n, t)]
                ident = np.r_[ident, np.arange(nid, nid + n)]
                nid += n
            if len(p):
                h = SLOWMO / FPS
                v[:, 2] -= 9810 * h
                v *= (1 - 1.8 * h)
                fly = s == FLYING
                p[fly] += v[fly] * h
                self._walls(p, v, s, fly, h, xc, chute_c, outlet_r, upper_base)
                gone = p[:, 2] < self.cup_top(t)
                keep = ~gone
                p, v, s, born, ident = p[keep], v[keep], s[keep], born[keep], ident[keep]
            if f >= 0:
                self.frames.append((p.copy(), s.copy(), (t - born).copy(), ident.copy()))
        self.n_ids = nid

    def _walls(self, p, v, s, fly, h, xc, chute_c, outlet_r, upper_base):
        M = self.M
        x0, rr = M.CH_X[0] + DROP_R, M.CH_Y[1] - DROP_R
        for ax, lo, hi in ((0, x0, None), (1, 1.0, rr), (2, None, M.CH_TOP - DROP_R)):
            if lo is not None:
                hit = fly & (p[:, ax] < lo)
                p[hit, ax] = lo
                v[hit, ax] = np.abs(v[hit, ax]) * 0.15
            if hi is not None:
                hit = fly & (p[:, ax] > hi)
                p[hit, ax] = hi
                v[hit, ax] = -np.abs(v[hit, ax]) * 0.15
        dx = p[:, 0] - xc
        d = np.hypot(dx, p[:, 1]) + 1e-9
        hit = fly & (dx > 0) & (d > rr)
        if hit.any():
            n = np.column_stack([dx[hit] / d[hit], p[hit, 1] / d[hit]])
            p[hit, 0], p[hit, 1] = xc + n[:, 0] * rr, n[:, 1] * rr
            vn = (v[hit, :2] * n).sum(1)
            v[hit, :2] -= (1.15 * np.maximum(vn, 0.0))[:, None] * n
        q = p - upper_base
        tt = q @ M.STACK_DIR
        rv = q - tt[:, None] * M.STACK_DIR
        rad = np.linalg.norm(rv, axis=1) + 1e-9
        hit = fly & (tt > -DROP_R) & (tt < M.UPPER_L + DROP_R) & (rad < M.UPPER_R + DROP_R)
        if hit.any():
            n = rv[hit] / rad[hit, None]
            p[hit] = upper_base + tt[hit, None] * M.STACK_DIR + n * (M.UPPER_R + DROP_R)
            vn = (v[hit] * n).sum(1)
            v[hit] -= (1.15 * np.minimum(vn, 0.0))[:, None] * n
        floor = np.maximum(M.CH_BOTTOM + DROP_R, M.SLOPE_C + DROP_R * math.sqrt(2) - p[:, 0])
        land = fly & (p[:, 2] <= floor)
        s[land] = SLIDING
        slide = s == SLIDING
        if slide.any():
            ps = p[slide]
            on_slope = ps[:, 0] < xc
            to = np.column_stack([chute_c[0] - ps[:, 0], chute_c[1] - ps[:, 1]])
            dist = np.linalg.norm(to, axis=1) + 1e-9
            vel = np.zeros_like(ps)
            vel[on_slope] = np.array([1.0, 0.0, 0.0]) * SLIDE_V
            vel[~on_slope, :2] = to[~on_slope] / dist[~on_slope, None] * SLIDE_V
            ps += vel * h
            ps[:, 2] = np.maximum(M.CH_BOTTOM + DROP_R, M.SLOPE_C + DROP_R * math.sqrt(2) - ps[:, 0])
            v[slide] = 0.0
            p[slide] = ps
            at_outlet = np.hypot(ps[:, 0] - chute_c[0], ps[:, 1] - chute_c[1]) < outlet_r
            s[np.flatnonzero(slide)[at_outlet]] = DROPPING
        drop = s == DROPPING
        if drop.any():
            pd = p[drop]
            pd[:, 2] -= DROP_V * h
            off = pd[:, :2] - chute_c[None, :]
            r = np.linalg.norm(off, axis=1) + 1e-9
            # down the measured outlet: the cone's funnel (210 mm across at z 412), its 48.9 mm bore, the cup
            lim = np.interp(pd[:, 2], [0.0, 236.0, 280.0, 412.0, 440.0], [18.0, 18.0, 20.0, 44.0, 44.0])
            k = np.minimum(1.0, lim / r)
            pd[:, :2] = chute_c[None, :] + off * k[:, None]
            p[drop] = pd
            v[drop] = 0.0

    def at(self, t):
        """(points, state, age, id) at the frame nearest t (model frame)."""
        f = int(round((t - self.t0) * FPS))
        f = min(max(f, 0), len(self.frames) - 1)
        return self.frames[f]


# ------------------------------------------------------------------------------------------------- the program
class ProgramV3:
    def __init__(self, anim, alpha0=None):
        self.anim = anim
        self.sc = sc = anim.sc
        self.p2 = P2.ProgramV2(anim, alpha0)
        self.alpha0 = self.p2.alpha0
        self.names3: dict[str, list] = {}
        self.M = _model()
        self._build_rp()
        self._build_edm()
        for key in self.names3:
            for n in self.names3[key]:
                sc.alpha[n] = 0.0
        # actors an earlier build of this program added and this one doesn't (a part since left out): drop them
        mine = {n for v in self.names3.values() for n in v}
        self._drop_actors([n for n in sc.actors if n.startswith(("v3rp/", "v3edm/", "v3_rp/", "v3_edm/"))
                           and n not in mine])
        sc.apply()
        self._last_set = None

    # ------------------------------------------------------------------------------------------- building
    def _add(self, setname, name, mesh, color, group, **kw):
        sc = self.sc
        if name in sc.actors:                   # rebuilt in a running server: the same actor, its new mesh and opacity
            sc.set_mesh(name, mesh)
            sc.base_alpha[name] = kw.get("opacity", 1.0)
            sc.group_of[name] = group
            sc.gmat.setdefault(group, np.eye(4))
        else:
            sc.add(name, mesh, color, group, **kw)
        sc.color[name] = color
        self.names3.setdefault(setname, []).append(name)
        return name

    def _dome(self, key, c):
        pv = P2._pv()
        dome = pv.Sphere(radius=6000.0, center=tuple(c), theta_resolution=48, phi_resolution=32).triangulate()
        floor = pv.Disc(center=tuple(c + (0, 0, -0.5)), inner=0.0, outer=5900.0, c_res=96).triangulate()
        self._add(key, f"v3_{key}/dome", dome, P2.DOME, f"v3_{key}_static", specular=0.0, ambient=0.35, diffuse=0.25)
        self._add(key, f"v3_{key}/floor", floor, (0.16, 0.17, 0.20), f"v3_{key}_static", specular=0.05,
                  ambient=0.3, diffuse=0.6)

    def _build_rp(self):
        """The rePOWDER in cutaway (y >= 0 kept), its parts in groups v3rp:<group> on the root group v3rp, at SET_RP."""
        import pyvista as pv
        import dal_outlet_v3 as DO
        M, sc = self.M, self.sc
        self._dome("rp", SET_RP)
        sc.gmat["v3rp"] = T(tuple(SET_RP))
        cut_groups = set(FURNACE_CUT + CHAMBER_CUT)
        self.rp_parts = []
        for name, m in M.meshes().items():
            grp = m["group"]
            if name in RP_SKIP_PARTS or grp in RP_SKIP_GROUPS or (grp == "static" and name == "floor"):
                continue
            g = f"v3rp:{grp}"
            halve = m["half"] is not None and (grp in cut_groups or m.get("cut"))
            if halve:
                if m.get("gone"):
                    continue
                self._add("rp", f"v3rp/{name}", m["half"], m["color"], g, opacity=m["opacity"])
                if m["half_cut"] is not None:
                    self._add("rp", f"v3rp/{name}#cut", m["half_cut"], lighter(m["color"]), g, opacity=m["opacity"],
                              smooth_shading=False, ambient=0.55, diffuse=0.5, specular=0.0)
            else:
                if m.get("gone"):
                    continue
                self._add("rp", f"v3rp/{name}", m["whole"], m["color"], g, opacity=m["opacity"])
            self.rp_parts.append(name)
        for name, p in M.pipe_routes().items():
            tube = pv.Spline(np.array(p["pts"], float), 120).tube(radius=p["r"], n_sides=14)
            self._add("rp", f"v3rp/pipe {name}", tube, p["color"], "v3rp:pipes")
        # DAL's measured outlet: the water-cooled cone, the KF-50 joint and the stock glass cup, halved
        for d in DO.meshes():
            nm = d["name"].replace(":", "")
            glass = "glass" in d["name"]
            op = GLASS_OPACITY if glass else 1.0
            self._add("rp", f"v3rp/dal {nm}", d["body"], d["color"], "v3rp:outlet", opacity=op,
                      specular=0.6 if glass else 0.35)
            if d["cut"] is not None and d["cut"].n_cells:
                self._add("rp", f"v3rp/dal {nm}#cut", d["cut"], lighter(d["color"]), "v3rp:outlet", opacity=op,
                          smooth_shading=False, ambient=0.55, diffuse=0.5, specular=0.0)
        # the melt, the stream, the film on the plate, the powder in the cup, the spray
        v = M.variant_meshes()
        self.pool_levels, self.pool_meshes = v["pool_levels"], v["pool_half"]
        body, cut = self.pool_meshes[0]
        self._add("rp", "v3rp/pool", body, MELT, "v3rp:crucible", ambient=0.75, diffuse=0.45, specular=0.5)
        self._add("rp", "v3rp/pool#cut", cut, lighter(MELT, 0.3), "v3rp:crucible", ambient=0.85, diffuse=0.3,
                  specular=0.0, smooth_shading=False)
        h = M.NOZZLE_EXIT_Z - M.IMPACT[2]
        stream = pv.Cylinder(center=(0, 0, M.IMPACT[2] + h / 2), direction=(0, 0, 1), radius=1.4, height=h,
                             resolution=16).triangulate()
        self._add("rp", "v3rp/stream", stream, MELT, "v3rp:stream", ambient=0.85, diffuse=0.4, specular=0.2)
        film = pv.Cylinder(center=tuple(M.IMPACT + M.STACK_DIR * 0.4), direction=tuple(M.STACK_DIR), radius=7.0,
                           height=0.8, resolution=32).triangulate()
        self._add("rp", "v3rp/film", film, MELT, "v3rp:film", ambient=0.85, diffuse=0.4, specular=0.2)
        for nm, col in (("spray_hot", HOT), ("spray_warm", WARM), ("spray_cool", COOL)):
            self._add("rp", f"v3rp/{nm}", spheres(np.zeros((1, 3)), 2.0), col, "v3rp:fx", specular=0.0,
                      ambient=1.0 if nm != "spray_cool" else 0.35, diffuse=0.2 if nm != "spray_cool" else 0.7)
        self.cup_c = np.array([DO.JOINT_AT[0], 0.0])
        self.cup_floor = 26.0            # the stock cup's bottom plate's top (dal_outlet_v3: bottom plate z 16-26)
        self._add("rp", "v3rp/cup_powder", self._heap(1.0), (0.62, 0.60, 0.55), "v3rp:outlet", specular=0.05,
                  ambient=0.3)
        # parents (as alloy_atomize.load_rp): the plate and upper sonotrode ride on the connector (the shake); the rod
        # and its arm on the lift
        for grp in {sc.group_of[n] for n in self.names3["rp"]}:
            if grp.startswith("v3rp:"):
                sc.parent[grp] = "v3rp"
        for a in ("plate", "upper"):
            sc.parent[f"v3rp:{a}"] = "v3rp:connector"
        for a in ("arm", "rod"):
            sc.parent[f"v3rp:{a}"] = "v3rp:arm_base"
        sc.parent["v3rp:film"] = "v3rp:plate"
        self.coil_names = [n for n in self.names3["rp"] if n.startswith("v3rp/coil")]
        # the droplets, precomputed per shot (see Spray)
        M = self.M
        l3_0, l3_1 = SPAN3["L3"]
        self.l3_hit = l3_0 + self.L3_ROD + self.L3_FALL
        self.spray = {
            "L3": Spray(M, l3_0, l3_1, lambda t: 0 if t < self.l3_hit else int(min(1.0, (t - self.l3_hit) / 0.4) * 9),
                        seed=577, cup_top=lambda t: self.cup_floor + 2.0),
            "H1b": Spray(M, *SPAN3["H1b"], lambda t: 7, seed=578, warm=4.0,
                         cup_top=lambda t: self.cup_floor + 2.0),
        }

    L3_ROD = 1.1              # s into L3: the sealing rod starts to lift
    L3_FALL = 0.75            # s for the stream's front to fall from the nozzle to the plate (slowed)

    def _heap(self, level):
        """The powder in the stock cup's glass, cut open: a half disc heap `level` mm deep on its bottom plate. Kept
        per 0.5 mm step, so a frame-by-frame record (unreal/record_v3.py) holds one mesh per step, not one per frame."""
        import pyvista as pv
        key = round(max(float(level), 0.0) * 2.0) / 2.0
        cache = self.__dict__.setdefault("_heap_cache", {})
        if key not in cache:
            r = 44.0
            prof = pv.Cylinder(center=(self.cup_c[0], 0.0, self.cup_floor + key / 2), direction=(0, 0, 1), radius=r,
                               height=max(key, 0.5), resolution=48).triangulate()
            cache[key] = prof.clip(normal=(0, -1, 0), origin=(0, 0.0, 0)).triangulate()
        return cache[key]

    # ------------------------------------------------------------------------------------------- the EDM
    def _build_edm(self):
        """L6a's set: v2's plate (its parts, L5's) on edge, turned so the E8 bars stand on end at x = +30, +43, +56 mm
        from its center, over PR 328's comb; the wire, an angle plate, three strap clamps, a table; the lab's unit
        (MiR250, UR10e, 2F-85 with the specimen fingers) in front, where it docks at the lab's EDM."""
        import alloy_models as AM
        import props as PR
        import robot as RB
        import ur_arm as UA
        sc = self.sc
        O = SET_EDM
        self._dome("edm", O)
        c = O + np.array([0.0, 0.0, 900.0])
        self.edm_c = c
        # plate (x, y, z) -> world: x -> -world... the bars (along plate x, at plate y -30, -43, -56) stand along world
        # z at world x = c + 30, 43, 56; plate z (out of the face) -> world -y, as v2's
        Mp = T(tuple(c)) @ np.array([[0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])
        self.edm_M = Mp
        self._add("edm", "v3edm/plate", cylz(0, 0, -18, 0, 85.0, res=96).transform(Mp, inplace=False), P2.STEEL,
                  "v3edm_static", specular=0.6)
        parts, _, _ = self.p2._plate_parts()
        self.bar_x = []
        for k, ms in parts.items():
            for j, m in enumerate(ms):
                g = f"v3edm_{k}_{j}"
                self._add("edm", f"v3edm/{k}_{j}", m.transform(Mp, inplace=False), P2.PART, g, specular=0.55)
                if k == "e8_bars":
                    b = m.transform(Mp, inplace=False).bounds
                    self.bar_x.append(((b[0] + b[1]) / 2, b[0], b[1], g))
        self.bar_x.sort()
        # the angle plate behind (the plate's back face at y = c + 18), a table, three strap clamps on the rim
        yb = c[1] + 18.0
        self._add("edm", "v3edm/angle", merge([box(c[0] - 175, c[0] + 175, yb, yb + 30, c[2] - 130, c[2] + 120),
                                               box(c[0] - 175, c[0] + 175, yb, yb + 140, c[2] - 130, c[2] - 110)]),
                  (0.42, 0.44, 0.47), "v3edm_static", specular=0.3)
        self._add("edm", "v3edm/table", box(c[0] - 260, c[0] + 260, c[1] - 160, c[1] + 220, O[2], c[2] - 130),
                  (0.62, 0.63, 0.66), "v3edm_static", specular=0.3)
        straps = []
        for ang in (180.0, 90.0, 270.0):        # left, top, bottom rim (world x-z), clear of every part
            a = math.radians(ang)
            px, pz = c[0] + 82.0 * math.cos(a), c[2] + 82.0 * math.sin(a)
            hx, hz = (9.0, 14.0) if ang == 180.0 else (14.0, 9.0)
            straps.append(box(px - hx, px + hx, c[1] - 8.0, yb + 30, pz - hz, pz + hz))
        self._add("edm", "v3edm/clamps", merge(straps), P2.DARK_STEEL, "v3edm_static", specular=0.3)
        # the catch: PR 328's comb (alloy_models.catch_comb) with slots 11 mm wide (PR 328: 13) for this plate's
        # 13 mm bar pitch (2 mm teeth), and its arm on the bars' side only (the far arm would cross the cubes)
        xs = [bx for bx, _, _, _ in self.bar_x]
        comb = self._comb(AM, c, xs)
        for nm, (mesh, col) in comb.items():
            # the front wall drawn see-through, as chapter 5 of PR 318 fades it, or it hides the bars
            self._add("edm", f"v3edm/{nm}", mesh, col, "v3edm_static", specular=0.25,
                      opacity=0.32 if nm == "comb wall" else 1.0)
        self._add("edm", "v3edm/ejector body", AM.ejector_body(c, xs), (0.30, 0.31, 0.33), "v3edm_static",
                  specular=0.3)
        for k, bx in enumerate(xs):
            self._add("edm", f"v3edm/pin{k}", AM.ejector_pin(c, bx), (0.80, 0.81, 0.83), f"v3edm_pin{k}",
                      specular=0.6)
        self.comb_pad = AM.comb_floor_z(c)
        # the wire and its guides (alloy_models.wire_head), drawn at x = y = 0 and moved
        self.wire_y = -0.6
        for nm, (mesh, col) in AM.wire_head(-150.0, 150.0).items():
            self._add("edm", f"v3edm/{nm}", mesh, col, "v3edm_wire", specular=0.8 if nm == "wire" else 0.3)
        self._add("edm", "v3edm/sparks", spheres(np.zeros((1, 3)), 0.8), P2.SPARK, "v3edm_sparks", specular=0.0,
                  ambient=1.0, diffuse=0.2)
        # the unit: MiR250 + cabinet (props.mir250), the arm's base at (0, 130) on its mounting plate (animate.py)
        self.mir_at = np.array([c[0], c[1] - 914.0, O[2]])
        sc.gmat["v3edm_mir"] = T(tuple(self.mir_at))
        for nm, (mesh, col) in PR.mir250().items():
            self._add("edm", f"v3edm/mir {nm}", mesh, col, "v3edm_mir", specular=0.3)
        self._drop_actors(("v3edm_ur/",))          # a rebuilt program re-adds the arm: drop the old one's actors
        n0 = set(sc.actors)
        self.rb = RB.Robot(sc, "ur10e", "v3edm_mir", T((0.0, 130.0, PR.AMR_TOP)), q0=(-90, -110, 120, -100, -90, 0),
                           prefix="v3edm_ur")
        for tip, lst in UA.spec_finger_meshes().items():
            g = f"v3edm_ur_sf_{tip}"
            for i, (mesh, col, spec) in enumerate(lst):
                sc.add(f"v3edm_ur/sf/{tip}/{i}", mesh, col, g, specular=spec)
            sc.parent[g] = f"v3edm_ur_gr_{tip}"
        for n in set(sc.actors) - n0:
            self.names3.setdefault("edm", []).append(n)
        self.UA = UA
        self._plan_pick()

    def _drop_actors(self, prefixes):
        """Remove actors whose names start with any of prefixes from the renderer and the scene (Robot adds its
        actors with sc.add, which would leave the old ones drawn if the program is rebuilt in a running server)."""
        sc = self.sc
        for n in [n for n in sc.actors if n.startswith(tuple(prefixes))]:
            sc.pl.remove_actor(sc.actors[n], render=False)
            for d in (sc.actors, sc.group_of, sc.alpha, sc.base_alpha, sc.color, sc.ambient):
                d.pop(n, None)
            sc.__dict__.get("_keep", {}).pop(n, None)
            sc.__dict__.get("_sent", {}).pop(n, None)

    def purge_orphans(self):
        """Renderer actors that the scene no longer lists, in the v3 sets' region (x > 50 m, y > 28 m): left over
        from an earlier build in this server. Returns how many were removed."""
        sc = self.sc
        live = {a.GetAddressAsString("vtkActor") for a in sc.actors.values()}
        ren = sc.pl.renderer
        acts = ren.GetActors()
        acts.InitTraversal()
        drop = []
        for _ in range(acts.GetNumberOfItems()):
            a = acts.GetNextActor()
            if a is None or a.GetAddressAsString("vtkActor") in live:
                continue
            b = a.GetBounds()
            if b[0] > 50000 and b[2] > 28000:
                drop.append(a)
        for a in drop:
            ren.RemoveActor(a)
        return len(drop)

    @staticmethod
    def _comb(AM, pc, xs):
        c = dict(AM.COMB)
        c["slot_w"] = 11.0
        old = AM.COMB
        AM.COMB = c
        try:
            out = AM.catch_comb(pc, xs)
        finally:
            AM.COMB = old
        # catch_comb puts an arm round each side of the plate; keep the one on the bars' side (+x) only: rebuild the
        # body without the arms, then add the +x pair
        import pyvista as pv
        E8 = AM.E8_SUB
        x, yf, _ = pc
        yb = yf + AM.PLATE["t"]
        z_pad = pc[2] - E8["L"] / 2 - c["gap"]
        z0 = z_pad - c["pad_t"] - c["floor_t"]
        y_back = yf - c["back_gap"]
        y_front = min(yf - c["slot_d"], yf - E8["T"] - c["slot_d"] + E8["T"])
        xs_ = sorted(xs)
        xa, xb = xs_[0] - c["slot_w"] / 2 - 12.0, xs_[-1] + c["slot_w"] / 2 + 12.0
        holes = AM.pin_holes(pc, xs_)
        parts = [AM._box_holes(xa, xb, y_front - c["wall_t"], y_back, z0, z_pad - c["pad_t"], holes)]
        edges = [xa, xs_[0] - c["slot_w"] / 2]
        for i in range(len(xs_) - 1):
            edges += [xs_[i] + c["slot_w"] / 2, xs_[i + 1] - c["slot_w"] / 2]
        edges += [xs_[-1] + c["slot_w"] / 2, xb]
        for a, b in zip(edges[0::2], edges[1::2]):
            parts.append(pv.Box(bounds=(a, b, y_front, y_back, z_pad - c["pad_t"], z_pad + c["wall_h"])))
        xx = x + c["arm_dx"]
        parts.append(pv.Box(bounds=(xb - 7, xx + 7, y_front - c["wall_t"], yf - 2.0, z0, z0 + 12)))
        parts.append(pv.Box(bounds=(xx - 7, xx + 7, yf - 2.0, yb + 30 + 3.0, z0, z0 + 12)))
        body = parts[0]
        for m in parts[1:]:
            body = body.merge(m.triangulate())
        out["catch comb"] = (body.triangulate(), out["catch comb"][1])
        return out

    # the pick, in L6a's own seconds (0 .. 7.2)
    WIRE = (0.15, 2.35, 15.0, 72.0)        # the cut: from t, to t, from x, to x (mm from the plate's center)
    WIRE_PARK = (2.35, 3.3, 225.0)         # then on to its park, its head clear of the arm's fingers
    PIN = (2.6, 3.5)                       # the ejector pin lifts the outer bar 65 mm
    ARM_IN = (2.2, 3.9)                    # joint move from the ready pose to 130 mm in front of the grip
    APPROACH = (3.9, 4.6)                  # straight in
    CLOSE = (4.6, 4.9)
    LIFT = (4.9, 5.6)                      # 75 mm up: its foot clears the slot
    OUT = (5.6, 6.8)                       # 160 mm straight out; the pin goes back down
    PIN_DOWN = (5.7, 6.4)

    def _plan_pick(self):
        """The arm's joint values for every frame of L6a: a joint move in, then straight lines of the specimen
        fingers' grasp point (IK every frame, seeded by the last), as chapter 5 of PR 318 picks from the comb."""
        UA, rb, sc = self.UA, self.rb, self.sc
        c = self.edm_c
        bx = self.bar_x[-1][0]                       # the outer bar
        self.pick_k = len(self.bar_x) - 1
        top = c[2] + 50.0 - 0.5 + 65.0               # its top once the pin has lifted it
        grasp = np.array([bx, c[1] - 3.0, top - 13.0])
        R0 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)     # tool x = world x, y = -z, z (approach) = +y
        Rt = np.eye(4)
        Rt[:3, :3] = R0

        def pose(p):
            M_ = Rt.copy()
            M_[:3, 3] = p
            return M_
        self.c_open, self.c_shut = UA.spec_close(22.0), UA.spec_close(10.3)
        W = sc.world(rb.root)
        Wi = np.linalg.inv(W)
        seed = np.radians([-90, -110, 120, -100, -90, 0])

        def ik(p, close, seed):
            Tb = Wi @ pose(p)
            return UA.ik("ur10e", Tb, seed, tcp_mm=UA.spec_tcp_mm(close))
        P_pre = grasp + np.array([0.0, -130.0, 0.0])
        P_lift = grasp + np.array([0.0, 0.0, 75.0])
        P_out = P_lift + np.array([0.0, -160.0, 0.0])
        q_pre = ik(P_pre, self.c_open, seed)
        # the ready pose: the same wrist, further back and higher (out of the cut's frame); the first that solves
        q_ready = None
        for off in ((0.0, -100.0, 220.0), (0.0, -60.0, 200.0), (-120.0, -60.0, 200.0), (0.0, 0.0, 180.0)):
            try:
                q_ready = ik(P_pre + np.array(off), self.c_open, q_pre)
                self.ready_off = off
                break
            except ValueError:
                continue
        if q_ready is None:
            raise ValueError("L6a: no ready pose in reach")
        n0, n1 = SPAN3["L6a"]
        nf = int(round((n1 - n0) * FPS)) + 1
        qs, cl = [], []
        q = q_ready
        for f in range(nf):
            tl = f / FPS
            close = self.c_open
            if tl < self.ARM_IN[0]:
                q = q_ready
            elif tl < self.ARM_IN[1]:
                u = ease((tl - self.ARM_IN[0]) / (self.ARM_IN[1] - self.ARM_IN[0]))
                q = q_ready + (q_pre - q_ready) * u
            elif tl < self.APPROACH[1]:
                u = ease((tl - self.APPROACH[0]) / (self.APPROACH[1] - self.APPROACH[0]))
                q = ik(P_pre + (grasp - P_pre) * u, close, q)
            elif tl < self.LIFT[0]:
                u = smooth((tl - self.CLOSE[0]) / (self.CLOSE[1] - self.CLOSE[0]))
                close = self.c_open + (self.c_shut - self.c_open) * u
                q = ik(grasp, close, q)
            elif tl < self.OUT[0]:
                close = self.c_shut
                u = ease((tl - self.LIFT[0]) / (self.LIFT[1] - self.LIFT[0]))
                q = ik(grasp + (P_lift - grasp) * u, close, q)
            else:
                close = self.c_shut
                u = ease((tl - self.OUT[0]) / (self.OUT[1] - self.OUT[0]))
                q = ik(P_lift + (P_out - P_lift) * u, close, q)
            qs.append(np.array(q, float))
            cl.append(close)
        self.pick_q, self.pick_close = qs, cl
        self.pick_grasp = grasp
        jumps = [float(np.max(np.abs(qs[i + 1] - qs[i]))) for i in range(len(qs) - 1)]
        self.pick_max_jump_deg = math.degrees(max(jumps))

    def edm_state(self, tl):
        """(wire x from the plate's center, [(bar settle mm, lean deg, lift mm, held)], pin lifts mm) at L6a's tl."""
        w0, w1, x0, x1 = self.WIRE
        if tl < self.WIRE_PARK[0]:
            wx = x0 + (x1 - x0) * smooth((tl - w0) / (w1 - w0))
        else:
            wx = x1 + (self.WIRE_PARK[2] - x1) * smooth((tl - self.WIRE_PARK[0]) / (self.WIRE_PARK[1] - self.WIRE_PARK[0]))
        bars = []
        pins = []
        for k, (bx, xa, xb, g) in enumerate(self.bar_x):
            rel_far = xb - self.edm_c[0]
            t_free = self._wire_time(rel_far)
            settle = 0.5 * smooth((tl - t_free) / 0.12) if tl >= t_free else 0.0
            lean = 0.76 * smooth((tl - t_free - 0.05) / 0.3) if tl >= t_free else 0.0
            lift = 0.0
            pin = 0.0
            held = False
            if k == self.pick_k:
                pin = 65.0 * smooth((tl - self.PIN[0]) / (self.PIN[1] - self.PIN[0]))
                if tl >= self.PIN_DOWN[0]:
                    pin = 65.0 * (1 - smooth((tl - self.PIN_DOWN[0]) / (self.PIN_DOWN[1] - self.PIN_DOWN[0])))
                held = tl >= self.CLOSE[1]
                lift = 65.0 * smooth((tl - self.PIN[0]) / (self.PIN[1] - self.PIN[0])) if not held else 65.0
                if held:
                    lean = 0.0
            pins.append(pin)
            bars.append((settle, lean, lift, held, t_free))
        return wx, bars, pins

    def _wire_time(self, x_rel):
        """L6a's tl at which the wire reaches x_rel (from the plate's center) on its cut."""
        w0, w1, x0, x1 = self.WIRE
        target = (x_rel - x0) / (x1 - x0)
        lo, hi = 0.0, 1.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if smooth(mid) < target:
                lo = mid
            else:
                hi = mid
        return w0 + (w1 - w0) * (lo + hi) / 2

    # ------------------------------------------------------------------------------------------- posing
    def _hide3(self, keep=None):
        for key, names in self.names3.items():
            if key == keep:
                continue
            for n in names:
                self.sc.alpha[n] = 0.0

    def _clip_reset(self, key):
        if key != self._last_set:
            self.sc.__dict__["_clip_b"] = None
            self.sc.__dict__["_clip_n"] = 0
            self._last_set = key

    def at(self, t: float):
        sc = self.sc
        shot = TM.shot3(t)
        t2 = TM.to_v2(t)
        if shot in ("H1b", "L3"):
            self.p2.at(86.6)                       # the lab as in v2's L3 (behind the dome, unseen)
            self.p2._show("atom", False)
            self._hide3(keep="rp")
            self._rp_at(shot, t)
            self._clip_reset("rp")
        elif shot == "L6a":
            self.p2.at(108.6)
            self.p2._show("edm", False)
            self._hide3(keep="edm")
            self._edm_at(t)
            self._clip_reset("edm")
        else:
            self.p2.at(t2 if t2 is not None else 0.0)
            self._hide3()
            self._clip_reset(None)
            return shot
        sc.cam = self.camera(t)
        sc.view_angle = VIEW_ANGLE
        sc.apply()
        return shot

    def rp_state(self, shot, t):
        """(pool level mm, rod lift mm, stream on 0..1, stream front 0..1, coil glow 0..1, shaking, cup heap mm)."""
        if shot == "H1b":
            u = ramp(t, *SPAN3["H1b"])
            return POOL_LEVEL - 6.0 - 3.0 * u, ROD_LIFT, 1.0, 1.0, 1.0, True, 18.0 + 6.0 * u
        tl = t - SPAN3["L3"][0]
        lift = ROD_LIFT * smooth((tl - self.L3_ROD) / 0.35)
        front = smooth((tl - self.L3_ROD - 0.1) / self.L3_FALL) if tl > self.L3_ROD + 0.1 else 0.0
        on = 1.0 if front > 0 else 0.0
        level = POOL_LEVEL - 4.0 * ramp(tl, self.L3_ROD + 0.3, 7.2)
        shaking = True
        heap = 4.0 + 8.0 * ramp(tl, self.L3_ROD + self.L3_FALL + 1.8, 7.2)
        return level, lift, on, front, 1.0, shaking, heap

    def _rp_at(self, shot, t):
        sc, M = self.sc, self.M
        for n in self.names3["rp"]:
            sc.alpha[n] = 1.0
        level, lift, on, front, glow, shaking, heap = self.rp_state(shot, t)
        i = int(np.argmin(np.abs(self.pool_levels - level)))
        body, cut = self.pool_meshes[i]
        sc.set_mesh("v3rp/pool", body)
        sc.set_mesh("v3rp/pool#cut", cut)
        sc.gmat["v3rp:arm_base"] = T((0.0, 0.0, lift))
        # the stream grows down from the nozzle (its front falls) and stays on
        top = M.NOZZLE_EXIT_Z
        frac = max(front, 0.01)
        sc.gmat["v3rp:stream"] = T((0, 0, top)) @ np.diag([1.0, 1.0, frac, 1.0]) @ T((0, 0, -top))
        sc.alpha["v3rp/stream"] = on
        sc.alpha["v3rp/film"] = 1.0 if front >= 0.999 else 0.0
        n = int(round(t * FPS))
        sc.gmat["v3rp:connector"] = T(tuple(M.STACK_DIR * (1.2 if (shaking and front >= 0.999 and (n // 2) % 2) else 0.0)))
        for nm in self.coil_names:
            sc.color[nm] = mix(M.COPPER, COPPER_GLOW, 0.35 + 0.65 * glow) if "#cut" not in nm else \
                lighter(mix(M.COPPER, COPPER_GLOW, 0.35 + 0.65 * glow))
            sc.ambient[nm] = 0.18 + 0.45 * glow
        sc.set_mesh("v3rp/cup_powder", self._heap(heap))
        # the droplets: hot, warm, cooled (by age in video seconds), the sliding and falling powder cooled
        pts, st, age, _ = self.spray[shot].at(t)
        r = 1.8 if shot == "L3" else 3.2
        for nm, sel in (("spray_hot", (st == FLYING) & (age < 0.35)),
                        ("spray_warm", (st == FLYING) & (age >= 0.35) & (age < 0.9)),
                        ("spray_cool", (st != FLYING) | (age >= 0.9))):
            p = pts[sel]
            # 12-sided in L3's close-up, where 6-sided ones read as little cubes (a first-viewer review of r2)
            sc.set_mesh(f"v3rp/{nm}", spheres(p if len(p) else np.zeros((1, 3)), r, res=12 if shot == "L3" else 6))
            sc.alpha[f"v3rp/{nm}"] = 1.0 if len(p) else 0.0

    def _edm_at(self, t):
        sc = self.sc
        for n in self.names3["edm"]:
            sc.alpha[n] = 1.0
        c = self.edm_c
        tl = t - SPAN3["L6a"][0]
        wx, bars, pins = self.edm_state(tl)
        sc.gmat["v3edm_wire"] = T((c[0] + wx, c[1] + self.wire_y, c[2]))
        sparks = self.spark_points(t)
        f = int(round(tl * FPS))
        f = min(max(f, 0), len(self.pick_q) - 1)
        self.rb.set(self.pick_q[f], self.pick_close[f])
        for k, ((bx, xa, xb, g), (settle, lean, lift, held, t_free)) in enumerate(zip(self.bar_x, bars)):
            # the bar settles onto its pad and leans 0.76 deg on the comb's front wall, pivoting on its front foot
            piv = np.array([bx, c[1] - 6.0, c[2] - 50.0])
            Mb = T((0.0, 0.0, -settle + lift)) @ T(tuple(piv)) @ R((1, 0, 0), -lean) @ T(tuple(-piv))
            sc.gmat[g] = Mb
        if self.bar_x and bars[self.pick_k][3]:
            # held: the bar rides with the fingers from the moment they close
            sc.gmat[self.bar_x[self.pick_k][3]] = self._held_T(f)
        for k, pin in enumerate(pins):
            sc.gmat[f"v3edm_pin{k}"] = T((0.0, 0.0, pin))
        sc.set_mesh("v3edm/sparks", spheres(sparks if sparks else [(c[0], c[1], c[2])], 0.7, res=6))
        sc.alpha["v3edm/sparks"] = 1.0 if sparks else 0.0

    def spark_points(self, t):
        """The EDM's sparks at v3's t (world mm, seeded per frame): 8 along the cut in each bar the wire is in."""
        c = self.edm_c
        tl = t - SPAN3["L6a"][0]
        wx, bars, _ = self.edm_state(tl)
        rng = np.random.default_rng(int(round(t * FPS)) + 11)
        sparks = []
        for (bx, xa, xb, g), (settle, lean, lift, held, t_free) in zip(self.bar_x, bars):
            if not (tl >= t_free) and c[0] + wx >= xa:
                zs = rng.uniform(c[2] - 50.0, c[2] + 50.0, 8)
                sparks += [(c[0] + wx + rng.normal(0, 1.0), c[1] + self.wire_y + rng.normal(0, 0.8), z) for z in zs]
        return sparks

    def _grasp_world(self, f):
        """The specimen fingers' grasp point and the tool's frame (4x4, world) at L6a frame f."""
        UA = self.UA
        q = self.pick_q[f]
        fk = UA.fk("ur10e", q)
        W = self.sc.world(self.rb.root)
        return W @ fk["tool0"] @ T((0.0, 0.0, UA.spec_tcp_mm(self.pick_close[f])))

    def _held_T(self, f):
        f_close = int(round(self.CLOSE[1] * FPS))
        G0 = self._grasp_world(min(f_close, len(self.pick_q) - 1))
        G = self._grasp_world(f)
        # the bar's pose when the fingers closed: lifted by the pin, settled, upright
        Mb0 = T((0.0, 0.0, -0.5 + 65.0))
        return G @ np.linalg.inv(G0) @ Mb0

    # ------------------------------------------------------------------------------------------- cameras
    def camera(self, t):
        shot = TM.shot3(t)
        if shot == "L3":
            return self._cam_l3(t)
        if shot == "H1b":
            return self._cam_h1b(t)
        if shot == "L6a":
            return self._cam_l6a(t)
        t2 = TM.to_v2(t)
        return self.p2.camera(t2 if t2 is not None else 0.0)

    def _cam_l3(self, t):
        return cam_l3(t)

    def _cam_h1b(self, t):
        return cam_h1b(t)

    def _cam_l6a(self, t):
        return cam_l6a(t)


# ------------------------------------------------------------------------------------------------- cameras
# module-level, so graphics_v3.py can project points without a scene
EDM_C = SET_EDM + np.array([0.0, 0.0, 900.0])       # L6a: the plate's center (its bar face)


def cam_l3(t):
    tl = t - SPAN3["L3"][0]
    # the crucible, down the stream, the plate's face from above and to the right (from straight in front it is
    # edge-on: it tilts in the x-z plane), then back to the 45-degree floor, the cone and the cup
    # (the cup is in the frame, with margin, from 5.3 s, when "Powder, to the cup" comes up)
    keys = [(0.0, (0.0, 25.0, 1195.0, -72.0, 6.0, 560.0)),
            (1.7, (0.0, 20.0, 1150.0, -70.0, 10.0, 560.0)),
            (3.3, (-15.0, 10.0, 895.0, -52.0, 30.0, 430.0)),
            (5.3, (130.0, 30.0, 500.0, -76.0, 16.0, 2050.0)),
            (7.2, (150.0, 40.0, 480.0, -84.0, 12.0, 2100.0))]
    v = keyed(keys, tl)
    foc = SET_RP + v[:3]
    pos, _ = orbit(foc, v[3], v[4], v[5])
    return cam(pos, foc)


def cam_h1b(t):
    t0, t1 = SPAN3["H1b"]
    tl = t - t0
    # the whole machine in the frame's left 55 % (the right is the gas atomizer's drawing), pushing in on the
    # furnace and the chamber while the stream and the plate are named
    keys = [(0.0, (130.0, 0.0, 800.0, -100.0, 12.0, 3500.0, 0.29)),
            (3.0, (120.0, 0.0, 830.0, -98.0, 12.0, 3300.0, 0.29)),
            (7.5, (60.0, 20.0, 940.0, -94.0, 12.0, 2500.0, 0.33)),
            (12.8, (80.0, 20.0, 900.0, -92.0, 12.0, 2750.0, 0.33))]
    v = keyed(keys, tl)
    tgt = SET_RP + v[:3]
    pos, _ = orbit(tgt, v[3], v[4], v[5])
    return cam(pos, aim_frac(pos, tgt, v[6]))


# L6a's camera keys (local s; focus x, y relative to EDM_C, focus z absolute; the camera's offset from the focus)
L6A_KEYS = [(0.0, (45.0, -6.0, 906.0, -170.0, -300.0, 95.0)),
            (2.4, (50.0, -6.0, 912.0, -200.0, -330.0, 115.0)),
            (4.6, (52.0, -40.0, 960.0, -300.0, -400.0, 140.0)),
            (7.2, (50.0, -100.0, 985.0, -360.0, -440.0, 160.0))]


def cam_l6a(t):
    tl = t - SPAN3["L6a"][0]
    c = EDM_C
    # from the front left: the arm's elbow swings out to the right (+x), the plate's other parts are behind
    v = keyed(L6A_KEYS, tl)
    foc = c + np.array([v[0], v[1], v[2] - c[2]])
    pos = foc + v[3:6]
    return cam(pos, foc)


# label anchors (world) for graphics_v3.py's leader labels
def rp_point(p):
    return SET_RP + np.asarray(p, float)


PLATE_C_MODEL = (-17.8, 0.0, 893.2)        # repowder model.PLATE_C (the plate's center)
