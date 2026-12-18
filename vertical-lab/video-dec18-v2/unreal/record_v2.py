"""Records v2's lab and close-up shots for Unreal (issue 577): ProgramV2 (../program_v2.py) posed for every frame from
L1 to C2 and written out in the record format of PR 488's LPBF pipeline, through v1's Recorder
(../../video-dec18/unreal/record_dec18.py), so v1's cook, check and editor build take it unchanged.

Run inside v1's scene server (../../video-dec18/animatic.py serve), which builds the lab once:

    python3 animatic.py send '{"cmd":"exec","code":"import sys, importlib; sys.path.insert(0, \"<abs>/video-dec18-v2/unreal\"); import record_v2 as R; importlib.reload(R); print(R.run(A, \"/tmp/v2u/rec\"))"}' 3600

One record, "v2", from frame 2265 (75.5 s, L1's start) to frame 5115 (170.5 s, the end), numbered from its own frame 0
(global frame = 2265 + local frame). L6c (115.3-120.5 s, the real SEM image) is 2D: it is recorded with the rest but
not rendered.

What is added for Unreal, beside the program's own actors (names v2u_*)
* The program draws its particle effects as one glyph mesh re-made every frame (the atomizer's drips and its spray in
  three ages, the EDM's sparks). cook.py would make every frame's glyph a mesh of its own, about 600 meshes and
  millions of triangles for L3's spray alone. Here each particle is one small sphere actor instead, moved by its group
  matrix: the spray's 1,400 seeded particles on their own ballistic paths, in three pools (hot, warm, cool) by age,
  each particle holding one slot for as long as it is in that age, and a slot waiting at least 3 frames, already at
  its next particle's start, before it is reused (so neither the transform keys nor motion blur streak a slot from
  one particle to the next). The drips hold a slot each (drip k in slot k mod 3). Sparks are re-drawn every frame
  by the program (seeded per frame), so their slots simply take this frame's sparks. The program's own glyph actors
  are hidden on every frame (and the spray is emptied), so cook.py skips them.
* The laser's track on the build plate (L5): 24 points along the spot's own path over the last 1/15 s (the program's
  zig-zag, sampled between frames), hot white-orange at the spot cooling to dull red, so the scan reads as a glowing
  track rather than a lone dot.
* index.json "lights": per frame, the day and night factor the program puts on the light kit (light_k, light_tint),
  the beat (L1 ... C2), and the laser spot's and the EDM wire's positions, for make_look_v2.py's keyed lights.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
V1U = V2.parent / "video-dec18" / "unreal"
for p in (str(V1U), str(V2)):
    if p not in sys.path:
        sys.path.insert(0, p)

import record_dec18 as R1  # noqa: E402

FPS = 30
F0, F1 = 2265, 5115                    # 75.5 s .. 170.5 s
GAP = 3                                # frames a slot waits between two particles


def load_program(A):
    import importlib
    import program_v2 as P2
    importlib.reload(P2)
    prev = A.__dict__.get("program")
    A.program = P2.ProgramV2(A, getattr(prev, "alpha0", None))
    return A.program, P2


def _sphere(r, res):
    import pyvista as pv
    return pv.Sphere(radius=r, theta_resolution=res, phi_resolution=max(4, res - 2)).triangulate()


class Pool:
    """n sphere actors, one group each, standing in for one particle effect."""

    def __init__(self, sc, name, n, r, color, res=8, **kw):
        self.sc, self.slots = sc, []
        mesh = _sphere(r, res)
        for i in range(n):
            nm, g = f"{name}/{i:03d}", f"{name}_{i:03d}"
            if nm not in sc.actors:
                sc.add(nm, mesh, color, g, **kw)
            sc.alpha[nm] = 0.0
            self.slots.append((nm, g))

    def pose(self, pos, vis):
        """pos (n, 3), vis (n,) for this frame."""
        from scene import T
        for (nm, g), p, v in zip(self.slots, pos, vis):
            self.sc.gmat[g] = T(tuple(float(x) for x in p))
            self.sc.alpha[nm] = 1.0 if v else 0.0


def assign(segments, gap=GAP):
    """segments: [(start, end, id)] in frames, [start, end). Each to the first slot free for `gap` frames.
    -> {id: slot}, n_slots."""
    free_at: list[int] = []
    out = {}
    for s, e, k in sorted(segments):
        for i, fa in enumerate(free_at):
            if fa + gap <= s:
                free_at[i] = e
                out[k] = i
                break
        else:
            out[k] = len(free_at)
            free_at.append(e)
    return out, len(free_at)


def spray_tracks(P, P2, frames):
    """Each spray particle's position on every frame of L3 and its age band. -> pos (n, F, 3), band (n, F) with
    -1 where it is not in flight."""
    tau = np.asarray([n / FPS - 86.5 for n in frames])
    t0, p0, v0, g = P._u_spray_t0, P._u_spray_p0, P._u_spray_v0, P.g_slow
    a = tau[None, :] - t0[:, None]                                       # (n, F)
    pos = p0[:, None, :] + v0[:, None, :] * a[..., None]
    pos[..., 2] -= 0.5 * g * a * a
    rr = np.hypot(pos[..., 0] - P.atom_axis[0], pos[..., 1] - P.atom_axis[1] + 90.0)
    ok = (a >= 0) & (pos[..., 2] > 8.0) & (rr < 250.0) & (pos[..., 1] > P2.SET_AT["atom"][1] - 40.0)
    # in flight: from launch to the first frame it fails (the program tests every frame; each test, once failed, stays
    # failed, so this is the same set)
    alive = np.zeros_like(ok)
    for i in range(ok.shape[0]):
        idx = np.flatnonzero(ok[i])
        if len(idx):
            j0 = idx[0]
            bad = np.flatnonzero(~ok[i, j0:])
            j1 = j0 + (bad[0] if len(bad) else ok.shape[1] - j0)
            alive[i, j0:j1] = True
    band = np.where(a < 0.22, 0, np.where(a < 0.55, 1, 2))
    band = np.where(alive, band, -1)
    return pos, band


def build_pools(A, P, P2, frames_l3):
    sc = A.sc
    # the spray: the program's particles, kept here; the program's own spray emptied (its glyphs stay hidden)
    if not hasattr(P, "_u_spray_t0"):
        P._u_spray_t0, P._u_spray_p0, P._u_spray_v0 = P.spray_t0.copy(), P.spray_p0.copy(), P.spray_v0.copy()
        P.spray_t0, P.spray_p0, P.spray_v0 = np.zeros(0), np.zeros((0, 3)), np.zeros((0, 3))
    pos, band = spray_tracks(P, P2, frames_l3)
    # each particle's segment in each band, then slots per band
    plans = []
    for b in range(3):
        segs = []
        for i in range(band.shape[0]):
            idx = np.flatnonzero(band[i] == b)
            if len(idx):
                segs.append((int(idx[0]), int(idx[-1]) + 1, i))
        slot, n = assign(segs)
        plans.append((segs, slot, n))
    cols = [P2.HOT, P2.WARM, P2.COOL]
    names = ["hot", "warm", "cool"]
    pools = []
    for b in range(3):
        segs, slot, n = plans[b]
        amb = (1.0, 0.8, 0.25)[b]
        pools.append(Pool(sc, f"v2u_spray_{names[b]}", n, 2.4, cols[b], res=8, specular=0.1 if amb > 0.5 else 0.5,
                          ambient=amb, diffuse=0.4 if amb > 0.5 else 0.8))
    # per-slot per-frame positions and visibility: occupied frames follow the particle; free frames wait at the next
    # occupant's first position (or the last one's last position)
    F = len(frames_l3)
    tracks = []
    for b in range(3):
        segs, slot, n = plans[b]
        sp = np.zeros((n, F, 3))
        sv = np.zeros((n, F), bool)
        by_slot: dict[int, list] = {}
        for s, e, i in segs:
            by_slot.setdefault(slot[i], []).append((s, e, i))
        for k, ss in by_slot.items():
            ss.sort()
            for j, (s, e, i) in enumerate(ss):
                sp[k, s:e] = pos[i, s:e]
                sv[k, s:e] = True
                nxt = ss[j + 1] if j + 1 < len(ss) else None
                if nxt is not None:
                    sp[k, e:nxt[0]] = pos[nxt[2], nxt[0]]
                else:
                    sp[k, e:] = pos[i, e - 1]
            sp[k, :ss[0][0]] = pos[ss[0][2], ss[0][0]]
        tracks.append((sp, sv))
    drips = Pool(sc, "v2u_drips", 3, 4.5, P2.HOT, res=12, specular=0.1, ambient=1.0, diffuse=0.4)
    sparks = Pool(sc, "v2u_sparks", 60, 0.9, P2.SPARK, res=6, specular=0.0, ambient=1.0, diffuse=0.2)
    info = dict(spray_slots=[plans[b][2] for b in range(3)], spray_particles=int(band.shape[0]),
                spray_max_live=int((band >= 0).sum(0).max()))
    return pools, tracks, drips, sparks, info


def drips_at(P, t):
    """The program's drips (_atom_at), each in slot k mod 3, with its position; hidden slots wait at the nozzle."""
    tau = t - 86.5
    ax, ay = P.atom_axis[0], P.atom_axis[1]
    z_top, z_bot = P.z_nozzle, P.z_plate + 4.0
    fall = math.sqrt(2 * (z_top - z_bot) / P.g_slow)
    pos = np.tile([ax, ay, z_top], (3, 1)).astype(float)
    vis = np.zeros(3, bool)
    k0 = math.floor((tau - fall) / 0.33)
    for k in range(k0, k0 + 6):
        a = tau - k * 0.33
        if 0 <= a <= fall:
            pos[k % 3] = (ax, ay, z_top - 0.5 * P.g_slow * a * a)
            vis[k % 3] = True
    return pos, vis


def sparks_at(P, t, n):
    """The program's sparks (_edm_at, seeded per frame), in slots 0.. on this frame."""
    from program_v2 import smooth  # noqa: F401
    c = P.edm_c
    wx = P.wire_x(t)
    rng = np.random.default_rng(int(t * FPS) + 7)
    pts = []
    for g, x0, x1, y0, y1 in P.edm_parts:
        if wx > x1:
            continue
        if wx >= x0:
            zs = rng.uniform(y0, y1, 6)
            pts += [(c[0] + wx + rng.normal(0, 1.2), c[1] + P.wire_y + rng.normal(0, 1.0), c[2] + z) for z in zs]
    pos = np.tile([c[0] + wx, c[1] + P.wire_y, c[2]], (n, 1)).astype(float)
    vis = np.zeros(n, bool)
    for i, p in enumerate(pts[:n]):
        pos[i] = p
        vis[i] = True
    return pos, vis, len(pts)


TRAIL_N, TRAIL_DT = 24, 1.0 / 360.0       # the laser's track: 24 points along the last 1/15 s of its path


def spot_path(P, tau):
    """The laser spot's position at tau (s after 98.5 s), as program_v2's _plate_at draws it, or None once the build
    is done. Called at times between frames, so the track behind the spot follows its zig-zag."""
    from program_v2 import smooth
    if tau < 0 or tau >= 5.0:
        return None
    zb = 22.0 * smooth(min(1.0, tau / 5.0))
    zb = math.floor(zb / 0.25) * 0.25
    todo = [k for k, _ in P.part_groups if P.part_h[k] > zb + 1e-6] or [k for k, _ in P.part_groups]
    per = 0.12
    k = todo[int(tau / per) % len(todo)]
    x0, x1, y0, y1 = P.plate_fp[k]
    v = (tau % per) / per
    rows = 6
    r = min(rows - 1, int(v * rows))
    w = (v * rows) % 1.0
    xx = x0 + (x1 - x0) * (w if r % 2 == 0 else 1 - w)
    yy = y0 + (y1 - y0) * (r + 0.5) / rows
    zz = min(zb, P.part_h[k])
    return P.plate_top + np.array([xx, yy, zz + 0.15])


def trail_colour(j):
    u = j / (TRAIL_N - 1)
    hot, warm, dull = np.array([1.0, 0.62, 0.20]), np.array([0.92, 0.32, 0.08]), np.array([0.45, 0.10, 0.04])
    c = hot + (warm - hot) * min(1.0, 2 * u) if u < 0.5 else warm + (dull - warm) * (2 * u - 1)
    return tuple(float(x) for x in c)


def hints_v2(sc):
    h = R1.hints_for(sc)
    for name in sc.actors:
        if name.startswith("v2u_spray_hot") or name.startswith("v2u_drips"):
            h[name] = dict(rough=0.4, metal=0.0, emit=1.6)
        elif name.startswith("v2u_spray_warm"):
            h[name] = dict(rough=0.45, metal=0.0, emit=0.7)
        elif name.startswith("v2u_spray_cool"):
            h[name] = dict(rough=0.35, metal=0.85)
        elif name.startswith("v2u_trail"):
            j = int(name.split("_")[1][5:7])
            h[name] = dict(rough=0.5, metal=0.0, emit=round(2.4 * (1 - j / TRAIL_N) ** 1.4 + 0.15, 3))
        elif name.startswith("v2u_sparks"):
            h[name] = dict(rough=0.5, metal=0.0, emit=3.0)
        elif name in ("v2_atom/melt", "v2_atom/film"):
            h[name] = dict(rough=0.3, metal=0.0, emit=1.4)
        elif name in ("v2_plate/spot",):
            h[name] = dict(rough=0.5, metal=0.0, emit=6.0)
        elif name in ("v2_plate/pool",):
            h[name] = dict(rough=0.4, metal=0.0, emit=2.0)
        elif name in ("v2_plate/beam",):
            h[name] = dict(rough=0.5, metal=0.0, emit=1.2)
        elif name in ("v2_plate/spatter",):
            h[name] = dict(rough=0.5, metal=0.0, emit=2.0)
        elif name.startswith(("v2_plate/single_tracks", "v2_plate/thin_walls", "v2_plate/cubes", "v2_plate/artifact",
                              "v2_plate/e8_bars", "v2_edm/", "v2_pull/slice", "v2_pull/bar")) and name not in h:
            if not name.startswith(("v2_edm/sparks", "v2_edm/wire", "v2_edm/guides", "v2_edm/table",
                                    "v2_edm/clamp", "v2_edm/dome", "v2_edm/floor")):
                h[name] = dict(rough=0.42, metal=0.9)       # as-printed aluminum
        elif name in ("v2_edm/wire",):
            h[name] = dict(rough=0.3, metal=1.0)
        elif name.endswith(("/plate",)) and name.startswith(("v2_plate", "v2_edm", "v2_atom")):
            h[name] = dict(rough=0.3, metal=1.0)
        elif name.startswith(("v2_atom/shell", "v2_atom/sonotrode", "v2_pull/columns")):
            h[name] = dict(rough=0.3, metal=1.0)
        elif name.startswith(("v2_atom/dome", "v2_plate/dome", "v2_edm/dome", "v2_pull/dome")):
            h[name] = dict(rough=0.9, metal=0.0)
    return h


def run(A, root, f0=F0, f1=F1, size=(1920, 1080), name="v2"):
    P, P2 = load_program(A)
    sc = A.sc
    l3 = [n for n in range(int(round(86.5 * FPS)), int(round(93.5 * FPS)))]
    pools, tracks, drips, sparks, pinfo = build_pools(A, P, P2, l3)
    trail = [Pool(sc, f"v2u_trail{j:02d}", 1, 1.1 - 0.025 * j, trail_colour(j), res=8, specular=0.0, ambient=1.0,
                  diffuse=0.3) for j in range(TRAIL_N)]
    hide = ["v2_atom/drips", "v2_atom/spray_hot", "v2_atom/spray_warm", "v2_atom/spray_cool", "v2_edm/sparks"]
    all_pool = [nm for pl in pools + [drips, sparks] + trail for nm, _ in pl.slots]
    hints = hints_v2(sc)
    rec = R1.Recorder(sc, name, root, hints)
    lk, tint, beats, spot, wire, nspark = [], [], [], [], [], []
    t_start = time.time()
    for n in range(f0, f1):
        t = n / FPS
        shot = P.at(t)
        b = P2.beat(shot, t)
        for nm in all_pool:
            sc.alpha[nm] = 0.0
        if b == "L3":
            j = n - l3[0]
            for pl, (sp, sv) in zip(pools, tracks):
                pl.pose(sp[:, j], sv[:, j])
            dp, dv = drips_at(P, t)
            drips.pose(dp, dv)
        if b == "L5":
            tau = t - 98.5
            for j, pl in enumerate(trail):
                q = spot_path(P, tau - (j + 1) * TRAIL_DT)
                if q is not None and tau - (j + 1) * TRAIL_DT >= 0:
                    pl.pose([q], [True])
                else:
                    q0 = spot_path(P, max(0.0, tau)) if tau < 5.0 else None
                    pl.pose([q0 if q0 is not None else P.plate_top], [False])
        if b == "L6a":
            sp_, sv_, cnt = sparks_at(P, t, len(sparks.slots))
            sparks.pose(sp_, sv_)
            nspark.append([n - f0, cnt])
        for nm in hide:
            sc.alpha[nm] = 0.0
        rec.record(1)
        lk.append(round(float(P.light_k), 5))
        tint.append(round(float(P.light_tint), 5))
        beats.append(b)
        if b == "L5" and sc.alpha.get("v2_plate/spot", 0) > 0:
            w = sc.world("v2_plate_spot")
            spot.append([n - f0, *[round(float(x), 2) for x in w[:3, 3]]])
        if b == "L6a":
            w = sc.world("v2_edm_wire")
            wire.append([n - f0, *[round(float(x), 2) for x in w[:3, 3]]])
    shots = [[s["id"], int(s["frames"][0]) - f0, int(s["frames"][1]) - f0] for s in P2.SHOTS["shots"]
             if s["frames"][1] > f0]

    def steps(v):
        return [[i, x] for i, x in enumerate(v) if i == 0 or x != v[i - 1]]
    beat_runs = [[i, x] for i, x in enumerate(beats) if i == 0 or x != beats[i - 1]]
    extra = dict(frame0=f0, shots=shots, beats=beat_runs,
                 lights=dict(light_k=steps(lk), light_tint=steps(tint), laser_spot=spot, edm_wire=wire,
                             sparks=nspark, sets={k: [float(x) for x in v] for k, v in P2.SET_AT.items()},
                             atom_axis=[float(x) for x in P.atom_axis], z_plate=float(P.z_plate),
                             plate_top=[float(x) for x in P.plate_top], pull_c=[float(x) for x in P.pull_c],
                             edm_c=[float(x) for x in P.edm_c]),
                 pools=pinfo, hints=len(hints), program="vertical-lab/video-dec18-v2/program_v2.py",
                 recorder="vertical-lab/video-dec18-v2/unreal/record_v2.py")
    info = rec.save(size, extra)
    info.update(seconds=round(time.time() - t_start, 1), frame0=f0, frame1=f1, pools=pinfo)
    return info


def preview(A, times, out_dir):
    """PyVista stills of the record's own posing at times t (the program plus the particle actors and the laser's
    track), to check them before a render. -> the PNG paths."""
    from PIL import Image
    P, P2 = load_program(A)
    sc = A.sc
    l3 = [n for n in range(int(round(86.5 * FPS)), int(round(93.5 * FPS)))]
    pools, tracks, drips, sparks, _ = build_pools(A, P, P2, l3)
    trail = [Pool(sc, f"v2u_trail{j:02d}", 1, 1.1 - 0.025 * j, trail_colour(j), res=8, specular=0.0, ambient=1.0,
                  diffuse=0.3) for j in range(TRAIL_N)]
    out = []
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    for t in times:
        n = int(round(t * FPS))
        shot = P.at(t)
        b = P2.beat(shot, t)
        for pl in pools + [drips, sparks] + trail:
            for nm, _ in pl.slots:
                sc.alpha[nm] = 0.0
        if b == "L3":
            j = n - l3[0]
            for pl, (sp, sv) in zip(pools, tracks):
                pl.pose(sp[:, j], sv[:, j])
            drips.pose(*drips_at(P, t))
        if b == "L5":
            for j, pl in enumerate(trail):
                q = spot_path(P, t - 98.5 - (j + 1) * TRAIL_DT)
                pl.pose([q if q is not None else P.plate_top], [q is not None])
        if b == "L6a":
            sp_, sv_, _ = sparks_at(P, t, len(sparks.slots))
            sparks.pose(sp_, sv_)
        for nm in ["v2_atom/drips", "v2_atom/spray_hot", "v2_atom/spray_warm", "v2_atom/spray_cool", "v2_edm/sparks"]:
            sc.alpha[nm] = 0.0
        sc.apply()
        p = Path(out_dir) / f"preview_{n:05d}.png"
        Image.fromarray(A.render()).save(p)
        out.append(str(p))
    return out
