# Recycling across the whole alloy workflow (issue 542)

Sterling, on [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318): "at Ju Li's suggestion, would be good
to consider recycling during the full vertical lab / alloy workflow." Ju Li (MIT) suggested treating recycling as part
of the workflow, not an afterthought. Until this note the lab's metal left as scrap. `waste.py` sent splats, failed
runs' drips, tested specimens, retired plates and EDM wire to "recycle or reuse" by alloy family, and nothing went
back into the atomizer or the printer. This is the design and analysis for closing that loop, as
[issue 542](https://github.com/vertical-cloud-lab/byu-vcl/issues/542) asks. It renders no clips.

Files:

- [`recycling.py`](../recycling.py) → [`out/recycling_model.json`](../out/recycling_model.json) and
  [`out/recycling_flow.png`](../out/recycling_flow.png). It covers every stream from charge to tested part: its mass a run,
  a twin campaign and a year, its route, and what that route needs. It also has the in-loop model, the money and the
  floor. `python3 recycling.py markdown` prints this note's tables.
- [`waste.py`](../waste.py): the old "recycle or reuse" route is now two, **reused in the loop** and **sent out**, and the
  machining chips are booked ([`notes/waste.md`](waste.md)).
- [`recycling_twin.py`](../recycling_twin.py): the twin's side, run against PR #427's branch.
  - `lots` reads PR #427's 192 committed event logs into [`out/recycling/twin_lots.json`](../out/recycling/twin_lots.json).
  - `sens` summarizes the revert switch's runs: the final patch's into
    [`out/recycling/twin_sens_fix.json`](../out/recycling/twin_sens_fix.json), the first grid's into
    [`twin_sens.json`](../out/recycling/twin_sens.json). [`out/recycling/twin_driver.py`](../out/recycling/twin_driver.py)
    runs one of them on PR #427's tree with the patch applied.
- [`out/recycling/twin_revert_427.patch`](../out/recycling/twin_revert_427.patch): the twin's revert switch. It is a
  **proposal for PR #427**, not applied there; [section 5](#5-the-twin-a-proposal-for-pr-427) covers it.

## In short

- **The biggest metal stream is one nobody had booked: the machining chips.** The cell turns 56 % of every bar into
  chips. That is 229 kg a year at one alloy a day and 2.8 t at ten, more than all the atomizer's and printer's metal
  scraps together. The chips are also the cleanest scrap the lab makes: one metal per bin, alcohol the only lubricant,
  the bar's own heat. And they are worth the most. 4N-5N aluminum chips are worth $141-406/kg as base metal and
  $0.3-0.7/kg as scrap turnings. Copper chips are worth $42-90/kg as base metal and $9-10/kg as No. 1 copper.
- **In-loop reuse helps a composition search less than it helps production, but not by as much as you'd fear.** Metal
  can go back only into a later charge of the *same composition*. In the twin every Al composition runs twice and most
  Cu compositions three times, so the first run of each has nothing to take. Two things soften that:
  - the twin's lots are back-to-back runs of one composition;
  - a failed run's metal always goes into its own redo.

  Solid revert (skulls, splats, oversize, drips) then replaces **8-10 % of the metal an Al composition needs, against
  13.5 % in production** (61-74 % of production's saving), and **10-11 % for Cu against 12.9 %** (76-86 %). Adding the
  coarse powder cut raises the Al figure to 23-30 % (production 45 %).
  - Against waste.py's schedules, only **46 % of runs at one a day and 28 % at ten** have an earlier run of their
    composition, because most alloys get a single screening run.
- **What it saves is modest next to the chips.** In-loop revert is 18 kg a year at one a day and 127 kg at ten: $700-4,300
  and $5,200-31,000 of metal. The chips, reused as base metal or credited by the supplier, are worth $9,500-37,000 a
  year at one a day and $114,000-449,000 at ten.
- **The twin agrees on the shares and shows a cost the arithmetic misses: a person between runs.**
  - Its revert switch, run on round 6c's grid settings, puts solid revert at 8-11 % of the Al charges and 7-8 % of the
    Cu charges in the vertical lab, and 28-29 % and 11-12 % with the coarse cut. The conventional lab's coarse cut
    gives 27-30 % and 13-15 %.
  - The switch books 0.1 h of a person's time to clean revert before a run can take it. Between back-to-back runs of
    a lot, that step waits for the day shift (the twin's students and staff, three people six days a week, while the
    atomizer runs around the clock). In the vertical lab the median gap between a lot's runs went from 0 to 15-18 h.
    The Cu campaign, which atomizes only on Fridays and Saturdays, made 25-32 % fewer runs and 21-35 % fewer new
    alloys in all four such runs.
  - With no person between runs the gaps closed again. In seed 1 the Cu campaign then made 3 % fewer runs than with
    the switch off. In seed 0 it made 17 % fewer, most likely because the Al search's failed runs took day-shift and
    shop time the two campaigns share.
  - About half of the revert made (45-64 %) is never used: it waits in the pool of a composition that is never made
    again, and goes out as scrap at the end.
  - So the design keeps a person out of the lot: the heel stays in the crucible for the next run (the crucible lasts
    6-12 runs anyway), and the splats, oversize and drips are cleaned after the lot, for the composition's later lots.
  - In 4 of the 10 vertical revert-on runs (both grids) the Al search spent much of its second year on compositions
    whose melts the lab sets far too cold, and half those runs failed. That happened in 1 of 34 switch-off runs. It is
    suggestive, not settled ([section 3.2](#32-in-the-twin-the-revert-switchs-sensitivity)).
- **Recycling as a sustainability measure, in two numbers a campaign** ([section 6](#6-a-sustainability-measure-kept-small)):
  **A**, the new metal bought per composition tested, and **B**, the share of it that ends in a tested part (its
  inverse is a buy-to-test ratio). Both come from records the lab already keeps, and the twin reports both.
  - In `waste.py`'s years A is about 0.6 kg of charge metal (1.3-1.5 kg of bar). One charge of Ames Lab's smallest gas
    atomizer is 2-2.5 kg of aluminum, so that is 2-20 times less, thanks to the small atomizer, not to recycling.
  - B is about 3 %, a buy-to-test ratio of 31-34:1. Conventionally made aircraft parts run 12:1-25:1 buy-to-fly. The lab
    makes samples, not parts, and B is soft: on `waste.py`'s own specimen masses it halves.
  - The loop as designed takes 9 % off A. Chips pressed back in would halve the bar figure.
  - In the twin, a campaign's A moves more with its failures, and with how many of its compositions reach a test, than
    with its recycling. The conventional lab buys 26-33 kg of new metal per Cu composition tested, four to five times
    the vertical lab's 6.6-7.2 kg.
- **No new floor station is needed.**
  - Revert goes in a jar per composition in the jar store, not in a bin at the atomizer. A bin would gather many
    compositions' metal in one place.
  - Unfused powder goes back through the sieve cell, as the twin already assumes.
  - Chips stay in the machining cell's two bins (one per metal) and go back to the supplier.
  - A chip briquetter is not worth buying: the smallest is rated 20-100 kg/h, against the lab's 7.5 kg a day at ten a
    day.
  - A 20 t shop press for chip pucks is an optional pilot. It is not placed.
- **Where the literature is thin** ([its own section](#where-the-literature-is-thin-and-which-numbers-are-ours)):
  - nothing covers ultrasonic atomization of aluminum chips or aluminum AM scrap;
  - revert limits rest on one die-casting study (70:30 primary to returns), with nothing quantitative for copper or for a
    melt this small;
  - most of the masses here are ours.

![Material flow, kg a year](../out/recycling_flow.png)

[`out/recycling_flow.png`](../out/recycling_flow.png): where the metal goes in a year at one alloy a day, with ten a
day in parentheses. Blue arrows are reuse in the loop, violet ones are sent out, orange is hazardous waste and the
dashed gray is kept until the lab decides. The charge, the machining cell and testing balance. The atomizer and the
sieve close to within 3 %, since `waste.py`'s streams are separate estimates rather than one split of the charge. The
printer puts out about a quarter more than the powder it prints, because "parts and plates" carries the build plates'
share (`waste.py`'s 40 g a tested composition), which comes into the lab as plates, not powder.

## 1. Every stream, from charge to tested part

Masses come from three places:

- **the twin**, PR #427 at `8abda27`:
  - `atomize_yield.py`'s partition of a run;
  - `campaign.py`'s builds and deposits;
  - `reuse.py`'s returns;
  - the round 6 event logs for how many runs and compositions a campaign makes;
- **`waste.py`'s rates** for a year at one alloy a day (the finale's year) and at ten (PR #332's R11);
- **`machining.py`** for the bar and the chips.

The cut shares (how much of the usable powder is in the printer's cut, above it, below it) use an assumed size
distribution (d50 55 µm for Al and 70 µm for Cu, gsd 1.6). That assumption is ours. The twin draws its own per run.

The table's "twin campaign" is two years of the vertical lab's Al and Cu campaigns under BOFN-3 (round 6's event logs,
16 seeds, the mean). Its Al chips are the charge's own: the 158 g charge is cups, cut at 44 % yield. Its Cu chips are
`machining.py`'s four pairs of cups a run. The twin itself charges Cu as rod pieces, which leave a saw's kerf rather
than chips, so the Cu chips are an upper bound for rod and a lower one if the whole 1.24 kg charge were cups.

In `waste.py`'s years the cups are cut for each charge's new metal, the charge less the revert it takes. So revert
going back into a charge saves its bar and its chips too, and the bar, the machining cell and the charge each balance
in the figure below. At ten a day the promotion runs' 684 g charges need about 18 % more cups than the 67 pairs a day
`machining.md` sized the cell for.

<!-- streams -->
| Stage | Stream | Al, twin | Cu, twin | Twin campaign, 2 years (vertical, BOFN-3): Al | Cu | A year at one a day | at ten | Route until now | Route proposed |
|---|---|---|---|---|---|---|---|---|---|
| charge | Machining chips from the cups and plugs (56 % of the bar) | 199 g a run | 586 g a run | 432 kg | 1.5 t | 229 kg | 2.8 t | not booked (round 21) | **back to the supplier** |
| atomizer | On-size powder (the printer's cut) | 86 g a good run | 873 g a good run | 172 kg | 2.1 t |  |  | printer | **back into the printer, the same lot** |
| atomizer | Coarse powder above the cut (Al 63-250 um, Cu 150-250 um) | 56 g a good run | 59 g a good run | 111 kg | 139 kg | 135 kg | 1.6 t | keep | **kept: product, record or undecided** |
| atomizer | Fines under the cut (Al < 20 um, Cu < 45 um) | 2.3 g a good run | 196 g a good run | 4.5 kg | 460 kg |  |  | not decided | **kept: product, record or undecided** |
| atomizer | Skull and heel left in the crucible | 7.5 g a good run | 26 g a good run | 15 kg | 61 kg |  |  | recycler | **back into the atomizer, the same composition** |
| atomizer | Oversize and splats (> 250 um, flakes, bowl metal) | 4.4 g a good run | 56 g a good run | 8.7 kg | 131 kg | 19 kg | 171 kg | recycler | **back into the atomizer, the same composition** |
| atomizer | A failed run's metal (skull and blob) | 158 g a failed run | 1.24 kg a failed run | 27 kg | 253 kg | 18 kg | 165 kg | recycler | **back into the atomizer, the same composition** |
| atomizer | Filter fines and what is vacuumed | 0.7 g a good run | 8.6 g a good run | 1.3 kg | 20 kg | 4.7 kg | 43 kg | ehs | **hazardous waste (BYU Risk Management)** |
| printer | Unfused powder from screening builds | 18 g a screening build |  | 3.9 kg |  | 9.4 kg | 114 kg | EHS (waste.py); reused in the twin | **back into the printer, the same lot** |
| printer | Unfused powder from E8 plates | 370 g an E8 plate |  | 0.0 kg |  | 11 kg | 143 kg | kept (waste.py); reused in the twin | **back into the printer, the same lot** |
| printer | Sieve oversize: spatter, agglomerates, sintered bits | 1.1 g a screening build |  | 0.2 kg |  |  |  | ehs | **hazardous waste (BYU Risk Management)** |
| printer | Condensate and filter fines from the printer | 0.5 g a screening build |  | 0.1 kg |  |  |  | ehs | **hazardous waste (BYU Risk Management)** |
| printer | Supports, failed builds' parts | 4.0 g a screening build |  | 0.9 kg |  |  |  | recycler | **to a scrap recycler, by family** |
| printer | Build plates | 33 g a screening build |  | 7.2 kg |  |  |  | recycler | **to a scrap recycler, by family** |
| printer | DED overspray (Cu) |  | 117 g a small DED deposit |  | 0.5 kg |  |  | reused in the twin | **back into the printer, the same lot** |
| post | EDM wire (brass) |  |  |  |  | 51 kg | 622 kg | recycler | **to a scrap recycler, by family** |
| post | Tested specimens, sections, offcuts |  |  |  |  | 12 kg | 150 kg | recycler | **to a scrap recycler, by family** |
| consumables | Graphite crucibles with their BN coat |  |  |  |  | 33 kg | 306 kg | trash | **ordinary trash, if Risk Management agrees** |
| consumables | Argon |  |  |  |  |  |  | vendor | **back to the vendor** |
| consumables | Sieve meshes |  |  |  |  |  |  | trash | **ordinary trash, if Risk Management agrees** |
| consumables | Vacuum pump oil |  |  |  |  | 5.2 kg | 16 kg | recycler | **to a scrap recycler, by family** |
<!-- /streams -->

Notes on the table:

- **The atomizer's split** is the twin's at its expected values. A good run's charge less its usable powder (91 %) is
  the heel and skull (2.5 cm³ of melt plus a dross skin), then 30 % oversize, 35 % splats, 10 % filter fines and 25 %
  unaccounted. A failed run leaves the whole charge as a skull and a blob. `waste.py` books 90 % of it.
- **The printer's split**:
  - A screening kit spreads 30 g and fuses 12 g; an E8 plate spreads 440 g and fuses 70 g (the twin's `campaign.py`).
  - Sieve oversize, condensate, supports and failed parts are a few grams a build. Those figures are ours; nothing in
    the twin or the literature gives them for a 55 mm kit.
  - Plates: Materialise's figure is about 30 resurfacings a plate.
- **Post-processing has no lathe.** In this route the only machining is the charge cups'. The specimens are cut by wire
  EDM, whose offcuts are the alloy plus a recast layer that carries Cu and Zn from the wire (about 14 µm on aluminum in
  one study). So **"machining chips" here means the cups' chips**, which come before the atomizer, not after.
- **Consumables**:
  - Crucibles last 15 runs (`upkeep.py`), one per family; crucible makers say never to switch one between Al and Cu.
  - Argon goes back to the gas supplier in its cylinders. Small-scale argon recovery shows up only in patents.
  - Sieve meshes: one set per family, as vendors suggest. No lifetime data was found.
  - Pump oil is used oil under 40 CFR 279.

## 2. Each stream's route, and what it needs

The routes:

- **back into the printer**, into the same lot;
- **back into the atomizer**, into the same composition's next charge;
- **back into a charge as base metal**: the chips, which are the pure base metal and so fit any composition of their
  family;
- **back to the supplier**, or **to a scrap recycler by family**;
- **hazardous waste** (BYU Risk Management);
- **kept** (product, record, or undecided).

The figure's first rule follows from the campaign itself: **a composition's metal goes back only into that
composition.** A revert pool per alloy family, as a foundry runs it, would put one composition's metal into another's
charge. That ends the composition search's control of its own data point.

<!-- needs -->
| Stream | Check | Accept if | Cycles, and what limits them | Cleaning, handling, safety | Kept apart by | The record |
|---|---|---|---|---|---|---|
| Machining chips from the cups and plugs (56 % of the bar) | none to send out; to reuse as base metal: ICP-MS for Fe, W, Co (tool and conveyor wear) and O on the first lots | send out: clean and single-metal (EN 13920: single-alloy turnings >= 90 % metal yield); reuse: the bar's own certificate (4N-5N Al, C10100 Cu), O no higher than the bar's + 100 ppm (ours) | once: they are the bar's metal; oxide per gram (Puga 2009: loose swarf melts badly; Palimaka 2020: pressed at 500 MPa, 88 % recovered); a puck at 1.6 g/cm3 fills the crucible 1.7 times faster than solid | alcohol MQL only (machining.md), so they need no de-oiling; kept dry, lidded, per metal; sharp: chip hook and gloves (safety/sharps-broken-glass.md); Al fines from chips are combustible: never blown with air | one bin per metal already (machining.md); a bar lot per bin fill | bin: metal, bar heat and lot, kg, dates |
| On-size powder (the printer's cut) | the lot's powder QC as now (PSD, SEM, ICP-MS) | the lot's |  | NFPA 484/660 (grounded jars, no compressed air) | one jar per lot | lot: design, runs, mass, QC files |
| Coarse powder above the cut (Al 63-250 um, Cu 150-250 um) | in-house ICP-MS of the lot (the twin books it on byu_icpms: 0.1 h); acceptance: every element within the tolerance a virgin lot of the design must meet; O and N by inert-gas fusion (ASTM E1019/E1447; Test Metals $100 O+N), H for Al (MSE Supplies $158 a sample) | as a virgin charge of the design; O no more than the virgin lot's + 300 ppm (ours) | one remelt (ours): each remelt takes the volatile elements again (Mg, Zn: Smalcerz 2021; Mn: Zrodowski 2021); powder's oxide (more surface per gram than any solid revert) and the cap | none; it is sieved and dry; combustible powder: moved in a grounded, lidded jar; never compressed | one composition's own jar, never pooled by family | jar: design, parent lot and runs, cut, mass |
| Skull and heel left in the crucible | in-house ICP-MS of the lot (the twin books it on byu_icpms: 0.1 h); acceptance: every element within the tolerance a virgin lot of the design must meet | as a virgin charge of the design | every run of the composition (it is the composition); BN flakes and dross: inclusions that can block the nozzle | within a lot, none: it stays in the crucible for the next run (a crucible lasts 6-12 runs); after the lot, dross and BN off with a hand scraper or file in the sieve cell's downdraft enclosure (no powered grinder: it makes fine Al dust), 0.1 h a run (twin/revert.py's clean_h), never between runs (section 3.2); solid; cut edges | the composition's own revert jar | revert jar: design, the runs it came from, kinds, grams, O added |
| Oversize and splats (> 250 um, flakes, bowl metal) | in-house ICP-MS of the lot (the twin books it on byu_icpms: 0.1 h); acceptance: every element within the tolerance a virgin lot of the design must meet | as a virgin charge of the design | as the heel; thin flakes carry the most oxide of the solid kinds | after the lot: lifted off the plate and bowl, sieved off the powder at 250 um; solid | the composition's own revert jar | as the heel |
| A failed run's metal (skull and blob) | in-house ICP-MS of the lot (the twin books it on byu_icpms: 0.1 h); acceptance: every element within the tolerance a virgin lot of the design must meet | as a virgin charge of the design | the redo takes up to half its charge from it; the cap | the skull stays in the crucible for the redo; the blob, as the splats; solid | the composition's own revert jar | as the heel |
| Unfused powder from screening builds | the lot's PSD and O at each return (the twin's reuse state); ICP-MS only if the lot changes | O (and H for Al) no more than the lot's first measurement + 0.07 wt % (ours, from Raza 2021's 30-month rise); vendors cap Al powder at 0.10-0.20 wt % O (no standard does); D90 under the cut's top | MSFC-SPEC-3717's start for Al: 10 builds, 30 days or 500 h, whichever first; 5-10 sieved cycles left Al powders and parts unchanged (Smolina 2022); oxygen and hydrogen (Raza 2021: O 0.052 -> 0.123 wt %, H 79 -> 128 ppm in 30 months; reuse.py: about 50 ppm O a build), oxidized spatter and satellites; the PSD barely moves | sieved at the cut's top (63 um Al) in the sieve cell, under a lid; tumbled into the lot's jar; NFPA 484/660: sieve bonded and grounded, containers bonded before a transfer | only into its own lot; the printer and its collector emptied between alloys | lot: reuse cycles, grams back, O and PSD after each |
| Unfused powder from E8 plates | as above | as above | as above; as above | as above; as above | as above | as above |
| DED overspray (Cu) | PSD and O at each return | none published for these Cu alloys; GRCop-42's O < 500 ppm (a vendor's) as a guide; O no more than the lot's first measurement + a margin | no reuse study for CuCrZr, Cu-Ni, bronze or NAB; GRCop-42 stopped flowing from its third build (NASA 2022); coarsening and agglomerates (Kiani 2024: d50 80 -> 100 um in 5 DED cycles), oxidized shells (Terrassa 2018, 316L, via reuse.py) | swept, sieved to 45-150 um; Cu powder: much less ignitable, kept apart from Al | only into its own lot | as the LPBF lots |
<!-- /needs -->

### 2.1 Chemistry checks and their limits

A composition search's alloys have no specification, so **the acceptance limit for anything reused is the one its own
virgin lot has to meet**: the design's composition within the campaign's tolerance, checked by the in-house ICP-MS. The
twin books that check (`byu_icpms`, 0.1 h) on every lot with revert in it.

Oxygen, nitrogen and hydrogen go outside. Test Metals (2026 schedule) charges $100 for O and N by inert-gas fusion
(ASTM E1019/E1447) and $85 for chemistry, plus $45 to melt chips or powder; it subcontracts H. MSE Supplies lists O, N
or H at $158 each a sample (December 2026). Hydrogen matters for aluminum: it is what comes out as gas pores (section
2.2). For reuse, the check
is relative: **a lot with revert in it may carry no more oxygen than the composition's virgin lot plus a margin**. The
margins assumed here are ours: 300 ppm for Al solid revert, 100 ppm for Cu, half those for powder. The twin adds that
oxygen in proportion to the revert share.

The literature gives no oxygen limit for the alloys being searched. What it gives is the size of the effects:

- **Remelting can clean metal as well as dirty it.** Müller et al. (2023) atomized uncleaned CuAl10Ni5Fe5 grinding chips
  in a rePowder and got 77 % powder. The oxygen fell from 0.0727 % in the chips to 0.0125 % in the powder, below a
  gas-atomized reference's 0.0196 %, because the slag floated off.
- **Volatile elements go with every melt.**
  - An ultrasonic atomizer took a gold alloy's Zn from 2.42 to 0.90 wt % in one melt, and Mn evaporated (Żrodowski et
    al. 2021).
  - Al-6.3Zn in a vacuum induction furnace lost about 18 % of its Zn at 1,000 Pa and about 80 % at 10 Pa (Smalcerz et al.
    2021).
  - Off-spec Scalmalloy remelted in salt lost most of its Mg, 4.6 to 0.25-0.95 wt % (Becker & Friedrich 2021).

  So a revert-bearing charge of a Mg-, Zn- or Li-bearing composition is a different composition unless the lab tops
  those elements back up. The twin's truth melts the revert part a second time, so it takes these elements twice.
- **Chamber carry-over is real at this scale.** Żrodowski et al. traced Fe in later powders to changeover between
  alloys, and found composition "sensitive to thorough cleaning of the chamber".

### 2.2 Reuse cycles, blends and what limits them

For unfused powder going back into the printer, the literature is mostly AlSi10Mg and 316L, in loops of several
kilograms to 550 kg, nearly always topped up with virgin powder:

- **Aluminum over a few cycles: little changes.** AlSi7Mg0.6 sieved and reused five times without top-up kept its size
  distribution, flow, strength and porosity (Smolina 2022; oxygen not measured). AlSi10Mg held its properties over ten
  jobs without refresh (Weiss 2022, abstract only). Scalmalloy lost a little over four cycles and a 40 % virgin top-up:
  porosity 0.06 to 0.15 %, UTS 565 to 537 MPa (Cordova 2020).
- **Aluminum over months: oxygen and hydrogen, not size.** The one long study followed a 550 kg AlSi10Mg loop for
  30 months (Raza 2021, Fiegl 2021).
  - Oxygen rose from 0.052 to 0.123 wt %, most of it in the first year, and hydrogen from 79 to 128 ppm.
  - The size distribution barely moved (D50 65 to 64 µm).
  - Parts built at the virgin powder's settings went from under 1 % to about 3 % porosity, and UTS fell from 335 to
    285 MPa.

  Liquid aluminum dissolves about 20 times the hydrogen solid aluminum holds, so moisture on the powder comes out as gas
  pores. Drying the powder cut porosity in two studies (Weingarten 2015, Li 2016, both via Fiegl). Time in the machine
  may matter more than the number of cycles.
- **316L, for comparison.** Sieved 316L stays inside ASTM F3184 (O and N at most 0.10 wt %) for 15-30 reuses:
  - Heiden (2019): O 0.067 to about 0.09 wt % over 30 reuses;
  - Delacroix (2022): 0.047 to 0.067 over 15.

  What shows first is coarsening (Heiden: D90 33 to 59 µm) and ferrite (0.3 to 6.8 %), not oxygen. Unsieved powder is
  another matter: one five-reuse study lost UTS 665 to 500 MPa (via Douglas 2022). No source sets a hard cycle limit.
- **Copper: thin.** No reuse study was found for CuCrZr, Cu-Ni, bronze or nickel-aluminum bronze, in LPBF or DED.
  - NASA's GRCop-42 study (12 LPBF builds, topped up to 45-50 % virgin) kept oxygen, tensile and fatigue flat, but most
    batches stopped flowing from the third build (NASA 2022).
  - Spent copper powder's oxide comes off in a 5-20 minute acid etch (Speidel 2022, abstract only).
  - In blown-powder DED, AlSi10Mg overspray coarsened from a d50 under 80 µm to over 100 µm in five cycles (Kiani 2024).
    316L gained oxygen, 0.018 to 0.027 wt % over ten (Terrassa 2018). The twin's `reuse.py` uses that study for
    the Cu campaign's DED; its alloy is 316L.
- **What the standards say.**
  - NASA's MSFC-SPEC-3717 starts aluminum and titanium at **10 builds, 30 days or 500 machine-hours, whichever comes
    first** (non-reactive alloys 30 builds, 60 days or 1,000 h). It sieves and blends after every cycle, and retires a
    whole blend once any part of it reaches the limit.
  - NASA-STD-6030 and SAE AMS7031: reused powder must still meet the virgin specification, and virgin powder may not be
    added to bring it back. NASA-STD-6033: blending does not recertify powder.
  - ISO/ASTM 52907 gives the test methods, with requirements for used powder. ASTM F3456 is only a notation for a
    powder's life.
- **Blends.** Huang (2025) names three strategies: single batch (nothing added), refresh (virgin at a set ratio) and
  top-up (virgin for what was used). A fixed-ratio top-up always leaves a small, heavily degraded fraction in the mix
  (NIST: Das 2020). Lutter-Günther (2018) puts attainable reuse at about 35 cycles (range 1-117). The "typical 20-50 %
  virgin" heard in practice has no authoritative source.

**What this means for the lab.** A composition's lot is 30-440 g and is made once, so it can't be topped up without
atomizing the composition again: single-batch reuse is the strategy. A screening lot sees a few builds, inside every
limit above. An E8 lot reused across plates is the one that could reach MSFC-SPEC-3717's 10 builds or 30 days, so the
lot's record counts both (section 2.5). The acceptance check is the lot's own:

- oxygen (and hydrogen, for aluminum) no more than its first measurement plus a margin; 0.07 wt % is Raza's whole
  30-month rise, so that margin is ours;
- D90 still under the cut's top.

No standard sets an oxygen or hydrogen limit for aluminum powder. Vendors sell AlSi10Mg at 0.10 wt % O (GKN) or 0.20
(Renishaw). The twin's `reuse.py` (about 50 ppm O a build, doubling over twenty) sits inside Raza's drift.

For revert in the atomizer:

- Gaspar et al. (2022) recommend 70:30 primary metal to returns in aluminum die casting. More returns changed the
  chemistry, lowered properties and raised porosity.
- Gas atomizers routinely remelt everything outside their cut in the next batch. Samuel et al. (2024) put the 38-75 µm
  yield at about 35 %, "the remainder ... generally being remelted in a subsequent batch".
- SSAB remelts its coarse fraction; over 40+ batches with 0-30 % recycled powder, Si fell and N rose, while O and C
  held steady (Kazi et al. 2025).

The twin's cap, at most half a charge from revert, sits between these. It is ours.

### 2.3 Cleaning, handling and safety

The rules already in force for metal powder carry over: grounded jars, a vacuum per family, no compressed air, filters
under sand (`notes/waste.md`, `notes/atom_vacuum.md`). Reuse adds:

- **Sieving returns.** NFPA 484's AM chapter (2022 draft; the standard is now NFPA 660, chapter 22) wants:
  - the sieve bonded and grounded, and containers bonded before a transfer;
  - tramp metal removed before sieving;
  - personnel grounded when sieving powder with a minimum ignition energy under 30 mJ.

  The sieve cell's downdraft enclosure is where this happens now.
- **Cleaning revert by hand, never with a powered grinder.** A grinder on an aluminum skull makes exactly the fine
  dust the vacuums exist for. A scraper, a file and a natural-fiber brush in the downdraft enclosure take the dross and
  BN off. The twin books 0.1 h of a person's time a run for it. It happens after the lot, not between its runs: within a
  lot the heel and a failed run's skull stay in the crucible for the next run
  ([section 3.2](#32-in-the-twin-the-revert-switchs-sensitivity)).
- **Condensate stays waste.** The draft says printer condensate "has a documented history of spontaneous chemical
  reactions when disturbed and dispersed in non-inerted atmospheres". Maurer et al. (2024) did sieve and reuse AlSi10Mg
  condensate under argon, but it is not worth the risk for grams a build.
- **Chips are sharp, and Al chip fines are combustible.** Handle them with a chip hook and gloves
  (`safety/sharps-broken-glass.md`) and never blow them clean.
- **Degreasing chips and removing supports.** The cups are turned with alcohol minimum-quantity lubrication
  (`machining.md`), so the chips carry no oil to wash off before they go back. They do have to stay dry, since
  moisture is where an aluminum melt's hydrogen comes from (section 2.2). The wire EDM frees each bar at its foot and at
  the roots of its thin support walls ([`alloy_workflow.md`](alloy_workflow.md)), and the walls come off by hand before
  the bars are rinsed. The walls and the plate's stubs carry the cut's recast layer, with Cu and Zn from the brass
  wire, so they go to the recycler by family, not back into the composition.

### 2.4 Keeping families and compositions apart, and what a mix-up costs

There are two levels:

- **By family (Al, Cu)**, as now: a vacuum, a pail, a crucible, a sieve mesh set, a chip bin and a scrap box each. A Cu
  piece in an Al charge makes a different alloy class; Al fines with iron or copper oxide are a thermite pair; NFPA's
  draft asks that the printer and its collector hold no other alloy's residue.
- **By composition (new with reuse)**: one revert jar per composition, labeled with its design and the runs it came
  from. The crucible's heel is the one path between compositions that reuse doesn't create but can't remove: 2.5 cm³
  of the last melt, about 4.7 % of the next Al charge, unless the crucible is changed or the heel scraped out.

What a mix-up costs: in the twin's vertical runs a lot costs about $500-1,000 all in (charge, consumables and stations;
the Al campaign spent $1.09 M on 2,186 runs in two years) and about a day of the atomizer.

- **Caught:** a mix-up in a melt is dissolved into the alloy, so the ICP-MS check on every revert-bearing lot sees a
  mix-up of a few percent. The cost is one lot.
- **Missed:** a mix-up small enough to pass the tolerance is a biased data point in the campaign's model. That costs
  more, because the optimizer then learns from a composition that wasn't made.
- **Powder mix-ups are harder to see.** Unmelted foreign particles stay discrete, and ICP misses them. Tungsten
  particles at 0.03-0.04 vol % in Ti64 parts read under 0.005 wt % by ICP-OES, and cut elongation from over 10 % to
  2.9 % (Brandão 2017). SEM/EDS quantified 0.5-2.5 wt % (Santecchia 2019). Copper is the pair that matters here:
  - 0.5-5 wt % CuCr1Zr powder in AlSi10Mg cut upright UTS from about 420 to 300 MPa, with brittle fracture, and the
    leftover powder survived the machine maker's cleaning (Alexopoulos 2026);
  - in 316L, Cu particles crack the part from 1 particle-% (Tucker 2025).

  That is why unfused powder goes back only into its own lot, and why NASA-STD-6033 and MSFC-SPEC-3717 keep one material
  per machine, with cleaning that is checked before a change. A composition search can't give each composition its own
  printer. NASA-STD-6033 lets a machine built for simple material changes tailor that rule, and in a machine of
  0.05 m³ or less it allows one lot at a time, which is how the lab's printer runs.

### 2.5 Traceability: what each container records

One small record per container, in the alloy lab's own MongoDB database (not `digital-wetlab`, which the CI user is
scoped to). Files (ICP-MS CSVs, O/N reports, photos) stay where the lab keeps data, and the record points to them by
path and sha256. A revert jar's record:

```json
{
  "_id": "J-AL-000731",
  "kind": "revert",
  "family": "Al",
  "design": "d184488",
  "parents": [{"lot": "L184489", "run": 0}, {"lot": "L184489", "run": 1}],
  "grams": {"heel": 6.4, "oversize": 1.9, "splat": 2.1},
  "melts": 1,
  "checks": [{"kind": "icp-ms", "file": "data/icpms/2026-12-07/L184489.csv", "sha256": "…", "pass": true}],
  "location": {"store": "shuttle 2", "tray": "O", "slot": 117},
  "status": "open",
  "updated": "2026-12-07T22:30:00Z"
}
```

The same shape serves every container:

| Container | `kind` | What its record adds |
|---|---|---|
| A powder lot's jar | `lot` | runs, cut, reuse cycles (`reuse` in the twin), O and PSD after each return |
| A revert jar | `revert` | the runs it came from, grams by kind, how many melts |
| A coarse-cut jar | `coarse` | its parent lot and cut |
| A scrap box per family | `scrap` | the compositions in it, kg, pickup date |
| A chip bin per metal | `chips` | bar heat and lot, kg, dates, where it went |

A container's history is a list of events (filled, taken from, checked, sent out), each with a time, a station and
grams. The twin's own records already carry the same fields: `revert_share` in each lot's QC, the pool per design, and
`reuse` in the lot truth.

## 3. What recycling changes for a composition search

### 3.1 In the arithmetic: lot sizes against production

Revert can only go into a later run of the same composition. The table compares three cases:

- **production**: one composition run many times;
- **the twin's composition searches**: round 6's runs per composition, from 192 event logs;
- **waste.py's schedules**.

In each, a good run puts its revert in the composition's pool and every charge takes up to half its mass from the
pool. A failed run (8 % here; ours) leaves its whole charge for its redo. The parenthesis is the share of production's
saving the campaign gets.

<!-- inloop -->
| Family, what goes back | Back a run (share of the charge) | Production: one composition, many runs | Vertical, BOFN-3 and pKGFN-3 | Vertical, fast | Conventional, BOFN-3 | Conventional, fast |
|---|---|---|---|---|---|---|
| Al, solid revert | 6.6% | 13.5% | 8.2% (61%) | 10.0% (74%) | 8.2% (61%) | 9.9% (74%) |
| Al, solid revert and the coarse cut | 40.7% | 44.7% | 22.9% (51%) | 30.2% (68%) | 22.9% (51%) | 30.0% (67%) |
| Cu, solid revert | 5.9% | 12.9% | 9.8% (76%) | 9.9% (77%) | 11.0% (86%) | 10.3% (80%) |
| Cu, solid revert and the coarse cut | 10.5% | 17.1% | 12.6% (74%) | 12.7% (74%) | 14.5% (84%) | 13.3% (78%) |
<!-- /inloop -->

- The twin's lots are short:
  - every Al lot is two runs;
  - BOFN-3 and pKGFN-3 make one lot per composition;
  - the fast policy re-runs promising compositions, up to 400 runs for one, in 2,520 runs over 840 compositions;
  - Cu lots are mostly three runs, some six or eight.

  So 50-67 % of Al runs and 68-82 % of Cu runs have an earlier run of their composition.
- The failed runs carry the saving in a short lot. With solid revert alone a good run gives back only 6-7 % of its
  charge, but a failed run gives back 95 % and its redo takes half its charge from that.
- **waste.py's schedules are worse than the twin's.** At one a day 360 compositions share 667 runs, so 46 % of runs have
  an earlier run of their composition. At ten a day 4,380 share 6,121, so 28 %. Most compositions there are screened
  once.
  - The splats and drips that can go back are 18 kg a year at one a day (127 kg at ten).
  - The last run's scrap of each composition, sent out, is 19 kg (209 kg).

### 3.2 In the twin: the revert switch's sensitivity

The switch was run for two years on round 6c's grid settings (generous stock, round 6c's and the Dec 4 switches on,
the fast policy), seeds 0 and 1, on the final patch (section 5), 12 runs of about 20 minutes each on this runner:

- the vertical lab with revert off, solid, solid with the coarse cut, and solid with no person between a lot's runs
  (`clean_h` 0);
- the conventional lab with revert off and with the coarse cut.

The summaries are in [`out/recycling/twin_sens_fix/`](../out/recycling/twin_sens_fix/) and the numbers in
[`twin_sens_fix.json`](../out/recycling/twin_sens_fix.json) (`recycling_twin.py sens`). The first grid's 12 runs, on
the patch before the fix (off, solid and coarse in both labs), are folded away under the tables, with their summaries
in [`out/recycling/twin_sens/`](../out/recycling/twin_sens/).

**One run per cell, so an outcome difference (best new alloy, new alloys, builds) is within one trajectory's noise.**
The revert share and the metal per composition are the switch's own bookkeeping and move little between seeds.

<!-- sens -->
**Al**

| Lab, seed | Revert | Runs | Compositions | New metal a composition | Revert share | Saved | Left in pools at the end | Gap between a lot's runs, median | Failed runs (by revert) | Runs on compositions whose open-database liquidus is 70 K+ low | Best new | New alloys | Builds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vertical, 0 | off | 2,186 | 672 | 514 g |  |  |  | 0.0 h | 205 | 86 | 0.663 | 479 | 933 |
| vertical, 0 | solid | 2,293 | 708 | 470 g | 8.1% | $1,859 | 30 kg | 15.1 h | 243 (8) | 169 | 0.654 | 503 | 1,003 |
| vertical, 0 | + coarse cut | 2,421 | 810 | 334 g | 29.3% | $10,669 | 203 kg | 15.2 h | 1,092 (24) | 1,676 | 0.698 | 294 | 550 |
| vertical, 0 | solid, no person between runs | 2,360 | 763 | 436 g | 10.9% | $2,917 | 57 kg | 0.0 h | 485 (16) | 656 | 0.659 | 483 | 897 |
| vertical, 1 | off | 2,431 | 773 | 497 g |  |  |  | 0.0 h | 235 | 173 | 0.737 | 621 | 1,083 |
| vertical, 1 | solid | 3,072 | 958 | 465 g | 8.3% | $3,931 | 36 kg | 15.1 h | 282 (17) | 156 | 0.627 | 657 | 1,229 |
| vertical, 1 | + coarse cut | 2,991 | 929 | 364 g | 28.5% | $10,430 | 220 kg | 15.4 h | 298 (36) | 159 | 0.650 | 714 | 1,261 |
| vertical, 1 | solid, no person between runs | 2,361 | 762 | 450 g | 8.1% | $2,863 | 25 kg | 0.0 h | 214 (9) | 124 | 0.694 | 614 | 1,067 |
| conventional, 0 | off | 450 | 144 | 494 g |  |  |  | 16.8 h | 49 | 48 | 0.559 | 108 | 188 |
| conventional, 0 | + coarse cut | 412 | 123 | 371 g | 29.9% | $1,223 | 31 kg | 18.8 h | 77 (9) | 55 | 0.550 | 78 | 153 |
| conventional, 1 | off | 459 | 148 | 490 g |  |  |  | 16.8 h | 34 | 33 | 0.660 | 114 | 194 |
| conventional, 1 | + coarse cut | 415 | 136 | 350 g | 27.5% | $1,104 | 31 kg | 16.8 h | 48 (2) | 43 | 0.620 | 107 | 172 |

**Cu**

| Lab, seed | Revert | Runs | Compositions | New metal a composition | Revert share | Saved | Left in pools at the end | Gap between a lot's runs, median | Failed runs (by revert) | Runs on compositions whose open-database liquidus is 70 K+ low | Best new | New alloys | Builds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vertical, 0 | off | 1,637 | 527 | 3.85 kg |  |  |  | 0.0 h | 178 | 0 | 0.729 | 280 | 899 |
| vertical, 0 | solid | 1,235 | 382 | 3.67 kg | 8.3% | $13,454 | 143 kg | 14.6 h | 155 (3) | 0 | 0.743 | 220 | 656 |
| vertical, 0 | + coarse cut | 1,106 | 353 | 3.45 kg | 11.1% | $15,506 | 176 kg | 17.8 h | 110 (6) | 0 | 0.744 | 207 | 583 |
| vertical, 0 | solid, no person between runs | 1,357 | 431 | 3.63 kg | 6.9% | $11,633 | 139 kg | 0.0 h | 135 (2) | 0 | 0.736 | 226 | 740 |
| vertical, 1 | off | 1,737 | 556 | 3.87 kg |  |  |  | 0.0 h | 206 | 0 | 0.722 | 325 | 929 |
| vertical, 1 | solid | 1,259 | 394 | 3.64 kg | 8.0% | $12,422 | 144 kg | 15.8 h | 152 (4) | 0 | 0.720 | 229 | 653 |
| vertical, 1 | + coarse cut | 1,179 | 366 | 3.50 kg | 12.4% | $18,602 | 205 kg | 16.6 h | 160 (7) | 0 | 0.721 | 211 | 624 |
| vertical, 1 | solid, no person between runs | 1,691 | 543 | 3.58 kg | 7.4% | $15,865 | 200 kg | 0.0 h | 197 (4) | 0 | 0.732 | 308 | 915 |
| conventional, 0 | off | 146 | 38 | 4.76 kg |  |  |  | 159.6 h | 20 | 0 | 0.428 | 7 | 27 |
| conventional, 0 | + coarse cut | 139 | 40 | 3.75 kg | 13.0% | $2,224 | 20 kg | 159.6 h | 17 (1) | 0 | 0.684 | 8 | 25 |
| conventional, 1 | off | 134 | 39 | 4.26 kg |  |  |  | 159.6 h | 22 | 0 | 0.693 | 5 | 16 |
| conventional, 1 | + coarse cut | 131 | 37 | 3.72 kg | 15.3% | $2,563 | 19 kg | 159.6 h | 15 (0) | 0 | 0.682 | 5 | 18 |
<!-- /sens -->

<details><summary>The first grid's 12 runs, on the patch before the fix (twin_sens.json)</summary>

<!-- sens_first -->
**Al**

| Lab, seed | Revert | Runs | Compositions | New metal a composition | Revert share | Saved | Left in pools at the end | Gap between a lot's runs, median | Failed runs (by revert) | Runs on compositions whose open-database liquidus is 70 K+ low | Best new | New alloys | Builds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vertical, 0 | off | 2,186 | 672 | 514 g |  |  |  | 0.0 h | 205 | 86 | 0.663 | 479 | 933 |
| vertical, 0 | solid | 2,361 | 721 | 475 g | 8.3% | $2,056 | 29 kg | 15.2 h | 240 (9) | 158 | 0.642 | 548 | 1,033 |
| vertical, 0 | + coarse cut | 2,304 | 809 | 321 g | 28.7% | $9,747 | 198 kg | 15.5 h | 1,147 (22) | 1,799 | 0.739 | 265 | 459 |
| vertical, 1 | off | 2,431 | 773 | 497 g |  |  |  | 0.0 h | 235 | 173 | 0.737 | 621 | 1,083 |
| vertical, 1 | solid | 2,793 | 938 | 408 g | 13.4% | $7,218 | 71 kg | 15.2 h | 599 (12) | 1,395 | 0.717 | 610 | 1,042 |
| vertical, 1 | + coarse cut | 2,917 | 943 | 353 g | 27.9% | $11,393 | 220 kg | 15.8 h | 370 (37) | 277 | 0.709 | 718 | 1,250 |
| conventional, 0 | off | 450 | 144 | 494 g |  |  |  | 16.8 h | 49 | 48 | 0.559 | 108 | 188 |
| conventional, 0 | solid | 392 | 123 | 453 g | 10.0% | $425 | 9 kg | 18.8 h | 71 (4) | 79 | 0.527 | 80 | 144 |
| conventional, 0 | + coarse cut | 412 | 123 | 371 g | 29.9% | $1,223 | 31 kg | 18.8 h | 77 (9) | 55 | 0.550 | 78 | 153 |
| conventional, 1 | off | 459 | 148 | 490 g |  |  |  | 16.8 h | 34 | 33 | 0.660 | 114 | 194 |
| conventional, 1 | solid | 422 | 136 | 447 g | 8.9% | $383 | 7 kg | 16.8 h | 55 (3) | 36 | 0.579 | 109 | 169 |
| conventional, 1 | + coarse cut | 427 | 139 | 351 g | 27.7% | $1,262 | 32 kg | 16.8 h | 61 (5) | 91 | 0.574 | 97 | 169 |

**Cu**

| Lab, seed | Revert | Runs | Compositions | New metal a composition | Revert share | Saved | Left in pools at the end | Gap between a lot's runs, median | Failed runs (by revert) | Runs on compositions whose open-database liquidus is 70 K+ low | Best new | New alloys | Builds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vertical, 0 | off | 1,637 | 527 | 3.85 kg |  |  |  | 0.0 h | 178 | 0 | 0.729 | 280 | 899 |
| vertical, 0 | solid | 1,310 | 411 | 3.65 kg | 7.6% | $12,662 | 140 kg | 13.8 h | 147 (2) | 0 | 0.739 | 239 | 701 |
| vertical, 0 | + coarse cut | 1,161 | 373 | 3.43 kg | 11.1% | $16,550 | 184 kg | 14.3 h | 113 (7) | 0 | 0.740 | 186 | 623 |
| vertical, 1 | off | 1,737 | 556 | 3.87 kg |  |  |  | 0.0 h | 206 | 0 | 0.722 | 325 | 929 |
| vertical, 1 | solid | 1,303 | 410 | 3.63 kg | 7.9% | $12,839 | 144 kg | 15.1 h | 148 (5) | 0 | 0.732 | 235 | 680 |
| vertical, 1 | + coarse cut | 1,212 | 398 | 3.33 kg | 11.8% | $18,774 | 234 kg | 16.5 h | 157 (7) | 0 | 0.706 | 206 | 618 |
| conventional, 0 | off | 146 | 38 | 4.76 kg |  |  |  | 159.6 h | 20 | 0 | 0.428 | 7 | 27 |
| conventional, 0 | solid | 137 | 42 | 3.74 kg | 7.5% | $1,291 | 15 kg | 159.6 h | 16 (1) | 0 | 0.684 | 6 | 18 |
| conventional, 0 | + coarse cut | 139 | 40 | 3.75 kg | 13.0% | $2,224 | 20 kg | 159.6 h | 17 (1) | 0 | 0.684 | 8 | 25 |
| conventional, 1 | off | 134 | 39 | 4.26 kg |  |  |  | 159.6 h | 22 | 0 | 0.693 | 5 | 16 |
| conventional, 1 | solid | 135 | 37 | 4.07 kg | 10.1% | $1,809 | 14 kg | 159.6 h | 19 (0) | 0 | 0.682 | 4 | 18 |
| conventional, 1 | + coarse cut | 132 | 40 | 3.54 kg | 13.4% | $2,333 | 21 kg | 159.6 h | 17 (0) | 0 | 0.682 | 5 | 17 |
<!-- /sens_first -->

</details>

"New metal a composition" is the metal bought for the campaign's charges over the compositions it atomized. "Left in
pools at the end" is revert of compositions never made again, which goes out as scrap. "Failed runs" are the
atomizer's, with the revert's own extra failures (its oxide films: 5 % at a full revert charge, ours) in parentheses.
The next column counts runs on compositions whose open-database liquidus is at least 70 K under the truth's. The lab
sets a melt by the open database's liquidus unless a Thermo-Calc node has run for that composition, and in these runs
the failures follow these compositions: such a melt is set too cold, its primary formers don't all dissolve, and the
truth's failure chance is about 0.6.

What the runs show:

- **The switch off repeats the first grid exactly.** Both vertical seeds give the same two-year event log on the final
  patch as on the first (`ab5c8d622ba6` and `8ec85c07887c`), and so do both conventional seeds (`cd74a10af4bf` and
  `6e5e11362ffb`).
- **The shares hold.** In the vertical lab, solid revert is 8.1-10.9 % of the Al charges and 6.9-8.3 % of the Cu
  charges; with the coarse cut it is 28.5-29.3 % and 11.1-12.4 %. In the conventional lab the coarse cut gives
  27.5-29.9 % and 13.0-15.3 % (solid alone, in the first grid: 8.9-10.0 % and 7.5-10.1 %). That is close to the
  arithmetic of section 3.1 (Al 8-10 %, Cu 10-11 %; with the coarse cut Al 23-30 %, Cu 13-15 %). The first grid's
  highest, 13.4 % of the Al charges, was its seed 1 solid run, whose many failed runs each gave back a whole charge. On
  the final patch that run stayed out of the too-cold melts and came to 8.3 %.
- **New metal per composition atomized falls 6-15 % for Al and 5-8 % for Cu with solid revert,** and 27-35 % and 10 %
  with the coarse cut. Over two years the vertical lab saves $1,900-10,700 of Al and $11,600-18,600 of Cu, and the
  conventional lab $1,100-1,200 and $2,200-2,600 with the coarse cut.
- **About half of the revert made is never used: 45-64 % of it in the vertical lab** (Al 25-220 kg, Cu 139-205 kg)
  and 43-63 % in the conventional lab is
  still in a pool at the end, because that composition was never made again. It goes out as scrap by family, as
  before. This is the composition search's limit on in-loop reuse, seen directly.
- **The cost is time: a person between runs.**
  - With a person cleaning revert between a lot's runs (solid, and the coarse cut), the median gap between a lot's runs
    is 15-18 h, against 0 h with the switch off, and 26-38 % of gaps are over a day (3-4 % off).
  - Copper atomizes only on Fridays and Saturdays. In all four of those runs the Cu campaign made 25-32 % fewer runs,
    27-35 % fewer builds and 21-35 % fewer new alloys, and spent 22-32 % less. Its best new alloy moved by 0.015 at
    most, within noise.
  - **With no person between runs (`clean_h` 0) the gaps are the switch-off runs' again** (median 0 h, 4-5 % over a
    day). Seed 1's Cu campaign made 3 % fewer runs than with the switch off.
  - Seed 0's made 17 % fewer, for another reason. Its Al search went into the too-cold melts (next bullet), and every
    failed run's redo needs a new cup. The Al campaign's charge work grew from 3,765 to 6,353 hours of the day-shift
    staff and the shop, which it shares with the Cu campaign, and the Cu campaign's fell from 2,689 to 1,873 hours.
    That is the likely cause; one run can't prove it.
  - So the design keeps the person out of the lot. And the day-shift staff and the shop the campaigns share are what
    the Cu campaign is likely to run short of whenever the Al campaign's failures rise.
  - The Al campaign, two runs a lot on four days a week, made 5-26 % more runs with a person between runs. Its best
    new alloy came out lower in all three seed 1 runs with revert on (0.627-0.694 against 0.737), as it did in both
    of the first grid's, and within 0.01 of the switch-off run's or higher in seed 0's. One seed can't say whether that
    is the switch.
- **The detour into too-cold melts.** The vertical lab's Al search sometimes spends most of its second year on Mn-Cr-Zr
  compositions whose open-database liquidus is about 180 K under the truth's, and half those runs fail.
  - Every run starts there (60-70 % of the first 90 days' runs), and the switch-off runs leave and stay out (86 and
    173 runs on such compositions).
  - On the final patch, seed 0 with the coarse cut stayed (1,676 such runs; 1,092 of its 2,421 runs failed), and so,
    partly, did seed 0 with no person between runs (656; 485 failed).
  - In the first grid it was seed 0 with the coarse cut and seed 1 with solid revert (1,799 and 1,395). On the final
    patch that seed 1 run stayed out (156), so the search's path matters, not the switch alone.
  - Counting both grids, 4 of the 10 vertical revert-on runs went there. That compares with none of the 2 switch-off
    runs here, and 1 of PR #427's 32 fast-policy logs (`r6_vertical_parallel_fast_reorder` seed 0: 1,510 such runs;
    BOFN-3 goes there in all 16 of its seeds).
  - The revert doesn't make those melts colder: at the right temperature the mix's liquidus is the design's, and set
    too cold the failure chance is already at the truth's ceiling (checked on the truth). Each seed's runs share their
    start, so they aren't independent. Four of ten is suggestive, not evidence that the switch steers the search
    there; it needs PR #427's grid with more seeds.
- **The conventional lab barely notices the time,** because its lots already wait: with the switch off the median gap
  between a lot's runs is 17 h for Al and a week for Cu, and the coarse cut leaves it there (17-19 h).
  - Its Al campaign still made 8-10 % fewer runs and 11-19 % fewer builds with the coarse cut. Its best new alloy came
    out lower in both seeds (by 0.01 and 0.04), as in all four of the first grid's revert-on runs (by 0.01-0.09).
  - Its revert-bearing lots' chemistry check goes to BYU's ICP-MS, which the twin gives a 10-day turnaround (the
    vertical lab's in-house one: a day). That is the likeliest cause, but I didn't isolate it.
  - Its Cu campaign makes 131-146 runs in two years and tests 5-8 compositions, so its outcomes say little either way.

### 3.3 Feed bought per composition, money and time

<!-- money -->
| A year | One a day | Ten a day |
|---|---|---|
| Revert back into charges (kg) | 18 | 127 |
| ... worth, as base metal and additions (low) | $716-4,330 | $5,200-31,451 |
| Unfused screening powder back into lots (kg) | 2 | 26 |
| Al chips (kg) | 53 | 638 |
| ... sold as turnings | $15-38 | $185-453 |
| ... worth as base metal ($40-406/kg) | $2,129-21,611 | $25,539-259,223 |
| Cu chips (kg) | 176 | 2,113 |
| ... sold as No. 1 copper | $1,647-1,841 | $19,756-22,080 |
| ... worth as C10100 base metal ($42-90/kg) | $7,399-15,854 | $88,741-190,160 |
| Last runs' revert, sent out as scrap (kg) | 19 | 209 |
| Brass EDM wire (kg) | 51 | 622 |
| ... sold | $314-390 | $3,826-4,747 |
<!-- /money -->

- **Feed per composition.** In the twin's vertical fast-policy runs an Al composition takes about 3.1-3.3 runs of
  158 g, 497-514 g of new metal, and a Cu composition 3.1 runs of 1.24 kg, about 3.85-3.87 kg.
  - Solid revert takes 30-80 g off the Al figure and 180-300 g off the Cu.
  - Adding the coarse cut takes 135-180 g off the Al figure and 375-400 g off the Cu.

  The figures are from the final patch's vertical runs, seeds 0 and 1;
  [section 3.2](#32-in-the-twin-the-revert-switchs-sensitivity) has all the runs. About half of the revert made is
  never used, so the lab collects two to three times the revert it uses.
- **Money.** In-loop revert is worth $700-4,300 a year at one a day and $5,200-31,000 at ten, as base metal. That is a
  lower bound: some designs carry master alloys at $1,500/kg (Ce), $32,000/kg (Er) or $235,000/kg (Sc) in the twin's
  catalog, and for those a gram of revert is worth far more.
  - The checks: an in-house ICP-MS run, plus about $100-200 a lot for O and N outside if every revert-bearing lot gets
    one. At one a day that is comparable to what the revert saves, so **check O and N on a sample of lots, not every
    one**.
- **Time.** About 0.1 h of a person's time a run to clean revert, and 0.1 h of ICP-MS a lot. The coarse cut adds a
  0.75 h sieving step before each run that takes it. The person's step is the one that matters: between back-to-back
  runs it waits for the day shift ([section 3.2](#32-in-the-twin-the-revert-switchs-sensitivity)), so it belongs after
  the lot, not between its runs.

## 4. The floor

<!-- floor -->
| What | Where | Cost | Why |
|---|---|---|---|
| A revert jar per composition with an open lot (skull, splats, oversize, drips) | the jar store (trays N and O), beside the composition's powder lot; the arm moves it like any jar | none: the lab's own jars (a 250 mL jar holds a failed Cu charge, about 140 cm3) | a bin at the atomizer would gather many compositions' metal in one place; the jar store already tracks each jar |
| Cleaning the revert after a lot: dross and BN off the skull, splats lifted | the sieve cell's downdraft enclosure, by hand (scraper, file, natural-fiber brush); within a lot the heel and a failed run's skull stay in the crucible, so no one stands between runs | about $100 of hand tools (ours) | no powered grinder: it would make fine Al dust; a person between runs costs the lot a day-shift wait in the twin (notes/recycling.md section 3.2) |
| Unfused LPBF powder back into its lot | the sieve cell, as now (63 um for Al), then the arm tumbles the lot's jar | none | the twin already reuses it; this only stops discarding the screening leftovers |
| Scrap by family: each composition's last revert, specimens, failed parts, plates | a jar per family in the jar store until about a kilogram, then a lidded box per family at the dock | about $50 (ours) | sold by family through BYU Physical Facilities (notes/waste.md) |
| Chips back to the supplier | the machining cell's two lidded chip bins (one per metal, already drawn) | none; the quote asks for take-back (machining.md item 5) | about 8 L of chips a day at ten a day: a 150 L bin fills in two to three weeks |
| Optional pilot: chip pucks as base metal | a 20 t shop press with a 20 mm die (Palimaka 2020: 500 MPa is 157 kN), on the machining cell's open floor; not placed until the pilot is agreed | about $1,000-3,000 (ours) | 4N-5N Al chips are worth $141-406/kg as base metal and $0.3-0.7 as turnings |
| Not recommended: a chip briquetter | none | $18,600-25,000 (marketplace units) | the smallest are rated 20-100 kg/h; the lab makes 1.7 kg of Al and 5.8 kg of Cu chips a day at ten a day |
<!-- /floor -->

Nothing here is placed on the floor, so `setup_lab.py fit`, `safety_other.py` and `point_of_use.py` have nothing new to
check. `setup_lab.py fit` was run on this branch anyway (4 min 42 s). Its result matches the committed
`out/tray_plan.json`, including the two known findings documented in `notes/lab_r15.md` since round 14: the rePowder in
the aisle, and the repowder / sieve_cell dock check.

- **The issue asked about a revert bin at the atomizer.** One bin would gather every composition's metal at the
  rePowder. A jar per composition in the jar store keeps each composition apart, and the store already tracks, labels
  and moves jars. A failed Cu charge (about 140 cm³) fits a 250 mL jar.
- **A sieve-and-blend station for powder reuse** is the sieve cell as it is. It sieves at 63 µm already, and blending a
  few grams of return into a 30-440 g lot is a few turns of the jar by the arm.
- **Chip briquetting: none.** The smallest industrial briquetters are rated 20-100 kg/h (RUF, WEIMA) and cost
  $18,600-25,000 even as marketplace units. The cell makes about 7.5 kg (8 L) of chips a day at ten a day, which fills one of its
  150 L bins in two to three weeks. If the lab wants the chips back as base metal, the smaller step is a pilot:
  - Palimąka (2020) recovered 88 % of Al chips pressed at 500 MPa, against 57 % at 170 MPa. On a 20 mm die, 500 MPa is
    157 kN, which a 20 t shop press gives.
  - The catch is volume: a puck at 1.6 g/cm³ fills the crucible 1.7 times faster than solid metal, and the 225 cm³
    crucible's fill is already what sets a charge.

## 5. The twin: a proposal for PR #427

The issue asks for a reuse parameter without changing the twin's defaults; work that belongs on PR #427 comes as a
proposal for that PR. [`out/recycling/twin_revert_427.patch`](../out/recycling/twin_revert_427.patch) applies cleanly
to PR #427's head `8abda27` (`git apply`). It contains:

- **`twin/revert.py`**, the revert switch (`opts['revert']`), off unless a run asks for it:
  - Each campaign keeps a revert pool per design. A run's heel, oversize, splats and a failed run's skull and blob go in
    after cleaning (recovered 85-95 %), and so does the coarse cut if asked (`"coarse"`).
  - A later charge of the same design takes up to half its mass from the pool, and its bill is that much less.
  - The plan buys a lot's metal less the revert it expects; a shortfall is bought on the spot.
  - A revert-bearing charge is the mix of the design and the pool's true composition, melted again by the truth, so the
    volatile elements go twice.
  - What a cold melt leaves undissolved (the truth's `undissolved`: Zr, Mn, Cr in Al; Nb, Ti, Cr, Fe in Cu) stays in the
    crucible. A failed run's skull and blob carry the charge's whole composition, and a good run's heel gains those
    grams (`revert.comps`).
  - It adds oxygen in proportion to the revert share, and an extra failure chance from its own random stream.
  - It adds a person's cleaning time, a sieving step for the coarse cut, and an ICP-MS check on the lot.
- **Hooks in `twin/round6b.py`** (`Campaign6b._do_powder`): the plan, the take, the redo, the QC step and a
  `revert_report()`.
- **`twin/bench6.py`**: the run id gets a `rev-…` suffix. The row gets a `revert` block when the switch is on, and a
  `metal` block for every run: item 5's two numbers (`revert.metal_report`, section 6). They are read from records
  the campaign keeps anyway, and nothing is drawn.
- **`twin/like6.py` and `twin/tables6.py`**: the round 6 page (`out/twin6/tables6.md`) gets a few lines on metal,
  the two numbers per arm, averaged over the seeds. They appear only once an arm's rows carry the `metal` block, so
  the committed `like6.json` still gives the committed page, byte for byte.
- **`twin/tests/test_revert.py`**, 9 tests: parsing, the run's mass balance, the pool's ledger, the effects' own
  random stream, a cold melt's undissolved formers staying in the pool, the metal report's arithmetic on a stand-in
  campaign, and the report's lines.

**A fix after the first grid started.** The first version of the patch (the one at `bbaa358`, which the first 12-run
grid ran, folded away in section 3.2) took every kind of revert at the run's `composition`. When a melt is set too cold, the twin's truth
leaves the undissolved primary formers out of that composition, as the powder doesn't carry them, so the pool came out
leaner in Zr, Mn and Cr than the metal in the crucible really was. The fix (`comps`) keeps those grams in the skull and
the heel. It changes nothing for a melt set hot enough, and for one set too cold it doesn't move the run's failure odds
(the truth's failure curve is already at its ceiling, about 0.61, there). The final grid (section 3.2) shows what it
changes. The switch-off runs are the first grid's exactly. A run with revert on goes its own way from its first
too-cold melt, since a pool's new composition changes every later charge and so the search's path. The shares and the
costs hold, and the first grid's seed 1 solid run, which went into the too-cold melts, stayed out of them on the final
patch.

**The switch off leaves a run unchanged.** A 45-day vertical, fast, seed-0 run gives the same event-log sha256
(`464dcc432a75`) on PR #427's tree and on the patched tree with the switch off, at each version of the patch: the one
the first grid ran, the fix, and the final one with the metal report. The same run with the coarse cut gives
`a158d69a6d3e` on all three: no melt in those 45 days was set too cold, and the metal report only reads. With the patch
applied as the first grid ran it, the twin's own tests pass: `test_revert`, `test_round6b`, `test_round6c`,
`test_round6` and `test_twin`, 79 passed in 19 min 38 s. On the final patch they pass again with `test_like6` added:
85 passed (`test_revert` 9, `test_like6` 3, `test_round6b` 19, `test_round6c` 14, `test_round6` 23, `test_twin` 17),
the files side by side, the longest in 6 min 24 s. Its three warnings are torch's and BoTorch's, not the patch's.

Four things for PR #427 to consider beyond the patch:

1. **An experiment entry**, so the grid can carry it. For example, `revert` with `none`, `solid` and `coarse` on the
   main grid's settings, at 2 years and 4+ seeds, since one seed can't separate the outcome changes from noise.
2. **The charge bill ignores the machining chips.** `supply.charge_bill` buys a charge's mass, but the cups come from
   bar at 44 % yield (`machining.py`). The bar bought is 2.3 times the cups' metal. For 4N-5N Al that is the largest
   single cost recycling can touch.
3. **The Cu charge is rod in the twin and cups in `machining.py`.** One of them should change. Rod pieces have no
   chips, but the cups are what hold the alloying additions.
4. **No person between a lot's runs.** The switch's `clean_h` puts a person between back-to-back runs, which
   costs the lot a day-shift wait (section 3.2). A better model, and the lab's procedure, is that within a lot the heel
   and a failed run's skull are remelted where they are, in the crucible, and the rest is cleaned after the lot for the
   composition's later lots. `clean_h` 0 is the bound on that, and its runs (section 3.2) close the gaps again.

## 6. A sustainability measure, kept small

Recycling can be one of the lab's own measures, beside speed and cost, without changing what the lab is for. Two
numbers a campaign do it. The twin reports both for every run, and its round 6 page lists them per arm (section 5).
Both come from records the lab already keeps.

- **A. New metal per composition tested** (kg). This is the metal bought for the campaign's charges, divided by the
  compositions that reached a tested part. It has two bases:
  - the charges' new metal, which is what the twin buys;
  - the bar the cups are cut from, which is what the lab buys. The cups are 44 % of the bar; the rest is chips
    (`machining.py`).

  Lower is better. The loop lowers it, and so would chips pressed back in as base metal.
- **B. The share of that metal that ends in a tested part.** This is the alloy fused into the tested builds over the
  metal bought: 12 g a screening build and 70 g an E8 plate, and for Cu a DED deposit's powder fed times its catchment,
  about 0.6 kg (the twin's figures). Its inverse is the lab's *buy-to-test* ratio, the counterpart of a production
  part's buy-to-fly.

**How each is measured**, from the containers of section 2.5 and the records the lab keeps now:

- the metal bought: the bar heats received (kg), and each run's charge record (grams charged, grams taken from the
  composition's revert jar);
- the compositions tested: the test records (a design with at least one tested specimen);
- the metal in tested parts: the build records. The 12 g and 70 g are the twin's assumptions. Weighing each build's
  parts after the EDM cut would make the figure measured.

**Why not "the fraction of metal bought that ends in a tested part or goes back into the loop"**, as the issue
suggested? Metal that goes back into the loop is counted again when it later ends in a part or goes round again. So
that fraction rewards metal going round more often, and it can pass 100 %. Here the loop counts as the metal it saves
from being bought: A falls and B rises, and each gram counts once. The loop's own size is reported beside the two
numbers, as the revert share of the charges (the twin's revert report, section 3.2).

<!-- metrics -->
| A year | Until issue 542 | The loop as designed | ... and the chips pressed back in (pilot) |
|---|---|---|---|
| **A**, new metal a composition tested, one a day | 0.65 kg (1.46 kg) | 0.59 kg (1.33 kg) | 0.59 kg (0.63 kg) |
| **A**, new metal a composition tested, ten a day | 0.62 kg (1.39 kg) | 0.58 kg (1.32 kg) | 0.58 kg (0.62 kg) |
| **B**, its share in a tested part, one a day | 2.9% (1.3%); 34:1 (78:1) | 3.2% (1.4%); 31:1 (71:1) | 3.2% (3.0%); 31:1 (34:1) |
| **B**, its share in a tested part, ten a day | 3.1% (1.4%); 32:1 (73:1) | 3.3% (1.4%); 31:1 (69:1) | 3.3% (3.0%); 31:1 (33:1) |
<!-- /metrics -->

That table is for `waste.py`'s two years. Each cell gives the charges' basis first and the bar's in parentheses.
"The loop as designed" is the revert of section 3.1: 18 kg a year at one a day and 127 kg at ten, with the bar it
saves. "Chips pressed back in" is the optional pilot, at Palimąka's 88 % recovery.

<!-- twinmetrics -->
| Lab | Revert | Seeds | Al: A | Al: B (buy-to-test) | Al: revert share | Cu: A | Cu: B (buy-to-test) | Cu: revert share |
|---|---|---|---|---|---|---|---|---|
| vertical | off | 2 | 0.62-0.72 kg | 2.8-3.2 % (32-35:1) |  | 6.63-7.25 kg | 8.8-9.7 % (10-11:1) |  |
| vertical | solid | 2 | 0.66-0.67 kg | 2.9-3.1 % (32-35:1) | 8.1-8.3 % | 6.27-6.38 kg | 9.8 % (10:1) | 8.0-8.3 % |
| vertical | + coarse cut | 2 | 0.47-0.92 kg | 2.3-4.1 % (24-44:1) | 28.5-29.3 % | 5.89-6.07 kg | 10.2-10.6 % (9-10:1) | 11.1-12.4 % |
| vertical | solid, no person between runs | 2 | 0.56-0.69 kg | 3.0-3.4 % (29-33:1) | 8.1-10.9 % | 6.30-6.93 kg | 8.9-9.5 % (10-11:1) | 6.9-7.4 % |
| conventional | off | 2 | 0.63-0.65 kg | 3.0-3.1 % (33-34:1) |  | 25.86-33.23 kg | 4.2-4.4 % (23-24:1) |  |
| conventional | + coarse cut | 2 | 0.43-0.58 kg | 3.8-4.1 % (24-26:1) | 27.5-29.9 % | 18.73-27.52 kg | 4.5-7.1 % (14-22:1) | 13.0-15.3 % |
<!-- /twinmetrics -->

That table is the twin's two-year runs of section 3.2: for each lab and revert setting, the two seeds' range. A is on
the charges' basis; on the bar's it is 2.26 times that.

- **The twin's Al is close to `waste.py`'s years.** With the switch off or with solid revert, the vertical lab's Al
  campaign buys 0.56-0.72 kg of charge metal per composition tested (`waste.py`: 0.58-0.65 kg), and 2.8-3.4 % of it
  ends in a tested part (`waste.py`: 2.9-3.3 %).
- **Cu takes ten times the metal per composition and puts three times the share in parts.** A Cu charge is 1.24 kg
  against Al's 158 g, and a little over half the Cu compositions atomized reach a test, so A is 6.3-7.2 kg (14-16 kg of
  bar). A DED deposit puts about 0.6 kg in the tested part where a screening build puts 12 g, so B is 9-11 %, a
  buy-to-test ratio of about 10:1. That is inside the 12:1-25:1 buy-to-fly of conventionally made aircraft parts.
- **A moves more with the search's path than with recycling.** Solid revert cuts the new metal per composition
  *atomized* by 6-15 % (section 3.2). Per composition *tested*, A moves by -10 % to +10 % for Al, because the share of
  atomized compositions that reach a test varies from 63 % to 81 % between runs.
  - The coarse cut's seed 0 run, whose search spent its second year on melts set too cold, has the highest Al figure
    of all (0.92 kg): half its runs failed, and only 36 % of its compositions reached a test.
  - For Cu, where that share holds at 52-59 %, A falls 4-19 % with revert on.
  - So a campaign's A says as much about its failures and its funnel as about its recycling. Read it beside the revert
    share, which is the loop's own number.
- **The conventional lab's Cu shows what A measures.** It atomizes 37-40 Cu compositions in two years and tests 5-8
  of them. So it buys 26-33 kg of new metal per Cu composition tested with the switch off (19-28 kg with the coarse
  cut), four to five times the vertical lab's. Its Al figures are the vertical lab's (A 0.43-0.65 kg, B 3.0-4.1 %). For
  metal per composition, testing more of what the lab makes counts for more than any recycling step, and A shows it.

**Against what is published:**

<!-- published -->
| Number | What | Figure | Source |
|---|---|---|---|
| A: metal per composition | Ames Lab's smallest gas atomizer, one charge | 2-2.5 kg of Al (pilot scale 10-12 kg) | `ames_psd` |
| A: metal per composition | conventional gas or plasma atomization | tens of kilograms | `amazemet2025` |
| A: metal per composition | NIST's lab ultrasonic atomizer | under 1 kg | `nist_ua2025` |
| A: metal per composition | an atomization service for R&D | from 50 g | `amazemet2025` |
| B: buy-to-fly (the share in the part) | aircraft components made conventionally | 12:1-25:1 (4-8 % in the part) | `gisario2019` |
| B: buy-to-fly (the share in the part) | one bracket, CNC | 7.3:1 (14 %) | `sargioti2026` |
| B: buy-to-fly (the share in the part) | the same bracket, LPBF | 1.2:1 (83 %) | `sargioti2026` |
<!-- /published -->

What the numbers say:

- **A: a fraction of a conventional route's metal per composition.** The lab buys about 0.6 kg of charge metal
  (1.3-1.5 kg of bar) per composition tested. A conventional route to an AM alloy atomizes a lot per composition, and
  the smallest charge of Ames Lab's experimental gas atomizer is 2-2.5 kg of aluminum (10-12 kg at pilot scale). So
  per composition the lab needs about 2-20 times less metal than one charge of a conventional atomizer, and more
  than that against the tens of kilograms commercial atomization takes. A small atomizer is the reason, not
  recycling. Within the lab, the loop as designed takes 9 % off A. Chips pressed back in would halve the bar figure,
  more than every other recycling step together.
- **B: a sample maker, not a part maker.** About 3 % of the charges' metal (1.3-1.4 % of the bar) ends in a tested
  part, a buy-to-test ratio of 31-34:1 on the charges (69-78:1 on the bar). Conventionally made aircraft parts run
  12:1-25:1. One bracket was 7.3:1 machined against 1.2:1 by laser powder-bed fusion. In a composition search the
  tested parts are small (12 g), most of each composition's powder is kept or melted again, and 56 % of the bar is
  chips. So B mostly says where the metal goes, and the chips are where it can move most.
- **The comparisons are loose, and that is the literature's gap, not a finding.** Buy-to-fly is measured on parts of
  kilograms made many times. Nothing found reports the metal used per composition in conventional alloy development,
  beyond what an atomizer's charge implies. Both comparisons are ours.

## Where the literature is thin, and which numbers are ours

- **Ultrasonic atomization of aluminum scrap or chips: no paper found.** Recycled-feed oxygen, hydrogen and Mg data
  exist for Al bronze (Müller 2023), 316L and Ti only. AMAZEMET's own claim that the rePowder takes "failed printouts,
  unused powder, scrap" is a vendor's.
- **Revert limits** rest on one die-casting study (Gaspar 2022, 70:30). There is nothing quantitative for copper
  foundries or for a 150 g lab melt. The twin's cap of half a charge is ours.
- **Crucible life, carry-over between compositions and sieve-mesh life** are vendor rules of thumb. Nothing is specific
  to the rePowder, and no changeover cleaning has been validated for an atomizer.
- **Powder reuse:**
  - no reuse study exists for the lab's copper alloys (CuCrZr, Cu-Ni, bronze, nickel-aluminum bronze), in LPBF or DED;
  - for aluminum, nothing on A20X or 6061, and long-term oxygen and hydrogen drift is documented for one industrial
    loop only (Raza 2021);
  - nobody has studied reusing a single sub-kilogram batch; the data come from loops of kilograms to 550 kg, mostly
    topped up;
  - no standard sets an oxygen or hydrogen limit for aluminum powder, and virgin top-up fractions are anecdotal;
  - several items were read as abstracts only; the sources mark them.
- **Build plates:** "30 resurfacings" is one vendor blog's figure; no maker publishes removal per cycle.
- **Prices:** scrap is a yard board on one day; powder, briquetter and wire prices are vendor, marketplace or forum
  numbers. Only USGS, Test Metals and the university price list are dated and transparent.
- **The sustainability measure (section 6):**
  - nothing found reports the metal used per composition in conventional alloy development; the comparison with an
    atomizer's smallest charge is ours;
  - buy-to-fly is published for production parts of kilograms, made many times, not for test specimens;
  - what counts as metal "in a tested part" is assumed, and the lab's own models disagree. The twin fuses 12 g a
    screening build and 70 g an E8 plate. `waste.py` puts about 4 g and 60 g in the specimens themselves, the rest
    being supports and contours. On `waste.py`'s figures B halves, to 1.5-1.7 % of the charges' metal. Weighing the
    specimens after the EDM cut would settle it.
- **Ours, not measured:**
  - every mass not from the twin or `waste.py`, including the printer's few grams of oversize, condensate and
    supports;
  - the cut shares' size distribution;
  - the failure rate in the in-loop model (8 %);
  - the oxygen margins, the recovery fractions and the cleaning times;
  - the floor costs.

## Sources

<!-- sources -->
- `twin_yield`: PR #427 at 8abda27, twin/instruments/atomize_yield.py: a good run's rest (charge x (1 - usable)) is the heel (2.5 cm3 of melt in the 225 cm3 crucible, plus a dross skin of 1.0 % of the charge for Al and 0.5 % for Cu, at most 0.6 of the rest), then 30 % oversize, 35 % splat, 10 % filter fines and 25 % unaccounted; a failed run leaves its charge as a skull (70 %) and a blob (30 %)
- `twin_builds`: PR #427 at 8abda27, twin/campaign.py: a 55 mm screening kit spreads about 30 g and fuses 12 g; a 170 mm E8 plate 440 g and 70 g; DED: preplaced 20 g, a small blown-powder deposit 450 g, a large one 1,000 g in the vertical lab (2,000 g at Mines)
- `twin_reuse`: PR #427 at 8abda27, twin/instruments/reuse.py: unfused LPBF powder comes back sieved at 85-95 %; a 45 um AlSi10Mg powder gains about 50 ppm O a build, half again over ten builds and double over about twenty; DED overspray: 65 % swept back, sieved to the cut
- `twin_lots`: out/recycling/twin_lots.json: PR #427's committed event logs (out/twin6/events, round 6, 730 days, 16 seeds an arm): runs, lots and compositions per campaign
- `waste`: waste.py (out/waste_model.json): the finale's year (667 runs, 360 alloys atomized) and PR #332's R11 (6,121 runs, 4,380 atomized); amounts per unit of work, most assumed
- `machining`: machining.py (out/machining.json): a cup and plug from 94 mm of 20 mm bar: 79.5 g Al or 263 g Cu for 35.2 or 116.8 g of parts, 44 % yield; 4 pairs a run; half the runs Al (assumed)
- `rePowder`: [V] AMAZEMET rePowder (amazemet.com/repowder): 'failed printouts, unused powder, scrap or waste powder from other processes' turned back into powder, 'up to 80 %' usable, from 'any feedstock form, even in small quantities'
- `zrodowski2021`: [PR] Zrodowski et al., Materials 14:2541 (2021), doi:10.3390/ma14102541: ultrasonic atomization of scrap-like feedstock (a 304 bolt, jewelry); Zn in a gold alloy 2.42 -> 0.90 wt %, Mn evaporated; Fe carried over between alloys; composition 'sensitive to thorough cleaning of the chamber'
- `muller2023`: [Conf] Muller et al., IOP Conf. Ser. MSE 1296:012036 (2023), doi:10.1088/1757-899X/1296/1/012036: uncleaned CuAl10Ni5Fe5 grinding chips in a rePowder (graphite crucible, 1,300 C, 40 kHz): 77 % powder, the rest slag; O 0.0727 % in the chips, 0.0125 % in the powder
- `ciftcli2025`: [Conf] Ciftcli ... Zrodowski, J. Jpn. Soc. Powder Powder Metall. 72 Suppl. S729 (2025), doi:10.2497/jjspm.15E-SIS13-03: Ti chips plasma-melted then atomized at 40 kHz, about 220 ppm O picked up, under 600 ppm in all
- `samuel2024`: [PR] Samuel, Mullis, Borman, Chem. Eng. Sci. 295:120205 (2024), doi:10.1016/j.ces.2024.120205: gas atomization's 38-75 um yield is about 35 %, 'the remainder ... generally being remelted in a subsequent batch'
- `kazi2025`: [PR, abstract] Kazi et al., Metall. Res. Technol. 122:606 (2025), doi:10.1051/metal/2025082: SSAB remelts its coarse fraction; over 40+ batches with 0-30 % recycled powder Si was lost and N rose, O and C stable
- `gaspar2022`: [PR] Gaspar et al., Arch. Foundry Eng. 22(1):69 (2022), doi:10.24425/afe.2022.140219: die-cast returns 20-75 % of the poured mass; more returns changed the chemistry, lowered properties and raised porosity; 70:30 primary to returns recommended
- `puga2009`: [PR] Puga et al., J. Mater. Process. Technol. 209:5195 (2009), doi:10.1016/j.jmatprotec.2009.03.007: loose Al swarf 0.25 kg/dm3; under 60 % recovered in a static crucible (the melt 'cannot break the aluminium oxide envelope'), about 85 % with induction stirring, about 90 % optimized
- `palimaka2020`: [PR] Palimaka, Arch. Foundry Eng. 20(4):91 (2020), doi:10.24425/afe.2020.133353: Al chips compacted at 170-720 MPa (to 1.63 g/cm3): 57 % recovered at 170 MPa, 88 % at 500 MPa; at the lowest pressure the metal did not coalesce
- `en13920`: [Std] EN 13920 via Capuzzi & Timelli, Metals 8:249 (2018), doi:10.3390/met8040249: single-alloy turnings at least 90 % metal yield (average 95.3 %), mixed turnings 84 %
- `becker2021`: [PR] Becker & Friedrich, ERZMETALL 74(4):222 (2021): off-spec Scalmalloy powder remelted in salt, over 85 % metal yield, Mg 4.6 -> 0.25-0.95 wt %
- `smalcerz2021`: [PR] Smalcerz et al., Materials 14:6641 (2021), doi:10.3390/ma14216641: Al-6.3Zn in a vacuum induction furnace lost about 18 % of its Zn at 1,000 Pa and about 80 % at 10 Pa
- `raza2021`: [PR] Raza, Fiegl et al., Mater. Des. 198:109358 (2021), doi:10.1016/j.matdes.2020.109358: one 550 kg AlSi10Mg loop (nitrogen, 100 um sieve, continuous top-up) over 30 months: O 0.052 -> 0.123 wt % (mostly in year 1), H 79 -> 128 ppm, D50 65 -> 64 um; the oxide grew from 4 to 38 nm, spatter's to 125 nm
- `fiegl2021`: [PR] Fiegl, Franke, Raza et al., Mater. Des. 212:110176 (2021), doi:10.1016/j.matdes.2021.110176: parts from Raza 2021's loop at the virgin powder's settings: porosity under 1 -> about 3 %, UTS 335 -> 285 MPa, YS 222 -> 191 MPa, elongation 3.3 -> 2.9 %; liquid Al dissolves about 20 times the H of solid Al. Its Table 2 gives the loop's powder O and H as in Raza 2021 (0.052 -> 0.123 %, 79 -> 128 ppm, read here from the PDF); the parts' own O (0.060 -> 0.070 %) and H (about 20 ppm either way) barely moved. The authors put the larger gas pores down to the reused powder's thicker oxide layer (pore nuclei, more laser energy taken up) and the strength loss mostly to oxide inclusions, not the pores
- `drying`: [PR] Weingarten et al., J. Mater. Process. Technol. 221:112 (2015), doi:10.1016/j.jmatprotec.2015.02.013, and Li et al., Addit. Manuf. 10:10 (2016), doi:10.1016/j.addma.2016.01.003 (both via Fiegl 2021): drying AlSi10Mg powder cut part porosity, 0.5 -> 0.2-0.4 % and 3 -> 1 %
- `smolina2022`: [PR] Smolina et al., Materials 15:5019 (2022), doi:10.3390/ma15145019: AlSi7Mg0.6, 5 cycles, no top-up, 75 um double sieve: PSD, flow, UTS (390-400 MPa) and porosity unchanged; O not measured
- `weiss2022`: [PR, abstract] Weiss et al., JOM 74:1188 (2022), doi:10.1007/s11837-021-05080-4: AlSi10Mg, 10 jobs without refresh; properties held
- `cordova2020`: [PR] Cordova, Bor et al., Addit. Manuf. 36:101625 (2020), doi:10.1016/j.addma.2020.101625: Scalmalloy, 4 cycles then 40 % virgin: porosity 0.06 -> 0.15 %, UTS 565 -> 537 MPa
- `heiden2019`: [PR] Heiden et al., Addit. Manuf. 25:84 (2019), doi:10.1016/j.addma.2018.10.019: 316L, 30 reuses, 75 um sieve: O 0.067 -> about 0.09 wt % (inside F3184), D90 33 -> 59 um, ferrite 0.3 -> 6.8 %; density 98.7 -> 97.7 %, UTS about 595 -> 584 MPa
- `delacroix2022`: [PR, abstract] Delacroix et al., Addit. Manuf. 50:102553 (2022), doi:10.1016/j.addma.2021.102553: 316L, 15 reuses, no top-up: O 0.047 -> 0.067 wt %; tensile unchanged
- `douglas2022`: [PR] Douglas et al., Adv. Eng. Mater. 24:2200596 (2022), doi:10.1002/adem.202200596: a review of 316L reuse; N shows no trend; one 5-reuse study without sieving lost UTS 665 -> 500 MPa
- `terrassa2018`: [PR] Terrassa, Haley, MacDonald, Schoenung, Powder Technol. 338:819 (2018), doi:10.1016/j.powtec.2018.07.065: 316L (not copper) in blown-powder DED, 10 cycles, no virgin: O 0.018 -> 0.027 wt %, density above 99.7 %, compressive YS 474 -> 426 MPa
- `nasa_grcop2022`: [Gov] Barnes, Boothe, Schrader et al., NASA MSFC MPFR-22-008 (2022), ntrs.nasa.gov/citations/20220008611: GRCop-42 LPBF, 12 builds topped up to 45-50 % virgin: most batches would not flow from build 3; O varied up to 0.041 wt % with no trend; tensile and LCF flat
- `speidel2022`: [PR, abstract] Speidel et al., Addit. Manuf. 52:102711 (2022), doi:10.1016/j.addma.2022.102711: a 5-20 min acid etch strips spent Cu powder's oxide
- `kiani2024`: [PR] Kiani et al., Powders 3:28 (2024), doi:10.3390/powders3010003: AlSi10Mg in DED, 5 cycles, no virgin: d50 from under 80 to over 100 um; UTS 329 -> 303 MPa after the first reuse, then steady
- `huang2025`: [PR] Huang et al., Metals 15:181 (2025), doi:10.3390/met15020181: three strategies, single batch (nothing added), refresh (virgin at a set ratio) and top-up (virgin for what was used)
- `das2020`: [Gov] Das, Weaver, Moylan, Donmez, NIST AMS 100-38 (2020), doi:10.6028/NIST.AMS.100-38: topping up at a fixed ratio always leaves a small, heavily degraded fraction in the mix
- `lutter2018`: [PR, abstract] Lutter-Gunther et al., Prod. Eng. 12:377 (2018), doi:10.1007/s11740-018-0790-7: about 35 reuse cycles attainable (range 1-117), a consumption model checked on three machines
- `msfc3717`: [Std] NASA MSFC-SPEC-3717 (2017): powder at its reuse limit must still meet the virgin spec; sieve and blend after every cycle; once any part of a blend reaches the limit the blend leaves production; starting limits for Ti and Al 500 h, 30 days or 10 builds (non-reactive 1,000 h, 60 days, 30 builds); one alloy per machine
- `nasa6030`: [Std] NASA-STD-6030 (2021), read here from the PDF: [AMR-39] (p. 84) requires a reuse protocol; item d, feedstock at the reuse limit still meets the original specification; item f, a blend whose reused portion reaches the limit leaves part production; item i, virgin feedstock or other additions may not be added to bring a reused feedstock back into specification
- `nasa6033`: [Std] NASA-STD-6033 (2021, revalidated 2026-01-07), read here from the PDF: [EFCR-5] a powder machine is dedicated to a single material, tailored for machines built for simple changes; [EFCR-6] one feedstock lot at a time in a machine of 0.05 m3 or less; documented, verified cleaning before a new lot or material (4.3.3.3); blending 'does not constitute a recertification' ([EFCR-9])
- `ams7031`: [Std] SAE AMS7031 (2022): powder prepared for reuse to it is meant to conform to its originating virgin specification (the scope on SAE's page; the standard itself is paywalled)
- `iso52907`: [Std] ISO/ASTM 52907:2019 (confirmed 2025): methods for traceability, sampling, PSD, chemistry, density, flow, contamination and storage, with requirements for used metallic powders
- `f3456`: [Std] ASTM F3456-22: a notation for describing a powder's life; excludes specifications, recycling strategy and blending
- `f3184`: [Std] ASTM F3184-16 (316L by PBF): O and N at most 0.10 wt % each (via Douglas 2022)
- `al_o_vendor`: [V] GKN's AlSi10Mg powder O <= 0.10 wt %; Renishaw's AlSi10Mg-0403 O and N < 0.20 wt %; no standard found sets O or H for Al powder (Rezaei et al., Appl. Sci. 16:6822 (2026): virgin AlSi10Mg about 0.05 wt % O, long-reused 0.06-0.12)
- `grcop_vendor`: [V] 3D Systems' GRCop-42 data sheet, citing NASA: O < 500 ppm, target < 250 ppm
- `msesupplies2026`: [V] MSE Supplies (Tucson, AZ), list prices in Dec 2026: O, N or H $157.95 each a sample; ICP-OES full scan $472.95; minimum order $250
- `brandao2017`: [PR] Brandao et al., Materials 10:522 (2017), doi:10.3390/ma10050522: W particles left from an earlier build in Ti64 parts (0.03-0.04 vol %), missed by ICP-OES (< 0.005 wt %); elongation 2.9 % against over 10 %
- `santecchia2019`: [PR] Santecchia et al., Materials 12:2342 (2019), doi:10.3390/ma12152342: SEM/EDS quantified 0.5-2.5 wt % cross-contamination in AM powders; the foreign particles start cracks
- `tucker2025`: [PR] Tucker, Deillon, Forner, Bambach, Prog. Addit. Manuf. 10:809 (2025), doi:10.1007/s40964-024-00674-1: CuCr1Zr particles in 316L crack it from 1 particle-% (liquid-metal embrittlement); 1 wt % Cu proposed as a limit
- `alexopoulos2026`: [PR] Alexopoulos et al., Materials 19:3367 (2026), doi:10.3390/ma19163367: 0.5-5 wt % CuCr1Zr in AlSi10Mg cut upright UTS from about 420 to 300 MPa, with brittle fracture; leftover powder survived the machine maker's cleaning
- `maurer2024`: [PR] Maurer, Jacob, Bahre, Powders 3:154 (2024), doi:10.3390/powders3020010: argon-shielded 75 um sieving of AlSi10Mg condensate: 57 % passed (95 % for virgin powder); parts 99.7 % dense
- `bohm2020`: [PR] Bohm, Werz, Weihe, Metals 10:1222 (2020), doi:10.3390/met10091222: powder and plate are generally the same alloy; AlSi10Mg on Al99.8 is diluted over the first 500-1,500 um
- `materialise2024`: [V] Materialise blog (27 Feb 2024): a build plate about $1,000; resurfacing $150-300 a time; 'most companies have to replace plates after resurfacing them 30 times'
- `kintek`: [V] crucible makers' FAQs (KINTEK): one crucible per metal, never switched between Al and Cu; 20-60 heats for clay-graphite
- `nfpa484`: [Std, draft] NFPA 484 (now NFPA 660, 2025, chapter 22), its AM chapter in the 2022 first draft: sieves bonded and grounded, containers bonded before transfer, no compressed air, Class II Group E vacuums, natural-fiber brushes; confirm the printer and dust collector hold no other alloy's residue ('iron oxide with Al is a thermite risk')
- `cfr279`: [Std] 40 CFR 279: used oil, containers labeled 'Used Oil', in good condition (279.22)
- `epa14888`: [Gov] EPA RO 14888: 'non-agglomerated ... powders would not meet the definition of scrap metal'
- `testmetals2026`: [V] Test Metals (Aurora, CO), schedule from 1 Jan 2026: spark-OES or XRF chemistry $85 an Al or Cu alloy, +$45 to melt down chips or powder; O $70, N $70, O+N $100 (ASTM E1019/E1447); H subcontracted
- `umontana2025`: [V] University of Montana, from 1 Oct 2025: ICP-MS $43.75-50 a sample (external), nitric microwave digestion $26
- `meltvalue2026`: [T] MeltValue, US yard ranges on 7 Dec 2026 ($/lb): No. 1 copper 4.24-4.74, yellow brass 2.79-3.46, clean Al extrusion 0.82-1.07, Al turnings 0.13-0.32
- `usgs2026`: [Gov] USGS Mineral Commodity Summaries 2026, 2025 averages: Al ingot 180 c/lb, Cu cathode 490 c/lb
- `briquetter`: [V] RUF's smallest briquetter (RAP) 20-100 kg/h, WEIMA's compact presses from 40 kg/h, no list prices; marketplace hydraulic units $18,600-25,000
- `ames_psd`: [Gov] Ames Laboratory, Powder Synthesis and Development, FAQ (ameslab.gov, read 8 Dec 2026): the experimental-scale gas atomizer's charge is 2-2.5 kg of Al (4-5 kg of Ni), the pilot scale's 10-12 kg (20-25 kg); a custom alloy is priced for the whole batch even if one size cut is wanted, and the charge 'will not result in an equal amount of powder in your desired size range'
- `nist_ua2025`: [Gov] NIST, Ultrasonic Atomizer (nist.gov, created 28 Aug 2025): a lab-scale system that 'requires less than a kilogram of feedstock' against conventional large-scale gas atomization, to support alloy development for AM
- `amazemet2025`: [T] 3D Printing Industry, 22 Jul 2025: AMAZEMET's atomization service 'starting at just 50 grams'; conventional gas or plasma atomization 'typically require feedstock quantities in the tens of kilograms'
- `gisario2019`: [PR] Gisario, Kazarian, Martina, Mehrpouya, J. Manuf. Syst. 53:124 (2019), doi:10.1016/j.jmsy.2019.08.005 (read in the authors' preprint): the buy-to-fly ratio (raw material bought over the finished part's mass) of conventionally made aircraft components is 12:1-25:1
- `sargioti2026`: [PR] Sargioti, Karaxi, Azar, Koumoulos, Appl. Sci. 16:1360 (2026), doi:10.3390/app16031360: one aerospace bracket, 7.3:1 by CNC machining and 1.2:1 by LPBF
<!-- /sources -->
