# byu-vcl's workloads on BYU's supercomputer (ORC)

Everything here runs on ORC's login node, called over the open SSH connection of a claude-orc session
(`ssh orc 'bash -lc "bash ~/byu-vcl/hpc/byu_rc/orc.sh ..."'`) or by hand. The one exception is `fetch`, which runs on
the runner, in this repo's checkout. How the session and its connection come about is in [`../README.md`](../README.md).
The layout follows matsci-opt-benchmarks' `scripts/crabnet_hyperparameter/byu_rc/` (on its `claude/byu-rc-rerun`
branch), the ORC helper that has already run there. ORC's rules, partitions and limits below are the ones that README
cites from ORC's documentation. They were not looked up again for this port.

| File | What it does |
|---|---|
| [`orc.sh`](orc.sh) | Login-node entry point: `setup`, `smoke`, `submit`, `status`, `pack`, and `fetch` (runner side) |
| [`twin_orc.py`](twin_orc.py) | Its helper, standard library only: which plan jobs have runs left, the GP check's acceptance rule, status, scrubbing |
| [`smoke_cpu.sbatch`](smoke_cpu.sbatch) | Smoke test, CPU half: a job array of 4 tasks |
| [`smoke_gpu.sbatch`](smoke_gpu.sbatch) | Smoke test, GPU half: `nvidia-smi`, [`torch_check.py`](torch_check.py), [`blender_smoke.py`](blender_smoke.py), and a Vulkan/EGL probe |
| [`twin_slices.sbatch`](twin_slices.sbatch) | One task of a round 6 plan: one plan job, the steps of `twin-slices.yml`'s slice job |
| [`lpbf_render.sbatch`](lpbf_render.sbatch) | A draft: PR 488's Unreal scenes rendered on one GPU |

## Layout on ORC

| Path | What |
|---|---|
| `~/byu-vcl` | this repo, a partial clone (`git clone --filter=blob:none`): every branch's history, files fetched as a checkout needs them |
| `~/vcl_hpc/logs/` | every job's Slurm log (`<job name>_<job id>[_<task>].out`) |
| `~/vcl_hpc/smoke/<UTC stamp>/` | one smoke test's results; `latest` points at the newest |
| `~/vcl_hpc/twin6/<plan>/` | one round 6 plan: its file, the `commit` it was first submitted from, one git worktree a job (`jobs/job-<k>`), and `stage/rows-<plan>-<k>/` |
| `~/vcl_hpc/apps/` | Blender (`blender-5.2.5-linux-x64`) |
| `~/vcl_hpc/lpbf_work/` | PR 488's GPU computer (`LPBF_WORK`): `lpbf/` and the engine in `ue/UnrealEngine` |
| `~/vcl_hpc/fetch/` | the tarballs `fetch` copies back |
| `~/.conda/envs/vcl-gpu`, `~/.conda/envs/twin6` | the smoke test's PyTorch, and the twin's pinned environment |

Home has 2 TiB and 2 million files and is backed up. `~/nobackup/autodelete` deletes files unused for 12 weeks, and
programs should not be installed there. Check use with `orcquota` (`orc.sh status` runs it).

## Setting up

The session does this itself over the connection. The first one did, on 2026-12-06:

```bash
git clone -q --filter=blob:none https://github.com/vertical-cloud-lab/byu-vcl.git ~/byu-vcl
git -C ~/byu-vcl fetch -q origin <branch> && git -C ~/byu-vcl checkout -q -B <branch> FETCH_HEAD   # to run a branch
bash ~/byu-vcl/hpc/byu_rc/orc.sh setup smoke                # PyTorch (CUDA 12.6 build), numpy, Blender 5.2.5
```

`setup smoke` took about 10 minutes on the login node, nearly all of it the PyTorch download and install on the
NFS home. It is safe to repeat: it skips an environment or a Blender that is already there. Run it detached
(`setsid nohup bash -lc '...' > ~/vcl_hpc/logs/setup-smoke.log 2>&1 < /dev/null &`) so a dropped connection can't
leave a half-made environment, which the next `setup` would then skip. When polling for it, `pgrep -f "orc.sh setup"`
matches the polling shell's own command line; use `pgrep -f "orc[.]sh setup"`.

Downloads and builds happen on the login node: compute nodes have no internet, and GPU nodes shouldn't be used for
builds. A login-node process may use an hour of CPU time, which these stay well inside.

## 1. Smoke test

```bash
bash ~/byu-vcl/hpc/byu_rc/orc.sh smoke           # submits both halves; ORC picks the QOS and the partition
bash ~/byu-vcl/hpc/byu_rc/orc.sh status smoke    # queue, GPU types, node features, quota, and the results so far
```

then, on the runner, `bash hpc/byu_rc/orc.sh fetch smoke`, which writes `hpc/byu_rc/results/smoke/<stamp>/` with a
`summary.md` to commit.

- **CPU half:** an array of 4 one-CPU tasks. Each reports its node, CPU model and CPU count, and times the same
  arithmetic.
- **GPU half**, on one GPU (`GPUS`, default `l40s:1`):
  1. `nvidia-smi`: the card, its memory and the driver.
  2. [`torch_check.py`](torch_check.py): a float64 matrix product on the GPU against the CPU's, and float32
     throughput. The environment's torch is the CUDA 12.6 build so that it runs on drivers older than CUDA 13 wants
(the L40S nodes' driver, 580.196.07, supports CUDA 13.0, so either works);
     `TORCH_INDEX=https://download.pytorch.org/whl/cu130 bash orc.sh setup smoke` (after
     `conda env remove -n vcl-gpu`) picks another.
  3. [`blender_smoke.py`](blender_smoke.py): headless Blender 5.2.5 LTS (the official build, checked against
     Blender's published sha256) renders one 640×360 frame of its default scene in Cycles on the GPU, OptiX first,
     then CUDA. It fails rather than fall back to the CPU. Checked on a GitHub runner, which has no GPU: it stops with
     "Cycles found no OptiX or CUDA device", and the same script with the GPU requirement lifted rendered the frame.
  4. **Vulkan and EGL:** whether NVIDIA's Vulkan ICD and EGL library are on the node. Cycles needs neither, so step 3
     can pass on a node where Unreal (which renders through Vulkan) or Blender's EEVEE (EGL with no display) can't
     start. This is the step that says whether section 3 is possible.

**No QOS is set by default.** ORC then puts the CPU array on `normal` (partition `m8`) and the GPU job on the L40S
partition, `m13l`. The `test` QOS can't take the smoke test: it allows 1 running and 3 submitted jobs per user and
refuses anything more at submission (`DenyOnLimit`), so the 4-task array is refused (`QOSMaxSubmitJobPerUserLimit`),
and `m13l` admits only the `gpu`, `gstandby` and `standby` QOSes ("Requested node configuration is not available").
`QOS_SMOKE=<qos>` sets one for both halves. `sbatch --test-only <the same options>` checks a submission without
making a job.

**The first run, 2026-12-06** ([`results/smoke/20261206T033849Z/summary.md`](results/smoke/20261206T033849Z/summary.md)):
everything passed, and both halves started the second they were submitted, on a Saturday evening.

| | Partition, QOS | Node | Result |
|---|---|---|---|
| CPU array, 4 tasks | `m8`, `normal` | m8-17-1, m8-17-10 | Xeon E5-2670 v3 (Haswell); 7 to 9 s a task |
| GPU job | `m13l`, `gpu` | m13l-1-1 | NVIDIA L40S (46 GB), driver 580.196.07; 48 s in all |
| PyTorch | | | 2.14.1+cu126, capability 8.9; float64 product within 4e-15 of the CPU's; 43 TFLOP/s float32 |
| Blender | | | 5.2.5 LTS, Cycles on OptiX, 640×360 at 64 samples in 3.2 s |
| Vulkan, EGL | | | NVIDIA's ICD installed, `vulkaninfo` lists the L40S (and llvmpipe), NVIDIA EGL present |

`fetch` adds Slurm's accounting (`sacct.txt`) to the results, and the summary's jobs table takes partition, QOS,
node, queue wait and run time from it. Blender's log warns about PulseAudio and HIP; both are harmless.

## 2. The twin's round 6 plans

The same plans `twin-slices.yml` runs on GitHub's runners (`vertical-lab/out/twin6/slices/<plan>.json`, made by
`python -m twin.bench6 plan`, on PR 427's branch `claude/twin-round6`), as one Slurm job array per plan, **one task
per plan job**. Each task takes the steps of the workflow's slice job and writes the same files. `fetch` then does
what its fold job does, so the rows land in the same files and `python -m twin.bench6 fold` works unchanged.

```bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
bash $ORC setup twin                                    # once: Python 3.14.4, torch 2.15.0 CPU, out/twin6/requirements.txt
bash $ORC submit twin out/twin6/slices/tier1b.json      # the jobs with runs left (all of them, the first time)
bash $ORC status twin out/twin6/slices/tier1b.json      # any time: each job's rows, checkpoints and last GP check
bash $ORC submit twin out/twin6/slices/tier1b.json      # again whenever status shows jobs with runs left
```

and on the runner, on the plan's branch: `bash hpc/byu_rc/orc.sh fetch twin out/twin6/slices/tier1b.json`, then the
`git add -f` it prints, and a commit.

**What a task does** ([`twin_slices.sbatch`](twin_slices.sbatch)), in its job's own git worktree
(`~/vcl_hpc/twin6/<plan>/jobs/job-<k>`), as each runner has its own checkout:

1. `ci/twin_slices.py check-tree`: `vertical-lab/twin` is the engine the plan was made for (`twin_tree`). `submit`
   also checks this before it fixes the plan's commit.
2. `python -m twin.gpcheck6`, before any row is made (below).
3. `python -m twin.bench6 ids <its run ids> --slice <plan>-<k> --workers $CPUS --hours $HOURS`. Rows go to
   `out/twin6/runs/<experiment>.slice-<plan>-<k>.jsonl` (the same file in every wave), event logs to `out/twin6/events/`,
   and a run still going at `HOURS` stops at its next simulated day and is saved to `out/twin6/checkpoints/`.
4. `ci/twin_slices.py manifest`, staged to `~/vcl_hpc/twin6/<plan>/stage/rows-<plan>-<k>/`, the layout of the
   workflow's `rows-<plan>-<k>` artifact. It runs on every exit, including a time limit or preemption (SIGTERM).

The worktree stays put between tasks, so its checkpoints are simply there for the job's next task. It doesn't need
the workflow's `ckpt-<plan>-<k>` artifacts or `resume_run_id`. The plan's commit is fixed at its first `submit`
(`~/vcl_hpc/twin6/<plan>/commit`) and the worktrees never move, so later pushes to the branch, including the rows
`fetch` commits, don't disturb a running plan. Run a plan on ORC or on Actions, not both at once.

**The reproducibility caveat** ([`vertical-lab/notes/twin_round6.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/claude/twin-round6/vertical-lab/notes/twin_round6.md),
section 5, and `twin-slices.yml`). BOFN and pKGFN rows are reproducible only as far as each node computes what the
reference node did. Round 5's rows differed across CPU models. Round 6's `TWIN_PIN=portable` pins numpy's kernels,
MKL's branch and OpenBLAS's blocking. On tier 1's own runners, Intel Xeons (8370C, 8573C, 6975P-C) still differ
from the AMD reference in torch's BLAS and vector-math probe groups, in the last bits, while every run's row, event
log, GP state and network output match. ORC's nodes are a mix of CPU families and generations, and its OS (RHEL 9)
has a different glibc and Python build from the Ubuntu runners. So **every task reruns the committed GP rows on its
own node before it makes a row**: a requeued task reruns them on its new node too. Exit 1 is accepted only by the
workflow's rule (`twin_orc.py accept-gpcheck`): torch's BLAS and math probe groups alone differ, and every run
matches. That is checked here against tier 1's real records, accepting the Xeon 8573C's (job 2) as the workflow did.
One change, stricter than the workflow's rule: round 6b's and 6c's short runs (`runs_dec4`, `runs_r6c`) count among
the runs that must match. The workflow's rule looks only at tier 1's runs and the late runs, although tier 1b's own
rows are round 6b's. Any other difference stops the task with no row made, its `gpcheck.json` says which group or
run differed, and `status` shows the verdict per job. To keep a whole plan on one CPU family, pass
`CONSTRAINT=<feature>`. `orc.sh status` lists the node features.

ORC's CPU partitions, from `sinfo` on 2026-12-06: `m8` (64 nodes of 24-core Haswell Xeons, where the
smoke test's array landed with no constraint), `m9` (256 nodes, 28-core Broadwell), `m12` (136 nodes, 128-core
AMD Zen 3, feature `zen3`) and `m14` (2 nodes, 128-core Intel with AVX-512). `CONSTRAINT=zen3` is the nearest
family to the AMD reference; whether the GP check passes there is untested.

**Size and time.** A task is one runner's work: `CPUS=4` workers (each run single-threaded under the pin), `MEM=16G`,
as on a 4-vCPU runner. The plans' jobs were packed for 5.2-hour waves on runners. ORC's tasks get
`TIME=24:00:00` and `--hours 23` (the limit less an hour for the GP check and the last day's save), so most jobs
finish in one task. tier 1b's jobs hold about 30 CPU-hours each on an EPYC 9V45, and its longest runs about 9
hours (up to 12 at the grid's high end). More CPUs barely help, since a job's two long runs set its length. Neither
`CPUS` nor `HOURS` changes a row: each run is its own process, and a run carried on from a checkpoint gives the row
an unbroken run gives (the notes, section 10).

**Preemption.** The default is `QOS=normal`, which isn't preempted. A run saves only at `HOURS`, so a killed task
loses everything its runs did since their last save. `QOS=standby` reaches more nodes but can be killed at any
time. The task is requeued (`--requeue`, safe here: it starts from the GP check and skips runs with rows), and if
Slurm cancels instead, the next `submit` sends it again. With standby, use a short `TIME` (say `04:00:00`) so each
save comes sooner.

**Resubmitting.** `submit` sends every job that still has runs without a row in its worktree and isn't pending,
running or requeued (job name `twin6-<plan>`, array task id = plan job number). That covers preempted, timed-out
and failed tasks, and jobs whose GP check refused their node. A job that fails every time goes back in every time,
so read `status` and `~/vcl_hpc/logs/twin6-<plan>_*` after the first round. A run that raises is written to
`runs/*.slice-<plan>-<k>.errors.jsonl` and retried by the next submit, as the workflow's next wave would.

**Bringing rows back.** `fetch twin` (runner) calls `pack twin` (ORC), which tars `stage/`, replaces home paths and the
username in logs and error tracebacks, and refuses to pack if a row or an event log holds either. Then it copies the
tarball over the connection and runs `ci/twin_slices.py fold`: rows merged one per run id, event logs, each job's
GP check and manifest, and `out/twin6/slices/<plan>/status.md` with its carry-on line pointed at `orc.sh submit`.
Fetching again after each round only adds the new rows.

## 3. LPBF videos in Unreal (PR 488): a draft

[`lpbf_render.sbatch`](lpbf_render.sbatch) runs the GPU computer's half of `lpbf-videos/unreal` (`box/chain.sh`:
build, render and encode, scene after scene, in PR 488's two lanes) on one GPU, without root. `box/setup.sh` and
the other box scripts already work without root: they skip `apt` and the `ue4` user, and render with
`-RenderOffscreen`, so no display is needed. **Not run yet.** It needs, in order:

1. **The smoke test's Vulkan line to show NVIDIA's ICD** on an L40S node. Unreal renders through Vulkan. **Met on
   2026-12-06:** `nvidia_icd.x86_64.json` is installed on m13l-1-1, `vulkaninfo` lists the L40S, and NVIDIA's EGL
   library is there. Whether Unreal's `-RenderOffscreen` actually starts is still to be tried. One of the four L40S
   nodes, m13l-2-2, also has an `xorg` feature (`CONSTRAINT=xorg`), if a display server turns out to be needed.
2. **A graphics-capable card:** `GPUS=l40s:1` (48 GB, with RT cores, general access). The A100, H100, H200 and B200
   are compute cards without RT cores.
3. **The engine**, Unreal Engine 5.8.4 for Linux: a 37 GiB zip, 72 GB and about 300,000 files unpacked. Epic's
   sign-in doesn't work from a datacenter, so as on 12-01, a person signs in on their own computer and copies the
   download's pre-signed link, good for under an hour. Paste it into your own terminal on ORC, never a thread:
   `bash ~/byu-vcl/hpc/byu_rc/orc.sh setup lpbf <PR 488's full head commit> '<link>'`. That sets up
   `lpbf-videos/unreal` at the commit, downloads the zip, and prints the CPU job that unpacks it.
4. **The bundles:** `bash ~/vcl_hpc/lpbf_work/lpbf/byu-vcl/lpbf-videos/unreal/box/fetch.sh <the eleven URLs in
   lpbf-videos/README.md>` on the login node. It needs `zstd`.
5. **ffmpeg** on the PATH for `encode.sh` (`module load ffmpeg`, if ORC has one), and room for about 30,000 1080p
   PNG frames (roughly 100 GB; set `LPBF_WORK` under `~/nobackup/autodelete` if home is short).

Then `bash orc.sh submit lpbf` (both lanes, `TIME=04:00:00`: 1 h to 1 h 55 min on an RTX PRO 6000 on 12-01; an
L40S is likely slower, unmeasured), or `bash orc.sh submit lpbf video2_install` for one scene. The script waits while
any chain, editor or encode of its own is running. The videos come back by `scp orc:vcl_hpc/lpbf_work/lpbf/out/...`
to the runner. The gated job has no YouTube or Hugging Face credential, so uploading them needs a plain run or a
person (or `HF_TOKEN` added to the job's env, your call).

## Settings

Environment variables for `orc.sh`, e.g. `QOS=standby TIME=04:00:00 bash orc.sh submit twin <plan>`:

| Variable | smoke | twin | lpbf | What |
|---|---|---|---|---|
| `QOS` / `QOS_SMOKE` | none | `normal` | none | `standby` is preemptable; empty leaves it to ORC, which gave the smoke test `normal` on `m8` and `gpu` on `m13l` (`m13l` admits only `gpu`, `gstandby`, `standby`) |
| `TIME` | 10 / 30 min | `24:00:00` | `04:00:00` | `--time` (required on ORC) |
| `HOURS` | | `TIME` less 1 h | | `bench6 ids --hours` |
| `CPUS`, `MEM` | 1, 1G / 4, 16G | `4`, `16G` | 16, 64G | per task (`--mem` is required on ORC) |
| `GPUS` | `l40s:1` | | `l40s:1` | `orc.sh status` lists the type names |
| `CONSTRAINT` | | | | `--constraint`, e.g. one CPU family for a whole plan |
| `EXCLUDE` | A100 nodes | | A100 nodes | GPU jobs skip `cs-1-2,dw-1-5,dw-2-4`, whose jobs also see an eighth GPU outside Slurm (matsci-opt-benchmarks found two tasks on one); `EXCLUDE=` allows them |
| `THROTTLE` | | | | most tasks of an array running at once |
| `REPO`, `VCL_HPC_DIR` | | | | `~/byu-vcl`, `~/vcl_hpc` |
| `GPU_ENV`, `TWIN_ENV`, `BLENDER_VERSION`, `TORCH_INDEX` | | | | `vcl-gpu`, `twin6`, `5.2.5`, the CUDA 12.6 index |

**Partitions and limits, done the matsci-opt-benchmarks way.** No partition is set: the scheduler picks it.
`--time` and `--mem` are always set. GPU types: the L40S (16, general access) is the default because it is the one
documented type name. P100s are general access too (`--gpus=1 --constraint=pascal`), A100s only under standby, and
H200s partly. Jobs on the L40S, P100 and most preemption-only nodes may run up to 3 days. The account may have 5,000
jobs pending or running across its users (each array task counts), and array task ids stop at 5,000, which a
round 6 plan (at most 20 jobs) never reaches.

## Monitor

- `squeue --me`, `sacct -X -j <jobid> --format=JobID,State,Elapsed,NodeList`, and `whypending <jobid>`.
- Group priority: `sshare -a -l -A <account>`.
- **Resubmitting on a schedule:** ORC's docs point to cron on the login nodes for automation. For example, every
  3 hours: `17 */3 * * * bash -lc 'bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier1b.json' >> ~/vcl_hpc/logs/cron.log 2>&1`
  (`crontab -e`; remove it once `status` shows nothing left).
