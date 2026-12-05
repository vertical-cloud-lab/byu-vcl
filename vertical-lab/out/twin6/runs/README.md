# Round 6's rows

One JSON line per run, one file per experiment of `twin/bench6.py` (`EXPERIMENTS`). Everything is simulated.

## `arms_pre.jsonl.xz`: tier 1, the baseline

**Tier 1 as it ran, kept as the baseline that tier 1b replaces.** 192 rows: 2 labs × 3 policies × 2 stock rules × 16
seeds, two years each, made by the workflow `ci/twin-slices.yml` from the plan `slices/tier1.json` (waves finished
2026-11-29), folded here from the 16 slice files `arms_pre.slice-tier1-<k>.jsonl` on 2026-12-05
(`python -m twin.bench6 fold`).

| | |
|---|---|
| Engine | twin tree `e3d828c` (`e3d828c…`, every row's `code.twin_tree`; none dirty) |
| Pin | `portable`, every row |
| The Dec 4 notes | **every switch off**: no failures after learning, no literature search, EBSD in one SEM booking, no added noise, and **the queue without an end** (`opts` has no `dec4` key; run ids `r6_...`) |
| Money | tracked, not limited (round 6) |
| CPUs | AMD EPYC 9V74 (71 rows), Intel Xeon Platinum 8573C (41), AMD EPYC 7763 (31), AMD EPYC 9V45 (24), Intel Xeon 6975P-C (15), Intel Xeon Platinum 8370C (9), Intel Xeon 6973P-C (1); each job passed the GP check first |
| sha256 | `4b1fe8b105f41c5ad549516a4507599211a260901999fb8636c42686ec805c47` (this file as folded) |

**What not to read from it.** Its queues had no end: 380 of 384 campaign runs book steps that start after day 730,
the latest on day 77,218, and each step is paid when it is booked, at a price that drifts 3 % a year to its start
date. Its spending after day 730 is counted, and its spending to day 730 reported, in
[`../checks/late6.md`](../checks/late6.md). The automated lab's copper spending in the BOFN and pKGFN arms is mostly
that late work. Every number from these rows is tier 1's, to be replaced by tier 1b's (`arms`, the same 192 runs with
the five Dec 4 switches on), and is labelled so wherever it is reported (`twin/like6.py`, `out/twin6/like6.json`,
`out/twin6/tables6.md`).

The event logs are in `../events/` (`r6_<lab>_<plan>_<policy>_<stock>_s<seed>.json.xz`, all 192 kept; each row
records its log's sha256).
