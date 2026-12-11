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

The plans run from a pinned worktree of #559's commit `0821146` (`~/vcl_hpc/orc-sif`). The image is
`~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif`, built by `setup twin-sif` from that commit, sha256 `0bf25689…`.

Each task reruns the GP check in the image before it makes a row. `decade_pkgfn3`'s three tasks matched the same way,
in 499-503 s ([`gpcheck/gpcheck_image_decade_pkgfn3_job1.json`](gpcheck/gpcheck_image_decade_pkgfn3_job1.json)).

## 2. The eleven plans

In progress: the job table and cron lines go here when all eleven plans are submitted.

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

## Files

- `checks.txt`: step 0's commands and output.
- `gpcheck/`: the native failure, the per-function probes, the full check in the image, a plan task's check, and the
  scripts and job that made them.
- `logs/`: job 16274611's log.
- `scripts/`: the submit scripts and cron lines on ORC, home paths as `~`. `r6g_submit.sh` and `r6g_cron_lines.txt`
  are the native first attempt, withdrawn. `r6g_submit_sif.sh` and `r6g_cron_lines_sif.txt` are what runs.
- `saas6/`: the timing study's fetch and the ORC-CPU cost estimate.

Home paths, the username and the user id are scrubbed from everything here.
