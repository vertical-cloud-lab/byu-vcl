"""PR 606, stage 0's report (2026-12-31): the pilot's ``bofn7`` against ``gpbo7`` on the new main measure, days and
dollars to T90, recomputed from the pilot's saved rows (``pilot606/results/runs/``) with ``plan/reach/target606.py``'s
own loader, targets and caps. **Looked at after the fact**: the pilot was planned on B, and these comparisons were
chosen after its results were seen. The pilot ran the planners' **old noise handling** (before noisefix606) and the
random arms without the mineral-burden cap (fault 2), so none of this describes stage 2's planners exactly.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/checks/pilot_bofn_t90_s0.py      # writes pilot_bofn_t90_s0.md and .json

Paired by seed, a minus b, 90 % t-intervals. Misses count at day 365 and at the lab's dollar cap (target606's
restricted measures). Everything is simulated."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "plan" / "reach"))
import target606 as T                                      # noqa: E402

PAIRS = (("bofn7", "gpbo7"), ("bofn7", "gpbo7_cal"), ("gpbo7_cal", "gpbo7"))
MEAS = (("days_s", "Days to T90", 0, 1.0), ("usd_s", "Dollars to T90, $k", 0, 1e-3),
        ("reached", "Reached T90 by day 365, share", 2, 1.0), ("B", "B (companion)", 3, 1.0))


def ci(x, level=0.90):
    x = np.asarray(x, float)
    m = float(x.mean())
    if len(x) < 2 or float(x.std(ddof=1)) == 0.0:
        return m, m, m, float(x.std(ddof=1)) if len(x) > 1 else 0.0
    s = float(x.std(ddof=1))
    h = stats.t.ppf(0.5 + level / 2, len(x) - 1) * s / math.sqrt(len(x))
    return m, m - h, m + h, s


def main():
    runs = T.load()
    S = T.score(runs)[(T.KEY, "T90")]
    caps = T.caps(runs, T.KEY)
    out, L = [], ["# The pilot on days and dollars to T90: BOFN against standard BO (looked at after the fact; simulated)",
                  "", "Written by `pilot_bofn_t90_s0.py` from the pilot's saved rows (`../../results/runs/`, 120 runs), "
                  "2026-12-31. **Looked at after the fact:** the pilot was planned and read on B; this comparison was "
                  "chosen after its results were seen, so it is a description, not a test. The pilot ran the "
                  "planners' **old noise handling** (before noisefix606) and the random arms without the "
                  "mineral-burden cap. Aluminum, T90 (90 % of the seed's oracle), day 365; misses count at day 365 and "
                  f"at the lab's cap (automated ${caps['vertical'] / 1e3:,.0f}k, conventional "
                  f"${caps['conventional'] / 1e3:,.0f}k). Paired by seed, a minus b, 90 % t-intervals; "
                  "\"faster / slower / tied\" counts seeds. Everything is simulated.", "",
                  "| Lab | a minus b | Pairs | Days to T90 [90 %] | a faster / slower / tied | Dollars to T90, $k [90 %] | "
                  "Reached: a / b | B [90 %] |", "|---|---|---|---|---|---|---|---|"]
    for lab, lab_name in (("vertical", "automated"), ("conventional", "conventional")):
        for a, b in PAIRS:
            seeds = [s for s in range(8) if (lab, a, s) in S and (lab, b, s) in S]
            if not seeds:
                continue
            g = dict(lab=lab_name, a=a, b=b, seeds=seeds, measures={})
            for m, _, _, sc in MEAS:
                d = [(float(S[(lab, a, s)][m]) - float(S[(lab, b, s)][m])) * sc for s in seeds]
                mean, lo, hi, sd = ci(d)
                g["measures"][m] = dict(diff=mean, lo=lo, hi=hi, sd=sd, values=d)
            dd = g["measures"]["days_s"]["values"]
            g["faster"], g["slower"], g["tied"] = sum(x < 0 for x in dd), sum(x > 0 for x in dd), sum(x == 0 for x in dd)
            ra = sum(bool(S[(lab, a, s)]["reached"]) for s in seeds)
            rb = sum(bool(S[(lab, b, s)]["reached"]) for s in seeds)
            M = g["measures"]
            L.append(f"| {lab_name} | `{a}` minus `{b}` | {len(seeds)} | "
                     f"{M['days_s']['diff']:+.0f} [{M['days_s']['lo']:+.0f}, {M['days_s']['hi']:+.0f}] | "
                     f"{g['faster']} / {g['slower']} / {g['tied']} | "
                     f"{M['usd_s']['diff']:+.0f} [{M['usd_s']['lo']:+.0f}, {M['usd_s']['hi']:+.0f}] | "
                     f"{ra} / {rb} of {len(seeds)} | "
                     f"{M['B']['diff']:+.3f} [{M['B']['lo']:+.3f}, {M['B']['hi']:+.3f}] |")
            g.update(reached_a=ra, reached_b=rb)
            out.append(g)
    L += ["", "**Reading.** Automated lab: all three planners reach T90 in all 8 runs, and BOFN against standard BO "
          "is -3 days [-27, +20] and +$36k [-57, +128]: BOFN was faster on 6 seeds and slower on 2, by amounts that "
          "cancel, and the intervals include zero both ways. Conventional lab: BOFN reached T90 in 1 run of 8 against "
          "standard BO's 3; +11 days [-7, +29] and +$30k [-6, +65], intervals that include zero, with 5 of the 8 pairs "
          "tied because both missed (both count at day 365 and the cap), and a lower B, -0.043 [-0.080, -0.005]. So "
          "the new measure shows no BOFN advantage either, in either lab. With 8 seeds, chosen after the fact and "
          "under the old noise handling, this is a description, not a test; stage 2's seeds are sized for it "
          "(plan606.md section 7).", ""]
    (HERE / "pilot_bofn_t90_s0.md").write_text("\n".join(L) + "\n")
    (HERE / "pilot_bofn_t90_s0.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
