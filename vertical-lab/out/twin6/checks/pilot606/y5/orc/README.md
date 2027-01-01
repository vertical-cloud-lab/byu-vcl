# The five-year campaign's ORC package (simulated)

**Status (2027-01-01): written, not run.** Nothing here has been submitted. Every step below needs Sterling's
approval, because ORC jobs need his approval code, so this session ran none of them. All the twin's runs are
simulated, and every figure below is a projection until ORC's timing test measures it.

**Later on 2027-01-01 (Sterling's answer; campaign commit `66f60eb`).** Every run has `fast_map=0` (the MAP planners on
BoTorch's own path). The memory caps are raised (section 1). The timing test adds the prune comparison at full size
and `decide` its verdict (section 5, rule 2). approx1's reading may keep `saasbo7` exact (`FIT_EXACT=saasbo7` with
`submit 1000`).

What has been tested, on a GitHub runner:
- `bash -n` passes on every script;
- `orc606.sh submit`, run against a fake Slurm, sent 264 of the 288 runs and skipped the right 24: one finished, one
  queued, one held at the gate, one with 3 failed links, and 20 first-wave runs whose gate checkpoints weren't imported.
  Run again at the campaign's code with a run refused by its pin added
  ([`../checks/local/orc_fake/`](../checks/local/orc_fake/), script and output): `submit gate` sent 263 and skipped the
  right 25; `submit 1000` released the run held at the gate and still held the refused one;
- at `66f60eb`, against the same fake Slurm, with what reaches `sbatch` now logged
  ([`../checks/local/orc_fake/`](../checks/local/orc_fake/)). Without a prune verdict, `submit gate` sent 203 and
  held the 64 fully Bayesian runs besides the right 21. With the verdict `1` and `BIGMEM_PARTITION` set, it sent 263:
  `saasbo7` with 260G and `gpbo7_cal` with 132G on the big-memory partition, `gpbo7` with 68G and 8 threads, each with
  its spec and cap. With the verdict `0`, all 60 fully Bayesian specs had `prune=0` and no other did. This test found
  a fault in the first version of the big-memory change, which had broken the environment prefix that carries each
  run's spec to `sbatch`. It was fixed before the commit;
- `orc606.py runs`, `timing-tasks`, `pkgfn-tasks` and `decide` work (`decide` on synthetic segments recovered the
  speedups exactly, even with the one-thread segment stopped early);
- `kernels606.py cpu` runs at 1 and 2 threads (30-59 GFLOP/s on one thread of an EPYC 9V45);
- `orc_cost.py`, with and without measured speedups.

| File | What it does |
|---|---|
| [`orc606.sh`](orc606.sh) | the entry point: `limits`, `setup`, `timing`, `decide`, `submit`, `submit-pkgfn`, `status`, `pack`, and the runner-side `import` and `fetch` |
| [`run606.sbatch`](run606.sbatch) | one link of one run (70 h of running under `--time=72:00:00`) |
| [`timing606.sbatch`](timing606.sbatch) | one task of the timing test |
| [`kernels606.py`](kernels606.py) | float64 Cholesky, Cholesky inverse, solve and products at 500-4,500 rows, CPU at 1/4/8/16 threads, or GPU |
| [`pkgfn_msnt.sbatch`](pkgfn_msnt.sbatch) | one run of the authors' pKGFN at the MS&T level |
| [`orc606.py`](orc606.py) | the run list, the timing tasks, the threads rule (`decide`), and `status` |
| [`orc_cost.py`](orc_cost.py) → [`orc_cost.md`](orc_cost.md), [`orc_cost.json`](orc_cost.json) | core-hours, GPU-hours and calendar time by method |

## 1. What runs on ORC

| Part | Runs | From | Why here |
|---|---|---|---|
| the automated lab's 8 model-based planners, seeds 2-31 | 240 | day 0 | year 5 costs 80-5,900 CPU-hours a run; hosted runners would take years |
| screened `gpbo7` (right and wrong screen), seeds 2-15 | 28 | day 0 | as above |
| the first wave's tail: the same 8 planners and the screened `gpbo7`, seeds 0-1 | 20 | their gate checkpoint | they run on hosted runners to the gate (900 rows in a model, about day 470), then carry on here |
| the authors' pKGFN at the MS&T level (3 kappas × seeds 0-19) | 60 | start | a Python 3.9 environment, and 14-44 CPU-hours a run |
| the timing test | 58 tasks | | decides the threads for each method, and whether a GPU would pay |

Everything else runs on GitHub's hosted runners ([`../../stage2/README.md`](../../stage2/README.md)): the
conventional lab, the automated lab's random, tiered and expert planners, and seeds 0-1 up to the gate.

The ORC runs have the same names, options and seeds as the hosted ones (`stage2/jobs_s2.py`), so a seed's runs pair
across methods. The only per-run choices made here are:
- the thread count: one per method, the same for every run and link of that method;
- the memory cap (`orc606.py MEM_GB`, raised 2027-01-01: `saasbo7` 256 GB, `gpbo7_cal` 128 GB, the MAP lists 64 GB
  on BoTorch's own path, `gpbo7_ei` 32 GB, the network planners 16 GB; [`../mem/mem_y5.md`](../mem/mem_y5.md)). Runs
  needing `BIGMEM_GB` (128) or more go to `BIGMEM_PARTITION`/`BIGMEM_CONSTRAINT` when those are set. Check with
  `limits` that the default nodes take 260G, and set them if not. `$Y5/mem.json` raises a cap with no new commit.

## 2. Steps, in order (each one submitted only with Sterling's approval)

```bash
ORC=~/vcl_hpc/y5/66f60eb/tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/orc606.sh   # after setup
bash orc606.sh limits                 # read-only: QOS and partition limits, per-user caps, quota (section 3)
bash orc606.sh setup 66f60ebbd20d3b9f607271be5ca2d01557c28a7a   # the campaign's commit (y5/README.md section 8); login node; about 30 min
bash $ORC timing 1                    # kernels (CPU, then L40S and A100 if ORC has them) and 8 day-365 states
bash $ORC timing 2                    # once every state exists: 32 segments, 12 profiles, 4 prune comparisons (300G)
bash $ORC decide 1024                 # threads for each method and the prune verdict -> threads.json (section 5)
bash $ORC submit gate                 # the 268 runs from day 0, longest first; they stop at the gate (900 rows)
bash orc606.sh import <RUN_ID> <names>   # runner side: the hosted first wave's gate checkpoints -> ORC (held there)
# ... once approx1 has been read and Sterling has chosen fit_max (y5/README.md section 4):
bash $ORC submit 1000                 # or 0: all 288 runs carry on past the gate to day 1,826 (FIT_EXACT=saasbo7 if approx1 says so)
bash $ORC submit-pkgfn reduced        # the authors' pKGFN, 60 runs (section 6)
bash $ORC status                      # at any time; `orc606.sh fetch` on a runner brings everything back
```

`submit` can be run again at any time and is safe to repeat. It sends a link only for a run that isn't:
- finished,
- queued or running,
- held at the gate (while `fit_max` is `gate`),
- refused by its pin (`.refused` in its directory),
- or failed 3 times, whatever the reason;
- or fully Bayesian (`gpbo7_cal`, `saasbo7`) while the prune comparison has no verdict (section 5, rule 2).

**Each run is pinned** (the review of 2027-01-01, finding 8). At its first start a run records its options and commit
in `NAME.pin.json`. A link whose options or commit differ exits 4 before the run moves. The one exception is the gate's
release, to `fit_max` 1000 or 0. A refused link writes `.refused`, and `submit` leaves that run alone until a person has
read the console log and removed the file. Threads may differ from a hosted start, as the tails' do.

A link that stops and saves resubmits itself (`SELF_RESUBMIT=1`) if compute nodes can run `sbatch`. If they can't,
`submit` from the login node sends the next link, so run it at the start of each session.

## 3. ORC's job time limit, and the links built around it

- **Limits on record here:** the ORC session of 2026-12-25 recorded that QOS `normal` allows 7 days and partition
  `m12` (136 nodes of 128-core Zen 3, feature `zen3`) allows 3 days. `hpc/byu_rc/README.md` on `main` gives "up to
  3 days" for the L40S partition.
- **Nothing newer found:** a search of BYU's public pages on 2027-01-01 turned up no later figures. The public wiki
  is out of date (it still lists K80 and P100 GPUs).
- **`orc606.sh limits` reads the live values** (`sacctmgr show qos`, `sinfo`), including any per-user caps on cores
  or jobs. Run it first.
- **The link design:**
  - a link is 70 h of running (`pilot606.py hours=70`) under `--time=72:00:00`;
  - the run saves every hour of wall time, and stops itself at 70 h with exit code 3, inside a simulated day if need
    be;
  - the 2 h margin covers start-up, the last save of a large state, and slack;
  - if Slurm still ends a link, it loses at most the hour since the last save.
- **If the limit is shorter:** if `limits` shows `m12` below 3 days, set `LINK_H` to the limit minus 2 h. `submit`
  prints the partition's limit each time.
- **How many links:** at 16 threads, a mean `bofn7` or `pkgfn3_ga` run (about 486 wall hours) takes 7 links. At the
  high end, `pkgfn3_ga` (3,155 h) takes 46.
- **Queue waits add to calendar time.** Every link goes back into the queue. The calendars in section 4 leave these
  waits out.

## 4. Core-hours, GPU-hours and calendar time, by method (projected)

**Definitions.** Core-hours are cores held × wall hours. CPU-hours are one thread's.

**How the projection works.** One run's CPU-hours come from `../cost/costs_y5.json`: year 1 is measured, later
years are projected, and `fit_max=1000` applies past the gate. Since the review of 2027-01-01 (finding 4) it includes
the lab's own protocol fits: about 8 CPU-h of an automated run's five years with the cap. S(T), the speedup of T threads over one, follows
Amdahl's law from S(16) = 10 (7 at the high end). That is the draft's assumption, and the timing test replaces it
for each method. Full tables are in [`orc_cost.md`](orc_cost.md).

Year 5 for every method (288 runs):

| Method | Runs | Core-hours at 16 threads, mean (high) | at 1 thread | Longest run, wall hours at 16 threads (high) | GPU-hours if ported (high) |
|---|---|---|---|---|---|
| `gpbo7` | 64 | 102,042 (491,073) | 63,776 | 100 (480) | no port planned |
| `gpbo7_score` | 32 | 11,201 (39,801) | 7,000 | 22 (78) | no port planned |
| `gpbo7_ei` | 32 | 12,642 (45,285) | 7,901 | 25 (88) | no port planned |
| `gpbo7_cal` | 32 | 68,140 (191,169) | 42,587 | 133 (374) | no port planned |
| `saasbo7` | 32 | 133,693 (619,862) | 83,558 | 261 (1,211) | no port planned |
| `bofn7` | 32 | 248,372 (807,590) | 155,233 | 486 (1,578) | 6,209 (44,165) |
| `bofn7_noreuse` | 32 | 134,329 (437,722) | 83,955 | 263 (856) | 3,358 (23,938) |
| `pkgfn3_ga` | 32 | 248,372 (1,614,188) | 155,233 | 486 (3,155) | 6,209 (88,276) |
| **All** | 288 | **958,791 (4,246,690)** | **599,243** | | |

**The ~880,000 estimate on the PR (written by Claude Code for Sterling) checks out.** Year 5 for the 8 model-based methods, 30 seeds each, at 16 threads, from
`costs_y5.md`'s ORC column: 1,891 h × 16 cores × 30 seeds = **907,680 core-hours** (3,725,904 at the high end), with
the MAP planners on BoTorch's own path since 2027-01-01 (886,992 with the MAP cut).
- `orc_cost.py`'s own model gives 851,856 for the same runs, because it leaves out the engine and each link's
  restore and save.
- The whole ORC share is larger, 958,791 (916,790 with the MAP cut), because it adds the 28 screened runs and the 20
  first-wave tails.

**If approx1 finds harm** and every fit is exact, the planner's and the lab's protocol's alike, the same 288 runs need
**1,411,507 core-hours** at 16 threads (5,872,551 at the high end): 58 days at 1,024 cores (239 at the high end). The
methods without a model then grow as well. The automated lab's `random_filtered` needs 416 CPU-h (805), past a hosted
chain's sensible length, and `random_uniform` up to 173 (508): an upper bound, priced at `random_filtered`'s rows.
`orc_cost.md` has the table.

**Smaller campaigns.** Taking the network planners only to year 3 brings the total to **451,000** core-hours
(1,844,928 at the high end). Taking every method only to year 3 brings it to **176,574** (645,879).

**Many runs on few threads, or few runs on many?** Threads cost core-hours: at S(16) = 10, a 16-thread run holds 16
cores but goes only 10 times faster, so each core does 62% of a single-thread core's work. But the longest runs set
how soon the campaign can end. Calendar time for year 5, if the campaign holds C cores at once (mean, high end in
brackets; runs start longest first; queue waits left out):

| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours |
|---|---|---|---|---|---|
| 16 each | 78 d (346 d) | 40 d (174 d) | 20 d (132 d) | 20 d (132 d) | 958,791 |
| 8 each | 63 d (244 d) | 32 d (184 d) | 32 d (184 d) | 32 d (184 d) | 767,033 |
| 4 each | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 57 d (289 d) | 671,153 |
| 16 for the networks and SAASBO, 4 for the rest | 77 d (326 d) | 42 d (167 d) | 22 d (132 d) | 20 d (132 d) | 900,583 |

- **Realistic C:** about 1,024 cores at once, which is 6% of `m12`, is the planning figure, and 512 the cautious one.
  `limits` shows any per-user cap.
- **At 1,024 cores,** 8 threads for every run ends soonest (32 days) and also costs 20% fewer core-hours than 16
  threads (733k against 917k).
- **Past 2,048 cores,** the longest single run sets the end: 20 days at 16 threads. Extra cores no longer help.
- **This is what the threads rule decides** (section 5), from measured speedups. Giving the longest runs (networks,
  SAASBO) many threads and the many short runs few gives most of the calendar for fewer core-hours.
- **Networks to year 3:** 17 days at 1,024 cores (65 at the high end). **Every method to year 3:** 7 days (25).

**The timing test's own cost.** At the high end:
- day-365 states: about 180 CPU-hours (about 400 core-hours held at 16 threads);
- 20-day segments: about 2,100 core-hours;
- profiles: at most 4,600 core-hours (12 tasks × 16 cores × their 24 h limit);
- kernels: about 30 core-hours and 2 GPU-hours.

That totals under 7,200 core-hours, under 1% of the campaign.

**GPU-hours are 0 as the code stands.** No planner has a GPU path; only the SAASBO timing study's `saas6.py` has one
(JAX). The "if ported" column assumes the network planners' GP algebra moved to CUDA, at 25 times one thread (8 at
the high end), which is about 2.5 times 16 threads. That column is a what-if, not a plan. Section 5 says when a port
would be worth proposing.

## 5. The timing test (run first), and the rules written before it runs

**Phase 1** (`timing 1`):
- `kernels-cpu` on 16 Zen 3 cores, at 1, 4, 8 and 16 threads;
- `kernels-gpu` on one L40S, and on one A100 if ORC has them (the script reports "not available" otherwise);
- `state POLICY` for each of the 8 methods: seed 0 from day 0 to day 365 on 16 threads, with the campaign's own
  options, keeping its day-365 state. A state task that its 22 h limit ends resumes from its own save when
  submitted again.

**Phase 2** (`timing 2`):
- `segment POLICY T`: each day-365 state carried on for 20 simulated days at T = 1, 4, 8 and 16 threads, on the same
  node type, always holding 16 cores so that no neighbor shares the cores. This times each method's real decisions
  (300-600 rows at day 365).
- `prof KIND N T`: prof5y's acquisition parts for `gpbo7` (256 candidates on BoTorch's own path, as the campaign
  runs it) and `gpbo7_cal`, at 1,500, 2,500 and 4,500 rows, on 1 and 16 threads, timed by wall clock. These show how
  the speedup grows as models reach year 5's sizes, which the segments can't reach, and record each stage's memory.
- `prunecmp KIND N` (2027-01-01): `gpbo7_cal` and `saasbo7`, each grown from its day-365 state to 2,500 and 4,500 rows,
  one pick's acquisition with prune606 and every pruning also done by BoTorch's dense `prune_inferior_points`
  (`lean_check=1`), under `PRUNECMP_MEM` (300G) less 8 GB, 16 cores, up to 48 h.

**Rule 2, pruning at full size** (`orc606.py decide`, written before the test runs). The verdict is `1` if all four
`prunecmp` records checked every pruning and none kept other points, and `0` if any pruning differs. Under `0`, every
fully Bayesian run here uses BoTorch's pruning (`prune=0`). The verdict is `undecided` if a record is missing or a check
failed or was skipped. `decide` writes it to `threads.json` (`prune`, with the records' counts), and `submit` holds the
fully Bayesian runs until it is `1` or `0`. A person may write either after reading the records. `prune` is pinned, so
under `0` the first wave's four fully Bayesian tails are refused at the gate and held. Restart them from day 0, or
carry them on with `P606_REPIN=1`, recorded in their pins. prune606 matched BoTorch's pruning to about 1,400 rows, so
their runs to the gate are the same either way to floating point.

**Rule 1, threads** (`orc606.py decide`). For each method, S(T) = wall seconds per simulated day at one thread ÷ at T
threads, over the same simulated days for every T.
- The threads are chosen per group of methods, from {1, 4, 8, 16}, one T per group:
  - MAP-model `gpbo7`, `gpbo7_score` and `gpbo7_ei`;
  - `gpbo7_cal` and `saasbo7`;
  - the three network planners.
- The choice that ends ORC's campaign soonest at C cores (default 1,024) wins. Among choices that end within 10% of
  the soonest, the one with the fewest core-hours wins.
- Every run and link of a method then keeps that T.
- `orc_cost.py --timing threads.json` re-prices everything with the measured speedups, and those numbers replace
  the table above.
- The speedups assumed so far, 7-10× at 16 threads and 8-25× on a GPU, are only placeholders until the timing test
  measures them.
- **If the profiles disagree with the segments:** if S(16) at 4,500 rows comes out more than 1.5 times the
  segments' S(16), re-run `decide` with the profiles' figure for the affected methods, and record that it was
  done.

**Rule 2, a GPU.** Propose porting the network planners' GP algebra only if, in float64 at 2,500 rows or more, a GPU
runs Cholesky, solve and products at 3 or more times the 16-thread CPU's rate in the same test.
- **Even then, the port is a separate request:** new code, a check that its decisions match the CPU's (they will
  differ in the last bits, as a CPU model does, so it would be recorded like one), and Sterling's approval.
- **Expected outcome:** on FP64 peak figures (to be measured), an L40S (about 1.4 TFLOPS, 1/64 of its FP32) is
  about twice a 16-core Zen 3 slice (about 0.6-0.8), so it would likely fail this rule. An A100 (about 9.7) could
  pass for large matrices only.
- **The real gain would be smaller than the kernels suggest.** Part of each decision is Python and small matrix
  operations, which a GPU doesn't speed up.

**Threads and identical rows.** With the pin off (`TWIN_PIN=off`, as on the hosted runners), a run's rows can
differ in the last bits with the CPU model, and most likely with the thread count too. Hosted link chains already
change CPU model between links.
- **Fixed per method:** each method's T is the same for all its ORC runs, so its seeds are treated alike.
- **The first-wave tails change twice at the gate:** from hosted (one thread, any CPU) to ORC (T threads, Zen 3).
  `links.jsonl` records every link's CPU model and threads, and the summary has to flag it.

## 6. The authors' pKGFN at the MS&T level (60 runs)

**The code:**
- **Script:** digital-alloy-lab PR 656's `pkgfn_authors.py`, copied unchanged into
  `msnt/src/bofn-prelim/library-reference/` (blobs in `msnt/SOURCES.md`).
- **Authors' code:** `frazier-lab/partial_kgfn` at `501924b`, with PR 656's two-line `upstream.patch`, which passes
  the design `X` to their objective.
- **Environment:** the authors' own pins, Python 3.9, BoTorch 0.8.4, torch 2.0.1 CPU (`pkgfn39`, made by `setup`).

**The runs:**
- 3 kappas (0, 0.5, 1) × seeds 0-19, each with the $100k budget, one thread and 8 GB.
- The script saves its whole state after every step and resumes from it, so a run goes in 70 h links like the
  twin's, losing at most one step.
- A run that fails 3 times other than by the link's timeout waits for a person.

**Two search efforts:**
- **`reduced`:** PR 656's setting, the one its stored results used. Each KG search gets 2 restarts from 16 raw
  samples, each Thompson-sample maximizer 10 from 100. That is about 326 CPU-seconds a step, so 14-44 CPU-hours a
  run (one link each) and **850-2,700 core-hours for the 60**.
- **`authors`:** the authors' own 10·d restarts and 100·d raw samples (d = 7: 70 from 700) for every search, run one
  at a time. It takes at least 310 CPU-hours a run, so **at least 18,600 core-hours for the 60**, and each run spans
  at least 5 links (13 days or more at one thread).

**Recommendation:** run `reduced` for all 60 first (`submit-pkgfn reduced`, about a week of calendar time). It is
directly comparable with PR 656, and cheap. Then run `authors` for all 60 as well (`submit-pkgfn authors`). It is
what "the authors' pKGFN" means, and at 2% of the twin's campaign it is affordable. If that is too much, a spot check
of seeds 0-2 at kappa 1 (`submit-pkgfn authors 0-2 1`, at least 930 core-hours) measures what the cut loses.

## 7. What is kept, and where it goes

**Nothing is deleted.** Each run's directory (`~/vcl_hpc/y5/<c7>/runs/NAME/`) keeps:
- the rolling checkpoint and the kept states (days 120, 240, 365, 730 and 1,096 for seeds 0-1);
- the fitted models every 30 days (`models=30`);
- the decision logs, traces, memory logs, `links.jsonl`, and every link's console log.

Also kept:
- the timing test's results (`timing/`), `threads.json`, and Slurm's accounting (`sacct.txt`);
- pKGFN's results, checkpoints and logs.

**Bringing it back.** `pack` removes the home path and user name from every text file, and refuses to pack if one
still names them. `fetch` copies the tarball into `y5/orc/results/<stamp>/` on a runner: checkpoints and models go
to a release, and the rest is committed.

**Quota.** Home has 2 TiB and 2 million files, and `status` shows use. If a quota nears, move finished runs' model
saves to the group's storage rather than delete anything.

## 8. Risks and open points

- **Time limits:** the limits in section 3 come from the repo's notes, not a current ORC page. `limits` confirms them
  before anything is submitted.
- **Queue waits:** a 7-link `bofn7` run waits in the queue 7 times, so calendar time grows with ORC's load. Start the
  longest runs first, which `submit` does: the first wave's tails, then the network planners, SAASBO, `gpbo7_cal`
  and the MAP planners.
- **The high end:** `pkgfn3_ga` at its high end (3,153 h at 16 threads) alone sets a 131-day calendar. The timing
  test and year 1 of the hosted first wave will show which end is real. Taking the network planners to year 3
  (y5/README.md section 10) cuts this to 50 days.
- **The gate:** every ORC run stops at 900 rows until approx1 has been read. `submit 1000` (or `0`) is the one step
  that depends on the approx1 decision.
- **First-wave tails:** they depend on the hosted first wave reaching the gate and on `import`, and they change
  machine at the gate (section 5).
  - `import RUN_ID NAME` takes the dispatch that holds the run's last state: the ledger's `where` for that run
    (`stage2-ledger` artifact).
  - The state is the artifact `stage2-NAME`. A held run isn't planned again, so nothing refreshes that artifact, and
    it expires after GitHub's 90-day retention. Import within 90 days of the run reaching the gate.
