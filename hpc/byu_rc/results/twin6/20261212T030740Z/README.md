# Twin round 6g on ORC: every checkpoint kept, the data measured and archived, and the memory limit (2026-12-12)

The `@claude-orc` session of 12 December 2026, 03:07-09:07 UTC (issue 557). Everything is simulated.

Sterling's rule (2026-12-11, CLAUDE.md "Keep everything an ORC result depends on", PR #562): ORC runs keep full
provenance and their intermediate data, and for round 6g that means **every checkpoint, not just the last**. A file
counts as kept only when a copy with a matching sha256 exists off ORC.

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

The measured table and the forecast are in the session's report on issue 557, and in [`measure.json`](measure.json)
and [`forecast.json`](forecast.json). How `hpc/byu_rc/twin_archive.py forecast` gets there:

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
  `orc_sha256` for ORC's file). Tar headers carry no owner (uid and gid 0, no names).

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

The second wave starts where the first did. `bound_max`'s resubmits (192G, from 04:22) held 22-27 GiB after 0.5-0.9 h,
against 29 (mean) and 34 (largest) after an hour of the first wave; `saas_max`'s 6.5-7.8 GiB after an hour, against
7.1-7.4.

So the decision is no change: `decade_pkgfn3`'s and `tier1b_orc`'s cron lines stay at 192G, about 2.5 times what
their tasks have used. Raising them to the node's 512G (524,288 MB on `m12`) would hold a whole 128-CPU node for a
4-CPU task and wait for an empty node at every resubmit: two `bound_max` resubmits at 192G were already pending for
resources at 04:35. The readings are in [`memory/`](memory). If a second wave ever comes within reach of 192G, the
command is

    sed -i '/# twin6-decade_pkgfn3$/s/MEM=[0-9]*G/MEM=256G/' ~/vcl_hpc/r6g_cron_lines_sif.txt && bash ~/vcl_hpc/r6g_cron_set_sif.sh
