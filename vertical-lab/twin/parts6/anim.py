"""One campaign moving through the stations: a short video, one frame per simulated day.

    python -m twin.parts6.anim P6-horn pkgfn 3 [out.mp4]

Re-runs the campaign (the same seed gives the same run), then draws each day: the vertical lab's floor (PR 318) with
every station that is busy that day lit in its node's stage color (hatched: DAL's or BYU's own equipment before the
in-house station is online; the floor is grayed until the facility is ready), the outside services below, the network's
nodes lit as their stations work, the gates as they are reached, and the best coupon margin so far. With thread 3's
test matrix in ``out/parts6/sources/`` the run carries its qualification program, and the rows in progress are named
under the outside services. Frames go straight into the MP4 through ffmpeg (imageio-ffmpeg); nothing is written per
frame; a long campaign advances more than one day a frame so the video stays near 30 s.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from twin.parts6 import dagfig as D  # noqa: E402
from twin.parts6 import engine as E  # noqa: E402
from twin.parts6 import network as N  # noqa: E402
from twin.parts6 import policies as P  # noqa: E402
from twin.parts6 import sources as SRC  # noqa: E402
from twin.parts6 import stations as S  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "out" / "parts6"
H = 24.0
SPOT = {"atomizer": "repowder", "doser": "vlm", "sieve": "sieve_cell", "psd": "vlm", "ft1": "vlm2",
        "edm": "wire_edm", "density": "vlm2", "prep": "vlm", "furnace": "vlm", "hardness": "vlm2",
        "shop": "machining", "tensile": "vlm2", "tensile_hot": "instron_floor"}
OUTSIDE = ["hpc", "nsl", "hip", "fatigue", "cryo", "lfa", "ct", "accept_rig", "qual_ext", "utah_midi", "lpbf_3dpt",
           "tensile_ext"]
OUT_LABEL = {"hpc": "BYU HPC", "nsl": "oxygen (NSL)", "hip": "HIP", "fatigue": "fatigue lab", "cryo": "77 K tensile",
             "lfa": "laser flash", "ct": "CT", "accept_rig": "acceptance rig", "qual_ext": "qualification",
             "utah_midi": "Utah MIDI", "lpbf_3dpt": "3D Powder Tech", "tensile_ext": "outside tensile"}
STAGE_OF_ROLE = {"hpc": "composition", "doser": "powder", "atomizer": "powder", "sieve": "powder", "psd": "powder",
                 "nsl": "powder", "ft1": "print", "edm": "print", "density": "print", "prep": "print",
                 "utah_midi": "print", "lpbf_3dpt": "print", "furnace": "heat", "hip": "heat", "hardness": "heat",
                 "shop": "properties", "tensile": "properties", "tensile_ext": "properties",
                 "tensile_hot": "properties", "fatigue": "properties", "cryo": "properties", "lfa": "properties",
                 "ct": "part", "accept_rig": "part", "qual_ext": "part"}
GATE_SHORT = {"D1": "print window", "D2": "coupon screen", "D3": "first article", "G1": "feedstock",
              "G2": "process locked", "G3": "design values", "G4": "part qualified", "G5": "approved",
              "G1_old": "print window"}
NODE_OF = {"atomize": "atomize", "powder QC": "sieve", "oxygen": "sieve", "coupons": "print", "fatigue": "fatigue",
           "cryo": "cryo", "thermal": "thermal", "first article": "accept", "qualification": "qual"}


def node_of(what, role, part_nodes):
    if what == "bars":
        if role in ("ft1", "edm", "density", "prep"):
            return "print"
        if role in ("furnace", "hip", "hardness"):
            return "heat"
        return "tensile"
    k = NODE_OF.get(what)
    return k if k in part_nodes else None


def render(part_id, arm, seed, path, days=None, fps=24, max_frames=720):
    import imageio.v2 as imageio
    SRC.apply()
    part = N.PARTS[part_id]
    r = E.Run(part_id, arm, seed, 1826 if days is None else days)
    rep = r.run(P.ARMS[arm](r, seed))
    g = rep["gates_d"]
    gk_all = rep["gate_keys"]
    glab = rep["gate_labels"]
    fin = gk_all[-1]
    end = (g[fin] + 25) if g[fin] else min(r.days, 900)
    end = int(min(end, r.days))
    step = max(1, math.ceil(end / max_frames))
    qname = {x["id"]: x["test"] for x in (part.extra or {}).get("qual_rows", [])}
    room = rep["room_d"]
    nodes = N.build(part)
    keys = [n.key for n in nodes]
    log = [(s / H, e / H, st, what) for (s, e, st, what, aid) in r.log if st not in ("robot", "operator")]
    log.sort()
    starts = np.array([x[0] for x in log])
    ends = np.array([x[1] for x in log])
    best = rep["best"]
    fig = plt.figure(figsize=(16, 9), dpi=80)
    writer = imageio.get_writer(str(path), fps=fps, codec="libx264", quality=7, macro_block_size=8,
                                ffmpeg_log_level="error")
    pos, _ = D.layout(nodes)
    days_drawn = list(range(0, end + 1, step))
    if days_drawn[-1] != end:
        days_drawn.append(end)
    for day in days_drawn:
        fig.clf()
        axF = fig.add_axes((0.01, 0.20, 0.56, 0.72))
        axN = fig.add_axes((0.58, 0.40, 0.41, 0.52))
        axT = fig.add_axes((0.06, 0.05, 0.9, 0.12))
        t0, t1 = day, day + step
        act = [log[i] for i in np.nonzero((starts < t1) & (ends > t0))[0]]
        busy_floor, busy_out, busy_nodes = {}, {}, set()
        q_rows = []
        for s_, e_, st, what in act:
            if st.startswith("q:"):                                # a row of thread 3's qualification program
                busy_out["qual_ext"] = D.COLOR["part"]
                busy_nodes.add("qual")
                q_rows.append((what, st[2:]))
                continue
            role = st.split("@")[0]
            nd = node_of(what, role, keys)
            if nd:
                busy_nodes.add(nd)
            stage = STAGE_OF_ROLE.get(role, "part")
            if role in SPOT:
                busy_floor[SPOT[role]] = (D.COLOR[stage], st.endswith("@vcl") or role in ("atomizer", "ft1"))
            elif role in OUTSIDE:
                busy_out[role] = D.COLOR[stage]
        ready = room is not None and day >= room
        S.draw_floor(axF, highlight={k: "#eceff1" for k in S.FLOOR}, alpha_other=1.0)
        for k, (c, own) in busy_floor.items():
            a, b, c0, d0 = S.FLOOR[k]
            axF.add_patch(Rectangle((a, c0), b - a, d0 - c0, fc=c, ec="#263238", lw=1.6, alpha=0.85,
                                    hatch=None if own else "////", zorder=4))
            axF.text((a + b) / 2, (c0 + d0) / 2, S.LABEL.get(k, k), ha="center", va="center", fontsize=6.8,
                     color="white", fontweight="bold", zorder=7,
                     bbox=dict(boxstyle="round,pad=0.15", fc="#263238", ec="none", alpha=0.55))
        if not ready:
            axF.add_patch(Rectangle((S.ROOM[0], S.ROOM[2]), S.ROOM[1] - S.ROOM[0], S.ROOM[3] - S.ROOM[2],
                                    fc="#b0bec5", alpha=0.35, ec="none", zorder=3))
            msg = (f"facility being fitted out (ready day {room:.0f}); work runs on DAL's and BYU's own equipment "
                   "(hatched)") if room else "conventional lab: DAL's and BYU's equipment, people on day shifts"
            axF.text(0, 2700, msg, ha="center", fontsize=9, color="#37474f", zorder=6)
        # outside services row
        x0 = S.ROOM[0] + 200
        w = (S.ROOM[1] - S.ROOM[0] - 400) / len(OUTSIDE)
        for i, k in enumerate(OUTSIDE):
            c = busy_out.get(k)
            axF.add_patch(FancyBboxPatch((x0 + i * w + 60, S.ROOM[2] - 3800), w - 120, 2600,
                                         boxstyle="round,pad=30,rounding_size=200", fc=c or "#f5f5f5",
                                         ec="#90a4ae", lw=0.8, alpha=0.9 if c else 1.0))
            axF.text(x0 + i * w + w / 2, S.ROOM[2] - 2500, OUT_LABEL[k], ha="center", va="center", fontsize=6.3,
                     color="white" if c else "#78909c", rotation=0, wrap=True)
        axF.text(S.ROOM[0] + 100, S.ROOM[2] - 900, "outside services", fontsize=7.5, color="#546e7a",
                 style="italic")
        if q_rows:
            q_rows = sorted(set(q_rows))
            def _nm(rid):
                t = qname.get(rid, "")
                return (t.split("(")[0].strip() or t)[:28]
            txt = "; ".join(f"{w.split()[1]} {_nm(w.split()[1])}" for w, where in q_rows[:3])
            more = f" (+{len(q_rows) - 3} more)" if len(q_rows) > 3 else ""
            axF.text(S.ROOM[0] + 100, S.ROOM[2] - 4700, "thread 3 rows in progress: " + txt + more, fontsize=7.2,
                     color="#00897b", fontweight="bold")
        axF.set_ylim(S.ROOM[2] - 5200, S.ROOM[3] + 500)
        # network nodes
        axN.set_xlim(0, 15.4)
        axN.set_ylim(-1.35, 7.6)
        axN.axis("off")
        for i, n in enumerate(nodes):
            x, y = pos[n.key]
            on = n.key in busy_nodes
            axN.add_patch(FancyBboxPatch((x - 0.85, y - 0.5), 1.7, 1.0, boxstyle="round,pad=0.02,rounding_size=0.1",
                                         fc=D.COLOR[n.stage] if on else D.FILL[n.stage], ec=D.COLOR[n.stage],
                                         lw=2.2 if on else 1.0))
            axN.text(x, y, f"{i}\n{n.title.replace('G1-G5 (thread 3)', 'G1-G5')}", ha="center",
                     va="center", fontsize=6.8,
                     color="white" if on else D.COLOR[n.stage], fontweight="bold")
        for n in nodes:
            for p_ in n.parents:
                (xa, ya), (xb, yb) = pos[p_], pos[n.key]
                axN.annotate("", xy=(xb - 0.85, yb), xytext=(xa + 0.85, ya),
                             arrowprops=dict(arrowstyle="-|>", color="#9e9e9e", lw=0.7))
        rows_of = [[k for k in gk_all if k.startswith("D")], [k for k in gk_all if k.startswith("G")]]
        for yb, row in zip((-0.3, -1.0), rows_of):
            gx = 0.2
            wbox = 15.2 / max(1, len(row))
            for gk in row:
                reached = g[gk] is not None and g[gk] <= day
                lab_ = GATE_SHORT.get(gk, glab[gk]) if "D1" in gk_all else glab[gk]
                axN.text(gx, yb, f"{gk} {lab_}\n{('day %.0f' % g[gk]) if reached else '...'}",
                         fontsize=7.2, fontweight="bold", color="white" if reached else "#90a4ae", va="center",
                         bbox=dict(boxstyle="round,pad=0.3", fc="#37474f" if reached else "#eceff1", ec="none"))
                gx += wbox
        axN.set_title(f"{part.id} ({part.material.split(' (')[0]}), {P.ARM_LABEL[arm]}, seed {seed}",
                      fontsize=11, fontweight="bold")
        # timeline and best margin
        bd = [b for b in best if b[0] <= day]
        axT.set_xlim(0, end)
        axT.set_ylim(-0.6, 0.3)
        if bd:
            xs = [b[0] for b in bd] + [day]
            ys = [b[1] for b in bd] + [bd[-1][1]]
            axT.step(xs, ys, where="post", color="#d81b60", lw=1.6)
        axT.axhline(0, color="#37474f", lw=0.6, ls="--")
        axT.axvline(day, color="#263238", lw=1.0)
        if room:
            axT.axvspan(0, room, color="#b0bec5", alpha=0.25, lw=0)
        for gk in gk_all:
            if g[gk] is not None and g[gk] <= day:
                axT.axvline(g[gk], color="#37474f", lw=0.8, ls=":")
                axT.text(g[gk], 0.22, gk, fontsize=7, ha="center")
        axT.set_ylabel("best margin", fontsize=8)
        axT.tick_params(labelsize=7)
        axT.set_xlabel("day", fontsize=8)
        fig.text(0.01, 0.955, f"day {day}", fontsize=16, fontweight="bold", color="#263238")
        fig.text(0.12, 0.958, "Simulated: one campaign on the twin's round 6 facility, stations lit while busy "
                 "(hatched: DAL's or BYU's own equipment)", fontsize=9.5, color="#455a64")
        fig.canvas.draw()
        img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
        writer.append_data(img)
        if day == days_drawn[-1]:
            for _ in range(fps * 3):
                writer.append_data(img)
    writer.close()
    plt.close(fig)
    return rep, end


def main(argv=None):
    argv = argv or sys.argv[1:]
    part, arm, seed = argv[0], argv[1], int(argv[2])
    path = Path(argv[3]) if len(argv) > 3 else Path("/tmp") / f"parts6_{part}_{arm}_s{seed}.mp4"
    rep, end = render(part, arm, seed, path)
    print("wrote", path, "days", end, "gates", rep["gates_d"])


if __name__ == "__main__":
    main()
