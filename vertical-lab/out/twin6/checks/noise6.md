# Noise audit: what a policy sees without scatter, and where the synthetic function hasn't been checked

Sterling's Dec 4 note 4 (PR 427): "Noise: add measurement noise where it is missing, and say where the synthetic
function hasn't been validated." This is the audit behind round 6b's `noise` switch (`twin/round6b.py`, `NOISE`;
notes, section 12.4). It was made by reading the engine's code, every cited line checked, plus one prototype run of
the engine's own actions on a bare `Campaign` at round 6's settings (fidelity `fast`, `kappa=1`, `cu_hidden=0`, the
225 cm³ crucible). A script to repeat it by ANOVA (process replicates times measurement repeats) was started and not
finished, so nothing here is a measured variance. Line numbers are at commit `a827984`. Everything is simulated.

## The main finding: the same powder always made the same part

Run-to-run scatter existed in only four places:

* the atomizer: a run's median particle size, 6 % lognormal (`twin/physics.py:55`), and whether a run fails
  (`physics.py:61`);
* copper's blend deposits (`truth_cu.py:204`, `:212`);
* powder reuse (`instruments/reuse.py`);
* the simulators (`sim_tc`, `sim_am`, `sim_heatflow`).

`AlTruth.build` (`truth_al.py:169`) and `CuTruth.deposit` (`truth_cu.py:147`) take `rng` and never draw from it, and
`strength` and `corrosion` are deterministic. So a build, deposit, section, PIP, test, screen or immersion of a design
had no build-to-build or deposit-to-deposit variation. Its only process scatter was the lot's d50 feeding through
oxygen into gas porosity, which is tiny. Round 2's notes claim run-to-run process scatter (`notes/twin_round2.md:537`);
the code doesn't have it.

## Values a policy reads with no noise, or no process noise

**Truth, or an exact function of it, passed straight to the policy**

| Value | Where | Proposed | Source | In round 6b |
|---|---|---|---|---|
| A purchased gas-atomized lot's `d50_um`: one draw, not kept in the lot's truth (its parts use 35 or 60 µm) | `campaign.py:729` | keep it as truth; measurement CV 3 % | ISO 13320: CV under 3 % at x50, at most 5 % at x10 and x90 | yes |
| The gas lot's `cut_frac`, an exact function of that d50 | `campaign.py:730` | SD 0.02 absolute | assumed | yes |
| The gas lot's `cut_g`, recovery fixed at 0.95 | `campaign.py:735` | recovery CV 5 % | assumed | yes |
| The gas lot's truth: oxygen 900 or 300 ppm, satellites 0.03 | `campaign.py:733-734` | oxygen and satellites CV 20 % lot to lot | assumed | yes |
| `sim_tc` (aluminium) `eutectic_liquid`, exact | `truth_al.py:101` | CV 10 % | assumed | no |
| `sim_heatflow` (copper) `energy_ratio`, exact | `truth_cu.py:93` | CV 15 % | assumed (its cooling error's size) | no |
| An interim immersion reading's `mass_change_mg`: the coupon's bias only | `campaign.py:513` | 0.1 mg a reading | the code's own balance figure | no |

`runs`, `failed_runs` and `n_bars` are counts a lab sees exactly. `sim_open` is deterministic and biased by design.

**No process noise: the truth is deterministic**

| What | Where | Proposed (assumed unless noted) | In round 6b |
|---|---|---|---|
| An LPBF build: porosity, cracks, grain and cell size, so strength | `truth_al.py:169` | per build: lack-of-fusion and keyhole pores CV 30 %, gas pores 20 %, cracks 20 %, grain 10 %; residual yield strength 2-3 %, elongation 10-15 %, hot strength 3 % | yes: porosity 25 %, cracks 20 %, grain 10 %, strength 2.5 %, elongation 12 % |
| A DED deposit: porosity, dilution, catchment, beta', cracks, so strength and corrosion | `truth_cu.py:147` | energy ratio 5 %, catchment 5 %, dilution 15 %, pores 30 %, cooling 10 %; strength 3 %, elongation 10 %; corrosion rate 15 %, attack 25 %, Eb 20 mV | yes, on porosity, cracks, grain, strength, elongation, corrosion rate, attack and Eb (not dilution, catchment or cooling) |
| A lot's chemistry: composition, evaporation, undissolved additions | `truth_al.py:111`, `truth_cu.py:96` | per run: each solute 2 % lognormal; evaporation-loss scale 25 % | no |
| A run's usable powder: fixed by superheat unless the run fails | `physics.py:62` | beta, SD about 0.15 absolute; the lab's own runs (DAL PR 286 runs.csv): 91 %, 75 %, about half among runs that poured | yes, SD 0.10 |
| Oxygen and satellite pickup | `physics.py:65-66` | oxygen 15 %, satellites 20 % | no |

The LPBF and DED sizes are backed qualitatively by the AlSi10Mg round robin (Schneider et al. 2022) and a Sandia
multi-plate study (OSTI 1477942: build-plate position effects; reused powder cut strength by about 10 % and ductility
by about 40 %). The specific numbers are not confirmed.

**No session-to-session drift.** In-house instruments carried no offset; round 4's offsets cover partner sites only
and are fixed per seed (`round4.py:239-246`, drawn at `:392`). Proposed, an offset per instrument per week:

| Instrument | Weekly offset | Source | In round 6b |
|---|---|---|---|
| Tensile yield and tensile strength | 1.5-2 % | ASTM E8's precision statement as recalled, not confirmed (repeatability CV 1.4 % yield, reproducibility 2.3 %) | 1.5 % (also PIP and hot tensile) |
| Vickers | 2-3 % | ASTM E384 round robins (precision worsens for small indents); not confirmed | 2 % (also nanoindentation) |
| Density | 0.03 percentage points | assumed | yes |
| Particle size d50 | 1-2 % | ISO 13320 | 1.5 % |
| Corrosion-screen potentials | 5-10 mV | assumed | 7 mV |
| Immersion rate | 5-10 % | assumed | 7 % |

**Noise in the wrong form.** `sim_tc`, `sim_am` and `sim_heatflow` redraw their error at every call
(`truth_al.py:95-109`, `truth_cu.py:78-93`). Real TC-Python is deterministic, so averaging repeated calls on one
composition recovers the truth. The fix is a fixed smooth error over composition (like `RandomField`) with the same
sizes. **Not done in round 6b.**

**Measurement noise that already existed** (calibrated to the simulator's own detailed chain, not to a real
instrument): tensile per bar, yield 2.1 %, tensile strength 4.9 %, elongation 19.5 % (mean of three bars); PIP yield
1.8 %; Vickers 1.4 %; density 0.05 percentage points; particle size 1.2-1.4 %; a lot's oxygen 10 % (`campaign.py:692`);
NSL oxygen and carbon 5 %, composition 1.5 % (`campaign.py:943-945`); a deposit's dilution 10 %, beta' 0.03, catchment
5 %, grain 10 %, `fusion_ok` flipped 5 % of the time (`campaign.py:1024-1030`).

**Two code issues found by reading, not exercised:** a tensile test whose three bars all break before the 0.2 %
offset would raise a KeyError at `m["ys_MPa"]` (near `campaign.py:901`) after `tested` is set; and the crack-density
fallback in `_soundness` (`campaign.py:267`) never runs at fast fidelity, because the SEM section simulator always
returns a crack density. In the one prototype draw, a 70-30 deposit at the code's own reference setting with 5.6 % true
porosity read 98.6 % dense (Archimedes floods open lack-of-fusion pores and one section misses the large ones): a
single draw, not confirmed.

## Where the synthetic function has been checked against real data

* **Inputs from real sources:** the search spaces, verbatim from the proposals; USGS prices and import reliance.
* **The open CALPHAD node:** real pycalphad output on mc_al, COST 507 and mc_ni.
* **Aluminium thermodynamics:** partition coefficients and slopes from Easton and StJohn 1999. The fast Scheil model
  against pycalphad on six alloys (`notes/twin.md:78-89`): it ranks crack susceptibility the same way, but its freezing
  ranges are off (7075 269 K against 158 K, Scalmalloy 166 K against 329 K).
* **Copper thermodynamics:** an emulator fitted to 483 pycalphad points, held-out error 31 °C liquidus, 22 °C solidus,
  0.08 beta fraction (`notes/twin.md:93-94`); its correction to the handbook rests on two points (NAB, 90-10; DAL PR 117).
* **Strength against handbook ranges** (`notes/twin.md:116-127`): inside for 70-30 (153 MPa) and 90-10; outside for
  AlSi10Mg (285 MPa against 240-280), Scalmalloy (446 MPa and 6.7 % against 450-520 and 8-14), Al-Mn-Cr-Zr (325 MPa
  against 350-450) and NAB (428 MPa and 9 % against 300-420 and 10-25); qualitative only for 7075 and 2024 cracking and
  7075 + 1 Zr not cracking (Martin 2017).
* **Cu-Ni long-term corrosion:** 2-25 µm/yr, 70-30 below 90-10 (`truth_cu.py:27-28`).
* **The atomizer:** d50 from Lang 1962 and two published powders; 91 % usable powder from a single lab run (DAL #219);
  round 4's learning curve, fitted to the lab's ten runs (DAL PR 286).
* **Instruments, in part:** PIP agrees with tensile within the published 5 % and 10 %
  (`notes/twin_instruments_mech.md:66-71`); particle-size repeatability matches the ISO 13320 limit and Malvern's
  quoted figure.
* **Powder reuse:** sizes from published studies.

## Where it has never been checked

* **The atomizer:** its dependence on pour pressure and amplitude, its size spread and 6 % run-to-run scatter; its
  failure law (the "1 in 10" comes from an animation parameter, `timelapse.py` `run_fail_every`); satellites, oxygen
  pickup, and any aluminium powder at all.
* **Powder handling:** mass balance, sieving and the crucible constants (the notes say "untested against the lab's
  data").
* **LPBF:** melt-pool constants and pore probabilities (the one check is that standard AlSi10Mg settings fall inside the
  process window); crack density, grain and cell size (the cell-spacing formula has no citation); strength at 250 °C
  (no reference value at all); the porosity and crack knock-downs on strength; the random fields.
* **Copper DED: all of it** (catchment, porosity, dilution, beta' retention, tempering). At its own reference setting
  70-30 comes out 5.6 % porous.
* **Corrosion:** early rate, selective attack, breakdown potential, film time constant. The link between early and
  long-term rates is exactly the proposal's H5 question.
* **The simulators' error sizes:** TC-Python, the AM Module and heat flow were never compared with TC-Python's own
  output. The HPC stream's predictions come from these simulator nodes (not confirmed by reading `Twin6._stream_tick`).
* **Every instrument's fast mode:** fitted to the simulator's own detailed chain, not to the lab's instruments; none
  had session drift or operator variation before round 6b.
* **Gas-atomized lots and the partner-site offsets:** stand-ins with no source.
* **Round 6b's own additions** (`NOISE`): sizes assumed or taken from standards, none fitted to the lab's parts or
  instruments.

Sources: [HORIBA LA-960 gauge study (ISO 13320 limits)](https://www.horiba.com/en_en/la-960-gauge-repeatability-and-reproducibility-study/),
[AlSi10Mg round robin](https://ris.uni-paderborn.de/record/33694), [OSTI 1477942](https://www.osti.gov/servlets/purl/1477942),
[ASTM E384 precision background](https://store.astm.org/stp24009s.html).
