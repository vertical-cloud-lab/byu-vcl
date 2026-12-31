"""PR 606, stage 0's report (2026-12-31): the new noise handling against the old, per planner and lab, from
``../paired_s0.json`` (written by ``../paired_s0.py`` from the committed rows), with what each fault means for a row.
Writes ``checks_s0.md`` here, which also points to the other two checks (the speed cut, the pilot's BOFN against
standard BO on days and dollars to T90).

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/checks/checks_s0.py

With 4 to 8 pairs this is a check for faults, not a ranking. Everything is simulated."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S0 = HERE.parent

NOTE = {
    "random_filtered": "**fault 2**: both variants drew from a region without the mineral-burden cap; fixed, so "
                       "these rows no longer describe the arm",
    "gpbo7": "fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way",
    "gpbo7_score": "fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way",
    ("conventional", "bofn7"): "fault 3: the old-noise run of seed 2 raised at day 322; its rerun with the fix, from day 315, completes the 8th pair",
    ("vertical", "bofn7"): "fault 3: the old-noise run of seed 3 refit `ys` and `log_el` on a constant crack column for its first 17 decisions; the fix changes it, so that pair no longer describes the arm",
}


def f(x, k=3):
    return "–" if x is None else f"{x:+.{k}f}"


def main():
    P = json.loads((S0 / "paired_s0.json").read_text())
    L = ["# Stage 0's checks (PR 606, 2026-12-31; simulated)", "",
         "Written by `checks_s0.py`. Three checks, as asked on PR 606: the new noise handling against the old, the "
         "speed cut, and the pilot's BOFN against standard BO on the new main measure. Everything is simulated.", "",
         "## 1. New against old noise handling", "",
         "From `../paired_s0.json`: each pair is one lab, planner and seed run twice under stage 0's job script, with "
         "the planners' new noise handling (`noise=fixed`) and the pilot's (`noise=pilot`). New minus old, 90 % "
         "paired t-intervals. **With 4 to 8 pairs this is a check for faults, not a ranking**; it is how fault 2 was "
         "found. Days and dollars to T90 count misses at the horizon and the lab's cap.", "",
         "| Lab | Planner | Day | Pairs | B: new / old, diff [90 %] | Days to T90, diff [90 %] | $k to T90, diff [90 %] | "
         "R, diff [90 %] | Fail share: new / old | What the faults mean for this row |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    lab_name = {"vertical": "automated", "conventional": "conventional"}
    for g in P["groups"]:
        M = g["measures"]
        b, dd, uu, rr, ff = M["B"], M["days"], M["usd"], M["R"], M["fail"]
        usd = {k: (None if b_ is None else b_ / 1e3) for k, b_ in uu.items() if k in ("diff", "lo", "hi")}
        L.append(f"| {lab_name[g['lab']]} | `{g['arm']}` | {g['days']} | {len(g['seeds'])} | "
                 f"{b['new']:.3f} / {b['old']:.3f}, {f(b['diff'])} [{f(b['lo'])}, {f(b['hi'])}] | "
                 f"{f(dd['diff'], 0)} [{f(dd['lo'], 0)}, {f(dd['hi'], 0)}] | "
                 f"{f(usd['diff'], 0)} [{f(usd['lo'], 0)}, {f(usd['hi'], 0)}] | "
                 f"{f(rr['diff'])} [{f(rr['lo'])}, {f(rr['hi'])}] | "
                 f"{ff['new']:.2f} / {ff['old']:.2f} | {NOTE.get((g['lab'], g['arm']), NOTE.get(g['arm'], ''))} |")
    L += ["", "**Reading.** Apart from `random_filtered` in the conventional lab (fault 2), no interval is clearly on "
          "the worse side for B or R. Calibrated BO (`gpbo7_cal`) in the conventional lab reached T90 later and at a "
          "higher cost under the new handling (+36 days [-1, +73], +$50k [+0, +100]; 1 of 8 runs reached T90 against "
          "4 of 8), with B level (-0.021): flagged for stage 2, with 8 pairs not a finding. Standard BO with EI "
          "(`gpbo7_ei`) recommended better under the new handling in the conventional lab (R +0.328 [+0.081, "
          "+0.575]). The automated lab's differences are small (B within ±0.03 for every planner).", "",
          "## 2. The speed cut", "",
          "[`../slow/cutcheck_s0.md`](../slow/cutcheck_s0.md): each pair ran in one job on one CPU model. "
          "`gpbo7_cal` to day 240 (the pair's length) 0.44 against 0.77 CPU-h (-43 %), the same tested designs, B "
          "and R; `gpbo7` over a year 1.49 against 1.28 (+16 %), because the cut never engaged for it (fault 5, "
          "fixed). One pair each. It really saves time for the fully Bayesian planners, at least to day 240, and is "
          "worth keeping on; the late days, where most of their CPU falls, are still to be checked.", "",
          "## 3. The pilot on days and dollars to T90 (looked at after the fact; old noise handling)", "",
          "[`pilot_bofn_t90_s0.md`](pilot_bofn_t90_s0.md): BOFN minus standard BO, automated lab -3 days [-27, +20] "
          "and +$36k [-57, +128]; conventional lab +11 days [-7, +29] and +$30k [-6, +65]. No BOFN advantage on the "
          "new measure either.", ""]
    (HERE / "checks_s0.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
