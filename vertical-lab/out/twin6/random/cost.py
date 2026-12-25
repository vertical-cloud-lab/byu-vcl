"""Seconds of each random-search group (issue 592), for bench6.timings (``rand_costs``): cost.json beside this file.

    python out/twin6/random/cost.py        # from vertical-lab

Timed on this runner (AMD EPYC 7763, 4 vCPUs, 2026-12-25) with ``python -m twin.bench6 one LAB PLAN random6 generous 0
r6c=true r6g=true hpc=1``, two at once beside two batch workers: 489 s for the automated lab's five years and 106 s
for the conventional lab's. At the grid's 64x, a run adds the stream's cost: 248 s for 150 days at 64x against 7 s at
1x, so about 1.6 s a simulated day. Sobol and the old sampler are taken to cost what random6 does (the same
engine and steps; only the draws differ). Everything is simulated.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from twin import bench6 as B6  # noqa: E402

FIVE = {"vertical": 489.0, "conventional": 106.0}
STREAM_S_PER_DAY = (248.2 - 7.1) / 150.0      # the stream at 64x less at 1x, per simulated day


def main():
    groups = {}
    for n in B6.RAND_EXPERIMENTS:
        for c in B6.EXPERIMENTS[n]:
            g = B6.group_key(c)
            s = FIVE[c["lab"]] * c["days"] / 1826.0
            sc = (c["opts"].get("hpc") or {}).get("scale", B6.HPC_SCALE)
            how = "measured: seed 0's five years at 1x on this runner, scaled by days"
            if sc != 1:
                s += STREAM_S_PER_DAY * (sc - 1) / 63.0 * c["days"]
                how += f", plus the stream at {sc}x (1.6 s a simulated day at 64x)"
            groups[g] = dict(seconds=round(s, 1), seconds_2y=round(s * 730.0 / c["days"], 1), how=how)
    (HERE / "cost.json").write_text(json.dumps(dict(note=__doc__.strip().splitlines()[0], groups=groups), indent=1)
                                    + "\n")
    print(len(groups), "groups")


if __name__ == "__main__":
    main()
