# ORC, 2026-12-11: round 6g's eleven plans, the stuck decade run, and the SAASBO timing study

Issue [#557](https://github.com/vertical-cloud-lab/byu-vcl/issues/557), with round 6g's branch
`claude/issue-557-20261209-2227` (PR #558) at `dbcb303`, twin tree `8a547b5`. Everything is simulated.

## 0. Checks ([`checks.txt`](checks.txt))

- QOS `normal`: MaxWall 7-00:00:00. Partition `m12`: 3-00:00:00 a job, 524,288 MB and 128 CPUs a node, all
  AMD EPYC 7763 (`zen3`). A rolling-reboot reservation was draining 50 `m12` nodes.
- `orcquota`, after the first five plans' worktrees: 246.6 GiB of 2 TiB and 816,994 of 2,000,000 files in the home
  directory. A job's worktree is about 5,060 files.
- Every plan's `TIME` (24:00:00, the default) and `MEM` (16-48G) fits `m12`, so no plan needed changing.

## 1. The GP check fails natively on ORC, and matches in an image ([PR #559](https://github.com/vertical-cloud-lab/byu-vcl/pull/559))

The first submits ran natively, as `main`'s `orc.sh` does. Every task stopped at its GP check, before any row:

- the six tasks of `decade_pkgfn3` and `decade_bofn3`, and four of `saas_max`;
- on `m12`'s EPYC 7763, the CPU model that matched on GitHub;
- with the `numpy_math` probe group and every GP run differing
  ([`gpcheck/gpcheck_native_decade_pkgfn3_job1.json`](gpcheck/gpcheck_native_decade_pkgfn3_job1.json)).

The cause is libm:

- The references were made on GitHub's Ubuntu 26.04 runners. Their `libc6` is Ubuntu's `amd64v3` build: glibc 2.43
  compiled for x86-64-v3, so with FMA.
- ORC's RHEL 9 has glibc 2.34.
- [`gpcheck/probe_fn.py`](gpcheck/probe_fn.py) hashes each `numpy_math` function on its own. It shows ORC's glibc
  differs from the runners' in `exp2`, `cbrt`, `hypot`, `arcsinh` and `arctanh`
  ([`probe_fn_native.json`](gpcheck/probe_fn_native.json)).
- A plain `ubuntu:26.04` image, with the baseline `amd64` glibc, still differs in `exp2`, `cbrt` and `hypot`
  ([`probe_fn_container.json`](gpcheck/probe_fn_container.json)).
- The same image with the runners' own `libc6_2.43-2ubuntu2.7_amd64v3.deb` matches every function
  ([`probe_fn_v3.json`](gpcheck/probe_fn_v3.json)). That package came from Launchpad, its sha256 matches the runner's
  apt index, and its libm and libc are byte-identical to the runner's.

The full `python -m twin.gpcheck6` in that image, on an EPYC 7763 (job 16274611), matched outright: exit 0, every
probe group (torch's too) and every run, in 485 s ([`gpcheck/gpcheck_v3_16274611.json`](gpcheck/gpcheck_v3_16274611.json)).

PR #559 makes the image an opt-in for `orc.sh`:

- `orc.sh setup twin-sif` builds it: `ubuntu:26.04` by digest, plus the runners' `libc6` and `git` packages, each
  sha256-checked. `git` is needed because `bench6` writes the commit and twin tree into every row.
- With `TWIN_SIF` set, `twin_slices.sbatch` runs every Python step in the image, using the same conda environment.
- The plan keeps the image, as it keeps its commit.

The plans run from a pinned worktree of #559 (`~/vcl_hpc/orc-sif`): commit `0821146` at first, and `0ca68fe` since
07:53. The image is `~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif`, built by `setup twin-sif` at `0821146`, sha256
`0bf25689…`.

Each task reruns the GP check in the image before it makes a row. `decade_pkgfn3`'s three tasks matched the same way,
in 499-503 s ([`gpcheck/gpcheck_image_decade_pkgfn3_job1.json`](gpcheck/gpcheck_image_decade_pkgfn3_job1.json)).

## 2. The eleven plans

All eleven plans run at full width (no `THROTTLE`), with `CONSTRAINT=zen3`. They are fixed at round 6g's `dbcb303`
(twin tree `8a547b5`) and run in the image (`TWIN_SIF`). `orc.sh` comes from a pinned worktree of #559
(`~/vcl_hpc/orc-sif`, at `0ca68fe` since 07:53).

- Five plans were first submitted natively between 05:44 and 06:01, and failed their GP checks. They were only resubmitted:
  `decade_pkgfn3`, `decade_bofn3`, `saas_max`, `tier1b_orc` and `bound_max`.
- Six were first submitted in the image, at about 47 s a worktree: `saas_orc`, `tier2_orc`, `saas_bofn`, `tier4_orc`,
  `tier5_orc` and `tier3_orc`.

The scripts are [`scripts/r6g_submit_sif.sh`](scripts/r6g_submit_sif.sh) and
[`scripts/r6g_resubmit_mem.sh`](scripts/r6g_resubmit_mem.sh), and their logs are in [`logs/`](logs). The queue at
08:04 UTC ([`jobs/squeue.txt`](jobs/squeue.txt)):

| Plan | Array jobs | Plan jobs | `MEM` | `HOURS` | Running | Pending | GP check in the image |
|---|---|---|---|---|---|---|---|
| `decade_pkgfn3` | 16276295 | 1-3 (3) | 96G | 21 | 3 | 0 | 3 matched |
| `decade_bofn3` | 16276298 | 1-3 (3) | 96G | 21 | 3 | 0 | 3 matched |
| `saas_max` | 16274917 | 1-4 (4) | 16G | 21 | 4 | 0 | 4 matched |
| `tier1b_orc` | 16276301 | 1-8 (8) | 64G | 21 | 8 | 0 | 8 matched |
| `bound_max` | 16276319 | 1-6 (6) | 96G | 20 | 6 | 0 | 6 matched |
| `saas_orc` | 16275026 | 1-6 (6) | 16G | 22 | 6 | 0 | 6 matched |
| `tier2_orc` | 16276352, 16276516 | 1-21 (21) | 64G | 22 | 21 | 0 | 21 matched (and 6 earlier tasks failed on `m12-2-25` before it) |
| `saas_bofn` | 16275466 | 1-3 (3) | 16G | 22 | 3 | 0 | 3 matched |
| `tier4_orc` | 16276373 | 1-16 (16) | 64G | 22 | 16 | 0 | 16 matched |
| `tier5_orc` | 16276391, 16276523 | 1-8 (8) | 64G | 22 | 8 | 0 | 8 matched (and 6 earlier tasks failed on `m12-2-25` before it) |
| `tier3_orc` | 16276400 | 1-16 (16) | 64G | 22 | 16 | 0 | 16 matched |
| **All 11** | | **94** | | | **94** | **0** | **94 matched, 0 refused** |

Each plan's status, from `orc.sh status twin`, is in [`jobs/`](jobs).

**The queue at 10:43 UTC** ([`jobs/squeue_1043.txt`](jobs/squeue_1043.txt)). 89 of 94 tasks were running and none were
pending. The other five had been OOM-killed at 64G and were waiting for their plan's cron minute: `tier3_orc`'s jobs 1
and 4 at 10:52, `tier1b_orc`'s jobs 2 and 7 at 11:17 (at 192G), and `tier2_orc`'s job 7 at 11:32. "`MEM` of queued
tasks" is what each holds now, and "Cron `MEM`" is what a resubmit asks for.

| Plan | Array jobs | Tasks | Running | Pending | Not in the queue | `MEM` of queued tasks | Cron `MEM` | `HOURS` |
|---|---|---|---|---|---|---|---|---|
| `decade_pkgfn3` | 16276295 | 3 | 3 | 0 | 0 | 96G | 192G | 21 |
| `decade_bofn3` | 16276298 | 3 | 3 | 0 | 0 | 96G | 192G | 21 |
| `saas_max` | 16274917 | 4 | 4 | 0 | 0 | 16G | 16G | 21 |
| `tier1b_orc` | 16276301 | 8 | 6 | 0 | 2 | 64G | 192G | 21 |
| `bound_max` | 16276319 | 6 | 6 | 0 | 0 | 96G | 192G | 20 |
| `saas_orc` | 16275026 | 6 | 6 | 0 | 0 | 16G | 16G | 22 |
| `tier2_orc` | 16276352, 16276516, 16279457 | 21 | 20 | 0 | 1 | 64G x15, 128G x5 | 128G | 22 |
| `saas_bofn` | 16275466 | 3 | 3 | 0 | 0 | 16G | 16G | 22 |
| `tier4_orc` | 16276373, 16278624, 16279675 | 16 | 16 | 0 | 0 | 64G x12, 128G x4 | 128G | 22 |
| `tier5_orc` | 16276391, 16276523 | 8 | 8 | 0 | 0 | 64G | 128G | 22 |
| `tier3_orc` | 16276400 | 16 | 14 | 0 | 2 | 64G | 128G | 22 |
| **All 11** | | **94** | **89** | **0** | **5** | | | |

**`MEM`: the network plans need much more than `slices/README.md` gives them.** This is the one open problem.

- **At the README's values, every network task neared its limit within its first hour, and sixteen were OOM-killed.**
  - Near the limit: `decade_bofn3` held 28.5-31.6 GiB of 32, `tier1b_orc` 22.5-23.4 of 24, `tier2_orc` up to 23.7 of
    24 at 48 min, and `bound_max` 27.3-33.0 of 48.
  - Killed: seven of `tier1b_orc` and seven of `tier2_orc` at 24G (`MaxRSS` 24.0 GiB), and two of `decade_pkgfn3` at
    32G (32.0 GiB). That was 35-63 min into their runs, before any save.
- **It is real heap.**
  - A running `tier1b_orc` task's cgroup held 23.2 GiB of anonymous memory, 40 MiB of file cache and 36 KiB of shmem.
  - Its four single-threaded run processes held 8.4, 6.7, 4.7 and 3.8 GiB.
  - Transparent huge pages are `madvise` on the nodes, as on the runners, and only 6-8 MiB of each run was in them.
  - Every environment variable the twin reads (`TWIN*`, `PYTHONHASHSEED`, `XLA_FLAGS`) is passed into the image, so
    no run is configured differently there.
- **First raise, 07:50.** The eight network arrays were cancelled. They had no checkpoints yet, so each lost at most
  its first hour. They were resubmitted at 64G (`tier1b_orc`, `tier2-5_orc`) and 96G (`decade_pkgfn3`, `decade_bofn3`,
  `bound_max`).
- **Memory since then.** Each task's `MaxRSS`, mean / largest, in GiB, with the runs' minutes since they started after
  the GP check (`sstat`, [`jobs/memory.txt`](jobs/memory.txt)):

| Plan | `MEM` | 08:13 (~13 min) | 08:28 (~28 min) | 08:43 (~43 min) | 09:00 (~60 min) | 09:19 (~79 min) | 09:43 (~103 min) | 09:57 (~117 min) | 10:11 (~131 min) | 10:33 (~153 min) | 10:43 (~163 min) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `tier1b_orc` | 64G | 4.3 / 5.7 | 14.2 / 19.6 | 22.5 / 27.7 | 35.9 / 46.5 | 40.2 / 52.4 | 48.1 / 62.0 | 51.2 / 62.0 | 52.7 / 63.2 | 52.6 / 62.6 | 51.8 / 62.0 |
| `tier2_orc` | 64G | 6.6 / 10.0 | 18.3 / 26.2 | 28.4 / 35.3 | 39.5 / 54.4 | 46.4 / 60.6 | 51.9 / 63.1 | 54.5 / 63.1 | 55.1 / 63.9 | 43.6 / 63.9 | 43.0 / 63.9 |
| `tier3_orc` | 64G | 3.6 / 4.5 | 13.5 / 20.3 | 24.0 / 34.6 | 35.0 / 44.9 | 40.0 / 51.4 | 45.3 / 57.1 | 48.5 / 62.0 | 50.6 / 64.0 | 50.9 / 62.0 | 51.3 / 62.0 |
| `tier4_orc` | 64G | 3.8 / 5.3 | 17.2 / 23.7 | 28.3 / 38.6 | 41.1 / 55.2 | 47.1 / 63.9 | 50.6 / 64.0 | 51.5 / 63.3 | 51.9 / 60.9 | 55.6 / 61.5 | 46.8 / 61.5 |
| `tier5_orc` | 64G | 3.1 / 3.3 | 3.5 / 3.6 | 4.8 / 5.4 | 9.5 / 12.1 | 13.9 / 16.8 | 21.5 / 25.5 | 23.6 / 30.5 | 24.8 / 30.8 | 27.7 / 33.0 | 28.9 / 35.5 |
| `decade_pkgfn3` | 96G | 4.0 / 4.0 | 15.0 / 18.1 | 22.3 / 27.3 | 31.3 / 34.2 | 38.9 / 42.1 | 50.9 / 56.8 | 53.7 / 58.7 | 54.6 / 58.7 | 57.2 / 58.8 | 58.9 / 60.4 |
| `decade_bofn3` | 96G | 4.2 / 5.4 | 12.1 / 13.4 | 19.3 / 21.5 | 28.3 / 31.3 | 32.7 / 38.7 | 40.1 / 43.3 | 42.7 / 48.1 | 44.6 / 49.1 | 46.2 / 50.2 | 46.6 / 50.2 |
| `bound_max` | 96G | 5.1 / 6.4 | 13.7 / 17.3 | 22.1 / 29.0 | 28.9 / 34.4 | 34.6 / 40.4 | 40.1 / 43.9 | 42.2 / 50.3 | 43.2 / 50.3 | 44.5 / 50.3 | 44.7 / 51.4 |
| `saas_max` | 16G | 6.9 / 7.1 | 6.9 / 7.2 | 7.0 / 7.3 | 7.1 / 7.4 | 7.2 / 7.5 | 7.3 / 7.6 | 7.3 / 7.6 | 7.4 / 7.6 | 7.4 / 7.7 | 7.4 / 7.8 |
| `saas_orc` | 16G | 5.2 / 5.5 | 5.3 / 5.7 | 5.5 / 5.8 | 5.6 / 5.9 | 5.7 / 6.1 | 5.8 / 6.2 | 5.9 / 6.4 | 5.9 / 6.4 | 6.0 / 6.5 | 6.0 / 6.6 |
| `saas_bofn` | 16G | 6.9 / 7.0 | 7.2 / 7.4 | 7.5 / 7.8 | 7.8 / 8.0 | 8.2 / 8.4 | 8.5 / 8.7 | 8.7 / 8.8 | 8.8 / 9.0 | 9.2 / 9.4 | 9.2 / 9.4 |

- **What the readings show.**
  - The network tasks' means grew 8-13 GiB in each quarter hour at first. From 09:00 to 09:19 they grew 4-8 GiB, and
    from 09:19 to 09:43 another 5-12 GiB.
  - Since then the growth has slowed. The plans with no OOM kills so far grew 2.1-3.2 GiB a task from 09:43 to 09:57,
    and 0.9-2.1 GiB from 09:57 to 10:11. That's 0.06-0.15 GiB a minute a task at about 130 min, slowing but not level.
    These are `MaxRSS` readings, high-water marks, so they can't fall even if a run frees memory. (`tier2_orc`'s and
    `tier4_orc`'s means lose their largest tasks as those are killed.)
  - From 10:11 to 10:43, the plans with no OOM kills in that time grew 0.05-0.13 GiB a minute a task: `decade_pkgfn3`
    and `tier5_orc` about 0.13, `decade_bofn3` 0.06 and `bound_max` 0.05. The slowing stopped short of level.
  - Suppose each plan's rate held to `HOURS`. Then a task would end at about 205 GiB for `decade_pkgfn3`, 105-205 for
    `tier1b_orc` (its rate is blurred by its killed tasks), 115 for `decade_bofn3` and 95 for `bound_max`. So 192G is
    likely short for `decade_pkgfn3`, and may be for `tier1b_orc`.
  - That is 10-16 GiB a run, against `slices/README.md`'s 4.6-6 GB at five to ten years and its measured bounded save
    of 8.2 GB.
  - Where the README's figure comes from: round 6g's "a bounded network run holds at most about 6 GB" is
    [`checks/r6g/timing.py`](../../../../../vertical-lab/out/twin6/checks/r6g/timing.py)'s bounded save. In
    `timings.jsonl`, `bench_ckpt` holds 6.2-6.8 GB resident after the save, with a peak of 7.5-8.2 GB, and `bench_mem`
    holds 1.9-3.0 GB after the decision alone. That is one policy, on round 6's day-300 checkpoint with every node's
    data grown to 7,000 rows and bounded, measured for one decision and its save. It isn't a whole run, so anything else
    a run builds up over its days isn't in it. The same README notes, for the SAAS plans, that "the event log and the
    stock records grow with the days".
  - Round 6f's unbounded model, in that README and in `twin/bench6.py`, was about 5 GB a network run at two years
    and 25 GB at five. The runs on ORC are above even that for the two-year tiers.
  - By 10:43, fourteen tasks had been OOM-killed at 64G, 1 h 35 min to 2 h 49 min into their tasks
    ([`jobs/oom_1043.txt`](jobs/oom_1043.txt)):
    - `tier2_orc`'s jobs 3, 4, 6, 7, 18 and 19;
    - `tier4_orc`'s jobs 10, 12, 13 and 14;
    - `tier3_orc`'s jobs 1 and 4;
    - `tier1b_orc`'s jobs 2 and 7.
  - Each goes back in at its plan's next cron minute. The GP check matched on `tier4_orc`'s job 14 (09:42) and on
    `tier2_orc`'s five at 10:32. `tier4_orc`'s three at 10:42 were still checking at the last look.
  - The two-year tiers' runs (`tier2-5_orc`) stop at day 730, which caps their memory. The five- and ten-year runs
    (`tier1b_orc`, `decade` ×2, `bound_max`) carry on for many tasks, so within a task theirs keeps growing. At about
    0.06-0.12 GiB a minute a run, they would pass 128G and 192G a few hours into a task, before their first save at
    `HOURS`. If so, each such task loses its work and goes back in every hour.
- **Second raise, 09:03, for the resubmits.** The cron lines now ask for 128G (`tier1b_orc`, `tier2-5_orc`) and 192G
  (`decade` ×2, `bound_max`). Running tasks keep 64G and 96G, so the ones that OOM come back with the new values.
- **Third raise, 10:34, `tier1b_orc` alone:** its cron line now asks for 192G, round 6f's value for it. That came after
  its first 64G OOM (job 2, 10:31), with its largest tasks at 62-63 GiB, and with the rate since 10:11 putting a 21-hour
  task well past 128G (above). Running tasks keep their 64G.
- **Whether that holds through a whole task is not known.** It may for the two-year tiers, whose runs stop at day 730.
  For the five- and ten-year plans, it holds only if their memory levels off. The cron lines go on resubmitting until
  someone decides, and the choice is Sterling's:
  - bound the twin's memory;
  - run fewer runs at once in a task (`CPUS=1` or `2`, so a run has more of the task's memory);
  - ask for far more memory a task;
  - or pause those cron lines.
- **The resubmits work.** At 09:42 the cron line resubmitted `tier4_orc`'s job 14 at 128G, in the image, as intended.
- **Checking it.** `sacct -X -S <date>T00:00 -o JobName%22,State%14,ReqMem,MaxRSS | grep twin6` shows any
  `OUT_OF_MEMORY`. ORC's clock is MST, UTC-7, and `-S` takes it. Then raise
  `MEM` in `~/vcl_hpc/r6g_cron_lines_sif.txt` and run `bash ~/vcl_hpc/r6g_cron_set_sif.sh`.
- **The SAAS plans are fine:** 5-8 GiB of their 16G.
- **Does the image itself use more memory?** [`memtest/`](memtest) ran one run of `tier1b_orc` alone on ORC, natively
  and in the image. It reached 1.07 and 1.73 GiB at about day 300, and its checkpoints were 26.5 and 44.9 MB. Natively
  the run leaves the reference trajectory, so the states differ, and that alone doesn't separate the two.
  - The same run on a GitHub runner, the reference platform (Ubuntu 26.04, Xeon 8370C, the pinned environment),
    stopped at the same day, 310. Its checkpoint was the same 44.9 MB, and it peaked at 1.87 GiB (GNU `time`).
  - So the image reproduces the runner's state and its memory, and ORC and the image add nothing.
  - The network runs' memory is the twin's own, and `slices/README.md`'s memory model is what is short.

**A broken node.** `m12-2-25`'s `/tmp` refused `mktemp` ("Permission denied"). Twelve tasks of `tier2_orc` and
`tier5_orc` landed there and failed in 30 s, before the GP check. #559 (`0ca68fe`) now does two things:

- `submit twin` passes `EXCLUDE`.
- A task makes its temporary directory in the plan's directory when `/tmp` refuses it.

Every cron line carries `EXCLUDE=m12-2-25`, and the twelve tasks were resubmitted elsewhere (arrays 16276516 and
16276523).

**Cron lines, as installed at 10:34** (`tier1b_orc`'s raised to 192G then, the rest as at 09:03). These are on `login04`, one a plan, each at its own minute, so each task is resubmitted until it is done
([`scripts/r6g_cron_lines_sif.txt`](scripts/r6g_cron_lines_sif.txt), installed by
[`scripts/r6g_cron_set_sif.sh`](scripts/r6g_cron_set_sif.sh), which replaces the `# twin6-` lines and keeps the rest):

```
2 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=192G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/decade_pkgfn3.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-decade_pkgfn3
7 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=192G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/decade_bofn3.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-decade_bofn3
12 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_max.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-saas_max
17 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=192G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier1b_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-tier1b_orc
22 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=192G HOURS=20 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/bound_max.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-bound_max
27 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-saas_orc
32 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=128G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier2_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-tier2_orc
37 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_bofn.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-saas_bofn
42 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=128G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier4_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-tier4_orc
47 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=128G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier5_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-tier5_orc
52 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=128G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier3_orc.json claude/issue-557-20261209-2227' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-tier3_orc
```

They call #559's `orc.sh` from the pinned worktree. Once #559 is merged and `~/byu-vcl` is on it, they can call
`~/byu-vcl/hpc/byu_rc/orc.sh` instead. Each plan keeps its image (`~/vcl_hpc/twin6/<plan>/sif`).

**Bringing the rows back.** Round 6g's branch has no `hpc/byu_rc/orc.sh`, so take it and `twin_orc.py` from #559
into a checkout of that branch without committing them. Then, for each plan, run
`bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/<plan>.json`, which packs on ORC, copies the rows back and runs
`ci/twin_slices.py fold`. After that, `python -m twin.bench6 fold` works as before.

The home directory holds 415 GiB of 2 TiB and 1,302,137 of 2,000,000 files, after the eleven plans' 94 worktrees
(about 5,060 files each). The checkpoints will add about 50 GB for `tier1b_orc` alone (`slices/README.md`).

## 3. The stuck decade run

`r6c_conventional_external_pkgfn3_generous_s5_d3652` (`decade.json` job 8, `claude/twin-round6`'s tree) had already
finished on Actions:

- workflow run 48617731061, commit `411027e`;
- 16,208 s from day 0, on a Xeon 6975P-C.

`out/twin6/slices/decade/status.md` on `claude/twin-round6` shows 48 of 48 runs with rows, so its row is already
where `bench6 fold` reads it. Nothing was needed on ORC.

## 4. SAASBO timing study

[`saas6.md`](../../../saas6.md) at `dbcb303`. Arrays:

- 16274053: 1 CPU on `m12`, EPYC 7763.
- 16274054: 4 CPUs on `m12`.
- 16274117: one L40S on `m13l`, with a Xeon Platinum 8562Y+ host.

Each ran n = 300, 400, 500 and 600 for both campaigns, two repetitions each, at BoTorch's NUTS defaults in float32.
`saas_orc.sh fetch` then folded the 48 rows into `vertical-lab/out/twin6/saas/timings.jsonl` (1,008 rows now) and
rewrote `timings.md`, `cost.json` and `cost.md`. The jobs' logs and accounting are in
[`saas6/fetch_20261211T065419Z/`](saas6/fetch_20261211T065419Z).

The first fetch left out the GPU array's logs and accounting. `submit gpu` had written its line in ORC's `jobs.txt` as
`gpu16274117`, with no space, so `pack` found no job id there. The line was fixed by hand on ORC, and `saas_orc.sh`
is fixed on this branch (`jobs="$jobs $id"`, as the CPU branch has it). A second fetch then brought everything, and
added no rows.

Wall seconds of one fit (each repetition; the runner's are single fits from earlier rounds):

| campaign | d | n | runner, 1 CPU (Xeon 6975P-C) | ORC, 1 CPU (EPYC 7763) | ORC, 4 CPUs | ORC, one L40S |
|---|---|---|---|---|---|---|
| flaime_al | 23 | 300 | - | 134 / 137 | 103 / 116 | 27 / 29 |
| flaime_al | 23 | 400 | 256 | 204 / 223 | 143 / 146 | 22 / 24 |
| flaime_al | 23 | 500 | - | 324 / 353 | 245 / 246 | 27 / 29 |
| flaime_al | 23 | 600 | 709 | 928 / 1,161 | 281 / 386 | 28 / 32 |
| onr_cu | 14 | 300 | - | 111 / 118 | 51 / 60 | 22 / 26 |
| onr_cu | 14 | 400 | 177 | 184 / 191 | 90 / 93 | 22 / 23 |
| onr_cu | 14 | 500 | - | 310 / 361 | 176 / 176 | 24 / 27 |
| onr_cu | 14 | 600 | 589 | 465 / 481 | 230 / 234 | 27 / 30 |

- **One L40S fits n = 600 in about 30 s, against 465-1,161 s on one EPYC 7763 CPU.** On the GPU the time hardly grows
  from n = 300 to 600. JAX's compile, 11-14 s, is 39-55% of it.
- Four CPUs are 1.2-2.1x as fast as one at n = 300-500, and 2.0-3.1x at n = 600 (by the mean of the two repetitions).
- At n = 600, one ORC CPU is slower than the runner's Xeon for `flaime_al` (928-1,161 s against 709 s), and a little
  faster for `onr_cu` (465-481 s against 589 s).

**The cost re-estimate.** `fetch` re-estimates from the runner's timing fits, the default source, so the committed
`cost.json` and `cost.md` stay on the runner's scale. They moved more than ORC's rows explain. The committed copy
(2026-12-09) predates two things the estimate now reads:

- the runner's own fits at n = 100-600 (runner fit power 2.154 to 2.352 for `flaime_al`, 2.327 to 2.521 for
  `onr_cu`);
- the conventional arm's results. They come from round 6c's pilot rows (`out/twin6/checks/r6c/pilot_rows.jsonl.xz`), which
  round 6e rewrote (`f1e6af7`) two hours after that estimate was made.

The same model fitted to ORC's 1-CPU rows (`source orc-cpu`) is in
[`saas6/cost_orc-cpu.md`](saas6/cost_orc-cpu.md) and [`saas6/cost_orc-cpu.json`](saas6/cost_orc-cpu.json). There, low
and high agree, since its fits reach the GP's cap of 600 and nothing is extrapolated past the n timed.

## Not done, and how to resume

1. **The network plans' `MEM` isn't settled. This one is Sterling's call.**
   - The five- and ten-year plans now resubmit at 192G: `tier1b_orc` (since 10:34), both `decade` plans and
     `bound_max`.
   - Suppose each plan's rate from 10:11 to 10:43 held to `HOURS`. Then a task would end at about 205 GiB for
     `decade_pkgfn3`, 105-205 for `tier1b_orc`, 115 for `decade_bofn3` and 95 for `bound_max`.
   - So `decade_pkgfn3`, and maybe `tier1b_orc`, would pass 192G before their first save. A 192G resubmit would get
     there about 19 h after it starts, not before about 11:00 UTC on 12 December, so there's time to decide.
   - Each such task would then lose its work and be resubmitted every hour.
   - The two-year tiers' runs stop at day 730, so 128G may hold for them. Twelve of their tasks have been OOM-killed
     at 64G so far, and go back in at 128G.
   - The options:
     - bound the twin's memory;
     - ask for more memory;
     - run fewer runs per task (`CPUS=2`, untested);
     - pause the plan.

   On ORC (its clock is MST, UTC-7):
   ```bash
   sacct -X -S 2026-12-11T00:00 -o JobID%16,JobName%22,State%14,ReqMem,MaxRSS,Elapsed | grep twin6 | grep OUT_OF   # OOMs so far
   sed -i '/# twin6-decade_pkgfn3$/s/MEM=[0-9]*G/MEM=256G/' ~/vcl_hpc/r6g_cron_lines_sif.txt   # e.g. raise one plan
   sed -i '/# twin6-tier1b_orc$/s/^/# /' ~/vcl_hpc/r6g_cron_lines_sif.txt                   # or pause it
   bash ~/vcl_hpc/r6g_cron_set_sif.sh                                                      # then reinstall the lines
   ```
   A running task keeps the `MEM` it was given. `scancel` it as well if it has to change now.
2. **No rows have been fetched, because no run has finished yet.**
   - The first tasks reach `HOURS` and save at about 05:00-06:00 UTC on 12 December.
   - Rows come back as runs finish, over many tasks.
   - From an `@claude-orc` session:
   ```bash
   git checkout claude/issue-557-20261209-2227
   git restore -s origin/claude/orc-twin-sif -W -- hpc/byu_rc/orc.sh hpc/byu_rc/twin_orc.py   # don't commit these
   for p in decade_pkgfn3 decade_bofn3 saas_max tier1b_orc bound_max saas_orc tier2_orc saas_bofn tier4_orc tier5_orc tier3_orc; do
     bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/$p.json; done
   ```
   - After that, `python -m twin.bench6 fold` works as before.
3. **#559 isn't merged.** The cron lines run its `orc.sh` from a pinned worktree, `~/vcl_hpc/orc-sif` at `0ca68fe`, which
   works as it is. Once #559 merges, on ORC:
   ```bash
   git -C ~/byu-vcl pull --ff-only
   sed -i 's#~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh#~/byu-vcl/hpc/byu_rc/orc.sh#' ~/vcl_hpc/r6g_cron_lines_sif.txt && bash ~/vcl_hpc/r6g_cron_set_sif.sh
   ```
4. **`slices/README.md`'s `MEM` rows are still the round 6g values (24G, 32G, 48G).** They're on #557's branch, which I
   didn't push to. To fix them, comment `@claude` on #558: "update `slices/README.md`'s `MEM` rows from
   `hpc/byu_rc/results/twin6/20261211T054431Z/README.md`".
5. **`m12-2-25`'s `/tmp` needs reporting to ORC support** (a person's e-mail). To see whether it's fixed:
   `srun -p m12 -w m12-2-25 -t 1 --mem=1G mktemp -d`. Once it works, drop `EXCLUDE=m12-2-25` from the cron lines.
6. **I left this session's scratch on ORC.** It isn't used by any plan. To remove it:
   ```bash
   for w in ~/vcl_hpc/r6g_container_test/wt ~/vcl_hpc/r6g_memtest/wt-native ~/vcl_hpc/r6g_memtest/wt-image; do git -C ~/byu-vcl worktree remove --force "$w"; done
   rm ~/vcl_hpc/apps/ubuntu-26.04.sif ~/vcl_hpc/apps/ubuntu-26.04-amd64v3.sif   # not twin6-ubuntu26.04-amd64v3.sif, which the plans use
   ```

## Files

- `checks.txt`: step 0's commands and output.
- `gpcheck/`: the native failure, the per-function probes, the full check in the image, a plan task's check, and the
  scripts and job that made them.
- `jobs/`: the queue at the 08:04 snapshot, the job table, each plan's `orc.sh status twin`, and `memory.txt`, the
  tasks' `MaxRSS` readings. `squeue_1043.txt` and `jobtable_1043.md` are the queue at 10:43, and `oom_1043.txt` lists
  every OOM kill since 07:45 UTC.
- `memtest/`: one run natively, in the image and on a GitHub runner, for its memory.
- `logs/`: job 16274611's log and the submit logs:
  - `r6g_submit_native.log`: the native first attempt, withdrawn;
  - `r6g_submit_sif.log`: the eleven plans in the image;
  - `r6g_resubmit_mem.log`: the network plans with more memory, and the twelve tasks moved off `m12-2-25`.
- `scripts/`: the submit scripts and cron lines on ORC, home paths as `~`.
  - `r6g_submit.sh`, `r6g_cron_lines.txt` and `r6g_cron_add.sh` are the native first attempt, withdrawn.
  - `r6g_submit_sif.sh` and `r6g_cron_add_sif.sh` put the plans in the image.
  - `r6g_resubmit_mem.sh` and `r6g_cron_set_sif.sh` raised the memory.
  - `r6g_cron_lines_sif.txt` is what is installed now.
- `saas6/`: the timing study's fetch and the ORC-CPU cost estimate.

Home paths, the username and the user id are scrubbed from everything here.
