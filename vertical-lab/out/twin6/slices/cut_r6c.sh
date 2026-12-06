#!/usr/bin/env bash
# Cuts round 6c's eight plans (notes 14.10). Run from vertical-lab: TWIN_PIN=portable PYTHONHASHSEED=0 out/twin6/slices/cut_r6c.sh
# Each plan records the twin tree and the commit it was cut on; re-cutting on the same tree changes only the commit.
set -euo pipefail
PY=${PY:-python}
SP="--speed 9V45=1 --speed 7763=2.1"
COMMON="Seconds: CPU seconds on the EPYC 9V45 that timed round 6 (left.md). To two years as tier 1b's estimates were: the Dec 4 notes' factor on a heuristic or funnel run's work less its HPC stream (checks/dec4_pilot.json), BOFN and pKGFN taken as 1. Round 6c's own factor, measured for the heuristic and funnel at two years (checks/r6c/pilot_summary.json: 1.07 automated, 1.17 conventional), is not applied, and BOFN's and pKGFN's is not measured: a run still going at a wave's end is carried on by checkpoint. 7763: 2.1 x slower for the same code (checks/batch.md). Overhead: set-up, the GP check (tier 1's, round 6b's and round 6c's references) and uploads, 0.25 h a job. Wall-clock: the jobs of a wave at once, plus the time between a wave's end and the next dispatch, not counted. Everything is simulated."
LATE="Past two years: tier 1's median late rate a day for the automated lab's BOFN and pKGFN from day 560 on (checks/r6c/cost.json), by days for everything else (the heuristic's work grows faster than its days, but at scale 64 its HPC stream, which doesn't, is most of its time: notes 14.7)."
$PY -m twin.bench6 plan arms --name tier1b $SP --note "Tier 1b, round 6c (notes, section 14): the grid's arms with Sterling's answers of 2026-12-05, both labs x three policies x 16 seeds (96 runs), five years from the day the money arrives, read at two, three and five years (round6c.readouts), generous metal stock; every Dec 4 switch and every round 6c switch (used, hetero, stock) on, the supply limit off; ids r6c_... $LATE $COMMON"
for t in 2 3 4 5; do
  X=""
  if [ "$t" = 2 ]; then X=" Experiment nostock turns one of them off: round 5's reorder rule for metal instead of generous stock (decision 3's extra stock cost, paired by seed)."; fi
  $PY -m twin.bench6 plan tier$t --name tier$t $SP --note "Tier $t, round 6c (notes, section 14): its sensitivities with Sterling's answers of 2026-12-05 on, two years each (bench6.SENS_DAYS), against the grid's two-year readout of the same seeds (round 6c's runs are prefix-identical); ids r6c_...; the supply limit off.$X $COMMON"
done
$PY -m twin.bench6 plan decade --name decade $SP --note "The decade run's cheap arms, round 6c (notes 14.5, 14.9 option A): both labs' heuristic and funnel and the conventional lab's BOFN and pKGFN, ten years, 12 seeds an arm (48 runs), read at 2, 3, 5 and 10 years and for the first day within 5, 2 and 1 % of the oracle's best. $LATE $COMMON"
for n in pkgfn3 bofn3; do
  $PY -m twin.bench6 plan decade_$n --name decade_$n $SP --note "The decade run's automated $n, round 6c (notes 14.5, 14.9 options B and C): the automated lab's $n, ten years, 12 seeds (12 runs), read at 2, 3, 5 and 10 years and for the first day within 5, 2 and 1 % of the oracle's best; about 20-21 waves, one after another. $LATE $COMMON"
done
