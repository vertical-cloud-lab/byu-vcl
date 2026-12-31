"""PR 606, stage 0's report (2026-12-31): the new noise handling against the old, per planner and lab, from
``../paired_s0.json`` (written by ``../paired_s0.py`` from the committed rows), with what each fault means for a row.
Writes ``checks_s0.md`` here, which also points to the other checks (the speed cut, the pilot's BOFN against standard
BO on days and dollars to T90, and, since the evening of 2026-12-31, the full-year check, ``../../plan/fullyear_s0.md``).

Updated on 2026-12-31, evening: the rows faults 2 and 3 had made wrong were rerun with the fixes (run 52954273732), so
``../paired_s0.json`` pairs the new rows and the notes below say so; the old rows are in ``../results/superseded/``.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/checks/checks_s0.py

With 4 to 8 pairs this is a check for faults, not a ranking. Everything is simulated."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
S0 = HERE.parent

NOTE = {
    "random_filtered": "fault 2, fixed: both variants rerun with the mineral-burden cap (run 52954273732); the "
                       "uncapped rows are in `../results/superseded/`",
    "gpbo7": "fault 5: CPU high, by 16 % in the one pair measured (the cut's fallback); B and R from BoTorch's path either way",
    "gpbo7_score": "fault 5: CPU high (the cut's fallback); B and R from BoTorch's path either way",
    ("conventional", "bofn7"): "fault 3: the old-noise run of seed 2 raised at day 322; its rerun with the fix, from day 315, completes the 8th pair",
    ("vertical", "bofn7"): "fault 3, fixed: the old-noise run of seed 3, which refit `ys` and `log_el` on a constant crack column for its first 17 decisions, rerun with the fix (run 52954273732); the old row is in `../results/superseded/`",
}


def f(x, k=3):
    return "–" if x is None else f"{x:+.{k}f}"


def main():
    P = json.loads((S0 / "paired_s0.json").read_text())
    L = ["# Stage 0's checks (PR 606, 2026-12-31; simulated)", "",
         "Written by `checks_s0.py`. Four checks, as asked on PR 606: the new noise handling against the old, the "
         "speed cut, the pilot's BOFN against standard BO on the new main measure, and (2026-12-31, evening) a full "
         "automated year of the two costliest planners. Everything is simulated.", "",
         "**Updated on 2026-12-31, evening.** The rows faults 2 and 3 had made wrong (24 `random_filtered` runs "
         "without the cap, and the automated `bofn7` old-noise run of seed 3) were rerun with the fixes in run "
         "52954273732, so the table pairs the new rows; the old ones are in "
         "[`../results/superseded/`](../results/superseded/README.md).", "",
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
    L += ["", "**Reading.** No interval is clearly on the worse side for B or R. `random_filtered`, rerun with the "
          "cap, shows no difference beyond the seeds' scatter (B +0.062 [-0.139, +0.262] conventional, +0.017 "
          "[-0.030, +0.065] automated, as Sterling found). "
          "Calibrated BO (`gpbo7_cal`) in the conventional lab reached T90 later and at a "
          "higher cost under the new handling (+36 days [-1, +73], +$50k [+0, +100]; 1 of 8 runs reached T90 against "
          "4 of 8), with B level (-0.021): flagged for stage 2, with 8 pairs not a finding. Standard BO with EI "
          "(`gpbo7_ei`) recommended better under the new handling in the conventional lab (R +0.328 [+0.081, "
          "+0.575]). The automated lab's differences are small (B within ±0.03 for every planner).", "",
          "## 2. The speed cut", "",
          "[`../slow/cutcheck_s0.md`](../slow/cutcheck_s0.md): each pair ran in one job on one CPU model. "
          "`gpbo7_cal` to day 240 (the pair's length) 0.44 against 0.77 CPU-h (-43 %), the same tested designs, B "
          "and R; `gpbo7` over a year 1.49 against 1.28 (+16 %), because the cut never engaged for it (fault 5, "
          "fixed). One pair each. It really saves time for the fully Bayesian planners, at least to day 240, and is "
          "worth keeping on; the late days, where most of their CPU falls, were checked in the evening (section 4).",
          "",
          "## 3. The pilot on days and dollars to T90 (looked at after the fact; old noise handling)", "",
          "[`pilot_bofn_t90_s0.md`](pilot_bofn_t90_s0.md): BOFN minus standard BO, automated lab -3 days [-27, +20] "
          "and +$36k [-57, +128]; conventional lab +11 days [-7, +29] and +$30k [-6, +65]. No BOFN advantage on the "
          "new measure either.", "",
          "## 4. A full automated year (2026-12-31, evening)", "",
          "[`../../plan/fullyear_s0.md`](../../plan/fullyear_s0.md): one automated `gpbo7_cal` and one `bofn7`, seed "
          "0, day 0 to 365 with the code stage 2 would run (runs 52954277432 and 52993682767). Both finished the year "
          "with no error and inside their memory caps: `gpbo7_cal` in 1.82 CPU-h (the pilot's seed 0: 25.81), "
          "`bofn7` in 8.89 (12.54), both reaching T90 (days 282 and 294). The speed cut's saving grows over the late "
          "days (`gpbo7_cal`'s days 241 to 365 at 0.06 times the pilot's seed 0), so the cut stays on. These prices "
          "replace the extrapolations past day 240 (`../../plan/costs_s0.md`).", ""]
    (HERE / "checks_s0.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
