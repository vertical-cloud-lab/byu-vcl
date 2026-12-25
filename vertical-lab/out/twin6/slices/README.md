# Round 6: the grid's compute slices on GitHub Actions

Everything here is simulated. The workflow is [`../../../ci/twin-slices.yml`](../../../ci/twin-slices.yml) (to be
moved to `.github/workflows/` by a person: the Claude app can't write there), its helper
[`../../../ci/twin_slices.py`](../../../ci/twin_slices.py) (standard library only), and the plan it runs is a JSON
file here, made by `python -m twin.bench6 plan`.

| Path | What |
|---|---|
| `tier1.json` | tier 1's plan: the 12 `arms` groups x 16 seeds (192 runs) in jobs, made by `bench6 plan` (below) |
| `tier1b.json`, `tier1b_orc.json` | tier 1b's plan, now round 6c's grid (Sterling's answers of 2026-12-05, notes section 14, and of 2026-12-09, sections 15-17): both labs x three policies x 16 seeds, five years, generous stock for metal and the consumables, the consumables sized from each lab's own use (round 6e), every Dec 4 and round 6c switch on, `consum`, `cold` (the lab learns from cold melts), `uncap` (every GP keeps all its rows) and `think` (a suggestion's computing time is simulated time) included (96 runs, ids `r6c_...`). From round 6f it is split by where it runs (`bench6.heavy`, [below](#round-6f-every-gp-on-all-its-rows-and-where-each-plan-runs-sterling-2026-12-09)): `tier1b.json` (Actions) has both labs' heuristic and funnel and the conventional lab's BOFN and pKGFN (64 runs), `tier1b_orc.json` (ORC) the automated lab's BOFN and pKGFN (32). Cut on round 6f's final twin tree `619127a` (commit `54b34a1`). Round 6e's cut was on `4080d34` (`8b998c7`), round 6d's on `895a2d7` (`517b98b`), round 6c's on `87e6095` (`d53f89f`). Its earlier cuts (round 6b's 192 two-year runs, ids `r6b_...`, last on `4dcbd5c`, notes 13.14) are in the history |
| `tier2.json` ... `tier5.json`, `tier2_orc.json` ... `tier5_orc.json` | round 6c's sensitivities, two years each against the grid's two-year readout, one plan a tier (`bench6.TIERS`), from round 6f each split by where it runs: the automated lab's BOFN and pKGFN runs in `tier<t>_orc.json` (ORC), the rest in `tier<t>.json` (Actions); cut on `619127a`. Tier 2 includes `nostock`, the grid's arms with round 5's reorder rule for metal (the consumables still generous), which prices metal's generous stock (notes 14.4), and, from round 6e, `nocons`, the grid's arms with round 5's reorder rule for the consumables, allowed to run out as before round 6d (metal still generous), which prices theirs (notes 16.2); round 6d took `pre60` out, moot with the consumables' opening stock on the shelf at t = 0 (notes 15.3) |
| `decade.json` | the decade run's cheap arms: both labs' heuristic and funnel and the conventional lab's BOFN and pKGFN, ten years, 12 seeds (48 runs; notes 14.9, option A), on Actions beside the grid (round 6d, notes 15.4), every switch as the grid's, cut on `619127a` |
| `decade_pkgfn3.json`, `decade_bofn3.json` | the decade run's automated pKGFN and BOFN, 12 seeds each, for BYU's supercomputer (round 6d, notes 15.4 and [below](#round-6d-where-each-plan-runs-sterling-2026-12-09)): cut for its 24-hour tasks (`--hours 23`); every switch as the grid's, cut on `619127a`. **Uncapped (round 6f) they are not runnable as cut**: about 7,100 and 9,000 CPU-hours a run, 309-394 tasks a job at the 9V45's speed, and about 100 GB a run by year ten ([below](#round-6f-every-gp-on-all-its-rows-and-where-each-plan-runs-sterling-2026-12-09)) |
| `cut_r6c.sh` | the commands and notes that cut round 6c's plans, 17 from round 6f (`TWIN_PIN=portable PYTHONHASHSEED=0 out/twin6/slices/cut_r6c.sh` from `vertical-lab`); on the same twin tree it reproduces them but for the commit |
| `saas.json`, `saas_orc.json` | round 6f's SAAS comparison (issue 551, PR 552): GP-BO with BoTorch's default GP and SAASBO with a fully Bayesian SAAS GP (BoTorch's default NUTS at every new result, switching to the default GP once a suggestion would take more than 0.5 h), both labs, 16 seeds, five years; the conventional lab's GP-BO on Actions (16 runs), the automated lab's GP-BO and both labs' SAASBO on ORC (48); cut on `619127a` |
| `saas_max.json` | SAASBO's switch at 0.25 h and at 1 h instead of 0.5 h, the automated lab, 12 seeds each (24 runs), five years, on ORC; cut on `619127a` |
| `saas_bofn.json` | BOFN-SAAS (PR 552: BOFN with SAAS GPs on its high-dimensional nodes), the conventional lab only (in the automated lab a run would take about 1,900 CPU-hours by five years), 12 seeds, five years, on ORC; cut on `619127a` |
| `<plan>/job-<k>/` | what each job of the latest wave left: its GP check (`gpcheck.json`), its `ids` log, its `manifest.json` (each run: a row, a checkpoint and the day it stopped at, not started, or neither) |
| `<plan>/status.md` | after each wave: runs with rows, runs waiting on a checkpoint, runs with neither, and how to carry on |
| `workflow_test/` | the workflow's steps run on two short runs, and its fold on fabricated artifacts (`ci/test_twin_slices.sh`) |

## Running a plan

1. **Install the workflow** (once): `git mv vertical-lab/ci/twin-slices.yml .github/workflows/twin-slices.yml`.
2. **Wave 1**: Actions -> *twin round 6 slices* -> *Run workflow*, with the branch (`claude/twin-round6`), the plan
   (`out/twin6/slices/tier1.json`; for tier 1b, `out/twin6/slices/tier1b.json`, whose rows go to
   `out/twin6/runs/arms.slice-tier1b-<k>.jsonl`; for the others, `<experiment>.slice-<plan>-<k>.jsonl`) and
   `resume_run_id` empty. Every job of the plan gets a runner (or at most
   `max_parallel` at once).
3. **When it ends**, its last job has committed the rows to the branch (`out/twin6/runs/arms.slice-tier1-<k>.jsonl`,
   one file per job, the same file in every wave) with the event logs, each job's GP check and manifest, and
   `out/twin6/slices/tier1/status.md`, also on the run's summary page: the runs still waiting on a checkpoint.
4. **Wave 2, 3 ...**: run it again with the same branch and plan and `resume_run_id` set to the previous wave's run id
   (the number in its URL). Only the jobs with runs left start; each restores its checkpoints from the previous
   wave's `ckpt-tier1-<k>` artifact and carries those runs on first. Repeat until the status lists nothing.
5. **Fold** when the plan is done: `python -m twin.bench6 fold` (appends the slice files to `runs/arms.jsonl`, one row
   per run id, removes them and packs), then `python -m twin.bench6 status`.

A job that fails can be re-run from the run's page (*Re-run failed jobs*): it restores the same checkpoints, skips
the runs that already have rows on the branch, and the fold job runs again and merges what is new. Artifacts are
kept 90 days.

**What each job checks before it makes a row.** That `vertical-lab/twin` at the branch's head is the tree the plan was
made for (`twin_tree` in the plan: its time estimates and the GP check's reference belong to that engine), and that
this runner computes what the reference runner did: `python -m twin.gpcheck6` reruns the committed GP rows (the kernel
probe, the three short BOFN and pKGFN runs, and the two late runs from the committed day-300 checkpoints of the main
arm, `../checks/late/`) and the job stops on any difference. All of them run at once on the four vCPUs.

**The pin is `portable`, not `avx2`.** `TWIN_PIN=portable` is round 6's pin: `avx2`'s AVX2 kernels plus numpy's own
kernels capped at AVX2, MKL's CPU-independent branch and OpenBLAS's blocking fixed (twin/repro.py). `bench6 ids`
refuses any other pin, and under `avx2` alone round 5's rows differed between an EPYC 7763 and an EPYC 9V45, both CPUs
GitHub gives its 4-vCPU runners. The GP check on the engine before the batching matched the 9V45's reference on this
EPYC 7763 in every part (`../checks/gpcheck_7763_vs_ref_701dea1.json`).

## The plan

`python -m twin.bench6 plan tier1 --name tier1 --speed 9V45=1 --speed 7763=2.1` packs the runs left in tier 1 into jobs
by LPT (longest processing time first: each run, the longest first, to the job with the least estimated work so far)
on their estimated CPU seconds (`status`'s, `../left.md`), then simulates each job as `ids --hours 5.2` works through
it: four runs at a time, those carried over from a checkpoint first and then the longest first, a run still going at
5.2 hours carried on by the next wave, a run not started by then waiting for it. It takes the number of jobs (up to
20, a free organization's concurrent jobs, so that a wave runs at once) with the fewest waves at both speeds, then the
least wall-clock, then the fewest jobs. `--jobs N` sets the number instead.

The seconds are CPU seconds on the EPYC 9V45 that timed round 6. GitHub's 4-vCPU runners are not all the same CPU:
this job ran on an EPYC 7763, about 2.1 times slower per run for the same code (`../checks/batch.md`). A wave's jobs
can land on either, and a run carried over to the next wave may change CPU, which the check allows (every CPU that
passes it computes the same rows). The plan gives the waves and wall-clock for both.

**`tier1.json`**: 192 runs, 484 CPU-hours on a 9V45, in 16 jobs of 12 runs (2 of the automated lab's pKGFN at 8.9 h,
2 of its BOFN at 4.6 h, and 8 cheap runs: 30.3 CPU-hours a job).

| | On 9V45s | On 7763s (2.1x) |
|---|---|---|
| Waves | 2 | 4 |
| Wall-clock (each wave's jobs at once, 0.25 h of set-up and check a job) | 9.3 h | 19.6 h |
| Runner-hours | 150 | 313 |

Plus the time between a wave's end and the next dispatch. Expect something between the two columns. The plan's
`alternatives` give the same for 1-20 jobs: 13 jobs need the same waves and 0.7-1.4 h more; more than 16 gain nothing.

## Round 6d: where each plan runs (Sterling, 2026-12-09)

Decision 2 of round 6c (the decade) is option B split by where it runs (notes 15.4):

* **On GitHub Actions**, with this workflow: the grid (`tier1b.json`), the tiers (`tier2.json` ... `tier5.json`) and
  the decade's cheap arms (`decade.json`, ten years, 12 seeds, one wave). Tier 1b's 8 jobs and the decade's 12 run
  side by side within the 20 a wave can run at once. Give each dispatch its own `jobs` list: the workflow's
  concurrency group is the branch and `jobs`, so two dispatches with `jobs` empty would queue one behind the other.
  The exact commands are in the notes (16.6) and in round 6e's report on PR 427.
* **On BYU's supercomputer (ORC)**: the automated lab's two network decade plans, `decade_pkgfn3.json` and
  `decade_bofn3.json`, through `hpc/byu_rc/orc.sh` on `main` ([its README](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/hpc/byu_rc/README.md),
  section 2), which runs a plan's jobs as one Slurm job array, each task the steps of this workflow's slice job, and
  brings the rows back in the same layout. They are cut for its tasks (`bench6 plan ... --hours 23`), not for
  5.2-hour waves; a plan's `hours` sets only its estimates. Nothing was submitted, and nothing about the connection
  was changed.

### Round 6e: the same plans on round 6e's engine (Sterling, 2026-12-09)

Round 6e (notes 16) changed the engine under all eight plans and re-cut them on twin tree `4080d34` (commit
`8b998c7`): the consumables are sized from each lab's own use (still never running out), tier 2 gains `nocons`, and
the lab learns from cold melts (switch `cold`, on for every plan). For the two network decade plans nothing about how
they run on ORC changes: the same 3 jobs and 12 runs each, the same settings (`CONSTRAINT=zen3`, `TIME=24:00:00`,
`--hours 23`), the same steps below. What changed:

* **Their `twin_tree` is `4080d34`.** `submit`'s first call refuses unless the branch head's `vertical-lab/twin` is that
  tree, so submit both before anything in `twin/` changes, or re-cut them after (as before).
* **The GP check** each task runs first compares against round 6c's reference as re-written on round 6e's engine
  (`../checks/gpcheck_r6c.json`, notes 16.5), and against tier 1's and round 6b's, which round 6e left unchanged.
* **Their estimates are unchanged.** They price BOFN and pKGFN at tier 1's speed, a factor of 1, as before. Round 6e's
  factor is measured for the heuristic and the funnel only (notes 16.4) and is not applied. The consumables are planned
  on BOFN's and pKGFN's own measured use (`CONS_USE`, from tier 1's runs of each), and with `cold` on a run that reads
  a freeze melts alloys like it hotter, up to the induction module's 1,300 degC.

### What the two network decade plans need on ORC

Read from `main` at `4549479` (`hpc/README.md`, `hpc/byu_rc/README.md`, `orc.sh`, `twin_orc.py`,
`twin_slices.sbatch`). **Nothing in `twin_orc.py`, `orc.sh` or the batch script has to change to run them.** What
they need is settings, and three things nobody has checked yet:

| | What | Why |
|---|---|---|
| **CPU family** | `CONSTRAINT=zen3` (partition `m12`: 136 nodes of 128-core AMD Zen 3), on every submit of both plans | Zen 3 is the EPYC 7763's family: GitHub's runner CPU on which the GP check matched the reference in every part (`../checks/gpcheck_7763_vs_ref_701dea1.json`), and on which round 6c's reference was first written. On ORC it is untested: the first task's `gpcheck.json` says (`orc.sh status twin <plan>`). Its OS (RHEL 9) and glibc differ from the runners', which only the check can clear. Intel nodes (`m8` Haswell, `m9` Broadwell) are untested too; GitHub's Intel runners passed only under the accept rule (torch's BLAS and math probes differ, every run matches). One family for the whole plan keeps every run's checkpoint chain on it |
| **Wall time** | A run doesn't fit one task, and almost surely not one job: about 102-108 CPU-hours on the 9V45 (the plans' estimates; 115-129 at the 'high' late rate), so 214-227 h, 9 to 9.5 days, on a Zen 3 at the 7763's 2.1 times. It would fit one job only if `normal` on `m12` allowed about 11 days or more | The ORC README gives no limit for `normal` on the CPU partitions, only "up to 3 days" for the L40S, P100 and most preemption-only nodes, from matsci-opt-benchmarks and not re-checked. `sacctmgr -n show qos normal format=MaxWall` and `sinfo -p m12 -o '%P %l'` on a login node say (both read-only). The 2.1 is GitHub's 4-vCPU runner, two cores with two threads each; if ORC's 4 CPUs are whole cores, it is faster. Neither is measured on ORC |
| **Checkpoints** | The chain that is already there: `bench6 ids --hours $HOURS` stops each run at its next simulated day after `HOURS` and saves it to the job's worktree (`out/twin6/checkpoints/<run>.ckpt.xz`); the job's next task reruns the GP check on its own node and carries the runs on. At the default `TIME=24:00:00` (`HOURS=23`) that is about 10 tasks a job on Zen 3, 5 at the 9V45's speed (the plans' `expected`); a longer `TIME`, if the QOS allows it, means fewer tasks and GP checks | A carried-on run gives the row an unbroken one gives (notes, section 10; `gpcheck6 resume`). Keep `HOURS` at least an hour under `TIME` (orc.sh's default): the GP check comes first (11-15 min on a runner's 4 vCPUs, longer on a slower node), then the last simulated day and the save (a late day is about 2 CPU-minutes on the 9V45). Stay on `QOS=normal`, which isn't preempted: a run saves only at `HOURS`, so each preemption under `standby` loses up to a task's work. A checkpoint is 13 MB at day 300 and its GP nodes stop growing at 600 points, so it stays tens of MB; one a run, on the NFS home |
| **Memory** | `MEM=16G` for the four runs of a job, as on a runner | Not measured past two years. The GP state stops growing at 600 points (about day 560), but the event log and the stock records grow with the days |
| **Resubmitting** | `orc.sh submit twin <plan>` sends every job with runs left that isn't queued, so the chain moves by submitting again after each task. ORC's docs point to cron on a login node for that: one line a plan, with the plan's settings, removed once `status` shows nothing left | e.g. `17 */3 * * * bash -lc 'CONSTRAINT=zen3 bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/decade_pkgfn3.json' >> ~/vcl_hpc/logs/cron.log 2>&1`, and the same for `decade_bofn3.json`. A submit without `CONSTRAINT` could send a job's next task to another family |
| **The plan's commit** | `submit`'s first call fixes each plan to the branch head (`claude/twin-round6`) and refuses unless its `vertical-lab/twin` is the plan's `twin_tree`. After that, later pushes don't touch the plan's worktrees | So first-submit both plans before anything in `twin/` changes (`like6`/`tables6` for round 6c's rows, notes 14.11), or re-cut them after. Run them on ORC only, never also on Actions |
| **Rows back** | A row is written only when a run reaches day 3,652, so there are none for about ten days. Then, from an ORC session on the runner: `bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/decade_pkgfn3.json` (and `decade_bofn3.json`), which packs `stage/` on ORC, scrubs home paths and the username, and runs `ci/twin_slices.py fold`: rows to `out/twin6/runs/decade_pkgfn3.slice-decade_pkgfn3-<k>.jsonl` (one row a run id), event logs to `out/twin6/events/`, each job's GP check and manifest to `out/twin6/slices/decade_pkgfn3/job-<k>/`, and `status.md`. Then the `git add -f` it prints, a commit and a push to this branch | Once both plans have all 12 rows: `python -m twin.bench6 fold` appends the slice files to `runs/decade_pkgfn3.jsonl` and `runs/decade_bofn3.jsonl` (one row a run id), removes them and packs, as for any plan. A ten-year event log is committed with each row, as the workflow commits them |

**The steps, in an ORC session** (only Sterling can start one; `setup twin`, `submit twin` and `fetch twin` have not
run on ORC yet, so the first session is also their first test):

```bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
bash $ORC setup twin                                                        # once: Python 3.14.4, torch 2.15.0 CPU, the requirements
sacctmgr -n show qos normal format=MaxWall; sinfo -p m12 -o '%P %l'         # the wall-time limit (read-only)
CONSTRAINT=zen3 bash $ORC submit twin out/twin6/slices/decade_pkgfn3.json   # 3 tasks of 4 CPUs
CONSTRAINT=zen3 bash $ORC submit twin out/twin6/slices/decade_bofn3.json    # 3 more
bash $ORC status twin out/twin6/slices/decade_pkgfn3.json                   # after the first GP check: match, accepted, or stopped
```

then the cron lines above, and `fetch` from a later session. With both plans at once that is 6 tasks of 4 CPUs, 24
cores for about ten days plus the gaps between tasks (up to 3 hours with the cron line, plus the queue): about
5,400 core-hours at the plans' estimates (1,340 hours of 4-CPU tasks on Zen 3 at 2.1 times the 9V45, each task's
GP check included), about 6,200 at the 'high' late rate. The gaps hold no cores. Everything is simulated.

## Round 6f: every GP on all its rows, and where each plan runs (Sterling, 2026-12-09)

Round 6f (notes 17) turns on two switches for every plan: `uncap` (each GP keeps all its rows; before, a GP stopped
changing at 600 rows, 300-400 for a network's nodes) and `think` (a suggestion's computing time on a reference machine
is simulated time the lab waits). It also adds the SAAS comparison to the grid: `saas`, `saas_max` and `saas_bofn`.
Uncapped, the automated lab's GPs grow to thousands of rows, and its GP arms outgrow 5.2-hour waves:

* a five-year run takes about 37 CPU-hours with GP-BO, 175 with SAASBO, 726 with BOFN and 1,005 with pKGFN;
* a network run takes about 5 GB of memory at two years and 25 GB at five, past a hosted runner's 16 GB.

So each experiment is split by `bench6.heavy`. **Every GP arm of the automated lab (GP-BO, SAASBO, BOFN, pKGFN), and
every SAAS arm (SAASBO, BOFN-SAAS) in either lab, runs on ORC; the rest runs on Actions** (`bench6 plan ... --where
heavy` or `--where light`, `cut_r6c.sh`). The SAAS arms go to ORC even where they are small, because their NUTS draws
come from JAX, which the GP check doesn't cover. An ORC plan stays on one CPU family (`CONSTRAINT=zen3`). An Actions
run carried across waves may land on a 9V45, a 9V74 or a 7763, and nothing has shown that JAX's draws agree across
them. All 17 plans were cut on twin tree `619127a` (commit `54b34a1`), and
[`../checks/r6f/plans_check.py`](../checks/r6f/plans_check.py) checks them as round 6e's were checked ([`plans_check.json`](../checks/r6f/plans_check.json): 1,324 runs; [`budget.md`](../checks/r6f/budget.md) tabulates the plans). Each plan is
one side of its experiments' split, and every run of those experiments is in exactly one plan.

| Plan | Runs | CPU-hours (9V45) | Jobs | Hours a wave (Actions) or task (ORC, `HOURS`) | Waves or tasks (9V45 / 7763) | Where | `MEM` a task |
|---|---|---|---|---|---|---|---|
| [`tier1b.json`](tier1b.json) | 64 | 76 | 16 | 5.2 | 1 / 1 | Actions | - |
| [`tier2.json`](tier2.json) | 352 | 89 | 20 | 5.2 | 1 / 1 | Actions | - |
| [`tier3.json`](tier3.json) | 32 | 12 | 8 | 5.2 | 1 / 1 | Actions | - |
| [`tier4.json`](tier4.json) | 160 | 66 | 20 | 5.2 | 1 / 1 | Actions | - |
| [`tier5.json`](tier5.json) | 64 | 93 | 16 | 5.2 | 1 / 1 | Actions | - |
| [`decade.json`](decade.json) | 48 | 179 | 8 | 5.2 | 2 / 3 | Actions | - |
| [`saas.json`](saas.json) | 16 | 20 | 4 | 5.2 | 1 / 1 | Actions | - |
| [`tier1b_orc.json`](tier1b_orc.json) | 32 | 27,689 | 8 | 19 | 53 / 112 | ORC | 192G |
| [`tier2_orc.json`](tier2_orc.json) | 224 | 11,784 | 20 | 22 | 8 / 16 | ORC | 48G |
| [`tier3_orc.json`](tier3_orc.json) | 64 | 3,480 | 16 | 22 | 4 / 7 | ORC | 48G |
| [`tier4_orc.json`](tier4_orc.json) | 128 | 6,960 | 16 | 22 | 5 / 11 | ORC | 48G |
| [`tier5_orc.json`](tier5_orc.json) | 32 | 1,772 | 8 | 22 | 4 / 7 | ORC | 48G |
| [`saas_orc.json`](saas_orc.json) | 48 | 3,569 | 6 | 22 | 8 / 17 | ORC | 16G |
| [`saas_max.json`](saas_max.json) | 24 | 5,532 | 4 | 21 | 18 / 36 | ORC | 16G |
| [`saas_bofn.json`](saas_bofn.json) | 12 | 1,244 | 3 | 22 | 5 / 10 | ORC | 16G |
| [`decade_pkgfn3.json`](decade_pkgfn3.json) | 12 | 108,590 | 3 | 23 | 394 / 827 | ORC, not runnable as cut | - |
| [`decade_bofn3.json`](decade_bofn3.json) | 12 | 85,253 | 3 | 23 | 309 / 649 | ORC, not runnable as cut | - |
| **Actions** | **736** | **536** | **92** | | | | |
| **ORC** | **564** | **62,031** | **81** | | | | |
| **ORC, not runnable as cut** | **24** | **193,843** | **6** | | | | |

Waves and tasks run back to back, each job's next one carrying its runs on from their checkpoints. On ORC that means
**about 6 weeks of tasks for `tier1b_orc.json` at the 9V45's speed (53 tasks of 19 hours a job), and 13 weeks at the
7763's (112)**, plus queue time. The other ORC plans take 4-36 tasks. ORC's own speed isn't measured; `orc.sh status` shows the first task's
seconds a simulated day.

**The two network decade plans are not runnable as cut.** Uncapped, a run of either takes 7,100-9,000 CPU-hours: 309
to 394 tasks a job at the 9V45's speed, close to a year of tasks back to back. It would need about 100 GB of memory
by year ten. They are cut, as asked, so the numbers are on record. Don't submit them until Sterling has chosen what
to do (notes 17.11).

**What changes on ORC, beyond the round 6d table above:**

| | What | Why |
|---|---|---|
| **The environment** | Run `bash $ORC setup twin` again if it ran before round 6f | `out/twin6/requirements.txt` now pins JAX 0.9.2, jaxlib 0.9.2 and NumPyro 0.22.0 (with ml_dtypes, opt_einsum and multipledispatch), which SAASBO and BOFN-SAAS need. `setup twin` installs the file from the branch, so it picks them up |
| **`HOURS`, on every submit** | `HOURS=19` for `tier1b_orc.json`, `HOURS=22` for `tier2_orc.json` ... `tier5_orc.json`, `saas_orc.json` and `saas_bofn.json`, and `HOURS=21` for `saas_max.json`, each with `TIME=24:00:00` (the plans' `hours`) | orc.sh's default is `TIME` less an hour, and that hour must hold the GP check, loading the checkpoints, the last simulated day after `HOURS` and the save. Uncapped, the automated lab's late days are long. At five years a network's day is 1.1-1.5 hours of GP work on the reference machine (the last week of a five-year run in `twin/opt/think6_cost.py`), so 2.3-3.2 hours on Zen 3 at the 7763's 2.1 times. Its save takes about an hour on Zen 3 (below). A task that runs out of `TIME` mid-save loses its runs' whole task, and the next task does it again. At two years a network's day is 0.15-0.24 hours. SAASBO's chains are up to 0.5 hours (1 hour at `saas_max`'s 1 h), about one a day before the switch |
| **Memory** | `MEM=192G` for `tier1b_orc.json`, `MEM=48G` for `tier2_orc.json` ... `tier5_orc.json`, and the default 16G for `saas_orc.json`, `saas_max.json` and `saas_bofn.json` | A task runs its job's 4 runs at once, and they reach `HOURS` together, so they save together. A network run holds about 39 bytes for each output's rows squared, plus 0.6 GB (`../checks/r6f/ckpt_size.json`, the memory before each save). Its decisions peak at about 78 (`../saas/timings.md`, the `bench_mem` rows). Its save peaks at about 105, because `ckpt6.save` builds the whole pickle in memory and copies it once. That is about 6 GB a run at two years and 36 GB at five (`cost6f.json`'s rows), so about 25 and 145 GB a task. SAASBO's and GP-BO's one GP a campaign stays under 2,000 rows (under 1 GB a run). BOFN-SAAS in the conventional lab stays under 700 rows a node. Before round 6f's fix, each NUTS chain also kept about 220 MB of JAX's compiled programs (`../checks/r6f/jax_cache.json`), which would have outgrown any `MEM`. Slurm stops a task past its `MEM`, and the run then loses everything since its last checkpoint, so ask for the peak. Check that m12's nodes have it: `sinfo -p m12 -o '%P %m'` |
| **Checkpoints** | One a run in progress, in its job's worktree, deleted when the run ends | A checkpoint is the pickled twin with every GP's caches: about 33 bytes per output-row squared, 19 after xz (`../checks/r6f/ckpt_size.json`; at 1,500 rows a node of both campaigns, 1.4 GB, 0.8 GB on disk, xz 221 s on the 9V74). A five-year automated network run's is about 11 GB, 6 GB on disk; xz takes about 30 minutes on the 9V74 and an hour on Zen 3. `tier1b_orc.json`'s 32 runs come to about 200 GB on disk by their last task, plus a run's `.tmp` while it saves. A two-year network run's is about 1 GB. Check the quota of the file system the worktrees are on |
| **The family** | `CONSTRAINT=zen3`, as before | The GP check (round 6c's reference re-written on round 6f's engine) clears a CPU for the GP rows. It doesn't cover JAX: no SAAS run is in it. A SAASBO run's NUTS draws are reproducible on one CPU family under the pin (PR 552); keeping each plan on one family keeps each run's checkpoint chain on one |
| **Resubmitting** | One cron line a plan, as before, with the plan's `MEM` and `HOURS` | e.g. `17 */3 * * * bash -lc 'CONSTRAINT=zen3 MEM=192G HOURS=19 bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier1b_orc.json' >> ~/vcl_hpc/logs/cron.log 2>&1`. A submit without `MEM` gets 16G, and one without `HOURS` gets 23 |
| **The plan's commit** | As before: the first submit fixes each plan to the branch head, and refuses unless its `vertical-lab/twin` is `619127a` | First-submit every ORC plan before anything in `twin/` changes, or re-cut after |

**The steps, in an ORC session** (only Sterling can start one; nothing was submitted):

```bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
bash $ORC setup twin                                                                     # again: JAX and NumPyro
sacctmgr -n show qos normal format=MaxWall; sinfo -p m12 -o '%P %l %m'                   # wall time and memory a node (read-only)
CONSTRAINT=zen3 MEM=192G HOURS=19 bash $ORC submit twin out/twin6/slices/tier1b_orc.json # 8 tasks of 4 CPUs
for t in 2 3 4 5; do CONSTRAINT=zen3 MEM=48G HOURS=22 bash $ORC submit twin out/twin6/slices/tier${t}_orc.json; done
CONSTRAINT=zen3 HOURS=22 bash $ORC submit twin out/twin6/slices/saas_orc.json            # 6 tasks
CONSTRAINT=zen3 HOURS=21 bash $ORC submit twin out/twin6/slices/saas_max.json            # 4 tasks
CONSTRAINT=zen3 HOURS=22 bash $ORC submit twin out/twin6/slices/saas_bofn.json           # 3 tasks
bash $ORC status twin out/twin6/slices/tier1b_orc.json                                   # after the first GP check
```

then one cron line a plan, with its `MEM` and `HOURS`, and `fetch` from a later session as before. If everything
were submitted at once, it would be 81 tasks of 4 CPUs: 324 cores and 4.6 TB of memory (8 x 192 GB, 60 x 48 GB, 13 x
16 GB). That is about 62,000 CPU-hours at the plans' estimates (9V45), and more on Zen 3. `THROTTLE=k` holds a plan to
k tasks at a time (orc.sh). Everything is simulated.

## Round 6g: every GP bounded, and the ORC plans re-cut (Sterling, issue 557, 2026-12-09)

Round 6g (notes 18) adds one switch, `bound`, on for every plan: once a suggestion that refits a default GP would
take more than **0.5 h** on the reference machine (SAASBO's threshold), the GP fits on a fixed number of its rows,
chosen afresh at every fit: 2,408 for GP-BO's GP, and 1,650-2,400 for a network's node, depending on its outputs. So
the automated lab's GPs stop growing without end, and **the two network decade plans can run**:

* a ten-year run takes about 440 CPU-hours with BOFN and 650 with pKGFN (7,100 and 9,000 unbounded), and a five-year
  run 170 and 253 (726 and 1,005); GP-BO and SAASBO are unchanged to five years, because they first reach the bound
  in year six (`../checks/r6g/cost6g.md`);
* a bounded network run holds at most about 6 GB, and its checkpoint is 1.3-1.5 GB on disk at its largest
  (`../checks/r6g/timing.py`, the timing study's bounded save).

**Only the ORC plans are re-cut** (`cut_r6g.sh`), on twin tree `8a547b5` (commit `a4d66d4`), with a new one,
`bound_max` (the automated lab's BOFN at 0.25 h and 1 h instead of 0.5 h, 12 seeds each, five years). **The Actions
plans stay as round 6f cut them** (tree `619127a`, commit `54b34a1`), because they run from `claude/twin-round6` on
round 6f's tree, and none of their runs reaches a bound: the conventional lab's largest node has about 1,350 rows by
year ten. [`../checks/r6g/plans_check.py`](../checks/r6g/plans_check.py) checks every ORC plan against this branch's tree,
every Actions plan byte for byte against `claude/twin-round6`'s, and that every run of their experiments is in exactly
one plan ([`plans_check.json`](../checks/r6g/plans_check.json): 1,348 runs, ok).
[`../checks/r6g/budget.md`](../checks/r6g/budget.md) tabulates them.

| Plan | Runs | CPU-hours (9V45) | Round 6f's | Jobs | `HOURS` | Tasks a job (9V45 / 7763) | Round 6f's | `MEM` a task |
|---|---|---|---|---|---|---|---|---|
| [`tier1b_orc.json`](tier1b_orc.json) | 32 | 6,771 | 27,689 | 8 | 21 | 13 / 26 | 53 / 112 | 24G |
| [`tier2_orc.json`](tier2_orc.json) | 224 | 9,235 | 11,784 | 21 | 22 | 6 / 12 | 8 / 16 | 24G |
| [`tier3_orc.json`](tier3_orc.json) | 64 | 2,752 | 3,480 | 16 | 22 | 3 / 5 | 4 / 7 | 24G |
| [`tier4_orc.json`](tier4_orc.json) | 128 | 5,504 | 6,960 | 16 | 22 | 4 / 9 | 5 / 11 | 24G |
| [`tier5_orc.json`](tier5_orc.json) | 32 | 1,408 | 1,772 | 8 | 22 | 3 / 6 | 4 / 7 | 24G |
| [`saas_orc.json`](saas_orc.json) | 48 | 3,566 | 3,569 | 6 | 22 | 8 / 17 | 8 / 17 | 16G |
| [`saas_max.json`](saas_max.json) | 24 | 5,532 | 5,532 | 4 | 21 | 18 / 36 | 18 / 36 | 16G |
| [`saas_bofn.json`](saas_bofn.json) | 12 | 1,244 | 1,244 | 3 | 22 | 5 / 10 | 5 / 10 | 16G |
| [`bound_max.json`](bound_max.json) (new) | 24 | 4,331 | - | 6 | 20 | 12 / 25 | - | 48G |
| [`decade_pkgfn3.json`](decade_pkgfn3.json) | 12 | 7,824 | 108,590 | 3 | 21 | 32 / 66 | 394 / 827 | 32G |
| [`decade_bofn3.json`](decade_bofn3.json) | 12 | 5,252 | 85,253 | 3 | 21 | 21 / 44 | 309 / 649 | 32G |
| **ORC** | **612** | **53,420** | | **94** | | | | |

The decade networks are now the longest chains: 44 (BOFN) and 66 (pKGFN) tasks of 21 hours back to back on Zen 3,
about 39 and 58 days plus queue time. `tier1b_orc.json` is 26 tasks, about 23 days.

**What changes on ORC, beyond round 6f's table above:**

| | What | Why |
|---|---|---|
| **The branch, on every first submit** | Name it: `orc.sh submit twin PLAN claude/issue-557-20261209-2227` | `submit` defaults to `claude/twin-round6`, whose tree is round 6f's until this branch merges, so it would refuse these plans (`re-cut the plan on this engine first`). The first submit fixes a plan to the branch's head; the cron line's later submits carry on from there. Once merged, `claude/twin-round6` has the same tree, as long as nothing else in `twin/` changes |
| **A plan submitted before** | If any of these plans was first-submitted from round 6f's tree, move `~/vcl_hpc/twin6/<name>` and `~/vcl_hpc/twin6/.plans/<file>` aside first | Round 6g's plans have round 6f's names. `submit` keeps a plan it already knows to its first commit and ignores the branch, so it would carry on round 6f's unbounded runs |
| **`HOURS`** | 21 for `tier1b_orc.json` (19 in round 6f), the decade networks and `saas_max.json`; 22 for `tier2_orc.json` ... `tier5_orc.json`, `saas_orc.json` and `saas_bofn.json`; 20 for `bound_max.json`; `TIME=24:00:00` | Bounded, a network's late day is its decisions on the bound's rows (about 0.3 h on the reference machine) and, every few weeks, a refit of a node's outputs (up to 0.5 h, an hour at `bound_max`'s 1 h): up to about 2 h on Zen 3. Its save pickles 2-3 GB and xz's it in 3-5 minutes on the 9V45, about 10 on Zen 3 |
| **`MEM`** | 24G for the five- and two-year networks (192G and 48G in round 6f), 32G for the decade networks, 48G for `bound_max.json`, 16G for the SAAS plans | A task's 4 runs save together. A bounded network run peaks at about 4.6 GB at five years and 6 GB at ten (6.6 GB at `bound_max`'s 1 h), from the cost model's rows at 105 bytes for each output's rows squared plus 0.6 GB, with a quarter more. The timing study's bounded save, with every node at its bound in both campaigns, peaked at 8.2 GB |
| **Checkpoints** | 1.3-1.5 GB on disk for a bounded network run at its largest | About 50 GB for `tier1b_orc.json`'s 32 runs by their last task (about 200 GB unbounded) |

**The steps, in an ORC session** (only Sterling can start one; nothing was submitted):

```bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
B=claude/issue-557-20261209-2227
bash $ORC setup twin $B                                                   # round 6f's requirements; skip if built
sacctmgr -n show qos normal format=MaxWall; sinfo -p m12 -o '%P %l %m'    # wall time and memory a node (read-only)
CONSTRAINT=zen3 MEM=24G HOURS=21 bash $ORC submit twin out/twin6/slices/tier1b_orc.json $B     # 8 tasks of 4 CPUs
for t in 2 3 4 5; do CONSTRAINT=zen3 MEM=24G HOURS=22 bash $ORC submit twin out/twin6/slices/tier${t}_orc.json $B; done
CONSTRAINT=zen3 MEM=16G HOURS=22 bash $ORC submit twin out/twin6/slices/saas_orc.json $B       # 6 tasks
CONSTRAINT=zen3 MEM=16G HOURS=21 bash $ORC submit twin out/twin6/slices/saas_max.json $B       # 4 tasks
CONSTRAINT=zen3 MEM=16G HOURS=22 bash $ORC submit twin out/twin6/slices/saas_bofn.json $B      # 3 tasks
CONSTRAINT=zen3 MEM=48G HOURS=20 bash $ORC submit twin out/twin6/slices/bound_max.json $B      # 6 tasks
CONSTRAINT=zen3 MEM=32G HOURS=21 bash $ORC submit twin out/twin6/slices/decade_pkgfn3.json $B  # 3 tasks
CONSTRAINT=zen3 MEM=32G HOURS=21 bash $ORC submit twin out/twin6/slices/decade_bofn3.json $B   # 3 tasks
bash $ORC status twin out/twin6/slices/tier1b_orc.json                    # after the first GP check
```

then one cron line a plan, with its `MEM`, `HOURS` and the branch, e.g.

```
17 */3 * * * bash -lc 'CONSTRAINT=zen3 MEM=32G HOURS=21 bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/decade_bofn3.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1
```

and `fetch` from a later session, on this branch's checkout until it merges. Submitted all at once, that is 94 tasks
of 4 CPUs (376 cores) and about 2.3 TB of memory (69 x 24 GB, 13 x 16 GB, 6 x 48 GB, 6 x 32 GB), about 53,400
CPU-hours at the plans' estimates (9V45), more on Zen 3. `THROTTLE=k` holds a plan to k tasks at a time. Everything
is simulated.

## Issue 557: the SAASBO runs that stop in `TinySAAS._factor` (Sterling, 2026-12-25)

Nine SAASBO runs raise `LinAlgError` in `TinySAAS._factor` on round 6g's tree every time they run. Six were named in
the ORC report of 12 December: the automated lab's seeds 7 and 10 at all three thresholds. Three more appeared in the
fetch of 25 December: the automated lab's seed 14 and the conventional lab's seeds 4 and 6. Branch
`claude/issue-557-20261225-0158` fixes it on twin tree `bf8792c`: a matrix `np.linalg.cholesky` refuses is rebuilt
from direct differences, then jittered. A run that never needed that is unchanged
(`../checks/chol557/README.md`). `cut_saas_fix.py` cuts two plans for those runs on that tree, from day 0, each run
in its own experiment. They don't overlap, and neither has been submitted:

| Plan | Runs | CPU-hours (9V45) | Jobs | Waves 9V45 / Zen 3 | `HOURS` | `MEM` |
|---|---:|---:|---:|---:|---:|---:|
| [`saas_fix.json`](saas_fix.json) | 6 | 1,272 | 1 | 18 / 36 | 21 | 16G |
| [`saas_fix_more.json`](saas_fix_more.json) | 3 | 196 | 1 | 8 / 17 | 22 | 16G |

```bash
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_fix.json claude/issue-557-20261225-0158
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_fix_more.json claude/issue-557-20261225-0158
```

then a cron line each, as for the SAAS plans. Name the branch on the first submit. The old plans (`saas_orc`,
`saas_max`) keep running these runs on the old tree, where they fail again, so their jobs can't finish
(`../checks/chol557/README.md`, section 7). Everything is simulated.
