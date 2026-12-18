"""Records v3's new shots (H1b, L3, L6a) for Unreal (issue 577): ProgramV3 (../program_v3.py) posed for every frame of
the three shots and written out in the record format of PR 488's LPBF pipeline, through v1's Recorder
(../../video-dec18/unreal/record_dec18.py), so v1's cook, check and editor build take it unchanged, as they took v2's.

Run inside v1's scene server (../../video-dec18/animatic.py serve), which builds the lab once:

    python3 animatic.py send '{"cmd":"exec","code":"import sys, importlib; sys.path.insert(0, \"<abs>/video-dec18-v3/unreal\"); import record_v3 as R; importlib.reload(R); print(R.run(A, \"/tmp/v3u/rec\"))"}' 3600

One record, "v3": the three shots back to back, H1b (v3 frames 1134-1517), L3 (2652-2867) and L6a (3276-3491), 816
frames numbered from 0. index.json "shots" gives each shot's record frames and its v3 frame0, and the camera jumps
between them, so cook.py cuts there. Every other shot of v3 is v2's picture (timemap_v3.py): its Unreal frames are
v2's (`v2_<shot>.mp4` from the ORC half), taken through the time map at composite time.

What is added for Unreal, beside the program's own actors (names v3u_*), as record_v2.py did for v2:

* The spray. The program draws it as three glyph meshes re-made every frame (hot, warm and cool by age, as
  ``ProgramV3._rp_at``), which cook.py would make into a mesh per frame. Here each droplet is one small sphere actor
  moved by its group matrix, following the program's own precomputed spray (``Spray``: the same seeded particles, the
  same paths, the same frames): a pool per shot and age band, each droplet holding one slot for as long as it is in
  that band, and a slot waiting at least 3 frames, already at its next droplet's start, before it is reused (so
  neither the transform keys nor motion blur streak a slot from one droplet to the next). H1b's droplets are 3.2 mm
  (seen from 2.5-3.5 m), L3's 1.8 mm, as the program draws them.
* The EDM's sparks (seeded per frame by the program, ``spark_points``): a pool of 30, this frame's sparks in slots 0...
* index.json "lights": per frame, the beat (H1b, L3, L6a), the wire's position and spark count, and the sets'
  positions (the rePOWDER's frame, the plate, the stream's impact, the crucible, the EDM's plate), for make_look_v3.py.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V3 = HERE.parent
V2 = V3.parent / "video-dec18-v2"
V1U = V3.parent / "video-dec18" / "unreal"
for p in (str(V1U), str(V2 / "unreal"), str(V2), str(V3)):
    if p not in sys.path:
        sys.path.insert(0, p)

import record_dec18 as R1  # noqa: E402
import record_v2 as R2  # noqa: E402  (Pool, assign)
import timemap_v3 as TM  # noqa: E402

FPS = 30
SHOTS = ("H1b", "L3", "L6a")
GAP = 3
SPRAY_R = {"H1b": 3.2, "L3": 1.8}
N_SPARKS = 30
HIDE = ("v3rp/spray_hot", "v3rp/spray_warm", "v3rp/spray_cool", "v3edm/sparks")


def record_frames():
    """[(record frame, v3 frame, shot)] for the three shots, back to back."""
    out = []
    for s in SHOTS:
        a, b = TM.SPAN3[s]
        for n3 in range(int(round(a * FPS)), int(round(b * FPS))):
            out.append((len(out), n3, s))
    return out


def load_program(A, rebuild=False):
    import importlib
    import program_v3 as P3
    prev = A.__dict__.get("program")
    if rebuild or not isinstance(prev, P3.ProgramV3):
        importlib.reload(P3)
        A.program = P3.ProgramV3(A, getattr(prev, "alpha0", None))
    return A.program, P3


def band_of(st, age, P3):
    """0 hot, 1 warm, 2 cool: ProgramV3._rp_at's split."""
    return np.where((st == P3.FLYING) & (age < 0.35), 0, np.where((st == P3.FLYING) & (age < 0.9), 1, 2))


def spray_plan(P, P3, shot, n3s):
    """The shot's droplets, by band: their segments [start, end) in the shot's frames, their slots, and per-slot
    per-frame world positions and visibility. -> [(n_slots, pos (n, F, 3), vis (n, F))] for bands 0, 1, 2."""
    S = P.spray[shot]
    F = len(n3s)
    track: dict[int, dict] = {}                           # id -> {frame j: (pos, band)}
    for j, n3 in enumerate(n3s):
        pts, st, age, ids = S.at(n3 / FPS)
        bands = band_of(st, age, P3)
        world = pts + P3.SET_RP[None, :]
        for i, k in enumerate(ids):
            track.setdefault(int(k), {})[j] = (world[i], int(bands[i]))
    out = []
    for b in range(3):
        segs, first_pos = [], {}
        for k, fr in track.items():
            js = sorted(j for j, (_, bb) in fr.items() if bb == b)
            if not js:
                continue
            # a droplet's frames in one band are contiguous (its age only grows and it never flies again once down)
            s0 = js[0]
            prev = s0
            for j in js[1:] + [None]:
                if j is None or j != prev + 1:
                    segs.append((s0, prev + 1, (k, s0)))
                    first_pos[(k, s0)] = fr[s0][0]
                    s0 = j
                prev = j if j is not None else prev
        slot, n = R2.assign(segs, GAP)
        pos = np.zeros((n, F, 3))
        vis = np.zeros((n, F), bool)
        by_slot: dict[int, list] = {}
        for s, e, key in segs:
            by_slot.setdefault(slot[key], []).append((s, e, key))
        for i_slot, ss in by_slot.items():
            ss.sort()
            for q, (s, e, key) in enumerate(ss):
                k = key[0]
                for j in range(s, e):
                    pos[i_slot, j] = track[k][j][0]
                vis[i_slot, s:e] = True
                nxt = ss[q + 1] if q + 1 < len(ss) else None
                if nxt is not None:
                    pos[i_slot, e:nxt[0]] = first_pos[nxt[2]]
                else:
                    pos[i_slot, e:] = track[k][e - 1][0]
            pos[i_slot, :ss[0][0]] = first_pos[ss[0][2]]
        out.append((n, pos, vis))
    return out


def build_pools(A, P, P3, frames):
    sc = A.sc
    plans, pools = {}, {}
    cols = (P3.HOT, P3.WARM, P3.COOL)
    names = ("hot", "warm", "cool")
    for shot in ("H1b", "L3"):
        n3s = [n3 for _, n3, s in frames if s == shot]
        plans[shot] = spray_plan(P, P3, shot, n3s)
        pools[shot] = []
        for b in range(3):
            n = plans[shot][b][0]
            amb = (1.0, 0.8, 0.35)[b]
            pools[shot].append(R2.Pool(sc, f"v3u_{shot.lower()}_spray_{names[b]}", n, SPRAY_R[shot], cols[b], res=8,
                                       specular=0.1 if amb > 0.5 else 0.5, ambient=amb,
                                       diffuse=0.4 if amb > 0.5 else 0.7))
    import program_v2 as P2
    sparks = R2.Pool(sc, "v3u_sparks", N_SPARKS, 0.8, P2.SPARK, res=6, specular=0.0, ambient=1.0, diffuse=0.2)
    info = {shot: dict(slots=[plans[shot][b][0] for b in range(3)],
                       max_live=int(max(len(P.spray[shot].at(n3 / FPS)[0]) for _, n3, s in frames if s == shot)))
            for shot in ("H1b", "L3")}
    return plans, pools, sparks, info


def hints_v3(sc):
    h = R1.hints_for(sc)
    for name in sc.actors:
        if name.startswith("v3u_") and "_spray_hot" in name:
            h[name] = dict(rough=0.4, metal=0.0, emit=1.6)
        elif name.startswith("v3u_") and "_spray_warm" in name:
            h[name] = dict(rough=0.45, metal=0.0, emit=0.7)
        elif name.startswith("v3u_") and "_spray_cool" in name:
            h[name] = dict(rough=0.35, metal=0.85)
        elif name.startswith("v3u_sparks"):
            h[name] = dict(rough=0.5, metal=0.0, emit=3.0)
        elif name in ("v3rp/pool", "v3rp/pool#cut", "v3rp/stream", "v3rp/film"):
            h[name] = dict(rough=0.3, metal=0.0, emit=1.4)
        elif name == "v3rp/cup_powder":
            h[name] = dict(rough=0.6, metal=0.6)
        elif name.startswith("v3rp/") and "glass" in name:
            h[name] = dict(rough=0.06, metal=0.0)
        elif name == "v3edm/wire":
            h[name] = dict(rough=0.3, metal=1.0)
        elif name.startswith(("v3edm/single_tracks", "v3edm/thin_walls", "v3edm/cubes", "v3edm/artifact",
                              "v3edm/e8_bars")):
            h[name] = dict(rough=0.42, metal=0.9)        # as-printed aluminum, as record_v2 hints the plate's parts
        elif name == "v3edm/plate":
            h[name] = dict(rough=0.3, metal=1.0)         # the build plate, as record_v2
        elif name in ("v3_rp/dome", "v3_edm/dome", "v3_rp/floor", "v3_edm/floor"):
            h[name] = dict(rough=0.9, metal=0.0)
    return h


def _pose_frame(A, P, P3, plans, pools, sparks, all_pool, shot, j_shot, t):
    sc = A.sc
    P.at(t)
    for nm in all_pool:
        sc.alpha[nm] = 0.0
    if shot in ("H1b", "L3"):
        for pl, (n, pos, vis) in zip(pools[shot], plans[shot]):
            pl.pose(pos[:, j_shot], vis[:, j_shot])
    cnt = 0
    if shot == "L6a":
        pts = P.spark_points(t)
        cnt = len(pts)
        c = P.edm_c
        pos = np.tile([c[0], c[1] + P.wire_y, c[2]], (N_SPARKS, 1)).astype(float)
        vis = np.zeros(N_SPARKS, bool)
        for i, q in enumerate(pts[:N_SPARKS]):
            pos[i] = q
            vis[i] = True
        sparks.pose(pos, vis)
    for nm in HIDE:
        sc.alpha[nm] = 0.0
    return cnt


def run(A, root, size=(1920, 1080), name="v3", rebuild=False):
    P, P3 = load_program(A, rebuild)
    sc = A.sc
    frames = record_frames()
    plans, pools, sparks, pinfo = build_pools(A, P, P3, frames)
    all_pool = [nm for shot in pools for pl in pools[shot] for nm, _ in pl.slots] + [nm for nm, _ in sparks.slots]
    hints = hints_v3(sc)
    rec = R1.Recorder(sc, name, root, hints)
    beats, wire, nspark = [], [], []
    t_start = time.time()
    j_of = {}
    for j, n3, shot in frames:
        j_shot = j_of.setdefault(shot, 0)
        j_of[shot] += 1
        t = n3 / FPS
        cnt = _pose_frame(A, P, P3, plans, pools, sparks, all_pool, shot, j_shot, t)
        rec.record(1)
        beats.append(shot)
        if shot == "L6a":
            w = sc.world("v3edm_wire")
            wire.append([j, *[round(float(x), 2) for x in w[:3, 3]]])
            nspark.append([j, cnt])
    shots = []
    for s in SHOTS:
        js = [j for j, _, sh in frames if sh == s]
        n3s = [n3 for _, n3, sh in frames if sh == s]
        shots.append([s, js[0], js[-1] + 1, n3s[0]])
    beat_runs = [[i, x] for i, x in enumerate(beats) if i == 0 or x != beats[i - 1]]
    M = P.M
    extra = dict(frame0=None, v3_frame0={s: f0 for s, _, _, f0 in shots}, shots=[s[:3] for s in shots],
                 beats=beat_runs,
                 lights=dict(edm_wire=wire, sparks=nspark,
                             set_rp=[float(x) for x in P3.SET_RP], set_edm=[float(x) for x in P3.SET_EDM],
                             edm_c=[float(x) for x in P.edm_c],
                             impact=[float(x) for x in P3.SET_RP + np.asarray(M.IMPACT, float)],
                             plate_c=[float(x) for x in P3.SET_RP + np.asarray(P3.PLATE_C_MODEL, float)],
                             crucible=[float(x) for x in P3.SET_RP + np.array([0.0, 0.0, float(M.Z_CR)])],
                             nozzle=[float(x) for x in P3.SET_RP + np.array([0.0, 0.0, float(M.NOZZLE_EXIT_Z)])],
                             cup=[float(x) for x in P3.SET_RP + np.array([float(P.cup_c[0]), 0.0, float(P.cup_floor)])]),
                 pools=pinfo, hints=len(hints), program="vertical-lab/video-dec18-v3/program_v3.py",
                 recorder="vertical-lab/video-dec18-v3/unreal/record_v3.py",
                 timemap="vertical-lab/video-dec18-v3/timemap_v3.py")
    info = rec.save(size, extra)
    info.update(seconds=round(time.time() - t_start, 1), shots=shots, pools=pinfo)
    return info


def preview(A, times, out_dir):
    """PyVista stills of the record's own posing at v3 times (the program plus the droplet and spark actors, the
    glyphs hidden), to check them before a render. -> the PNG paths."""
    from PIL import Image
    P, P3 = load_program(A)
    sc = A.sc
    frames = record_frames()
    plans, pools, sparks, _ = build_pools(A, P, P3, frames)
    all_pool = [nm for shot in pools for pl in pools[shot] for nm, _ in pl.slots] + [nm for nm, _ in sparks.slots]
    out = []
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    for t in times:
        n3 = int(round(t * FPS))
        hit = [(j, s) for j, m, s in frames if m == n3]
        if not hit:
            continue
        j, shot = hit[0]
        j_shot = j - min(jj for jj, _, s in frames if s == shot)
        _pose_frame(A, P, P3, plans, pools, sparks, all_pool, shot, j_shot, t)
        sc.apply()
        p = Path(out_dir) / f"preview_{n3:05d}.png"
        Image.fromarray(A.render()).save(p)
        out.append(str(p))
    return out
