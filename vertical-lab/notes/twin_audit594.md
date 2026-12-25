# Audit of the twin's planner code (issue 594)

What was read: `claude/twin-round6` at `3e701f36`, plus `twin/parts6/` on PRs 580 and 589. No planner code was
changed and no campaign was run.

Method:
- The first attempt (on Fable) drafted the findings and tests. This retry checked each claim against the code itself.
- A second reader then tried to refute every serious finding, one reader per area: networks; baselines, expert and
  engine; GP-BO and SAASBO; `parts6`.
- Every finding below has either a test in `vertical-lab/twin/tests/test_audit594_*.py` or a count from committed
  rows or event logs. A test marked `xfail(strict=True)` asserts the correct behavior and fails on today's code. A
  finding with neither is labeled *unproven*.
- Paths are under `vertical-lab/twin/`. Rounds r1-r3 are `bench`-`bench3`. Round-6 grids are named as in
  `bench6.EXPERIMENTS`. "Fast" is the heuristic for aluminum plus the funnel for copper.

The suite: 59 pass, 62 are expected failures, 1 module skips here (`parts6`, which needs PR 580 or 589), and none
passes unexpectedly.

## Short answer

Yes, there are more. Besides issue 591's two flaws, at least 15 defects in the main twin, and 5 more in the `parts6`
twin, can change which planner wins. Every published comparison between planners rests on several of them, and they
pull in opposite directions:

- **They favor the networks (BOFN, pKGFN).** In round 6 the networks choose new alloys from the HPC stream after a
  prescreen: the funnel's screen plus a proxy built from the hidden truth's own coefficients. GP-BO and SAASBO search
  a plain Sobol pool.
  - Per 384 candidates, the prescreen holds 127 aluminum designs better than the best reference alloy. A random 384
    from the stream hold 30, and GP-BO's Sobol points come in at that random rate.
  - With deliberately wrong coefficients the prescreen still holds 84, so the screen and the stream matter more than
    the leak itself.
- **They count against the networks:**
  - Their atomizer model learns each lot at the wrong settings, which is why most of their aluminum powder was too
    small to print.
  - The engine gives their parts 1.4-1.6x the measurement scatter.
  - Stopped copper coupons stay "pending" forever and inflate their copper incumbent.
  - In tier 1 and rounds 2-5, their models stop learning at the row cap.
- **They count against the heuristic and the expert:**
  - Neither ever changes print settings. On aluminum, 8 % of designs are usable at the defaults against 18 % with the
    settings tuned.
  - The expert runs out of moves. In the automated lab it tests no new alloy after a median day 583 for aluminum
    (511 for copper), in 16 of 16 seeds.
  - The heuristic repeats an alloy in a third of its lots.
- **They count against GP-BO and SAASBO:**
  - GP-BO re-offers designs it already has, and files every repeat lot at the first lot's settings. One seed made
    pure aluminum 212 times.
  - By year five, 357 of its 371 "pending" designs are dead. This is issue 591's second flaw, now counted.
  - SAASBO's acquisition departs from the method, which changes the pick in 17-29 of 60 test pools.
  - Nine SAASBO runs crashed and left the comparison unpaired.
- **The yardsticks are off:**
  - T1 isn't the state of the art: Al-Mn-Cr-Zr scores 0.77 at tuned settings, while T1 is 0.42.
  - The "oracle" isn't the best: it climbs on 8 settings, and 14 committed runs beat it.
  - Both come from seed 0 and are used for every seed.

What survives: the lab-side numbers (throughput, utilization, schedule, spending) and the video's comparison of two
labs running the same planner. No planner-against-planner number does. Items 1-8 should be fixed before any
campaign is rerun, then each arm checked against the checklist at the end.

## Findings, ranked by effect on results

### Main twin (`claude/twin-round6`)

| # | Finding | Planners, rounds | Evidence | Fix |
|---|---|---|---|---|
| 1 | **Only the networks get a prescreened candidate list.** They choose new alloys from the HPC stream's 288 best by the funnel's screen and proxy, plus 96 at random (`opt/net6.py:230-256`). The aluminum proxy is the truth's own table (`policies.py:204-212` = `truth_al.py:44`: 15 of 15 coefficients, the same 0.75 exponent), and the copper terms are `truth_cu.py:224`'s. GP-BO and SAASBO score 192 Sobol points plus 192 local moves | BOFN, pKGFN, BOFN-SAAS in every r6 grid. The proxy is also the networks' prior in r2-r6 | Tests N4, PROXY. Count, 8,192 stream-like designs x 4 draws, truth's utility. Designs above the best reference per 384: prescreen 127, wrong coefficients (sigma 0.4) 84, screen only 64, random from the stream 30. GP-BO's Sobol pool has 16.5 per 192. Copper: 114, 118, 42 and 31 per 384, and GP-BO's pool 14 per 192. Committed medians of best aluminum: bofn3 0.822, pkgfn3 0.813, fast 0.777, gpbo 0.740. Effect on campaign outcomes unproven (needs an ablation run) | Give every model-based arm the same candidate source and screen, or none. Take proxy coefficients from a cited source, with its error |
| 2 | **The atomizer model learns each lot at the wrong settings.** The row is built from the settings the composition was first registered at (`opt/policies2.py:549`; `campaign.py:195-204` keys designs by composition and keeps the first dict). The lab ran the lot at its own `proc` (`round6b.py:539, 578, 683`). The notes blamed "a GP that can't predict yield" (18.2): this is why it can't | every network, r2-r6. Under r6g's `atomstd` the lots run at the defaults while the rows still record the registered random settings | Test N2. Count: with the policy's own node and search on 200 aluminum designs, in-cut yield at the settings it picks is 0.109 with the twin's rows vs 0.319 with correct rows; 41 % vs 91 % of lots printable. Committed `arms` conventional: 0.21 aluminum builds per lot for the networks vs 0.96 for fast. That ratio fits the bug but doesn't prove it | Build the row from the lot's own `proc` |
| 3 | **The expert runs out of moves.** One-factor steps of 0.2, 0.1 and 0.05, then the known families, then 400 random pairs that revisit tried designs, then nothing (`opt/expert6.py:170-202`) | expert: `g_arms`, `g_arms_cap`, `g_batch`, `g_dec_none`, `g_dec_slow`, `g_decide` | Tests X1 x3, B2. Count (`g_arms`): no new alloy after a median of day 583 (aluminum) and 511 (copper) in the automated lab, in 16/16 seeds; day 857 for aluminum in the conventional lab. In the automated lab its best at day 730 equals its best at day 1826 (0.759 Al, 0.712 Cu). In `g_batch`, `g_decide` 0 h and `g_dec_none` it runs dry at day 386-605, so those sensitivities partly measure when its list ran out | Never return nothing while the lab is free: widen the step, restart from the next-best alloy, or enumerate pairs |
| 4 | **The heuristic and the expert never change print settings.** Every bar prints at the registered defaults (`policies.py:159-163`), and children and moves inherit them (`opt/policies2.py:348`, `opt/expert6.py:139, 167`). The networks tune settings and GP-BO proposes them | heuristic r2-r6 (aluminum in r4-r6); expert in every `g_*` grid | Count, truth probes on 200 aluminum designs (seeds 0 and 3): 8.0 % usable (u > 0) at `AL_PROC`, 9.0 % at the best of 24 settings, 17.5-18.0 % at the best of 96. Al-Mn-Cr-Zr scores 0 at `AL_PROC` and 0.77 tuned. Copper's NAB scores 0 at `CU_PROC`, and copper's T1 is NAB at its best of 24 settings. No test: it is a fairness rule, not a code error | Give rule-based arms a settings step (a small process window per promising alloy, as a lab would), or state the restriction beside every comparison |
| 5 | **The yardsticks are off.** T1 is the best reference at only 24 settings (`oracle.py:78`, `bench2.py:253-262`). The oracle climbs on 8 settings (`oracle.py:112`). Both come from seed 0 and are used for every seed | every arm, every T1-T3 and "within x % of the oracle", r2-r6 | Tests SOTA, ORACLE x2, T1SEED x2. T1 is 0.4232 (AlSi10Mg); Al-Mn-Cr-Zr reaches 0.7723 at 39 of 400 settings. Oracle 0.8554 vs 0.8714 at 400 settings; 14 committed runs beat it. 33 of 120 `g_arms` runs get T1 credit for an alloy worse than a reference they tested themselves (the expert in 15/16 and 14/16). With each seed's best reference at 400 settings as T1, runs reaching T1 drop to 10/16 (heuristic, conventional lab), 12/16 (heuristic, automated lab), 10/16 and 7/16 (expert) and 3/16 (GP-BO); the networks keep 14-16 of 15-16. With the 400-setting oracle, T3 hits drop 14→10 (heuristic, conventional), 15→12 (heuristic, automated), 12→8 (expert, automated) and 6→2 (GP-BO). bofn3's "within 1 %" in `g_arms` conventional drops 7→1 | Per-seed targets and oracle, at each reference's tuned settings (at least the oracle's 400) |
| 6 | **Capped GP nodes stop learning for good.** Past `max_n` the subsample always has `max_n` rows, so `len(y) == self.n` returns before any refit or rebuild (`opt/gp.py:53-60`) | the networks' nodes in r2-r5 (caps 300-600) and tier 1 (`arms_pre`); round 2 BOFN-SAAS; `g_arms_cap` if run. Not GP-BO or SAASBO, which never reach their cap. Lifted from r6c on (`uncap`) | Tests N1, gpbo-F9, saas-cap. Count: in tier 1's automated lab, 82 % of aluminum builds came after the print node froze, and up to 97 % of copper deposits after the DED node froze. Round 3 main 57-62 %; round 5 automated 82 %; round 2 BOFN-SAAS froze at about 44 of 52-83 builds | Compare the raw row count (or a hash of the rows) before subsampling |
| 7 | **GP-BO and SAASBO re-make designs, and file repeat lots at the first lot's settings.** A pending key is deleted as soon as its composition has any result, and the cache then returns the same picks (`opt/policies3.py:161-165, 177-179`). Print and model use the first lot's settings (`policies.py:159-163`, `opt/policies3.py:180`); the atomizer uses the new ones. Local moves can switch off the only element (`opt/policies2.py:229-232`). `sound_parents` ranks by density alone for GP-BO (`:260`), so dense pure Al becomes a parent, and it is also the cheapest candidate by a hair | GP-BO r3, r3b, r6 (`saas`); SAASBO r6 inherits it | Tests gpbo-F1 x2, R1 x3, R2 x2, R3, sound_parents, saas-repeat x2. Count (r6 conventional GP-BO): seed 1 made pure Al 212 times and tested it 159 times (days 948-1825; every lot in days 1300-1399 and 1500-1699). Seed 14 tested one design 58 times; 222 of 2,921 tests are repeats. The arm's mean best is 0.690, against 0.721 with those two seeds at the median (a guess at the upper bound) | Clear a pending key only on that lot's own result; key designs by composition and settings; forbid zero alloying elements; rank parents by a measured property |
| 8 | **A stopped copper coupon stays "pending" forever.** Its interim readings are dropped (`opt/policies2.py:620`, `opt/net3.py:160-170`). `_cands_large` keeps returning it as "final result in flight" at its model mean (`net3.py:636, 717-719, 739-743`), which enters the copper incumbent and pKGFN's comparison value for the rest of the run (`net3.py:366, 377, 391`) | BOFN, pKGFN copper, r3-r6 | Count: in a constructed view, one stopped coupon (utility 0 given the reading that stopped it) lifts the incumbent from 0.30 to 0.797. 58-77 % of large coupons are stopped in round-6 network runs. No test yet. Size in a real run unmeasured | Skip stopped coupons in `_cands_large`; keep the interim reading as a censored row |
| 9 | **GP-BO's "pending" designs are mostly dead** (issue 591's second flaw, sized here). Nothing clears a design whose lot is never printed or whose build is skipped as unsound, and each stays in the GP as a believer row | GP-BO r3, r3b, r6; SAASBO r6 | Test known-2. Count from event logs (r6 conventional): seed 0 at day 1826 has 371 pending rows, 357 of them dead, against 216 real results; seed 1 has 262 of 263. A third of GP-BO's aluminum lots are never printed (204 of 587; 166 of 384); cause not found | Clear pending on every failure, skip and stop |
| 10 | **The engine sets a part's scatter from the composition's registered settings,** not the settings it was made at (`round6c.py:1111-1113`) | networks in every r6c/r6g grid; GP-BO's repeat lots | Test HETERO. Count: stream designs registered at random settings get scatter x1.56 (aluminum) and x1.42 (copper), against x1.06 and x1.00 at the defaults the heuristic and expert use. Measurements only; the score is unaffected. Effect on results unproven | Use the part's own `proc` |
| 11 | **SAASBO's acquisition departs from the method, and some of its runs crashed.** EI is computed on one moment-matched Gaussian rather than averaged over the draws, and the believer conditions every draw on the mixture mean (`opt/policies3.py:184-196`, `opt/saas6.py:601-637`). Nine runs died in TinySAAS's Cholesky (`saas6.py:590`). Past about 898 aluminum results SAASBO switches to the default GP, i.e. it becomes GP-BO | SAASBO r2 (EI) and r6; `saas`, `saas_max` | Tests saas-ei, saas-believer x2 (CONFIRMED): the pick changes in 17, 23 and 29 of 60 test pools. Count: 160 error records from 9 runs on `claude/issue-557-saas-rows-20261225` (conventional s4, s6; automated s7, s10, s14; `saas_max` s7, s10). Those seeds have no SAASBO row. That they crashed by the route the saas-chol tests build is unproven | Average EI over the draws; condition each draw on its own mean; a stable factorization; keep crashed seeds in the comparison as failures |
| 12 | **Copper's free open-CALPHAD node returns the truth's own β and κ.** For copper, "open" differs from "truth" only in liquidus and solidus (`thermo.py:226-238`), so `sim_open` returns the truth's `beta_900` and `kappa_700` exactly (`truth_cu.py:73-76`). Only the paid Thermo-Calc node adds noise. Aluminum's open node has a deliberate bias | every copper arm that reads simulations: funnel, networks, expert. Not GP-BO or SAASBO | Test CUOPEN. The screen still disagrees with the truth's screen on 4.4 % of designs (open) vs 1.3 % (Thermo-Calc), from the liquidus error alone. Effect unproven | Give the open node its own phase-fraction error |
| 13 | **The heuristic repeats an alloy in a third of its lots.** A step on an absent element (down) or on one at its bound (up) is clipped back to the parent, and nothing checks what was already made (`opt/policies2.py:341-359`) | heuristic r2-r3 on both metals; fast aluminum r4-r6 | Tests B1 x2, R4 x2. Count (`arms`): 34.5 % (conventional) and 36.2 % (automated) of lots; the most-tested alloy is tested a median of 66 and 355 times per run. This wastes capacity (cost per new alloy is about 1.5x) but doesn't raise the best | Redraw children already made |
| 14 | **pKGFN is mostly BOFN, and its KG is mostly noise.** When every KG is flat it values candidates by BOFN's own rule, EI per cost to completion (`opt/net3.py:392-399`). Otherwise KG draws fresh random numbers on each call (the docstring's "F = 8, S = 32, common random numbers" is false; the code has F = 6, S = 24). KG is computed only for the top 4 per stage (`net3.py:451-460`). Each candidate is valued alone, and the fantasies leave out observation noise | pKGFN r3-r6 | Tests N3 x2. Count: the fallback runs in 36-69 % of aluminum and 44-81 % of copper recomputes in round 6 (bounds; the counters can't say which). Synthetic network: the spread of one candidate's KG is 4-14 times its value, and it is ≤ 0, so dropped, in 30-47 % of calls | Fixed base samples per decision; KG for every candidate; report the fallback share |
| 15 | **GP-BO's copper inputs are the nominal settings, not the tested deposit's.** The large deposit is made at the best small block's settings, but the GP is given the design's own (`opt/policies2.py:167, 180-182`; `opt/policies3.py:180`) | GP-BO copper r2-r6; SAASBO | Tests gpbo-F7, G1. Count: 79 % of copper results are filed at the nominal settings, a median 0.29 away in the unit cube | Record the tested deposit's settings |
| 16 | **Rounds 1-3 baselines were held back by their own code.** Random tests every part, sound or not (`policies.py:181`, `full_chain=True`). The r1-r2 funnel remakes its 24 designs (`policies.py:242-243`). The r3 aluminum funnel makes designs its own screen rejected (`policies.py:219` fallback). The r1-r3 aluminum funnel prints at the settings drawn with each composition | random, funnel, r1-r3 | Tests RND1, B3, B5, B6. Count: round 2 random tested 44 of 44 builds (median), Sobol 9.5 of 40.5, the funnel 14.5 of 37. The round 2 funnel made 23 aluminum designs in 173-347 lots. 63 % of r3b aluminum funnel designs fail its own screen. 2.3 % of designs are usable at random settings vs about 10 % at `AL_PROC` | One downstream routine for every arm; track made designs; screen more instead of falling back |
| 17 | **`arms` and `decade` ran before the `keepsim`/`atomstd` fixes** (in the notes, 18.2) | networks vs fast | Count: the networks printed 21-23 % of their aluminum lots vs 96 % for fast, and demonstrated 74 and 90 alloys vs 489. With the fixes, in `g_arms`, they printed 65 % and 57 % | Use r6g rows only |
| 18 | **Network EI uses 24 fresh random draws,** with no fixed base samples (`opt/gp.py:158-163`) | every network, r2-r6 | Test N5. Two valuations of the same 384 candidates share 1 of their top 8; the chosen set loses about 2 % of the reference EI | QMC with fixed base samples |

**Minor:**
- **Funnel simulations:** the r1-r2 funnel asks for some simulations twice, 279 for 256 designs (about $30; B6).
- **Proxy coefficients:** the committed sigma-0.4 ablations show no consistent effect (B7).
- **Copper sampler:** it clamps rather than redraws, which makes lumps (Si = 0.1 in 14 % of samples; B8).
- **Liquidus cap:** the 1250 °C cap exists only in the funnel's screen, so GP-BO spends 9.7 % of its copper lots on
  designs that can never score (B12).
- **Mineral gate:** 0.174 vs the engine's 0.174303, a window of 0.065 % of designs (B13).
- **Copper reference rate:** the planners score the 30-day reading against 9.0 µm/yr, while the reference alloy's own
  30-day rate is 10.05; rank correlation 0.98 between the two (B14). The objective itself agrees with the score
  less well among good alloys (0.69 on 36 designs with utility above 0). Issue 593 ranks this higher, and I
  agree (see the comparison).
- **Target dates:** human-decided target hits are dated 1.7-3.9 days early, though no within-lab comparison mixes
  human and automatic arms (HITTIME).
- **GP-BO details:**
  - The batch incumbent leaves out believed values (gpbo-F5).
  - The chain-cost constant only damps cost (F6).
  - Space filling draws from a new Sobol seed each call (F8).
  - Fit errors are swallowed and warnings are silenced globally (F10; `opt/gp.py:21, 108-111`).
- **SAASBO details:**
  - The thinking-time charge leaves out pending rows: the measured time was 3.75x and 11.9x the charge (saas-think).
  - BOFN-SAAS nodes get inputs outside the unit cube, with the warning silenced (saas-bofn-inputs).
- **The clamp:** analytic EI is clamped at 1e-12, so when every EI underflows the cheapest candidate wins. Reproduced
  with a crafted pool; whether it ever decided a pick in a reported run is unproven (issue 591's first flaw).
- **Network GP setup:** inputs aren't normalized while the lengthscale prior assumes the unit cube, noise is learned
  where BOFN fixes it at 1e-4, and every new design is valued at one global best print setting.
- **Impurity-level changes:** 2 of 32 heuristic runs get T1 credit for AlSi10Mg with +0.07 Ti or +0.11 Fe, which is
  inside AlSi10Mg's own impurity limits.

### `parts6` twin (PRs 580 and 589; same planner code in both)

| # | Finding | Planners | Evidence | Fix |
|---|---|---|---|---|
| P1 | **BOFN and pKGFN read the truth's CALPHAD for free.** `run.truth.calphad(U)` is called for every candidate with only N(0, 0.01) noise (`policies.py:81-85`, PR 589 `:99-103`). It is priced in `network.py:306-307` but never booked | BOFN, pKGFN | Test CALPHAD. 26k-73k free evaluations per campaign by day 420: $52k-146k unbooked against $206k-308k actually spent. Informative on P1, P3, P6, E1, E2, N1. Effect on gate days unmeasured | Book and charge it, through a model with its own error |
| P2 | **Node hyperparameters fit on 2 rows are held to row 17** (`gp.py:86`; `NetModel.update` never forces a refit, while the standard GP does) | BOFN, pKGFN | Test FIRST-FIT. Property models run on 2-row fits until day 273-325. Refitting early cuts all-zero pools on P6 from 29 % to 2 % and moves the D2 median from 266 to 237 days | Refit at every new row while the data are small |
| P3 | **BOFN's score has no powder-feasibility term** (pKGFN's has) | BOFN | Test BOFN-POWDER. 44 % (580) and 39 % (589) of BOFN lots end without bars, vs 7 % and 12 % for the standard GP; 15.0 vs 4.7 atomizer runs per bars set | Add the same feasibility term |
| P4 | **Past 160 rows the node GPs keep the old rows with the largest targets** (`gp.py:42`) | BOFN, pKGFN | Test KEEP-BEST. On P6 all 123 dropped rows were passes, and the dropped rows are over-predicted by +0.036. With an unbiased subset the D3 median moves from 308 to 276 days (6 seeds, guess-level) | Subsample at random, or by time |
| P5 | **EI from 12 Monte Carlo draws** (`policies.py:286, 323`) | BOFN, pKGFN | Count: on P3 at day 280, 12 draws give a positive score to 2 of 351 candidates and 2,000 draws to 175; the 5 best under 2,000 all score 0 with 12. The BOFN reference uses 128 QMC draws. No test | QMC with fixed base samples |
| P6 | **No model-free arm** (the BOFN reference always runs random) | all | Test NO-BASELINE. A uniform-random planner matches the BO arms at D2/D3 on P2 and P5 (500 days, 12 seeds) | Add a random arm |

`parts6` minor items:
- The incumbent uses mean minus 1 sd while the planners optimize the mean (OBJECTIVE, small).
- P2 and P4 are identical through D2 in 24/24 seeds but are pooled as independent parts.
- Failed lots are imputed at -1.0, while real margins reach -6.83.
- The arms don't start alike: the standard GP leaves 2 of 8 slots idle until 3 results are back, and XI = 0.02 goes
  to pKGFN only.
- These constants have no source: density weight 0.5, feed at $70/kg for every alloy, a powder rule of 100 % where
  the engine uses 60 %, WIP 8 and 3, MAX_RUNS 12.
- Refuted: ZERO-EI, since BoTorch also picks at random when the acquisition is flat.

## Checked and found correct

- **What a planner sees:**
  - Results reach the view only when due; the round-6 loop releases each result at its own time.
  - The view carries no truth object and no noise-free score.
  - `Campaign.estimate` reads fees and feedstock prices only.
- **Leaks:**
  - No planner module reads `.truth`, `_lot_truth`, `_part_truth` or `oracle`.
  - The one exception is the expert's binding to the open-CALPHAD model, which is the open database, as intended.
- **Pairing across arms:**
  - Within a seed, every arm shares the truth, the HPC stream, the literature-search gate, the market, breakdowns
    and drift.
  - Part noise is drawn in sequence, so it isn't paired.
- **Shared rules and resources:**
  - The failure-redo routine is the engine's and the same for every arm.
  - Money is unlimited for every arm.
  - Consumable waits total at most 39.5 days per 16 runs.
  - Every arm has the same action menu.
  - GP thinking time is charged only to GP arms: a median of 1-10 h per five-year run, at most 14.4 h.
- **Networks:**
  - Each node is sampled at its parents' sampled outputs.
  - Normal-form EI agrees with Monte Carlo EI (Spearman 0.96-0.996; the picks lose 0.2-0.3 %).
  - Print rows use the measured settings.
  - The aluminum planner utility equals the engine's score away from the mineral gate.
  - Grid names map to the intended classes, and rebuilds keep the fitted hyperparameters.
- **GP-BO:**
  - The model is BoTorch's `SingleTaskGP` with its defaults, with inputs in the unit cube.
  - EI equals BoTorch's analytic EI, with the best observation as incumbent (the textbook choice).
  - The round-6 `gpbo` arm is `GPBO3`.
- **SAASBO:**
  - The model is BoTorch's `SaasFullyBayesianSingleTaskGP`.
  - NUTS runs at BoTorch's defaults (512/256/16, tree depth 6), with a fresh chain at every new result in round 6.
  - The stand-in reproduces BoTorch's mixture moments, and its inputs are in the unit cube.
- **Spaces:**
  - Samples are feasible and inside `k_range`, and encode/decode round-trips.
  - Sobol settings are a real Sobol set, and the defaults lie inside the process box.
  - The common seeds are feasible as given.
- **`parts6`:**
  - The GP gradient, posterior and closed-form EI are right.
  - Every arm shares one world, and `greedy_batch` works.
  - The committed rows reproduce, and no planner reads a test not yet run.
  - The headline G4 counts are 139/133/134/86.

## Not reached

- **No campaign or ablation was run**, as the brief required, so every effect on campaign outcomes is an estimate
  from counts and probes. The most important unmeasured effects:
  - the prescreen separated from the method (GP-BO on the prescreened stream, or the networks on GP-BO's pool);
  - the stopped-coupon effect in a real run;
  - row 2 on copper;
  - the fixed-settings handicap on a full run.
- **GP-BO:**
  - Whether the EI clamp decided seed 1's picks; that needs a traced rerun near day 948.
  - Seed 14's stuck design: there is no event log.
  - Why a third of GP-BO's aluminum lots are never printed.
  - How often an HPC-stream design claims a composition first, which files a later GP-BO lot at the stream's random
    settings (`round6.py:950-954`).
- **Missing rows:** no committed SAASBO or BOFN-SAAS grid rows exist (pilots only), so their fairness wasn't checked
  on outcomes. Claims resting on rows outside this checkout ("Al-2Li tested 1,747 times") are not used.
- **Not checked:**
  - round 1's Thermo-Calc arm;
  - round 4;
  - batch diversity within a network decision;
  - the exact share of flat-KG recomputes.
- **`parts6`:**
  - the effect on G4;
  - the conventional arm's rules;
  - `PKGFN_TG`, `_go_on_x` and creep imputation (PR 589);
  - `partial_kgfn` compared beyond the form of its acquisition.
  The committed grid ran on an AVX-512 machine, and these GP results differ without it.

## Which published numbers can still be trusted

**Usable:**
- **Lab-side numbers that don't depend on which planner ran:** atomizer and printer utilization, outside bookings,
  the facility timeline, spending rates, and the copper DED-session limit (notes 18.1).
- **Comparisons of two labs running the same planner,** such as the video's `fast` against `fast`. Read "days to
  T3" as "days to 0.747 on seed 0's scale". The heuristic's repeats and fixed settings hit both labs alike (34.5 %
  and 36.2 % repeats), and copper's oracle barely moves (0.7572 vs 0.7577).

**Not usable until the fixes:**
- **Every comparison between planners:** networks against the heuristic, the expert, GP-BO or SAASBO; pKGFN against
  BOFN; SAASBO against GP-BO.
- **"To T3, BOFN tested a median 8 new alloys and pKGFN 12.5 (heuristic 31-39, GP-BO 82)":** rows 1, 2, 4, 5, 7 and
  9.
- **Tier 1's AI rows (`arms_pre`),** the only automated-lab AI rows behind the lead comparison (T3 in 16/16, within
  5 % in 11/16): frozen models (row 6), wrong atomize rows (row 2), the inflated copper incumbent (row 8).
- **Every "within x % of the oracle's best" and every "days to T1"** (row 5).
- **"The heuristic stalls at about 0.78 in either lab, so throughput isn't what binds":** this describes this
  heuristic (rows 4 and 13), not labs.
- **The expert's numbers:** the pilots in 18.5, `g_arms` and the `g_*` sensitivities (rows 3 and 4).
- **Rounds 1-3 comparisons against random,** such as round 2's "cost-aware model 0.63 ± 0.03, random recipes
  0.15 ± 0.06", **and the funnel rows** (row 16).
- **Every `parts6` comparison between BOFN, pKGFN and the standard GP** (P1-P4).

## Checklist for every new planner before its results are reported

Each item is a test in `twin/tests/`, not a sentence in a note. A planner that fails one is not reported.

1. **Inputs are what was made.** Every model row uses the settings that part was actually made at: the lot's
   `proc`, the build's `params`, the tested deposit's block. Never the design's first-registered settings.
   *Test:* two lots of one alloy at different settings give two different rows.
2. **Failures end pending work.** Every admitted design ends as a result or a failure: a failed lot, a lot too small
   to print, an unsound build, a stopped coupon, a dropped design. A censored result enters as censored. *Test:* each
   failure kind clears the pending set, and one committed run has 0 dead pending designs.
3. **No accidental repeats.** The planner never proposes an alloy that is pending or tested, unless replication is
   intended and counted. *Test:* the share of lots that repeat an alloy, and the most lots of one alloy, per arm
   from the event log.
4. **Every result reaches the model.** No cap that freezes it, no stale cache, no swallowed fit error, no
   hyperparameters held from a 2-row fit. *Test:* rows fed past any cap change the prediction.
5. **The acquisition is optimized and checked.** Optimize over the whole space, or over a pool shown to reach the
   optimizer's value. Monte Carlo acquisitions use fixed base samples within a decision, so the same candidate scores
   the same twice. Use log EI, or a floor that can't decide the pick. State the incumbent, and include the batch's
   believed values. *Test:* repeat a valuation; compare to BoTorch's.
6. **No leaks.** No reads of `truth_*`, thermo "truth" or `oracle`. Proxy coefficients come from a cited source and
   are not the truth's. Every simulator node has its own error. *Test:* grep, plus checks that the proxy and the
   open node differ from the truth.
7. **Fair against the other arms.** The same starting designs, candidate stream and prescreen (or none); the same
   freedom over process settings; the same budget, stock and decision-time law; common random numbers across arms.
   A crashed seed counts as a failure, not a dropped row. *Test:* a per-arm table of these, generated from the code,
   in every report.
8. **The search space is traced.** Every bound has a source and is enforced in `check` for every arm (k range,
   liquidus cap). The sampler's bias from repair or clamping is measured.
9. **It keeps working to the horizon.** It proposes something whenever capacity is free, for the whole run. *Test:*
   the share of free-capacity decisions with nothing proposed, by year.
10. **Scoring is per seed and at tuned settings.** T1-T3 and the oracle come from each seed's own truth, at each
    reference's best settings. *Test:* no committed run beats the oracle, and no T1 credit goes to an alloy worse
    than a reference the run tested.
11. **Method check.** A list of the planner's departures from the paper and reference code it is named after, each
    with a one-seed ablation showing whether it changes the result.

## Comparison with issue 593

Issue 593's audit ran on Opus, finished in 38 minutes, and has its tests in PR 595, with its report at
`out/audit593/REPORT.md` on `claude/issue-593-20261225-0638`. I read it only after this report was pushed at
`07ca2e8`.

**Found by both.** The facts agree:
- capped GP nodes freeze (593's row 3; row 6 here);
- the atomizer rows use the wrong settings (593's 4; 2 here);
- pKGFN falls back to BOFN's rule (593's 6; 14 here);
- stopped coupons are censored (593's 11; 8 here);
- SAASBO's EI is moment-matched (593's 15; 11 here);
- GP-BO's pending designs go dead (593's 2; 9 here; issue 591's second flaw);
- copper GP-BO's inputs are the nominal settings (GP-2; 15 here);
- in round 1-3, random tests every part (BASE-6; 16 here);
- the heuristic never moves its print settings (BASE-5; 4 here);
- the proxy holds the truth's coefficients, with little effect on its own (BASE-2; minor B7 here);
- the EI clamp, the swallowed fit errors, and the unscaled network inputs.

In `parts6`, both found BOFN's lost powder lots, the CALPHAD input without model error, EI from 12 draws, the GPs
keeping the highest old values, the unequal starts and `XI`, and the incumbent on another scale.

**Only issue 593 found:**
- No random-search arm in rounds 5 and 6 (0 of 1,916 configured runs). I found the same gap only in `parts6`.
- The copper planner paired with each aluminum planner differs between arms that share stations, so copper
  atomizer hours differ (BOFN 7,300-8,700 against 4,650-5,500 for the heuristic arm's copper; ENG-4).
- `view["estimate"].__self__` reaches the truth, though no planner uses it (ENG-5). In `parts6`, `run.bars` holds
  `true_margin`, unread.
- Pending work isn't modeled in the networks' acquisition (unproven there).
- Random, Sobol and the funnel's stream picks use random atomizer settings. I found only the print-settings side, for
  the r1-r3 funnel.
- The `g_arms_cap` comment describes a sliding window that the code doesn't implement.
- It checked that the engine's own pending list is exact; this audit didn't check that.

**Only this audit found:**
- The networks' prescreened candidate list against GP-BO's Sobol pool (row 1). Issue 593 judged the stream ranking
  "by design" and the proxy harmless; both audits agree on that for the funnel. It didn't compare candidate sources
  across arms.
- The expert runs out of moves (row 3).
- The expert also never changes print settings, and the size of that handicap (row 4).
- T1 and the oracle use too few settings and come from seed 0 (row 5). Issue 593 listed the targets as not covered.
- GP-BO's repeat loop and first-registered settings (row 7): pure aluminum 212 times in one seed.
- Stopped coupons stay "in flight" and inflate the copper incumbent (row 8, second half).
- The engine takes the scatter multiplier from the registered settings (row 10).
- On SAASBO (row 11):
  - the believer conditions every draw on the mixture mean;
  - nine runs crashed;
  - after about 898 results it switches to GP-BO.
- Copper's open node returns the truth's β and κ (row 12).
- The heuristic repeats an alloy in a third of its lots (row 13).
- The r1-r3 funnel's defects (row 16).
- In `parts6`: hyperparameters are held from a 2-row fit (P2), and the CALPHAD calls are never booked (P1).

**Where the two disagree:**
1. **Copper's open-CALPHAD node.** Issue 593 lists "`sim_open` is the biased open-database model" as checked and
   correct. That is true for aluminum. For copper, the open node returns the truth's own `beta_900` and `kappa_700`
   (`thermo.py:226-238`, `truth_cu.py:73-76`; test CUOPEN). I am confident in this one.
2. **Copper's objective.** Issue 593 ranks it 7th: a noise-free Spearman of 0.72-0.78 against the reported score,
   with different picks 29 % of the time. I filed it as minor, from 0.94 over all feasible designs and 0.98 between
   the two reference constants. But on the 36 designs with utility above 0, my reader measured 0.69, which agrees
   with issue 593. Issue 593's reading is the better one: among the alloys that matter, the planners rank copper
   differently from the score. I would move it up to about 9th.
3. **The sign of pKGFN's KG noise.** Issue 593 finds that fresh draws bias KG up (+0.008 for a fantasy that carries no
   information). Here the mean is 0.000 against a reference of 0.003, and KG is ≤ 0 in 30-47 % of calls, which are
   then dropped. Both say the estimate is mostly noise. The sign is unresolved and may depend on the comparison
   value.
4. **How often pKGFN falls back on copper.** Issue 593 says rarely (3 of 48 at one checkpoint). Here it is 44-81 %, as
   bounds from the counters over every round-6 row. The counters can't separate the two cases, and issue 593's figure
   is a single checkpoint. Unresolved.
5. **Whether the cap reaches GP-BO and SAASBO.** Issue 593 lists them at their 600-row cap. In every committed run
   where the cap applies, they stay below it (at most 187 rows, in rounds 2-3; round 6 runs are uncapped), so the
   freeze reaches only the networks. The code is the same; the reach differs.
6. **How much the fixed print settings matter.** Issue 593 lists the heuristic's under "lower". Here they are 4th,
   from truth probes: 8 % against 18 % of designs usable, and the Al-Mn-Cr-Zr reference at 0 against 0.77.
7. **What can still be used.** Both say no claim that one planner beats another stands, and that lab comparisons
   running the same rule-based planner mostly do. For lab comparisons run with a model-based planner, issue 593
   allows "direction perhaps, size no". I wouldn't use them at all.

**Not contradictions.** Issue 593 checked that TinySAAS matches `SaasNode`, and so did this audit on ordinary
lengthscales; the nine crashes happened elsewhere. Issue 593 checked that `HETERO["fast"]` is keyed by instrument,
which is correct; row 10 is about a different line.
