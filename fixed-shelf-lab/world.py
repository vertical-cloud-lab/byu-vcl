"""Scene plumbing (plotter, static and moving groups, arms, people) and the lab layouts A, A2, A3, B, B2, B3."""
from __future__ import annotations

import math
import random

import numpy as np
import pyvista as pv
import vtk

import geom as G
from geom import Asm, T, Rz

LANE_OFF = 1.35            # truck pivot lane, from the pallets' front line (A-type aisles)
AISLE_A = 3.70             # pallet edge to pallet edge, one face per aisle (VDI 2198: 77 + 13 + 48 + 8 in)
AISLE_B = 4.10             # two faces, pivoting on the centre line: 2 x 77 in turning radius + clearance
GANTRY_Y = -0.57           # A-type gantry centre line, in front of the face
FLUE = 0.15                # back-to-back gap between paired rows (B2, B3)


def surface_style(s):
    s = min(max(float(s), 0.0), 1.0)
    return dict(specular=0.35 * s * s, specular_power=12.0 + 68.0 * s)


# ---------------------------------------------------------------- the renderer wrapper
class Stage:
    def __init__(self, size=(1920, 1080)):
        self.size = size
        self.p = pv.Plotter(off_screen=True, window_size=size, lighting="none")
        self.p.set_background((0.97, 0.975, 0.98), top=(0.80, 0.85, 0.91))
        kit = vtk.vtkLightKit()
        kit.SetKeyLightElevation(52.0)
        kit.SetKeyLightAzimuth(-30.0)
        kit.SetKeyLightIntensity(1.12)
        kit.SetKeyToFillRatio(2.4)
        kit.SetKeyToHeadRatio(5.0)
        kit.SetKeyToBackRatio(3.5)
        kit.AddLightsToRenderer(self.p.renderer)
        self.p.enable_anti_aliasing("fxaa")
        self.ren = self.p.renderer

    def add(self, mesh, mat):
        rgb, spec, op, lit = G.MAT[mat]
        kw = dict(color=rgb, opacity=op, smooth_shading=False, show_scalar_bar=False)
        if lit:
            kw.update(surface_style(spec), ambient=0.26, diffuse=0.82)
        else:
            kw.update(ambient=1.0, diffuse=0.0, specular=0.0)
        a = self.p.add_mesh(mesh, **kw)
        if not lit:
            a.GetProperty().LightingOff()
        return a

    def static(self, asm: Asm):
        out = []
        for mat, m in asm.merged().items():
            out.append(self.add(m, mat))
        return out

    def camera(self, pos, focal, angle=35.0, up=(0, 0, 1)):
        c = self.p.camera
        c.position = tuple(pos)
        c.focal_point = tuple(focal)
        c.up = up
        c.view_angle = angle
        self.ren.ResetCameraClippingRange()
        c.clipping_range = (0.3, 400.0)

    def project(self, pt):
        r = self.ren
        r.SetWorldPoint(float(pt[0]), float(pt[1]), float(pt[2]), 1.0)
        r.WorldToDisplay()
        x, y, z = r.GetDisplayPoint()
        return x, self.size[1] - y, z

    def snap(self):
        self.p.render()
        return self.p.screenshot(return_img=True)


class Dyn:
    """A rigid group: its meshes in a local frame, placed by a 4x4 matrix."""

    def __init__(self, st: Stage, asm: Asm, M=None, visible=True):
        self.actors = st.static(asm)
        self.M = np.eye(4)
        self.set(np.eye(4) if M is None else M)
        self.show(visible)

    def set(self, M):
        self.M = np.asarray(M, float)
        vm = pv.vtkmatrix_from_array(self.M)
        for a in self.actors:
            a.SetUserMatrix(vm)

    def show(self, v=True):
        for a in self.actors:
            a.SetVisibility(bool(v))

    def opacity(self, f):
        for a in self.actors:
            pr = a.GetProperty()
            if not hasattr(a, "_op0"):
                a._op0 = pr.GetOpacity()
            pr.SetOpacity(a._op0 * f)
            a.SetVisibility(f > 0.01)


def unit_rod(r, res=14):
    return pv.Cylinder(center=(0, 0, 0.5), direction=(0, 0, 1), radius=r, height=1.0, resolution=res)


class ArmActor:
    """Draws an ArmGeom from solved joint points."""

    def __init__(self, st: Stage, geo: G.ArmGeom, mats=("arm", "joint", "dark"), gripper=True):
        self.g = geo
        link, joint, dark = mats
        r = geo.r
        self.rods = [st.add(unit_rod(r * 1.0), joint),       # base -> shoulder
                     st.add(unit_rod(r * 0.95), link),       # upper arm
                     st.add(unit_rod(r * 0.85), link),       # forearm
                     st.add(unit_rod(r * 0.70), joint)]      # wrist
        self.joints = [st.add(unit_rod(r * 1.25, 20), joint) for _ in range(3)]
        self.base = st.add(unit_rod(r * 1.45, 24), joint)
        self.grip = []
        if gripper:
            self.grip = [st.add(pv.Box(bounds=(-0.5, 0.5, -0.5, 0.5, 0.0, 1.0)), dark) for _ in range(3)]
        self.visible = True

    @staticmethod
    def _set(a, M):
        a.SetUserMatrix(pv.vtkmatrix_from_array(M))

    def pose(self, J, open_=0.5):
        g = self.g
        sgn = 1.0 if g.up else -1.0
        B, S, E, W, Wt, Tp, td, ax = J["B"], J["S"], J["E"], J["W"], J["Wt"], J["T"], J["td"], J["axis"]
        self._set(self.base, G.frame_from(B - np.array([0, 0, sgn * 0.02]), B + np.array([0, 0, sgn * 0.06])))
        for a, (p0, p1) in zip(self.rods, ((B, S), (S, E), (E, W), (W, Wt))):
            self._set(a, G.frame_from(p0, p1))
        w = g.r * 2.3
        for a, p in zip(self.joints, (S, E, W)):
            self._set(a, G.frame_from(p - ax * w / 2, p + ax * w / 2))
        if self.grip:
            # gripper body along the tool direction, fingers either side along the joint axis
            side = ax
            body_len = g.tool * 0.45
            Mb = G.frame_from(Wt, Wt + td * body_len)
            Mb[:3, 0] *= g.r * 1.6
            Mb[:3, 1] *= g.r * 1.6
            self._set(self.grip[0], Mb)
            gap = g.r * (0.35 + 0.9 * open_)
            for a, s in zip(self.grip[1:], (-1, 1)):
                p0 = Wt + td * body_len + side * s * gap
                Mf = G.frame_from(p0, p0 + td * (g.tool * 0.55))
                Mf[:3, 0] *= g.r * 0.35
                Mf[:3, 1] *= g.r * 0.35
                self._set(a, Mf)

    def show(self, v=True):
        for a in self.rods + self.joints + [self.base] + self.grip:
            a.SetVisibility(bool(v))


class PersonActor:
    def __init__(self, st: Stage, harness=False, vest=True, shirt="shirt"):
        self.body = Dyn(st, G.person_parts(vest=vest, harness=harness, shirt=shirt))
        self.arms = [[st.add(unit_rod(0.045), "shirt" if not vest else "vest"), st.add(unit_rod(0.04), "skin")]
                     for _ in range(2)]
        self.hands = [st.add(pv.Sphere(radius=0.045, center=(0, 0, 0)), "skin") for _ in range(2)]
        self.M = np.eye(4)

    def place(self, M, hands=None):
        """M: the person's frame (feet, facing +x). hands: two world points or None for arms down."""
        self.M = M
        self.body.set(M)
        for i, sy in enumerate((-1, 1)):
            sh = (M @ np.array([0.0, sy * 0.23, 1.38, 1.0]))[:3]
            if hands is None:
                hand = (M @ np.array([0.02, sy * 0.27, 0.80, 1.0]))[:3]
            else:
                hand = np.asarray(hands[i], float)
            out = (M[:3, :3] @ np.array([-0.3, sy * 0.6, -1.0]))
            E, H = G.arm_points(sh, hand, 0.30, 0.29, out)
            ArmActor._set(self.arms[i][0], G.frame_from(sh, E))
            ArmActor._set(self.arms[i][1], G.frame_from(E, H))
            Mh = np.eye(4)
            Mh[:3, 3] = H
            ArmActor._set(self.hands[i], Mh)

    def show(self, v=True):
        self.body.show(v)
        for pr in self.arms:
            for a in pr:
                a.SetVisibility(bool(v))
        for a in self.hands:
            a.SetVisibility(bool(v))


# ---------------------------------------------------------------- pallets and fillers
SO101 = dict(d1=0.10, L1=0.116, L2=0.135, wrist=0.05, tool=0.07, r=0.018, up=True)


def so101_static(base, tcp, td=(0, 0, -1)):
    """A posed SO-101 as static geometry (white printed links, black servos)."""
    g = G.ArmGeom(**SO101)
    J = g.solve(base, tcp, td)
    a = Asm()
    a.box("dark", base[0] - 0.05, base[0] + 0.05, base[1] - 0.05, base[1] + 0.05, base[2], base[2] + 0.04)
    a.rod("white", J["B"], J["S"], 0.022)
    a.rod("white", J["S"], J["E"], 0.016)
    a.rod("white", J["E"], J["W"], 0.014)
    a.rod("dark", J["W"], J["Wt"], 0.012)
    for p in (J["S"], J["E"]):
        a.rod("dark", p - J["axis"] * 0.025, p + J["axis"] * 0.025, 0.02)
    a.rod("dark", J["Wt"], J["T"], 0.008)
    return a


FILL_TYPES = ["ot2", "print", "cubxl", "chem", "print2"]


def filler(kind, rng):
    a = Asm()
    a.extend(G.pallet())
    if kind == "ot2":
        a.extend(G.ot2(with_rack=rng.random() < 0.6), T(0.04, 0.05, 0))
        a.extend(so101_static((0.88, 0.55, 0), (0.80, 0.30, 0.10)))
        a.extend(G.vial_rack(), T(0.80, 0.15, 0))
    elif kind == "print":
        a.extend(G.h2d(), T(0.04, 0.06, 0))
        a.extend(G.a1mini("spool_b"), T(0.66, 0.06, 0))
    elif kind == "cubxl":
        a.extend(G.cubxl(slot_rack=rng.random() < 0.5), T(0.03, 0.08, 0))
        a.extend(so101_static((0.30, 0.85, 0), (0.18, 0.62, 0.15)))
    elif kind == "chem":
        a.extend(G.balance(), T(0.06, 0.05, 0))
        a.extend(G.hotplate(), T(0.36, 0.06, 0))
        a.extend(G.vial_rack(), T(0.62, 0.10, 0))
        a.extend(G.vial_rack(), T(0.62, 0.24, 0))
        a.extend(so101_static((0.80, 0.55, 0), (0.62, 0.30, 0.12)))
        a.extend(G.ot2(with_rack=False), T(0.56, 0.48, 0) @ Rz(0.0)) if rng.random() < 0.0 else None
    elif kind == "print2":
        a.extend(G.a1mini("spool_a"), T(0.08, 0.06, 0))
        a.extend(G.a1mini("spool_b"), T(0.50, 0.06, 0))
        a.extend(so101_static((0.95, 0.45, 0), (0.80, 0.22, 0.10)))
    return a


def hero_pallet(with_rack=True, with_items=("ot2", "a1", "bal", "so")):
    """The pallet loaded in the film: OT-2 (vial rack in its front slot), A1 mini, balance, SO-101."""
    a = Asm()
    a.extend(G.pallet())
    if "ot2" in with_items:
        a.extend(G.ot2(with_rack=with_rack), T(*HERO["ot2"]))
    if "a1" in with_items:
        a.extend(G.a1mini("spool_a"), T(*HERO["a1"]))
    if "bal" in with_items:
        a.extend(G.balance(), T(*HERO["bal"]))
    return a


HERO = dict(ot2=(0.04, 0.05, 0.0), a1=(0.80, 0.06, 0.0), bal=(0.86, 0.66, 0.0), so=(0.68, 0.62, 0.0))
VIAL_IN_OT2 = (0.04 + 0.30, 0.05 + 0.14, 0.10)    # the vial rack's corner in hero-pallet coordinates


# ---------------------------------------------------------------- layouts
class System:
    """One shelf system placed in the world: M maps system coordinates (face at y=0 looking -y) to world."""

    def __init__(self, M, name=""):
        self.M = np.asarray(M, float)
        self.name = name

    def pallet_M(self, bay, pos, k):
        return self.M @ T(G.pallet_x(bay, pos), -G.OVERHANG, G.deck_z(k))

    def to_world(self, p):
        return (self.M @ np.array([p[0], p[1], p[2], 1.0]))[:3]

    def face_dir(self):
        return self.M[:3, :3] @ np.array([0, -1.0, 0])


def system_asm(sysobj: System, rng, skip=(), special=None, density=0.92, levels=G.LEVELS):
    """Rack + filled pallets of one system, in world coordinates."""
    a = Asm()
    a.extend(G.rack_system(levels=levels), sysobj.M)
    cache = {}
    for b in range(G.NBAY):
        for pos in range(2):
            for k in range(levels):
                key = (b, pos, k)
                if key in skip:
                    continue
                if special and key in special:
                    pa = special[key]
                else:
                    if rng.random() > density:
                        continue
                    kind = rng.choice(FILL_TYPES)
                    if kind not in cache:
                        cache[kind] = [filler(kind, random.Random(i)) for i in range(2)]
                    pa = cache[kind][rng.randrange(2)]
                a.extend(pa, sysobj.pallet_M(b, pos, k))
    return a


def gantry_A_fixed():
    """A-type gantry for one system, in system coordinates: two Z rails at the ends of the face (static part)
    and the X beam (moving part, built at z = 0). Returns (static, beam, carriage)."""
    st, beam, car = Asm(), Asm(), Asm()
    y = GANTRY_Y
    xl, xr = -0.42, G.SYS_L + 0.42
    for x in (xl, xr):
        st.box("gantry", x - 0.11, x + 0.11, y - 0.11, y + 0.11, 0, 13.45)
        st.box("dark", x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0, 0.02)
        st.box("rail", x - 0.115, x + 0.115, y + 0.10, y + 0.115, 0.2, 13.3)          # toothed belt face
        st.box("tie", x - 0.08, x + 0.08, y - 0.08, y + 0.8, 13.45, 13.55)            # tie back to the rack top
    beam.box("gantry", xl - 0.12, xr + 0.12, y - 0.09, y + 0.09, -0.13, 0.13)
    beam.box("rail", xl, xr, y + 0.09, y + 0.10, -0.05, 0.05)
    for x in (xl, xr):
        beam.box("carriage", x - 0.17, x + 0.17, y - 0.17, y + 0.17, -0.22, 0.22)
    car.box("carriage", -0.24, 0.24, y + 0.10, y + 0.30, -0.26, 0.20)
    car.box("accent", -0.24, 0.24, y + 0.30, y + 0.305, -0.05, 0.05)
    car.box("carriage", -0.10, 0.10, y + 0.12, y + 0.30, -0.33, -0.26)
    return st, beam, car


ARM_BASE_DY = GANTRY_Y + 0.21          # arm base y relative to the face (hangs under the carriage)
ARM_BASE_DZ = -0.33


def gantry_A_travel(span=3.3):
    """A3: the gantry frame (two Z columns + X beam) rides a floor rail and a ceiling rail along the row.
    Returns (frame, beam, carriage) in a frame whose origin is the frame's left column foot."""
    fr, beam, car = Asm(), Asm(), Asm()
    y = GANTRY_Y
    for x in (0.0, span):
        fr.box("gantry", x - 0.11, x + 0.11, y - 0.11, y + 0.11, 0.05, 13.35)
        fr.box("carriage", x - 0.22, x + 0.22, y - 0.16, y + 0.16, 0.0, 0.16)
        fr.box("carriage", x - 0.22, x + 0.22, y - 0.16, y + 0.16, 13.30, 13.45)
        fr.box("rail", x - 0.115, x + 0.115, y + 0.10, y + 0.115, 0.3, 13.2)
    fr.box("gantry", -0.11, span + 0.11, y - 0.08, y + 0.08, 13.30, 13.42)
    beam.box("gantry", -0.24, span + 0.24, y - 0.09, y + 0.09, -0.13, 0.13)
    beam.box("rail", 0.0, span, y + 0.09, y + 0.10, -0.05, 0.05)
    for x in (0.0, span):
        beam.box("carriage", x - 0.17, x + 0.17, y - 0.17, y + 0.17, -0.22, 0.22)
    car.box("carriage", -0.24, 0.24, y + 0.10, y + 0.30, -0.26, 0.20)
    car.box("accent", -0.24, 0.24, y + 0.30, y + 0.305, -0.05, 0.05)
    car.box("carriage", -0.10, 0.10, y + 0.12, y + 0.30, -0.33, -0.26)
    return fr, beam, car


def travel_rails(x0, x1, y):
    a = Asm()
    a.box("rail", x0, x1, y - 0.12, y + 0.12, 0.0, 0.012)
    a.box("rail", x0, x1, y - 0.12, y + 0.12, 13.45, 13.55)
    for x in np.arange(x0, x1 + 0.01, 3.0):
        a.box("roof", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 13.55, G.CEIL)
    return a


def gantry_B_portal(half, span):
    """B-type: four corner columns, two cross beams and a centre X beam moving together in z; a carriage on the
    X beam carries a Y slide with the arm at its end. `half` = distance from the aisle centre to the columns,
    `span` = column spacing along x. Built in a frame at the aisle centre line, left end, z of the beams = 0
    (frame part at real height). Returns (columns, frame, carriage, slide)."""
    cols, fr, car, sl = Asm(), Asm(), Asm(), Asm()
    for x in (0.0, span):
        for sy in (-1, 1):
            y = sy * half
            cols.box("gantry", x - 0.11, x + 0.11, y - 0.11, y + 0.11, 0.0, 13.45)
            cols.box("dark", x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.0, 0.02)
            cols.box("rail", x - 0.115, x + 0.115, y - sy * 0.115, y - sy * 0.10, 0.2, 13.3)
        cols.box("gantry", x - 0.08, x + 0.08, -half, half, 13.40, 13.50)
    for x in (0.0, span):
        fr.box("gantry", x - 0.09, x + 0.09, -half + 0.1, half - 0.1, -0.12, 0.12)
        for sy in (-1, 1):
            fr.box("carriage", x - 0.17, x + 0.17, sy * half - 0.17, sy * half + 0.17, -0.22, 0.22)
    fr.box("gantry", -0.09, span + 0.09, -0.10, 0.10, -0.13, 0.13)
    fr.box("rail", 0.0, span, -0.105, 0.105, 0.13, 0.14)
    car.box("carriage", -0.26, 0.26, -0.26, 0.26, -0.30, -0.13)
    car.box("accent", -0.265, 0.265, -0.20, 0.20, -0.25, -0.18)
    sl.box("alu", -0.08, 0.08, -0.85, 0.85, -0.42, -0.30)
    sl.box("carriage", -0.12, 0.12, -0.12, 0.12, -0.50, -0.42)
    return cols, fr, car, sl


def building(x0, x1, y0, y1, back_wall_y=None, walls=True, roof=True):
    a = Asm()
    a.box("floor", x0, x1, y0, y1, -0.05, 0.0)
    # roof steel: trusses across y every 6 m, purlins along x, left open so the camera sees in
    if roof:
        for x in np.arange(x0, x1 + 0.01, 6.0):
            a.box("roof", x - 0.08, x + 0.08, y0, y1, G.CEIL, G.CEIL + 0.45)
        for y in np.arange(y0, y1 + 0.01, 4.0):
            a.box("roof", x0, x1, y - 0.05, y + 0.05, G.CEIL + 0.45, G.CEIL + 0.55)
    if back_wall_y is not None and walls:
        a.box("wall", x0, x1, back_wall_y, back_wall_y + 0.25, 0.0, G.CEIL + 0.55)
        for x in np.arange(x0, x1 + 0.01, 6.0):
            a.box("roof", x - 0.15, x + 0.15, back_wall_y - 0.3, back_wall_y, 0.0, G.CEIL + 0.5)
    return a


# guide lines on the floor -------------------------------------------------------------------------------
def line_strip(points, w=0.09, z=0.008, mat="line_dim"):
    """A flat strip along a polyline (list of xy points)."""
    a = Asm()
    pts = [np.asarray(p, float) for p in points]
    for p0, p1 in zip(pts[:-1], pts[1:]):
        d = p1 - p0
        L = np.linalg.norm(d)
        if L < 1e-6:
            continue
        n = np.array([-d[1], d[0]]) / L * (w / 2)
        quad = np.array([[*(p0 + n), z], [*(p1 + n), z], [*(p1 - n), z], [*(p0 - n), z]])
        a.add(mat, pv.PolyData(quad, faces=[4, 0, 1, 2, 3]))
    return a


def ring(c, r, w=0.08, z=0.008, mat="line_dim", n=40):
    ang = np.linspace(0, 2 * np.pi, n + 1)
    a = Asm()
    outer = np.c_[c[0] + (r + w / 2) * np.cos(ang), c[1] + (r + w / 2) * np.sin(ang), np.full(n + 1, z)]
    inner = np.c_[c[0] + (r - w / 2) * np.cos(ang), c[1] + (r - w / 2) * np.sin(ang), np.full(n + 1, z)]
    pts = np.vstack([outer, inner])
    faces = []
    for i in range(n):
        faces += [4, i, i + 1, n + 1 + i + 1, n + 1 + i]
    a.add(mat, pv.PolyData(pts, faces=faces))
    return a


def guide_network(lane_y, x0, x1, spur_xs, face_y, mat="line_dim", node_r=0.22):
    """Lane along x at lane_y; a spur from the lane to the face at each x; a ring at each node."""
    a = Asm()
    a.extend(line_strip([(x0, lane_y), (x1, lane_y)], mat=mat))
    for x in spur_xs:
        a.extend(line_strip([(x, lane_y), (x, face_y)], mat=mat))
        a.extend(ring((x, lane_y), node_r, mat=mat))
    return a


# ---------------------------------------------------------------- the truck as a moving thing
class Truck:
    def __init__(self, st: Stage, with_tech=False):
        parts = G.truck_parts()
        self.base = Dyn(st, parts["base"])
        self.st2 = Dyn(st, parts["st2"])
        self.st3 = Dyn(st, parts["st3"])
        self.plat = Dyn(st, parts["plat"])
        self.forks = Dyn(st, parts["forks"])
        self.tech = PersonActor(st, harness=True) if with_tech else None
        self.tether = st.add(unit_rod(0.012, 8), "harness") if with_tech else None
        self.Mbase = np.eye(4)
        self.Mplat = np.eye(4)

    def place(self, P, theta, h, forks="on", fork_M=None):
        """P: pivot point (between the load wheels) in xy; theta: heading; h: platform raise (m)."""
        ld = G.TRUCK["load_dist"]
        O = np.array([P[0] - ld * math.cos(theta), P[1] - ld * math.sin(theta)])
        Mb = T(O[0], O[1], 0.0) @ Rz(theta)
        self.Mbase = Mb
        self.base.set(Mb)
        self.st2.set(Mb @ T(0, 0, 0.40 * h))
        self.st3.set(Mb @ T(0, 0, 0.80 * h))
        Mp = Mb @ T(0, 0, h)
        self.Mplat = Mp
        self.plat.set(Mp)
        if forks == "on":
            self.forks.show(True)
            self.forks.set(Mp)
        elif forks == "off":
            self.forks.show(False)
        elif forks == "at":
            self.forks.show(True)
            self.forks.set(fork_M)
        if self.tech is not None:
            Mt = Mp @ T(-0.42, 0.0, G.TRUCK["stand0"])
            return Mt
        return None

    def pallet_M(self):
        """Where a carried pallet's origin is (deck front-left corner), for the current platform."""
        return self.Mplat @ T(0.035, G.PALLET / 2, G.TRUCK["fork0"] + 0.035) @ Rz(-math.pi / 2)

    def tech_pose(self, Mt, hands=None, show=True):
        if self.tech is None:
            return
        self.tech.show(show)
        self.tether.SetVisibility(show)
        if not show:
            return
        self.tech.place(Mt, hands)
        d_ring = (Mt @ np.array([-0.14, 0.0, 1.33, 1.0]))[:3]
        anchor = (self.Mplat @ np.array([-0.55, 0.0, G.TRUCK["guard"] - 0.08, 1.0]))[:3]
        ArmActor._set(self.tether, G.frame_from(d_ring, anchor))
