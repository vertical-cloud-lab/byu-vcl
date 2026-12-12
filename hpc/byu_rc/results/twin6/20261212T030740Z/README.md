# Twin round 6g on ORC: every checkpoint kept, the data measured and archived, and the memory limit (2026-12-12)

The ORC session of 12 December 2026, 03:07-09:07 UTC (issue 557). Everything is simulated.

Sterling's rule (2026-12-11, CLAUDE.md "ORC provenance and archiving", PR #562): ORC runs keep full
provenance and their intermediate data, and for round 6g that means **every checkpoint, not just the last**. A file
counts as kept only when a copy with a matching sha256 exists off ORC.

In short:

- **Every save is kept from the first one on** (none had been overwritten), by hard links that a 10-minute cron sweep
  makes and that each task makes at its start and end (section 1).
- **The round so far:** 1,506 files, 89.4 GB, of which 251 saves are 89.2 GB (06:18 UTC). **Forecast to its end: about
  0.47 TB of saves (0.32-0.85 TB), about 1,300 saves**, at the first wave's pace; 1.9-2.4 TB at the plans' own,
  which the first wave outran 4-8 times. Everything else is about 2 GB (section 2).
- **Packed:** 105 scrubbed bundles (89.3 GB) on ORC, a `PROVENANCE.json` per job and `MANIFEST.csv`; everything but
  the saves and event logs is in this directory (section 3). Box, OneDrive and Zenodo hold nothing yet: this session
  couldn't reach them ([`handoff.md`](handoff.md)).
- **Memory:** no change. No task came near 192G, and the second wave tracks the first (section 4).
- **ORC's archive area is 97 % full**, so the saves stay in home (sections 1 and 5).

## 1. Every save kept (`twin_keep.sh`)

`python -m twin.bench6 ids ... --hours H` saves a run still going at `H` to
`out/twin6/checkpoints/<run id>.ckpt.xz` in its job's worktree (`~/vcl_hpc/twin6/<plan>/jobs/job-<k>/vertical-lab`).
`twin/ckpt6.py` writes `<file>.tmp` and renames it over the last save, and bench6 deletes the file once the run's
row is written. So the next task's save would have replaced each save, and a run's last save would have gone when
the run finished.

Every save is now a new inode, so a hard link keeps it through the next save and the deletion at no cost in space.
`hpc/byu_rc/twin_keep.sh` links each save once to

    ~/vcl_hpc/twin6/<plan>/keep/ckpt/job-<k>/<run id>/<save time, UTC>.ckpt.xz

and appends its size and sha256 to `~/vcl_hpc/twin6/<plan>/keep/index.tsv`. It also copies each wave's `ids.log`
and `gpcheck.json` to `keep/logs/job-<k>/<wave>/`, because the job's next task rewrites them in place.

It runs in two places:

- **A cron sweep on the login node, every 10 minutes** (installed 03:20 UTC, line in [`cron.txt`](cron.txt)). This
  covers the 94 tasks that were already running, whose batch scripts Slurm copied when they were submitted, and any
  task that is requeued, which runs the script it was submitted with.
- **`twin_slices.sbatch`, at each task's start and in its exit trap**, from the next cron resubmit on. The cron lines
  run `~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh`, and that worktree is now at this branch's head, so every resubmit
  takes the new script. A failure there is logged and never stops the task.

No running task was restarted or cancelled.

**Superseded saves move to ORC's archive area.** `bound_max`'s first saves were 177-761 MB each, and the round makes
about 5,100 saves, so keeping every one in home would pass home's 2 TiB quota within days, and then no task could
save at all. So the sweep also moves each superseded save (one replaced by a newer save, or the last save of a run
that has finished: a kept file whose link count has dropped to 1) to

    /nobackup/archive/usr/<user>/vcl_hpc/twin6/<plan>/keep/ckpt/job-<k>/<run id>/<save time, UTC>.ckpt.xz

ORC's archive area: 20 TiB, never deleted automatically, not backed up. The copy is checked against the save's
recorded sha256 before the home copy is removed, at most 60 GB a sweep, and each move goes into
`keep/moved.tsv`. Home then holds only each run's live save, as it did before. If home passes 1,800 GB anyway, the
sweep stops keeping (a `.keep-paused` file in `~/vcl_hpc/twin6`) until it drops below again, so the round's own
saves always come first.

**No checkpoint had been overwritten.** At 03:09 UTC there was no checkpoint anywhere under `~/vcl_hpc/twin6`. The
first saves were `saas_max`'s, at 03:43-03:49 UTC, and the 03:50 sweep kept them. Earlier waves did lose their
`ids.log` and `gpcheck.json`: the tasks that were OOM-killed or refused by `m12-2-25` on 11 December were
resubmitted into the same job directories. Both are in those tasks' Slurm logs, which are kept: bench6's output is
`tee`d there, and so is the GP check's one-line verdict.

## 2. What the round makes

**Measured at 06:18 UTC on 12 December**, when the full pack took its inventory: every file the eleven plans have made
outside their worktrees, 1,506 files and 89.4 GB, of which 89.2 GB is 251 saves ([`measure.json`](measure.json),
[`inventory.json`](inventory.json)). A save counts once however many links it has.

| Plan | Runs | Finished | Saves so far | Saves (MB) | Rows (MB) | Event logs (MB) | SAAS timing rows (MB) | Logs and records (MB) | All (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `bound_max` | 24 | 0 | 24 | 9,534.6 | 0.0 | 0.0 | 0.0 | 0.4 | 9,535.0 |
| `decade_bofn3` | 12 | 0 | 12 | 5,466.2 | 0.0 | 0.0 | 0.0 | 0.2 | 5,466.4 |
| `decade_pkgfn3` | 12 | 0 | 12 | 4,840.9 | 0.0 | 0.0 | 0.0 | 0.2 | 4,841.1 |
| `saas_bofn` | 12 | 2 | 10 | 4,129.5 | 0.7 | 0.4 | 18.2 | 1.2 | 4,150.0 |
| `saas_max` | 24 | 0 | 14 | 171.7 | 0.0 | 0.0 | 39.1 | 0.3 | 211.1 |
| `saas_orc` | 48 | 10 | 21 | 321.8 | 6.9 | 8.8 | 43.0 | 16.1 | 396.5 |
| `tier1b_orc` | 32 | 0 | 21 | 8,203.5 | 0.0 | 0.0 | 0.0 | 0.6 | 8,204.0 |
| `tier2_orc` | 224 | 28 | 39 | 15,297.8 | 7.6 | 14.4 | 0.0 | 10.7 | 15,330.5 |
| `tier3_orc` | 64 | 10 | 46 | 19,116.5 | 3.2 | 9.0 | 0.0 | 13.1 | 19,141.8 |
| `tier4_orc` | 128 | 6 | 27 | 11,874.6 | 2.1 | 5.2 | 0.0 | 0.9 | 11,882.8 |
| `tier5_orc` | 32 | 4 | 25 | 10,264.5 | 1.5 | 4.3 | 0.0 | 6.2 | 10,276.4 |
| **All 11** | **612** | **60** | **251** | **89,221.6** | **22.1** | **42.0** | **100.2** | **49.9** | **89,435.7** |

The job worktrees aren't in this: they're the repository at the plan's commit, about 2.0 GB and 5,100 files each,
190 GB for the 94 jobs, and can be checked out again. Every plan's first wave has saved, except tasks that were
resubmitted later on 11 December, which save between now and about 13:30 UTC (in `tier1b_orc`, `tier2_orc`,
`tier3_orc` and `tier4_orc`).

**Forecast, every save to the round's end** ([`forecast.json`](forecast.json)). `cap` sizes, in GB; `line` sizes add
11-26 %:

| Plan | Waves a run (plans' model) | First saves: day | First saves: MB | Saves: plans' model | Saves by pace, k = 1 / 1.5 / 2 | GB: plans' model | GB by pace, k = 1 / 1.5 / 2 | Rows, logs etc., GB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bound_max` | 14-25 | 579-792 | 177-761 | 444 | 52 / 99 / 179 | 276 | 27 / 55 / 103 | 0.0 |
| `decade_bofn3` | 44-44 | 598-772 | 334-531 | 528 | 62 / 156 / 380 | 241 | 28 / 71 / 173 | 0.0 |
| `decade_pkgfn3` | 66-66 | 594-853 | 232-494 | 780 | 59 / 148 / 358 | 315 | 24 / 60 / 144 | 0.0 |
| `saas_bofn` | 10-10 | 836-1727 | 352-468 | 100 | 11 / 16 / 18 | 41 | 5 / 7 / 7 | 0.1 |
| `saas_max` | 10-36 | 383-809 | 11-16 | 552 | 77 / 168 / 342 | 12 | 1 / 3 / 7 | 0.6 |
| `saas_orc` | 1-17 | 243-1534 | 8-29 | 302 | 75 / 149 / 293 | 7 | 1 / 3 / 7 | 0.5 |
| `tier1b_orc` | 17-26 | 553-890 | 211-566 | 672 | 69 / 133 / 240 | 261 | 27 / 52 / 94 | 0.0 |
| `tier2_orc` | 3-5 | 325-724 | 68-556 | 700 | 212 / 231 / 275 | 356 | 100 / 105 / 118 | 0.2 |
| `tier3_orc` | 3-5 | 557-717 | 213-578 | 216 | 54 / 54 / 54 | 93 | 22 / 22 / 22 | 0.1 |
| `tier4_orc` | 3-5 | 400-711 | 123-578 | 482 | 122 / 138 / 154 | 295 | 74 / 77 / 80 | 0.2 |
| `tier5_orc` | 3-5 | 566-723 | 307-583 | 112 | 28 / 28 / 28 | 49 | 12 / 12 / 12 | 0.1 |
| **All 11** | | | | **4,888** | **821 / 1,320 / 2,321** | **1,946** | **321 / 467 / 768** | **2** |

So, for the storage decision: **about 0.47 TB of saves for the whole round, 0.32-0.77 TB for k = 1-2** (0.41-0.85 TB
with `line` sizes), about 1,300 saves. If the plans' own cost model held, it would be 1.9-2.4 TB and 4,900 saves, but
the first waves ran 4-8 times ahead of it (section 5). Everything that isn't a save comes to about 2 GB for the
round: rows, event logs, the SAAS arms' timing rows, logs and records. The rough guess was 100 GB to 1 TB.

The forecast should be redone after the second wave, whose saves land 21-22 h after the first (from about 01:00 UTC
on 13 December): a second save per run fixes each run's `k` and its size's growth instead of bracketing them.

How `hpc/byu_rc/twin_archive.py forecast` gets there:

- **How many saves.** A run needs `W = est_cpu_s x 2.1 / (HOURS - 0.25)` waves on the EPYC 7763 (the plan's own cost
  model) and is saved at the end of every wave but its last, `ceil(W) - 1` saves. Summed over the 612 runs of the
  eleven plans, that is 5,128 saves.
- **Where they fall.** A run's first save says how far one wave got: day `d1` of its horizon `H`. With the run's
  cumulative cost growing as `day^k`, `k = ln(1/W) / ln(d1/H)`, and its `s`-th save falls at day `H (s/W)^(1/k)`.
  A run not yet saved takes its arm's median `k` (an arm is a run id without its seed).
- **How big.** Two models that bracket it. `line`: each arm's straight line through its runs' first saves
  (`MB = a + b day`, `b >= 0`), which works because the runs of one wave reach different days. `prop`: each run's own
  first save scaled in proportion to the day (`MB = MB1 x d / d1`). `even` is `line` with each run's saves spread
  evenly in days instead, for reference.
- **The rest:** rows and event logs per finished run, the SAAS arms' timing rows per run-wave and the logs per
  task-wave, each scaled from what the round has made so far.

## 3. The archive

`hpc/byu_rc/twin_archive.py` (`inventory`, `measure`, `forecast`, `pack`):

- **`inventory`** lists every file a plan made: what git calls untracked, ignored or changed under each worktree's
  `vertical-lab/out` (rows, errors, event logs, saves, the SAAS arms' timing rows, the slice's `ids.log` and
  `gpcheck.json`), the saves and wave logs under `keep/`, the staged rows under `stage/`, and the tasks' Slurm logs.
  The worktrees themselves are the repo at the plan's commit, about 2 GB and 5,100 files each, and aren't packed.
- **`pack`** writes a `PROVENANCE.json` for each plan job, a bundle per job (`tar` + `zstd`, at most about 5 GB a
  bundle, split into parts past that), and `MANIFEST.csv` for the campaign.
- **`PROVENANCE.json`** holds the plan, job and run ids, the commit, branch and twin tree, the plan file's sha256, the
  cron line that submits it, the command, the environment lock's sha256 and files, every Slurm task (its job id,
  partition, node, CPU model, constraint, CPUs, memory asked, time limit, submit, start and end in UTC, state, exit
  code and `MaxRSS`), and every output with its size and sha256.
- **The environment lock** is in [`env/`](env): `conda list --explicit --md5` of `twin6`, `pip freeze --all` inside
  the image, `module -t list`, the image's sha256, its OS, glibc and git, Python, and Apptainer.
- **Scrubbing.** Every text file packed loses the home path (to `~`), the username, the user id and full hostnames.
  Every `.xz` file is decompressed and checked. A save's pickle holds the module paths of the worktree it ran in, so
  the username is in every save: `pack` replaces it with as many underscores, which keeps the pickle loadable,
  recompresses it at lzma preset 1 as `ckpt6` does, and records both hashes (`sha256` for the packed copy,
  `orc_sha256` for ORC's file). Tar headers carry no owner (uid and gid 0, no names). Every `PROVENANCE.json` has its
  string values checked for the home path, the username, the domain and the uid: sacct's state for a cancelled task
  reads `CANCELLED by <uid>`, which the first full pack copied into 82 of its 94 records before this check existed.
  Numbers in rows are data and are left alone, so a row can hold an integer that happens to equal the uid (two do).
  Short node names (`m12-1-23`) are kept, as provenance; full hostnames lose their domain. A scrubbed save was
  loaded with `ckpt6.load` inside the image, from its job's worktree.
- **Where the bundles are.** In `~/vcl_hpc/twin6-archive/<pack time>/bundles/` on ORC: home, not the archive area,
  whose Lustre filesystem was 97 % full on 12 December (section 1). `twin_pack.sbatch` makes each increment on a
  compute node; give it the earlier packs' `MANIFEST.csv` files in `AFTER` and it packs only what they don't hold.
- **What reached the repo.** This session had no way to copy a bundle off ORC except into this repository
  ([`handoff.md`](handoff.md)). So everything but the saves and the event logs is here: in
  [`small.tar.zst`](small.tar.zst), taken out of the bundles by `small.py` with each member's sha256 checked against
  `MANIFEST.csv` (the rows, errors, Slurm logs, wave and slice logs, staged rows, the SAAS arms' timing rows, and each
  job's `PROVENANCE.json`), and as plain files: `MANIFEST.csv`, [`provenance/`](provenance), [`env/`](env),
  `inventory.json`, `measure.json`, `forecast.json` and the memory readings. The saves and event logs are only on
  ORC. The event logs can be made again: the twin is deterministic, and each row holds its event log's sha256.

## 4. Memory: the cron lines stay at 192G

Last session's worry was that `decade_pkgfn3`, and maybe `tier1b_orc`, would pass 192G before their first save. It
extrapolated their growth of 3-8 GiB an hour in the first two hours. The growth didn't last. Each task's `MaxRSS`
(its batch step, from `sstat`; four runs a task), GiB:

| Plan | `MEM` | 10:43 UTC 11 Dec (about 3 h in) | 03:57 UTC 12 Dec (20 h in) | 04:20 UTC (20.5 h in) | First saves (UTC) |
|---|---|---|---|---|---|
| `decade_pkgfn3` | 96G | 58.9 / 60.4 | 67.3 / 75.5 | 67.3 / 75.5 | 05:01-05:07, day 594-853 |
| `decade_bofn3` | 96G | 46.6 / 50.2 | 51.3 / 55.0 | 51.3 / 55.0 | 05:01-05:07, day 598-772 |
| `tier1b_orc`, 64G tasks | 64G | 51.8 / 62.0 | 57.4 / 64.0 | 57.7 / 64.0 | 05:01-05:07, day 553-756 |
| `tier1b_orc`, 192G tasks | 192G | | 67.3 / 67.9 (16.7 h in) | 67.3 / 67.9 | about 08:30 |
| `bound_max` | 96G | 44.7 / 51.4 | 51.0 / 56.1 | 56.1 (one task left) | 03:43-04:40, day 579-792 |

Mean / largest over a plan's tasks. Every network task rose fast for about three hours and then flattened: from
03:57 to 04:20 none of `decade_pkgfn3`'s or `decade_bofn3`'s tasks grew at all. They saved at 63-76 GiB, well under
the 96G they ran with, and their resubmits ask for 192G.

The second wave starts where the first did, or lower. At 07:00 UTC:

| Plan | Second wave (192G) | First wave at the same age |
|---|---|---|
| `decade_pkgfn3` | 28.9-30.7 GiB at 0.9 h | 31.3 / 34.2 at 1 h |
| `decade_bofn3` | 23.6-31.9 at 0.8 h; 39.0 at 1.8 h | 28.3 / 31.3 at 1 h; 40.1 / 43.3 at 1.7 h |
| `tier1b_orc` | 32.4-37.9 at 0.7-1.7 h | 35.9 / 46.5 at 1 h; 48.1 / 62.0 at 1.7 h |
| `bound_max` | 30.6-35.9 at 1.6-2.6 h | 40.1 / 43.9 at 1.7 h; 43.2 / 50.3 at 2.2 h |
| `saas_max` (16G) | 6.5-7.8 at 1 h | 7.1 / 7.4 at 1 h |

(The first wave's figures are last session's readings, mean / largest.)

One first-wave task did run out of memory, at 64G: `tier1b_orc` job 1 (array task 16276301_1), whose `MaxRSS` had sat at
64.0 GiB for hours, was OOM-killed at 21.2 h (05:00 UTC), while its runs were saving. One of its four runs had saved
(day 695); the other three start their first wave again, at 192G. A save pickles and compresses the run's state in
memory, on top of what the run holds. Every other first-wave task that has ended completed (`tier2_orc` to
`tier5_orc` 40 at 64G, `bound_max` and the decade plans 12 at 96G), apart from the SAASBO runs that raise (section 5).

So the decision is no change: `decade_pkgfn3`'s and `tier1b_orc`'s cron lines stay at 192G, about 2.5 times what
their tasks have used. Raising them to the node's 512G (524,288 MB on `m12`) would hold a whole 128-CPU node for a
4-CPU task and wait for an empty node at every resubmit: two `bound_max` resubmits at 192G were already pending for
resources at 04:35. The readings are in [`memory/`](memory). If a second wave ever comes within reach of 192G, the
command is

    sed -i '/# twin6-decade_pkgfn3$/s/MEM=[0-9]*G/MEM=256G/' ~/vcl_hpc/r6g_cron_lines_sif.txt && bash ~/vcl_hpc/r6g_cron_set_sif.sh

## 5. Found on the way

- **ORC's archive area is full.** `/nobackup` (Lustre, `/nobackup/archive` and the cluster's scratch) was 97 % full
  on 12 December, with some of its storage targets at 99-100 %. A write there failed with "No space left on device"
  while our 20 TiB quota there was nearly unused, so the quota says nothing about whether a write will succeed. Saves
  stay in home for that reason (section 1).
- **The plans' cost model is 4-8 times too slow for the networks.** The decade runs reached day 594-853 of 3,652 in
  one 21 h wave, where the plans' 66 waves put the first save near day 220, and the runs that have finished used
  1-35 % of the CPU time their plans estimated (median 12-25 % for the network arms). Round 6g's notes said the
  model's pace wasn't recalibrated. So the round should finish sooner than its plans say, with fewer saves (section
  2). The SAAS arms may be the exception: NUTS gets much dearer as rows grow, until SAASBO's own switch.
- **Six SAASBO runs fail every time.** `r6c_vertical_parallel_saasbo_generous_s7` and `_s10`, at each of SAASBO's three
  thresholds (0.25 h and 1 h in `saas_max`, job 2; 0.5 h in `saas_orc`, jobs 2 and 3), raise
  `numpy.linalg.LinAlgError: Matrix is not positive definite` in `TinySAAS._factor` (`twin/opt/saas6.py`, line 590,
  from `policies3.propose`). The twin is deterministic and `twin_slices.sbatch` retries a run that raised, so each
  resubmit runs these from day 0 and fails again, and those three jobs can't finish. Not changed here: the fix
  belongs in the twin, whose tree the plans pin.
- **What a save holds.** `bound_max`'s largest first save (761 MB, 1,322 MB of pickle) is 94 % float64 arrays:
  44 arrays of 1-45 MB under the twin's own classes and 19 of GPyTorch's cached root decompositions
  (`RootLinearOperator`), up to 2,375 on a side, which is a bounded node's subset. A save made right after a
  posterior was cached holds those caches, and one made otherwise doesn't, which is much of why saves of one arm at
  the same day differ two- to four-fold (177-761 MB in `bound_max`'s 1 h arm). Dropping the caches before a save
  would shrink the saves a lot; that's a change to the twin, not made here.
- **Memory, not CPUs, limits how many network tasks fit on a node.** Each 4-CPU task holds 50-76 GiB, 12-19 GiB a
  run. Asking 192G for each, an `m12` node (512 GB, 128 CPUs) takes two such tasks, 8 of its CPUs; at the 96G the
  first wave ran with, five.

## 6. Not done, and how to resume

1. **Copy the bundles off ORC (Box, OneDrive) and make the Zenodo draft.** This session had neither upload link nor a
   way to send an artifact ([`handoff.md`](handoff.md) lists the four changes a person has to make). Still only on
   ORC: the 251 saves (89.2 GB), the 60 event logs (42.0 MB; 37 staged copies, 28 MB) and two rows files, all
   inside the 105 bundles (89.3 GB) in `~/vcl_hpc/twin6-archive/20261212T061351Z/bundles/`; `MANIFEST.csv` lists
   each with an empty `repo` column. A test copy of one bundle (1.93 GB) to a runner took 38 s, and its sha256 and
   all 16 members' matched `MANIFEST.csv`; the runner had 84 GB free, so the whole pack goes in two or three chunks.
   From a session with the links, for each bundle:

       scp orc:vcl_hpc/twin6-archive/20261212T061351Z/bundles/<bundle> /tmp/orc-out/
       sha256sum /tmp/orc-out/<bundle>      # against MANIFEST.csv's sha256 for bundles/<bundle>
       # upload to Box and OneDrive, fill MANIFEST.csv's box and onedrive columns, then delete it from the runner

   For Zenodo (everything but the saves fits one record), `age`-encrypt `small.tar.zst`, the event logs and the
   records to `ORC_DATA_AGE_RECIPIENT` and the transcript key, upload them as an artifact, and run the
   `orc-data.yml` caller in [`handoff.md`](handoff.md). The saves (0.3-0.9 TB by the end) are past Zenodo's 50 GB.
2. **Pack each new increment** after a wave's saves (the second wave from about 01:00 UTC on 13 December), on ORC:

       cd ~/vcl_hpc && sbatch -c 32 --mem=160G --export=ALL,AFTER="$HOME/vcl_hpc/twin6-archive/20261212T061351Z/MANIFEST.csv" \
           ~/vcl_hpc/orc-sif/hpc/byu_rc/twin_pack.sbatch

   Each pack's bundles hold scrubbed copies of the saves, so they double what the saves take in home: delete a
   pack's `bundles/` once every bundle has a verified copy off ORC (that is a deletion on ORC: ask Sterling first).
3. **Redo the forecast after the second wave**, which fixes each run's pace and size growth:

       python3 ~/vcl_hpc/orc-sif/hpc/byu_rc/twin_archive.py inventory /tmp/inv.json
       python3 ~/vcl_hpc/orc-sif/hpc/byu_rc/twin_archive.py forecast /tmp/inv.json > /tmp/fc.json

4. **Six SAASBO runs fail on every resubmit** (section 5). A fix belongs in `twin/opt/saas6.py` and a new twin tree.
   To count the failures so far: `cat ~/vcl_hpc/twin6/saas_*/jobs/job-*/vertical-lab/out/twin6/runs/*.errors.jsonl | wc -l`.
5. **The cron lines run from `~/vcl_hpc/orc-sif`**, a worktree now at this branch's head: the eleven plan lines and
   the keep sweep (`# twin6-keep`, every 10 minutes). Once #559 and this branch are merged:

       git -C ~/byu-vcl pull --ff-only
       sed -i 's#~/vcl_hpc/orc-sif/hpc/byu_rc/#~/byu-vcl/hpc/byu_rc/#' ~/vcl_hpc/r6g_cron_lines_sif.txt && bash ~/vcl_hpc/r6g_cron_set_sif.sh

6. **Watch memory and home.** OOM kills so far, and home's use (moves to the archive area start at 1,400 GB, keeping
   pauses at 1,800 GB):

       sacct -X -S 2026-12-12T00:00 -o JobID%16,JobName%22,State%14,ReqMem,MaxRSS,Elapsed | grep twin6 | grep OUT_OF
       orcquota | grep -A3 'USER HOME'; tail -20 ~/vcl_hpc/logs/keep.log

## 7. The data, and where each copy lives

From the full pack of 06:13-06:49 UTC ([`MANIFEST.csv`](MANIFEST.csv), one row per file and bundle, with both hashes and
every place a copy lives). Box, OneDrive and Zenodo hold nothing yet ([`handoff.md`](handoff.md)).

| What | Files | Size | sha256 | Copies | Only on ORC? |
|---|---:|---:|---|---|---|
| Plan files, commit, branch, image name | 44 | 0.4 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Save records (`keep/index.tsv`) | 11 | 67.7 kB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Saves (checkpoints), scrubbed | 251 | 89.22 GB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles) | **yes** |
| Slice logs (current wave) | 188 | 1.3 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Slurm logs | 263 | 0.9 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Staged rows and logs | 327 | 45.5 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst`, but for the staged event logs | 37 of 327 (the staged event logs) |
| Wave logs (`ids.log`, `gpcheck.json` per wave) | 230 | 1.7 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| `PROVENANCE.json`, one per job | 94 | 0.8 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Event logs (one per finished run) | 60 | 42.0 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles) | **yes** |
| SAAS arms' timing rows | 84 | 101.6 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Rows (finished runs' results) | 45 | 22.0 MB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst`, but for two files | 2 of 45 (two files the scrub check flagged, whose data can't be altered) |
| Errors (runs that raised) | 3 | 14.3 kB | each in `MANIFEST.csv` | ORC (the twin's directories, and the bundles); this repo, in `small.tar.zst` | no |
| Bundles (`tar.zst`, at most 5 GB) | 105 | 89.30 GB | each below | ORC: `~/vcl_hpc/twin6-archive/20261212T061351Z/bundles/` | **yes** |
| `MANIFEST.csv` | 1 | 0.6 MB | `46cf0a3c1f47e9fbef5a2db3c6c809fbb58ad0e01cef6f16b72b4447a360f37c` | this repo (ORC's copy is the same but for the `repo` column) | no |
| `forecast.json` | 1 | 18.7 kB | `abfcc9a11e508cb7d9975f2e5383bf0531a3d23772c607f9c8eb5f7a3a1c3178` | this repo; ORC | no |
| `inventory.json` | 1 | 0.6 MB | `0b305cd366f12669dca57660d6a946ead657dfd481fee334b47ea42470260c3f` | this repo; ORC | no |
| `measure.json` | 1 | 8.4 kB | `657f7223601574f4774051b5396d2d541ffceb304157527907f21fb2d3fbd4bc` | this repo; ORC | no |
| `small.tar.zst` | 1 | 6.5 MB | `c40e91de161d1111cb4501a6df65b150e7f76125786fc124502af131cc1b66b0` | this repo (made on the runner from the bundles) | no |
| `provenance/` | 94 | 0.8 MB | each in `SHA256SUMS` | this repo; ORC | no |
| `env/` | 8 | 4.7 kB | each in `SHA256SUMS` | this repo; ORC | no |
| `memory/` | 3 | 29.7 kB | each in `SHA256SUMS` | this repo; ORC | no |

<details><summary>Every bundle and its sha256</summary>

| Bundle | Size | sha256 |
|---|---:|---|
| `bound_max-job-1.20261212T061821Z.tar.zst` | 1.62 GB | `7d2815468fbb01f0ccbc5cd16e2e3b4240943cbb60d792ee01aa6b62ad5b04b2` |
| `bound_max-job-2.20261212T061821Z.tar.zst` | 1.42 GB | `c1b18fea8a62a52944fdb62373857a6647a4a5c286c2d24d7f8646ea078c0f99` |
| `bound_max-job-3.20261212T061821Z.tar.zst` | 1.46 GB | `fc4c1c343078196843b3fe338d398e46d86ad9c889b73e6a3c28c7feba419e09` |
| `bound_max-job-4.20261212T061821Z.tar.zst` | 1.77 GB | `a8c1cab4b19e9f4d35ebfc6324dbccf546623e973662c7fa27173aa29f156d7a` |
| `bound_max-job-5.20261212T061821Z.tar.zst` | 1.61 GB | `c87df198372d4acb6e588943e0a29054f6e7ef55933ccc1e456877dd72d94fc9` |
| `bound_max-job-6.20261212T061821Z.tar.zst` | 1.65 GB | `8444b13573c8d50a3e55fc612c5d1393bd27bc417c5fd882b156afd9c22fa8ca` |
| `bound_max-plan.20261212T061821Z.tar.zst` | 5.3 kB | `73a06766cfc858f8abd8acb9961495ec1c6a8c981c214605b8bb8ba4c21ea89b` |
| `decade_bofn3-job-1.20261212T061821Z.tar.zst` | 1.87 GB | `55cf9d7c649ea2fd3a45a4cc82bd627ff88194c490d679cc706908ca1a194ac0` |
| `decade_bofn3-job-2.20261212T061821Z.tar.zst` | 1.93 GB | `6ea8eeaa87fb5e076789dfeb6513ec6005bfeb5ee836798c651ba6ba80649e17` |
| `decade_bofn3-job-3.20261212T061821Z.tar.zst` | 1.67 GB | `bf3858480a62bc9ea786623ac4791718433e8c15b4d9b9f1a3b05732ea286356` |
| `decade_bofn3-plan.20261212T061821Z.tar.zst` | 4.3 kB | `c3fd10c978d01ff21f1558754f86502ea7f0a8587e99cd972df9bddfbaef72a1` |
| `decade_pkgfn3-job-1.20261212T061821Z.tar.zst` | 1.63 GB | `3ea1baf3189fee6870fc9ecf39c2ae829e4314f1b6bf3423062c35d7b22fcd46` |
| `decade_pkgfn3-job-2.20261212T061821Z.tar.zst` | 1.72 GB | `dea3f4d84b1c59f897926306f316e31d1fb9243ac770a430d8e59f186b605284` |
| `decade_pkgfn3-job-3.20261212T061821Z.tar.zst` | 1.50 GB | `26912da42004c49fa2460a5b09a47f6cc13e9f842919b4051761d1844ceef789` |
| `decade_pkgfn3-plan.20261212T061821Z.tar.zst` | 4.4 kB | `f95a17e94f980a0ddca744808b250becae07f37aaf8906eb25eeb5010888fa02` |
| `saas_bofn-job-1.20261212T061821Z.tar.zst` | 1.08 GB | `65e9e33383b92da256828e03a4b31a7f8280303e125f1b7dcd14b2aa2683f867` |
| `saas_bofn-job-2.20261212T061821Z.tar.zst` | 1.37 GB | `9e107bd38073f84c2f926e47ad0268eec68b8d0a4253998eca668f82069ac60a` |
| `saas_bofn-job-3.20261212T061821Z.tar.zst` | 1.68 GB | `876a80444a30714129e4109013d9a3d21f50fe7cb86139efe7fdc71515aabb2a` |
| `saas_bofn-plan.20261212T061821Z.tar.zst` | 4.1 kB | `aef48d8b57d289ac03f0d6acc666e801cc5de0885305631e5f5064c809de78f8` |
| `saas_max-job-1.20261212T061821Z.tar.zst` | 54.8 MB | `2d523dc63636837d5cd32796fd31b32afcd8903f761d89a3613ad0c6860b9288` |
| `saas_max-job-2.20261212T061821Z.tar.zst` | 23.2 MB | `89d0bae863c8e539433fda433817c63d0510483e3a4a3b24f95572a64c4f9fe4` |
| `saas_max-job-3.20261212T061821Z.tar.zst` | 46.5 MB | `f5477b33068028700c1581a1f702e9a83a037150ac81b27c49d9a7baf9d280be` |
| `saas_max-job-4.20261212T061821Z.tar.zst` | 49.4 MB | `907dda35746f8c45323087273541c22d93fc987936f83b9b34fb479d321d0fc7` |
| `saas_max-plan.20261212T061821Z.tar.zst` | 4.6 kB | `0c18e5a3aec8ea0cd57477708fe9428c6409696e55b790ed094e74be73b1e90b` |
| `saas_orc-job-1.20261212T061821Z.tar.zst` | 67.6 MB | `91e72ceaa26cb24c03c6365502d103d083b72d8d991d87c256927546f86314f0` |
| `saas_orc-job-2.20261212T061821Z.tar.zst` | 36.5 MB | `1dbbb5a56266e1d0873bcf9fe6934ee6f73843a1a7adcbadd195a751306977ea` |
| `saas_orc-job-3.20261212T061821Z.tar.zst` | 45.8 MB | `1ecd574a331ff758e538457c7704624bc52f8c5aec673af749403249766b1419` |
| `saas_orc-job-4.20261212T061821Z.tar.zst` | 53.4 MB | `791dca69d97788645c7ea9c233cdf84493038efdcd278b036ba0561a633410d5` |
| `saas_orc-job-5.20261212T061821Z.tar.zst` | 63.5 MB | `72b158e66a64adb59b90fca80c4a1b4360483049bc169038d0ca0b17ec097f5a` |
| `saas_orc-job-6.20261212T061821Z.tar.zst` | 77.4 MB | `2cd14056c76cc41670f55806ee8133f2e2dfdb06cbce306c5fe43341eba7e9b8` |
| `saas_orc-plan.20261212T061821Z.tar.zst` | 5.5 kB | `462f55c06f45e470515d20f789c898f9cff353d92fdc4eaebfb54db1145cfcaf` |
| `tier1b_orc-job-1.20261212T061821Z.tar.zst` | 330.4 MB | `a9fe2bce2602f2bc53cce34d8325885139c6a5831f57ecc12770ada41ae37cfd` |
| `tier1b_orc-job-2.20261212T061821Z.tar.zst` | 8.5 kB | `e4bec8ed2cb15ac70d83280f9ca0a51af602b894c51f9d07f9745dbb67f636a4` |
| `tier1b_orc-job-3.20261212T061821Z.tar.zst` | 1.61 GB | `eb9e8e591aa96ca9e667502153e0815910ce133131fdc6bc67606118acc3e5e1` |
| `tier1b_orc-job-4.20261212T061821Z.tar.zst` | 1.53 GB | `db3e883d905f4221325c66f099e61c3db6b7e9c6b55573520cec76cfaacb12b1` |
| `tier1b_orc-job-5.20261212T061821Z.tar.zst` | 1.60 GB | `e2d46f0c42d3673b2161cc5397996e866eaf166d4f1e3b5d158d9f5430678050` |
| `tier1b_orc-job-6.20261212T061821Z.tar.zst` | 1.47 GB | `0d4f98c7aa33f9b6d8dc19bfe04b01983fced72dae4def91a986a7a77d5f35ea` |
| `tier1b_orc-job-7.20261212T061821Z.tar.zst` | 8.5 kB | `67fa4bcd976126eaa0a70f1e5b459463d0ab344745215efa6f1f8f09b825cf3e` |
| `tier1b_orc-job-8.20261212T061821Z.tar.zst` | 1.66 GB | `c5dcd93efe757535a3e13411ef51eab50dbf7db81a582114588e6f19d90b0e21` |
| `tier1b_orc-plan.20261212T061821Z.tar.zst` | 5.2 kB | `f6f47d0f71219774278cf7f816369c6068920a89305a501c74dd7bac19c16e88` |
| `tier2_orc-job-1.20261212T061821Z.tar.zst` | 8.5 kB | `f8fc4c413f0c4119bb8fc5ecb48d8db43c8cbbabe7b839c293b3344dfd094725` |
| `tier2_orc-job-10.20261212T061821Z.tar.zst` | 1.65 GB | `8f1f72b5c5afb7b131b2c2034edc832039b228c916c917152da149baa56dd05a` |
| `tier2_orc-job-11.20261212T061821Z.tar.zst` | 1.25 GB | `124b2e6289f5ec37b8b0118824b8c2ef17530dd666863d7d8278585f5870d302` |
| `tier2_orc-job-12.20261212T061821Z.tar.zst` | 1.85 GB | `51ea04601db88fca924c6504c0289d690cd88f7084bce0aebdf8dcafa906f7bc` |
| `tier2_orc-job-13.20261212T061821Z.tar.zst` | 1.33 GB | `19106e40e7f7d5b8c6312aaa3f071fde070d47362585c38fda902c8f27d8abc9` |
| `tier2_orc-job-14.20261212T061821Z.tar.zst` | 1.31 GB | `99f73c8b7d260bf5eb37305b0f30bf0f1e0530eb6d407be9404b07a02eef58c7` |
| `tier2_orc-job-15.20261212T061821Z.tar.zst` | 1.43 GB | `e7bd62be6d88f641803d145056f0b884abf1057571a055f817f93dc346036931` |
| `tier2_orc-job-16.20261212T061821Z.tar.zst` | 851.7 MB | `9f036a6a8c6c8231c015e4d727cdfaaa6ee302e166c80140805886f35aaeaf89` |
| `tier2_orc-job-17.20261212T061821Z.tar.zst` | 1.13 GB | `cbce5a3eb4c58947d801bd0f928931ffe90eb96a5ebc4af9869b125697bfd92c` |
| `tier2_orc-job-18.20261212T061821Z.tar.zst` | 8.6 kB | `ab07c76042631eb6ac7a5b865f1d1351f04672ad0ad97d4525e08d921091f6fb` |
| `tier2_orc-job-19.20261212T061821Z.tar.zst` | 1.1 MB | `41c3ecdd8d27c94f9570b2b48aa00c11de0822dbfa93ed9279a82a0554427caa` |
| `tier2_orc-job-2.20261212T061821Z.tar.zst` | 1.53 GB | `6c535e0c435958542f12c3c8e1ae48c0281b0abd5de68e568dd95f7b33447019` |
| `tier2_orc-job-20.20261212T061821Z.tar.zst` | 8.7 kB | `795d38addc62f9bd12fb713dfe230a73cc59b7f4366420d0edeb166959c1cc05` |
| `tier2_orc-job-21.20261212T061821Z.tar.zst` | 1.46 GB | `af4ee152e01604817785cb7b7b943c9ce21ccfb44ea2d16521b6da0086088345` |
| `tier2_orc-job-3.20261212T061821Z.tar.zst` | 8.5 kB | `9b663041063c66706515e881ac148810cf117ac7b7532a5a62c8116a04b62471` |
| `tier2_orc-job-4.20261212T061821Z.tar.zst` | 0.8 MB | `48eb67847656836af7064eb702167545a173447238277feda4ca918606d26095` |
| `tier2_orc-job-5.20261212T061821Z.tar.zst` | 1.53 GB | `de0e4f228e1c0abdcd1b27fac993afc011ced842c60323c86c8d3ce33ed69df8` |
| `tier2_orc-job-6.20261212T061821Z.tar.zst` | 1.0 MB | `524f8c056d7d78a25cea75e8956532872f4f37d1c8869313f8328b15a26f4501` |
| `tier2_orc-job-7.20261212T061821Z.tar.zst` | 8.4 kB | `3af1736c7fc5df0c8e000119005ea428e7e1aee6517631d276af52bd9c755534` |
| `tier2_orc-job-8.20261212T061821Z.tar.zst` | 1.2 MB | `e3662689f3b50454f1aba0828838a4d0bf97c60ca7015d281e17b4f11db4bd9d` |
| `tier2_orc-job-9.20261212T061821Z.tar.zst` | 2.4 MB | `afab5a40538dc0ca7f425c5029519320f4121eee0ccbeecd447ac4979d2bfa9a` |
| `tier2_orc-plan.20261212T061821Z.tar.zst` | 8.4 kB | `1e802f81953704ea571876ec80e6748690c497183ac52169faa7a5e99d6d867a` |
| `tier3_orc-job-1.20261212T061821Z.tar.zst` | 8.4 kB | `35f7e2a4dcfe330aec80b775936d54fda7fcadb16b2d980b959fd6b58ef68a88` |
| `tier3_orc-job-10.20261212T061821Z.tar.zst` | 811.4 MB | `1397689bb19b965543693d0bea6c9fdc7a7c758b7fd8750d3a6224e43e254bbc` |
| `tier3_orc-job-11.20261212T061821Z.tar.zst` | 1.39 GB | `4b594e9b0034081d97ba1dc6e19ec5d02d5c89e288ff65439d831a173775ae11` |
| `tier3_orc-job-12.20261212T061821Z.tar.zst` | 975.7 MB | `7aef524efb0523cafc236976be456f707c7d7ba424a341bf0184832a10d1c1a6` |
| `tier3_orc-job-13.20261212T061821Z.tar.zst` | 802.5 MB | `c5d654eb99282e900d39c6d3b3ffc68f17dd70ac3b506ead335dbd3d82adacbe` |
| `tier3_orc-job-14.20261212T061821Z.tar.zst` | 1.66 GB | `0814bdfdff3a69a55cc7adee32ca8f72d20f24a3e87d969e62b6838e535aa3fa` |
| `tier3_orc-job-15.20261212T061821Z.tar.zst` | 1.58 GB | `fff3e6ae3a1633a652baceaeeb5bd7e6858801c114238345b045f6fd71c81e72` |
| `tier3_orc-job-16.20261212T061821Z.tar.zst` | 1.49 GB | `7e678fe5fa9d8f2f9ee8db898c99d5aeb0559f2dfaebd489c80a86a2e3c03730` |
| `tier3_orc-job-2.20261212T061821Z.tar.zst` | 1.63 GB | `9ff336ab7a60a346b4f6dc803b376ccd0e8a27525e2d6fe7814e869d4a29fd2b` |
| `tier3_orc-job-3.20261212T061821Z.tar.zst` | 1.68 GB | `71fc219b9588714578acd3ba6b35bdb53bc27d5f732af25cf08a4db97c652dca` |
| `tier3_orc-job-4.20261212T061821Z.tar.zst` | 8.3 kB | `9aea63839494598954818daef99bfb180e438fc4c44a10548d717aa21514c293` |
| `tier3_orc-job-5.20261212T061821Z.tar.zst` | 1.50 GB | `c853965f2ed48962a8c5e42ebdfa4370fbeda368266e9036a4c65e9a1592d5b0` |
| `tier3_orc-job-6.20261212T061821Z.tar.zst` | 1.94 GB | `3846d7d43e94aa4836ee777d35e06ebc7f2db7d4d4131564585fb16683f19db6` |
| `tier3_orc-job-7.20261212T061821Z.tar.zst` | 1.34 GB | `2c975bff79d11a4076c964bf6634951684817843cbd96136998d1e5ce4b8321c` |
| `tier3_orc-job-8.20261212T061821Z.tar.zst` | 1.53 GB | `1534bb5a109341c65a5300b46cc5335c92999d37827477970fef34bd64c2fa89` |
| `tier3_orc-job-9.20261212T061821Z.tar.zst` | 799.6 MB | `08c4db1783cc5687326ff5aa693195f565f321fca88c0748544c05f70712f82b` |
| `tier3_orc-plan.20261212T061821Z.tar.zst` | 6.9 kB | `2c57a6eb6988cc6ab8f8854cfd986b4d6eea13acf9a6eb1b9311ff99a62830a7` |
| `tier4_orc-job-1.20261212T061821Z.tar.zst` | 1.0 MB | `2f7189cd17e2dc87f1f134988837d1d4f3c6ffe799d99c8e595278fb49af2526` |
| `tier4_orc-job-10.20261212T061821Z.tar.zst` | 0.8 MB | `d8287387faa6c4057fc10ba823f23cd4012a209879f08f4d6afd5ea358be8ef9` |
| `tier4_orc-job-11.20261212T061821Z.tar.zst` | 1.47 GB | `fe39c1bc77150ec9ad96e2b09b333f49c9e99a6f1af9799d240f71ad16d69ebf` |
| `tier4_orc-job-12.20261212T061821Z.tar.zst` | 1.1 MB | `1f35aeb551b88e0d365dd163665aa028171bdd179e759341237641ddd8ceace2` |
| `tier4_orc-job-13.20261212T061821Z.tar.zst` | 8.4 kB | `ec9c54eb86b54ad7561f5e2c07ba31a4f1ba1e368e0145238f9659c31bece368` |
| `tier4_orc-job-14.20261212T061821Z.tar.zst` | 8.4 kB | `c7af4b5af232c911c7c24674ca33cef108ff78af450142409968ba50089ed605` |
| `tier4_orc-job-15.20261212T061821Z.tar.zst` | 1.92 GB | `c7fe9e2ed91f2f66ac0f2ae3d7dab7b1ccf411978140e5112fe647576252c3c9` |
| `tier4_orc-job-16.20261212T061821Z.tar.zst` | 1.49 GB | `c1f7a1e0aaec35e763d1c6df2d77261f2a82eab1fb9365551504d1262ed577f3` |
| `tier4_orc-job-2.20261212T061821Z.tar.zst` | 0.7 MB | `2a79ff874276838f420826a544a40ecf1fdf860c54e671f2ffb36da14ce4b040` |
| `tier4_orc-job-3.20261212T061821Z.tar.zst` | 1.0 MB | `d4312d0fe80bef8f6557c02c26d45b1eab7226b138674d0f31223325fd49eb37` |
| `tier4_orc-job-4.20261212T061821Z.tar.zst` | 8.4 kB | `f475af44743e31f98cccb9a349211464f3dcd9a0a40aff3cd6d323cb995d10e6` |
| `tier4_orc-job-5.20261212T061821Z.tar.zst` | 1.75 GB | `c61c24bd2701db50024ff9e1b5c34fbb67ce90b1ef5fa5ff6e1cc73fb5c4c729` |
| `tier4_orc-job-6.20261212T061821Z.tar.zst` | 1.70 GB | `b265f60e6f018d53cd85b6bef4c0f84aeaed2102bf47903d5a8037264160b396` |
| `tier4_orc-job-7.20261212T061821Z.tar.zst` | 1.72 GB | `ccd5b9d8ab80bebd3cce3448a1728af45294b3f0c5d38228c25777f7a3412717` |
| `tier4_orc-job-8.20261212T061821Z.tar.zst` | 1.83 GB | `44f007b3767a5747a7afbbc8158fe0464b6403352b61b80d8af6d3d5bf2bc6ae` |
| `tier4_orc-job-9.20261212T061821Z.tar.zst` | 8.4 kB | `5189f116c8e267ededb3aeca525891bb7bc19fdb7225cad478c1d2793d8fdf41` |
| `tier4_orc-plan.20261212T061821Z.tar.zst` | 6.1 kB | `23d404e50c2b13454eb1f43d03bad511222d65ec7fccdd20b686b3c0919c9af0` |
| `tier5_orc-job-1.20261212T061821Z.tar.zst` | 733.8 MB | `573dc71ee59f564e7c58791bc3dcdb096044252b0fce22aa4cccbdddc4f073ae` |
| `tier5_orc-job-2.20261212T061821Z.tar.zst` | 1.19 GB | `7334c4a92f94104da82345096fa15fcc7258cf9c451e479cbdc6309e400558e4` |
| `tier5_orc-job-3.20261212T061821Z.tar.zst` | 1.23 GB | `5c642f1bf4811a7c341dda42f1584615b1e2da31fcb93325e02c97588b2b616c` |
| `tier5_orc-job-4.20261212T061821Z.tar.zst` | 1.37 GB | `51d4c82d335b83d7dd40cb352c2c3e04bca9b9363258415791cacfed467086af` |
| `tier5_orc-job-5.20261212T061821Z.tar.zst` | 676.4 MB | `e494a112867b563562a710fdfd6267bbbf288a02184d20f48a6c91ee501ac654` |
| `tier5_orc-job-6.20261212T061821Z.tar.zst` | 1.88 GB | `1ee8ccc0742034bdc1038b7079e064071f7c312b7e89b25531b44e0d24e8e108` |
| `tier5_orc-job-7.20261212T061821Z.tar.zst` | 1.58 GB | `a571ae49eb01e4c6e2c392b3d07306e4e5a2e644049837d7978fcf20f1feb50a` |
| `tier5_orc-job-8.20261212T061821Z.tar.zst` | 1.61 GB | `2ae848faaa2a4ca6ab7190455802f1f64010ff0d7410794245281bfcd5968ef0` |
| `tier5_orc-plan.20261212T061821Z.tar.zst` | 5.4 kB | `41a18250abfe0bb222256aa8393aee0239c8e3bbbf834aa7e0291b8dc0802a58` |

</details>
