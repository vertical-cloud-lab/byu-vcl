# Round 6f's checks (Sterling, PR 427, 2026-12-09)

Everything here is simulated. Notes section 17 ([`notes/twin_round6.md`](../../../../notes/twin_round6.md)) is the
write-up. Run each script from `vertical-lab/` under round 6's pin (`TWIN_PIN=portable PYTHONHASHSEED=0`), one CPU
each, at most two at once on a 4-vCPU runner.

| File | What |
|---|---|
| `timing.py` | the timing study (17.2): each model uncapped at n = 600, 1,000, 1,500 and 2,000 in both campaigns' inputs (the default GP's MAP fit, rebuild and GP-BO's acquisition; the SAAS GP's NUTS gradient, chains and SAASBO's acquisition; BOFN's and pKGFN's nodes, a whole decision, the new designs and the process's memory, from round 6's day-300 checkpoints grown to n rows). Its 119 rows are in PR 552's record, [`../../saas/timings.jsonl`](../../saas/timings.jsonl) ([`timings.md`](../../saas/timings.md)) |
| `laws.py`, `laws.json` | the laws fitted to those rows (`twin/opt/think6.py`, `LAWS`), with each law's errors, the data it was fitted to and the full fits' evaluation counts |
| `identity.py`, `identity.json` | with `uncap` and `think` off, round 6f's engine against round 6e's GP reference (`../gpcheck_r6c.json` as round 6e wrote it): round 6c's three short BOFN and pKGFN runs, each in a fresh interpreter, have the same row, event log and GP state (17.1) |
| `cost6f.json`, `cost6f.md` | `python -m twin.opt.think6_cost`: one run of each GP arm priced from the laws, by lab and horizon, uncapped and capped, and the seconds of every GP group of `bench6.EXPERIMENTS` that the plans use (17.6) |
| `jax_cache.py`, `jax_cache.json` | the NUTS fits' memory with and without clearing JAX's caches after each fit, and their draws, the same either way (17.7) |
| `ckpt_size.py`, `ckpt_size.json` | an uncapped network run's checkpoint: the pickled twin and its xz at round 6's preset, with every node of both campaigns grown to n rows (17.10) |
| `pilot.py`, `pilot.md`, `pilot.json`, `pilot_rows/` | the pilot (17.8): the automated lab's SAASBO switching within a year, the conventional lab's SAASBO over two years, the automated lab's GP-BO over a year and the conventional lab's BOFN over two, each row's `r6.r6c.r6f` |
| `plans_check.py`, `plans_check.json` | the 17 plans checked the way the workflow and `orc.sh` will use them (17.9) |
| `budget.py`, `budget.md`, `budget.json` | the 17 plans as cut: their runs, CPU-hours, jobs, waves or tasks and wall-clock, where each runs and the memory an ORC task asks for (17.10) |
| `../gpcheck_check_8ceda91.json`, `../gpcheck_resume_8ceda91.json` | both GP checks on round 6f's final twin tree `619127a` (commit `8ceda91`), against round 6c's reference re-written on round 6f's engine (`../gpcheck_r6c.json`, on `71bb2c7`, which differs only in a test; 17.9). `../gpcheck_check_8e905f2.json` and `../gpcheck_resume_8e905f2.json` are the same checks on `71bb2c7` |
| `hold.py`, `hold.json` | a suggestion that takes the lab more than an hour: held until it is ready, the policy not asked meanwhile, and a run stopped with one pending carried on as if it hadn't stopped (the GP check's conventional BOFN run with every charge scaled up; 17.9) |
