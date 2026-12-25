# Why `r6g_conventional_external_pkgfn3_generous_s10` never finishes (plan `r6g_arms`, job 3)

Diagnosis only (PR 427, 2026-12-24). Nothing under `vertical-lab/twin/` was changed; no batch or cluster run was
started; the checkpoint is not committed. Everything is simulated.

## Summary

- **Where it stops** **[measured]**. Resumed from the day-1446 checkpoint with the workflow's own command, the run
  reaches simulated **day 1806.5** (hour 43,357, 19.5 days before its end) after 1 h 54 min on an AMD EPYC 7763.
  There aluminum's pKGFN proposal refits the hyperparameters of its **print node, now 4,095 rows** (24 inputs). Its
  rows have passed ⌈1.4 × 2,916⌉ = 4,083 since its last fit. Both of its outputs are refit from BoTorch's defaults in
  that one call (`twin/opt/gp.py:109` via `twin/opt/policies2.py:648`), by L-BFGS-B at scipy's default limits, with
  up to 5 attempts.
- **What it is: a very slow model fit** **[measured]**. It isn't an endless loop or a deadlock: L-BFGS-B's iteration
  count goes up in every stack sample. One evaluation of the marginal likelihood takes 34.5 s at 4,095 rows on the
  7763, and an iteration about 40 CPU-s. By 07:29:01 UTC, 2.8 h into the call, the first output's first attempt was at iteration 254 and still improving (f from 24.013434 to 1.106440).
- **How long** **[inferred]**. The two waves on a 9V45 imply the call needs more than about 800 evaluations: more than
  4.4 h on a 9V45 and about 7.7 h on a 7763. That is longer than any wave has left after the 0.8-1.9 h it takes to get
  there. A wave saves only at a simulated day's boundary, so **no wave on a GitHub-hosted runner can get past hour
  43,357, whatever `--hours` is**. Every wave restarts from day 1446 and meets the same call. The same node's
  output 0 at 3,150 rows, fit offline to the end, took 521 evaluations **[measured]**, and seed 10's earlier refits
  took about 310-720 an output (from its measured fit seconds). If this one's two outputs take as many, the call
  takes about 800-1,440 evaluations, most likely about 1,000: **8-14 h on a 7763 (most likely 10 h), 4.4-8 h on a
  9V45**.
- **Against the finished seeds** **[inferred]**: the largest refit any finished row of the plan made was about 3,563
  rows (BOFN seed 4). Seed 10's is the largest, 1.5 times as costly per evaluation. pKGFN seed 7, the nearest in
  size, ended 233 rows short of its next refit.
- **Recommendation: finish it unchanged**, on an AMD machine that allows one process 48 h, from the day-1446
  checkpoint (7a): probably 10-16 h on a Zen 3, most likely 12 h. An engine fix that engages only above 4,000 rows (7b) would change no finished row, but it needs a
  new twin tree; `r6g_arms_orc` will probably need such a fix anyway. Reporting the arm on 15 seeds (7c) would bias
  it, because seed 10 is the arm's best aluminum seed. The medians barely move but the means do: copper against BOFN
  at three years changes sign. Seed 10's two- and three-year readouts are already fixed by the checkpoint and can be
  used now.

![(a) The resumed run's simulated day rises to 1806.5 and stops there at 04:41 UTC. (b) Inside that step, the fit's L-BFGS-B iterations keep rising.](s10-diagnosis/stall.png)

Every finding is marked **[measured]** (read off a run, a log, a checkpoint or a row) or **[inferred]** (worked out
from measured numbers and the code, not observed directly).

## 1. The stuck waves

The run was saved once, at simulated day 1446, by the plan's first wave. Every later wave restored that same
checkpoint and saved nothing: five were killed by the slice step's 325-minute timeout and one was cancelled.
**[measured]**: the job logs and the artifacts.

| Wave (workflow run) | Job | Runner CPU | `--hours` | Restored | Slice started (UTC) | Killed (UTC) |
|---|---|---|---|---|---|---|
| 50393888486 (first wave) | 155479410142 | AMD EPYC 9V45 | 5.2 | nothing: all six of the job's runs from day 0, four at a time | 2026-12-18 21:48 | not killed: saved at day 1446 at 03:01:48, 18,489 CPU-s in |
| 50437352752 | 155625601372 | AMD EPYC 7763 | 5.2 | the day-1446 checkpoint | 2026-12-19 03:37 | 09:02 |
| 51223794131 | 158220936126 | AMD EPYC 9V74 | 5.2 | the same (382,328,264-byte artifact) | 2026-12-23 02:12 | 07:37 |
| 51278550181 | 158400903946 | Intel Xeon Platinum 8573C | 5.2 | the same | 2026-12-23 07:53 | 13:18 |
| 51342959216 | 158619541520 | AMD EPYC 9V45 | 4.4 | the same | 2026-12-23 13:32 | 18:57 |
| 51414486147 | 158868065122 | AMD EPYC 9V45 | 4.4 | the same | 2026-12-23 19:14 | 2026-12-24 00:39 |
| 51476124881 | 159077727162 | AMD EPYC 9V74 | 4.4 | the same | 2026-12-24 00:57 | cancelled at 02:42, 1 h 46 min in |

So six waves after the first made nothing, not four: 50437352752 restored the day-1446 checkpoint too and ran into
the timeout like the four in the request, and 51476124881 was cancelled after 1 h 46 min. Its fold commit
(`74366ccb`) changed only `status.md` and `job-3/gpcheck.json`.

`bench6 ids` prints a line only when a run ends or is saved, so the slice log says nothing after
`1 to run (1 carried on from a checkpoint)` whatever the run is doing. A run stops only at the first simulated
day's boundary after `--hours` has passed (`twin/bench6.py` `simulate`, `_stop`; `twin/round6.py` `run_async`
checks it before each simulated hour). A step that is still computing when the 325-minute timeout comes is killed
with nothing saved, and the next wave starts again from day 1446.

## 2. The checkpoint

`ckpt-r6g_arms-3` of run 51414486147: `r6g_conventional_external_pkgfn3_generous_s10.ckpt.xz`, 382,328,044 bytes,
sha256 `836c15da0bbd38b834d6dd44b7023e91b1c62037c281064ed9327c033491ca3c`. **[measured]**

- Run `r6g_conventional_external_pkgfn3_generous_s10`, 1,826 days; the loop at hour 34,704, **day 1446.0**.
- One segment: days 0-1446 on an AMD EPYC 9V45, 18,489 CPU-s (18,739 s wall); 178 GP hyperparameter fits so far,
  12,521 s of them.
- Aluminum's policy (pKGFN, `PKGFN6`: S = 24 draws, F = 6 fantasies, KG for the top 4 of each stage) and its GP
  nodes, all uncapped (`uncap`):

| Node | Rows | Rows at its last hyperparameter fit | Next fit due at | Inputs |
|---|---|---|---|---|
| atomize | 445 | 323 | 453 | 20 |
| **print** (2 outputs) | **3,150** | **2,916** | **4,083** | 24 |
| section (2) | 204 | 164 | 230 | 17 |
| pip (3) | 202 | 167 | 234 | 19 |
| test (2) | 193 | 152 | 213 | 7 |

  A node's hyperparameters are refit when its rows reach max(last + `refit_every`, ⌈1.4 × last⌉)
  (`twin/opt/gp.py` `Node.fit`, `twin/opt/net3.py` `GROWTH = 1.4`; print's `refit_every` is 24). In between, the GP
  is rebuilt on the new rows with the old hyperparameters.
- Copper's nodes are small: the largest (DED) has 148 rows.

## 3. Resumed here

**[measured]** This job's runner: a GitHub-hosted AMD EPYC 7763 (4 vCPUs on 2 cores, 16 GB), the image's Python
3.14.4, torch 2.15.0+cpu and `out/twin6/requirements.txt` (BoTorch 0.18.1, gpytorch 1.15.2), with `TWIN_PIN=portable`
and `PYTHONHASHSEED=0`. The twin tree is `b44b98b`, the plan's. Under the portable pin the AMD runners compute the same
numbers: every r6g GP check in git history (to commit `18030f3`) on a 7763, 9V45 or 9V74 reproduced the reference hashes bit for bit, and
every one on an Intel CPU differed (section 6a). So this copy follows the same trajectory as the 9V45, 9V74 and 7763
waves **[inferred]**.

- **The workflow's own command.** The ids are `python ci/twin_slices.py ids out/twin6/slices/r6g_arms.json 3`, the
  checkpoint goes in `out/twin6/checkpoints/` (git-ignored), and the run is
  `python -m twin.bench6 ids ids.txt --slice r6g_arms-3 --workers 4 --hours 5.2`, started 02:47:28 UTC. It printed
  `6 ids, 5 already done, 1 to run (1 carried on from a checkpoint)` and then nothing, as in the stuck waves. Its
  worker is the process sampled in section 4.
- **An instrumented copy** (`s10-diagnosis/scripts/instrumented.py`, from 03:00:15) runs the same checkpoint through
  `bench6.simulate` with logging hooks. It logs every aluminum and copper proposal (wall and CPU time, GP prediction
  calls, every node's rows) and every GP hyperparameter fit (rows, BoTorch attempts, L-BFGS-B iterations and
  evaluations). For a fit of 1,000 rows or more it also logs the time of each marginal-likelihood evaluation and saves
  the fit's training data. It ran about 50 simulated days behind the first copy. It reached the same refit at
  04:53 UTC (hour 43,357, 4,095 rows, the same as the first copy, as the pin says it should), saved the fit's training
  data and was stopped there: two copies inside that fit would not have fit in the runner's 16 GB.

**What a day is made of** **[measured]**, from the stack samples and the instrumented copy's log. The worker spends
almost all its time in aluminum's proposals. `Net3._candidates` → `_cands_al` / `_cands_new` →
`utility_samples_al` → `Node.sample` → `Node.predict` (64 points a call) → gpytorch's predictive covariance
(`_exact_predictive_covar_inv_quad_form_root`), mostly on the two print nodes. One full aluminum proposal takes
10-25 s on this CPU: about 720 GP prediction calls on 130,000 points, a third of the time on the print nodes. Copper's
proposals take under 0.1 s. Simulating the lab (`AlSolidification.run`, `CuThermo.run`, the HPC stream's open-CALPHAD
results) takes the rest. Between refits a node is rebuilt with its old hyperparameters, which is cheap. The worker's
memory swings between 2 and 7 GB.

| UTC | worker CPU-s | simulated day | CPU-s a day since the last | RSS GB | aluminum print rows |
|---|---|---|---|---|---|
| 02:48:26 | 51 | 1449.54 |  | 2.09 | 3,168 |
| 02:58:26 | 651 | 1498.54 | 12.2 | 2.07 | 3,249 |
| 03:08:26 | 1,250 | 1534.54 | 16.6 | 4.30 | 3,357 |
| 03:18:26 | 1,847 | 1564.54 | 19.9 | 4.46 | 3,447 |
| 03:28:26 | 2,446 | 1600.71 | 16.5 | 4.77 | 3,555 |
| 03:38:26 | 3,042 | 1628.62 | 21.4 | 5.57 | 3,636 |
| 03:48:26 | 3,640 | 1654.08 | 23.5 | 6.38 | 3,699 |
| 03:58:26 | 4,237 | 1684.54 | 19.6 | 4.70 | 3,780 |
| 04:08:26 | 4,835 | 1712.54 | 21.4 | 4.54 | 3,861 |
| 04:18:26 | 5,432 | 1734.08 | 27.7 | 6.20 | 3,924 |
| 04:28:26 | 6,030 | 1764.54 | 19.6 | 3.98 | 3,987 |
| 04:38:26 | 6,630 | 1799.54 | 17.1 | 6.85 | 4,068 |
| 04:48:26 | 7,226 | 1806.54 | (in the refit) | 7.86 | 4,077 |
| ... | | | (15 more samples, all in the refit at day 1806.54) | | |
| 07:28:26 | 16,779 | 1806.54 | (in the refit) | 7.73 | 4,077 |

From 04:41 UTC the worker is inside the refit at hour 43,357 (day 1806.54) and the day stops moving. The print rows column shows the last proposal before it (4,077 rows); the refit sees 4,095. The CPU seconds include time shared with the instrumented copy and the offline fits on the runner's two cores (two threads each), so they are higher than an unshared run's.

## 4. Stack samples

**How** **[measured]**: `py-spy 0.4.4 dump --pid <worker>` once a minute from 02:48:26 UTC, with `--locals` every tenth
minute (`s10-diagnosis/scripts/sampler.py`). Inside the stuck step there are extra `--locals` dumps
(`scripts/fitpeek.sh`). Each dump starts with the worker's CPU seconds and RSS read from `/proc`. The raw dumps are in
`s10-diagnosis/stacks/`. py-spy ran through sudo because the runner's `ptrace_scope` is 1.

**Before the stuck step** (02:48-04:40 UTC, days 1449-1806): 113 samples. 85 are in a proposal's GP predictions
(`Net3.propose` → ... → `Node._predict`, `twin/opt/gp.py:149`), 19 in the HPC stream (`Twin6._stream_tick`), one
in a small GP fit and eight elsewhere in the twin. The trimmed stack of a typical sample is in `s10-diagnosis/README.md`.

**The stuck step** (from 04:41 UTC). Every sample since is in the same call:

```
# 2026-12-24T07:29:01Z cpu_s=16813.4 rss_gb=7.54521
    _engine_run_backward (torch/autograd/graph.py:1113)
    backward (torch/autograd/__init__.py:395)
    Tensor.backward (torch/_tensor.py:623)
    ForwardBackwardClosure.__call__ (botorch/optim/closures/core.py:45)
    NdarrayOptimizationClosure.__call__ (botorch/optim/closures/core.py:82)
    MemoizeJac._compute_if_needed (scipy/optimize/_optimize.py:74)
    MemoizeJac.__call__ (scipy/optimize/_optimize.py:80)
    _ScalarFunctionWrapper.__call__ (scipy/_lib/_util.py:544)
    ScalarFunction._update_fun (scipy/optimize/_differentiable_functions.py:362)
    ScalarFunction.fun_and_grad (scipy/optimize/_differentiable_functions.py:412)
    _minimize_lbfgsb (scipy/optimize/_lbfgsb_py.py:420)
            ftol: 0.000000002220446049250313
            gtol: 0.00001
            maxfun: 15000
            maxiter: 15000
            maxls: 20
            n: 26
            f: 1.1064396798208385
            n_iterations: 254
    minimize (scipy/optimize/_minimize.py:784)
    minimize_with_timeout (botorch/optim/utils/timeout.py:86)
    scipy_minimize (botorch/optim/core.py:115)
    fit_gpytorch_mll_scipy (botorch/optim/fit.py:124)
    _fit_fallback (botorch/fit.py:241)
            max_attempts: 5
            pick_best_of_all_attempts: False
            attempt: 1
    fit_gpytorch_mll (botorch/fit.py:141)
    Node.fit (twin/opt/gp.py:109)
            need_fit: True
    BOFN.fit (twin/opt/policies2.py:648)
            k: "print"
            n: 4095
    Net3._candidates (twin/opt/net3.py:361)
    _Six._candidates (twin/opt/net6.py:90)
    Net3.propose (twin/opt/net3.py:344)
            now: 43357
    SeedGate.propose (twin/round6b.py:801)
    Twin6.run_async (twin/round6.py:874)
            k: "flaime_al"
            step: 43357
    Twin.run (twin/campaign.py:1375)
    simulate (twin/bench6.py:490)
    run_one (twin/bench6.py:637)
    _safe (twin/bench6.py:652)
    _process_worker (concurrent/futures/process.py:254)
    BaseProcess.run (multiprocessing/process.py:108)
    BaseProcess._bootstrap (multiprocessing/process.py:320)
    _main (multiprocessing/spawn.py:135)
    spawn_main (multiprocessing/spawn.py:122)
    <module> (<string>:1)
```

All of the run's time now goes to one evaluation after another of the GP's marginal likelihood and its gradient
(`Tensor.backward`, `_psd_safe_cholesky`, `SumLinearOperator.to_dense`). It is aluminum's proposal at simulated hour
43,357 (day 1806.5), refitting print output 0 at 4,095 rows. L-BFGS-B's iterations go up between samples (table
below), so the fit is making progress. It isn't a loop and it isn't waiting on anything.

| UTC | worker CPU-s | node, rows | BoTorch attempt | L-BFGS-B iterations | f (the objective: negative marginal log likelihood per row, with the priors) | CPU-s an iteration since the previous |
|---|---|---|---|---|---|---|
| 04:41:49 | (not read) | print, 4095 | 1 | 0 | 24.013434 |  |
| 04:42:36 | 6,878 | print, 4095 | 1 | 1 | 1.274805 |  |
| 04:48:26 | 7,226 | print, 4095 | 1 | 3 | 1.184324 | 174 |
| 04:56:52 | 7,731 | print, 4095 | 1 | 15 | 1.113630 | 42 |
| 04:58:26 | 7,824 | print, 4095 | 1 | 18 | 1.111361 | 31 |
| 04:58:29 | 7,827 | print, 4095 | 1 | 18 | 1.111361 |  |
| 04:59:10 | 7,868 | print, 4095 | 1 | 19 | 1.111273 | 40 |
| 05:01:40 | 8,018 | print, 4095 | 1 | 23 | 1.110649 | 38 |
| 05:02:44 | 8,081 | print, 4095 | 1 | 25 | 1.109810 | 32 |
| 05:04:34 | 8,191 | print, 4095 | 1 | 27 | 1.109419 | 55 |
| 05:05:44 | 8,261 | print, 4095 | 1 | 29 | 1.109221 | 35 |
| 05:07:18 | 8,354 | print, 4095 | 1 | 32 | 1.108285 | 31 |
| 05:08:26 | 8,422 | print, 4095 | 1 | 33 | 1.108226 | 68 |
| 05:18:26 | 9,004 | print, 4095 | 1 | 46 | 1.107156 | 45 |
| 05:28:26 | 9,602 | print, 4095 | 1 | 62 | 1.106758 | 37 |
| 05:38:26 | 10,200 | print, 4095 | 1 | 78 | 1.106600 | 37 |
| 05:48:26 | 10,798 | print, 4095 | 1 | 95 | 1.106551 | 35 |
| 05:58:26 | 11,397 | print, 4095 | 1 | 110 | 1.106536 | 40 |
| 06:08:26 | 11,995 | print, 4095 | 1 | 127 | 1.106524 | 35 |
| 06:18:26 | 12,593 | print, 4095 | 1 | 142 | 1.106510 | 40 |
| 06:28:26 | 13,190 | print, 4095 | 1 | 159 | 1.106505 | 35 |
| 06:38:26 | 13,788 | print, 4095 | 1 | 175 | 1.106499 | 37 |
| 06:48:26 | 14,386 | print, 4095 | 1 | 191 | 1.106492 | 37 |
| 06:58:26 | 14,985 | print, 4095 | 1 | 206 | 1.106463 | 40 |
| 07:08:26 | 15,583 | print, 4095 | 1 | 222 | 1.106445 | 37 |
| 07:18:26 | 16,181 | print, 4095 | 1 | 237 | 1.106443 | 40 |
| 07:27:41 | 16,734 | print, 4095 | 1 | 252 | 1.106440 | 37 |
| 07:29:01 | 16,813 | print, 4095 | 1 | 254 | 1.106440 | 40 |

Every sample is in `s10-diagnosis/stacks/`. This table keeps all of them to 05:10 UTC and one about every ten
minutes after that. The last was taken at 07:29, when the runs were stopped to write this up: 2 h 47 min into the call,
the first output's first attempt was still going.

## 5. Compared with finished campaigns

**pKGFN seed 7 (job 2), the closest finished pKGFN seed in size.** **[measured]** from its day-1471 checkpoint
(artifact 17288136663 of the first wave, made on an Intel Xeon Platinum 8573C) and its row. At day 1471 its print
nodes had 2,979 rows, last fitted at 2,898, with the next fit due at 4,058. It ended at day 1826 with 3,825 rows,
233 short of that fit, so it never made it. Its days 1471-1826 took 3,852.9 CPU-s on an AMD EPYC 7763, this runner's
CPU. Seed 10 had 3,150 rows at day 1446, 171 more than seed 7 had 25 days later, and its next fit is due at 4,083.

**Every finished network row of the plan** (pKGFN's 15 and BOFN's 16, conventional lab). The largest node, the
longest charged call and the timing are **[measured]** from each row (`r6.r6c.r6f.campaigns.flaime_al`, `timing`).
The refit column is **[inferred]**. A call that refits both print nodes is charged
2 × 199 × 0.644431 × (n/1000)³ s on the reference CPU (`twin/opt/think6.py` `map_fit_s`) plus a few minutes of
acquisition, so the longest call gives the largest refit to within about 10 rows. For pKGFN seed 7 it gives 2,906,
and its own checkpoint says 2,898. The next refit is ⌈1.4 n⌉.

| Policy | Seed | Largest node at day 1826 | Longest charged call (h) | Refit it implies (rows) | Next refit due | Rows short of it | GP fits, measured s | Segments (CPU, days, CPU-s) |
|---|---|---|---|---|---|---|---|---|
| bofn3 | 4 | 3,726 | 3.22 | 3,563 | 4,988 | 1,262 | 190, 13,147 | Xeon 6975P-C 0-1760 18,716; 9V45 1760-1826 442 |
| bofn3 | 9 | 3,483 | 2.78 | 3,392 | 4,749 | 1,266 | 187, 13,630 | Xeon 6975P-C 0-1754 18,774; 9V74 1754-1826 517 |
| bofn3 | 14 | 3,402 | 2.67 | 3,347 | 4,686 | 1,284 | 189, 14,256 | 9V45 0-1800 19,177; 9V74 1800-1826 186 |
| pkgfn3 | 9 | 3,663 | 1.95 | 3,014 | 4,220 | 557 | 195, 10,965 | 9V74 0-1826 18,215 |
| bofn3 | 8 | 3,807 | 1.75 | 2,906 | 4,069 | 262 | 187, 11,748 | 7763 0-1472 19,105; 7763 1472-1826 4,456 |
| pkgfn3 | 7 | 3,825 | 1.75 | 2,906 | 4,069 | 244 | 193, 10,927 | Xeon 8573C 0-1471 18,551; 7763 1471-1826 3,853 |
| bofn3 | 10 | 3,852 | 1.73 | 2,897 | 4,056 | 204 | 192, 15,670 | 7763 0-1306 18,157; Xeon 6975P-C 1306-1826 10,651 |
| pkgfn3 | 2 | 2,871 | 1.68 | 2,870 | 4,018 | 1,147 | 183, 9,241 | Xeon 8573C 0-1826 15,544 |
| bofn3 | 0 | 3,375 | 1.67 | 2,861 | 4,006 | 631 | 200, 10,448 | 7763 0-1696 18,702; 9V45 1696-1826 872 |
| bofn3 | 5 | 3,483 | 1.67 | 2,861 | 4,006 | 523 | 182, 11,669 | 9V74 0-1536 18,629; Xeon 6975P-C 1536-1826 1,649 |
| pkgfn3 | 0 | 3,681 | 1.56 | 2,798 | 3,918 | 237 | 191, 6,151 | Xeon 6975P-C 0-1826 13,476 |
| bofn3 | 15 | 3,735 | 1.56 | 2,798 | 3,918 | 183 | 201, 9,107 | 7763 0-1696 18,691; 9V74 1696-1826 1,489 |
| pkgfn3 | 3 | 3,672 | 1.55 | 2,789 | 3,905 | 233 | 183, 7,131 | Xeon 6973P-C 0-1826 14,370 |
| pkgfn3 | 8 | 3,672 | 1.53 | 2,780 | 3,892 | 220 | 191, 6,952 | 9V45 0-1826 15,332 |
| bofn3 | 2 | 3,177 | 1.53 | 2,780 | 3,892 | 715 | 192, 9,815 | 9V45 0-1826 14,786 |
| bofn3 | 11 | 3,402 | 1.53 | 2,780 | 3,892 | 490 | 178, 12,338 | 9V74 0-1527 18,730; Xeon 6975P-C 1527-1826 1,471 |
| pkgfn3 | 6 | 2,772 | 1.52 | 2,771 | 3,880 | 1,108 | 187, 7,642 | Xeon 6975P-C 0-1826 14,141 |
| pkgfn3 | 4 | 2,943 | 1.35 | 2,663 | 3,729 | 786 | 194, 11,408 | 9V45 0-1699 18,407; 7763 1699-1826 1,606 |
| bofn3 | 1 | 3,186 | 1.01 | 2,420 | 3,389 | 203 | 196, 6,415 | 9V45 0-1826 12,966 |
| bofn3 | 13 | 3,321 | 0.98 | 2,393 | 3,351 | 30 | 184, 8,868 | 7763 0-1373 18,158; Xeon 6973P-C 1373-1826 2,506 |
| pkgfn3 | 1 | 3,015 | 0.98 | 2,393 | 3,351 | 336 | 193, 7,306 | Xeon 8573C 0-1826 16,076 |
| pkgfn3 | 12 | 2,970 | 0.98 | 2,393 | 3,351 | 381 | 193, 7,484 | Xeon 8573C 0-1823 18,524; 7763 1823-1826 34 |
| pkgfn3 | 13 | 3,276 | 0.98 | 2,393 | 3,351 | 75 | 185, 7,161 | 9V45 0-1826 13,448 |
| bofn3 | 3 | 2,835 | 0.66 | 2,105 | 2,948 | 113 | 188, 3,665 | 9V45 0-1826 10,376 |
| pkgfn3 | 14 | 2,394 | 0.61 | 2,042 | 2,860 | 466 | 178, 6,872 | 7763 0-1634 18,128; Xeon 6975P-C 1634-1826 1,010 |
| bofn3 | 7 | 2,628 | 0.56 | 1,989 | 2,785 | 157 | 177, 7,000 | 7763 0-1699 18,167; Xeon 6973P-C 1699-1826 811 |
| bofn3 | 6 | 2,097 | 0.55 | 1,980 | 2,772 | 675 | 175, 4,295 | Xeon 8573C 0-1826 13,606 |
| pkgfn3 | 5 | 2,268 | 0.55 | 1,979 | 2,772 | 504 | 176, 7,609 | 7763 0-1598 18,113; 7763 1598-1826 1,795 |
| bofn3 | 12 | 2,556 | 0.49 | 1,899 | 2,659 | 103 | 180, 4,420 | Xeon 8573C 0-1826 14,387 |
| pkgfn3 | 11 | 1,818 | 0.23 | 1,485 | 2,079 | 261 | 178, 2,043 | 9V74 0-1826 9,704 |
| pkgfn3 | 15 | 1,962 | 0.23 | 1,485 | 2,079 | 117 | 179, 1,919 | 9V74 0-1826 10,261 |

- **[inferred]** No finished row of the plan refit a node above about 3,563 rows (BOFN seed 4, in its first wave on
  a Xeon 6975P-C). Seed 10's next fit, at 4,083 rows, would be the largest in the plan. One marginal-likelihood
  evaluation there costs (4,083/3,563)³ = 1.50 times what it cost at BOFN seed 4's largest fit, and
  (4,083/2,916)³ = 2.75 times what it cost at seed 10's own fit before day 1446.
- **[inferred]** Ending a run just short of the next refit is common. The 31 rows ended 30 to 1,284 rows short of
  theirs, six of them fewer than 160 short (BOFN seed 13 by 30, pKGFN seed 13 by 75). Whether a campaign meets a large
  refit before day 1826 depends on where its last refit fell and how fast its print nodes grow afterwards.
- **[measured]** BOFN seed 14 (job 11), whose largest refit was about 3,347 rows near day 1799 **[inferred]**, hit
  the same wall in a milder form. It ran from day 0 in waves 51223794131 and 51278550181 (`--hours 5.2`, 13 minutes
  of slack before the timeout) and saved nothing either time. In 51342959216 (`--hours 4.4`) it stopped at day 1800,
  after that refit, and 51414486147 finished it in 204 s. That is why the last two waves used `--hours 4.4`. Seed
  10's fit at 4,083 rows costs (4,083/3,347)³ = 1.8 times as much per evaluation.

## 6. How long the step takes

**What the step is** **[measured]**. At hour 43,357 (day 1806.5) aluminum's proposal (`Net3._candidates`,
`twin/opt/net3.py:361`) fits its nodes (`BOFN.fit`, `twin/opt/policies2.py:648`). At the proposal an hour earlier the
print node had 4,077 rows. A lot of 18 more came back, taking it to 4,095 since its last fit at 2,916, past the refit
rule's ⌈1.4 × 2,916⌉ = 4,083 (`twin/opt/gp.py:64`). No other node is due then: atomize has 555 rows against 636,
section 255 against 322, pip 253 against 328, test 245 against 299. So each of
its two outputs gets a fresh `SingleTaskGP` whose 26 hyperparameters (24 lengthscales, the noise, the constant mean)
are fit from BoTorch's defaults by `fit_gpytorch_mll` (`gp.py:109`): L-BFGS-B at scipy's defaults (at most 15,000
iterations and 15,000 evaluations, `ftol` 2.2e-9, `gtol` 1e-5) inside BoTorch's `_fit_fallback`. That retries up to
5 times from hyperparameters drawn from the priors whenever an attempt ends with an optimization warning (other than
hitting the iteration limit). Output 1 is fit after output 0, in the same call. The simulated clock doesn't move until
both are done. The data are 4,095 rows of 24 inputs and one output. Each evaluation builds and factors the 4,095 ×
4,095 kernel matrix (134 MB in float64) and back-propagates through it, and the worker holds 7.3-8.1 GB throughout
the fit (the RSS in section 4's dumps).

**One evaluation** **[measured]**, `data/probe_n4095.jsonl`, from the training data the instrumented copy saved
as it reached the same refit (the same hour and the same 4,095 rows):

- 34.1-34.9 s for the marginal likelihood and its gradient at 4,095 rows on this 7763 (six evaluations, with the
  workflow-command copy on the other core).
- The value and gradient are identical with gpytorch's defaults and with Cholesky forced
  (24.01343371590725, gradient norm 3,240.855). Above 800 rows the training likelihood still uses an exact Cholesky
  factor, not CG and Lanczos, so the first attempt is deterministic. Only a retry's starting point uses the random
  number generator. The stuck worker's first value was the same 24.01343371590725.
- At 3,150 rows (day 1446) an evaluation takes 15.5 s with one other busy process on the runner and 28.0 s with three
  (`data/busy_slowdown.json`). 15.5 s × (4,095/3,150)³ = 34.1 s, so the time goes as n³.

**How many evaluations.**

- **[measured]** The stuck worker's fit of output 0 (the table in section 4): iteration 254 of its first attempt at 07:29:01 UTC, 2.8 h into the call, with f down from 24.013434 to 1.106440. After the first few iterations, whose line searches take several evaluations each, an iteration costs about 38 CPU-s, a little more than one evaluation. It was still in its first attempt on output 0 when the samples stopped, so output 0 alone takes more than 254 iterations.

- **[measured]** Every other GP fit between day 1446 and the stuck step (the instrumented copy's log): 22 fits, each
  in one attempt, taking 53-709 evaluations (median 141). Aluminum's nodes of 200 rows or more took 82-709
  (median 300): its pip node at 234 rows took 585 and 709, its atomize node at 454 rows 380. Bigger nodes don't need
  fewer evaluations.

<details><summary>The 22 fits</summary>

| Day | Node | Rows | Rows at its last fit | Iterations | Evaluations | Seconds | How it ended |
|---|---|---|---|---|---|---|---|
| 1464.5 | onr_cu:atomize[0] | 27 | 19 | 145 | 200 | 0.4 | relative reduction of f |
| 1473.5 | flaime_al:atomize[0] | 454 | 323 | 330 | 380 | 20.73 | relative reduction of f |
| 1509.5 | onr_cu:immersion[0] | 9 | 6 | 41 | 72 | 0.27 | relative reduction of f |
| 1509.5 | onr_cu:immersion[1] | 9 | 6 | 39 | 65 | 0.23 | relative reduction of f |
| 1544.5 | onr_cu:ded[0] | 160 | 112 | 97 | 115 | 0.61 | projected gradient |
| 1544.5 | onr_cu:ded[1] | 160 | 112 | 42 | 53 | 0.29 | relative reduction of f |
| 1544.5 | onr_cu:ded[2] | 160 | 112 | 102 | 130 | 0.74 | relative reduction of f |
| 1565.5 | onr_cu:screen[0] | 33 | 23 | 96 | 152 | 0.51 | relative reduction of f |
| 1565.5 | onr_cu:screen[1] | 33 | 23 | 48 | 66 | 0.23 | relative reduction of f |
| 1572.5 | flaime_al:test[0] | 213 | 152 | 52 | 82 | 1.44 | projected gradient |
| 1572.5 | flaime_al:test[1] | 213 | 152 | 150 | 187 | 3.27 | relative reduction of f |
| 1593.5 | onr_cu:pip[0] | 34 | 24 | 147 | 191 | 0.44 | relative reduction of f |
| 1593.5 | onr_cu:pip[1] | 34 | 24 | 60 | 93 | 0.19 | relative reduction of f |
| 1593.5 | onr_cu:pip[2] | 34 | 24 | 78 | 108 | 0.22 | relative reduction of f |
| 1642.5 | flaime_al:section[0] | 230 | 164 | 354 | 434 | 8.12 | relative reduction of f |
| 1642.5 | flaime_al:section[1] | 230 | 164 | 182 | 219 | 4.45 | relative reduction of f |
| 1674.5 | flaime_al:pip[0] | 234 | 167 | 495 | 585 | 6.22 | relative reduction of f |
| 1674.5 | flaime_al:pip[1] | 234 | 167 | 591 | 709 | 7.68 | relative reduction of f |
| 1674.5 | flaime_al:pip[2] | 234 | 167 | 166 | 196 | 2.17 | relative reduction of f |
| 1698.5 | onr_cu:tensile[0] | 19 | 13 | 63 | 104 | 0.34 | relative reduction of f |
| 1698.5 | onr_cu:tensile[1] | 19 | 13 | 73 | 116 | 0.38 | relative reduction of f |
| 1740.5 | onr_cu:imm_cond[0] | 40 | 28 | 178 | 196 | 0.39 | relative reduction of f |

22 fits, every one in a single attempt; evaluations 53-709, median 141; aluminum's nodes of 200 rows or more: 82-709, median 300.

</details>

- **[measured]** **The one fit of this node measured to its end.** Print output 0 at 3,150 rows (its day-1446 data),
  built as `Node.fit` builds it (the 4,095-row probe reproduces the worker's first value exactly) and fit offline from
  BoTorch's defaults: **521 evaluations** (452 iterations) in one attempt, ending on L-BFGS-B's relative-reduction test
  (`CONVERGENCE: RELATIVE REDUCTION OF F <= FACTR*EPSMCH`), with f from 22.834809 to 1.094116, at 15.5 s an evaluation
  with one other busy process (`data/fit_n3150_print0.jsonl`; paused from 03:22 to 04:57 UTC to give the copies the
  CPU, finished at 07:04). Most of the evaluations go to the last digits: it was within 1e-3 of its final f after 67
  evaluations, 1e-4 after 240, 1e-5 after 365 and 1e-6 after 492.
- **[measured]** The same fit started from the node's previous hyperparameters (fitted at 2,916 rows) began at
  f = 1.094363, where the fresh fit was after 128 evaluations, and reached 1.094156 after 144, where the fresh fit was
  after 298 (`data/fit_n3150_print0_warm.jsonl`; stopped there). So a warm start saves roughly 130-170 of the 521
  evaluations, and the long tail remains.
- **[measured]** `twin/opt/think6.py` charges a fit 199 evaluations: the median of three timed fits (34, 199 and 305
  evaluations) at 600-2,000 rows.
- **[inferred]** The plan's earlier print-node refits, from the rows' measured GP-fit seconds
  (`scripts/fits_vs_charge.py`). The law charges each row's aluminum fits, to within 1%, as if they were only the print
  node's refits at n, n/1.4, n/1.4², ... (two outputs, 199 evaluations each: 2 × 199 × law(n) × 1/(1 − 1.4⁻³)), so
  those refits take nearly all of the fitting time. The same sum at the real time of an evaluation (34.5 s ×
  (n/4,095)³ on the 7763, which the 3,150-row evaluation matches; scaled by CPU as in section 6a), set against the
  row's measured GP-fit seconds, gives E × c. E is the evaluations an output, weighted by cost (so mostly the largest
  refit's), and c is how much the job's other workers slowed the fits, between 1 and 1.81. That 1.81 is **[measured]**:
  with all four of the 7763's vCPUs running GP-like work, the 3,150-row evaluation took 28.0 s instead of 15.5 s
  (`scripts/busy.py`, `data/busy_slowdown.json`; 05:13-05:17 UTC, so the stuck worker's iterations then were slower
  too). Rows computed on one AMD CPU:

  | Policy | Seed | CPU | Largest refit (rows) | Fits charged, s (the law) | 2 x 199 x law(n) x 1.573, s | GP fits measured, s | E x c | E, evaluations an output (c from 1 to 1.81) |
  |---|---|---|---|---|---|---|---|---|
  | pkgfn3 | 9 | 9V74 | 3,014 | 10,953 | 11,047 | 10,965 | 332-373 | 183-373 |
  | pkgfn3 | 10 (to day 1446) | 9V45 | 2,916 | 9,967 | 10,006 | 12,521 | 565-722 | 312-722 |
  | bofn3 | 8 | 7763 | 2,906 | 9,835 | 9,900 | 11,748 | 303 | 167-303 |
  | pkgfn3 | 8 | 9V45 | 2,780 | 8,596 | 8,670 | 6,952 | 362-462 | 200-462 |
  | bofn3 | 2 | 9V45 | 2,780 | 8,610 | 8,669 | 9,815 | 511-653 | 282-653 |
  | bofn3 | 1 | 9V45 | 2,420 | 5,666 | 5,722 | 6,415 | 506-646 | 279-646 |
  | pkgfn3 | 13 | 9V45 | 2,393 | 5,484 | 5,531 | 7,161 | 585-747 | 323-747 |
  | bofn3 | 3 | 9V45 | 2,105 | 3,717 | 3,766 | 3,665 | 439-561 | 242-561 |
  | pkgfn3 | 5 | 7763 | 1,979 | 3,098 | 3,129 | 7,609 | 621 | 343-621 |
  | pkgfn3 | 11 | 9V74 | 1,485 | 1,310 | 1,321 | 2,043 | 518-581 | 286-581 |
  | pkgfn3 | 15 | 9V74 | 1,485 | 1,312 | 1,321 | 1,919 | 486-545 | 268-545 |

  The rows' refits took roughly 170-750 evaluations an output, against the law's 199. Seed 10's own, before day 1446,
  took 310-720, at the high end.

**What the stuck waves say** **[inferred]**. Every wave restarts from day 1446 and follows the same path to the same
refit, since the AMD waves compute the same numbers as this copy (section 6a). So each wave reached hour 43,357 and spent the rest
of its 325 minutes inside this call. Scaling this copy's time to reach the step (about 6,750 CPU-s here) and the
evaluation's 34.5 s by each CPU's speed in the GP checks (section 6a), each wave had this long inside the call, and
would have needed at least this many evaluations to get out of it. This copy shared the runner with the instrumented
copy and the offline fits, so its time to reach the step is if anything too long, and the bounds are conservative:

| Wave | CPU | `--hours` | To reach hour 43,357 | Left of the 325 min | One evaluation at 4,095 rows | Evaluations the call must take |
|---|---|---|---|---|---|---|
| 50437352752 | 7763 | 5.2 | 1.9 h | 3.5 h | 34 s | more than 370 |
| 51223794131 | 9V74 | 5.2 | 1.3-1.4 h | 4.0-4.1 h | 23-26 s | more than 546-636 |
| 51278550181 | Xeon 8573C (Intel: its numbers can differ from the AMD runners', so its path may too) | 5.2 | 1.5 h | 3.9 h | 27-28 s | more than 504-514 |
| 51342959216 | 9V45 | 4.4 | 0.8-1.1 h | 4.4-4.6 h | 15-19 s | more than 804-1,081 |
| 51414486147 | 9V45 | 4.4 | 0.8-1.1 h | 4.4-4.6 h | 15-19 s | more than 804-1,081 |

The two 9V45 waves at `--hours 4.4` give the strongest bound. The call outlasted the 4.4-4.6 h they had left, so
**it needs more than about 800 evaluations in all**: about 400 an output, or retries. That is more than 4.4 h on a
9V45 and about 7.7 h on this 7763 (800 × 34.5 s), on top of the 0.8-1.9 h it takes to get there. The run's remaining
19.5 days after the step take a few minutes: no other aluminum node is near its next refit (above), and pKGFN seed
12's last three days took 34 CPU-s.

**The estimate** **[inferred]**. The one fit of this node measured to its end took 521 evaluations, and the rows' fit
seconds put seed 10's earlier refits at 310-720 an output. If each of the stuck refit's two outputs takes about as
many, the call takes about 1,040 evaluations (620-1,440); the waves say more than about 800. So **about 800-1,440
evaluations, most likely about 1,000: 7.7-14 h on a 7763 (most likely 10 h) and 4.4-8 h on a 9V45 (most likely 5 h)**,
and 10-16 h for the whole run from the checkpoint on a Zen 3, most likely 12 h. That is an estimate, not a bound: a
bigger fit can take more evaluations than smaller ones did, and a retry adds a whole attempt. The stuck worker agrees
so far: its first output's iterations cost 1.1-1.2 evaluations each, as the 3,150-row fit's did (521 for 452).
**Not measured: the whole call.** It needs more time than this job had (a GitHub-hosted job stops at 6 h, and the
step began 1 h 54 min in), so the job measured its rate, not its end.

**The condition that can't be met** **[measured code, inferred timing]**: a wave can only save at a simulated day's
boundary, checked before each simulated hour (`twin/bench6.py` `_stop`, `twin/round6.py:806`). Hour 43,357 is a single
step that takes longer than all of a wave's 325 minutes after the 0.8-1.9 h it takes to get there. So no wave on
GitHub-hosted runners can get past it, whatever `--hours` is. The fit itself will end, because nothing in it is
endless: L-BFGS-B stops after at most 15,000 evaluations an attempt, and BoTorch makes at most 5 attempts an output.
A machine without the 325-minute limit would finish the run.

### 6a. How fast each runner CPU is on this engine

**[measured]** from every version in git history, up to commit `18030f3` (06:10 UTC), of every r6g plan's GP check
(`job-*/gpcheck.json`): the kernel
probe (GP fit, BLAS and math kernels) and the check's short pKGFN run (mostly the simulation), medians by CPU.
`scripts/cpu_speeds.py`.

| CPU | GP checks | kernel probe, s (median) | × 9V45 | short pKGFN run, s (median) | × 9V45 |
|---|---|---|---|---|---|
| AMD EPYC 9V45 96-Core Processor | 24 | 14.8 | 1.00 | 50.2 | 1.00 |
| Intel(R) Xeon(R) 6975P-C | 19 | 13.8 | 0.94 | 66.5 | 1.33 |
| Intel(R) Xeon(R) 6973P-C | 3 | 15.9 | 1.08 | 74.0 | 1.48 |
| AMD EPYC 9V74 80-Core Processor | 21 | 19.9 | 1.35 | 77.0 | 1.54 |
| INTEL(R) XEON(R) PLATINUM 8573C | 17 | 21.1 | 1.43 | 90.3 | 1.80 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 2 | 24.6 | 1.67 | 103.2 | 2.06 |
| AMD EPYC 7763 64-Core Processor | 24 | 26.1 | 1.77 | 113.3 | 2.26 |

The plan's own estimate puts the 7763 at 2.1 times the 9V45. A GP evaluation at thousands of rows is dense linear
algebra and memory traffic, so section 6 scales it by both ratios and gives the range.

**The same checks, for whether a CPU computes the plan's numbers** **[measured]** (`scripts/gpcheck_match.py`,
`data/gpcheck_match.json`). Each GP check hashes its probes and its short runs' rows, event logs and GP states and
compares them with the reference:

| CPU | GP checks matching the reference | not matching |
|---|---|---|
| AMD EPYC 7763 64-Core Processor | 24 | 0 |
| AMD EPYC 9V45 96-Core Processor | 24 | 0 |
| AMD EPYC 9V74 80-Core Processor | 21 | 0 |
| INTEL(R) XEON(R) PLATINUM 8573C | 0 | 17 |
| Intel(R) Xeon(R) 6973P-C | 0 | 3 |
| Intel(R) Xeon(R) 6975P-C | 0 | 19 |
| Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz | 0 | 2 |

Every Intel check differed in the same three hashes: torch's BLAS probe, torch's math probe, and the GP states of one
short run (the round-6c conventional BOFN run). Its rows and event logs still matched, which is why the plan accepts
Intel runners (`slices/README.md`, "the accept rule"). But an Intel runner can reach a different GP state from the same
inputs, so over 360 simulated days the Intel wave (51278550181) may not have followed this copy's path. The AMD waves
did **[inferred]**.

## 7. What to do, and what it does to the comparison

**Recommendation: (a), finish it unchanged on an AMD machine that lets one process run for 48 h, from the day-1446
checkpoint.** It is the only option that leaves the comparison exactly as designed: all 64 rows from one
engine (`b44b98b`) and one set of rules, nothing rerun, and nothing under `twin/` touched, so the capped batch
carries on. The cost is one run of probably 10-16 CPU-hours on a Zen 3, or 5-9 on a 9V45 (section 6's estimate; the
waves' bound alone says at least about 9.5 and 5.3). In the meantime the arm's two- and three-year comparisons
can already include seed 10, from the checkpoint (7c).

### 7a. Finish it unchanged where the step fits

- **What it needs** **[inferred]**: one uninterrupted process for the 0.8-1.9 h to hour 43,357, then the step, then a
  few minutes. The step takes more than 4.4 h on a 9V45 and about 7.7 h on a 7763 or another Zen 3, probably 7.7-14 h
  and most likely 10 h (section 6), so the whole run takes probably 10-16 h on a Zen 3, most likely 12 h. Nothing measured bounds it from above short of
  L-BFGS-B's 15,000 evaluations an attempt, so give it 48 h, not the 19 h of `r6g_arms_orc` or the 24 h of the ORC
  batch script's `TIME`. If it hasn't finished in 48 h, it is far outside the estimate: stop it and take (b).
- **Where**: an AMD CPU, so the row is the one every AMD wave was computing and the first wave's 9V45 started
  (section 6a: AMD CPUs reproduce the plan's hashes bit for bit and Intel CPUs don't). ORC's `m12` (Zen 3,
  `CONSTRAINT=zen3`, `slices/README.md`) with a longer `TIME`, or any lab machine with an AMD CPU and the pinned
  environment. A GitHub-hosted runner can't do it: no job runs longer than 6 hours.
- **How**: with the checkpoint in `out/twin6/checkpoints/`,
  `python -m twin.bench6 ids r6g_conventional_external_pkgfn3_generous_s10 --slice r6g_arms-3 --workers 1` without
  `--hours` (`stop_at` is then `None` and the run doesn't stop at a day boundary), under `TWIN_PIN=portable` and
  `PYTHONHASHSEED=0`. Then fold the row and its event log as the workflow would.
- **What it does to the comparison: nothing.** The row is what the plan's engine computes for this run. Its five-year
  readout and copper's later targets come in like every other seed's.

### 7b. A small engine fix, once the capped batch is done

- **The fix.** It has to be deterministic, so not BoTorch's `timeout_sec`: a time limit would make a row depend on
  how fast its CPU is, against round 6's standard that rows reproduce bit for bit. Two candidates in
  `twin/opt/gp.py` `Node.fit`, for a refit above a row threshold:
  1. keep the hyperparameters it has and only rebuild the GP. Charge `think6` the fit it skipped, so the simulated
     clock is the same as if it had refit;
  2. start from the hyperparameters it has and cap L-BFGS-B's evaluations
     (`fit_gpytorch_mll(..., optimizer_kwargs={"options": {"maxfun": K}})`). At K = 50 the step is about
     2 × 50 × 15-19 s, half an hour on a 9V45. On the 3,150-row data the warm start began 2.5e-4 above the
     converged f and was 4e-5 above it after 144 evaluations (section 6), so the capped fit lands close to the full
     one.

  A warm start alone isn't enough (section 6: it saves roughly 130-170 of the 521 evaluations at 3,150 rows).
- **The threshold: 4,000 rows.** **[inferred]** No finished row of this plan refit above about 3,563 rows (section 5,
  BOFN seed 4, to within about 10 rows), and no `r6g_sens` row above about 1,441 (its two-year runs, the same way).
  `r6g_arms_cap`'s nodes are capped. At 4,000 none of those rows would change: the fixed engine would compute them
  bit for bit, and only seed 10 changes, from hour 43,357 on. The finished rows did run this code, at smaller sizes: a
  threshold below about 3,563 rows would change the rows in section 5's table whose refits exceeded it, and those would
  need rerunning.
- **What it costs.** Any change under `twin/` changes the twin tree, so `check-tree` stops every plan cut on
  `b44b98b`. `r6g_arms_cap` has to finish first. Seed 10 then needs a plan of its own cut on the new tree, and its row
  records a different `twin_tree` from the other 63. `r6g_arms_orc` (not started) would need re-cutting too.
- **`r6g_arms_orc` will probably need some such fix anyway** **[inferred]**. It is the automated lab's uncapped BOFN
  and pKGFN on ORC. Round 6f's cost model (`out/twin6/checks/r6f/cost6f.md`, before round 6g's extra prints) has
  pKGFN's aluminum print node at 4,030 rows and its copper DED node at 7,504 rows by five years. A refit at 7,000 rows
  is 199 × 0.644 × 7³ s ≈ 12 h an output by the law, for each of the DED node's three outputs in one call. By this
  run's measurements it is worse: an evaluation at 7,000 rows takes about 34.5 s × (7,000/4,095)³ ≈ 170 s on a Zen
  3, and the plan's refits took 170-750 evaluations an output, so 8-36 h an output. Either way that is longer than an
  ORC task's 24 h `TIME`, so those runs would stop at a refit the way seed 10 does. The same model
  expected the conventional lab's networks to stay near 630-675 rows by five years, and the plan runs them on Actions.
  With round 6g's switches they passed 3,000 (section 5).
- **What it does to the comparison.** Seed 10's five-year readout would follow a rule the other 63 rows never
  reached: aluminum's print node keeps its 2,916-row hyperparameters (or a capped refit) for the last 19.5 days.
  Everything to day 1806.5, including the two- and three-year readouts, is unchanged. The effect on the five-year
  readout is likely small, but it isn't zero and can't be measured without (a).

### 7c. Reporting the arm on 15 seeds would not be neutral

**Seed 10 is not a random seed to lose.** **[measured]** from the rows and, for pKGFN's seed 10, the day-1446
checkpoint (`s10_partial.py`). The best new alloy by two, three and five years for seed 10, its rank among the arm's
16 seeds, and the median of the arm's other seeds:

| Arm | Campaign | Seed 10 at 2 y | rank | median | Seed 10 at 3 y | rank | median | Seed 10 at 5 y | rank | median |
|---|---|---|---|---|---|---|---|---|---|---|
| pKGFN (stuck arm) | Al | 0.8665 | 1/16 | 0.8075 | 0.8665 | 1/16 | 0.8311 | ≥ 0.8665 (day 1446) | 1/16 | 0.8323 (15 seeds) |
| pKGFN (stuck arm) | Cu | 0.4835 | 15/16 | 0.6800 | 0.6177 | 15/16 | 0.6815 | ≥ 0.6177 (day 1446) | 1-15/16 | 0.6854 (15 seeds) |
| BOFN | Al | 0.8632 | 1/16 | 0.8134 | 0.8632 | 1/16 | 0.8292 | 0.9175 | 1/16 | 0.8446 |
| BOFN | Cu | 0.0000 | 15/16 | 0.6809 | 0.0000 | 16/16 | 0.6812 | 0.5819 | 16/16 | 0.6923 |
| expert | Al | 0.7389 | 10/16 | 0.7574 | 0.7389 | 12/16 | 0.7665 | 0.7389 | 12/16 | 0.7665 |
| expert | Cu | 0.6293 | 3/16 | 0.6037 | 0.6293 | 4/16 | 0.6066 | 0.6293 | 8/16 | 0.6293 |
| expert, automated lab | Al | 0.7143 | 15/16 | 0.7601 | 0.7143 | 15/16 | 0.7601 | 0.7143 | 15/16 | 0.7601 |
| expert, automated lab | Cu | 0.4631 | 15/16 | 0.7152 | 0.4631 | 15/16 | 0.7152 | 0.4631 | 15/16 | 0.7152 |

pKGFN's medians are over its 15 other seeds. At five years pKGFN's seed 10 is a lower bound, because a best-so-far only
rises. Its aluminum rank is still known: 0.8665 by day 1446 already beats every other seed's five-year best
(0.8045-0.8384).

- On aluminum, seed 10 is the stuck arm's best seed at every readout. On copper it is its second worst at two and
  three years.
- **[inferred]** Seed 10 favors aluminum more than it favors this policy. BOFN's seed 10 is also its best
  aluminum seed and its worst copper seed (no new copper alloy by day 1096). The expert's seed 10 is middling or poor
  on aluminum. So in seed 10's world the network policies do well on aluminum and badly on copper.
- **[inferred]** The missing row is tied to what the campaign did, so it isn't missing at random. Every seed's
  aluminum print nodes grow with how much it prints. A seed that prints more meets larger refits sooner, and the
  largest finished refits are all in the network arms' busiest aluminum seeds (the table in section 5).

**What dropping it from every arm does to the paired comparisons.** **[measured]** at two and three years, where
seed 10's values are exact (the checkpoint is at day 1446). Each cell shows 16 seeds → 15, for pKGFN minus the
other arm, seed by seed:

| Campaign, readout | vs BOFN: mean | median | pKGFN ahead | vs expert: mean | median | pKGFN ahead |
|---|---|---|---|---|---|---|
| Al, 2 y | -0.0066 → -0.0072 | -0.0068 → -0.0125 | 7/16 → 6/15 | +0.0669 → +0.0629 | +0.0511 → +0.0431 | 16/16 → 15/15 |
| Al, 3 y | -0.0019 → -0.0023 | +0.0025 → +0.0018 | 9/16 → 8/15 | +0.0635 → +0.0592 | +0.0647 → +0.0613 | 16/16 → 15/15 |
| Cu, 2 y | +0.0916 → +0.0655 | -0.0006 → -0.0012 | 5/16 → 4/15 | +0.0948 → +0.1108 | +0.0829 → +0.0894 | 14/16 → 14/15 |
| Cu, 3 y | +0.0120 → -0.0284 | -0.0006 → -0.0012 | 6/16 → 5/15 | +0.0947 → +0.1018 | +0.0844 → +0.0885 | 14/16 → 14/15 |

- The medians, which `checks/r6g/table6g.py` reports, barely move: by at most 0.008, on aluminum against the expert
  at two years. The arm's own aluminum median drops from 0.8094 to 0.8075 at two years.
- The means move more. **Copper at three years against BOFN changes sign**, +0.0120 → −0.0284: seed 10 is the pair
  where pKGFN leads BOFN by the most (0.6177 against BOFN's 0.0000).
- **[inferred]** Most of seed 10's part in the comparison is already fixed by the checkpoint. That covers its two-
  and three-year readouts (`round6c.readouts` reads each one "exactly as a run that ended that day reports it") and
  every target it reached by day 1446: aluminum's T1-T3 and W5 (days 102.4, 224.4, 331.5 and 499.4) and copper's T1
  (day 844.6). What needs the rest of the run is the five-year readout and copper's T2, T3 and W5 (not reached by day
  1446, so censored there). If the arm is reported without finishing seed 10, the two- and three-year comparisons
  can keep all 16 seeds from the checkpoint. A rank-based five-year comparison can keep its aluminum (rank 1 either
  way). Only its five-year copper is missing.


