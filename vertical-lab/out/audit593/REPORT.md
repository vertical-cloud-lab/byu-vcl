### Planner audit (issue 593)

**Short answer.** Yes, there are more. Several are as serious as the two found earlier today. Five readers went through the planner and engine code independently. Second readers then tried to break every serious finding, and their corrections are folded in below. Beyond the unoptimized acquisition and GP-BO's never-cleared pending designs, these change results most:

1. **Every capped GP stops learning for good.** Once its data pass `max_n`, `gp.Node.fit` returns early on every later call. In round 6 tier 1, every network node in the automated lab froze around day 300 of 730. In round 3b, aluminum's print node froze around day 186.
   - Round 6f found this, documented it and added `uncap`.
   - Rounds 2–5 and tier 1 were never redone.
   - `g_arms_cap`, running now, turns the fix off. Its comment in `bench6.py` describes a sliding window, which the code does not do.
2. **BOFN's and pKGFN's atomizer model learns from settings that were never used,** in every round, and `atomstd` doesn't fix it. Its cross-validated R² is −0.02, or 0.66 when fed each lot's real settings.
3. **pKGFN's knowledge gradient is zero in 45–73 % of its aluminum scorings,** and it then falls back to BOFN's rule.
4. **Copper's planners rank alloys differently from the score that's reported.** With noise-free data, the Spearman correlation is 0.72–0.78. This is a calibration problem with an unsourced constant.
5. **In parts6 (PRs 580, 589):**
   - BOFN loses 62–75 % of its powder lots.
   - The networks' CALPHAD input has no model error, although its docstring promises one.
   - The networks compute EI against an incumbent on another scale.
6. **No random-search arm in rounds 5 or 6.**

**What can still be trusted.**
- **No published claim that one planner beats another.**
- **Lab comparisons that run the heuristic or the funnel in both labs** mostly survive.
- **Lab comparisons with BOFN, pKGFN, GP-BO or SAASBO:** their direction may hold, but not their size. The GP freeze hits the lab with more results first, so it biases them against the automated lab.

**Before any rerun,** fix rows 1–4 and 7 of the table (and rows 5, 8 and 9 for parts6), and add random search.

**Evidence.** 41 tests on PR #595. 38 are strict expected failures, each showing a bug. 3 pass, pinning things found correct. The count scripts are in [`out/audit593/`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1a40ea/vertical-lab/out/audit593/README.md). No planner code was changed and no campaign was run.

### Findings, ranked by effect on results

Line links are to `claude/twin-round6` at 3e701f3. Tests are in [`twin/tests/test_audit593*.py`](https://github.com/vertical-cloud-lab/byu-vcl/tree/e1a40ea/vertical-lab/twin/tests); "rev." marks a finding a second reader weakened, restated here.

| # | Finding | Planners · rounds | Evidence | Fix |
|---|---|---|---|---|
| 1 | **No acquisition optimization.** Known: issue 591. | All BO planners · all rounds | Issue 591 | Issue 591's plan |
| 2 | **GP-BO and SAASBO never clear a failed design, and never learn from it.** Known for pending: issue 591. Unsound builds are [skipped](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies2.py#L141-L147) and failed lots never [reach `observed()`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies2.py#L203-L224); stale pending rows stay in the kriging believer at the GP's own mean. | GP-BO, SAASBO · all rounds | `test_gpbo_learns_from_an_unsound_build`, `test_gpbo_clears_pending_when_its_design_fails`. Round 6c conventional GP-BO, mean of 2 seeds: 318 of 486 aluminum designs never finished, and only 5.5 had activity in their last 30 days. | Pending from the engine's list, by design id. Failure rows: 0, censored, or a feasibility classifier. |
| 3 | **A capped GP never takes another row** ([`gp.py:53-60`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/gp.py#L53-L60), also [`saas6.py:496-502`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/saas6.py#L496-L502)). Documented in round 6f (notes §17.1). Every committed 6c/6g row has `uncap` on. [`bench6.py:343-346`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/bench6.py#L343-L346) says `g_arms_cap` keeps "the newest half … 600 rows a GP". It actually freezes, at 300 rows for these planners. | GP-BO and SAASBO (600 rows); every BOFN, pKGFN and BOFN-SAAS node (300) · rounds 2–5, round 6 tier 1 (`arms_pre`, 128 network rows), `g_arms_cap` | `test_node_keeps_learning_past_max_n`. Tier 1, automated lab: in 64 of 64 runs every network node froze, median day 261–348 of 730. Round 5: 149 of 152 runs; round 3b: 76 of 76, aluminum print node at day 186. Day-300 checkpoint: the print node holds 432 rows, but its GP's newest is row 306. | Keep `uncap` on, or refit when the rows change (hash, not count). Correct the `g_arms_cap` comment, and don't report it as a sliding-window cap. |
| 4 | **The atomizer node learns from settings never used.** `design_id` keys on composition and keeps the first registered settings ([`campaign.py:195`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/campaign.py#L195)). Rows come from those settings ([`policies2.py:549`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies2.py#L549)), not from `L["proc"]`. Three readers found this independently. | BOFN, pKGFN, BOFN-SAAS · every round, aluminum, and copper once its node is ready. `atomstd` doesn't fix it. | `test_atomize_node_is_fed_the_settings_the_lot_was_atomized_at` and 2 engine tests. Day 300, tier 1: 176 of 244 (BOFN) and 216 of 271 (pKGFN) aluminum lots mislabeled. Node CV R²: −0.02 → 0.66 (BOFN), 0.09 → 0.47 (pKGFN). Short r6g run: 93 of 96 lots. | Use `L["proc"]`. Keep inputs per lot, and run top-ups at the lot's settings. |
| 5 | **parts6: BOFN loses most of its powder lots.** Its acquisition ignores whether a lot will be big enough. (rev.: pKGFN loses some too.) | parts6 BOFN, also pKGFN · PRs 580, 589 | `test_bofn_lots_reach_a_bars_set`. By lot id, lots that never become a bars set: BOFN 62–75 %, pKGFN 21–44 %, StdGP 11 %. BOFN uses 1.3–1.9× pKGFN's atomizer runs to G4 on P2, P4, P5. | Add powder feasibility to BOFN. Give pKGFN's own lots the same 0.6× rule as the others (it uses 1.0×). |
| 6 | **pKGFN's KG is usually flat, so it runs BOFN's rule.** Candidates are scored one at a time against the best of the others ([`net3.py:287-288`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/net3.py#L287-L288), [`net3.py:394`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/net3.py#L394)). Its fantasy count is 6 and it keeps the top 4 per stage. (rev.: the fallback is documented, and on copper it is rare.) | pKGFN · rounds 3–6, aluminum | Day-300 checkpoint: `kg_flat` 333, against 454 full and 284 new-design scorings, so 45–73 %. Copper: 3 of 48. | A fantasy-based KG over the network, as in `partial_kgfn`. Report the fallback rate per run. |
| 7 | **Copper's objective isn't the reported score.** Planners use an unsourced reference rate of 9.0 on the 30-day rate ([`policies.py:56`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/policies.py#L56), [`policies2.py:93`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies2.py#L93)). The score uses 6.65 on the long-term rate ([`campaign.py:1046-1072`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/campaign.py#L1046-L1072)). (rev.: swapping in 6.65 makes it worse, at 0.62.) | Every copper planner · all rounds | `test_cu_planner_objective_ranks_like_the_reported_score`, noise-free: Spearman 0.72 (57 alloys), 0.78 (243). In batches of 20, the two pick different alloys 29 % of the time. | Calibrate the reference for the 30-day stand-in (8.0 gives 0.95), or score on what the lab measures. Source the constant. |
| 8 | **parts6: CALPHAD has no model error.** The networks read the index the simulated world itself uses ([`NetModel.calphad`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f03b6d7/vertical-lab/twin/parts6/policies.py#L81-L85)), plus about 0.4 K of fresh noise instead of the promised fixed 2 K error. (rev.: it is the twin's public model, not hidden state.) | parts6 BOFN, pKGFN on P1, P3, P6 · PRs 580, 589 | `test_calphad_model_error_is_a_fixed_error`. The index spans 0.01–1.00 on those parts. StdGP doesn't get this input. | A fixed model error per seed, as documented |
| 9 | **parts6: the networks' incumbent is on another scale.** They model the mean margin ([`margin_of`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f03b6d7/vertical-lab/twin/parts6/policies.py#L41-L49)), but the incumbent is the mean less one sd ([`best_measured`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f03b6d7/vertical-lab/twin/parts6/policies.py#L191)). | parts6 BOFN, pKGFN · PRs 580, 589 | `test_network_output_and_incumbent_on_one_scale` (4 parts). Median gap +0.035 to +0.046 on P2–P4 and P6, against best true margins of 0.07–0.26. | Model the scatter, or compute the allowable inside the network. |
| 10 | **No random-search arm.** | Every comparison · rounds 5, 6 (rounds 2–3 had random and Sobol) | `test_round6_grid_includes_random_search`: 0 of 1,916 configured round 6 runs | Uniform random sampling over the same constrained space |
| 11 | **Stopped (censored) immersion coupons are dropped** ([`net3.py:160`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/net3.py#L160), [`policies2.py:620`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies2.py#L620)) | Copper BOFN, pKGFN · rounds 3–6 | `test_a_stopped_immersion_coupon_still_informs_the_corrosion_nodes`. Tier 1, automated lab: BOFN stopped 6,948 coupons and finished 2,288. The corrosion nodes learn only from coupons that looked good. | A censored likelihood, or an inflated-noise row through `imm_cond` |
| 12 | **parts6: arms start unequally.** Only pKGFN has the EI offset `XI`, so BOFN's EI is exactly 0 on all candidates at times. StdGP starts 6 lots, then waits; the networks start 9–17. | parts6 · PRs 580, 589 | 3 tests. On P6, BOFN's EI was 0 on all 352 candidates at 6 of 6 probes. (rev.: different Sobol seeds add variance, not bias.) | The same start-up rule and offset for every arm |
| 13 | **parts6: BOFN's pick is mostly Monte Carlo noise.** 12 fresh draws, no common base samples. | parts6 BOFN, pKGFN | `test_bofn_pick_is_not_monte_carlo_noise`. The pick matches a 2,048-draw reference 0–30 % of the time and keeps 71–90 % of the best EI. Common random numbers alone raise that to 93–96 %. | Quasi-random base samples, S ≥ 128 |
| 14 | **parts6: every GP keeps the 80 highest older values** ([`gp.py:38-48`](https://github.com/vertical-cloud-lab/byu-vcl/blob/f03b6d7/vertical-lab/twin/parts6/gp.py#L38-L48)). | parts6, all arms | `test_gp_keeps_the_poor_results`. StdGP's "newest 80" are mostly failure rows, because of the data's order. Minimize-type nodes keep their worst values. | Keep all rows, or subsample without regard to value. |
| 15 | **SAASBO's EI comes from a moment-matched mixture,** not averaged over the NUTS draws ([`saas6.py:616`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/saas6.py#L616)). | SAASBO · 6c on | `test_saasbo_averages_ei_over_the_hyperparameter_draws`. On 12 fixed models, the top pick changed in 1 and the top three in 5. | Average log-EI over the draws. |
| 16 | **Copper GP-BO in the conventional lab is mostly space-filling.** Until 4 results exist, every call adds 2 fresh Sobol designs ([`policies3.py:172`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/opt/policies3.py#L172)). | GP-BO copper · 6c conventional | 52 of 74 (s0) and 39 of 70 (s1) designs started before the 4th result, which came on day 892 and day 599. In s0, the best copper result came from them. | Report it as such and compare it with random. Cap the starting designs. |
| 17 | **Pending work isn't modeled in the networks' acquisition,** only distance rules. | BOFN, pKGFN | Code read; effect UNPROVEN. 1,187 actions pending at day 300. | Fantasize pending points (`X_pending`). |
| 18 | **Atomizer settings differ by arm.** Random, Sobol and the funnel's stream picks carry random atomizer settings. The heuristic and expert use the lab's standard ones. (rev.: the model arms don't use random settings; the aluminum gap is small.) | Random, Sobol, funnel | Atomizer failure per run, random settings vs standard: copper 0.233 vs 0.123; aluminum 0.350 vs 0.303. | Composition-only planners use the standard settings. |
| 19 | **`Space.sample` repairs instead of rejecting** ([`spaces.py:128`](https://github.com/vertical-cloud-lab/byu-vcl/blob/3e701f3/vertical-lab/twin/spaces.py#L128)). | Every candidate source | 2 tests. 10 % of aluminum samples sit on the solute cap. Copper's mean Al is 1.93 vs 0.82 wt%. (rev.: documented; the bias slightly helps the arms that sample.) | Rejection, or a polytope sampler |
| 20 | **Fairness by design, which must be stated.** In the automated lab, the heuristic's and expert's results wait for meetings; the others' don't (ENG-3). An arm also pairs an aluminum and a copper planner that share stations (ENG-4). | Automated lab; any planner-vs-planner table | `engine_counts_summary.txt`: about 940 heuristic results held per run (median 3.2 days), 0 for the networks. Copper atomizer hours: BOFN 7,300–8,700, against 4,650–5,500 for the heuristic arm's copper. | Say so in every method table. Hold the other campaign's planner fixed. |

**Lower, each with a test or a count:**
- **GP-2:** copper GP-BO encodes the design's DED settings, but its 1 kg deposit uses the best of 4 nearby blocks. This is input noise.
- **NET-5:** pKGFN's KG is biased upward by fresh draws per fantasy. It averages 0.008 for a fantasy that carries no information.
- **P6-7:** parts6 pending is wrong three ways, by about 1 design per run.
- **P6-8:** parts6 "pKGFN" has no knowledge gradient. This is disclosed except in the results table's label.
- **BASE-2:** the funnel's proxy shares the truth's assumed coefficients. A second reader measured no ranking advantage.
- **BASE-3:** the funnel's "screen complete" gate does nothing while the HPC stream is on.
- **BASE-4:** "Sobol" is Sobol only in its process settings.
- **BASE-5:** the heuristic never moves its process settings.
- **BASE-6:** random runs the full chain, but no factor is measured against random.
- **SPACE-2/3/4:** `check()` ignores `k_range` and process ranges, and `repair()` can return designs `check()` rejects.
- **GP-6:** EI uses the noisy best and a 1e-12 clamp, which changed the pick in 2 of 12 cases.
- **GP-7:** fit failures and BoTorch warnings are silenced (`gp.py:21`, `except: pass`).
- **NET-7:** network node inputs aren't scaled to [0, 1].
- **ENG-5:** `view["estimate"].__self__` reaches the truth. No planner uses it.
- **P6-9:** `run.bars` holds `true_margin`. Not read.

**Unsourced constants that drive results:**
- Copper's reference rate 9.0.
- The GP caps: 600, 300, and 160 in parts6.
- GP-BO's 4 results before modeling, and `Async.N_NEW=4`.
- `D_TAKEN`/`D_BATCH` 0.03/0.08, `K_KG=4`, `N_NET`/`N_RAND` 384/96, F=6, S=24.
- The 3 % usable-powder threshold, and the PIP-to-tensile priors.
- The funnel's `N_SCREEN`/`KEEP` 256/24 and its pass thresholds.
- The soundness gates: 0.98/0.3, and 0.97/0.5.
- `KANBAN_WEEKS`, `GATE_W`, and the 2:1 atomizer share.
- The cost add-ons of $900 and $2,200.
- parts6 pKGFN's `USD_PER_H=25`, `XI=0.02`, the 0.25 coupon factor and its stop thresholds; `min_dist=0.12` and S=12.

### Checked and found correct

- **The engine's pending list is exact.** It equals queued plus held work, and `inflight == len(pending)`; `test_pending_is_exactly_the_work_queued_or_held` passes on a 150-day run with failures and redo-or-stop. BOFN and pKGFN read it: 1,187 of 1,187 entries have a queued result. Issue 591's claim holds.
- **Results reach a planner only at release.** The true utility goes only to `demonstrated`, never to the view.
- **No twin-round planner reads the truth.** `sim_open` is the biased open-database model, and the expert's screen is too.
- **Aluminum's planner objective is the score's formula,** and its test passes.
- **The same truth, market, facility and HPC-stream draws go to every arm for a seed.** Per-measurement noise is drawn in action order.
- **The flags planners write into the engine's dicts never collide with engine keys.**
- **The models match their references.** The kriging believer is correct. `TinyGP` matches `SingleTaskGP`, `TinySAAS` matches `SaasNode`, and `SaasNode` averages over its MCMC draws. Inputs are encoded to [0, 1], and the NUTS settings are BoTorch's defaults.
- **The networks learn each failure at its own node.**
- **Nothing is silently dropped.** Rejections are reported to the planners, and made designs keep the composition rules apart from `k_range`.
- **`HETERO["fast"]` is keyed by instrument,** not by the arm.
- **parts6:** the next-wave outputs and creep censoring are right. StdGP learns failures and refits.
- **The reports** censor days to target at the horizon, with Kaplan-Meier medians (skimmed only).

### Not covered

- **The effect on days-to-target** of rows 3–9 and 11. It needs paired reruns, which were out of scope.
- **A line-by-line comparison with the `partial_kgfn` repository.**
- **Code paths not read:**
  - round 2's own propose paths, `SAASMAP` and the cost-aware arms;
  - checkpoint resume and planner state;
  - SAASBO above 600 rows uncapped;
  - the parts6 control and machine (`compare.py`), and `PKGFN_TG`.
- **The bounds against the proposals' tables,** including copper Si (issue 591).
- **The targets.** They come from truth seed 0, while runs vary the seed.

### Which published numbers still stand

| Published | Trust | Why |
|---|---|---|
| **Any claim that one planner beats another.** Examples:<br>• r3: BOFN and pKGFN reach aluminum halfway in 11 and 10 of 12 seeds, against 2 or fewer for the rest<br>• "the funnel wins copper" (r3, r5, r6 §13.10)<br>• r2: SAASBO is worse than GP-BO<br>• r5: "the policy does more than the lab"<br>• r6g's pilots<br>• PR 589: BOFN beats pKGFN, 55 to 49<br>• PR 580: "no optimizer is clearly ahead" | **No** | Rows 1–9 hit different arms in different directions, and rounds 5–6 have no random arm. |
| **Lab comparisons that run the heuristic or the funnel in both labs.** Examples:<br>• r3b: heuristic aluminum T1, 2.4× or 1.9×<br>• r3b: funnel copper T2, 3.0–3.2×<br>• r4's plan rows with these planners<br>• r5: aluminum T1 tie, copper 1.5–2.1×<br>• r6 tier 1's `fast` rows | **Mostly** | No high finding touches these planners. Caveats: copper's objective (row 7, the same in both labs) and the funnel ranking the stream (by design). |
| **Lab comparisons with BOFN, pKGFN, GP-BO or SAASBO.** Examples:<br>• r4's BOFN plan rows<br>• r5: copper at least 2.0–2.5×, aluminum T2 1.3–1.4×<br>• r6 tier 1: T3 1.9–2.1× | **Direction perhaps, size no** | The freeze hits the lab with more results first. In tier 1, the automated lab's nodes were frozen for 45–61 % of the two years. The conventional lab's were frozen for 1–38 %, where they froze at all. Rows 1, 4 and 11 add to it. |
| **Money, stations, crucibles, stock, the used market, and the 6c–6e switch pilots with `fast`** | **Yes, for the planner that made them** | These are engine-side. They describe what that planner's campaign consumed. |
| **6f cost and timing for GP-BO and SAASBO** | **Mostly** | Thinking time ignores pending rows, which row 2 inflates. |
| **`g_arms_cap` (running)** | **No, as labeled** | Its GPs freeze; it is not a sliding-window cap. |
| **`g_arms` (uncapped)** | **No, for method claims** | Rows 1, 4, 6, 7 and 11. |
| **parts6 lab claims and values.** Examples:<br>• PR 580: G4 in 133–139 of 144 against 86, 1.27–1.37×, at least $26.5–28.8M<br>• PR 589's speed-ups and values | **StdGP rows mostly; BOFN and pKGFN rows no** | Rows 5, 8, 9, 12 and 13. |

### Checklist: every new planner, before its results are reported

1. **Acquisition.** On frozen models at saved decision points, report the gap between the planner's acquisition value and a strong reference search, and the time each takes.
2. **Feasibility.** Every returned design meets every limit exactly, including n-choose-k. The order of elements changes nothing.
3. **Data.** At each decision, the rows each model holds equal the results in the view, with no silent cap. A test shows that new rows change the model (row 3's test).
4. **Failures and censoring.** Every failed, unsound or stopped result reaches the model, or the report says it is dropped and why.
5. **Inputs.** Each training row carries the settings its result was actually made at (row 4's tests).
6. **Pending.** Pending comes from the engine, by design id. A design with no work left is not pending. Pending is modeled with fantasies, or the report says how it is handled.
7. **Objective.** With noise-free measurements, the planner's utility ranks alloys the way the reported score does (row 7's test). Every constant in it has a source.
8. **No hidden truth.** Planners get only `view()`, with no `run.truth`, no bound methods and no noise-free values. A sealed-truth test passes.
9. **The method.** List every departure from the paper and the reference code. Unit-test the method against the reference on a toy problem (BoTorch qLogEI; `partial_kgfn`'s KG). Report fallback rates.
10. **Monte Carlo.** Use fixed base samples and enough draws that repeated picks agree. Use log-EI and a noise-aware incumbent.
11. **Fairness.** Give every arm the same starting designs, start-up rule, process-setting freedom, fidelity options, thinking-time accounting and decision delays, or put each difference in the table.
12. **Baselines.** Include uniform random search over the same constrained space, at least 12 paired seeds, and days to target censored at the horizon.
13. **Reproducibility.** The run reproduces from its seed on the pinned environment and resumes from a checkpoint to the same row.
14. **Tests.** Each item is a test in `twin/tests/` that runs in seconds.
