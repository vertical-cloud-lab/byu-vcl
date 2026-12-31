# Stage 0: independent review 1 (2026-12-31) and what was done about it

An agent that had not written the code reviewed `f94a5fed..967dec2e` (the noise fixes, `bo7`/`bofn7`/`confirm606`
changes, `pilot606.py`, `trace8`, the tests, `jobs_s0.py`, `run_pack.sh`, `paired_s0.py`, `ci/stage0_606.yml`) for
truth leaks, unequal treatment of methods, faults in the noise handling, workflow faults and claims the code doesn't
support. It changed nothing. Its findings, in its order, with what was done. Everything is simulated.

| # | Finding | Severity | Done |
|---|---|---|---|
| 1 | The finish job crashes at its first decision: the pilot's planners were saved with their decision-log folder at the pilot's path, which doesn't exist where stage 0 restores the run (reproduced here: `FileNotFoundError` at day 359.17) | critical | `twin/opt/gpbo_ga.py` `_Logger.write`: the log follows the current `TWIN_ACQOPT_LOG` and makes its folder. The finish run then ran (stage0/finish/) |
| 2 | An artifact drops empty folders, so a planner that hadn't logged a decision before a stop crashes after a restore | high | the same `mkdir` |
| 3 | `actions/setup-python` has no Python 3.14.4 for Ubuntu 26.04 (the deployed pilot workflow replaced it) | high | `ci/stage0_606.yml` uses the image's own Python and checks its version, as the deployed `pilot606.yml` does |
| 4 | A long planner decision can outlast the step's 35-minute margin and lose the whole job, uploads included | medium-high | `hours` 4.5 by default; `pilot606.py` saves every hour of wall time (`save_every=1.0`, tested: 13 saves, row identical, stage0/savetest/); `run_pack.sh` ends a run 50 minutes after `hours` (`timeout -k 60`) so the job still uploads, and the run's last save stands. `fast=1` shortens the longest decisions (27x on the pilot's day 359) |
| 5 | `rec_v0` (the pilot's rule recorded beside part 2's) took its rows from the module's noise mode, so in `noise=fixed` runs it used the nine-cube crack rows with a plain GP, neither rule | medium | `confirm606.rows_with_designs(..., nine=False)`: the pilot's rule on the pilot's rows |
| 6 | The candidate reused the first baseline point's scatter draws (V1): draws were indexed by position, and BoTorch applies the constraints to the candidate's samples on their own | medium | `noisefix606.BuildScatter`: draws fixed per (Monte Carlo samples, points in the call), from `SeedSequence`; a candidate's are independent of the baseline's and the same for every candidate. Test updated |
| 7 | `paired_s0.py` crashes when one seed is finished and another stopped | low-medium | the horizon key defaults to 365 |
| 8 | `FixedNoiseFit._rebuild` copied the old model's `Standardize` buffers over the new rows' | low | not copied in `noisefix606` (the pilot's `bo7.Fit._rebuild`, used by `noise=pilot`, is left as the pilot ran it) |
| 9 | A keep at the horizon stopped before the last step, so `NAME.d365.ckpt.xz` wasn't the finished state; and "a later stage carries them on" is wrong, since `bench6.simulate` refuses a checkpoint saved for another number of days | low | no keep stop at the horizon (the finished twin is kept after the run); the claim corrected in `jobs_s0.py` |
| 10 | `run_pack.sh` hid download errors, so a passing fault would restart a run from day 0 | low | a missing artifact starts fresh; any other failure is retried three times and then refuses the run (`restore-error`) |
| 11 | `bofn7`'s scatter seeds `seed * 7 + decision` collide across seeds and between the two constraints | low | hashed (`SeedSequence`) from (seed, decision); the two constraints get `2s` and `2s + 1` |
| 12 | V1 adds little to crack: a new build's crack scatter is only the learned extra (median sd about 0.11), while the lab's gate reads one cube | plausible | documented (plan606.md, *Noise inside the planners*); not changed: the planner's bar is on the nine-cube mean the lab now reads |
| 13 | Four runs on a 4-vCPU runner (2 cores) run slower than the pilot's one-run jobs | plausible | packs are now two runs, one per physical core (`jobs_s0.py`), so CPU-hours are on the pilot's footing |
| 14 | Nothing checks `noise=pilot` against a pilot row bit for bit | plausible | the finish run (`legacy=1`, noise as the pilot) made the same picks bit for bit as the pilot's own stuck attempts at day 359.17; a full-row check of `noise=pilot` at stage 0's code is the `paired_*` groups' `_pn` runs against the pilot's rows, CPU model allowing |

Areas it checked and found nothing: truth leaks (truth read only in reporting hooks that restore every random state;
scatter draws on their own generators), unequal treatment (each planner's documented noise handling matches the code),
noise units and alignment.

After the fixes: `test_noisefix606.py` (non-replay) 12 passed; the pack runner's restore, pin and carry-on paths
tested locally (stage0/selftest/run_pack_*); the hourly save (stage0/savetest/).
