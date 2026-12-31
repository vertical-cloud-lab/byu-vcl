# Decision 10, first half: the funnel's strength proxy fitted to the start data (simulated)

PR 606, stage 0, 2026-12-31. Sterling: "Stage 0 was approved with a proxy not taken from the truth, and 0.96 rank
correlation with the truth's coefficients doesn't meet that. Fit the proxy of `tiered` and `pkgfn3_ga` to the start
data every method gets." Everything here is simulated.

## What changed

| Arm | Before (stage 0 as of `ac32eba`) | Now |
|---|---|---|
| `tiered` | ranks the screened designs by the truth's strength coefficients times lognormal factors (sigma 0.4, median 1; `policies.mis_proxy`) | makes the old start's eight designs first, then ranks by a proxy fitted to the lab's strength readings of those eight (`twin/opt/proxy_s0.py`); with no fit, a random order among the designs its screen passes |
| `pkgfn3_ga` | the same proxy in its prior (before the network can run) and its pool's prescreen; seeds: the three reference alloys | the fitted proxy in both (0 for every design until there is a fit: the screen and the prior's random factor alone); seeds: the old start's eight designs |
| `tiered_knowstruth`, `pkgfn3_ga_knowstruth` | (new names) | the version before this change, kept only as the labeled upper bound "knows the truth on average" |
| `tiered_truthproxy`, `pkgfn3_ga_truthproxy` | the engine's own funnel and network: the truth's exact coefficients | unchanged, for old rows |

Nothing else moves: `policies.Tiered.proxy` gains a branch taken only when a planner holds a fitted proxy
(`proxy_fit`, None for every other arm), and `arms_s0` builds `tiered` and `pkgfn3_ga` differently. The screened
designs are the old funnel's, draw for draw (the shortlist's random order has a stream of its own, `92000 + seed`).

## The start data

The twin gives no planner measured data at day 0: every arm pays for its own experiments. What the model-based arms
share is their start, `gpbo7`'s old start (`policies3.GPBO3`): the three reference alloys of `policies2.REF_ALLOYS` at
the default settings, then five Sobol designs (`space.sample(5, seed=2000 + seed, kind="sobol")`). `gpbo7`, its
ablations, `saasbo7`, `bofn7` and `bofn7_noreuse` all make these eight first. `proxy_s0.start_designs` is that list:
`test_proxy_s0.py` checks that it is the eight designs the pilot's `gpbo7` made first, in both labs and seeds 0-7.
`tiered` and `pkgfn3_ga` now make the same eight first, paid like any experiment, and their proxy learns from the lab's
strength readings of those eight and of nothing else:

- aluminum: the measured yield strength of every tensile test of their builds;
- copper: the measured yield strength of every tensile test of their large deposits.

## The model, fixed before any fit was looked at

- **Form.** Yield strength linear in each alloying element's amount, `ys = b0 + sum_e k_e w_e` (MPa per wt%), the
  additive form in which strengthening by alloying additions is commonly tabulated per wt% for dilute aluminum and
  copper alloys (e.g. Hatch, ed., *Aluminum: Properties and Physical Metallurgy*, ASM, 1984). It is not the
  simulator's form (aluminum's `w ** 0.75` and `sqrt` precipitation terms) and holds none of its coefficients: every
  `k_e` comes from the readings.
- **Regularization.** Ridge regression (scikit-learn's `RidgeCV`) on each element's amount scaled by its upper limit
  in the search space (the planners' own unit scaling), so one penalty treats every element alike. The penalty is
  chosen from a fixed grid (10^-3 to 10^3, 13 values) by leave-one-design-out error on the start data themselves.
- **Rows.** One a design: the mean of its readings. An element no start design holds gets no coefficient.
- **When it ranks.** From three start designs with a reading (`N_FIT = 3`, the point at which the model-based arms
  first rank designs, `bo7._BO7.N_MIN_TESTS`); refitted at each new reading of a start design.
- **Penalties.** The proxy is the fitted strength less the funnel's own penalties, unchanged from the old proxy and
  not part of the truth's strength formula: aluminum's mineral burden (`3000 x cmdri_log`, USGS data every planner
  has), copper's `3 x Ni` and `200 x beta_900` (the open node's beta).

No truth value was used to choose the form, the grid, `N_FIT` or anything else, and nothing was changed after the
scores below were seen.

## What the start data support: plainly, very little

From the pilot's `gpbo7` traces, which made the same eight designs ([`startfit_s0.md`](startfit_s0.md),
[`startfit_s0.json`](startfit_s0.json), [`startfit_s0.py`](startfit_s0.py)):

- **Aluminum.** At most 3 of the 8 start designs ever had a strength reading: most fail at the atomizer or the
  build. A fit exists in 5 of 16 lab-seeds (conventional seeds 3, 4 and 5; automated seeds 4 and 5), from day 61-82,
  each from 3 designs. In the other 11 there is no proxy all year, and the funnel makes the designs its screen passes
  in a random order.
- **Where there is a fit, it is not useful.**
  - In 4 of the 5 (seeds 4 and 5), leave-one-out picks the largest penalty and the fit is flat: its slopes are
    under 0.1 MPa per wt%, so the proxy ranks by the mineral-burden penalty alone.
  - In conventional seed 3 the fit has slopes, extrapolated from three designs (tin at 238 MPa per wt%).
  - Its rank correlation with the true utility is 0.22-0.58, and with the truth's coefficients it is -0.27 to -0.10.
  - Among the designs the pilot's screen passes, its top 24 have a mean true utility of 0, 0, 0 and 0.033, against
    0.021 for a random 24.
- **Copper.** The saved traces keep only whether a large deposit had its tensile test, not the reading, so no fit can
  be shown from them. Three or more start designs had a test in 9 of 16 lab-seeds, the first on day 199-349
  (conventional: 2 of 8 seeds; automated: 7 of 8). Copper's fits will be in the stage-0 runs' logs: each refit prints
  a `proxy_s0` line with its coefficients.
- **A funnel run's own schedule differs from `gpbo7`'s**, so these days are estimates; the readings of a design are
  the lab's either way.

**So the start data can't support a useful strength ranking, in either alloy.** The funnel is now, for most of the
year, its screen followed by a random order. That is the honest version of the method: it has no other strength
information without reading the truth, and nothing was added to make up for it.

**The proxy was never worth much anyway.** Over the same samples (conventional seeds 0-7), the top 24 passing designs
by the truth's own coefficients have a mean true utility of 0.038. By the version before this change it is 0.028, and
a random 24 give 0.021. The best design in each sample is about 0.75. Its rank correlation with the true utility is
0.08-0.48 for the truth's coefficients and 0.12-0.48 for the version before this change. The true utility turns on
density, cracking and the process window more than on strength. The funnel's results rest mostly on its screen.

## The upper bound

`tiered_knowstruth` and `pkgfn3_ga_knowstruth` are the versions before this change: the truth's coefficients times
the seed's lognormal factors (median Spearman 0.96 with the truth's coefficients over 256 random designs,
[`../review/proxy_corr_s0.txt`](../review/proxy_corr_s0.txt); 0.85-0.99 over seeds 0-7 above). They are labeled
"knows the truth on average" and are no planner's information. They are not scheduled in any stage-0 group, and
the plan lists them as an optional upper bound only.

## Does the MS&T level's tiered method have the same problem? No

`calphad_shortlist` in `msnt/src/bofn-prelim/policies.py` ranks by the CALPHAD node's outputs, strength phase `s` and
freezing range `f`, from calls it pays for (`lab.calphad(c)`, the problem's own node, $10 each and logged in the
shared data). It also uses the known mineral burden `LAMBDA x B(c)`. It holds no coefficient of the hidden functions,
and every method can query the same node. BOFN models it as its network's first stage, and the 32 initial CALPHAD
calls are in every method's shared start.

That node's `s` is exact by the problem's construction: it is the true input to the tensile node, and `kappa` biases
only the crack node. So the screen's strength ranking there is as good as the node, for every method alike. That is
the MS&T problem's design, the one in the talk, not a planner-private copy of the truth.

## The test that would have caught it

[`twin/tests/test_proxy_s0.py`](../../../../../../twin/tests/test_proxy_s0.py), `follows_data`, works like this:

1. Plant strength readings of the start designs that follow a made-up law with random signs, and hand them to the
   planner as a campaign would (`propose` passes the view to `proxy_fit.update`).
2. The planner's proxy must then rank those designs as the law does: Spearman at least 0.8.
3. Plant the reversed law, and the proxy must rank them in reverse.

A proxy built from the truth's coefficients ranks the designs the truth's way whatever the readings say, so it fails
one of the two, with or without noise. Over seeds 0-7:

- the fitted arms score 0.88-1.00 on both laws;
- `*_knowstruth` and `*_truthproxy` score `r` on one law and `-r` on the other, so never both: the lower of the two is at most 0;
- the test runs on seeds 0, 3 and 6 for both alloys.

`test_no_truth.py`'s check 3 (coefficients within 1 %) caught only the exact copy; its docstring now says so.
Further checks:

- the fitted proxy is unchanged to the bit when the truth's strength tables change;
- there is no proxy before three readings;
- readings of designs outside the start are ignored;
- the start designs are `gpbo7`'s.

There are 23 tests, all passing. `test_arms_s0.py`'s proxy tests were updated for the new names (24 pass).

## Smoke runs

See section 3 of the tracking comment and [`logs/`](logs/) (filled in when they finish).
