"""Shaded 3D views of the v3 key and the stance ears, from their STLs (issue #354, deck fit).

    python analysis/render_parts.py [cubware cache dir]    (from hardware/deck-fit-cubxl/, after
                                                           cad/build_v3.py and analysis/wobble_model.py)

Writes img/parts_3d.png. A small z-buffered software rasterizer (orthographic, flat shading,
crease and silhouette lines), so it needs only numpy, trimesh and matplotlib: no OpenGL.
Colors follow img/plan_stance.png: keys orange, ears aqua.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent.parent
KEY, EAR, PART = "#f47230", "#00b894", "#c9c9c9"
INK, INK2 = "#191919", "#666666"
P = json.loads((HERE / "cad" / "params_v3.json").read_text())


def load(name):
    return trimesh.load(HERE / "stl" / f"{name}.stl")


def tip_rack_near_ear(cache):
    """Cubware's tip rack in the frame the ears were built in (x 0-21, y 0-138, z up), cropped
    to the stretch beside the ear."""
    tip = trimesh.load(cache / "TipRack.stl")
    tip.apply_transform(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float))
    tip.apply_translation([0, 0, -tip.bounds[0][2]])
    for n, o in (((0, 1, 0), (0, 52, 0)), ((0, -1, 0), (0, 108, 0)), ((0, 0, -1), (0, 0, 36))):
        tip = trimesh.intersections.slice_mesh_plane(tip, n, o, cap=False)
    return tip


def vial_holder_near_ear(cache):
    """Cubware's 9-vial holder around vial 5 (x -17 to 17, y -170 to -94)."""
    import cadquery as cq
    vh = cq.importers.importStep(str(cache / "9VialHolder.step"))
    crop = cq.Workplane("XY").box(40, 76, 40, centered=(True, True, False)).translate((0, -132, -1))
    part = vh.intersect(crop)
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "vh.stl"
        cq.exporters.export(part, str(f), tolerance=0.05, angularTolerance=0.1)
        return trimesh.load(f)


def view_matrix(azim, elev):
    """Rows: screen right, screen up, toward the viewer (z up in the world)."""
    a, e = math.radians(azim), math.radians(elev)
    toward = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    right = np.cross([0, 0, 1.0], toward)
    right /= np.linalg.norm(right)
    up = np.cross(toward, right)
    return np.vstack([right, up, toward])


class Canvas:
    def __init__(self, meshes, azim, elev, px=900, pad=0.06, fit=None):
        self.R = view_matrix(azim, elev)
        pts = np.vstack([m.vertices for m, _ in (fit or meshes)]) @ self.R.T
        lo, hi = pts[:, :2].min(0), pts[:, :2].max(0)
        span = (hi - lo).max() * (1 + 2 * pad)
        self.c = (lo + hi) / 2
        self.s = px / span
        self.n = px
        self.rgb = np.ones((px, px, 3))
        self.z = np.full((px, px), -np.inf)
        self.meshes = meshes

    def to_px(self, p):
        q = np.atleast_2d(p) @ self.R.T
        x = (q[:, 0] - self.c[0]) * self.s + self.n / 2
        y = self.n / 2 - (q[:, 1] - self.c[1]) * self.s
        return np.column_stack([x, y, q[:, 2] * self.s])

    def fill(self, mesh, color, light=(0.35, 0.45, 0.82), two_sided=False):
        L = np.asarray(light, float)
        L /= np.linalg.norm(L)
        base = np.array(matplotlib.colors.to_rgb(color))
        nv = mesh.face_normals @ self.R.T           # normals in view space
        V = self.to_px(mesh.vertices)
        for f, n in zip(mesh.faces, nv):
            if n[2] <= 1e-9:
                if not two_sided:
                    continue                         # back face
                n = -n
            a, b, c = V[f]
            x0, x1 = int(max(0, math.floor(min(a[0], b[0], c[0])))), int(min(self.n - 1, math.ceil(max(a[0], b[0], c[0]))))
            y0, y1 = int(max(0, math.floor(min(a[1], b[1], c[1])))), int(min(self.n - 1, math.ceil(max(a[1], b[1], c[1]))))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-12:
                continue
            w0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
            w1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            z = w0 * a[2] + w1 * b[2] + w2 * c[2]
            zb = self.z[y0:y1 + 1, x0:x1 + 1]
            m = inside & (z > zb)
            if not m.any():
                continue
            lam = 0.42 + 0.58 * max(0.0, float(n @ L))
            col = np.clip(base * lam + 0.06 * (1 - lam), 0, 1)
            zb[m] = z[m]
            self.rgb[y0:y1 + 1, x0:x1 + 1][m] = col

    def lines(self, mesh, crease_deg=25.0, color=(0.1, 0.1, 0.1), alpha=0.55, tol=1.5):
        """Crease edges and silhouettes, drawn where they're not hidden."""
        nv = mesh.face_normals @ self.R.T
        adj = mesh.face_adjacency
        edges = mesh.face_adjacency_edges
        crease = mesh.face_adjacency_angles > math.radians(crease_deg)
        front = nv[:, 2] > 1e-9
        sil = front[adj[:, 0]] != front[adj[:, 1]]
        vis_face = front[adj[:, 0]] | front[adj[:, 1]]
        sel = (crease & vis_face) | sil
        V = self.to_px(mesh.vertices)
        col = np.array(color)
        for e in edges[sel]:
            p, q = V[e[0]], V[e[1]]
            k = int(max(2, np.hypot(*(q[:2] - p[:2])) * 1.5))
            t = np.linspace(0, 1, k)
            xy = p[None, :] * (1 - t[:, None]) + q[None, :] * t[:, None]
            xi, yi = xy[:, 0].astype(int), xy[:, 1].astype(int)
            ok = (xi >= 0) & (xi < self.n) & (yi >= 0) & (yi < self.n)
            xi, yi, zz = xi[ok], yi[ok], xy[ok, 2]
            vis = zz >= self.z[yi, xi] - tol
            self.rgb[yi[vis], xi[vis]] = self.rgb[yi[vis], xi[vis]] * (1 - alpha) + col * alpha

    def render(self):
        for m, c in self.meshes:
            self.fill(m, c, two_sided=(c == PART))
        for m, c in self.meshes:
            self.lines(m, alpha=0.3 if c == PART else 0.55)
        return self.rgb


def panel(ax, cv, title):
    ax.imshow(cv.render(), interpolation="lanczos")
    ax.set_axis_off()
    ax.set_title(title, fontsize=10, color=INK, pad=2)


def note(ax, cv, xyz, text, dx, dy):
    x, y, _ = cv.to_px(np.asarray(xyz, float))[0]
    ax.annotate(text, xy=(x, y), xytext=(x + dx, y + dy), fontsize=8.5, color=INK,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9),
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, shrinkA=0, shrinkB=0))


def main():
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/cubware-0d9e2db")
    T = load("deck_key_v3_T_tiprack")
    V = load("deck_key_v3_V_vialholder")
    ear_t = load("ear_tiprack_px")
    ear_v = load("ear_vialholder_px")
    kt = V.copy()
    kt.apply_translation((35.13, 79.87, 0.0))      # the ear's key, pill top at the deck (z = 0)
    kv = V.copy()
    kv.apply_translation((25.0, -135.0, 0.0))
    rack = tip_rack_near_ear(cache)
    holder = vial_holder_near_ear(cache)

    fig, axs = plt.subplots(2, 2, figsize=(11, 10), dpi=130)
    fig.patch.set_facecolor("white")
    a = axs[0, 0]
    cv = Canvas([(T, KEY)], azim=-15, elev=-12)
    panel(a, cv, "v3 key (T, for the tip rack), +x side, from a little below")
    bx = P["pill_w"] / 2 + P["bump_h"]
    note(a, cv, (bx, 0.0, sum(P["bump_z"]) / 2), "side spring's bump\n(0.22 mm proud)", 0, -150)
    note(a, cv, (P["arm_out"] + P["barb_u"], 4.9, -9.45), "barb", 150, 40)
    note(a, cv, (P["arm_out"], -3.0, -12.0), "latch arm", -230, 60)
    a = axs[0, 1]
    cv = Canvas([(T, KEY)], azim=-60, elev=48)
    panel(a, cv, "the same key from above: the T nub goes into the rack's pocket")
    note(a, cv, (0.0, -1.0, 1.8), "T nub", -170, -90)
    gx = sum(P["spring_gap_x"]) / 2
    note(a, cv, (gx, 3.0, 0.0), "gap behind\nthe side spring", 190, -120)
    a = axs[1, 0]
    cv = Canvas([(rack, PART), (ear_t, EAR), (kt, KEY)], azim=-30, elev=22, fit=[(ear_t, EAR), (kt, KEY), (rack, PART)])
    panel(a, cv, "tip rack stance ear (+x side) on its key, glued to the rack (gray)")
    note(a, cv, (21.05, 66.0, 18.0), "glue joint: the\near's wall on the\nrack's side wall", -120, -150)
    note(a, cv, (35.13 + 5.2, 79.87, -6.0), "v3 key (V), in the\nnext column's slot", 160, 60)
    a = axs[1, 1]
    cv = Canvas([(holder, PART), (ear_v, EAR), (kv, KEY)], azim=-30, elev=22)
    panel(a, cv, "9-vial holder stance ear on its key, glued round vial 5 (gray)")
    note(a, cv, (25.0 + 5.2, -135.0, -6.0), "v3 key (V)", 170, 60)
    fig.tight_layout()
    out = HERE / "img" / "parts_3d.png"
    fig.savefig(out, facecolor="white")
    print("wrote", out.relative_to(HERE))


if __name__ == "__main__":
    main()
