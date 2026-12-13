# byu-vcl's workloads on BYU's supercomputer (ORC)

Everything here runs on ORC's login node, called over the open SSH connection of a claude-orc session
(`ssh orc 'bash -lc "bash ~/byu-vcl/hpc/byu_rc/orc.sh ..."'`) or by hand. The one exception is `fetch`, which runs on
the runner, in this repo's checkout. How the session and its connection come about is in [`../README.md`](../README.md).
The layout follows matsci-opt-benchmarks' `scripts/crabnet_hyperparameter/byu_rc/` (on its `claude/byu-rc-rerun`
branch), the ORC helper that has already run there. ORC's rules, partitions and limits below are the ones that README
cites from ORC's documentation. They were not looked up again for this port.

| File | What it does |
|---|---|
| [`orc.sh`](orc.sh) | Login-node entry point: `setup`, `handoff`, `unpack`, `smoke`, `submit`, `status`, `pack`, and `fetch` (runner side) |
| [`twin_orc.py`](twin_orc.py) | Its helper, standard library only: which plan jobs have runs left, the GP check's acceptance rule, status, scrubbing |
| [`smoke_cpu.sbatch`](smoke_cpu.sbatch) | Smoke test, CPU half: a job array of 4 tasks |
| [`smoke_gpu.sbatch`](smoke_gpu.sbatch) | Smoke test, GPU half: `nvidia-smi`, [`torch_check.py`](torch_check.py), [`blender_smoke.py`](blender_smoke.py), and a Vulkan/EGL probe |
| [`twin_slices.sbatch`](twin_slices.sbatch) | One task of a round 6 plan: one plan job, the steps of `twin-slices.yml`'s slice job |
| [`lpbf_render.sbatch`](lpbf_render.sbatch) | PR 488's Unreal scenes rendered on one L40S |
| [`handoff_watch.py`](handoff_watch.py) | On the runner: waits for a person's encrypted engine link in a thread (section 3) |

## Layout on ORC

| Path | What |
|---|---|
| `~/byu-vcl` | this repo, a partial clone (`git clone --filter=blob:none`): every branch's history, files fetched as a checkout needs them |
| `~/vcl_hpc/logs/` | every job's Slurm log (`<job name>_<job id>[_<task>].out`) |
| `~/vcl_hpc/smoke/<UTC stamp>/` | one smoke test's results; `latest` points at the newest |
| `~/vcl_hpc/twin6/<plan>/` | one round 6 plan: its file, the `commit` it was first submitted from, one git worktree a job (`jobs/job-<k>`), and `stage/rows-<plan>-<k>/` |
| `~/vcl_hpc/apps/` | Blender (`blender-5.2.5-linux-x64`) |
| `~/vcl_hpc/lpbf_work/` | PR 488's GPU computer (`LPBF_WORK`): `lpbf/` (the project, bundles, frames, logs, and `out/` with the videos, `timing.tsv` and `status.txt`), the engine in `ue/UnrealEngine` and Epic's zip in `ue/engine.zip`, its shader cache in `ue/ddc`, and `jobs.txt` |
| `~/groups/<the lab's group>/unreal/5.8.4/` | the engine's lasting copy in the lab's group directory (`<group dir>/unreal/5.8.4`): `engine.zip`, `UnrealEngine/`, `MANIFEST.txt` (section 3) |
| `~/vcl_hpc/handoff/` | the engine link's handoff (mode 700): the one-time key and certificate, then the block and `ue.curl`, all deleted once the download starts but the certificate |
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
bash $ORC setup twin-sif                                # once: the image the tasks run in (below, "The image")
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
family to the AMD reference. Natively the GP check fails there, as on every ORC node; inside the image below it
matches.

### The image (`TWIN_SIF`)

Natively, ORC fails the GP check (issue 557, 2026-12-11): six tasks of `decade_pkgfn3` and `decade_bofn3` and four
of `saas_max`, on `m12`'s EPYC 7763s, the CPU model that matched on GitHub, stopped with the `numpy_math` probe group
and every GP run differing. The cause is libm. The references were made on GitHub's Ubuntu 26.04 runners, whose
`libc6` is Ubuntu's `amd64v3` build (glibc 2.43 compiled for x86-64-v3, so with FMA), and ORC's RHEL 9 has glibc
2.34. They differ in the last bits of `exp2`, `cbrt`, `hypot`, `arcsinh` and `arctanh`. Even a plain `ubuntu:26.04`
image, with the baseline `amd64` glibc, still differs in `exp2`, `cbrt` and `hypot`.

So a plan's tasks can run in an Apptainer image: `ubuntu:26.04` (pinned by digest) with two of the runners' own
packages, their `amd64v3` builds, unpacked over it. They come from Launchpad and are checked against the sha256 in
Ubuntu's index:

- `libc6`, for the libm.
- `git`, because `bench6` writes the commit and twin tree into every row, and `check-tree` compares the tree.

The conda environment is the same one, from the shared home: only the C library under it changes. In that image on
an EPYC 7763, `python -m twin.gpcheck6` matched outright: exit 0, every probe group (torch's too) and every run, in
485 s.

```bash
bash $ORC setup twin-sif      # once, on a login node: ~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif CONSTRAINT=zen3 bash $ORC submit twin out/twin6/slices/<plan>.json <branch>
```

The plan keeps the image (`~/vcl_hpc/twin6/<plan>/sif`) as it keeps its commit, so later submits and cron lines use
it without `TWIN_SIF`. Delete that file to go back to running natively. Each task still runs the GP check first, now
inside the image, so a node that differs anyway makes no rows. The image needs an x86-64-v3 CPU (AVX2, FMA), which
every ORC CPU partition has.

Inside the image, each Python step runs as `apptainer exec --cleanenv`, so nothing from RHEL's environment
reaches it. The variables the twin reads (every `TWIN*`, `PYTHONHASHSEED`, `XLA_FLAGS`) are passed on by name. The
image sees `$HOME` (the environment and the worktrees) and `/tmp`.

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

## 3. LPBF videos in Unreal (PR 488)

[`lpbf_render.sbatch`](lpbf_render.sbatch) runs the GPU computer's half of `lpbf-videos/unreal` (`box/chain.sh`:
build, render and encode, scene after scene, in PR 488's two lanes) on one L40S, without root and without a display:
the box scripts skip `apt` and the `ue4` user when they aren't root, and Unreal renders with `-RenderOffscreen`. With
no scenes named, it leaves out every scene whose video is already in `out/` (`REDO=1` renders those too), so
`submit lpbf` can simply be run again after a failure, and does only what is left.

**First run, 2026-12-06** ([`results/lpbf/20261206T062408Z/summary.md`](results/lpbf/20261206T062408Z/summary.md)): one scene, `video2_install`
(3,551 frames at 1080p, 919 meshes, 223 materials), built, rendered and encoded on one L40S (m13l-1-2), with Lumen
and hardware ray tracing and no display. The editor took SDL's `dummy` video driver under `-RenderOffscreen`, passed
Unreal's Vulkan SM6 and SM6 ray-tracing profile checks, and made its device on the L40S (Vulkan 1.4.312, driver
580.196.07). `CONSTRAINT=xorg` wasn't needed.

| Step | ORC: one L40S, 16 cores of a Xeon Platinum 8562Y+, NFS home | 12-01: a rented RTX PRO 6000, 16 vCPU, local disk |
|---|---|---|
| Engine download (39.8 GB) | 8 min on the login node, one `curl` connection, about 84 MB/s | 7 min 45 s, `aria2c` with 8 connections |
| Unpack (300,000 files) | 65 min, CPU job on `m8` (NFS) | 16 min |
| Build, the editor's first start | 12 min 11 s: 8 min 31 s until the build script ran (the engine's shaders compile once; 62 s of that is Zen, below), then 188 s of build | about 6 min of first start, then 75 to 140 s a build (video 2, with 745 objects then: 126 s) |
| Render | 11 min 15 s: 3 min 48 s to the first frame, then 3,551 frames in 7 min 15 s, **0.123 s a frame** | about 50 s to start, then 0.14 to 0.2 s a frame alone |
| Encode (x264 `slow`, CRF 16) | 2 min 39 s on the same node | 3 to 4 min, beside another render |

The GPU ran 56 to 91% busy with 5.3 to 5.7 GB of its 46 GB in use, so a second lane (`chain.sh --lane b`) would
probably fit on the same card, as it did on 12-01. (It fits, but it doesn't render any faster: see the second run.)
The video (118.4 s, 50.6 MB) is on ORC at
`~/vcl_hpc/lpbf_work/lpbf/out/video2_install.mp4`, and its frames at `~/vcl_hpc/lpbf_work/lpbf/frames/video2_install/`.

![Six evenly spaced frames of video2_install rendered on ORC's L40S](results/lpbf/20261206T062408Z/contact.jpg)

What the two runs ran into, all fixed here except item 6:

1. **The first link didn't open on ORC, which runs in FIPS mode.** The block has to be encrypted with OAEP (below).
2. **The first bundle fetch went to `~/lpbf/bundles`**, because the printed command didn't set `LPBF_WORK`. They were
   moved by hand, and `setup lpbf` now fetches them itself.
3. **`box/engine.sh ZIP` detaches its unzip**, so the CPU job `setup lpbf` used to print would have ended at once and
   taken the unzip with it. `orc.sh unpack lpbf` runs the unzip in the job.
4. **The first encode failed** with "Unrecognized option 'preset'". ORC has two builds of ffmpeg 7.0.1, and the
   unversioned `module load ffmpeg` gives `ffmpeg/7.0.1-pzg5pll`, which has no libx264. The job now loads
   `ffmpeg/7.0.1-3nxkwho` (`FFMPEG_MODULE`). The render job was still in its wait loop, so the encode went again
   inside it (`srun --jobid=<job> --overlap bash <script>`, with that module), on the same node.
5. **The editor logs its user id.** As each session ends it tries to send usage data to Epic, with a login id made
   of the node's machine id and the ORC user id in hex (`loginid=`, `UserID=`). The compute nodes have no route out
   ("Network is unreachable"), so nothing was sent, but the failed upload is logged with the id in it. `orc.sh pack`
   now replaces it, along with the decimal user id, the username and home paths.
6. **Zen, Unreal's local cache server, can't start on the NFS home.** It can't take its lock in `~/.config/Epic`
   (err 9), so every editor start waits 62 s, then falls back to the file cache there (random writes about 4 MB/s).
   Not fixed. Pointing Zen's data at a node-local disk might help.
7. **`submit lpbf` with no scenes would have rendered `video2_install` again** (2026-12-09) and overwritten its video,
   since `chain.sh` renders whatever it is given. The job now leaves out scenes whose video is already in `out/`.
8. **The job's libx264 check reported none, though the encodes worked** (2026-12-09). `ffmpeg -encoders | grep -q
   libx264` under `pipefail`: `grep -q` stops at the first match, ffmpeg dies of SIGPIPE, and the pipeline counts as
   failed. Both checks (the job's and `setup lpbf`'s) now use `grep -c`.
9. **`status lpbf` read the running render as "gone without an exit code"** (2026-12-09). `box/status.sh` checks each
   step's pid with `kill -0`, which only answers on the node the render runs on. `status lpbf` now runs it there
   (`srun --jobid=<render job> --overlap`), which also fills in its GPU line.
10. **`status lpbf` took minutes** (2026-12-09). It ran `du -sh` over the engine and over the whole work folder, which
    walks the engine's 300,000 files over NFS each time (over 90 s for the engine alone). It now names the engine's
    folder and adds up the videos; `orcquota`, which `status` prints first, has the home's total.

**Second run, 2026-12-09** ([`results/lpbf/20261209T031955Z/summary.md`](results/lpbf/20261209T031955Z/summary.md)):
the other ten scenes, in PR 488's two lanes, as one job (16207489) on one L40S (m13l-2-2). It waited 2 min 49 s in
the queue and ran 1 h 52 min 40 s. Every step exited 0, so nothing was resubmitted. Every scene's printer CAD is DAL
`61c286c`, PR 488's pin: all eleven bundles were cooked after the pin moved there on 12-05. So they don't show DAL PR
266's head, `811d3c6`, which is 209 commits later; seven of those commits change `cad/lpbf_low.py`.

| Scene | Lane | Frames | Build | Render: to the first frame, then a frame | Encode | Video |
|---|---|---|---|---|---|---|
| `video1_intro` | a | 120 | 4 min 50 s | 2 min 26 s, 0.132 s | 4 s | 4.0 s, 1.4 MB |
| `video1_kit` | a | 308 | 3 min 20 s | 2 min 29 s, 0.462 s beside 4a | 9 s | 10.3 s, 5.9 MB |
| `video1_chamber` | a | 661 | 3 min 53 s | 2 min 36 s, 0.434 s beside 4a | 31 s | 22.0 s, 7.6 MB |
| `video1_parts` | a | 202 | 3 min 40 s | 2 min 36 s, 0.398 s beside 4a | 6 s | 6.7 s, 1.5 MB |
| `video1_module` | a | 611 | 3 min 26 s | 2 min 32 s, 0.434 s beside 4a | 14 s | 20.4 s, 3.5 MB |
| `video1_process` | a | 1,165 | 3 min 43 s | 2 min 32 s, 0.134 s | 47 s | 38.8 s, 17.5 MB |
| `video1_tray` | a | 645 | 3 min 28 s | 2 min 28 s, 0.113 s | 24 s | 21.5 s, 11.0 MB |
| video 1 joined (`video1_build`) | a | | | | 31 s | 121.4 s, 49.5 MB |
| `video4b_print` | a | 6,441 | 5 min 20 s | 2 min 29 s, 0.121 s | 6 min 2 s | 214.7 s, 146.1 MB |
| `video3_robots` | a | 2,941 | 4 min 33 s | 2 min 30 s, 0.115 s | 2 min 41 s | 98.0 s, 42.3 MB |
| `video4a_powder` | b | 13,308 | 9 min 12 s | 2 min 38 s, 0.135 s alone, 0.468 s beside video 1 | 11 min 29 s | 443.6 s, 241.8 MB |

From the first build's start (03:22:54 UTC) to the last encode's end (05:10:58): 1 h 48 min for 26,402 frames.

**Two lanes on one L40S overlap everything except the rendering.** Measured from the frames' own times: with one scene
rendering, the card made 7.8 frames a second; with two at once, 4.4 between them, each at 0.40 to 0.47 s a frame
instead of 0.11 to 0.14 s. A single render already kept the card 56 to 91% busy on 12-06. The second lane still paid
for itself. Between the first frame and the last, for 36 minutes neither lane was rendering: they were building,
starting the editor (2.5 minutes before every first frame) or encoding. Done in one lane, the same steps would have
taken about 2 h 27 min (the measured builds, starts and encodes, and every frame at 0.121 s), against the 1 h 48 min
measured. Two ways to keep the overlap without the contention, both untested: one render at a time across the lanes
(a render lock in PR 488's `box/chain.sh`), or lane b as a second job on a second card (it already has its own copy
of the project).

The videos are on ORC in `~/vcl_hpc/lpbf_work/lpbf/out/`. All twelve of them (579 MB: the ten scenes, video 1 joined,
and 12-06's `video2_install`) are also attached to the draft release `orc-lpbf-2026-12-09`, each checked by sha256 at
both ends. The summary lists each one's size and sha256.

![Six evenly spaced frames of video4b_print rendered on ORC's L40S](results/lpbf/20261209T031955Z/video4b_print/contact.jpg)

Space, after the second run (`orcquota`: home at 216.0 GiB of 2 TiB and 664,134 of 2 million files; the group
directory at 149.0 GiB and 642,937 files, the kept engine among them):

| What | Size | Files |
|---|---|---|
| `lpbf_work/ue/engine.zip` | 37.1 GiB | 1, kept (a second copy is in the group directory) |
| `lpbf_work/ue/UnrealEngine` | 71.8 GiB | 300,025 |
| `lpbf_work/lpbf/frames`, all eleven scenes | 70.6 GiB | 29,953, about 2.5 MB each (`video4a_powder`'s alone: 32.5 GiB) |
| `lpbf_work/lpbf/bundles` | 1.0 GiB | 6,630 |
| `lpbf_work/lpbf/project`, `project_b` (lane b's copy) and `out/` | 1.7 GiB | 8,232 |
| `<group dir>/unreal/5.8.4` | 108.8 GiB | 300,028: the zip, its `.sha256`, `MANIFEST.txt` and the engine |

To render again, from a fresh setup or after a failure:

~~~bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
bash $ORC setup lpbf <PR 488's full head commit>   # the project and the bundles; the engine is already on ORC (below)
GPUS=l40s:1 bash $ORC submit lpbf                  # both lanes, less the scenes already in out/; or name the scenes
bash $ORC status lpbf                              # the jobs, the engine and its kept copy, box/status.sh, the videos
~~~

then, on the runner, `bash hpc/byu_rc/orc.sh fetch lpbf [SCENE ...]` (by default, every scene this run has started):
Slurm's accounting of the run's jobs, `chain.sh`'s timing rows and log, the kept engine's `MANIFEST.txt`, and per
scene a contact sheet of 6 evenly spaced frames (`contact.jpg`; `FRAMES=1` adds the frames as full-size PNGs), the
frames' times, the video's size and sha256, the build's result and the head, notes and tail of each Unreal log. They
land in `hpc/byu_rc/results/lpbf/<the render's submission stamp>/`, so fetching again as scenes finish refreshes the
same folder, with a `summary.md` that has a row per scene. The videos stay on ORC
(`~/vcl_hpc/lpbf_work/lpbf/out/<scene>.mp4`, and video 1 joined as `video1_build.mp4`): a claude-orc job has no
YouTube or Hugging Face credential. On 2026-12-09 they went to a **draft** release instead (`orc-lpbf-2026-12-09`,
which only the repo's writers can see), each copied from ORC through the runner with `scp
orc:vcl_hpc/lpbf_work/lpbf/out/<scene>.mp4`, checked by sha256 at both ends, and attached one at a time.

### The engine's lasting copy

Since 2026-12-09 the engine is on ORC twice, so no run has to fetch it from Epic again:

- in `~/vcl_hpc/lpbf_work/ue` as before, the zip and the engine unpacked (home: backed up, never deleted for disuse);
- and in the lab's ORC group directory, `<group dir>/unreal/5.8.4/`, which the account reaches as
  `~/groups/<the lab's group>/unreal/5.8.4` (`VCL_GROUP`, `UE_KEEP`). Anyone in the group can read it.

| In `<group dir>/unreal/5.8.4/` | What |
|---|---|
| `engine.zip` | Epic's `Linux_Unreal_Engine_5.8.4.zip`, 39,819,212,076 bytes, sha256 `cdff1e0c02010eb4fcf9c38d293cfd0f1afda09272256c146d73db52f570f607` (also in `engine.zip.sha256`) |
| `UnrealEngine/` | the engine unpacked: 300,025 files and links, 76,969,550,711 bytes |
| `MANIFEST.txt` | the version, the checks below, and when and from where it was copied |

`orc.sh keep lpbf` made it, in a CPU job ([`keep_engine.sbatch`](keep_engine.sbatch), 8 CPUs on `m8`). On
2026-12-09 that job (16207719) took 41 minutes, nearly all of it NFS working through 300,000 small files:

1. **The zip**, copied in 2 min 18 s, then checked with `sha256sum` against the source, both sums at once
   (3 minutes more). It ran beside step 2.
2. **The engine.** Listing it took 5 minutes. The folders went first, then the files and links with 8 copy streams:
   19 minutes, where one stream unzipping onto NFS had taken 65 on 2026-12-06. It was checked by its file count and
   by a listing of every file's path, size and type: 300,025 in the source and in the copy, and the two listings are
   identical. It was also checked against the zip's own list, which has 299,959 files, none of them missing. The
   other 66 are Python's `__pycache__`, which the editor wrote on its first start.
3. **`chmod -R g+rX`** (14 minutes), and `MANIFEST.txt`. Everything is in the group directory's group: folders
   `drwxr-sr-x`, files `rw-r--r--`, programs `rwxr-xr-x`. The directory is setgid, and `cp` doesn't carry over the
   source's group, which is the user's own and would hide the copy from the rest of the group.

`setup lpbf` looks for an engine in this order, and asks for Epic's link only when it finds none:
`~/vcl_hpc/lpbf_work/ue/UnrealEngine`; then the kept `UnrealEngine/`, used in place; then the kept `engine.zip`,
unpacked into `~/vcl_hpc/lpbf_work/ue` by the unpack job. The render job also takes the kept engine in place when
`~/vcl_hpc/lpbf_work/ue` has none. The kept editor resolves all 323 of its libraries (`ldd`), and its five largest
binaries are byte for byte the same as home's. A render from it is still to come: every render so far used home's
engine. A test, `video1_intro` tagged `_kept` so that nothing is overwritten, was queued as job 16209829 and was
still waiting for an L40S when the 2026-12-09 session ended. `status lpbf` shows whether it ran. To submit it again,
compare its video with the first render's, and bring back its results:

~~~bash
LPBF_UE="$HOME/groups/<the lab's group>/unreal/5.8.4/UnrealEngine" GPUS=l40s:1 TIME=01:00:00 \
  bash ~/byu-vcl/hpc/byu_rc/orc.sh submit lpbf --tag _kept video1_intro
module load ffmpeg/7.0.1-3nxkwho && cd ~/vcl_hpc/lpbf_work/lpbf/out && \
  ffmpeg -hide_banner -i video1_intro.mp4 -i video1_intro_kept.mp4 -lavfi psnr -f null - 2>&1 | tail -n 1
bash hpc/byu_rc/orc.sh fetch lpbf video1_intro_kept   # on the runner
~~~

Untested too: running the kept copy from another member's account, where it is read-only. That should be fine: the
editor's `__pycache__` is already in it, and Python skips writing bytecode it can't.

### Handing over the engine link

Only needed if both copies above are gone. Unreal Engine 5.8.4 for Linux is a 37 GiB zip (72 GB and about 300,000
files unpacked). Epic's sign-in doesn't work from a datacenter, so as on 12-01 a person signs in on their own computer
and copies the download's pre-signed link, good for under an hour. The link must never appear in a thread, a log, a commit or a process list, so it reaches ORC
encrypted to a key that never leaves ORC:

1. **The session** runs `orc.sh handoff key` on ORC: a 3072-bit RSA key and a self-signed certificate (`CN=ue-link`,
   one day) in `~/vcl_hpc/handoff`, mode 700. It posts the certificate and its fingerprint, never the key.
2. **The person** encrypts the link to that certificate and posts the block, copying both byte for byte:

   ~~~bash
   gh api repos/vertical-cloud-lab/byu-vcl/issues/comments/<the comment with the certificate> --jq .body \
     | sed -n '/^-----BEGIN CERTIFICATE-----$/,/^-----END CERTIFICATE-----$/p' > cert.pem
   openssl x509 -in cert.pem -noout -fingerprint -sha256        # the fingerprint the session posted
   printf 'url = "%s"\n' "$LINK" > ue.curl
   openssl cms -encrypt -aes256 -in ue.curl -outform PEM -out ue.cms \
     -recip cert.pem -keyopt rsa_padding_mode:oaep -keyopt rsa_oaep_md:sha256 && rm ue.curl
   { echo '```'; cat ue.cms; echo '```'; echo "sha256 $(sha256sum ue.cms | cut -c1-64)"; } > body.md
   gh issue comment <number> --repo vertical-cloud-lab/byu-vcl --body-file body.md
   ~~~

   **OAEP is required.** ORC's login nodes run in FIPS mode (`/proc/sys/crypto/fips_enabled` is 1, crypto policy
   `FIPS:NO-ENFORCE-EMS`). Their OpenSSL won't open RSA PKCS#1 v1.5 key transport, which is what `openssl cms
   -encrypt` uses by default everywhere else. A block made without the two `-keyopt` options gets only "bad decrypt"
   (`rsa_decrypt: illegal or unsupported padding mode` under `-debug_decrypt`). On 2026-12-06 that cost a round
   trip. ORC's own `openssl cms -encrypt` picks OAEP by itself, so a test made on ORC passes either way.
3. **The session** waits for a block from that person alone: [`handoff_watch.py`](handoff_watch.py), one foreground
   call that polls every 20 s. It copies the block to `~/vcl_hpc/handoff/block.pem` and runs `orc.sh handoff open`
   there, which writes the link as a one-line curl config (`ue.curl`, mode 600, CRLF stripped) and says only whether
   it holds one https link.
4. **`setup lpbf REF ~/vcl_hpc/handoff/ue.curl`** downloads with `curl -K`, so the link stays off every command
   line. Once bytes arrive it deletes `ue.curl` with the key and the block. If the download never starts, the key
   stays, so the same block can be opened again. It refuses a link given as an argument. When the download is done
   it submits the CPU job that unzips the engine (`orc.sh unpack lpbf` does that alone). The unzip runs in the job
   itself: `box/engine.sh ZIP` detaches it, and Slurm would end it the moment the job's script ended.

### What else the render needs

- **A graphics card:** `GPUS=l40s:1` (48 GB, with RT cores, general access). The A100, H100, H200 and B200 are compute
  cards without RT cores. NVIDIA's Vulkan driver is on the L40S nodes, beside Mesa's llvmpipe, a CPU renderer that
  `vulkaninfo` also lists. The job points the Vulkan loader at NVIDIA's driver alone (`VK_ICD_FILENAMES`), so Unreal
  can't fall back to llvmpipe without saying so. One of the four L40S nodes, m13l-2-2, has an `xorg` feature
  (`CONSTRAINT=xorg`).
- **The bundles:** `setup lpbf` fetches all eleven (1.1 GB in 65 s on 2026-12-06). It sets `LPBF_WORK` first. Without
  it, PR 488's `box/common.sh` falls back to `$HOME`, which is how the first fetch put them in `~/lpbf/bundles`, where
  the render couldn't see them.
- **ffmpeg** for `encode.sh`: `module load ffmpeg/7.0.1-3nxkwho`, the one of ORC's two builds with libx264. The
  job loads it.
- **Space:** the zip (37 GiB, kept), the engine (72 GB, about 300,000 files), the shader cache, and the frames, about
  2.5 MB a 1080p PNG (29,953 frames for all eleven scenes: 70.6 GiB on 2026-12-09). Home has room (2 TiB, 2 million files), and
  so does the group directory (2 TiB, 2 million files), which holds the engine's second copy.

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
| `EXCLUDE` | A100 nodes | A100 nodes | A100 nodes | GPU jobs skip `cs-1-2,dw-1-5,dw-2-4`, whose jobs also see an eighth GPU outside Slurm (matsci-opt-benchmarks found two tasks on one); `EXCLUDE=` allows them. Twin tasks pass it too, to keep off a broken node (`m12-2-25`'s `/tmp` refused `mktemp` on 2026-12-11; a twin task falls back to the plan's directory) |
| `THROTTLE` | | | | most tasks of an array running at once |
| `REPO`, `VCL_HPC_DIR` | | | | `~/byu-vcl`, `~/vcl_hpc` |
| `GPU_ENV`, `TWIN_ENV`, `BLENDER_VERSION`, `TORCH_INDEX` | | | | `vcl-gpu`, `twin6`, `5.2.5`, the CUDA 12.6 index |
| `TWIN_SIF` | | unset, or the plan's | | an Apptainer image every Python step of a twin task runs in (`setup twin-sif`); kept with the plan (section 2, "The image") |
| `APPTAINER_MODULE` | | `apptainer/1.4.5-hehrqcp` | | the module that provides `apptainer` |
| `REDO` | | | unset | `1`: `submit lpbf` with no scenes renders the scenes whose video is already in `out/` too |
| `LPBF_SINCE` | | | the newest job's day | `pack`/`fetch lpbf`: the jobs and timing rows from this UTC day on (`YYYYMMDD`) |
| `FRAMES` | | | unset | `1`: `pack`/`fetch lpbf` also brings each scene's 6 frames as full-size PNGs |
| `VCL_GROUP`, `UE_KEEP` | | | `grp_vertical_cloud_lab`, `~/groups/<group>/unreal/5.8.4` | the lab's ORC group, and where the engine's lasting copy is |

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
