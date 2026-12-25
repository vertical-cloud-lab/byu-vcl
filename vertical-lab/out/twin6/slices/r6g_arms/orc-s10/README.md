# `r6g_arms` job 3 on ORC: `r6g_conventional_external_pkgfn3_generous_s10`

Option (a) of [`s10-diagnosis.md`](../s10-diagnosis.md). The one run of plan `r6g_arms` without a row is being
finished unchanged on BYU's supercomputer (ORC). It carries on from the day-1446 checkpoint with the workflow's own
command, in PR 559's image. This is the ORC session of PR 427 (Actions run 51694073321), 2026-12-25. Everything is
simulated. No other plan was submitted, nothing under `vertical-lab/twin/` changed, and no cron line was added.

## What was submitted

- **Slurm job `16699322_3`** (array job 16699322, task 3) on `m12-1-5`, an AMD EPYC 7763. It was submitted and started
  at 2026-12-25 00:43:31 UTC.
  - Settings: QOS `normal`, `--constraint=zen3`, `--exclude=m12-2-25`, 4 CPUs, 64G, `--time=48:00:00`, `--hours 46`.
  - QOS `normal` allows 7 days, and `m12`'s partition 3.
- **The plan's commit:** fixed at `claude/twin-round6` `d32e7ae` (twin tree `b44b98b`, the plan's). That is the commit
  `orc.sh submit twin` would fix on a plan's first submit ([`scripts/prep.sh`](scripts/prep.sh)).
- **Only job 3 has a worktree.** Its commit already holds the other 63 rows, including job 3's other five.
- **Job 3 was submitted alone** with `orc.sh submit`'s own `sbatch` line and `--array=3`
  ([`scripts/submit_job3.sh`](scripts/submit_job3.sh)). The scripts are hpc/byu_rc at `3d670d3`: PR 559's head
  `0ca68fe` plus `twin_keep.sh`, the scripts the ORC cron lines run, in this session's own worktree.
- **The checkpoint** is the artifact `ckpt-r6g_arms-3` of workflow run 51414486147, copied into job 3's
  `vertical-lab/out/twin6/checkpoints/`. Its sha256, `836c15da…ca3c`, matched on the runner and on ORC. It is the file
  the diagnosis resumed from, and the later, cancelled wave 51476124881 re-uploaded the identical file.

## What the task did first (measured)

- **Checks before the run:** the tree check passed, and the image's glibc is 2.43 (`amd64v3`) with Python 3.14.4.
  `twin_keep.sh` hard-linked the checkpoint into `keep/`.
- **The GP check matched outright:** exit 0, every probe group and every run, in 469.8 s
  ([`gpcheck_job3_m12-1-5.json`](gpcheck_job3_m12-1-5.json)).
- **The slice** printed `6 ids, 5 already done, 1 to run (1 carried on from a checkpoint)`.
- **It is past its starting day.** Stack samples ([`stacks/`](stacks/), `py-spy 0.4.4 dump --locals`, as in the
  diagnosis) show the run's worker:

| UTC | Worker CPU-s | Simulated hour (day) | Where |
|---|---|---|---|
| 00:55:45 | 207 | 35,163 (1465.1) | the HPC stream |
| 00:57:24 | 306 | 35,365 (1473.5) | a small GP hyperparameter fit |
| 00:58:56 | 397 | 35,538 (1480.75) | the HPC stream |

That is 12.2 CPU-s a simulated day, at about 100 % of one core. The diagnosis's runner did 12.2 over the same days.

## Expected finish (inferred)

- **Where the time goes:** the stuck refit is at hour 43,357 (day 1806.54). At the runner's pace the run gets there
  about 1 h 50 min after it started, around 02:40 UTC. The run ends at hour 43,824 (day 1826).
- **The diagnosis's estimate:** 800-1,440 evaluations of 34-35 s each on a 7763. That makes 10-16 h from the
  checkpoint, most likely 12 h.
- **The finish:** about 10:30-17:00 UTC on 2026-12-25, most likely around 13:00 UTC.
- **If it runs long:** the task's limit is 2026-12-27 00:43 UTC. Past 46 h, the run would stop at its next simulated
  day and save, but it can't save inside the refit.

## Check at 02:42 UTC on 2026-12-25 (ORC session 427-51705904394)

The task was still running, so nothing was fetched. Two more samples, from this session's folder
`~/vcl_hpc/runs/427-51705904394/stacks/` (same `peek.sh`, copied here to [`stacks/`](stacks/)):

| UTC | Worker CPU-s | RSS | Simulated hour (day) | Where |
|---|---|---|---|---|
| 02:04:28 | 4,303 | 4.6 GB | 42,253 (1760.5) | predictions (`BOFN.p_sound`, `Net3._cands_al`) |
| 02:42:01 | 6,542 | 7.8 GB | 43,357 (1806.54) | the stuck refit: `BOFN.fit` → `Node.fit` → `fit_gpytorch_mll` → L-BFGS-B, campaign `flaime_al` |

- **Pace:** 14.0 CPU-s a simulated day between the 00:58:56 sample above and 02:04:28, and 99 % of one core between
  02:04 and 02:42. So the run reached the refit at about 02:15 UTC.
- **New expected finish (inferred):** the diagnosis's 800-1,440 evaluations of 34-35 s each make the refit 7.6-14 h, so
  it ends about **10:00-16:30 UTC on 2026-12-25, most likely around 12:45 UTC**. The last 20 simulated days after the refit
  take minutes at the measured pace. The task's limit is still 2026-12-27 00:43 UTC.

## Finished: 09:27 UTC on 2026-12-25 (ORC session 427-51741765495)

The run finished, and its row is folded into `claude/twin-round6`: **[`status.md`](../status.md) says 64 of 64 runs have
rows.** This is ORC session 427-51741765495 (PR 427, Actions run 51741765495).

- **Result:** `g_arms r6g_conventional_external_pkgfn3_generous_s10: Al 0.867 Cu 0.618 (49611.2 s; 30898 s in)`. That
  is line 6 of 6 in `out/twin6/runs/g_arms.slice-r6g_arms-3.jsonl`, 1,826 simulated days.
- **The task:** `16699322_3` was COMPLETED with exit 0:0 at 09:27:14 UTC, after 8 h 43 min 43 s and 8 h 48 min of CPU.
  Peak memory was 10,047,004 KiB (about 10.3 GB) of the 64G it asked for. That is before the 10:00-16:30 UTC window
  inferred above, so the stuck refit took about 7 h.
- **The fetch:** `orc.sh pack` made `fetch/twin-20261225T094524Z.tar.gz` (sha256 `6639e7d0…c921`, scrubbed with 0
  files holding a mention). It was folded as `orc-20261225T094524Z` with the command below.
- **The event log isn't in the repo**, because the plan keeps event logs of seeds 0 and 1 only (`events_kept`
  false). It is on ORC under `stage/rows-r6g_arms-3/events/`. The Box and OneDrive copies are listed in
  [`../../orc-stop-20261225/transfer/`](../../orc-stop-20261225/transfer/).
- **Updated records:** [`PROVENANCE.json`](PROVENANCE.json) (`slurm`, `outputs`) and [`MANIFEST.csv`](MANIFEST.csv), plus the
  task's final Slurm log, [`logs/twin6-r6g_arms_16699322_3.out`](logs/twin6-r6g_arms_16699322_3.out).
- **The environment lock was never committed before.** The repo's `.gitignore` leaves out every folder named `env/`.
  It is now in [`envlock/`](envlock/): the 11 files from ORC, each matching the sha256 already recorded here.

## Where everything is on ORC

All of it is in this session's folder, `~/vcl_hpc/runs/427-51694073321/`:

| Path | What |
|---|---|
| `orc-sif/` | worktree at `3d670d3`: `hpc/byu_rc/orc.sh`, `twin_slices.sbatch`, `twin_orc.py`, `twin_keep.sh` |
| `twin6/r6g_arms/` | the plan: `r6g_arms.json`, `commit`, `branch`, `sif`, `jobs/job-3/` (the worktree), `stage/`, `keep/` |
| `twin6/r6g_arms/keep/ckpt/job-3/r6g_conventional_external_pkgfn3_generous_s10/20261225T004151Z.ckpt.xz` | the day-1446 checkpoint, hard-linked; `bench6` deletes the worktree's copy once the row is written |
| `twin6/.plans/r6g_arms.json` | the plan's name, so `orc.sh status` and `pack` find it when `VCL_HPC_DIR` is this folder |
| `logs/twin6-r6g_arms_16699322_3.out` | the task's Slurm log (a snapshot is in [`logs/`](logs/)) |
| `provenance/`, `stacks/` | the environment lock and the GP check record ([`envlock/`](envlock/), the file above here), the stack samples |
| `tools/pyspy/` | py-spy 0.4.4 in its own venv; nothing shared was changed |
| `prep.sh`, `submit_job3.sh`, `envlock.sh`, `peek.sh` | copies in [`scripts/`](scripts/) |
| `fetch/twin-20261225T005955Z.tar.gz` | an empty tarball from testing the fetch commands below |

## For a later session

Run these over an ORC session's open connection.

**Check it:**

```bash
ssh orc 'bash -lc "sacct -X -j 16699322 --format=JobID,State,Start,End,Elapsed,NodeList,ExitCode"'
ssh orc 'bash -lc "tail -n 3 ~/vcl_hpc/runs/427-51694073321/logs/twin6-r6g_arms_16699322_3.out"'
```

- **Finished:** the log's last line is
  `g_arms r6g_conventional_external_pkgfn3_generous_s10: Al … Cu … (… s; … s in)`, and
  `twin6/r6g_arms/stage/rows-r6g_arms-3/slices/r6g_arms/job-3/manifest.json` says one new row.
- **Failed:** a line with `ERROR` means the run raised.
- **Stopped and saved:** a line with `stopped at day … and saved` means it hit `--hours 46`.

**While it runs**, take a stack sample with its CPU seconds, RSS and the simulated hour (`step`):

```bash
ssh orc 'bash -lc "timeout 120 srun --jobid=16699322 --overlap -n1 -c1 --mem=0 bash ~/vcl_hpc/runs/427-51694073321/peek.sh --locals"'
```

**If the task failed or was cut short**, resubmit job 3 alone. It carries on from the checkpoint in its worktree, and
it submits nothing while a task of the plan is queued or running:

```bash
ssh orc 'bash -lc "bash ~/vcl_hpc/runs/427-51694073321/submit_job3.sh"'
```

Don't use `orc.sh submit twin` for this plan: it would make the other eleven worktrees (2.5 GB each) first.

**Fetch and fold the row** once the task has ended. Run this on the runner, in a checkout of `claude/twin-round6`.
It is the runner side of `orc.sh fetch twin` done by hand, because `fetch` doesn't pass `VCL_HPC_DIR` to ORC:

```bash
R=vcl_hpc/runs/427-51694073321
P="$(ssh orc "bash -lc 'VCL_HPC_DIR=~/$R bash ~/$R/orc-sif/hpc/byu_rc/orc.sh pack twin out/twin6/slices/r6g_arms.json'" 2>/dev/null |
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | grep -oE "$R/fetch/twin-[0-9]{8}T[0-9]{6}Z\.tar\.gz" | tail -n1)"
T="$(mktemp -d)" && scp -q "orc:$P" "$T/fetch.tar.gz" && mkdir "$T/x" && tar -xzf "$T/fetch.tar.gz" -C "$T/x"
cd vertical-lab && python3 ci/twin_slices.py fold "$T/x/rows" out/twin6/slices/r6g_arms.json "orc-$(basename "$P" .tar.gz | cut -d- -f2)"
git add -f out/twin6/runs/g_arms.slice-r6g_arms-3.jsonl out/twin6/slices/r6g_arms out/twin6/events
git commit -m "twin round 6 slices (r6g_arms): job 3's last row, from ORC job 16699322_3"
git pull --rebase origin claude/twin-round6 && git push origin HEAD:claude/twin-round6
```

`pack` scrubs home paths and the username, and refuses to pack a row or an event log that holds either. Once the
row is in, `status.md` should say 64 of 64 runs have rows. Then fill in `end_utc`, the state, `max_rss` and the
outputs in [`PROVENANCE.json`](PROVENANCE.json) and [`MANIFEST.csv`](MANIFEST.csv).

## Files kept, and where

See [`MANIFEST.csv`](MANIFEST.csv). Off ORC, the day-1446 checkpoint exists only as two GitHub artifacts, which
expire on 2027-03-23 and 2027-03-24. The image exists only on ORC: `orc.sh setup twin-sif` rebuilds it from pinned
digests, and its sha256 is in [`PROVENANCE.json`](PROVENANCE.json).
