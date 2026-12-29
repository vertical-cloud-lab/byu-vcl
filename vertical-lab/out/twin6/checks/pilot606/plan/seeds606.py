"""PR 606 plan, section 7: how many seeds, from the pilot's spread, with part 2's recommendation rule.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/seeds606.py     # -> seeds606.json, seeds606.md

For each candidate measure, the paired sd between arms is taken from the pilot: in each lab, every pair of arms but
``random_uniform`` (whose gap to the rest is never in doubt), the sd over seeds of the difference, pooled as the root
mean square over the pairs (as ``noise606.seeds_needed``), for each lab and for both together. The labs differ several
fold, so each lab's own sd sets its comparisons' seeds. The lab-against-lab comparison uses the sd of the difference
between the automated and the conventional lab's ``gpbo7`` at the same seed, the nearest the pilot has to it. The
measures:

* **B**, the true utility of the best new alloy tested by day 365 (part 1's ``analyze606``). B doesn't depend on the
  recommendation rule.
* **R, recorded rule**, the true utility of the alloy recommended at day 365 as the pilot recorded it (part 1).
* **R, part 2's rule**, the same under V1 + V2 + V3 (``noise606``, the replay).
* **monthly R, part 2's rule**, R's mean over the nine monthly dates.

Then the smallest paired difference detectable at 80 % power, by a two-sided paired t-test: unadjusted at 5 % (as
parts 1 and 2), and Bonferroni over the plan's seven main comparisons at a 10 % family-wise level (each at 10/7 %,
the level of the 90 % simultaneous intervals; Holm, which the plan uses, is never less powerful). And the seeds needed
for differences of 0.05, 0.1 and 0.2. The observed differences of the pilot's arms that match a main comparison are
listed beside them, for scale. Everything is simulated."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(RES))
sys.path.insert(0, str(RES / "noise"))
import analyze606 as A                                    # noqa: E402
import noise606 as N                                      # noqa: E402

LABS = ("vertical", "conventional")
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}
ARMS = [a for a in A.ARMS if a != "random_uniform"]
SEEDS = (8, 16, 24, 32)
K_MAIN = 7                                                # the plan's main comparisons (section 6)
FW = 0.10                                                 # their family-wise level
CHOSEN = "V23|obs"


def values():
    """{measure: {(lab, arm, seed): value}} for every finished pilot run."""
    out = {"B": {}, "R, recorded rule": {}, "R, part 2's rule": {}, "monthly R, part 2's rule": {}}
    for r in A.load():
        k = (r["lab"], r["pol"], r["seed"])
        out["B"][k] = r["B"]
        out["R, recorded rule"][k] = r["R"]
    for r in N.load().values():
        m = N.run_measures(r, CHOSEN)
        k = (r["lab"], r["pol"], r["seed"])
        out["R, part 2's rule"][k] = m["R"]
        out["monthly R, part 2's rule"][k] = m["Rm"]
    return out


def paired_sd(v, labs=LABS):
    sds = []
    for lab in labs:
        for i, a in enumerate(ARMS):
            for b in ARMS[i + 1:]:
                d = [v[(lab, a, s)] - v[(lab, b, s)] for s in range(8) if (lab, a, s) in v and (lab, b, s) in v]
                if len(d) > 2:
                    sds.append(float(np.std(d, ddof=1)))
    return float(np.sqrt(np.mean(np.square(sds)))), len(sds)


def cross_lab_sd(v, arm="gpbo7"):
    d = [v[("vertical", arm, s)] - v[("conventional", arm, s)] for s in range(8)
         if ("vertical", arm, s) in v and ("conventional", arm, s) in v]
    return float(np.std(d, ddof=1)), len(d)


def observed(v):
    """The pilot's paired differences for the main comparisons it ran (B: BOFN with reuse against standard BO, and
    standard BO against feasible-only random, in each lab), mean and 90 % t-interval."""
    out = {}
    for lab in LABS:
        for a, b in (("bofn7", "gpbo7"), ("gpbo7", "random_filtered")):
            d = [v[(lab, a, s)] - v[(lab, b, s)] for s in range(8) if (lab, a, s) in v and (lab, b, s) in v]
            m, lo, hi, n = A.ci90(d)
            out[f"{LAB_NAME[lab]}: {a} minus {b}"] = dict(mean=m, lo=lo, hi=hi, n=n)
    return out


def power(sd):
    return dict(sd=sd, detect={n: A.detectable(sd, n) for n in SEEDS},
                detect_main={n: A.detectable(sd, n, alpha=FW / K_MAIN) for n in SEEDS},
                seeds_for={d: A.n_needed(sd, d) for d in (0.05, 0.1, 0.2)},
                seeds_for_main={d: A.n_needed(sd, d, alpha=FW / K_MAIN) for d in (0.05, 0.1, 0.2)})


SCOPES = (("automated lab", ("vertical",)), ("conventional lab", ("conventional",)), ("both labs pooled", LABS))


def main():
    V = values()
    res = {}
    for meas, v in V.items():
        res[meas] = {}
        for scope, labs in SCOPES:
            sd, n_pairs = paired_sd(v, labs)
            res[meas][scope] = dict(power(sd), pairs=n_pairs)
        sd, n = cross_lab_sd(v)
        res[meas]["lab against lab"] = dict(power(sd), pairs=1, seeds_used=n)
        res[meas]["observed"] = observed(v)
    out = dict(k_main=K_MAIN, family_wise=FW, chosen_rule=CHOSEN, measures=res)
    (HERE / "seeds606.json").write_text(json.dumps(out, indent=1))

    f3 = lambda x: f"{x:.3f}"                                # noqa: E731
    L = ["**The paired sd of each measure between arms in the pilot (each lab: every pair of arms but "
         "`random_uniform`; lab against lab: automated against conventional `gpbo7` at the same seed), and the smallest "
         "difference detectable at 80 % power: unadjusted at two-sided 5 %, and for the "
         f"{K_MAIN} main comparisons at a {FW:.0%} family-wise level (Bonferroni, each at {100 * FW / K_MAIN:.2f} %)**",
         "",
         "| Measure | Scope | Paired sd | 8 seeds (the pilot) | 16 seeds | 24 | 32 | 16 seeds, main comparisons | 24 | 32 "
         "| Seeds for 0.05 (unadjusted / main) | for 0.1 | for 0.2 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for meas, rr in res.items():
        for scope in [s for s, _ in SCOPES] + ["lab against lab"]:
            r = rr[scope]
            L.append(f"| {meas} | {scope} | {f3(r['sd'])} | " + " | ".join(f3(r["detect"][n]) for n in SEEDS) + " | "
                     + " | ".join(f3(r["detect_main"][n]) for n in SEEDS[1:]) + " | "
                     + " | ".join(f"{r['seeds_for'][d]} / {r['seeds_for_main'][d]}" for d in (0.05, 0.1, 0.2)) + " |")
    L += ["", "**For scale: the pilot's own paired differences for the main comparisons it ran (8 seeds, 90 % "
          "t-interval)**", "", "| Comparison | B | R, part 2's rule |", "|---|---|---|"]
    for k in res["B"]["observed"]:
        cells = []
        for meas in ("B", "R, part 2's rule"):
            o = res[meas]["observed"][k]
            cells.append(f"{o['mean']:+.3f} [{o['lo']:+.3f}, {o['hi']:+.3f}] (n {o['n']})")
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    (HERE / "seeds606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
