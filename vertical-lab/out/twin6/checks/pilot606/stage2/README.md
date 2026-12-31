# PR 606 stage 2: ready, not started (2026-12-31; simulated)

**Stage 2 has not been approved and has not been started.** Sterling has approved stage 0 and the MS&T level only
(2026-12-30, 285 CPU-h on hosted runners). Nothing here has been dispatched, and the workflow file is not installed.
Approving stage 2 means choosing the version (full or cheaper) and the three settings in *Choices* below. Everything
here is simulated.

| File | What it is |
|---|---|
| [`../../../../../ci/stage2_606.yml`](../../../../../ci/stage2_606.yml) | The workflow. To install it, copy it to `.github/workflows/stage2_606.yml` (the Claude app can't write there) |
| [`jobs_s2.py`](jobs_s2.py) | The job list, the packs, each run's arguments, the ledger, the summary and the stop rules |
| [`run_pack_s2.sh`](run_pack_s2.sh) | One job's work: restore each run, skip it if finished, otherwise run it and save it at the time limit |
| [`test_stage2.py`](test_stage2.py) | 9 tests of the above, without running the twin |
| [`../models606.py`](../models606.py) | The planners' fitted models, saved every 30 simulated days (`pilot606.py models=30`) |
| [`analysis_s2.md`](analysis_s2.md) | The analysis, fixed before any stage-2 run |

## What runs

Year 1 (365 days) of each method in both labs, with the planners' new noise handling and part 2's recommendation
rule (the defaults, as in stage 0's `noise=fixed` rows). Runs are named `LAB_POLICY_sSEED`. A seed's runs share
their start data, targets and keyed draws across methods, so the comparisons are paired by seed.

| Version | Methods | Runs | CPU-h (`../plan/costs_s0.md`) |
|---|---|---|---|
| **full** | the twin's 12 (all but the authors' pKGFN) | 640 | 1,351 (719 to 2,935) |
| **cheaper** | 7 core ones: both random searches, `tiered`, `expert`, `gpbo7`, `saasbo7`, `bofn7` | 400 | 808 (454 to 1,384) |

Seeds: 0 to 31 of every method in the conventional lab; in the automated lab, 0 to 31 of the four methods in the main
comparisons (`gpbo7`, `bofn7`, `expert`, `random_filtered`) and 0 to 15 of the rest. Groups:

| Group | Runs (full / cheaper) | What |
|---|---|---|
| `wave1` | 48 / 28 | seeds 0 and 1 of every method in both labs: the first wave (below) |
| `stage2` | 336 / 196 | seeds 2 to 15 of every method in both labs |
| `stage2b` | 192 / 112 | the conventional lab's seeds 16 to 31 |
| `stage2c` | 64 / 64 | the automated lab's seeds 16 to 31 of the four main methods |
| `selftest` | 2 | only when named: two 20-day runs, to try the machinery |

Each run is `pilot606.py LAB POLICY SEED 365 DIR fast=1 models=30 [keep=120,240,365]`. It gets 3.5 GB of address
space, or 8 GB for the fully Bayesian and network planners. It saves itself every hour, and stops and saves at the
job's `hours` (4.5). Seeds 0 and 1 also keep their states at days 120, 240 and 365, for checks on saved states.

## How to run it, once approved

1. **Install** `ci/stage2_606.yml` as `.github/workflows/stage2_606.yml`.
2. **Selftest**: `groups=selftest`, `chain=4`, `tuning="hours=0.02 max_parallel=40 tests=0"`. This takes about half an
   hour. Its two 20-day runs stop after about a minute and are carried on by the chain's next dispatches, so the
   restores, the ledger and `gh workflow run` are tried before the campaign needs them. The last summary should
   show 2 finished runs, and the last dispatch should plan nothing and start nothing.
3. **The first wave**: `groups=wave1`, `chain=0`, `release=stage2-606-data`, plus the chosen `version`, `pin` and
   `fast`. It is one dispatch of about 5 hours. The tests job (about 2 CPU-h) runs with it.
4. **Read the wave's verdict** (the dispatch summary, and `verdict.md` in its `stage2-ledger` artifact). If a stop rule
   holds, fix the fault, then dispatch the wave again with `runs="fresh=NAME,... commit=SHA"` (or `fresh=failed`):
   the affected runs restart from day 0 on the fixed commit. A finding read and accepted is acknowledged with
   `runs=ack=NAME,...` instead.
5. **The rest**: groups empty (everything), `resume_run_id` set to the wave's dispatch, `chain=25`, and the same
   version, pin and release. The ledger skips the wave's finished runs and carries its stopped runs on with
   everything else. Each dispatch starts the next until nothing is left, until a dispatch moves nothing on, or until a
   stop rule holds.

Every dispatch of a campaign must name the same version and pin. The ledger refuses another version, and
`run_pack_s2.sh` refuses another pin (pin-mismatch; to change a run's pin, restart it with `fresh=`).

- **One commit for the whole campaign.** Every job of every dispatch runs the branch's head as of the first
  dispatch's plan, which the ledger keeps. A push to the branch mid-campaign changes nothing. `runs=commit=SHA`
  moves the campaign to another commit, after a fix, and the ledger records when.
- **Resuming by hand.** To resume a broken chain, dispatch again with `resume_run_id` set to the last dispatch that
  finished. A cancelled dispatch records nothing and starts nothing, so resume from the one before it.
- **Don't re-run a dispatch** whose `next` job already started the next one: two chains would run side by side.

## How it carries a run from dispatch to dispatch

- **Checkpoints.** A run saves every hour of wall time and at the job's `hours`, inside a simulated day if need be.
  A job that GitHub loses therefore costs at most an hour of that run. Each save also records the run's day
  (`NAME.status.json`, written whole), so a run whose job ended it from outside is carried on from its last save.
  A finished run's row is written last, whole, after the files that describe it.
- **Resuming.** Each dispatch reads the previous dispatch's ledger (artifact `stage2-ledger`). Each run restores from
  the dispatch whose artifact holds its newest directory (the ledger's `where`), not just the one before. So a run
  that a dispatch lost carries on from its last good save. If a run's directory can't be restored, it is never
  restarted from day 0 unseen. When the download keeps failing, the next dispatch tries the same save again, and a
  second failure stops the chain. When the artifact is gone (lost or expired), the next dispatch tries the save
  before it, never one from before a `fresh=` restart and never one already found gone. If no save is left, the run
  is held, and the chain stops until a person restarts it with `fresh=`. A pack uploads its records only if both of
  its run directories were uploaded. Otherwise its runs count as missing and keep their last good source.
- **Skipping finished runs.** A finished run is never planned again. If its directory turns up in a pack, it is
  skipped.
- **The summary counts every run of the campaign**, planned or not: finished, stopped and saved, failed (raised),
  refused (pin mismatch), could not restore, **missing** (planned, but nothing came back, which is what happened when
  GitHub lost a runner in stage 0), and not started. Runs that are not finished are listed by name. A run missing
  twice is a stop rule.
- **At most 256 jobs a dispatch** (GitHub's limit on a matrix), the runs with the most CPU left first. The rest wait
  for the next dispatch.
- **Tested here** (2026-12-31, this session's runner, with a stand-in for `gh` serving artifacts from a folder):
  - First version: two selftest runs stopped and saved; on a fresh directory they were restored and finished; one
    run's records were dropped to imitate a lost job, and the next dispatch carried it on from the older
    dispatch's save; a finished run was skipped; a fourth plan was empty.
  - After the review's fixes, with restores by artifact id: five dispatches carried the two runs to the end, each in
    a fresh directory. One run's newest artifact was deleted: the next dispatch recorded it as not restored and the
    one after carried it on from the save before. The final summary counted 2 finished, and no stop rule held.
  - Rows: both runs' rows matched the same runs made unbroken in every field but timings, options and the
    environment. So did a 60-day run killed from outside at day 15 (status at its last save) and then resumed.
  - The workflow itself can only be tried on GitHub, which the selftest in step 2 does. It passes `actionlint` (the
    shell checked by `shellcheck` too).

## What is kept, and how big it is

Each run's directory is uploaded as artifact `stage2-NAME` after each job, and kept 90 days. When a run finishes (or
fails), the `publish` job adds its whole directory to the release named by `release` (for example `stage2-606-data`),
in tar files under 2 GB, together with each dispatch's ledger and summary. A release does not expire, so it outlasts
the artifacts. `publish` is the only job with write access (`contents: write`) and it runs no code from the branch.
The same goes for `next`, the only job that can dispatch (`actions: write`).

A run's directory holds:

- its row, trace (every design, its lots, builds and tests, with the truth beside them, for scoring only),
  recommendations and confirmations;
- its memory and CPU log for every simulated day;
- the planners' decision logs (`logs_NAME/`, every decision's candidates and scores);
- the fitted models every 30 simulated days and at the end (`NAME.models.dDDD.pt.xz`: each model's class, state_dict
  and training data);
- the console log of every job it ran in, and the CPU model of each (`cpus.txt`);
- the speed cut's counters (`NAME.fast.jsonl`);
- for seeds 0 and 1, the states at days 120, 240 and 365.

**Expected size**, from stage 0's artifacts (zipped) and the model snapshots measured here:

| Runs | Each | Full version | Cheaper |
|---|---|---|---|
| automated model-based, seeds 2+ | 20 to 35 MB (decision logs dominate), plus 1 to 3 MB of models | 144 runs: 3.2 to 5.5 GB | 72: 1.5 to 2.7 GB |
| automated model-based, seeds 0-1 (with the kept states) | 80 to 120 MB | 16: 1.3 to 1.9 GB | 8: 0.6 to 1.0 GB |
| automated random searches, `tiered`, `expert` | 1.6 MB (45 MB for seeds 0-1) | 96: 0.5 GB | 96: 0.5 GB |
| conventional lab | 1.5 to 2 MB (25 MB for seeds 0-1) | 384: 1.3 GB | 224: 0.8 GB |
| **Total** | | **about 6 to 9 GB** | **about 3.5 to 5 GB** |

The model snapshots are small. A conventional `gpbo7` snapshot at day 150 was 16 KB, and an automated `gpbo7` one at
day 200 was 23 KB (12 to 44 rows a model). At the year's end, with about 400 rows, they should be about 0.2 MB, or a
few times that for BOFN's network of models. Taking snapshots leaves the run unchanged. A 150-day conventional `gpbo7`
run with a snapshot every 10 days (5 written, days 110 to 150, after its first fit) gave the same row as one without
any: every one of its 1,515 fields matched apart from the timings, the commit and the order in which the two BLAS
libraries were listed.

## The first wave

**What it is.** Seeds 0 and 1 of every method in both labs: 48 runs in the full version, 28 in the cheaper one. It is
one dispatch of about 5 hours. In the full version it costs about 59 CPU-h in its first link at the prices (70 at a run's
high end), out of about 121 to finish those 48 runs. The cheaper version's wave costs about 29 and 57. These runs are part of stage 2, not
extra: the wave's stopped runs carry on in the main chain. By the end of its first link, every run is finished or
past about day 300, which is past where stage 0's faults showed up.

**What would stop the rest.** Any one of these holds the chain until a person has read it
(`jobs_s2.py verdict`, in each dispatch's summary):

1. A run raised, was refused, went missing in two dispatches, could not be restored in two, or lost every save it
   had; or the tests job failed (rule 8).
2. A model-based planner made no aluminum decision by day 200 in the automated lab, or by the year's end in the
   conventional one. Stage 0's runs made their first decision by days 103 to 141 and 61 to 239.
3. A finished run tested no new aluminum alloy (fault 1's sign), or its row can't be read.
4. A finished run of an arm with no old start (both random searches, `expert`) tested an alloy over the
   mineral-burden cap (fault 2's sign).
   - The other arms first make the old planner's start, which is not capped and is the same for all of them within a
     seed. In stage 0 every such run of a lab and seed tested the same over-cap designs (conventional seed 1: designs
     49, 54, 60 and 66), and the planners' own score gives them 0.
   - For those arms the rule holds only for over-cap designs that no other such run of the lab and seed tested, once
     another has finished (stage 2c has two such arms a seed). The old start's are listed as notes.
5. A run's peak address space passed 90 % of its cap (stage 0's highest was 88 %, an automated `gpbo7`), or it needed
   more than 100 memory restarts (stage 0's most was 30).
6. A `NotPSDError` or a Python traceback appeared in a console log (fault 3's sign).
   - A speed-cut check that disagrees with BoTorch's own path is listed as a note, not a stop: it sends that
     acquisition back to BoTorch's path for good, so it can't change a pick. Stage 0's conventional `saasbo7` seeds 1
     and 6 had 15 and 2, and the full-year runs none.
7. A run's CPU passed twice its method's high end (`../plan/costs_s0.md`). For a stopped slow run past day 240, the
   year is projected from the full-year check's curve, interpolated between its days.

Once a person has read a finding and accepted it, the next dispatch's `runs=ack=NAME,...` acknowledges the rules that
the previous dispatch's verdict showed for that run, the ones the person read. The ledger keeps them, so they don't
stop later dispatches. A new rule for the same run still does, even one that turns up in the dispatch carrying the
ack.

## Reviewed before any run

An independent review of the workflow and its scripts (2026-12-31, read-only, run in this session) found the
problems below before anything ran. Each was checked against the code and fixed, with tests (`test_stage2.py`, now 9)
and the trials above. The same reviewer then checked the fixes and found three of them incomplete: a passing download
failure would have rewound a run, the fallback could pass a `fresh=` restart, and an acknowledgment could cover a
finding nobody had seen. It also found that rule 4 needed only one peer, that hours of 4.75 left no margin, and that
`chain` let leading zeros through. Those are fixed too, as the table says. By the reviewer's replay, stage 0's runs
that share a name with a stage-2 run would have stopped the chain 51 times under the old rules and not once under the
first fixes. The final rule 4 adds no stop on them. Checked here from their traces, every model-based run in stage 0
tested the same over-cap designs as the other model-based runs of its lab and seed:

| Finding | Fix |
|---|---|
| A run that its job ended from outside (the step limit) had no status of that link, so the ledger counted it missing and restarted it from day 0, or kept an older link's day | `pilot606.py` records the day at every save, written whole; the ledger also treats exit 3 as stopped |
| Stop rule 4 would have held for most model-based runs: the old start's over-cap designs, shared within a seed | the rule as above (arms with no old start; for the others only designs no other run of the seed tested) |
| Rule 7 projected the year with a step curve, up to 2.35 times too high just before days 300 and 330; rules 5 and 6 would have stopped on stage 0's normal runs | interpolated; 100 restarts; mismatches as notes |
| Cancelling a dispatch didn't stop the chain | `collect`, `publish` and `next` don't run after a cancel |
| A run whose artifact failed to upload, or expired, was stuck for good | records only with both directories uploaded; a passing failure retries the same save; a gone artifact falls back to the save before (never past a `fresh=` restart or to a save already found gone); with none left the run is held; a second failure stops |
| The selftest never tried the chain | it runs short links now (step 2) |
| Every job ran the branch's current head, so a push mid-campaign changed runs in flight | one commit for the campaign, kept in the ledger |
| `publish` downloaded each run by name, listing all artifacts each time, which could pass GITHUB_TOKEN's 1,000 calls an hour | one listing, then downloads by id, retried; restores find an artifact by name in one call |
| Acknowledgments lived only in the input | kept in the ledger, by rule, taken from the verdict the person read |
| Smaller ones: `chain` and `hours` unchecked; a `fresh=` run could fall past the 256-job cut; an empty record file crashed the ledger; `left` ignored `only=`; a run ended while writing its last files could count as done | checked (chain 0 to 60, no leading zeros; hours at most 4.5, leaving about 15 minutes of the step); fresh runs first; such files skipped; `only=` counted; the row written last |

## Choices, each with one recommendation

- **BOFN's kernel distances, computed centered: yes, and done** (commit `4e9aac1`, before any stage-2 run).
  `bofn7._rbf` now shifts both inputs by one mean row before computing |a|² + |b|² − 2a·b, as gpytorch's own `sq_dist`
  does for the GP being fitted. It is exact in algebra and costs nothing measurable (4.43 against 4.42 ms a call).
  Away from the origin it keeps the digits the old formula loses: 1e7 from it, the old formula's kernel is off by
  0.02 and the centered one by 1e-16. BOFN's explicit posterior then uses the same arithmetic as the model it was
  fitted with.
  - *Reason now:* the only cost, moving every run by round-off, is free before stage 2. No stage-2 row exists yet,
    and stage 0's rows are not pooled with stage 2's.
  - *What it does not do:* it does not fix fault 3 by itself. That fault came from a column stretched across millions
    of lengthscales, and the bounds rule fixes it at the source.
  - *Something it turned up:* stage 0's fault-3 test reproduced the old NotPSD failure only on some CPUs. On this
    runner's Intel Xeon Platinum 8573C it failed even on the old code. The test now checks the cause on any CPU, and
    the failure where it occurs.
  - `bofn7.CENTERED = False` restores stage 0's formula, for replays of its rows. Tests: `test_bofn7_centered.py` (5).
    These test files passed on this runner: `test_bofn7`, `test_mbs606`, `test_faults_s0`, `test_noisefix606` and
    `test_arms_s0`, 96 tests in all with the 5 new ones.
- **The numeric pin: off.** Pinned kernels make the automated lab's late decisions 2 to 5 times slower (priced at 3
  times), which would take the full version from about 1,351 to about 3,800 CPU-h (2,600 to 6,200 at 2 to 5 times;
  the automated lab is 1,208 of the 1,351), and the cheaper one from 808 to about 2,300.
  - Unpinned, a run's rows depend on the CPU models it ran on. Every comparison is across seeds, though, so that dependence acts like
    more seed-to-seed noise, not a bias: GitHub assigns machines to jobs regardless of method.
  - Each run records the CPU model of every job (`cpus.txt` and the row's timing segments), so a CPU effect can be
    checked afterwards. Stage 0 ran unpinned too.
- **The speed cut: on** (`fast=1`). The full-year check settled it.
  - With the cut, the automated `gpbo7_cal` year cost 1.82 CPU-h, against 25.81 for the pilot's same seed without
    it; its last 125 days cost 0.06 times as much.
  - It kept the picks wherever it was checked: the same tested designs, B and R in the cut-check pair to day 240, and
    all 31 decisions checked before that.
  - Since fault 5 it engages only for fully Bayesian models. Every acquisition checks itself against BoTorch's own
    path at its first call, and a disagreement sends it back to that path for good. The full-year runs had none;
    the summary lists any as notes.
  - Without it, `gpbo7_cal` and SAASBO would cost about ten times more in the automated lab.

## Wall time

On hosted runners alone, simulated dispatch by dispatch (`../plan/reprice_s0.py`, `simulate`):

- **Full version:** 3.6 to 5.1 days at 20 to 40 jobs at once. The finish is set by the longest run (an automated
  pKGFN at its high end, 74 CPU-h, 17 links).
- **Cheaper version:** 1.7 to 2.5 days.

Add the first wave (about 5 hours plus a person's reading), queue waits and reruns: **about a week for the full
version, 3 to 4 days for the cheaper one.** The default of 40 jobs at once leaves room for other work on the
organization's runners. Stage 0 reached 57.
