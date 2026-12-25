# Round 8 of issue 591, item 6: porosity's refit growth, and copper's reference

Everything here is simulated, in the digital twin.

**In short**

- **Refitting porosity at 5 % instead of 10 % helps a little, and only while the model is small.** Over gpbo7's 238
  decisions with at least 20 porosity rows, the leave-one-out (LOO) z sd is 0.99 at 5 % and 1.04 at 10 %. The LOO
  mean log predictive density (LPD) is −1.30 against −1.34, and the LPD on the next 30 days' rows is −2.14 against
  −2.25. The whole gain comes before the model reaches about 250 rows (in this run, day 150 to about day 300). After
  that the two differ by less than 0.02 in either LPD.
- **It costs 25 more refits in the year:** 57 against 32. That is 91 against 53 CPU s measured, or 90 against 45 s on
  the twin's own fit-time law (`think6`).
- **Neither growth fixes the real miscalibration.** On the rows the next 30 days bring, which are the planner's own
  new picks, the z sd is 1.44–1.46 and only 82–83 % fall inside the 95 % interval, at either growth. A model refitted
  on the day is no better. Leave-one-family-out parity is calibrated at every growth (z sd 0.86–1.03 from day 240).
- **Crack density** gains nothing from 5 % (LPD within 0.015). Keep it at 10 %.
- **Copper's 6.65 µm/yr** is the twin's own assumed truth for wrought C71500, not a published number. No published
  value for wrought C71500 has an uncertainty and conditions that match what the twin's reference means (part B). So
  no constant was added. Making the planner measure a reference coupon needs a new engine action (described in part
  B); I did not build it.

**My call: 5 % may replace 10 % for porosity, but it will not change much.** It is cheap, better on average while the
model is small, and no different after.
It is now a default-off switch, `bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}`, with a test in
`twin/tests/test_round8.py`.

Round 7's reason for 5 % was a forward LPD of −7.3 against −4.8 at the kept points, on old `gpbo`'s rows, weekly. A gap
like that shows here only while the model is small. On day 177, with 10 rows to come, the forward LPD was −13.3 at
10 % against −9.6 for a refit on the day. From about 250 rows on, the held model's forward LPD is within 0.07 of a
refit's. The forward overconfidence is a model problem, not a refit-schedule problem.

## A. Calibration at 10 % and 5 % refit growth

### How it was measured

[`calib8.py`](calib8.py) replays round 7's paired run, gpbo7 in the automated lab, seed 0
(`round7/paired/runs/vertical_gpbo7_s0.trace.json.xz`):

- **The rows.** The porosity and crack rows come from `round8/search/frozen.py` (`frozen_point`), in the order they
  came back.
- **The replay.** The rows are fed to `bo7.Fit` at the run's own 254 decision days (its decision log), with the
  planner's seeds. Each growth is one replay.
- **It matches the run.** The rows equal the run's own at 253 of 254 decisions (one is one row short). The 10 %
  replay refitted, conditioned or held at exactly the decisions the run did (254 of 254). At the report days its
  noise matches the logged one to within 0.2 % and its lengthscales to within 3 %.

**Leave-one-out.** Each row is predicted from all the others with the model's own hyperparameters and standardisation:
the closed form (Rasmussen and Williams 2006, eq. 5.12), so a held model is scored as the planner holds it. The sd
includes the noise. `c68` and `c95` are the shares of rows with |z| < 1 and |z| < 1.96.

**Leave-one-family-out.** A family is an alloy's element set, with aluminum the balance: 171 families in the run's 480
rows, 101 of them single rows. Each family is held out together, using the block form of the same closed form.

**Checks.** Both closed forms match brute force, a new GP per fold with the same hyperparameters, to within 7e-9
([`check_loo.json`](check_loo.json): 31 and 145 rows). They also match the conditioned model's own posterior to
within 1e-15.

**Refit on the day.** A refit on each report day's rows shows what refitting at every decision would hold. The "next
30 days" columns score each day's model on the rows that come back in the 30 days after it: the planner's own new
designs, which the model has not seen.

![LOO and next-30-days z sd per decision, 10 % and 5 %; leave-one-family-out parity at day 365](calib8_por.png)

### Porosity (log(1 − density))

Leave-one-out, at report days: the run's first decision (day 150.7), then the last decision at or before 180, 214,
240, 270, 300, 330 and 365. Each cell is z mean / sd, then c68 / c95, then LPD:

| Day | Rows | Rows since refit (10 % / 5 %) | 10 % | 5 % | Refit on the day |
|---|---|---|---|---|---|
| 150.7 | 12 | 0 / 0 | −0.00 / 0.96; 0.75 / 0.92; −1.20 | the same | the same |
| 177.5 | 17 | 1 / 0 | +0.08 / 1.30; 0.71 / 0.88; −1.25 | +0.09 / 0.75; 0.82 / 1.00; −0.87 | as 5 % |
| 213.1 | 31 | 0 / 1 | −0.00 / 0.90; 0.71 / 0.94; −1.26 | +0.01 / 1.41; 0.77 / 0.87; −1.73 | as 10 % |
| 239.8 | 82 | 0 / 3 | +0.01 / 0.90; 0.77 / 0.95; −1.33 | +0.01 / 0.89; 0.77 / 0.95; −1.33 | as 10 % |
| 269.5 | 144 | 0 / 0 | +0.01 / 1.01; 0.73 / 0.94; −1.28 | the same | the same |
| 299.8 | 224 | 10 / 6 | +0.01 / 1.03; 0.75 / 0.94; −1.33 | +0.01 / 1.02; 0.74 / 0.94; −1.32 | +0.01 / 1.02; 0.77 / 0.93; −1.32 |
| 329.8 | 336 | 12 / 15 | +0.01 / 1.00; 0.74 / 0.93; −1.33 | +0.01 / 1.00; 0.74 / 0.93; −1.33 | +0.01 / 1.01; 0.74 / 0.93; −1.33 |
| 364.9 | 479 | 42 / 13 | +0.00 / 1.02; 0.74 / 0.92; −1.37 | +0.00 / 1.01; 0.75 / 0.93; −1.37 | +0.00 / 1.01; 0.75 / 0.93; −1.36 |

Leave-one-family-out parity (RMSE in log units; R²; z mean / sd), and the next 30 days' rows (z mean / sd):

| Day | Families | 10 % | 5 % | Refit on the day | Next 30 days: rows | 10 % | 5 % | Refit |
|---|---|---|---|---|---|---|---|---|
| 150.7 | 12 | 0.990; 0.22; −0.00 / 0.96 | the same | the same | 6 | +0.89 / 1.01 | the same | the same |
| 177.5 | 16 | 0.767; 0.55; +0.02 / 1.35 | 0.639; 0.68; +0.11 / 0.76 | as 5 % | 10 | +3.39 / 3.82 | +3.00 / 3.05 | +3.00 / 3.05 |
| 213.1 | 22 | 1.071; 0.41; −0.08 / 0.89 | 0.939; 0.55; −0.00 / 1.10 | as 10 % | 58 | +1.08 / 2.22 | −0.13 / 2.95 | +1.08 / 2.22 |
| 239.8 | 36 | 0.991; 0.59; +0.03 / 0.88 | 0.987; 0.59; +0.03 / 0.86 | as 10 % | 63 | +0.57 / 1.11 | +0.48 / 1.02 | +0.57 / 1.11 |
| 269.5 | 55 | 0.926; 0.61; −0.00 / 0.96 | the same | the same | 79 | −0.33 / 1.30 | the same | the same |
| 299.8 | 84 | 0.947; 0.55; +0.02 / 1.00 | 0.914; 0.58; +0.02 / 1.00 | 0.946; 0.55; +0.00 / 1.01 | 112 | −0.44 / 1.07 | −0.47 / 1.17 | −0.44 / 1.08 |
| 329.8 | 130 | 0.930; 0.55; +0.02 / 1.00 | 0.931; 0.55; +0.02 / 1.00 | 0.930; 0.55; +0.02 / 1.01 | 118 | −0.13 / 1.19 | −0.13 / 1.19 | −0.12 / 1.20 |
| 364.9 | 170 | 0.984; 0.47; +0.01 / 1.03 | 0.982; 0.47; +0.02 / 1.02 | 0.979; 0.48; +0.02 / 1.01 | 1 | – | – | – |

Every decision with at least 20 rows (238), averaged. In brackets: the 199 decisions where the two growths hold
different models. "Next 30 days" covers decisions whose window holds at least 10 rows:

| Growth | Refits / conditioned / unchanged | Fit CPU s, measured / think6 | LOO z mean / sd | LOO c68 / c95 | LOO LPD | Next 30 days: z mean / sd | c95 | LPD |
|---|---|---|---|---|---|---|---|---|
| 10 % | 32 / 144 / 78 | 53 / 45 | +0.014 / 1.040 (1.049) | 0.732 / 0.928 | −1.343 (−1.343) | −0.013 / 1.463 (1.454) | 0.818 | −2.248 (−2.253) |
| 5 % | 57 / 119 / 78 | 91 / 90 | +0.013 / 0.991 (0.991) | 0.747 / 0.942 | −1.303 (−1.296) | −0.035 / 1.444 (1.431) | 0.827 | −2.135 (−2.116) |

5 % minus 10 %, at the decisions where the two hold different models, by the model's rows. Positive means 5 %
predicts better:

| Rows | Decisions | LOO LPD: mean / median | 5 % better | LOO z sd | Next 30 days' LPD: mean / median | 5 % better |
|---|---|---|---|---|---|---|
| 20–99 | 44 | +0.099 / +0.081 | 80 % | −0.125 | +0.437 / +0.141 | 55 % |
| 100–249 | 69 | +0.067 / +0.014 | 80 % | −0.081 | +0.120 / +0.006 | 54 % |
| 250 and more | 86 | +0.004 / +0.001 | 65 % | −0.006 | −0.013 / −0.002 | 43 % |

### Crack density (log(crack + 0.01))

| Growth | Refits / conditioned / unchanged | Fit CPU s, measured / think6 | LOO z mean / sd | LOO c68 / c95 | LOO LPD | Next 30 days: z mean / sd | c95 | LPD |
|---|---|---|---|---|---|---|---|---|
| 10 % | 32 / 144 / 78 | 39 / 45 | +0.012 / 1.010 | 0.660 / 0.966 | −1.440 | −0.126 / 1.182 | 0.919 | −1.736 |
| 5 % | 57 / 119 / 78 | 68 / 90 | +0.014 / 1.000 | 0.668 / 0.968 | −1.434 | −0.130 / 1.176 | 0.918 | −1.722 |

By the model's rows, 5 % minus 10 % in LOO LPD is +0.025, +0.003 and +0.000 (20–99, 100–249, 250 and more), and in
the next 30 days' LPD +0.078, −0.004 and +0.002. Crack's leave-one-family-out R² falls from 0.71–0.80 (day 213) to
0.18 (day 365) at every growth, with z sd 1.01–1.03 from day 240. Its per-day tables are in
[`calib_tables.md`](calib_tables.md).

### What the numbers say

- **Porosity's held model is about as calibrated as a fresh one.** From day 240 on, at every report day, the 10 %
  model's LOO and leave-one-family-out numbers are within 0.02 in z sd and 0.01 in LPD of a refit on the day.
- **From 130 rows (day 265) on, the LOO z sd of both growths stays between 0.99 and 1.11.** Before that it swings
  between 0.73 and 1.63 at 10 %, and between 0.73 and 1.41 at 5 %. Coverage is 0.73–0.77 at 68 % and 0.92–0.95 at
  95 %, so the errors have somewhat heavier tails than a normal.
- **5 % is better while the model is small.** Below about 250 rows, refitting sooner gives a better LOO LPD, by
  0.07 to 0.10. Its z sd is lower too: 0.91 against 1.00 below 100 rows, and 1.03 against 1.10 from 100 to 249 rows.
  From 250 rows on, the 5 % and 10 % models predict alike (z sd 1.01 and 1.02).
- **Single days early on can go either way.** On day 213 the 10 % model had just refitted and the 5 % one had not, so
  5 % looks worse. That is why the decision-by-decision averages are the comparison to trust.
- **The early models treat porosity readings as nearly exact.** Up to 82 rows the fitted noise variance is about
  0.006 in standardised units, a noise sd of 8 % of the outcome's. By 144 rows it is 0.10, and by 437 rows 0.33.
  That is likely why the early models are the most overconfident on new designs (next point).
- **New designs are where the models are overconfident.** On the next 30 days' rows, the planner's own picks, the z
  sd is 0.99–1.37 from day 265 on. Before day 212 it is 1.6–2.9. On day 177, with 17 rows, it is 3.8 at 10 % and 3.1
  at 5 %. The means then run up to +3.4: the porosity came out worse than the model expected. A refit on the day
  shows the same, so no refit schedule fixes it.
- **Round 7's own LOO,** which refits the hyperparameters in every fold (`points.loo`, BoTorch's
  `batch_cross_validation`), is far less calibrated on the small early models. With 12–31 rows it gives z sd
  1.5–2.1 and c95 0.81–0.83, against 0.75–0.96 and 0.92–1.00 with the model's own hyperparameters. With so few rows,
  the hyperparameters are poorly pinned down.

## B. Copper's reference: 6.65 µm/yr

### What 6.65 is

`campaign._cu_ref_rate` builds `truth_cu.CuTruth(0)` and evaluates its corrosion law on a stand-in for wrought
C71500: Ni 30, Fe 0.6, Mn 0.6 wt%, Cu the balance, porosity 0.003, no retained β′, temper 0.5. `CuTruth.corrosion`
gives the long-term rate

r∞ = 35 / (1 + Ni/8) × g_Fe × g_Al × g_Mn × g_Cr × (1 + 10 × porosity) × (1 + 0.08 f_cr)
   = 7.368 × 0.866 × 1 × 0.976 × 1 × 1.03 × 1.036 = 6.653 µm/yr.

Here f_cr = 0.456 at this composition. The truth is always seed 0's, so the value is the same in every seed; each
seed's own truth would give 6.2–6.4. The number is the twin's own assumption. Its only anchor is the truth module's
calibration target: "long-term quiescent seawater 2–25 µm/yr for Cu-Ni (Cu-Ni Association figures), with 70-30 below
90-10" (`twin/truth_cu.py`). 6.65 itself has no source.

The conditions it stands for are those of the lab's immersion (`twin/instruments/corrosion.py`): ASTM G31, 30 days in
200 mL of ASTM D1141 substitute ocean water, quiescent, 22 °C, a 20 × 10 × 3 mm coupon, mass loss by ASTM G1.
"Long-term" is the asymptote of that model's film law, r(t) = r∞ + (r_1h − r∞) e^(−t/τ), with τ = 12 days for this
alloy and r_1h = 15.9 µm/yr. The mean rate to day 30 is 10.05 µm/yr, to day 90 7.89, to day 180 7.27, and to one year
6.96.

The score (`campaign._cu_check`) uses it twice: in the corrosion desirability (3 × ref − rate, scaled from 0 to
2.5 × ref) and in the H5 pass rule (rate ≤ ref). `bo7.CU_REF_STATED = 6.65` gives `gpbo7` the same constant.
`cu_reference(v)` returns `("rinf", 6.65, k)`, and the planner compares each coupon's fitted r∞ (`cu_rate_inf`) with
it.

### What the literature gives for wrought 70-30 Cu-Ni

Searches were on the material and the conditions only.

| Source | Exposure | Rate | Spread reported | What I read |
|---|---|---|---|---|
| F. M. Reinhart, *Corrosion of Materials in Surface Sea Water after 6 Months of Exposure*, Technical Note N-1023, Naval Civil Engineering Laboratory, Port Hueneme, CA, March 1969, Table 6 ("Cu-Ni, 70-30, 0.5 Fe", CDA 715) | 181 days, 5 ft below the surface at Point Mugu, CA (open coastal seawater) | 0.5 mpy = 12.7 µm/yr for both specimen lots (NCEL's, uniform corrosion; INCO's, general corrosion) | none: two readings, equal to 0.1 mpy | the report's OCR text on archive.org (item `corrosionofmater1969rein`) |
| A. H. Tuthill, "Guidelines for the use of copper alloys in seawater", *Materials Performance* 26(9), 12–22, NACE, 1987 (CDA reprint A7032), Table 7, after I. R. Scholes and J. C. Rowlands, "Bimetallic corrosion in sea water", Proc. 6th European Congress on Metallic Corrosion, London, 1977 | 1 year, **flowing** seawater, uncoupled | 0.02 mm/yr = 20 µm/yr for "70:30 Cupro-nickel (1 % Fe) C71500" | none | the reprint (PDF from copper.org, text extracted) |
| Tuthill 1987, text and its Figure 2 (citing INCO, *Corrosion Resistance of Wrought 90-10 Copper-Nickel-Iron Alloy in Marine Environments*, TP A-1222, 1975) | C70600 (90-10): about 1 year; 3–7 years in quiet, tidal and flowing seawater | about 0.5 mpy (0.012 mm/yr) after about 1 year; about 0.05 mpy (0.001 mm/yr) steady state. "Alloy C71500 (70:30 copper-nickel) exhibits the same pattern of decreasing corrosion rate with time" | none ("~") | the reprint |
| K. D. Efird and D. B. Anderson, "Sea water corrosion of 90-10 and 70-30 Cu-Ni: 14 year exposures", *Materials Performance* 14(11), 37–40, 1975 | 14 years at the LaQue laboratory, Wrightsville Beach, NC: quiet, tidal and flowing | 70-30: "at 14 years, rates were about the same for all three exposures, 0.03 to 0.08 mils per year" = 0.8–2.0 µm/yr | a range across the three exposures, not an uncertainty | the abstract in the TRID database (trid.trb.org/view/35723), as a web search returned it. The full text was not read, and the TRID page itself refused connections from this runner |
| C. A. Powell and H. T. Michels, "Copper-nickel for seawater corrosion resistance and antifouling: a state of the art review", CORROSION/2000, paper 00627, NACE, 2000 | 70-30 in quiet seawater, the 14-year LaQue data | levels off at about 1.3 µm/yr after 5–6 years | none | a web search's summary only. copper.org returned HTTP 403 and 404 to this runner, so it is not verified |
| F. Mansfeld, G. Liu, H. Xiao, C. H. Tsai and B. J. Little, "The corrosion behavior of copper alloys, stainless steels and titanium in seawater", *Corrosion Science* 36(12), 2063–2095, 1994 | 30 days in natural and artificial seawater, weight loss and linear polarization, 70Cu-30Ni among five copper alloys | not retrieved | not retrieved | the abstract only. The paper is paywalled, and the DTIC copies of the Navy reports behind it returned HTTP 403 here |

### Why none of them fits, and so no constant was added

1. **None reports an uncertainty for one condition.** There is no standard deviation, no confidence interval, and
   nothing beyond two equal readings or a range across different exposures.
2. **None measures the twin's quantity.** The twin's r∞ is the asymptote of a single 12-day film time constant, which
   it reaches within about two months. Real 70-30 Cu-Ni keeps slowing for 3–7 years:
   - 12.7 µm/yr at 6 months, against the twin's own 7.3 for its C71500 over the same span;
   - at a year, about 12 µm/yr (90-10 in quiet to flowing water, where Tuthill says 70-30 "exhibits the same
     pattern") to 20 µm/yr (70-30 in flowing water), against the twin's 7.0;
   - 0.8–2.0 µm/yr at 14 years, against the twin's asymptote of 6.65.

   The short-term values are about twice the twin's, and the long-term ones are 3–8 times below its asymptote. No
   published number is "wrought C71500's r∞" on the scale that the planner's 30-day-test extrapolations are on.
   Substituting one would change the objective, not source it:
   - at 1.3 µm/yr, the corrosion term (3 × ref − rate) is 0 above 3.9 µm/yr, so it would be 0 for the twin's
     C71500 itself and for almost every copper alloy, and the planner could not rank anything on corrosion;
   - at 12.7 µm/yr, the term stays above 0 up to 38 µm/yr, and an alloy would count as corroding less than wrought
     C71500 at up to 12.7 µm/yr, nearly twice the twin's own wrought value.
3. **The one study run to a protocol like the lab's** (30-day laboratory immersion; Mansfeld et al. 1994) could be read
   only as an abstract.

So, as the instructions say, I did not invent a value. `bo7.py` has no new copper constant, and `CU_REF_STATED` is
unchanged.

### What "the planner measures a coupon" would take

These are the copper campaign's action kinds today (`Campaign._do_*` in `twin/campaign.py`):

- `powder` and `gas_atomize` make a lot;
- `preplaced`, `small_ded`, `blend_ded` and `large_ded` make a deposit;
- `tensile`, `screen` (the CubXL electrochemical screen) and `immersion` test a deposit. In the asynchronous engine,
  `immersion` runs `_do_immersion3`: 30 days, interim mass readings on days 1, 3, 7 and 14, and the section and
  ICP-MS booked at day 30;
- `stop` takes a coupon out of immersion after an interim reading.

`screen` and `immersion` take a `deposit` id, and `immersion` requires `mode == "blown_large"`. No action immerses
anything except the campaign's own deposits. The lab does stock wrought C71500 plate, as the DED substrate
(`supply.py` item `ded_substrate`, $150 a plate).

A reference coupon needs four pieces:

- **an action kind** (say `ref_immersion`). It cuts a coupon from a `ded_substrate` plate and books an immersion
  position for 720 h through the same `_route` as `_do_immersion3`, with the same interim readings and day-30 section.
  It measures `_cu_ref_rate`'s own part through the same instrument (`_m("immersion", …)` and `_interim`);
- **its events and a view field** (e.g. `v["references"]`), which `_cu_check` never scores. `release`, `stop`, the
  trace writer (`twin/trace.py`) and the keyed draws (`a7.keyed`, which key a draw to the action's target) all need
  to handle them;
- **in `bo7`**: `cu_reference(v)` returns the reference coupons' own fitted long-term rate (`cu_rate_inf` on their
  readings). It keeps the stated constant only until the first coupon is back, 30 days in;
- **tests**: the planner sees readings and never the truth, the score is unchanged, and the cost is charged.

Each coupon costs an immersion position for 30 days, $40 of machining (`corrosion.SPEC`), and the day-30 section
and ICP-MS. One coupon's extrapolated r∞ has a log error of 0.16–0.19 (round 7, step 6), about ±17–21 %. If the
coupons' errors are independent, three coupons bring that to about 0.10, and six to the day-30 reading's 0.07.

It touches the engine's action dispatch, `release`, the view, the trace and the keyed draws, so it is not small, and
I did not implement it.

## Limits

- **One run.** Only gpbo7 in the automated lab, seed 0, was replayed. Other seeds and the conventional lab were not.
- **Rounding.** The trace rounds settings to 1e-4 and densities to 1e-6, so the replay's hyperparameters match the
  run's logged ones closely but not exactly: noise within 0.2 %, lengthscales within 3 %.
- **No refit per fold.** LOO and leave-one-family-out use the model's own hyperparameters. That is the point for a
  held model, but a refit on the day has seen the left-out rows when its hyperparameters were fitted.
- **No confidence intervals.** The decision-by-decision averages are over overlapping, correlated windows.
- **Unverified sources.** Two of part B's sources (Efird and Anderson 1975; Powell and Michels 2000) were read only
  through search-engine summaries, because the pages refused this runner.

## Files

- [`calib8.py`](calib8.py): the replay, the closed forms, the tables (`--report`) and the brute-force check
  (`--check-loo`).
- [`fig8.py`](fig8.py): the figure.
- [`calib8_por.json`](calib8_por.json) and [`calib8_crack.json`](calib8_crack.json): for both growths, every
  decision's metrics, the report days' metrics and hyperparameters, and the per-row LOO and leave-one-family-out
  predictions on days 270 and 365.
- [`calib_tables.md`](calib_tables.md): every table, as generated.
- [`check_loo.json`](check_loo.json): the closed forms against brute force.
- `twin/opt/bo7.py`: `REFIT_GROWTH_BY`, which defaults to `None` and changes nothing until set.
- `twin/tests/test_round8.py`: `test_refit_growth_by_quantity_is_off_by_default`.

```
cd vertical-lab
OMP_NUM_THREADS=1 python out/twin6/checks/acqopt591/round8/calib/calib8.py --names log_por --tag _por --fold-refit-max 40
OMP_NUM_THREADS=1 python out/twin6/checks/acqopt591/round8/calib/calib8.py --names log_crack --tag _crack
python out/twin6/checks/acqopt591/round8/calib/calib8.py --report
python out/twin6/checks/acqopt591/round8/calib/calib8.py --check-loo
python out/twin6/checks/acqopt591/round8/calib/fig8.py
```

The two replays took 178 and 126 CPU s on one thread each, on a loaded runner.
