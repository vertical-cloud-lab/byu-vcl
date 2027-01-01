# PR 606's five-year campaign (formerly stage 2): reviewed, ready to start, not started (2027-01-01; simulated)

**Nothing here has been dispatched, and the workflow file is not installed.** Two independent reviews have reported
and their findings are fixed or listed ([`../y5/README.md`](../y5/README.md) section 9). The campaign's commit is
`66f60ebbd20d3b9f607271be5ca2d01557c28a7a` (`66f60eb`), after Sterling's answer of 2027-01-01. Standard BO and SAASBO both run in full. There is no MAP cut: every
run has `fast_map=0`. Every hosted `saasbo7` run and the first wave's automated `gpbo7_cal`, `gpbo7` and `gpbo7_score`
run alone on a runner with 14 GiB. approx1 tests `saasbo7` too ([`../y5/mem/mem_y5.md`](../y5/mem/mem_y5.md),
[`../y5/README.md`](../y5/README.md) section 8). Later commits change only documents and check records. The memory
checks of `2ef5ee4` passed and still hold. On 2027-01-01 Sterling chose the full version over five
years: "Go beyond a year (ideally closer to 3-5) and don't restrict budget." This folder now runs
that campaign on GitHub-hosted runners, and [`../y5/`](../y5/) holds the rest: profiles, speedups, the projection of
CPU and wall time, the measures, the approximation's check and the ORC package. Everything here is simulated.

| File | What it is |
|---|---|
| [`../../../../../ci/stage2_606.yml`](../../../../../ci/stage2_606.yml) | The workflow. To install it, copy it to `.github/workflows/stage2_606.yml` (the Claude app can't write there) |
| [`jobs_s2.py`](jobs_s2.py) | The job list, the packs, each run's arguments, the ledger, the summary and the stop rules |
| [`run_pack_s2.sh`](run_pack_s2.sh) | One job's work: restore each run, skip it if finished, otherwise run it and save it at the time limit |
| [`test_stage2.py`](test_stage2.py) | 10 tests of the above, without running the twin |
| [`../models606.py`](../models606.py) | The planners' fitted models, saved every 30 simulated days (`pilot606.py models=30`) |
| [`analysis_s2.md`](analysis_s2.md) | Year 1's analysis, fixed before any run, and kept as the day-365 readout |
| [`../y5/analysis/analysis_y5.md`](../y5/analysis/analysis_y5.md) | The measures at days 730, 1,096 and 1,826, the caps for misses and the seeds, fixed before any run |
| [`../y5/approx/approx_y5.py`](../y5/approx/approx_y5.py) | Reads the approximation's check (`approx1`) and says which `fit_max` to resume with |
| [`../y5/cost/costs_y5.md`](../y5/cost/costs_y5.md) | Each run's CPU and wall time to each readout (projected past day 365) |

## What runs

**One campaign to day 1,826.** Every method in both labs aims for five years from day 0 and is read at days 365, 730,
1,096 and 1,826 from the same runs. This replaces stages 2 to 5. No one-year runs are made, except the approximation's
check below. A run is `pilot606.py LAB POLICY SEED 1826 DIR`, with the planners' new noise handling and part 2's
recommendation rule (the defaults), named `LAB_POLICY_sSEED` (`LAB_POLICY_SCREEN_sSEED` for the screen cases). A
seed's runs share their start data, targets and keyed draws across methods, so the comparisons are paired by seed.
Nothing before day 365 depends on the horizon ([`../y5/horizon/`](../y5/horizon/)).

**Methods and seeds.** The full version has the twin's 12 methods (all but the authors' pKGFN), each with seeds 0 to 31
in both labs. The screen right and wrong (plan606.md section 4, formerly stage 5) runs `tiered`, `expert`, `gpbo7` and
`random_uniform` with `screen=right` and `screen=wrong`, seeds 0 to 15, both labs. The cheaper version keeps the 7 core
methods (both random searches, `tiered`, `expert`, `gpbo7`, `saasbo7`, `bofn7`).

**Where.** The conventional lab never has more than about 600 aluminum rows in five years, so all of it runs on hosted
runners. So do the automated lab's methods that fit no model at scale (`random_uniform`, `tiered`, `expert`) and
`random_filtered`. The automated lab's model-based planners from seed 2 on go to ORC ([`../y5/orc/`](../y5/orc/)):
their late decisions take minutes to hours on one core ([`../y5/cost/costs_y5.md`](../y5/cost/costs_y5.md)).

| Group | Runs (full / cheaper) | What | Where |
|---|---|---|---|
| `wave1` | 80 / 60 | seeds 0 and 1 of every method in both labs and of the screen cases | hosted |
| `conv` | 360 / 210 | the conventional lab's seeds 2 to 31 | hosted |
| `conv_screen` | 112 | the conventional lab's screen cases, seeds 2 to 15 | hosted |
| `auto` | 120 | the automated lab's `random_uniform`, `random_filtered`, `tiered`, `expert`, seeds 2 to 31 | hosted |
| `auto_screen` | 84 | the automated lab's screen cases of `tiered`, `expert`, `random_uniform`, seeds 2 to 15 | hosted |
| `approx1` | 256 | the approximation's check: one automated year, `fit_max=100` against `fit_max=0`, paired, for `gpbo7`, `gpbo7_cal`, `bofn7` and `saasbo7` (below) | hosted |
| `orc` | 268 / 118 | the automated lab's model-based planners, seeds 2 to 31, and its `gpbo7` screen cases, seeds 2 to 15 | ORC only |
| `selftest` | 2 | only when named: two 20-day runs, to try the machinery | hosted |

**What every five-year run gets.** `fast` from the dispatch (1 by default: fast606's cut for the lists with a fully
Bayesian model) and `fast_map=0` (since 2027-01-01: the MAP lists, `gpbo7` and `gpbo7_score`, on BoTorch's own path;
every run of every horizon, hosted and ORC); `prune=1` (prune606, exact; on ORC, BoTorch's pruning instead if the
timing test's full-size comparison finds a difference); `node_cap=0` (`pkgfn3_ga`'s network nodes keep every row, as every other
planner's models do); `fit_max=0` and `gate_rows=900` while the dispatch's `fit_max` is `gate`, then `fit_max=1000`
(fitcap606: the labeled approximation, inert while no model has more than 1,000 rows, which the conventional lab never
reaches) or `0`, as approx1 decides; `models=30`; `save_every=1`; and for seeds 0 and 1, `keep=120,240,365,730,1096`
(resumable states for checks on saved states; the finished day 1,826 is kept as the run's end). Each run pins its
options and commit at its first start (below). A run gets 6 GB of address space, or 8 GB for the fully Bayesian and
network planners, two runs a runner. It saves itself every hour and stops and saves at the job's `hours` (4.5).

## The gate and the approximation's check

`fit_max=1000` fits each model's hyperparameters (MAP or NUTS) on at most 1,000 keyed rows, while the model is still
conditioned on all of them ([`../../../../../twin/opt/fitcap606.py`](../../../../../twin/opt/fitcap606.py)). It is an
approximation and is labeled one. Before any run depends on it, `approx1` checks it over year 1 on paired seeds, with
the cap scaled down to 100 rows, so that by day 365 each fit sees the share of the rows that 1,000 leaves at year 5:
`gpbo7`, `gpbo7_cal`, `bofn7` and `saasbo7`, seeds 0 to 31 each (256 runs; first drafted at 150 rows with 16, 16 and
4 pairs, too few to pass even a harmless cap: `../y5/README.md` section 4), each with `fit_max=100` and with
`fit_max=0`. On B at day 365, capped minus exact, it passes if the one-sided 95 % lower bound is above -0.02 for each of
`gpbo7`, `gpbo7_cal` and `bofn7` (non-inferiority), shows harm if an upper bound is below -0.02, and is otherwise
inconclusive, which Sterling decides ([`../y5/approx/approx_y5.py`](../y5/approx/approx_y5.py)). `saasbo7` is read
on its own: if its pairs don't pass, it carries on with `fit_max=0` (`exact=saasbo7` in `tuning` beside
`fit_max=1000`), whatever the others' verdict.

Until it has been read, the dispatch's `fit_max` is `gate` (the default). Every five-year run, whatever its method and
lab, is then exact (`fit_max=0`) and stops and saves at the first day's boundary at which one of its planners' models,
or a quantity of the lab's own rows (what the protocol's recommendation and repeat fits use), has 900 rows
(`gate_rows=900`). In the automated lab that is about day 430 to 520 for the model-based planners, later for the others
(the review of 2027-01-01, finding 1: fitcap606 caps every fit in a process, the protocol's included). At about 3 to
4.3 new rows a day and refits at 10 % growth, every fit before the stop has under 1,000 rows. It waits there: it is
not planned again, and the summary counts it as held at the gate. Once approx1 has been read, resume with `tuning`
`fit_max=1000` if it passed, or `fit_max=0` if it showed harm. With `fit_max=0` the held runs carry on exact, and since
the cap never engaged before the gate, they are the exact planners from day 0. A capped fit in any run other than
approx1's while the dispatch says `gate` or `0` is stop rule 9.

## How to run it

1. **Install** `ci/stage2_606.yml` as `.github/workflows/stage2_606.yml` on `main`: it changed in `66f60eb` (the
   `exact=` option, and the notes on groups). `ci/checks606.yml` is unchanged since `2ef5ee4`.
2. **The memory checks** of `2ef5ee4` passed (run 53114042513) and hold at `66f60eb`: the engine and `pilot606.py` are
   unchanged ([`../y5/README.md`](../y5/README.md) section 8). Nothing to run.
3. **Selftest.** Inputs: `branch` as given, `groups=selftest`, `chain=4`, `release` empty,
   `runs="commit=66f60ebbd20d3b9f607271be5ca2d01557c28a7a"`, `tuning="hours=0.002 max_parallel=40 tests=0"`, the rest default (at 0.002 it stops
   and resumes several times, as on `b4b113d`). About half an hour. Its two 20-day runs stop after about a minute and are carried on by the chain's next
   dispatches, so the restores, the ledger and
   `gh workflow run` are tried before the campaign needs them. The last summary should show 2 finished runs, and the
   last dispatch should plan nothing and start nothing.
4. **The first set.** Inputs: `branch` as given, `version=full`, `groups=wave1,approx1`, `resume_run_id` empty,
   `chain=0`, `pin=off`, `fast=1`, `release=y5-606-data`,
   `runs="commit=66f60ebbd20d3b9f607271be5ca2d01557c28a7a"`, `tuning="hours=4.5 max_parallel=40 tests=1 fit_max=gate"`. 336 runs
   in 207 jobs (78 alone with 14 GiB), one dispatch of about 5 hours, with the tests job. It starts fresh: no
   `resume_run_id`, and not the saves of runs 53117259754 to 53129453063. The ledger keeps the commit and the groups
   for every later dispatch, so later dispatches leave `runs` empty unless they move it after a fix. With `gh`:
   `gh workflow run stage2_606.yml -f version=full -f groups=wave1,approx1 -f chain=0 -f pin=off -f fast=1 -f release=y5-606-data -f runs="commit=66f60ebbd20d3b9f607271be5ca2d01557c28a7a" -f tuning="hours=4.5 max_parallel=40 tests=1 fit_max=gate"`
5. **Read the verdict** (the dispatch summary, and `verdict.md` in its `stage2-ledger` artifact). If a stop rule
   holds, fix the fault, then dispatch the same groups again with `runs="fresh=NAME,... commit=SHA"` (or
   `fresh=failed`): the affected runs restart from day 0 on the fixed commit. A finding read and accepted is
   acknowledged with `runs=ack=NAME,...` instead.
6. **Everything else on hosted runners.** Inputs: `groups=all` (every hosted group; from then on a blank `groups`
   carries on the last dispatch's, which the ledger keeps; a blank one with no groups kept is refused, and so is a
   blank first dispatch), `resume_run_id` = the first
   set's dispatch, `chain=60`, the same `version`, `pin`, `fast` and `release`,
   `tuning="hours=4.5 max_parallel=40 tests=0 fit_max=gate"`. Each dispatch starts the next until nothing is left, a
   dispatch moves nothing on, or a stop rule holds. A chain of 60 runs about two weeks; a person restarts it with
   `resume_run_id` when it ends with runs left.
7. **Read approx1** when its 256 runs have finished (within the first few dispatches; `bofn7`'s year 1 takes about
   5 links):
   `python out/twin6/checks/pilot606/y5/approx/approx_y5.py collected_*.json` on the `stage2rec-*` artifacts of the
   dispatches that finished them. Then resume as in step 6 with `fit_max=1000` (passed) or `fit_max=0` (harm) in
   `tuning`, which releases the runs held at the gate; with `fit_max=1000`, add `exact=saasbo7` if the reading lists
   `saasbo7` under `exact` (its own pairs did not pass). If it is inconclusive or incomplete, the runs stay held while
   Sterling decides (more pairs, seeds 32-47, is the recommendation).
8. **ORC** ([`../y5/orc/`](../y5/orc/)), with Sterling's approval code: the timing test first, then the `orc` group
   (`python $S2/jobs_s2.py orc` lists its runs and arguments, under the same `S2_FIT_MAX`).

Every dispatch of a campaign must name the same version and pin. The ledger refuses another version, and
`run_pack_s2.sh` refuses another pin (pin-mismatch; to change a run's pin, restart it with `fresh=`).

- **One commit for the whole campaign.** Every job of every dispatch runs the branch's head as of the first
  dispatch's plan, which the ledger keeps. A push to the branch mid-campaign changes nothing, so a run's code never
  changes partway through, and both methods in a comparison run the same code. `runs=commit=SHA` moves the campaign
  to another commit, after a fix, and the ledger records when. It moves only runs restarted from day 0 (`fresh=`):
- **Each run is pinned** (the review of 2027-01-01, finding 8). At its first start, `pilot606.py` records the run's
  options and commit in `NAME.pin.json` and checks them at every resume. A link that would change them, say after a
  dispatch with `fast=0` or `commit=SHA`, exits 4 before the run moves, and the ledger marks the run refused and holds
  it where it was. A refusal holds the chain for a person (stop rule 1). Once the cause is fixed, the next dispatch
  plans the run again and resumes it from its save (the second review of 2027-01-01). The one change allowed is the
  gate's release to `fit_max=1000` or `0`. To move a run on deliberately, restart it with `fresh=`, or set
  `P606_REPIN=1`, which records the change in the pin.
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

Each run's directory is uploaded as artifact `stage2-NAME` after each job, and kept 90 days. When a run finishes,
fails or is held at the gate, the `publish` job adds its whole directory to the release named by `release` (for
example `y5-606-data`), in tar files under 2 GB, together with each dispatch's ledger and summary. A release does not
expire, so it outlasts the artifacts. A held run's save is in the release too, so a hold longer than 90 days (approx1
read late) loses nothing. The ledger then finds the artifact gone and holds the run for a person, who restores it
from the release by hand (the review of 2027-01-01, finding 10). `publish` is the only job with write access (`contents: write`) and it runs no code from the branch.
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
- for seeds 0 and 1, the states at days 120, 240, 365, 730 and 1,096 (resumable) and the finished twin at day
  1,826.

**Expected size over five years**, scaled from stage 0's artifacts (zipped) and this session's states: the decision
logs grow with the decisions (about 320 a year in the automated lab, 115 in the conventional one), the model
snapshots (61 of them) with the rows, and a kept state is 7 to 15 MB in year 1 (a finished twin 88 MB at day 365).

| Runs (full version) | Each, to day 1,826 | All |
|---|---|---|
| conventional lab, seeds 2+ (472) | 10 to 20 MB | 5 to 10 GB |
| conventional lab, seeds 0-1 (40, with the kept states) | 60 to 120 MB | 2.5 to 5 GB |
| automated lab, hosted methods, seeds 2+ (204) | 8 MB (`random_filtered` 40 to 130 MB with its models) | 3 to 8 GB |
| automated lab, seeds 0-1 (40, with the kept states) | 150 to 500 MB | 6 to 20 GB |
| `approx1` (256 one-year runs) | 25 to 40 MB | 7 to 11 GB |
| **Hosted total** | | **about 20 to 50 GB** |
| ORC (268, not kept here; [`../y5/orc/`](../y5/orc/)) | 0.2 to 0.5 GB (decision logs and model snapshots at up to 5,000 rows) | 50 to 130 GB |

The artifacts last 90 days; the release keeps finished runs for good, in tar files under 2 GB each.

## The first set, and the stop rules

**What it is.** The first dispatch (step 4): the first wave (seeds 0 and 1 of every method in both labs and of the
screen cases, 80 runs) and the approximation's check (256 one-year runs). Its first link takes every conventional run
and every automated run without a model well into its first year or past it, and every automated model-based run to
between day 250 and day 365, past where stage 0's faults showed up. These runs are part of the campaign, not extra:
the stopped ones carry on in the main chain.

**What would stop the rest.** Any one of these holds the chain until a person has read it
(`jobs_s2.py verdict`, in each dispatch's summary):

1. A run raised, was refused, went missing in two dispatches, could not be restored in two, or lost every save it
   had.
2. A model-based planner made no aluminum decision by day 200 in the automated lab, or by day 365 in the
   conventional one. Stage 0's runs made their first decision by days 103 to 141 and 61 to 239.
3. A finished run tested no new aluminum alloy (fault 1's sign), or its row can't be read.
4. A finished run of an arm with no old start (both random searches, `expert`) tested an alloy over the
   mineral-burden cap (fault 2's sign).
   - The other arms first make the old planner's start, which is not capped and is the same for all of them within a
     seed. In stage 0 every such run of a lab and seed tested the same over-cap designs (conventional seed 1: designs
     49, 54, 60 and 66), and the planners' own score gives them 0.
   - For those arms the rule holds only for over-cap designs that no other such run of the lab and seed tested, once
     another has finished (stage 2c has two such arms a seed). The old start's are listed as notes.
5. A run's peak address space passed 90 % of its cap (stage 0's highest was 88 % of 3.4 GB, an automated `gpbo7`;
   the caps are now 6 and 8 GB), or it needed more than 500 memory restarts (stage 0's most was 30 in a year).
6. A `NotPSDError` or a Python traceback appeared in a console log (fault 3's sign).
   - A speed-cut check that disagrees with BoTorch's own path is listed as a note, not a stop: it sends that
     acquisition back to BoTorch's path for good, so it can't change a pick. Stage 0's conventional `saasbo7` seeds 1
     and 6 had 15 and 2, and the full-year runs none.
7. A run's CPU passed twice its method's high end to the day it reached: year 1's price (`../plan/costs_s0.md`, along
   the full-year check's curve for the slow planners), then the five-year projection's high end
   ([`../y5/cost/costs_y5.md`](../y5/cost/costs_y5.md)), interpolated between readouts.
8. The tests job failed.
9. A run other than approx1's made a capped fit (`fit_max`) while the dispatch's `fit_max` was `gate` or `0`.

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

See [`../y5/cost/costs_y5.md`](../y5/cost/costs_y5.md) and [`../y5/README.md`](../y5/README.md): each method's CPU
and wall time to each readout, on a hosted runner, an ORC CPU node and an ORC GPU, marked measured or projected. In
short: every conventional run and every automated run without a model of its own reaches day 1,826 on hosted runners
within the chain's first two weeks or so; the automated model-based planners reach the gate there (about day 430 to
520) and wait, and their seeds 2 to 31 run on ORC.

**Year 1's wall time** (kept for reference; the one-year design, 2026-12-31): on hosted runners alone, simulated
dispatch by dispatch (`../plan/reprice_s0.py`, `simulate`), 3.6 to 5.1 days for the full version at 20 to 40 jobs at
once, 1.7 to 2.5 days for the cheaper one.
