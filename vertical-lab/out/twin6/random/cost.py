"""Seconds of each random-search group (issue 592), for bench6.timings (``rand_costs``): cost.json beside this file.

    python out/twin6/random/cost.py        # from vertical-lab

Measured on this runner (a GitHub-hosted Intel Xeon Platinum 8370C, 4 vCPUs on 2 cores, 2026-12-25), each run beside
three others: the median ``seconds`` of ``rand6g``'s 16 ``random6`` rows, 916 s for the automated lab's five years and
184 s for the conventional lab's (the fastest of the 16: 757 s and 171 s). At the grid's 64x the stream adds about
5.5 s a simulated day: ``rand6g_hpc64``'s two runs took 11,129 s and 10,212 s beside three others. Other scales are
taken in proportion to ``scale - 1``. Sobol and the old sampler are taken to cost what random6 does
(the same engine and steps; only the draws differ). Everything is simulated.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from twin import bench6 as B6  # noqa: E402

FIVE = {"vertical": 916.0, "conventional": 184.0}
STREAM_S_PER_DAY = ((11129.4 - 915.95) + (10211.5 - 183.6)) / 2 / 1826.0   # 64x less 1x, per simulated day


def main():
    groups = {}
    for n in B6.RAND_EXPERIMENTS:
        for c in B6.EXPERIMENTS[n]:
            g = B6.group_key(c)
            s = FIVE[c["lab"]] * c["days"] / 1826.0
            sc = (c["opts"].get("hpc") or {}).get("scale", B6.HPC_SCALE)
            how = "measured: the median of rand6g's 16 random6 runs at 1x on this runner, scaled by days"
            if sc != 1:
                s += STREAM_S_PER_DAY * (sc - 1) / 63.0 * c["days"]
                how += f", plus the stream at {sc}x (5.5 s a simulated day at 64x)"
            groups[g] = dict(seconds=round(s, 1), seconds_2y=round(s * 730.0 / c["days"], 1), how=how)
    (HERE / "cost.json").write_text(json.dumps(dict(note=__doc__.strip().splitlines()[0], groups=groups), indent=1)
                                    + "\n")
    print(len(groups), "groups")


if __name__ == "__main__":
    main()
