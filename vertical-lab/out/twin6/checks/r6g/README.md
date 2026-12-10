# Round 6g's checks (Sterling, issue 557, 2026-12-09)

Everything here is simulated. Notes section 18 ([`notes/twin_round6.md`](../../../../notes/twin_round6.md)) is the
write-up. Run each script from `vertical-lab/` under round 6's pin (`TWIN_PIN=portable PYTHONHASHSEED=0`), one CPU
each, at most two at once on a 4-vCPU runner.

| File | What |
|---|---|
| `identity.py`, `identity.json`, `identity_on.json` | with `bound` off, round 6g's engine against round 6f's GP reference (`../gpcheck_r6c.json` as round 6f wrote it): round 6c's three short BOFN and pKGFN runs, each in a fresh interpreter, have the same row, event log and GP state; with it on (`--on`), at the grid's threshold, which none of them reaches, the same, the switch's report left out of the row and each GP's rows recorded (18.1) |
| `subset.py`, `subset.md`, `subset.json` | the subset rule against fitting on every row on GP-BO's own data (`saas6.bench_data`): the next 100 results, the pool of 384 candidates and the EI picks, at half and a quarter of the rows, against the newest rows, round 6e's cap rule and a random subset (18.2) |
| `subset_net_bofn3.md`, `subset_net_pkgfn3.md` (and `.json`), `subset_net.md`, `subset_net.json` | the same for the networks' own nodes, on round 6's day-300 checkpoints (`subset.py --net`), and the six rules' mean ranks over both (`subset.py --tally`), which chose the networks' rule (18.2) |
| `cost6g.json`, `cost6g.md` | `python -m twin.opt.think6_cost 6g`: one run of each GP arm priced from the laws with every GP bounded, at 0.5 h and at 0.1, 0.25 and 1 h, by lab and horizon, against round 6f's unbounded run; and the seconds of every GP group of `bench6.EXPERIMENTS` that the plans use (18.4, 18.5) |
| `timing.py` | the timing study (18.3): GP-BO's bounded GP (`gp_map_bound`: choosing the subset, the MAP fit, the rebuild and the acquisition on it) and the networks bounded (`net_<policy>_bound`: each node's rows chosen and rebuilt, a whole decision, the new designs, the memory and the checkpoint) at the grid's threshold, into PR 552's record (`../../saas/timings.jsonl`) |
| `pilot.py`, `pilot.md`, `pilot.json`, `pilot_rows/` | the pilot (18.6): the automated lab's BOFN and GP-BO and the conventional lab's BOFN with the threshold lowered so that their GPs switch within the run, each switch against the law |
| `budget.py`, `budget.md`, `budget.json` | the plans as cut: the Actions plans as round 6f cut them, the ORC plans re-cut on this tree; their runs, CPU-hours, jobs, tasks and wall-clock, and the memory an ORC task asks for (18.8) |
| `plans_check.py`, `plans_check.json` | the plans checked the way the workflow and `orc.sh` will use them: the ORC plans on this tree, the Actions plans byte for byte round 6f's on its tree, every run in exactly one plan (18.7) |
| `../gpcheck_r6g.json` | round 6g's GP reference (`python -m twin.gpcheck6 write-r6g`): the automated lab's BOFN (270 days) and GP-BO (450 days) with every GP bounded at 8 rows (`bound_m`), so that they switch within the run, which the grid's threshold never does in a short run |
| `../gpcheck_r6c.json` | round 6c's GP reference re-written on round 6g's engine: the same event logs and GP state as round 6f's, the rows carrying round 6g's `bound` report |
| `../gpcheck_check_73aed8e.json`, `../gpcheck_resume_73aed8e.json` | both GP checks on round 6g's final twin tree `4e9d504` (commit `73aed8e`): `python -m twin.gpcheck6` and `python -m twin.gpcheck6 resume`, against all four references (18.7) |
