"""PR 606 stage 0 (plan606.md section 4): the "half right" screen, made, since the pilot's node is not one.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/arms/screen_s0.py N=5000 seeds=0-7 arrays=/tmp/screen_s0_arrays.npz
    python out/twin6/checks/pilot606/stage0/arms/half_s0.py /tmp/screen_s0_arrays.npz      # -> half_s0.json, half_s0.md

``screen_s0.py`` found that the pilot's node passes most of each seed's truly top-decile designs (aluminum 80 %,
copper 95 %; the truth's own values 100 % and 99 %), so it is close to right, not half right. ``half`` is made here
as a systematic error of the size that fails about half of them: the truth's own crack-gate quantities times one
factor per alloy (``arms_s0.HALF``: aluminum's effective Kou index; copper's freezing range and beta at 900 degC), a
node that overstates cracking by a constant factor and so fails the truly best designs nearest the gate first; the
liquidus stays the pilot's (as under ``wrong``, so copper's cap is the pilot's). The factor is the one, on a grid of
0.01, whose mean share over seeds 0-7 of the truly top-decile designs passed is closest to one half; the table gives
each seed's share at that factor, from the same samples as ``screen_s0.md`` (``screen_s0.py``'s ``arrays=``).
Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KEYS = ("flaime_al", "onr_cu")


def top(u):
    pos = np.flatnonzero(u > 0)
    n_top = max(10, int(np.ceil(0.1 * len(pos))))
    return pos[np.argsort(-u[pos])][:n_top], pos


def passes(z, s, key, c):
    if key == "flaime_al":
        return (1.3 * c * z[f"s{s}_{key}_right_kou_K"] < 250) & (z[f"s{s}_{key}_pilot_liquidus_C"] < 900)
    return ((z[f"s{s}_{key}_pilot_liquidus_C"] <= 1250) & (c * z[f"s{s}_{key}_right_freezing_range_K"] < 110)
            & (np.minimum(c * z[f"s{s}_{key}_right_beta_900"], 1.0) < 0.3))


def main(path):
    z = np.load(path)
    seeds = sorted({int(f.split("_")[0][1:]) for f in z.files})
    out, lines = {}, []
    for key in KEYS:
        grid = np.round(np.arange(1.0, 10.0001, 0.01), 2)
        tops = {s: top(z[f"s{s}_{key}_u"]) for s in seeds}
        share = np.array([[float(passes(z, s, key, c)[tops[s][0]].mean()) for s in seeds] for c in grid])
        i = int(np.argmin(np.abs(share.mean(axis=1) - 0.5)))
        c = float(grid[i])
        rows = []
        for j, s in enumerate(seeds):
            u = z[f"s{s}_{key}_u"]
            p = passes(z, s, key, c)
            t, pos = tops[s]
            rows.append(dict(seed=s, top_share=round(share[i, j], 4), positive_share=round(float(p[pos].mean()), 4),
                             all_share=round(float(p.mean()), 4),
                             best_passed_share=round(float(u[p].max() / u.max()), 4) if p.any() else 0.0))
        out[key] = dict(factor=c, mean_top_share=round(float(share[i].mean()), 4), rows=rows,
                        curve={f"{g:.2f}": round(float(m), 4) for g, m in zip(grid[::25], share.mean(axis=1)[::25])})
        what = "effective Kou index" if key == "flaime_al" else "freezing range and beta"
        lines += [f"**{key}**: factor {c:.2f} (the truth's {what}"
                  f" times {c:.2f}); mean share of the top decile passed {share[i].mean():.0%}", "",
                  "| seed | top decile passed | positive passed | whole sample passed | best passed / best |",
                  "|---|---|---|---|---|"]
        lines += [f"| {r['seed']} | {r['top_share']:.0%} | {r['positive_share']:.0%} | {r['all_share']:.0%} | "
                  f"{r['best_passed_share']:.0%} |" for r in rows]
        lines.append("")
    (HERE / "half_s0.json").write_text(json.dumps(out, indent=1))
    (HERE / "half_s0.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print({k: v["factor"] for k, v in out.items()})


if __name__ == "__main__":
    main(sys.argv[1])
