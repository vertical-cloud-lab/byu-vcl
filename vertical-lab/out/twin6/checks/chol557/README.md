# Issue 557: the SAASBO runs that stop in `TinySAAS._factor`

Made on 2026-12-25 on branch `claude/issue-557-20261225-0158`, from the head of `claude/issue-557-20261209-2227`
(dbcb303, twin tree `8a547b5`, the tree the ORC plans pin). Everything is simulated.

## 1. What fails

The ORC report of 12 December (`hpc/byu_rc/results/twin6/20261212T030740Z/README.md`, section 5, on
`claude/issue-557-20261212-0307`) names six runs that raise `numpy.linalg.LinAlgError: Matrix is not positive
definite` in `TinySAAS._factor` (`twin/opt/saas6.py`, line 590 on that tree) every time they are run:
`r6c_vertical_parallel_saasbo_generous_s7` and `_s10` at SAASBO's three switch thresholds (0.5 h in `saas_orc`,
0.25 h and 1 h in `saas_max`). `_factor` called `np.linalg.cholesky` once, on the kernel plus the draw's noise and
1e-8, with no retry.

From the ORC rows and timing rows of that report (`small.tar.zst`):

| Run | Fails at | Where | The last NUTS chain before it |
|---|---|---|---|
| seed 10 | day 442.542, aluminum, 259 rows | `with_rows`, the kriging believer for designs in flight (`policies3.py` line 188) | healthy: step 0.176, no divergences, n_eff 54, R-hat 1.02 |
| seed 7 | day 600.708, aluminum, 263 rows | `TinySAAS.__init__`, the posterior itself | broken: step 0.0083 (the run's median is 0.27), 196 divergences, n_eff 3.1, R-hat 2.19; the chain before it had 96 divergences |

Up to the crash, each seed's SAAS timing rows are the same at all three thresholds (1,098 rows for seed 10, 1,649 for
seed 7), as they should be: the threshold acts only later.

**Three more fail the same way.** In ORC's rows as fetched on 25 December (`claude/issue-557-saas-rows-20261225`,
b74588b, `out/twin6/slices/saas_orc/status.md` and the `*.errors.jsonl` files), every error record of `saas_orc`
and `saas_max` is the same `LinAlgError` in `TinySAAS._factor`, from three more runs: the automated lab's SAASBO
seed 14 (from its day-729 save; its next task stops after the NUTS fit at day 734.583) and the conventional lab's
SAASBO seeds 4 and 6 (each before its first save). So nine runs in all.

## 2. The cause

**What makes `_k`'s matrix fail when the kernel itself doesn't.** `_k` builds each squared distance in the expanded
form |a|² + |b|² − 2a·b, on inputs divided by the lengthscales. On a column where many rows share one nonzero value c,
that column adds c²/ℓ² + c²/ℓ² − 2c²/ℓ² between them: zero in exact arithmetic, but each term is rounded to about
2.2e-16 · c²/ℓ². With ℓ = 1e-5 and c = 0.7 the error in r² is about 1e-6 per entry, and in the Matérn-5/2 kernel
(k ≈ σ²(1 − 5r²/6) near r = 0) about σ² · 1e-6. With σ² = 10 that's 1e-5 per entry, spread over 259 rows, against
a noise term of 1e-4, and the matrix goes indefinite. Direct differences have no such term: the column adds exactly
0. BoTorch's SAAS likelihood builds its distances that way (`compute_dists` in `botorch/models/fully_bayesian.py`), so
the draws come from a posterior defined with direct differences. BoTorch's posterior object doesn't: it goes through
GPyTorch's `MaternKernel`, which centers the inputs and then uses the expanded form. Centering removes a column with
one value in every row exactly, but not a value that a group of rows shares in a column that varies. On seed 6's
draw in section 6, BoTorch's own matrix is indefinite too, and gets through only because GPyTorch adds 1e-4 to its
diagonal.

On the real designs (`synth.py`, `synth.txt`; `saas6.bench_data("flaime_al", 263)`, the automated lab's aluminum
designs, d = 23: columns 15-17 hold one value in all 263 rows, column 14 is zero in all of them, five columns hold
two values):

| Condition | `_k` (expanded) | direct differences |
|---|---|---|
| a typical draw, noise at its floor (1e-4) | factors, smallest eigenvalue 1.0e-4 | the same |
| output scale 1e4, or 1e8 | factors | factors |
| 10 duplicated rows (5 exact, 5 within 1e-9) | factors | factors |
| lengthscale 1e-2, 1e-3, 1e-4 on column 17 | factors (down to 9.46e-5 at 1e-4) | factors (1.0e-4) |
| **lengthscale 1e-5 on column 17** | **fails: −7.4e-4; needs jitter 1e-4 × the mean diagonal** | factors (1.0e-4) |
| lengthscale 1e-6, 1e-7, 1e-8 on column 17 | fails: −5.5e-2, −1.5, −68; needs 1e-2, 1, 10 × | factors |
| the observed rows, lengthscale down to 1e-6 on column 14 (zero in all of them) | factors | factors |
| **the same plus 20 designs in flight sharing 0.3 in column 14, lengthscale 1e-6** (5 such designs factor) | **fails: −4.1e-4** | factors |
| every lengthscale 1e-3 or 1e-5 | factors | factors |
| every lengthscale 100, output scale 1e10 / 1e12 (a nearly rank-one kernel) | factors / fails | factors / fails; jitter 1e-8 × the diagonal fixes both |

So on their own, near-duplicate rows, a noise draw at its floor (`MIN_INFERRED_NOISE_LEVEL`, 1e-4, which holds the
smallest eigenvalue at 1e-4) and a large output scale don't fail. Only an output scale of about 1e12, which SAAS's
Gamma(2, 0.15) prior makes implausible, does. The rounding in `_k`'s squared distances does fail. It hits the
posterior itself when the shared column is in the observed rows (seed 7 failed there), and only the believer copy
when the shared value is in designs in flight on a column the observed rows all leave at zero, which add exactly 0
there whatever the lengthscale. Seed 10 failed that way: its posterior factored at day 442.542 and its believer copy
didn't. Jitter alone, at the sizes the fix allows (at most 1e-6 of the mean diagonal), wouldn't rescue the rounding cases: they need
1e-4 to 10 times the mean diagonal, which would change the posterior. Built from direct differences, the same matrix
factors with nothing added.

**Why a lengthscale that short, and how far real chains are from it.** A column with one value in every row doesn't
change the likelihood, so its lengthscale's posterior is its prior. BoTorch's SAAS prior is ℓ = 1/√(τ²λ), with τ² ~
HalfCauchy(0.1) and λ ~ HalfCauchy(1) per column (`botorch/models/fully_bayesian.py`, `sample_lengthscale`), so
such a column's draws are only as short as the global scale τ² lets them be.

Two NUTS chains on the same bench data at seed 10's size, 259 rows ([`draws.py`](draws.py), [`draws.json`](draws.json),
BoTorch's defaults, 16 draws each), are far from failing:

- the shortest lengthscale any draw put on a shared column was 0.044 and 0.16;
- the noise draws were 0.005-0.006, not the floor;
- the closest draw would have failed only with that lengthscale cut 1e5-fold, to about 4e-8.

Under the prior, ℓ < 1e-5 needs τ²λ > 1e10, a probability of about 2τ²/(π · 1e10) per draw and column. That is
negligible at the τ² these chains imply. So **a crash takes a posterior far from these**: τ² several orders of
magnitude larger, which the closely spaced designs of a late campaign can ask for (the closest two of these 263 are
2.5e-4 apart), with noise near its floor, or a chain that has broken down, as seed 7's last two had. **Which of these
hit seeds 7 and 10 isn't known:** their own matrices can't be rebuilt on this runner (section 6), and this is
inferred from the prior and from bench chains, not measured on the failing draws.

**A measured case, and a third route.** Replayed on this runner, the conventional lab's seed 6 reached the condition
on its own trajectory, at day 1460.542 with 251 aluminum rows (section 6). The chain was healthy (R-hat 1.014, 1
divergence), and it had converged on a degenerate posterior. Every one of its 16 draws put a lengthscale of 1.0e-6 to
1.2e-5 on column 0 and the noise at its floor, with every other lengthscale 30 or more. Column 0 varies: 81 rows at 0,
6 at 1, and the rest spread from 0.37 to 0.98. So here it was the data, not the prior on a constant column or a broken
chain, that drove the lengthscale there: the model treats rows that differ in column 0 as unrelated and fits each one
exactly. The rounding then falls on the rows with a nonzero value in that column, where (x/ℓ)² reaches 5e11. It hits
each row's distance to itself, so the kernel's diagonal drops by up to 1.2e-4, more than the noise floor of 1e-4 adds
back, and the distances between the 6 rows that share 1.0. One draw's matrix failed. A broken chain isn't needed
and isn't enough: across the two replays' 304 NUTS fits, 32 had R-hat above 1.1 (up to 4.3) and none of them gave a
matrix that failed, while the one fit that did was converged.

The fix doesn't depend on knowing which. The direct form removes the rounding entirely, jitter covers a matrix that is
ill-conditioned in itself, and each retry's record says which it was (`kernel: direct` with `tries: 0` is the
rounding; `tries` of 1 or more, a matrix that needed jitter).

## 3. The fix (commit f0ecf9d, twin tree `bf8792c`)

`twin/opt/tinygp.py` (`safe_cholesky`, `safe_factor`, `sqdist`, `NotPSD`) and `twin/opt/saas6.py`:

1. `np.linalg.cholesky` on `_k`'s matrix, exactly as before. **If it succeeds, nothing else happens**, so every run
   that never failed is unchanged bit for bit (the identity check, section 5).
2. Only if it raises, the draw's matrix is built again from direct differences (`_kd`) and factored. That draw keeps
   the direct form for its cross-covariances too (`_post_t`), and so do the believer copies (`with_rows`).
3. Only if that fails too, jitter scaled to the kernel: 1e-8, 1e-7, then 1e-6 of the matrix's mean diagonal (as in
   GPyTorch's `psd_safe_cholesky`: 1e-8, ten times more each try, three tries, but relative rather than absolute).
   Correction: the comment above `JITTER` in `tinygp.py` gives GPyTorch's three tries, but linear_operator 0.6.1,
   the version installed in this session, tries six times, up to 1e-3 (`cholesky_max_tries` 6). The comment is left
   as it is, so that the plans' twin tree doesn't change. Three tries relative to the mean diagonal keep the jitter
   below the noise floor; GPyTorch's six reach ten times it.
4. Past that, `NotPSD` (a `LinAlgError`) names the GP, its rows, the day, the draw, the smallest eigenvalue and the
   last jitter. A matrix with entries that aren't finite stops at once.

Each retry is recorded on the node and goes into the run's row under
`r6.r6c.r6f.campaigns.<campaign>.chol_retries`: `day`, `n_rows`, `n` (the matrix's size, more than `n_rows` in a
believer copy), `draw`, `kernel: direct`, `jitter`, `jitter_rel`, `tries` (0: the direct form factored with no
jitter). A row has the key only if there was a retry. All of it is deterministic: no random numbers, a fixed
sequence of attempts.

**The same bare Cholesky elsewhere:** `TinyGP._factor` (`tinygp.py`), the numpy posterior for GP-BO and for SAASBO's
default GP after its switch, had the same single call and the same expanded distances (squared exponential), and gets
the same treatment. No other numpy factorization is on the SAAS or GP path. BoTorch's and GPyTorch's own posteriors
(`SaasNode`, the MAP fits) already go through `psd_safe_cholesky`. `twin/gpcheck6.py` factors fixed test matrices
only.

## 4. Tests

`twin/tests/test_chol557.py`, 12 tests:

- `safe_cholesky` is the bare call when the matrix factors, adds jitter scaled to the matrix when it doesn't (7e-8
  for a rank-1 7·11ᵀ; three tries for an eigenvalue of −5e-7), and stops with a clear error past the last try or on
  an entry that isn't finite; `sqdist` is direct;
- **unchanged when it factors:** TinySAAS against inline copies of round 6g's `_factor` and `_post_t`, mean, sd,
  factors and believer copies bit for bit, and no `chol_retries`; the same for TinyGP;
- **the failing case passes:** a draw with lengthscale 3e-6, 1e-6 or 1e-7 on a column every row shares, near the
  noise floor, on clustered designs. The old code raises. The new code gives the posterior with that column left out
  (rtol 1e-8), records `{day: 442.542, n_rows: 40, n: 40, draw: 2, kernel: direct, jitter: 0, tries: 0}`, and its
  believer copy keeps the direct form for that draw;
- the error names the GP: `saas_nuts GP (flaime_al/saasbo/utility), 10 rows, day 600.708, draw 1 of 2: ...`;
- **against BoTorch:** in a failing case, the new TinySAAS matches BoTorch's own SAAS posterior (atol 1e-7);
- `round6c.report6f` writes `chol_retries` only when there were some.

Results: section 5.

## 5. Checks

All on this session's GitHub runner (Intel Xeon Platinum 8573C, 4 vCPUs), under the pin (`TWIN_PIN=portable`,
`PYTHONHASHSEED=0`), on the fixed tree `bf8792c`.

- **Tests** ([`tests.txt`](tests.txt)), the whole suite in two processes as round 6g ran it:
  - First half (`test_round6c`, `test_saas6`, `test_think6`, `test_bound6g`, `test_chol557`, and every file outside
    round 6's own suites): 263 passed, 3 failed, 4 skipped.
    - Two of the failures were `test_narration`'s, from `soundfile` missing in this session's environment. With it
      installed, all 3 narration tests pass.
    - The third, `test_round3::test_round2_reproduces_on_the_refactored_engine` (0.5421033031864272 against the
      committed 0.5421033031864367), fails the same way on round 6g's tree (dbcb303) on this machine. Round 2's
      heuristic doesn't reproduce its committed result on this CPU; the fix isn't involved.
  - Second half (`test_round6`, `test_round6b`, `test_like6`, `test_market6`): 48 passed.
- **GP check** (`python -m twin.gpcheck6`, [`gpcheck_new.json`](gpcheck_new.json), 1,203 s), against the committed
  references (`gpcheck.json`, `_dec4`, `_r6c`, `_r6g`): no problems, no versions differ. Every short run's row and
  event log match, and the late runs' network states. All GP states match but one, `conventional_bofn3_r6c`'s. The
  kernel probe matches except its `torch_blas` and `torch_math` groups. None of these goes through the changed code:
  the probe feeds fixed inputs through torch, and BOFN's GPs are GPyTorch's. **Round 6g's engine (dbcb303) on the same
  machine** ([`gpcheck_old.json`](gpcheck_old.json), 1,160 s) gives the same 200 hashes, apart from each run's
  seconds, and the same three mismatches. So they come from this Intel CPU, not from the fix. Round 6g's own checks
  matched on an EPYC 9V45, and earlier rounds' on the plans' EPYC 7763.
- **Identity** ([`identity.py`](identity.py), [`identity.json`](identity.json)): **the same** on all three 200-day runs, round 6g's engine (dbcb303) against the fixed one: the automated lab's SAASBO, seed 0 (6 NUTS fits, 19 acquisitions), the conventional lab's SAASBO (1 and 3), and the automated lab's GP-BO, whose acquisitions go through `TinyGP`. The row (less `gpcheck6.NOT_IN_ROW`), event log, GP state and SAAS timing rows match bit for bit, with no retries. The only top-level row keys that differ are `code`, `gp` (the fit counts with their wall seconds), `seconds` and `timing`. So only a failed factorization changes anything, and the finished SAASBO rows still count.

## 6. Reproducing it from the seeds

**Seed 10 could not be brought to its crash here.** The replay (`/tmp`, not kept: bench6's cfg for
`r6c_vertical_parallel_saasbo_generous_s10`, round 6g's engine, the pin) was compared with ORC's SAAS timing rows
for the run (`saas_orc` job 3, `small.tar.zst`). It matched them row for row for 238 rows: 67 NUTS chains with the
same step size, leapfrog steps, acceptance and divergences, and the acquisitions between them, up to day 270.6. The
68th chain, at day 270.792 with 73 rows and the same seed (83), came out different: step size 0.3365 here against
0.3543 on ORC, and 0 divergences against 6. From there the runs differ.

That is with `XLA_FLAGS=--xla_cpu_max_isa=AVX2`. Without it, the replay already differed at row 40 (day 190.458:
step 0.267 against 0.221). So JAX's NUTS draws on this runner's Intel Xeon Platinum 8573C aren't bit for bit those of
ORC's AMD EPYC 7763, even with the vector width capped, and ORC's state at day 442.542 can't be reached on this
machine. On Zen 3 it can: ORC itself, where the plans pin `CONSTRAINT=zen3` for this reason. So the cause in section 2
rests on matrices built with the failing condition, not on the seeds' own matrices.

**The conventional lab's seeds 4 and 6, replayed on the fixed engine on this runner** ([`replay.py`](replay.py):
bench6's cfg for each run id, the pin, from day 0). These are this CPU's trajectories, not ORC's, and ORC's error
records give no day for these two runs, so nothing here can be lined up with ORC's crashes. Both were stopped at
06:00 UTC, with the job's time running out, short of day 1826.

- **Seed 6 reached the condition at day 1460.542**, in aluminum with 251 rows, in `TinySAAS.__init__`: the posterior
  itself, where ORC's run of this seed failed too. The failing draw was draw 9 of 16, with a lengthscale of 1.4e-6 on
  column 0, noise 1e-4 (the floor) and an output scale of 1.17.
  - From `_k`'s expanded distances the smallest eigenvalue is −5.0e-5 and `np.linalg.cholesky` refuses the matrix,
    which is where round 6g's engine raises. Up to that point the fixed engine is round 6g's bit for bit (section 5),
    so round 6g's engine would have stopped there.
  - From direct differences the smallest eigenvalue is +1.0e-4 and the matrix factors with no jitter. The row's
    record is `{day: 1460.542, n_rows: 251, n: 251, draw: 8, kernel: direct, jitter: 0, jitter_rel: 0, tries: 0}`:
    the rounding route.
  - The next acquisition, at day 1460.667, rebuilt the same posterior and recorded a second retry. The run carried
    on to day 1474.5, with 254 rows, without another.
  - The draw's inputs and diagnostics are in [`replay_s6/`](replay_s6/): `retry0.npz` holds X, the 16 draws'
    lengthscales, output scales and noise, and `retryN.json` the diagnostics.
- **BoTorch's own posterior on the same 16 draws** ([`botorch_s6.py`](botorch_s6.py),
  [`botorch_s6.txt`](botorch_s6.txt)) computes, but only because GPyTorch adds jitter. Its matrix for that draw,
  built from centered expanded distances, has a smallest eigenvalue of −7.3e-5. `psd_safe_cholesky` adds 1e-8, then
  ten times more on each try, until 1e-4 (the size of the noise floor) lets it factor. BoTorch's matrix differs from
  the direct one by up to 6.1e-5, and `_k`'s by up to 1.2e-4.
- **Seed 4: no retry** up to day 1520.4: 155 NUTS fits and 474 acquisitions, with 247 aluminum rows. Both
  replays' counts are in [`replays.json`](replays.json).
- **The chains:** across both replays, 99 of 304 NUTS fits had divergences (up to 237) and 32 had R-hat above 1.1
  (up to 4.3). Only the one posterior at day 1460.5 failed. It came from a healthy chain (step 0.40, 1 divergence,
  smallest n_eff 83, R-hat 1.014) that had converged on the degenerate posterior described in section 2.

On Zen 3, `replay.py` should take seeds 7 and 10 to their crash states on ORC's own trajectories and save their
matrices, if JAX's draws there match ORC's as they did in the plans' checks. That hasn't been run. The reruns'
`chol_retries` will in any case say which route each crash took.

## 7. The plans (not submitted)

Cut by `slices/cut_saas_fix.py` on the fixed tree (`twin_tree` `bf8792c`, commit f0ecf9d; nothing in `twin/`
changes after it). Each run starts again from day 0 and keeps its experiment (`saas` or `saas_max`), so its row
joins the others of its experiment.

| Plan | Runs | CPU-hours (9V45) | Jobs | `--hours` | Waves 9V45 / Zen 3 | Wall-clock, Zen 3 | `MEM` |
|---|---|---:|---:|---:|---:|---:|---:|
| [`saas_fix.json`](../../slices/saas_fix.json) | the six: seeds 7 and 10 at 0.25 h (101 h each), 0.5 h (175 h each) and 1 h (360 h each) | 1,272 | 1 | 21 | 18 / 36 | about 32 days | 16G |
| [`saas_fix_more.json`](../../slices/saas_fix_more.json) | the three found since: automated seed 14 (175 h), conventional seeds 4 and 6 (10.6 h each) | 196 | 1 | 22 | 8 / 17 | about 16 days | 16G |

The CPU-hours are round 6f's cost model (`twin/opt/think6_cost.py`), as for `saas_orc.json` and `saas_max.json`.
The ORC report found that the model puts the networks at 4-8 times their real time, but "the SAAS arms may be the
exception" (NUTS gets dearer as rows grow). The wall-clock is set by the two 1 h runs. The 0.5 h runs, which are the main comparison,
are in the first wave and take about 18 waves on Zen 3. `MEM` is the SAAS plans' 16G: four SAASBO runs per task, and
`saas_max`'s 16G tasks held 6.5-7.8 GiB at 1 h (ORC report, section 4).

Submit lines, in the form of the SAAS plans' current cron lines (from the `saas_orc` and `saas_max` provenance in
the ORC report). The branch must be named, and the plans have to be re-cut if anything in `twin/` changes on it
before the first submit:

```bash
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_fix.json claude/issue-557-20261225-0158
TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=22 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_fix_more.json claude/issue-557-20261225-0158
```

then one cron line each, e.g.

```
42 * * * * bash -lc 'date -u; TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif EXCLUDE=m12-2-25 CONSTRAINT=zen3 MEM=16G HOURS=21 bash ~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh submit twin out/twin6/slices/saas_fix.json claude/issue-557-20261225-0158' >> ~/vcl_hpc/logs/cron.log 2>&1 # twin6-saas_fix
```

**The old plans keep rerunning these runs.** `twin_slices.sbatch` retries a run that raised. So every task of
`saas_orc` jobs 1, 2, 3 and 5 and of `saas_max` job 2 still runs its failing runs on the old tree, from day 0 (seed
14 from day 729), and they fail again, costing hours of a CPU each time (about 1 h for seed 14, 6 h for seed
7). Those jobs can't
reach "nothing left", because rows from the new plans land in other job directories. When `status` shows only these
runs left in a job, that plan's cron line can go. Alternatively, take the nine ids out of the plan copies under
`~/vcl_hpc/twin6/saas_orc/` and `~/vcl_hpc/twin6/saas_max/`. Neither has been done.

## 8. SAASBO before the reruns

[`survivors.md`](survivors.md) (`survivors.py`) uses the same rows as `compare_orc.md` on
`claude/issue-557-saas-rows-20261225` (b74588b; ORC's twin tree `8a547b5`; the conventional lab's GP-BO from round
6f on Actions, tree `619127a`). Its paired medians match that table. It adds two things: how many seeds SAASBO was
earlier or later on, and the range SAASBO's median over all 16 seeds can still take whatever the missing seeds turn
out to be.

**Which seeds are missing.** In the automated lab SAASBO has 11 of 16 seeds: 7, 10 and 14 crash, and 5 and 8 were
still running at the fetch (days 1478 and 1633). GP-BO has 15 (seed 4 is still running), so 10 seeds are paired. In
the conventional lab SAASBO has 14 (4 and 6 crash) and GP-BO all 16, so 14 are paired.

**What the paired seeds say (provisional).**

- *Automated lab, aluminum:* no clear difference. SAASBO was earlier to T1 on 5 seeds and later on 4, and 5 / 5 for
  T3. It was later to T2 on 6 of 10 (median day 300 against 224), and its best was higher on 8 of 10 by years three
  and five (median 0.773 against 0.760 and 0.763). All 10 switched to the default GP, at a median day of 1036 with
  898 rows, so its years four and five are mostly the default GP's.
- *Automated lab, copper:* SAASBO is behind. It was later to T3 and to within 5 % of the oracle on 8 of 10 seeds each
  (median day 639 against 464, and 782 against 525). Its best was lower by year two on 9 of 10 (0.707 against 0.741)
  and level by year five (5 / 5; 0.747 against 0.758).
- *Cost:* the automated lab waited 204 h for SAASBO's suggestions over five years, against 49 h for GP-BO's (median
  over the seeds, `compare_orc.md`).
- *Conventional lab:* SAASBO is mostly behind or level. It was later to T1 on 8 of 14 seeds for aluminum, although
  its median is earlier (225 against 248: the medians and the per-seed counts disagree at this many seeds), and on 9
  of 14 for copper. Copper's best by year five was lower on 10 of 14 (0.592 against 0.673).
- *How strong:* none of these is decisive on its own. A two-sided sign test gives p = 0.11 for 8 of 10 and 0.02 for 9
  of 10, before allowing for the dozens of comparisons in the table.

**How far the missing seeds can still move it.** The 16-seed ranges are wide, so several of these can still reverse.
In the automated lab, SAASBO's 16-seed median day to T3 can land anywhere from 297 to 765 (aluminum) and 479 to 838
(copper). Copper's best by year five can land between 0.744 and 0.757, and GP-BO's median over its 15 seeds is 0.753.

**How to label a comparison on these seeds.** For example: *"SAASBO against GP-BO, paired by seed on the seeds both
have finished (automated lab: 10 of 16; conventional lab: 14 of 16); provisional. Left out: SAASBO's automated seeds
7, 10 and 14 and conventional seeds 4 and 6, which crashed on a numerical fault in our posterior code (issue 557), so
this is conditional on SAASBO not crashing, not a random sample of seeds; also SAASBO's seeds 5 and 8 and GP-BO's
seed 4, still running."* Don't present it as SAASBO over 16 seeds, and don't compare unpaired medians of whatever
each planner has finished.

**Why the crashed seeds may differ.** A crash needs a posterior draw whose global scale τ² is large enough that a
column every row shares gets a lengthscale of about 1e-5 or less (section 2). That depends on the data the run has
collected and on how the chain behaves with it. Seed 7's last two chains were broken (96 and 196 divergences, R-hat
1.4 and 2.2). So a crash isn't a coin toss independent of the run. Seeds where SAAS finds the function rough, or its
chain mixes badly, may also be seeds where SAASBO does worse, or better. In the one case measured (section 6, seed 6
on this runner), the failure marked a posterior that had collapsed onto one column with a lengthscale near 1e-6 and
the noise at its floor. In that state SAASBO's model treats any candidate that matches no observed value in that column as unknown,
so its suggestions are nearly uninformed for as long as the state lasts. That hints that crashed seeds are ones where
SAAS's model had broken down, at least for a while, but it is one case. Leaving them out can bias the comparison,
and which way isn't known.

What is known: up to the crash, each of these runs is the same at all three thresholds, and the fix changes nothing
before its first retry. On Zen 3, where JAX's draws match ORC's, the reruns will therefore follow the crashed
trajectories exactly up to the crash day and differ only after it.
