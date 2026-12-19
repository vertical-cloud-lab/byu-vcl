"""Takes the maker's mark off the arm's joint caps.

Universal Robots' own visual meshes (which PR 318's ur_arm.py downloads) carry the company's mark as a shallow
relief on the top face of every pale-blue joint cap. These videos show no logos, so the relief is pressed flat:
on each cap, a smooth surface is fitted to the top face (a quadric, robust to the relief), and every vertex of
the relief within the mark's radius is moved onto it. Nothing else about the arm changes: same meshes, same
colours, the caps keep their outline, their rim and their four screw notches.
"""
from __future__ import annotations

import numpy as np

BLUE = (0.73, 0.84, 0.91)       # the caps' colour in ur_arm.arm_meshes
DEPTH = 2.2                     # mm: relief deeper or taller than this is not the mark and is left alone
RADIUS = 0.66                   # share of the top face's radius that the mark can occupy


def _is_cap(col) -> bool:
    return all(abs(a - b) < 0.03 for a, b in zip(col, BLUE))


def _fit(u, v, w, wt):
    A = np.column_stack([np.ones_like(u), u, v, u * u, u * v, v * v])
    sw = np.sqrt(wt)[:, None]
    coef, *_ = np.linalg.lstsq(A * sw, w * sw[:, 0], rcond=None)
    return coef, A @ coef


def flatten_cap(comp):
    """One cap (a connected pale-blue shell) with its top face's relief pressed onto a fitted smooth surface."""
    comp = comp.compute_normals(cell_normals=True, point_normals=False)
    tri = comp.faces.reshape(-1, 4)[:, 1:]
    P = np.asarray(comp.points, float).copy()
    N = np.asarray(comp.cell_data["Normals"], float)
    area = np.asarray(comp.compute_cell_sizes(length=False, volume=False).cell_data["Area"], float)
    # the cap's axis: the box axis its normals lean along; its top face: what faces that way
    lean = (N * area[:, None]).sum(0)
    k = int(np.argmax(np.abs(lean)))
    axis = np.zeros(3)
    axis[k] = np.sign(lean[k])
    top = N @ axis > 0.80
    if area[top].sum() < 0.05 * area.sum():
        return comp
    d = (N[top] * area[top, None]).sum(0)
    d /= np.linalg.norm(d)
    e1 = np.cross(d, [1.0, 0.0, 0.0] if abs(d[0]) < 0.9 else [0.0, 1.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    cen = np.average(P[tri[top]].mean(1), axis=0, weights=area[top])
    Q = P - cen
    u, v, w = Q @ e1, Q @ e2, Q @ d
    fc = P[tri].mean(1) - cen
    fu, fv, fw = fc @ e1, fc @ e2, fc @ d
    r_top = float(np.sqrt((fu[top] ** 2 + fv[top] ** 2).max()))
    r_in = RADIUS * r_top
    near = top & (np.hypot(fu, fv) < r_in * 1.15) & (N @ d > 0.94)
    if near.sum() < 12:
        return comp
    wt = area[near].copy()
    for _ in range(12):                                  # robust: the mark's raised and sunk faces lose their weight
        coef, pred = _fit(fu[near], fv[near], fw[near], wt)
        res = fw[near] - pred
        s = max(0.05, 1.4826 * float(np.median(np.abs(res))))
        wt = area[near] * np.clip(1.0 - (res / (3.0 * s)) ** 2, 0.0, None) ** 2 + 1e-9
    A = np.column_stack([np.ones_like(u), u, v, u * u, u * v, v * v])
    surf = A @ coef
    rr = np.hypot(u, v)
    move = (rr < r_in) & (np.abs(w - surf) < DEPTH)
    # ease the correction out over the last tenth of the radius, so no crease is left at its edge
    blend = np.clip((r_in - rr) / (0.1 * r_in), 0.0, 1.0)
    w_new = np.where(move, w + (surf - w) * blend, w)
    P2 = cen + np.outer(u, e1) + np.outer(v, e2) + np.outer(w_new, d)
    out = comp.copy()
    out.points = P2
    out.clear_data()
    return out.clean(tolerance=1e-4, absolute=True).triangulate()


def flatten(mesh):
    """Every cap in a pale-blue mesh (a link can have two)."""
    import pyvista as pv
    m = mesh.triangulate().clean(tolerance=1e-5)
    conn = m.connectivity()
    ids = np.unique(conn.cell_data["RegionId"])
    parts = []
    for r in ids:
        c = conn.extract_cells(conn.cell_data["RegionId"] == r).extract_surface(algorithm=None)
        c.clear_data()
        parts.append(flatten_cap(c.triangulate()) if c.n_cells > 2000 else c.triangulate())
    out = parts[0] if len(parts) == 1 else pv.merge(parts)
    return out


def arm_meshes_no_logo(orig):
    """Wraps ur_arm.arm_meshes: the same lists, the caps pressed flat (cached per process)."""
    cache: dict = {}

    def arm_meshes(model):
        if model not in cache:
            out = {}
            for link, lst in orig(model).items():
                out[link] = [(flatten(m) if _is_cap(col) else m, col, spec) for m, col, spec in lst]
            cache[model] = out
        return {k: [(m.copy(), c, s) for m, c, s in v] for k, v in cache[model].items()}
    return arm_meshes


def _split_glyphs(mesh):
    """(glyphs, rest): the zero-thickness pieces of a mesh, and everything else. On the gripper's body the maker's
    name and mark are pale zero-thickness glyphs filling glyph-shaped holes in the dark shell, on both faces; the
    pins, screws and plates beside them have depth."""
    import pyvista as pv
    m = mesh.triangulate().clean(tolerance=1e-6)
    conn = m.connectivity()
    flat, solid = [], []
    for r in np.unique(conn.cell_data["RegionId"]):
        c = conn.extract_cells(conn.cell_data["RegionId"] == r).extract_surface(algorithm=None)
        P = np.asarray(c.points, float)
        if len(P) < 3:
            continue
        sv = np.linalg.svd(P - P.mean(0), compute_uv=False) / np.sqrt(len(P))
        c.clear_data()
        (flat if sv[-1] < 0.02 else solid).append(c.triangulate())
    one = lambda lst: None if not lst else (lst[0] if len(lst) == 1 else pv.merge(lst))
    return one(flat), one(solid)


def gripper_meshes_no_logo(orig):
    """Wraps ur_arm.gripper_meshes: the same parts, with the lettering on the gripper's body painted out. The glyphs
    fill holes in the dark shell, so they are kept and given the shell's colour: the faces read as plain black."""
    cache: dict = {}

    def gripper_meshes():
        import pyvista as pv
        if "g" not in cache:
            out = {}
            for part, lst in orig().items():
                if part != "base":
                    out[part] = lst
                    continue
                dark = [k for k, (m, col, spec) in enumerate(lst) if max(col) < 0.4]
                new = list(lst)
                for k, (m, col, spec) in enumerate(lst):
                    if min(col) > 0.8 and dark:
                        glyphs, rest = _split_glyphs(m)
                        if glyphs is not None and rest is not None:
                            new[k] = (rest, col, spec)
                            dm, dcol, dspec = new[dark[0]]
                            new[dark[0]] = (pv.merge([dm.triangulate(), glyphs]), dcol, dspec)
                out[part] = new
            cache["g"] = out
        return {k: [(m.copy(), c, s) for m, c, s in v] for k, v in cache["g"].items()}
    return gripper_meshes
