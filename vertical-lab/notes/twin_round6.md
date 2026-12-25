> [!WARNING]
> **WARNING: weak acquisition search.** The BO planners built on this code do not optimize their acquisition function. They score a short random list of designs (at most about 384) and take the best. Treat results from these planners as provisional, and do not copy this search into new work. Replacement: https://github.com/vertical-cloud-lab/byu-vcl/issues/591

# Digital twin, round 6: money tracked, the used market, crucibles, the HPC at scale (the engine and the grid)

Sterling, on PR 405 (2026-11-27 17:46 UTC): "Twin round 6. Branch from this PR's head … This job builds and validates
the engine and the grid. Don't run the full grid here." Six changes: money isn't limited for either lab, it's tracked;
used equipment from the real market (issue 424); pre-coated crucibles modelled explicitly; far more HPC candidates
than 4×; BOFN and pKGFN rows that reproduce on any CPU; copper's optimizers without the cap on blend screens. Every
sensitivity is run with BOFN and pKGFN as well as the cheap policies. Everything else is round 5's
([`twin_round5.md`](twin_round5.md)).

This round's first job built the engine and the grid and checked them; it made no row itself. The grid runs in
compute slices afterwards (section 8): tier 1's 192 rows were made on Actions on 2026-11-28 and 29, and are now the
baseline, `arms_pre` (section 13). Everything here is simulated: synthetic truths, simulated instruments, assumed
prices, capacities, lead times and schedules.

**Round 6b (section 12).** Sterling's Dec 4 notes (PR 427, 2026-12-05) changed the engine after tier 1: failures
with a redo-or-stop routine, a literature search before each campaign's first experiment, EBSD as its own 70°
set-up, noise where it was missing, and a limit on how far ahead a lab books. The grid now runs with all five;
tier 1's rows are kept as the experiment `arms_pre`, and tier 1b (the same runs with the notes) is planned.
**Section 13** folds tier 1 as the baseline and writes round 6 up so far, from tier 1's rows.

**Round 6c (section 14).** Sterling answered round 6's six decisions on 2026-12-05 (PR 427), and this job built them
in, piloted them, checked them and re-cut the plans. Nothing was dispatched.

* **Model changes.** Three answers are switches of `twin/round6c.py`, on for the grid:
  * used equipment bought by a trade-off of price and days, the days weighed by what binds, with duds and collection
    priced in, on a refreshed market;
  * heteroscedastic noise;
  * metal never waited for, with its extra stock priced by an experiment of its own (`nostock`).
* **Grid changes.** No stopping rule: the grid runs five years and is read at two, three and five, and a decade run
  (ten years, 12 seeds) answers how long each lab takes to come within 5, 2 and 1 % of the oracle's best. T3 stays.
  Buying plates and hBN nozzles before day 0 is a sensitivity.
* **The pilot** (14.7) confirms no metal waits in either lab, and that a two-year run is exactly a five-year run's
  first two years. It also found that argon, the atomizer's plates, the crucibles and the hBN nozzles still run out,
  more often than before.
* **The cost** (14.9-14.10): the grid's five years are 1,463 CPU-hours in 9 waves. The decade's automated networks
  are 20-21 waves each, so four ways to cut it are offered.

**Round 6d (section 15).** Sterling answered round 6c's three decisions on 2026-12-09 (PR 427). This job built the
first in, piloted and checked it, and re-cut the plans. Nothing was dispatched or submitted.

* **The consumables never run out** (switch `consum`, 15.1): argon, the atomizer's plates, the crucibles, the hBN
  nozzles and the BN spray are stocked the way metal is, their opening stock on the shelf at t = 0. Every row tracks
  their use, stock, orders, money and waits beside metal's. With `consum` off the engine is round 6c's, to the event.
* **The pilot** (15.2): nothing waited, metal or consumable, in either lab at two, three or five years. The extra
  stock is mostly copper's plates and nozzles: $0.9-1.3M more bought by two years in the automated lab. Seed 1's
  aluminium fell into a cold-melt trap of the heuristic's own; with `consum` on 2 of 4 seeds did, with it off none.
* **`pre60` is moot** (15.3) and has left the grid; tier 2 is 480 runs.
* **The decade** (15.4): `decade.json` on Actions beside the grid. The automated lab's two network plans go to BYU's
  supercomputer, with what they need written up; nothing was submitted.
* **The checks** (15.5) pass on the final twin tree `895a2d7`, every plan is re-cut on it, and the commands to run
  are in 15.6.

**Round 6e (section 16).** Sterling answered round 6d's three decisions the same day (PR 427). This job built all
three in, piloted and checked them, re-wrote round 6c's GP reference and re-cut every plan. Nothing was dispatched or
submitted.

* **The consumables sized from each lab's own use** (16.1): each one's planning rate is the most its campaign used in
  any 52 weeks of every run measured with its own policy, never above the full rate, or 1.5 times its recent rate when
  that is higher (metal's margin). They still never run out and are still tracked. The automated lab opens with
  $0.72M of them with the heuristic and funnel ($1.01-1.05M with the networks) instead of $1.73M, the conventional
  lab with $75k instead of $186k.
* **`nocons`** (16.2): the grid with the consumables allowed to run out, 96 runs in tier 2, paired by seed.
* **The lab learns from cold melts** (switch `cold`, 16.3): a failed run it reads as a freeze raises the melt of that
  alloy, and of alloys like it, to at least 75 K above the melt that froze, never above the furnace's 1,300 degC.
  Seed 1's aluminum trap is gone: 6 % of its runs failed in 400 days instead of 56 %, and no seed of four fell in.
* **The pilot** (16.4): nothing waited, metal or consumable, in either lab at two, three or five years, with either
  sizing. Sizing from the lab's own use, the automated lab bought $154-210k less of aluminum's consumables and
  $349-544k less of copper's by each readout, and did the same work.
* **The checks** (16.5) pass on the final twin tree `4080d34`, every plan is re-cut on it, and the commands to run are
  in 16.6. Issue 551's SAASBO branch merges onto it without conflicts (16.7).

**Round 6f (section 17).** Sterling asked for four changes the same day (PR 427): GPs learn from every result,
SAASBO joins the grid, suggestion time costs simulated time, and the heavy arms go to BYU's supercomputer. This job
built all four, piloted and checked them, re-wrote round 6c's GP reference and re-cut every plan. Nothing was
dispatched or submitted.

* **Every GP keeps all its rows** (switch `uncap`, 17.1). The 600-row cap had frozen each GP for good at its first
  fit past the cap. With `uncap` and `think` off, the engine is round 6e's, to the GP state.
* **The timing study first** (17.2): 119 rows in PR 552's record, at n = 600-2,000 in both campaigns' inputs. At
  2,000 rows a MAP fit takes about 17 minutes on the reference machine, a NUTS chain 4.6 hours and a network
  decision 0.5-2 minutes. A network run's memory grows as its rows squared.
* **Suggestion time is simulated time** (switch `think`, 17.3). Each fit, chain and acquisition is charged its time
  on one core of an EPYC 9V74 (by the laws fitted to the timings, not the clock), and the lab's next actions wait for
  it. SAASBO's GP becomes the default GP once a suggestion would take more than **0.5 h**, about a quarter of the
  atomizer's aluminum run. The automated lab's aluminum gets there at about 898 rows in year four; the conventional
  lab's never does in five years. `saas_max` runs 0.25 h and 1 h (17.4).
* **SAASBO and GP-BO join the grid** at 16 seeds and five years (`saas`, PR 552 merged). BOFN-SAAS runs in the
  conventional lab only: the automated lab's would take about 1,900 CPU-hours a run (17.5).
* **What it costs** (17.6). Uncapped, the automated lab's five-year runs take about:

  | Arm | CPU-hours a run | Hours the lab waits for suggestions | Capped, the same |
  |---|---|---|---|
  | GP-BO | 37 | 34 | 1.3 |
  | SAASBO | 175 | 172 | 50 |
  | BOFN | 726 | 704 | 20 |
  | pKGFN | 1,005 | 983 | 24 |

  Nearly all of a run's CPU goes to its GPs, and the same hours are what the simulated lab waits. The conventional
  lab's arms wait at most 11 hours in five years (BOFN-SAAS 105).
* **A memory leak in SAASBO, fixed** (17.7): each NUTS chain kept about 220 MB of JAX's compiled programs. A
  five-year run would have needed about 300 GB.
* **The pilot** (17.8): at a lowered threshold, the automated lab's SAASBO switched when the law said it would and
  carried on with the default GP, and the conventional lab's SAASBO waited 0.24 hours in two years. The NUTS chains
  took 1.02-1.07 times the law's charge.
* **The checks** (17.9) pass on the final twin tree `619127a`, with round 6c's GP reference re-written on round 6f's engine. Every
  plan is re-cut on it, and the commands to run are in 17.11. All 87 tests of round 6's and 6f's suites pass on
  it, and a check outside the tests forces suggestions past the hour and a checkpoint with one pending.
* **Where it runs** (17.10). Every GP arm of the automated lab and every SAAS arm go to ORC, 8 plans and about 62,000
  CPU-hours. The rest stays on Actions, 7 plans and about 540 CPU-hours. The two network decade plans are about
  85,000-109,000 CPU-hours each and can't run as cut; 17.12 has the options, which are Sterling's call.

**Round 6g (section 18).** Sterling watched the Dec 18 video (issue 577) and asked why the automated and the
conventional lab come out about the same on aluminum, for a fix to whatever the twin gets wrong, and for the right
comparison (PR 427, 2026-12-18). This job diagnosed it from the existing rows, fixed two mis-settings of the network
policies, built a conventional planner from published practice, piloted the 2 × 2 of lab by planner, and cut its
plans. Nothing was dispatched.

* **Why aluminum ties** (18.1):
  * the video has no AI: both labs run the heuristic;
  * before about day 180 both labs make aluminum powder on BYU's one shared atomizer (90-95 % busy), and the automated
    lab already uses every outside route the conventional lab uses, as much;
  * T3 (0.747) is one step from a published alloy (Al-Mn-Cr-Zr with 1 wt % less Mn);
  * the heuristic stalls at about 0.78 in both labs, so five times the alloys buy nothing on T3.
* **Two mis-settings of the networks, fixed** (18.2, 18.3). In the conventional lab they printed 20-22 % of the
  aluminum designs they made powder of. A candidate a network chose could be forgotten by the HPC stream while its
  powder waited, and came back with no simulation (switch `keepsim`). And the network set the atomizer for each new
  composition from a GP that can't predict yield, so 64 of 80 lots were under the 30 g a print needs (switch
  `atomstd`: the standard settings unless the GP is confident of better ones).
* **Why the heuristic beat the networks** (18.3): those two, and days, not alloys. To T3 the networks needed 8-12.5
  new alloys against the heuristic's 31.5. Their GPs are not the problem: downstream they fit fairly to well, and they
  rank what they tested as the lab measured it.
* **The heuristic audit and the conventional planner** (18.4). The heuristic reads nothing of the truth on aluminum
  (copper's funnel does: its proxy has the truth's coefficients), but no person decides: in the automated lab it
  starts 8 new compositions a week (up to 27). The new `expert` planner works from the known systems, one factor at a
  time, with a CALPHAD screen. It chooses at most 4 at the weekly meeting and spends 4 researcher-hours on each
  (sources in 18.4). Decision windows move aluminum's T3 by less than the seeds do.
* **The 2 × 2 and the pilots** (18.5). Two-year pilots, 2-6 seeds an arm. With both fixes the conventional lab's pKGFN
  reached aluminum's T3 in 6 of 6 seeds (median day 258) and within 5 % of the oracle's best in 5 of 6; the expert
  reached T3 in 2 of 6 in the conventional lab and 4 of 6 in the automated one. On copper the expert reached T3 in 5 of
  6 in the automated lab and 0 of 6 in the conventional one. So far aluminum looks bound by search (the AI's share) and
  copper by throughput (automation's); the automated lab's AI cell has only tier 1's older-engine rows.
* **The comparison to lead with** (18.7): the automated lab with pKGFN against the conventional lab with the expert,
  on days and money to each metal's hardest target and to within 5 % of the oracle's best, with the 2 × 2 behind it.
  Drop cost per alloy and alloys tested from the close.
* **The plans** (18.6), on twin tree `b44b98b`: `r6g_arms` (64 runs, Actions), `r6g_arms_orc` (the automated lab's
  networks uncapped, 32 runs, about 27,700 CPU-hours on ORC), `r6g_arms_cap` (the same capped, the fallback, about
  52 h on Actions) and `r6g_sens` (224 runs, Actions).

**In short (tier 1).**

Everything below is simulated, and every number from the grid is **tier 1's** (twin tree `e3d828c`, every Dec 4
switch off, the queue without an end), to be replaced by tier 1b's.

* **The round.** Money is tracked, not limited, for both labs; used equipment comes from a survey of real listings;
  pre-coated crucibles are modelled; the HPC stream runs at 64x; BOFN and pKGFN rows reproduce on any CPU; copper's
  optimizers screen blends without a cap (sections 1-7). Sterling's Dec 4 notes are five switches, on for the rest of
  the grid (section 12).
* **Tier 1** (192 runs: both labs, three policies, two stock rules, 16 seeds, two years) ran on Actions and is now the
  baseline, `arms_pre` (13.1).
* **What tier 1 got wrong: its queues had no end.** 380 of 384 campaign runs booked work after day 730, the latest on
  day 77,219, and each booking was paid when made, at its future price: one copper run came to $60.6M ($60.7M with
  its scale-up stages). Late fees are 0-5 % of a campaign's money, but the automated lab's copper spending with BOFN
  and pKGFN shouldn't be read (12.5, 13.2). Tier 1b's queue rule bounds it when the stock is on hand (bookings ended
  2-44 days after the year in the Dec 4 pilot); lean runs still booked 139-300 days past it, waiting for metal (12.6,
  13.4). Nothing else bounds spending except capacity, the gate, the limit on new lots, people's decisions and stock
  (13.3).
* **Like with like.** With the same policy in both labs, the conventional lab took 1.0-1.7x as long to the first two
  targets when both were stocked, and 1.1-1.9x when both ordered as they went (at least 2.4x for copper's halfway
  target with the funnel). Both stocked, the automated lab isn't clearly faster to either campaign's first two targets
  with any policy (every interval starts below 1); it is clearly faster only to the third: aluminium's with BOFN and
  pKGFN (1.9-2.1x) and copper's, which the conventional lab reaches in at most 3 of 16 seeds (13.6).
* **Money, to day 730.** The automated lab spent $5.8-5.9M of the lab's own money (mostly $4.2M of equipment) and
  $2.0-4.7M on its campaigns; the conventional lab $0.18-0.24M and $0.20-0.50M. Per new alloy tested, with fixed costs
  from the day each item is online: automated $3.9-20k (aluminium) and $7.9-105k (copper), conventional $5.8-51k and
  $39-54k (13.6).
* **What binds.** The atomizer in both labs (all but the conventional lab's lean BOFN and pKGFN arms), and the
  partners' sessions for copper's deposits: Utah's MX-Lab and Mines' X2 in every conventional arm, and Utah's MX-Lab
  in the automated lab until its own is online. In the automated lab also its own MX-Lab (BOFN and pKGFN), its
  operators (BOFN and pKGFN, stocked) and, with the funnel, copper's immersion tanks and Ames's atomization sessions.
  Neither lab ever waits for money, and neither ever stops, because nothing tells it to (13.6, 13.7).
* **New in this write-up:** round 6's targets, with a third (T3) to confirm (13.5); a supply limit as a switch, off
  (13.4); a purchasing look-back (13.8); one replay seed for both labs and both campaigns (13.9); copper's result as a
  finding about the model (13.10); and Sterling's standards, with where round 6 shows each (13.11).

## 1. Money tracked, not limited

Every rule that stopped spending is gone, in both labs and for every policy (`twin/round6.py` `GATES_REMOVED`, each
with where it lived):

| Rule removed | Where it was |
|---|---|
| the budget: an action dearer than the money left was refused | `Campaign.submit3` |
| the spending plan (round 5 had already set it to the whole budget) | `Campaign.submit3`, `Campaign.plan` |
| round 4's reserve for the coming week's standing partner slots | `Campaign4.reserve` |
| round 5's money kept for the work in progress: a new composition waited until the lots already made could be paid through their next steps | `Campaign5.wip_reserve` |
| the stock heuristic's three money rules (no item stocked beyond the days the money lasts; never the money kept for work in progress; stock at most 20 % of the money left) | `Campaign5._reorder` |
| the run loop: a campaign with no money was not asked, and after a refusal the rest of a decision's actions were held back | `Twin5.run_async` |
| the policies' check that money is left for a new design ($1,500 aluminium, $3,000 copper) | `policies2.Base2.can_start_new` |
| BOFN's and pKGFN's cap on copper's blend screens (a quarter of the money spent plus $2,500) | `net3.Net3._screen_share_ok` |

What still limits work is what limits it in a lab (`GATES_KEPT`): stations, robots, people and their hours, a
crucible for each atomizer run, stock and its lead times, decision windows and sign-offs (round 5), and round 4's
WIP limit before the first fabrication step (it counts lots against two weeks of that step's capacity, not dollars).

**Tracked instead.** Every dollar a campaign spends is booked with a category as it is spent (`Campaign6.charge`,
`_route`): stock ordered into the stores, consumables (the lab's own stations' fees and each action's supplies),
partners and services (partners' sessions, BYU core facilities, outside services), and the scale-up stages after
discovery (a line of their own, as in rounds 4-5). The lab's own money is booked on a cash basis
(`Twin6._spend_events`): capital bought new, capital bought used (with any refurbishment), the facility (the space's
fit-out, then each item's service contract, utilities and floor space from the day it is online) and labour (the fixed
staff from day 0, and hands-on hours at the student rate). A test checks that the categories add up to the ledger,
dollar for dollar. Each row reports:

* cumulative spend by week for each campaign and for the lab, by category (`r6.spend`);
* spend to each target, campaign money alone and with the lab's fixed costs shared 2 : 1 between the campaigns as
  round 5's budgets were (`campaigns.<k>.spend_to_target`);
* per new alloy tested, without and with fixed costs (`campaigns.<k>.per_alloy`).

Round 5's budgets stay in the rows as a reference line (`reference_usd`), not a limit. All the money is still there at
t = 0, the facility is ready between day 60 and day 100 (drawn per seed), and equipment is ordered on day 0 and
installed once the space is ready.

## 2. Used equipment from the market

The engine reads the per-station summary of issue 424's survey, `out/twin6/market/summary.csv`, written by that
branch's `twin/market6.py` (`round6.load_market`, `used_params`, `build_schedule6`). For each station the survey
lists, its own numbers replace round 5's stand-ins field by field: whether a used market exists and is cheaper than
new (`used_ok`, replacing round 5's `USED_OK`), the delivered price as a fraction of new (`price_frac`), the lead from
BYU's purchase order to the unit on site and its spread (`lead_w`, `lead_sigma`), the chance a unit arrives faulty or
needs refurbishment (`p_fault`), the refurbishment's time, spread and cost (`refurb_w`, `refurb_sigma`,
`refurb_frac`), and the extra commissioning a used unit needs (`extra_com_w`). A field the survey leaves empty keeps
round 5's number. The survey writes a row for each station and, for a station that is several machines (the
machining cell, the prep line), one for each machine too; only the station's own row is read, since it already
combines its machines. Round 5's rule then decides: buy used when that saves at least 14 expected days against the
space's readiness, with the fault risk priced in. Every row records where its numbers came from
(`r6.used.source`) and the summary's sha256 (`r6.used.file_sha256`), so rows made before and after the file lands
can't be mixed by accident.

**The survey landed (PR 429, merged here on 2026-11-27) and is wired in.** Its per-station summary,
[`out/twin6/market/summary.csv`](../out/twin6/market/summary.csv), comes from 1,181 listings on LabX, Machinio,
Machineseeker, Exapro, GovDeals, AllSurplus, Public Surplus, DOTmed, Federal Equipment and Marshall Scientific
([its README](../out/twin6/market/README.md)). eBay, BidSpotter, EquipNet and Surplus Record blocked or challenged
the survey's browser, so they're not in it. Every row of the grid records the file's sha256 (`51ba653a…`).

**One fix was needed to read it.** A station bought partly used is on site when its last part is. The survey gives
that lead as `lead_w_with_new_parts`: the later of the used parts' lead (`lead_w`) and the new parts' lead. The
engine read `lead_w` alone. That would have had the doser on site in 2 weeks while its carousel, bought new, takes
14, and the machining cell in 3 while its baths, dryer and integration take 20. The same applied to the floor unit,
the mobile units, the ICP-MS, the sieve cell and the VHX. The engine now reads `lead_w_with_new_parts` where the survey
gives it, as the survey's own `market6.used_params` does. A test checks that the two readers agree on all eight
numbers and `used_ok` for every station the lab builds
(`test_engine_reads_the_committed_survey_as_market6_does`).

**What it changes** ([`out/twin6/checks/used_market.md`](../out/twin6/checks/used_market.md), the 16 seeds' build-out
both ways, made by `checks/used_market.py`):

* **Two stations are bought used: the EDM and the Instron frame**, in every seed. A used unit saves 32 and 21.5
  expected days, at 20 % and 12 % of the new price delivered, against round 5's stand-in of 45 %. Each arrives
  faulty in some seeds (the EDM in 5 of 16, the Instron in 2), at 31 % and 29 % odds from the listings' mix of
  conditions.
* **The environmental chamber and the nanoindenter are now bought new.** Round 5's stand-ins bought both used. The
  survey found 4 and 3 listings, too few to count on (`thin`), so they arrive after their 16-week leads.
* **Every other station with a real market saves fewer than 14 expected days**, round 5's threshold, so it's bought
  new. Most of these have leads of 8-12 weeks that the space's readiness (day 60-100) hides. The rest are partly
  used and wait for their new parts anyway.
* **The cell is integrated on the same day in all 16 seeds** (median day 201), and the last station is online on
  the same day (median 247). Capital is $4.68M rather than $4.66M (medians).

**Stations the lab buys with no used market it would buy from** (`round6.no_used_market()`; every row records each
station's verdict in `r6.used.stations`):

| Station | Survey's verdict | Listings |
|---|---|---|
| Plastometrex PLX-Benchtop (PIP) | none: made since 2019, no used unit found | 0 |
| KLA iMicro nanoindenter | thin | 3 |
| Instron 3119-608 environmental chamber | thin | 4 |
| Makera Carvera desktop CNC | none | 0 |
| Aconity3D AconityMIDI+ LPBF | none like for like (82 other LPBF machines listed) | 82 |
| InssTek MX-Lab DED | none like for like | 4 |
| Kardex Shuttle XP 500 | thin: common in Europe, prices on request, almost none in the US | 35 |
| EBSD detector | thin | 2 |
| AZtecOne EDS for the TM4000 | thin | 1 |
| Cameras, UPSs | not surveyed: commodity, bought new | 0 |

The fit-out (`services`) is building work, and the conventional lab buys nothing: it works with the equipment it
has. Its stations are in the survey for the economics only.

## 3. Pre-coated crucibles

Round 5 derived the automated atomizer's cycle (about 2.2 h per aluminium composition) assuming spare pre-coated
crucibles: each is out of service about 14-16 h for its clean, BN respray and overnight dry, so a 2-3 h cycle needs
6-8 per alloy family in rotation, and with one per family the lab manages about one run a day. Round 6 models them
(`CRUCIBLES`, `CruciblePool`, `ResourceAtom6`):

* **How many.** The automated lab: as many as keep the atomizer at its cycle, (run + 15 h) / run rounded up: 8 for
  aluminium (2.2 h) and 6 for copper (3.4 h). The conventional lab: 3 a family (two attended starts a day and a
  spare). Both start with one a family, what the lab has now.
* **Bought at t = 0**, after BYU's two-week purchase order, at a lead drawn per seed and family (a 21-day median, a
  geometric spread of 1.8), paid on delivery as a stores order.
* **Price and lead** (stand-ins until a vendor quotes for the rePOWDER's own geometry; `CRUCIBLE_SOURCE`): no vendor
  sells a factory BN-coated graphite crucible of this size, and AMAZEMET's spares have no public price or lead time.
  A stock graphite bottom-pour crucible of about 200 mL with its sealing rod is $198 (MTI EQ-GR6083-LD), plain
  220-250 mL crucibles $90-170; coated in house with ZYP BN aerosol ($45 a can, about $1 a coat). Stock items ship in
  1-5 working days; graphite machined to print takes 7-12 days at one shop and 6-8 weeks at others. **$200 each, 21
  days.** Whether a third-party crucible fits the rePOWDER is unverified.
* **Turnaround and life.** After each run a crucible is out of service 15 h (cleaned, resprayed, dried), whoever does
  it. Each melt wears 1/12 of an aluminium crucible and 1/6 of a copper one (the twin's rates since round 1), drawn
  from the stores, which reorder them like any other item.
* **The atomizer's rate.** A run needs a crucible of its family. Until the pool arrives there is one a family, about
  one run a day; after it arrives, and once the cell is integrated, the automated atomizer runs at the derived cycle.
  Before the cell, people run it, at most 8 a week, as in round 5.

**The day the derived cycle starts**, per seed (`r6.crucibles.families.<k>.derived_cycle_start_d`; computed here from
each seed's build-out and crucible draws, the same as the runs will record):

| Seed | Space ready | Cell integrated | Aluminium's pool in | Copper's pool in | Derived cycle starts | With the pool 240 days late (Al / Cu) |
|---|---|---|---|---|---|---|
| 0 | 67 | 212 | 43 | 22 | 212 (the cell) | 283 / 262 |
| 1 | 67 | 161 | 32 | 50 | 161 (the cell) | 272 / 290 |
| 2 | 90 | 206 | 43 | 31 | 206 (the cell) | 283 / 271 |
| 3 | 77 | 171 | 63 | 32 | 171 (the cell) | 303 / 272 |
| 4 | 77 | 201 | 62 | 76 | 201 (the cell) | 302 / 316 |
| 5 | 88 | 248 | 51 | 43 | 248 (the cell) | 291 / 283 |
| 6 | 65 | 194 | 35 | 64 | 194 (the cell) | 275 / 304 |
| 7 | 89 | 246 | 49 | 20 | 246 (the cell) | 289 / 260 |
| 8 | 61 | 200 | 60 | 55 | 200 (the cell) | 300 / 295 |
| 9 | 64 | 233 | 25 | 27 | 233 (the cell) | 265 / 267 |
| 10 | 100 | 191 | 34 | 28 | 191 (the cell) | 274 / 268 |
| 11 | 84 | 194 | 140 | 40 | 194 (the cell) | 380 / 280 |
| 12 | 91 | 208 | 75 | 36 | 208 (the cell) | 315 / 276 |
| 13 | 78 | 191 | 41 | 33 | 191 (the cell) | 281 / 273 |
| 14 | 100 | 212 | 32 | 41 | 212 (the cell) | 272 / 281 |
| 15 | 90 | 185 | 34 | 31 | 185 (the cell) | 274 / 271 |

Days from t = 0. At the nominal lead the pools are in on day 20-140, months before the cell (day 161-248), so **the cell, not the crucibles, sets the day the derived cycle starts in every seed**. The crucibles bind only when they are late: in the grid's `crucibles_late` arms the pool arrives 240 days after its lead time, on day 260-380, and the automated atomizer runs at one crucible a family, about one run a day each, from the cell until then.

## 4. The HPC stream at scale

Round 5's stream (Sterling's note 4): a stand-in allocation of 256 cores at 0.05 core-hours a candidate evaluates
about 123,000 candidates a day for each campaign (89.7 million over the two years), outside the money and outside
the acquisition's cost. The policies saw 64 new ones a day, as open-CALPHAD results, with the newest 128 unexplored
kept visible; round 5's `hpc_more` showed 4× as many changed no target with the cheap policies.

**Round 6 scales what the policies see** (`hpc.scale`: 64 × scale new candidates a day, the newest 128 × scale
kept), without keeping every candidate ever simulated in memory (`Twin6._stream_tick`): a candidate that has left the
visible pool with nothing started on it is dropped a day later and can be rebuilt from its batch's seed if a policy
still asks for it; one a policy starts stays visible with its simulation. At large pools, BOFN and pKGFN value at
most 384 free candidates a decision: the 288 best by the funnel's own screen and proxy (what round 3's networks
already use as their prior before they have data) and 96 drawn at random from the rest (`opt/net6.py`).

**What uses the stream.** The heuristic on aluminium doesn't: it starts from the reference alloys and then mutates
the best alloy measured, so the stream's scale reaches it only through the stations it shares with copper. The funnel
on copper ranks every visible candidate by its proxy whenever it rebuilds its shortlist. BOFN and pKGFN draw every new
design from the visible pool.

**What a candidate costs the simulation.** About 0.25 ms each to sample, simulate and index (profiled at 16×, 60
days: `Space.sample` 87 µs, the open-CALPHAD Scheil model 65-125 µs, `design_id` 30 µs), plus what the policies spend
looking at a larger pool. At the allocation's full capacity, about 123,000 a day for each campaign, the stream alone
would take about 60 s per simulated day: some 12 hours per two-year run, for 1,392 runs. **The full capacity can't be
simulated with this stream.** What would make it possible: a vectorized sampler and Scheil model for the stream
(both are per-candidate Python today), or a library of candidates simulated once and shared by every run, with each
day's visible pool drawn as the top of a random draw of the day's size (a sketch, not built).

**The first job's pilot** (made by `out/twin6/checks/hpc_pilot.py`: the stocked arm of each lab, the same seeds at
each scale, 365 days for the heuristic and the funnel). **Its data file, `hpc_pilot.jsonl`, was never committed**: the
first job's retry ran out of time before pushing it, and with it went the `smoke.json` it fed. The bullets below are
as that job wrote them and can't be rechecked from the repository. The grid's `hpc` and `hpc256` experiments measure
the same thing on 16 seeds. The second job reran BOFN's part of the pilot (below), and measured the stream's cost
again from its own runs. A few seeds can show only large changes: a run's path parts from the same seed's at another
scale as soon as one decision differs.

**What the first job's pilot showed** (as it recorded it).

* **The heuristic on aluminium doesn't change with scale** beyond the seed-to-seed spread, as expected: it never
  looks at the stream.
* **The conventional lab's copper does.** With the funnel it reached copper's first target within the year in 0 of 4
  seeds at 1× and 4×, 1 of 4 at 16× and 2 of 2 at 64×, and its best new copper alloy rose from 0.38 to 0.67 (medians).
  That lab tests about two copper alloys a year (Utah's monthly MX-Lab session), so which two it picks matters most,
  and a larger pool gives its proxy better ones to pick. The automated lab tests about 20 a year, and its copper
  outcomes don't move with scale in four seeds.
* **So outcomes have not stopped changing at 64×**, and the effect is larger in the conventional lab than in the
  automated one: a comparison at a smaller scale would favour the automated lab.
* **The stream's cost is linear in scale:** about 0.035 s of runtime per simulated day per unit of scale with the
  heuristic and the funnel, and about 0.05 with BOFN (the median over the pilot's pairs of runs that differ only in
  scale). The second job's measurement, in CPU seconds, is below and in `smoke.json` (`stream_cost`).

**BOFN's pilot, rerun** (the second job; [`out/twin6/checks/timing6.md`](../out/twin6/checks/timing6.md), the `pilot`
lines of `timing6.jsonl`): the automated lab stocked, 300 days, seeds 0 and 1 at 1×, 16× and 64× and seed 0 at 4×.

| Policy | Days | Lab | Scale | Seeds | Al T1 | Al T2 | Al best | Al tested | Cu T1 | Cu T2 | Cu best | Cu tested | CPU s per run | extra CPU s a day |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bofn3 | 300 | conventional | 1x | 1 | - (0/1) | - (0/1) | 0.0 | 5 | 209.2 (1/1) | 209.2 (1/1) | 0.6937 | 2 | 75.8 |  |
| bofn3 | 300 | vertical | 1x | 1 (seed 1 stopped at day 250) | 151.7 (1/1) | 185.7 (1/1) | 0.7493 | 18 | - (0/1) | - (0/1) | 0.3948 | 2 | 544.5 |  |
| bofn3 | 300 | vertical | 4x | 1 | 231.4 (1/1) | 245.7 (1/1) | 0.7431 | 41 | - (0/1) | - (0/1) | 0.0 | 1 | 607.3 | 0.21 |
| bofn3 | 300 | vertical | 16x | 2 | 214.0 (2/2) | 214.0 (2/2) | 0.8077 | 52.5 | - (1/2) | - (0/2) | 0.5073 | 2.0 | 1244.4 | 2.33 |
| bofn3 | 300 | vertical | 64x | 2 | 212.6 (2/2) | 215.3 (2/2) | 0.7805 | 26.5 | - (1/2) | - (1/2) | 0.5308 | 3.0 | 1369.2 | 2.75 |
| fast | 300 | conventional | 1x | 1 | 81.7 (1/1) | 130.4 (1/1) | 0.7028 | 35 | - (0/1) | - (0/1) | 0.354 | 2 | 15.2 |  |
| fast | 300 | vertical | 1x | 1 | 56.6 (1/1) | - (0/1) | 0.5453 | 110 | - (0/1) | - (0/1) | 0.4134 | 2 | 25.2 |  |

Medians over the seeds; a target's cell is the median day (a seed that doesn't reach it counts as later than the horizon) and the seeds that reached it. 'extra s a day': the run's seconds over the same policy's and lab's at 1x, per simulated day (CPU seconds). Seeds are paired across scales (the same truths, build-outs and draws), but a run's path parts as soon as one decision differs, so with a few seeds only large changes show.

**What BOFN's pilot shows** (1-2 seeds, so only large changes would show, and a run's path parts from the same seed's
at another scale as soon as one decision differs):

* **Aluminium doesn't move with scale.** It reaches both targets around day 150-250 at every scale, with best new
  alloys of 0.74-0.81.
* **Copper's best new alloy within 300 days rises with scale**: 0.39 at 1× (one seed), 0.51 at 16× and 0.53 at 64×
  (medians of two seeds), with its first target reached in one of two seeds at 16× and at 64×. At 4× the one seed tested
  only one copper alloy. This is the same direction as the first job's funnel in the conventional lab: copper, which
  tests few alloys, is where a larger pool of candidates matters, and 64× hasn't shown where that stops.
* **The cost** is read off the cost curves, not these totals: after the cell the runs part, and their work differs by
  more than the stream's cost does (the stream's own cost is measured before the cell; section 8).

**The main arms run at 64×** (`bench6.HPC_SCALE`): 4,096 new candidates a day for each campaign, the newest 8,192
visible. The first job chose it as the largest scale at which a two-year run stays workable, from runs that hadn't
reached the second year. Measured in the second job (CPU time, section 8): a two-year run at 64× costs 20-22 minutes
with the heuristic and the funnel, about half an hour with BOFN or pKGFN in the conventional lab, and several hours with
BOFN or pKGFN in the automated lab. Almost all of that is the networks' own work, which the scale barely touches; the
stream itself costs about 20 minutes at 64× and 80 at 256×. The grid's `hpc` experiment runs the stocked arms at 1×, 4×
and 16× (tier 2), and `hpc256` at 256× (tier 5, last), each with all three policies and 16 seeds, so where outcomes
stop changing is measured on the grid's own seeds. A one-line change (`HPC_SCALE = 16`) would save only the stream's
difference, about 15 minutes for each of the 1,008 runs at the main scale (some 250 core-hours, under a tenth
of the grid), at the cost of the
conventional lab's copper.

## 5. BOFN and pKGFN rows that reproduce on any CPU

Round 5 found that its BOFN and pKGFN rows, made under `TWIN_PIN=avx2`, reran bit for bit between the EPYC 9V45 and
9V74 and not on an EPYC 7763 or a Xeon 6975P-C; the heuristic's and the funnel's rows reran everywhere. Three
libraries still chose their arithmetic by the CPU (details and numbers in
[`out/twin6/checks/pin_search/`](../out/twin6/checks/pin_search/README.md)):

1. **numpy's own float64 kernels.** numpy dispatches `exp`, `log`, `power`, `expm1` and `log1p` to AVX-512 code on a
   CPU that has it, and to AVX2 code otherwise. The two disagree in the last bit for 4.6 % of `exp`'s results and
   5.3 % of `power`'s. The network policies compute their utilities with these; the heuristic, the funnel, the truth
   and the instruments use Python's `math`, which is why only BOFN's and pKGFN's rows differed. The EPYC 7763 has no
   AVX-512.
2. **MKL inside torch** takes a different code branch on a non-Intel CPU whatever `MKL_ENABLE_INSTRUCTIONS` says,
   and the two branches differ in matrix products, Cholesky factors, triangular solves and the vector math behind
   `torch.exp`, `erf` and `tanh`. The Xeon is the Intel CPU.
3. **OpenBLAS's blocking** (numpy's and scipy's). `OPENBLAS_CORETYPE=Haswell` fixes the kernels, not how a product is
   blocked, which OpenBLAS sets from the L2 cache it finds. At exactly 1,024 KB, the EPYC 9V45's and 9V74's, it blocks
   differently from every other size tried, so products and factorizations of size 300 or so differ. Under the Haswell
   kernels that blocking also crashes numpy on a 64 × 384 by 384 × 64 product. This one was found in this job.

**`TWIN_PIN=portable`** (`twin/repro.py`) is round 5's `avx2` (OpenBLAS's Haswell kernels, torch's AVX2 kernels,
MKL capped at AVX2, one thread everywhere, `PYTHONHASHSEED=0`) plus `NPY_DISABLE_CPU_FEATURES=X86_V4,AVX512_ICL,
AVX512_SPR` (numpy's AVX2 kernels on every CPU), `MKL_CBWR=COMPATIBLE` with `MKL_DYNAMIC` and `OMP_DYNAMIC` off
(MKL's conditional numerical reproducibility, the one branch Intel documents for all Intel and compatible CPUs),
`OPENBLAS_L2_SIZE=256` (Haswell's own L2) and oneDNN capped at AVX2 (a precaution). `bench6` and `gpcheck6` set it
themselves and refuse to make kept rows under any other. Each row records what is in force, as the libraries
themselves report it: numpy's enabled kernels, MKL's branch, CNR state and threads, OpenBLAS's kernels and threads,
torch's capability and threads (`env`); `repro.problems6` lists anything that isn't.

**The GP determinism check** (`python -m twin.gpcheck6`, `twin/gpcheck6.py`; the reference is
[`out/twin6/checks/gpcheck.json`](../out/twin6/checks/gpcheck.json), made on an EPYC 9V45 from `568ab5f`, the engine with
the used market wired in, with a clean `twin/`. The first reference, made on an EPYC 9V74 from `330d5aa` before the
merge, is in git history). Each part runs in a fresh interpreter under the pin, with every variable that could steer the
libraries removed first:

* **a kernel probe**: fixed inputs through every numerical building block the network policies use, hashed in seven
  groups: numpy's math, its reductions and BLAS, scipy (its own OpenBLAS, L-BFGS-B, special functions), torch's math
  (MKL's vector math and ATen) and BLAS and LAPACK (at the sizes a GP fit uses), and whole GP fits (BoTorch's
  `SingleTaskGP`, marginal likelihood, gradient, fitted hyperparameters, posterior). A group that differs names the
  library that still follows the CPU;
* **three short runs on the grid's engine**: BOFN and pKGFN in the conventional lab (220 days), and BOFN in the
  automated lab (200 days), at a pool of 4× round 5's candidates, so that BOFN's cut of a large pool runs too. Each
  is hashed three ways: the row (apart from timing and provenance), the event log, and **the GP state**, every node's
  fitted hyperparameters and scaling and the policy's last posterior means as exact floats. The GP state is the
  sensitive part. In a 150-day run a last-bit difference in a fit changes the GP state at once and no decision yet,
  so a check of the row and log alone would pass on a machine whose two-year rows then differ.

It takes about 2 minutes with four workers (`TWIN_WORKERS=4`), 5 with one. Exit 0: every probe group and every run's
row, log and GP state match. Exit 1: something differs (it prints what). Exit 2: the pin isn't in force. Each slice
runs it first and commits its record (`out/twin6/slices/gpcheck-slice-<k>.json`), so the slices' mix of CPUs is the
test.

**What was shown here, and what wasn't.** This runner is an AMD EPYC 9V74. For Intel CPUs, Intel's Software
Development Emulator (SDE 9.58) runs the same binaries while presenting another CPU's identity and instruction set:
`-hsw` (Haswell, AVX2 only, 256 KB of L2) and `-gnr` (Granite Rapids, the Xeon 6975P-C's family).

* **Before the OpenBLAS fix** (the first attempt's measurements, [`pin_search/`](../out/twin6/checks/pin_search/README.md)):
  150-day automated-lab BOFN runs had the same rows and event logs under every setting (no decision had changed
  yet), but their GP states told them apart. Under `avx2` the native EPYC, emulated Haswell and emulated Granite
  Rapids gave three different GP states; with numpy's kernels and MKL's branch pinned, all three gave the same. The
  kernel probe still differed in numpy's BLAS and in scipy between the native EPYC and both emulated CPUs, which
  agreed with each other: that was OpenBLAS's blocking.
* **With the full pin, on this runner**: the probe matches the emulated Haswell's and Granite Rapids' in all seven
  groups.
* **The whole check under emulated Granite Rapids** (`TWIN_GPCHECK_WRAP="sde64 -gnr --" python -m twin.gpcheck6`):
  **it matches the reference in every part**, the seven probe groups and all three runs' rows, event logs and GP
  states ([`gpcheck_sde_gnr.json`](../out/twin6/checks/gpcheck_sde_gnr.json)). Under the emulator it took 29 minutes.
  That was against the first reference, before the used market was merged.
* **On a second native CPU, after the merge.** The second job ran on an EPYC 9V45. Against the first reference (the
  9V74's, before the merge) the 9V45 matched all seven probe groups, and the three runs' event logs and GP states
  ([`gpcheck_9v45_vs_ref_330d5aa.json`](../out/twin6/checks/gpcheck_9v45_vs_ref_330d5aa.json)). Only the rows
  differed, because round 6's rows now record each station's market verdict (`r6.used.stations`). The new reference
  was then written on the 9V45; the check and the write, run eight minutes apart, gave identical hashes in every
  part. The 9V45 and 9V74 share the 1,024 KB L2 that OpenBLAS blocks by, so this is not the cross-family test the
  slices will be.

The emulator presents another CPU's identity, instruction set and cache sizes to the libraries, not another chip's
silicon. A real Intel runner and a real EPYC 7763 are the test that counts, and the slices will be it. If a slice's
check fails, its record names the group that differs.

**Rows made under `portable` are round 6's own**: not round 5's, not round 3's. Round 5's rows were made under
`avx2` and still reproduce under `avx2` on the CPUs they did.

## 6. Copper's optimizers without the cap on blend screens

Round 5 named the optimizers' cap on copper's blend screens (a quarter of the money spent so far plus $2,500;
`net3.Net3._screen_share_ok`) as the likely cause of copper's stretches with free capacity and nothing started, and
didn't confirm it. Round 6 removes the cap with the other money rules (section 1).

**The check** ([`out/twin6/checks/copper_idle.md`](../out/twin6/checks/copper_idle.md), made by
`out/twin6/checks/copper_idle.py`): the arms and seeds in which round 5 flagged a copper stretch, rerun on round 6's
engine for the days that cover them, each twice: with round 6's policy (no cap), and with the cap put back and
nothing else changed (`bofn3cap`, `pkgfn3cap` in `twin/opt/net6.py`, check-only variants that the grid never runs).
Round 6 also changed the rule that flags a stretch. Round 5 called the first fabrication step free when it was busy
less than half of every hour of the stretch, which counts the weeks between a partner's monthly sessions as free
capacity; round 6 counts the sessions offered and not used (`round6._could_start`). So both rules are applied to the
same stretches, to keep a change of rule from passing as a change of policy. The check ran at 16× round 5's
candidates (the main scale when it started), for 260 days in the conventional lab and 170 in the automated one.

Flagged stretches at copper's first fabrication step (round 6's rule / round 5's rule):

| Lab | Policy | Stock | Seed | Days | Round 5 flagged | Flagged, cap (r6 rule / r5 rule) | Flagged, no cap (r6 rule / r5 rule) | Blend screens, cap / no cap | Lots, cap / no cap |
|---|---|---|---|---|---|---|---|---|---|
| conventional | bofn3 | lean | 0 | 260 | 2 | 1 / 1 | 0 / 0 | 6 / 6 | 5 / 5 |
| conventional | bofn3 | lean | 4 | 260 | 2 | 1 / 2 | 0 / 0 | 7 / 7 | 5 / 5 |
| conventional | bofn3 | reorder | 0 | 260 | 1 | 0 / 0 | 0 / 0 | 6 / 6 | 6 / 6 |
| conventional | bofn3 | reorder | 2 | 260 | 1 | 0 / 0 | 0 / 0 | 6 / 6 | 6 / 6 |
| conventional | pkgfn3 | reorder | 0 | 260 | 1 | 0 / 0 | 0 / 0 | 6 / 6 | 6 / 6 |
| conventional | pkgfn3 | reorder | 2 | 260 | 1 | 0 / 0 | 0 / 0 | 6 / 6 | 6 / 6 |
| vertical | bofn3 | reorder | 0 | 170 | 3 | 0 / 0 | 0 / 0 | 5 / 5 | 4 / 4 |
| vertical | bofn3 | reorder | 1 | 170 | 2 | 0 / 0 | 0 / 0 | 4 / 4 | 7 / 7 |
| vertical | pkgfn3 | reorder | 0 | 170 | 3 | 0 / 0 | 0 / 0 | 5 / 5 | 4 / 4 |
| vertical | pkgfn3 | reorder | 1 | 170 | 2 | 0 / 0 | 0 / 0 | 4 / 4 | 7 / 7 |

**What it shows.**

* **Without the cap no stretch is flagged in any case, by either rule** (0 of 10 runs).
* **The cap was the cause where copper spends slowly**: in the conventional lab ordering metal as it goes, putting the
  cap back brings round 5's stretches back (days 0-53 and 0-57 for seed 0, 0-81 and 0-43 for seed 4, against round 5's
  0-53 and 0-22/23-64, 0-81 and 0-43/44-78). With the cap, BOFN asked for a new copper design 255 and 334 times in
  260 days and was turned away by its own cap nearly every time; without it, 38 and 24 times. The count shows as
  `new_low_ei` in those rows: net3 returns before it counts the eligible candidates (the check-only variants now
  count it as `new_capped`).
* **Elsewhere the cap never bound in round 6.** In the conventional lab with stock and in the automated lab, the run
  with the cap put back is the same as the run without it, call for call and dollar for dollar: buying stock and
  running the lab raise the money spent, and the cap rises with it. Round 5's stretches there came from its other
  money rules (the money kept for work in progress, the stock heuristic's money rules, the budget), which round 6 has
  also removed.
* Where the cap bound, it delayed copper's work rather than stopping it: by day 260 the same blend screens and lots
  were made with and without it, but with it copper had spent less ($37,900 against $45,900 for seed 0; the same
  $25,800 for seed 4) and its first weeks were idle.

## 7. Speed

Without money gates the automated lab works for the full two years, so BOFN's and pKGFN's runs do more than round
5's (which idled after day 371-434). A profile of the first attempt's automated-lab BOFN run (300 days, stocked,
seed 0: 778 s under the profiler) put **92 % of its time in proposing, 86 % in valuing new designs**
(`net3._cands_new`) and **66 % in the atomize node's search over 64 settings for each candidate**
(`policies2.atomizer_settings`, 120,000 calls): each trial's features rebuilt from the whole design (7.8 million
`atom_x` calls, 8.1 million `Space.encode` calls, 32 million `np.clip` calls) and one GP prediction per candidate
(130,000 `posterior` calls). Round 6 (`opt/net6.py`, the network policies only) builds a composition's features once
and encodes only the three settings that change, which gives the same numbers as `Space.encode`, and predicts the 64
trials of 16 candidates in one call, with the same random draws in the same order. A test checks that the faster
search makes the same choices from the same draws and leaves the generator in the same state
(`test_faster_atomizer_search_is_the_same_search`). A batched prediction can differ from 64 single ones in the last
bit, which is why round 6's BOFN rows are not round 5's even apart from the engine.

**Measured** ([`out/twin6/checks/speed/`](../out/twin6/checks/speed/README.md), runs side by side on this runner):
the faster search made the same automated-lab BOFN run (200 days) 6 % faster, 219 s against 234 s, with identical
results run for run. It is a modest gain: early in a run the atomize node has little data and the search is a
smaller share. MKL's reproducible mode (`MKL_CBWR=COMPATIBLE`, section 5) costs about as much the other way: a
conventional-lab BOFN run over 220 days took 90.5 s with it and 85.5 s without, with the same results; MKL's
GP-sized factorizations alone take 2-4 times as long under it, but they are a small part of a run.

**What a two-year run costs, and why** (the second job;
[`out/twin6/checks/timing6.md`](../out/twin6/checks/timing6.md), made by `checks/timing6.py`). Each timing run records
its own CPU seconds (`time.process_time`), and every 10 simulated days its cost so far. A run's CPU seconds are what it
costs a slice that runs one run per vCPU, whatever else the runner was doing alongside. This runner, a 4-vCPU EPYC
9V45 (two cores, two threads each), ran 8-12 runs at once to fit the checks into one job, so wall seconds say little.

* **Before the cell, every policy costs 1.5-2.5 CPU seconds a simulated day at 64×**, most of it the HPC stream.
* **After the cell (day 211 in seed 0), the automated lab's BOFN and pKGFN climb steeply**: about 2 CPU seconds a day
  around day 210, 4-10 by day 250-300 and 15-22 by day 320-350. In round 5 the automated lab idled once its money ran out (day
  371-434), which capped this; in round 6 it works for the full two years.
* **The conventional lab's BOFN and pKGFN stay at 2.5-3 a day**: it tests a few alloys a year, so its GP nodes stay
  small. The heuristic and the funnel stay at 1.6-2 a day in both labs.

**Where the time goes** (a sampling profile, `py-spy`, of two live runs, automated BOFN at 16× and pKGFN at 64×, two
minutes each at day ~340): **GP prediction takes 73 % and 59 %** (`Node.predict`, BoTorch's posterior), proposing new
designs 94 % and 84 % in all. **The atomize node's search over 64 settings, batched over 16 candidates
(`_Six._p_powder`), takes about half of all the time.** Each GP node keeps at most 600 points (`gp.Node.max_n`: the
newest 300 and 300 drawn from the rest), so the cost per prediction stops growing once a node is full. The cost
per simulated day should then level off at what the lab's throughput asks of it.

**A speed-up that wasn't made.** The batched search asks the GP for a joint posterior over 1,024 points (64 settings
× 16 candidates) and then uses only its diagonal. gpytorch computes the whole 1,024 × 1,024 predictive covariance to
get it. Measured on a GP the size of a full node (600 points, 9 inputs, this runner, one thread): 189 ms a call;
16 calls of 64 points, round 5's way, take 112 ms; a batch of 1,024 one-point posteriors takes 207 ms. With 300 points
the same calls take 80, 40 and 60 ms. Predicting in 64-point calls would make the search about 1.7× faster at a
full node, roughly 15-20 % of a whole run. It would also change the predicted means and variances in the last bits
(up to 5e-14 apart). That would change the rows, the GP check's reference and every timing above, so **it was not
done here**: it's an option to take before the slices start, not after.


## 8. The grid, and how to run it

`twin/bench6.py`. The arms are round 5's: `vertical` (the automated lab, built from day 0 while experiments run on
every route) and `conventional` (existing equipment, core facilities and partners, run by people), each `reorder`
(the reorder-point heuristic) or `lean` (each charge's metal ordered when needed). `fast` runs the heuristic on
aluminium and the funnel on copper; `bofn3` and `pkgfn3` run time-aware BOFN or pKGFN on both campaigns. Every
experiment runs all three, 16 seeds an arm (12 is the floor a comparison is reported from).

| Experiment | What | Arms | Runs |
|---|---|---|---|
| `arms` | like with like four ways (both labs, both stock rules) | 12 | 192 |
| `plans` | round 4's other two plans for the automated lab: waiting for the cell, external routes only (parallel is `arms`), stocked | 6 | 96 |
| `dec_none`, `dec_slow` | decision windows: no delay, slow (nominal is `arms`), the four arms | 24 | 384 |
| `atom` | the automated atomizer's cycle at 3 h and slow, 5.5 h (derived is `arms`), the automated lab both ways | 12 | 192 |
| `crucibles_late` | the crucible pool 240 days late, the automated lab both ways | 6 | 96 |
| `noused` | every station bought new, the automated lab stocked | 3 | 48 |
| `hpc` | the HPC stream at 1×, 4× and 16× (the main arms run at 64×), both labs stocked | 18 | 288 |
| `hpc256` | the HPC stream at 256×, both labs stocked, on its own and last | 6 | 96 |
| all | | 87 | 1,392 |

**What the grid costs** ([`out/twin6/checks/grid_hours.md`](../out/twin6/checks/grid_hours.md), per group in
[`out/twin6/left.md`](../out/twin6/left.md); `smoke.json` holds what they're made from). CPU-hours of two-year runs on
the 4-vCPU EPYC 9V45 that timed them (two vCPUs a core), every vCPU busy, as in a slice.

* **Measured to day 730**, at 64×: the heuristic and the funnel (1,299 CPU s in the automated lab, 1,187 in the
  conventional lab), and the conventional lab's BOFN and pKGFN (1,755 and 1,882).
* **Extrapolated**: the automated lab's BOFN and pKGFN at 64× and 16× ran to day 480-510 and were stopped there.
  By then they cost 43-44 (BOFN) and 51-61 (pKGFN) CPU s a simulated day, still rising. Two years: 4.8-5.8 CPU-hours with BOFN and 6.3-11.1 with pKGFN at 64×, 4.8-5.1 and 5.3-7.1 at 16×, on the engine before the faster trial settings. `status` and `slices` use the
  high end.
* **Moved between scales** by the stream's cost, measured before the cell from pairs of runs that differ only in
  scale: 0.025 CPU s a simulated day per unit of scale with the heuristic and the funnel, 0.027 with BOFN and pKGFN in
  the automated lab, 0.028 in the conventional lab. That is about 1,200 CPU s a two-year run at 64× and 4,900 at 256×.
* **Everything else is priced as its arms group**: lean stock, the decision windows, the atomizer's cycle, late
  crucibles and all-new equipment. The automated lab's other two plans use round 5's ratios. Two-year runs of the lean
  arm and the wait plan with BOFN were started to measure this, and stopped to leave the CPU to the rest.

| Lab | Policies | Runs | CPU-hours a run, low-high (mean) | Longest run, high (h) | Core-hours, low | Core-hours, high |
|---|---|---|---|---|---|---|
| conventional | BOFN and pKGFN | 320 | 0.5-0.5 | 1.6 | 165 | 165 |
| conventional | heuristic and funnel | 160 | 0.3-0.3 | 1.3 | 54 | 54 |
| automated | BOFN and pKGFN | 608 | 5.2-7.7 | 12.2 | 3,174 | 4,672 |
| automated | heuristic and funnel | 304 | 0.4-0.4 | 1.3 | 111 | 111 |
| all | | 1,392 | | | 3,505 | 5,004 |

On this engine (the automated lab's BOFN and pKGFN at 0.92 of the timing runs' time, section 10): **3,251-4,630 core-hours, about 813-1,157 runner-hours**; 4.8-7.1 CPU-hours a run for the automated lab's BOFN and pKGFN on average.

**The automated lab's BOFN and pKGFN are 90-93 % of the cost**: 608 of the 1,392 runs, each several CPU-hours. At the
high end a single one of these runs takes longer than a GitHub-hosted job's six hours, so a slice can't count on
finishing its runs in one job. **Checkpoints remove that limit** (section 10): `ids --hours 5.2` stops what is still going and the
next job carries it on. What remains is the total: 813-1,157 runner-hours, 156-223 six-hour jobs.

**The order of work** (`TIERS`): tier 1 is `arms`; tier 2 what it rests on (`plans`, `hpc`); tier 3 `noused` and
`crucibles_late`; tier 4 the decision windows and the atomizer's cycle; tier 5 `hpc256`. Within a tier the first 12
seeds of every arm come before the last four.

**Rows.** One JSON line per run: the configuration; for each campaign the best new alloy over time, the day and money
to each target (campaign money alone and with the lab's fixed costs), per new alloy, counters, the policy's own
counts; round 4's record (`r4`) and round 6's (`r6`: money by category and week, used purchases and their source,
the atomizer's runs, crucibles and the day the derived cycle starts, decisions, stock, shared stations, idle
stretches with causes, the HPC stream); the sha256 of the event log; and the provenance: the CPU, kernels, versions
and pin (`env`), and the commit with the tree hash of `twin/` at the start and the end of the run and whether `twin/`
differed from it at either point (`code`). Event logs are kept for `arms` and for seeds 0-1 of everything else.

**A compute slice** (out/twin6/README.md has the whole procedure):

```bash
set -e                                                    # Python 3.14.4, a 4-vCPU x86-64 runner
cd vertical-lab
test "$(git rev-parse HEAD:vertical-lab/twin)" = 701dea1607dbe0558bd2932c0989e098344f34c6   # the engine checked here
export PIP_TIMEOUT=600 PIP_RETRIES=2
pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0 && pip install -r out/twin6/requirements.txt
K=1
python -m twin.gpcheck6 --out out/twin6/slices/gpcheck-slice-$K.json            # exit 0 before any row is made
python -m twin.bench6 ids out/twin6/slices/slice-$K.txt --slice $K --workers 4 --hours 5.2   # or the ids
```

`python -m twin.bench6 slices 0` writes the lists (`out/twin6/slices/slice-<k>.txt`), as many as keep each at or
under 16 core-hours, the longest runs first; `fold` brings the slices' rows in; `status` writes
[`out/twin6/left.md`](../out/twin6/left.md).

## 9. What this job did not do

* **The grid itself**, as asked: no row of it was made. `python -m twin.bench6 status` lists every run as left.
* **The HPC at its full capacity** (about 123,000 candidates a day for each campaign, 1,920× round 5's) can't be
  simulated with this stream: about 12 hours of stream per two-year run (section 4). The grid goes to 256×.
* **Real Intel and EPYC 7763 runners.** The pin was shown on an AMD EPYC 9V74 and a 9V45 and under an emulated
  Granite Rapids and Haswell, not on those CPUs themselves; the slices' GP checks will be the test (section 5).
* **pKGFN in the HPC pilot**, and BOFN in the conventional lab's pilot beyond the stream's cost: BOFN in the automated
  lab stood for the network policies. The grid's `hpc` and `hpc256` experiments run all three policies in both labs.
* **The first job's pilot data** (`hpc_pilot.jsonl`, and the `smoke.json` it fed) was never committed, so its
  findings on the heuristic and the funnel (section 4) can't be rechecked; the second job reran BOFN's part.
* **A finished two-year run of the automated lab with BOFN or pKGFN.** They cost several CPU-hours each and didn't
  reach day 730 in the second job; their two-year cost is extrapolated from how far they got (section 8).
* **Two-year runs of the variants the grid prices by ratio** (lean stock, and the wait and external plans, with BOFN
  or pKGFN): they were started and stopped to leave the CPU to the runs asked for. Lean stock is priced as stocked
  and the plans by round 5's ratios (`bench6.variant_ratios` uses a measured ratio as soon as `smoke.json` has a
  two-year run of the variant). Every row of the grid records its own CPU seconds (`timing.cpu_seconds`), so the
  first slices' rows will show each group's real cost.
* **The copper check at the main scale.** It ran at 16× (and two cases at 1×), not 64×.
* **The analysis module** for round 6's rows (round 5's `like5.py` reads round 5's record, `r5`; round 6's rows carry
  `r6`, with money by category instead of a budget, and the crucible item renamed `crucible_coated`). It belongs with
  the grid's results.
* **Fixed costs.** Round 5's economics charged the automated lab's fixed costs in full from day 0. Round 6's spend
  tracking books each item's service, utilities and space from the day it is online, and the space's own from the day
  it is ready, so that limit is gone from the rows; the analysis still has to use it.

## 10. Sterling's note at 22:46: bring the cost down without changing a result, and checkpoints

> the automated lab's GP runs are the grid's whole cost [...] bring that down without changing any result [...] Rows
> must stay byte-identical [...] Checkpoint and resume [...] Don't change the model to save time [...] If the cost
> can't come down enough, give me the numbers and I'll decide.

**Checkpoints: done, and tested to be the same run.** `twin/ckpt6.py`, `Twin6.run_async`, `bench6.simulate`:
* **What is saved.** A run stops at a simulated day's boundary. The checkpoint holds the twin, pickled with
  cloudpickle, including its loop's own state (the event queue, the bookings that end, the results held for a person,
  the hour). It also holds the state of Python's, numpy's and torch's global generators, the GP fits so far, and the
  commit and tree it started from. `itertools.count`, which Python 3.14 can't pickle, is saved as its next value.
* **Size and use.** A checkpoint is 0.7-0.8 MB at day 100-110 (xz) and grows as the nodes fill. `python -m twin.bench6
  ids ... --hours H` stops every run still going H hours in and saves it to `out/twin6/checkpoints/`; the next job
  given the same ids carries them on first. A run's row records each job's share (`timing.segments`).
* **The test** (`python -m twin.gpcheck6 resume`,
  [`out/twin6/checks/gpcheck_resume.json`](../out/twin6/checks/gpcheck_resume.json)). Each of the GP check's three runs
  is stopped half way and saved in one fresh interpreter, then carried on in a second. **All three match the
  reference, made by unbroken runs, in row, event log and GP state.** Unit tests also stop a run twice (days 17 and
  29) and carry it on to day 40 with the same row and log, and `ids` was run end to end on a grid run (stopped at day
  125 by `--hours`, carried on by a second `ids` to its row, with both jobs' shares recorded).

**Speed: what can come down without changing a bit, and what can't.** A late run's time (the profiles at day 340-390,
section 7) is about 70 % GP prediction, 12 % hyperparameter fitting, 8 % building the atomize search's trial
settings, and the rest the simulation itself.
* **The trial settings: 28× faster, byte for byte.** The search drew 63 × 3 random numbers one at a time and built 64
  dicts per candidate, of which one is used. It now draws them in one call (numpy gives the same numbers in the same
  order and ends in the same state), converts the linear settings with array arithmetic (the same IEEE operations),
  and builds the one dict asked for: 0.76 → 0.03 ms a design. `test_trials_are_the_unvectorized_trials` compares it
  byte for byte with the loop it replaced.
* **GP prediction can't be cached or re-batched without changing bits.**
  - *Caching.* Between two refreshes of the new-designs list the inputs change: the prescreen redraws its random 96 of
    the pool, the stream adds candidates every day, and the PIP node's inputs are the DED node's random draws. So a
    call is almost never repeated exactly.
  - *Re-batching.* A prediction's last bits depend on what else is in its batch: 16 calls of 64 points give means up
    to 5e-14 away from one call of 1,024 (measured), so per-point caching and smaller calls both change rows. The
    split would save about 15-20 % of a run, and it's yours to take or leave, not done.
  - *Fitting.* A node refits its hyperparameters only when its data grow, and the fit is the result.
* **Measured on identical work** ([`out/twin6/checks/identity6.jsonl`](../out/twin6/checks/identity6.jsonl), made by
  `checks/identity6.py`): the automated lab's BOFN and pKGFN for 300 days at 16×
  (seed 0: the cell is integrated on day 211, so copper's network and the atomize search run for 89 days), each in
  a fresh interpreter on the engine before the change (`568ab5f`) and after it (`74254fe`). **The same row, event log
  and GP state, byte for byte**, in 701 → 605 CPU seconds with BOFN (−13.7 %) and 835 → 727 with pKGFN (−12.9 %).
  The GP determinism check on the new engine matches the reference in every part
  ([`gpcheck_check_74254fe.json`](../out/twin6/checks/gpcheck_check_74254fe.json)), and so does the checkpoint check.
  Later in a run, when GP prediction takes more of the time, the saving is smaller: the trial settings were about 8 %
  of the day-390 profile, so the grid is priced at 0.92 of the old engine's time for these runs.

**The numbers for the decision** ([`grid_hours.md`](../out/twin6/checks/grid_hours.md), section 8):
* **Seconds per simulated day**, late in a two-year run of the automated lab (day 480-510): about 43 CPU s with
  BOFN and 51-61 with pKGFN on the timing runs' engine, so about 40 and 47-56 on this one; 1.5-3 with every other
  policy and lab. Before the cell, every policy costs 1.5-2.5 a day at 64×, most of it the stream.
* **CPU-hours a two-year run** on this engine: 4.4-5.3 with BOFN and 5.8-10.2 with pKGFN in the automated lab at
  64× (4.4-4.7 and 4.9-6.5 at 16×; the ends of the extrapolation from day 480-510, × 0.92), about 0.5 with BOFN or pKGFN in the conventional lab, 0.3-0.4
  with the heuristic and the funnel; 4.8-7.1 averaged over the automated lab's 608 network runs.
* **Runs in one 6-hour job** (four vCPUs, `--hours 5.2`, about 21 CPU-hours): 2.9-4.3 of the automated lab's BOFN or
  pKGFN runs, 40 of the conventional lab's, 57-61 of the heuristic's and the funnel's. A run longer than 5.2 hours
  always spans two jobs, which checkpoints now allow.
* **The grid**: **3,251-4,630 core-hours, 813-1,157 runner-hours, 156-223 six-hour jobs**, of which the automated
  lab's BOFN and pKGFN are 90-93 %.

Nothing in the model was changed to save time: the seeds, the horizon, the candidate stream and the caps are as
they were. What would cut the cost further changes results, and is Sterling's to decide: predicting in 64-point
calls (15-20 % of a run, last-bit differences), fewer candidates valued per decision, fewer draws through the network
or a smaller cap on a node's data (more, and the policies change), or 12 seeds instead of 16 for the automated lab's
network arms (a quarter of their cost).


## 11. Tier 1 on Actions: batched GP predictions, the plan and the workflow (PR 427, 2026-11-28)

Sterling, on PR 427 (2026-11-28 01:55 UTC): "Round 6, next step: run the main arms (tier 1) on a plain Actions
workflow, with batched GP predictions. … Predict in 64-point calls, as your note proposed (15-20 % faster). It changes
last digits, and I accept that. Make it round 6's default." This job made the change, remade the checks, re-timed
the runs that cost the most, planned tier 1 and wrote the workflow. The job itself made no row; the workflow made
tier 1's 192 rows afterwards, finishing on 2026-11-29 (section 13.1).

**The change** (`twin/opt/gp.py` `Node.predict`, `twin/opt/net6.py` `PREDICT_CHUNK`). Every GP node of round 6's BOFN
and pKGFN predicts at most 64 points per posterior call, along the points axis of its input (the atomize search's
1,024 points, 16 candidates x 64 settings; the network's draws over up to 384 candidates, in 24 sample batches).
gpytorch builds the joint predictive covariance of every point in a call and the policies use its diagonal, so a call
over M points did M x M work on top of its M solves. Rounds 2-5's nodes have no `chunk` and compute what they did. On a
300-point node (this runner, one thread): 1,024 points 174 -> 70 ms, 24 x 384 points 807 -> 427 ms, and means and
standard deviations move by up to 8e-14 (`test_round6_policies_predict_in_64_point_calls`).

**What it saves, on identical work** ([`out/twin6/checks/batch.md`](../out/twin6/checks/batch.md), made by
`checks/batch_merge.py` from `timing6b_ab.jsonl`). The same saved state of the main arm (seed 0, 64x) carried on for the
same ten simulated days with 64-point calls and without, side by side on this runner:

| Policy | From day | 64-point calls, CPU s | One call, CPU s | Saving | Processes sharing the 4 vCPUs |
|---|---|---|---|---|---|
| BOFN | 300 | 153 | 203 | 24 % | 4-6 |
| BOFN | 300 | 158 | 231 | 32 % | 10-14 |
| BOFN | 350 | 226 | 294 | 23 % | 10-12 |
| BOFN | 400 | 348 | 405 | 14 % | 2-3 |
| pKGFN | 300 | 171 | 249 | 31 % | 3-5 |
| pKGFN | 300 | 181 | 303 | 40 % | 9-14 |
| pKGFN | 350 | 276 | 365 | 24 % | 8-11 |
| pKGFN | 400 | 360 | 418 | 14 % | 5-6 |

Two things move it. **The day**: under a slice's load (four processes on four vCPUs) the saving is 24-31 % at day 300
and 14 % at day 400; as a run goes on, the large calls are a smaller share of a decision's work (the parts in
progress, the fits and the simulation itself all grow). **The load**: on a runner with more processes than vCPUs the
saving looks larger (32-40 % at day 300), because the dense covariance work suffers most from sharing a core. Most
of a two-year run's cost comes after day 400, so the grid is priced with day 400's ratio, 0.86 for both policies:
the note's 15-20 % is about right for a whole run, and twice that early on. If the saving fell to nothing after day
400, a two-year run would cost up to about 13-14 % more than priced.

**The GP check couldn't see it, and now can.** Remade on the batched engine, the reference's hashes for the three short
runs came out byte for byte the old reference's. None of those 200-220-day runs gets as far as a network valuation
(every node that a valuation needs ready), so they never made a GP call over 64 points that mattered: the batching,
and the network's work that is most of a grid run's, were outside the check. `gpcheck6` now also runs **two late
runs**: the committed checkpoints of the main BOFN and pKGFN arm at day 300 (`out/twin6/checks/late/`, 13.3 and 8.5 MB,
made by the timing runs below, 89 days after the cell) carried on for two simulated days, hashed by event log, GP
state and what the network computed (every listed candidate's utility draws, value and chance of powder). In those
two days they make 2,852 and 5,377 posterior calls, 208 and 242 of them over 64 points, with all ten nodes of each
campaign fitted. `write` refuses a late run that makes none.
* **The reference** ([`gpcheck.json`](../out/twin6/checks/gpcheck.json)): made on this runner, an AMD EPYC 7763, at
  `3136810`. The old one is kept as `gpcheck_ref_568ab5f_9v45.json`.
* **The checkpoint-resume check** ([`gpcheck_resume.json`](../out/twin6/checks/gpcheck_resume.json)): all five runs
  match in every part: the three short runs stopped half way, and the late runs stopped at day 301, each saved in
  one fresh interpreter and carried on in another.
* **The check on the final engine** (`twin/` tree `e3d828c`, commit `e173728`, the tree the plan and the slice
  procedure pin; [`gpcheck_check_e173728.json`](../out/twin6/checks/gpcheck_check_e173728.json)): exit 0, every
  probe group, the three short runs and both late runs.
* **This runner against the 9V45 reference, before the change** ([`gpcheck_7763_vs_ref_701dea1.json`](../out/twin6/checks/gpcheck_7763_vs_ref_701dea1.json)):
  every probe group and all three runs' row, log and GP state match. Round 5's `avx2` rows differed between exactly
  these two CPUs; under `portable` they agree, the first test of the pin on a real EPYC 7763 (section 9 listed it as
  not done).

**The pin is `portable`, not `avx2`.** Sterling's request named `TWIN_PIN=avx2`. Round 6's pin is `portable`:
`avx2`'s kernels plus the three fixes section 5 found. `bench6 ids` refuses any other pin, and under `avx2` alone round
5's rows differed between an EPYC 7763 and a 9V45, both CPUs that GitHub's 4-vCPU runners have. The workflow sets
`TWIN_PIN: portable`.

**The re-timing** (`checks/timing6b.py`, `timing6b_progress.jsonl`). Seed 0 of `r6_vertical_parallel_bofn3_reorder` and
`..._pkgfn3_reorder` (two years, 64x) on the batched engine, with the same two runs on the engine before it beside
them, so that all four vCPUs were busy as in a slice, saved every 50 days from day 200 on.

CPU seconds so far, every vCPU of this runner busy (four to twelve processes on its four):

| Run (seed 0, 64x) | day 100 | day 200 | day 250 | day 300 | day 350 | day 400 | Last day | CPU s a day, last 50 days |
|---|---|---|---|---|---|---|---|---|
| BOFN, batched (this runner, EPYC 7763) | 296 | 628 | 947 | 1,622 | 2,682 | 4,229 | 400 | 30.9 |
| BOFN, before the batching (this runner) | 365 | 838 | 1,212 | 2,085 | 3,604 |  | 350 | 30.4 |
| BOFN, round 6's timing run (EPYC 9V45, 568ab5f) | 170 | 421 | 650 | 1,195 | 2,078 | 3,295 | 500 | 43.0 |
| pKGFN, batched (this runner) | 279 | 594 | 894 | 1,448 | 2,486 | 4,102 | 400 | 32.3 |
| pKGFN, before the batching (this runner) | 365 | 828 | 1,162 | 1,956 | 3,491 |  | 350 | 30.7 |
| pKGFN, round 6's timing run (EPYC 9V45, 568ab5f) | 170 | 414 | 613 | 1,085 | 1,997 | 3,315 | 480 | 60.7 |

The batched runs stopped at day 400 and the others at day 350, so that the job could finish
(`timing6b_stopped.json`). Two things make whole runs a poor measure of the saving, and the A/B above the right one.
The pairs part company once a decision turns on a last bit. And a process that shares a core does less work per CPU
second: the batched runs ran their first 200 days with fewer neighbours than the unbatched ones, and identical work
cost them 628 CPU s against 838. The batched runs' own curves, extrapolated from day 400 the way round 6's were from
day 480-510 (`timing6.extrapolate`: low at the last 50 days' rate, high with it still rising), give 14,400-27,100 CPU s
(BOFN) and 14,800-26,800 (pKGFN) for two years on this runner, about 7,000-13,100 on a 9V45. That is at or below what
the grid is priced at (below): the cost a day was still climbing steeply at day 400 (on the old engine, 11 CPU s a
day at day 300 and 43-61 at day 480-510 on the 9V45), and an extrapolation from earlier on that climb runs low. So the
grid keeps round 6's day-480-510 extrapolations as its basis, times the measured savings.

**GitHub's runners differ by about 2x.** The same code costs this EPYC 7763 about twice the CPU seconds per simulated
day that it cost the EPYC 9V45 round 6 was timed on, every vCPU busy on both (`batch.md`): 2.0-2.3 for the unbatched
runs before the cell, falling to 1.75 by day 300-350, where the 9V45 ran the slower engine (568ab5f, without the
faster trial settings); 2.09 over 200 days for the heuristic and funnel, which use no GP and are the same code in
both engines. The grid's seconds stay the 9V45's, and the plan gives waves for both CPUs, the 7763 at 2.1x.

**The seconds per group** ([`left.md`](../out/twin6/left.md), `python -m twin.bench6 status`). The automated lab's BOFN
and pKGFN are priced from round 6's timing runs, as before, times 0.92 (the faster trial settings, section 10) and
times the batching's measured ratio after day 200 (`batch_merge.py`, into `smoke.json`); the groups priced from them
follow. The conventional lab's BOFN and pKGFN keep their measured two-year seconds (their nodes are small and the
saving there wasn't measured), so they are, if anything, high.

| Group (tier 1) | CPU s a run on a 9V45, before (701dea1) | Batched | How |
|---|---|---|---|
| automated lab, BOFN, stocked and lean | 19,068 | **16,494** (4.6 h) | round 6's timing run, extrapolated from day 500, x 0.92 x 0.860 after day 200 |
| automated lab, pKGFN, stocked and lean | 36,920 | **31,864** (8.9 h) | from day 480, x 0.92 x 0.861 after day 200 |
| conventional lab, BOFN / pKGFN | 1,755 / 1,882 | 1,755 / 1,882 | measured two-year runs, left as they were |
| automated / conventional lab, heuristic and funnel | 1,299 / 1,187 | 1,299 / 1,187 | measured, no GP |

The low ends (the latest rate held) are 13,727 and 17,934 CPU s. **Tier 1: 484 CPU-hours** (595 before, 552 with the
0.92). **The whole grid: 2,864-4,051 core-hours, 716-1,013 runner-hours on 9V45s** (3,251-4,630 and 813-1,157
before), about twice that on 7763s ([`grid_hours.md`](../out/twin6/checks/grid_hours.md)).

**Tier 1's plan** ([`out/twin6/slices/tier1.json`](../out/twin6/slices/tier1.json), `python -m twin.bench6 plan`). The 12
`arms` groups x 16 seeds (192 runs) packed into jobs by LPT on those seconds, each job simulated as `ids --hours 5.2`
works through it, wave after wave, a run longer than a wave carried over by checkpoint
([`slices/README.md`](../out/twin6/slices/README.md)):

| | On 9V45s | On 7763s (2.1x) |
|---|---|---|
| Jobs (each 12 runs: 2 of the automated lab's pKGFN, 2 of its BOFN, 8 cheap; 30.3 CPU-hours on a 9V45) | 16 | 16 |
| Waves | **2** | **4** |
| Wall-clock (each wave's jobs at once, 0.25 h of set-up and check a job) | **9.3 h** | **19.6 h** |
| Runner-hours | 150 | 313 |

Plus the time between one wave's end and the next dispatch. A wave's jobs can land on either CPU, and a run carried
over may change CPU between waves, which the GP check allows: expect between the two columns. The longest run sets the
waves: pKGFN at 8.9 h on a 9V45 needs two, at 18.6 h on a 7763 four. With 13 jobs instead of 16 the waves are the same
and the wall-clock 0.7-1.4 h longer (`alternatives` in the plan); more than 16 gains nothing. `max_parallel` caps how
many run at once, to leave runners for the organization's other workflows.

**The workflow** ([`ci/twin-slices.yml`](../ci/twin-slices.yml), for Sterling to move to `.github/workflows/`; helper
[`ci/twin_slices.py`](../ci/twin_slices.py)). `workflow_dispatch` with the branch, the plan and optionally the previous
wave's run id; a matrix over the plan's jobs that still have runs without a row. Each job checks that `twin/` is the
plan's engine, installs the pinned packages, restores its checkpoints from the previous wave's artifacts, reruns the
committed GP rows (`gpcheck6`: the probe, the three short runs and the two late runs, side by side; any difference
stops the job before it makes a row), runs `bench6 ids <its runs> --slice tier1-<k> --workers 4 --hours 5.2`, and
uploads its rows, event logs, check and manifest, and its checkpoints. A last job merges every job's rows into
`runs/arms.slice-tier1-<k>.jsonl` (one row per run id), commits them with the event logs, checks and manifests in one
push, and lists the runs still waiting on a checkpoint. `GITHUB_TOKEN` only (`contents: write`, `actions: read`), no
Claude. actionlint passes.

**Tested here** (`ci/test_twin_slices.sh`, [`slices/workflow_test/`](../out/twin6/slices/workflow_test/)): a plan of two
jobs, each one short run (40 days; the automated lab's BOFN and the conventional lab's heuristic and funnel, seed 5),
through the workflow's own commands. Wave 1 stopped both runs by `--hours` at day 2 and saved them; wave 2 restored
the checkpoints and carried them on to their rows; **both rows and event logs are the ones unbroken runs give**, with
both jobs' shares in `timing.segments`. The fold on those artifacts plus fabricated ones (a job whose run waits on a
checkpoint, a job that left no manifest, a row that comes twice) kept each row once, listed the waiting run with its
day and the job with no manifest, and changed nothing when run a second time. The rows record `twin/` as changed
during the test, correctly: the plan's selection rule was committed while it ran, and the simulation's code was not
touched (the unbroken runs, made afterwards on the final tree, give the same rows). The round-6 test suite passes (24
tests, two of them new: the batched predictions, and a plan's wave arithmetic; and `test_market6`), and actionlint
passes the workflow. Not tested here: the Actions-specific parts (artifact upload and download across runs, the
matrix, the push), which only a run of the workflow can show.

## 12. Sterling's Dec 4 notes: round 6b (PR 427, 2026-12-05)

Sterling, on PR 427 (2026-12-05 17:03 UTC, [comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441825191)),
after watching round 5's video (PR 428) with a student on Dec 4: "1. Failures: when a run fails or exceeds a
threshold, the robots need a different routine (redo it, or start another experiment). Model that, using
digital-alloy-lab issue 274's failed vs. abandoned work. 2. Seeding: a campaign starting on a new alloy family needs
initial experiments or a literature search first. Add that time and cost. 3. EBSD is collected at a 70° tilt, a
separate setup from the other SEM signals. 4. Noise: add measurement noise where it is missing, and say where the
synthetic function hasn't been validated. 5. Say plainly, for each lab, why it stops, waits or keeps spending. We
couldn't tell from the round-5 video." The meeting's redacted transcript was staged privately; nothing from it is
copied here beyond what the five notes say.

Tier 1 had finished (192 rows, Nov 29, twin tree `e3d828c`) and no slice workflow was running, so this job changed
`twin/`. It made no new row (tier 1's 192 were in already; section 13.1). Everything here is simulated.

**How it's wired.** The five model changes (one for each of notes 1-4, and a limit on how far ahead a lab books, which
note 5's question turned up: section 12.5) are one switch each in [`twin/round6b.py`](../twin/round6b.py)
(`opts['dec4']`: `failures`, `seeding`, `ebsd`, `noise`, `queue`): `True` turns all five on, a dict turns single ones
off (`dict(ebsd=False)`; on the command line `dec4=no-ebsd,no-noise`), and a missing or false `dec4` is round 6
exactly as tier 1 ran it. Round 6b's classes (`Twin6b`, `Facility6b`, `Campaign6b`) subclass round 6's, and every new
random draw comes from its own stream, so turning one switch off leaves the other switches' draws where they were.
**The grid now runs with all five on** (`bench6._cfg`, run ids `r6b_...`). Tier 1's rows are kept as the experiment
`arms_pre` (ids `r6_...`): the files were renamed from `runs/arms.slice-tier1-*.jsonl` to
`runs/arms_pre.slice-tier1-*.jsonl`, and their configs are exactly `arms_pre`'s (`dec4=False` leaves the key out).
`arms` now means the same 192 runs with the notes, which is tier 1b (below). The other experiments (tiers 2-5) haven't
run yet and will run with the notes.

### 12.1 Failures: redo it, or start another experiment

Two gaps, both found in the code:

* **Nothing failed once it had learned.** Round 4 fitted its learning curve to the lab's ten atomizer runs as
  `p = 0.10 + 0.90 P0 exp(-n/N_L)` (`round4.fit_learning`; a mature run fails 10 % of the time), but its engine draws
  `P0 exp(-n/N_L)`, which falls to zero, and the partners and BYU's core facilities never failed at all. Round 6b
  adds the fit's floor back (`FLOOR`): 10 % for process and fabrication steps and a third of that, 3 %, for
  instruments (round 4's own ratio), at every station, in house or not. Under the curve this is exactly the fitted
  form. A failed step is redone at once by round 4's existing routine (rebooked from the end of the failed job, its
  fee charged again), so a failed partner build waits for that partner's next slot. The atomizer, the 30-day
  immersion test, vendors' lots, the HPC queue and the validation network's stages are left out
  (`NO_FLOOR`, `floor_p`).
* **A failed atomizer run was simply lost**, and the optimizers trained on it as a measured zero yield, whatever the
  cause. Round 6b follows digital-alloy-lab issue 274 (failed vs. abandoned) and the twin-failures benchmark on its
  branch (`claude/issue-274-20261126-0642` at `c368698`), which built the same thing on round 3 of this twin
  (`Campaign6b._do_powder`):
  * a failed run is **transient** (Ax's `FAILED`: the physics' 6 % chance part, and round 4's learning-curve
    failures) or **intrinsic** (Ax's `ABANDONED`: its inputs, a cold melt from a liquidus error, flooding, copper
    above 1300 °C, the 400 cm³ crucible's longer pour);
  * the lab reads the cause from the run's camera and the weighed cup, and gets it right 80 % of the time (#274's
    assumption, `FAIL['diag_acc']`);
  * read as transient, the run is **redone** once at the same settings with a new charge cup (shop time, doser time,
    metal and consumables, all paid);
  * read as intrinsic, or failing again after the redo, the lot is **stopped**: its other cups aren't poured, and
    the lot comes back to the policy with a per-run ledger (`measured['ledger']`, `measured['abandoned']`), so the
    policy starts another experiment;
  * the optimizers' atomize node no longer trains on runs read as transient (`measured['yield_node']`, used by
    `opt/policies2.py`); runs read as intrinsic stay in as measured zeros, which is the viability data its
    P(in-cut yield > 3 %) already uses.

  #274's damage rule (one transient failure in six takes the atomizer down for a median 14 days) is left out: at
  the automated lab's 24/7 cycle it would keep the atomizer down most of the two years, which that cycle's own
  assumptions rule out. Round 4's breakdowns stay.

**What it does, in one run** (the pilot's: one year, the automated lab, heuristic and funnel, stocked, seed 0, HPC
scale 1, all five switches on): of aluminium's 927 atomizer runs 104 failed (64 transient, 40 intrinsic), the cause
was read right for 86, 54 were redone (41 of the redos poured) and 50 lots were stopped; copper had 127 runs, 12
failures, 7 redos and 5 lots stopped. The floor redid 406 jobs across all stations, 237 of them shop, doser and sieve
jobs (charge cups, charges and sieving), then the printers (38) and EDM (36).

### 12.2 Seeding: the literature search before the first experiment

Round 6 started proposing on day 0. Its initial experiments were already there: the policies' first designs are the
reference alloys and then space-filling picks (`policies2.BOFN.N_INIT` = 8). What was missing is the search that
chooses them for a new alloy family. Round 6b gives each campaign one first (`SEED`, `SeedGate`): a lognormal
duration with a 4-week median (spread 0.35, so about 2-8 weeks), drawn per seed and campaign and the same in both
labs, with half a graduate student's time booked as labour ($27/h, `econ.hourly`). Until it ends the policy proposes
nothing, not even a simulation. The HPC stream, the build-out and the stock rules carry on as before. Idle days
inside the search are reported as `seeding (literature search)`, not as the policy waiting. **The duration and
effort are stand-ins**, not measured. DAL #275's three-way seed set (baselines, literature picks, space-filling picks)
is the plan they stand for, and agent runs (Edison) aren't priced.

### 12.3 EBSD at a 70° tilt

Round 6 booked a section's SEM work as one hour on the SEM, EBSD included, and in house from the day the SEM was
online. Round 6b books it as two set-ups (`EBSD`, `Campaign6b._do_section`):

1. flat imaging (secondary and backscattered electrons, EDS: the pores and cracks), 0.5 h;
2. then the section tilted to 70° for EBSD (grain size and equiaxed share, which the aluminium network's section node
   uses): a pre-tilted holder, working distance, detector in and pattern-centre calibration (0.5 h, assumed), then the
   map (0.75 h, `instruments/ebsd.py`).

The EBSD booking goes to BYU's Microscopy Center until the lab's own EBSD detector is online, which arrives about six
weeks after its SEM (`round4.BUILD`; day 116 in seed 0's automated lab). The conventional lab always uses the core.
Only BOFN and pKGFN section parts, so the heuristic and funnel don't see this change.

### 12.4 Noise, and where the synthetic function hasn't been validated

The audit ([`out/twin6/checks/noise6.md`](../out/twin6/checks/noise6.md)) read every measurement a policy or decision
reads. Its main finding: **the same powder always made the same part.** `AlTruth.build` and `CuTruth.deposit` take
`rng` and never draw from it, so a design printed twice from one lot gave the same porosity, cracks, grain and strength,
and the only scatter between two builds was the instruments'. That contradicts round 2's claim of run-to-run process
scatter. In-house instruments had no session-to-session drift (round 4's offsets are for partner sites only), a
poured run's usable powder was fixed by its superheat, and a purchased gas-atomized lot was read exactly (its d50 was
also dropped from the lot's truth, so its parts used 35 or 60 µm).

Round 6b adds, from the audit's proposals (`NOISE`; sizes are assumptions unless a source is named):

| Added | Size | Source |
|---|---|---|
| Build-to-build and deposit-to-deposit scatter, drawn once per part: porosity, crack density and grain size (which strength and corrosion then follow), plus residual factors on strength, elongation, corrosion rate, attack and breakdown potential | porosity CV 25 %, cracks 20 %, grain 10 %; strength 2.5 %, elongation 12 %; corrosion rate 15 %, attack 25 %, Eb 20 mV | assumed; LPBF build-to-build scatter of this order: AlSi10Mg round robin (Schneider et al. 2022), Sandia's multi-plate study (OSTI 1477942) |
| A weekly offset per instrument, shared by every reading it makes that week | tensile and PIP strength 1.5 %, Vickers and nanoindentation 2 %, particle size 1.5 %, immersion rate 7 %; density 0.03 percentage points, potentials 7 mV | of the order of ASTM E8 (unconfirmed), ASTM E384 and ISO 13320 reproducibility; density and potentials assumed |
| A poured atomizer run's usable fraction scatters about the superheat's value | beta, SD 0.10 absolute | the lab's own runs (DAL PR 286: 91 %, 75 %, about half among runs that poured); SD assumed |
| A purchased gas-atomized lot: d50 and in-cut fraction read with error, recovery, oxygen and satellites scatter lot to lot, d50 kept as truth | d50 CV 3 %, cut SD 0.02, recovery CV 5 %, oxygen and satellites CV 20 % | ISO 13320 (d50); the rest assumed |

Not done: the simulators' errors (TC-Python, the AM Module, heat flow) are still redrawn at every call, so averaging
repeated calls on one composition recovers the truth. Real TC-Python is deterministic. A fixed error field over
composition is the fix, left for later.

**Where the synthetic function has been checked against real data, and where it hasn't** (from the audit, which
cites each check):

* *Checked:* the search spaces (verbatim from the proposals) and USGS prices; the open CALPHAD node (real pycalphad on
  mc_al, COST 507, mc_ni); aluminium's partition coefficients and slopes (Easton and StJohn 1999); the fast Scheil
  model against pycalphad on six alloys (it ranks crack susceptibility the same way, but its freezing ranges are off,
  e.g. 7075 at 269 K against 158 K); copper's thermodynamic emulator (483 pycalphad points; 31 °C liquidus, 22 °C
  solidus held-out error); strength against handbook ranges (70-30 and 90-10 inside; AlSi10Mg, Scalmalloy,
  Al-Mn-Cr-Zr and NAB outside); Cu-Ni long-term corrosion rates (2-25 µm/yr, 70-30 below 90-10); the atomizer's d50
  (Lang 1962 and two published powders), one run's 91 % usable powder (DAL #219), and round 4's learning curve
  (the lab's ten runs, DAL PR 286); PIP against tensile within the published 5 %/10 %; particle-size repeatability
  against ISO 13320.
* *Never checked:* the atomizer's dependence on pour pressure and amplitude, its size spread and run-to-run scatter,
  its failure law (the "1 in 10" comes from an animation parameter), satellites, oxygen pickup, and any aluminium
  powder at all; powder handling (mass balance, sieving, crucibles); LPBF melt-pool constants and pore probabilities
  (only that standard AlSi10Mg settings fall inside the window), crack density, grain and cell size, strength at
  250 °C, the porosity and crack knock-downs on strength, the random fields; **all of copper DED** (catchment,
  porosity, dilution, beta' retention, tempering; 70-30 comes out 5.6 % porous at its own reference setting);
  corrosion's early rate, selective attack, breakdown potential and film time constant (the early-versus-long-term
  link is the proposal's H5 question); the simulators' error sizes; every instrument's fast mode (fitted to the
  simulator's own detailed chain, not to the lab's instruments); gas-atomized lots and the partner-site offsets; and
  now round 6b's own additions above.

The audit also found two code issues it didn't exercise, left as they are and noted here: a tensile test whose three
bars all break before 0.2 % offset would raise a KeyError (`campaign.py` near line 901), and the crack-density
fallback in `_soundness` never runs at fast fidelity.

### 12.5 Why each lab stops, waits or keeps spending

Answered from tier 1's rows and event logs by [`out/twin6/checks/why6.py`](../out/twin6/checks/why6.py)
([`why6.md`](../out/twin6/checks/why6.md), [`why6.json.xz`](../out/twin6/checks/why6.json.xz)), with round 5 for
contrast. It runs no simulation, reads only committed files (all 192 event logs match their rows' hashes) and gives the
same output twice. Medians over 16 seeds; a range runs over a lab's six arms (three policies, two stock rules). "Idle"
means stretches of a week or more with nothing started at the stations that set the pace (the atomizer, and the first
fabrication step: printing for aluminium, small deposits for copper). Round 5's video asked these questions of money
that ran out; in round 6 money is tracked, not limited, so the answers change.

**The automated lab.**
* *Why it waits.* Days 0-196 it is building: $105-107k a week of capital, the in-house printer on day 180, the last
  capital payment on day 188, and the robot cell running around the clock from day 201. Its campaigns spend only
  $0.9-4k a week of their own money meanwhile, waiting on busy stations, people or crucibles (23-60 % of idle days) and
  the limit on work in progress (37-71 %). In year 2 it waits on busy stations (36-71 %), people's sign-offs (8-39 %)
  and the work-in-progress limit (11-25 %), never on money.
* *Why it keeps spending.* Once the cell runs it has the capacity and always has more to try: $6.1-14k a week on
  aluminium and $11-66k on copper in days 196-364 (fixed costs $12-13k a week), and $3.3-9.5k and $16-59k a week in
  year 2. It reaches the higher target by day 200-362 (aluminium) and 301-399 (copper).
* *Why it never stops.* Nothing tells it to. Its best-alloy curves stop improving around day 384-494 (aluminium) and
  439-583 (copper), but it keeps starting new designs (9.2-10.6 a week in aluminium, 5.6-49.1 in copper), and is
  still starting them in the last eight weeks in 191 of 192 campaign runs. No idle day in 192 runs was for money, and
  the policy proposed nothing on only 1 of 280,704 campaign-days.

**The conventional lab.**
* *Why it waits.* People and partners set its pace: busy stations or people cause 69-95 % of its idle days in days
  98-196 and 70-92 % in year 2, the work-in-progress limit the rest. Copper's first fabrication step, the partners'
  deposition sessions, goes without a start on 692-702 of the 730 days.
* *Why it keeps spending.* Slowly, because it isn't finished: it reaches the higher target in only 8-16 (aluminium)
  and 7-12 (copper) of 16 seeds, and spends $0.5-3.2k a week on aluminium and $0.7-1.1k on copper in year 2, against
  fixed costs of $1.4-1.8k a week.
* *Why it never stops.* The same as the automated lab: no stopping rule, and money doesn't stop it. It is still starting
  new designs in the last eight weeks in 160 of 192 campaign runs.

**Round 5, settled.** The automated lab ran out of money; it did not meet its aims under budget. It had spent 90 % of
its two campaigns' money by day 310-416, and after that 94-100 % of its idle days at the pacing stations were waits for
money; with the heuristic it reached the higher aluminium target in only 7-9 of 16 seeds. The conventional lab was
still spending because it spends slowly: with the heuristic and funnel it reached 90 % by day 584 stocked (14 of 16
seeds) and 722 lean (9 of 16); with BOFN and pKGFN it never did (0 of 64 runs) and ended with $90-126k left. The
video's "90 % spent" mark is the replayed seed's day, not an arm's median (the medians run from day 310 to 416).

**What it found that isn't right: the queue had no end** (`why6.md`, section 8). In tier 1, 380 of 384 campaign runs
book steps that start after day 730, 1,169,714 bookings in all, the latest on day 77,218 (the automated lab, pKGFN,
stocked, seed 5, copper). Nearly all are copper's blend screens in the automated lab: round 5's admission rule
(`Campaign5.gate_ok`) checks only the gating station, the MX-Lab's slot, and the steps after it (the in-house SEM,
prep, hardness, the robot and the operator) queue without limit. Round 5's money limit hid this; round 6 lifted it.
Each step is paid when it is booked, at the partner's price for its date, so that one run spent $60.6M on copper
($55.0M on partners and services) and another $11.2M. The heuristic's queues stay short (latest start day 814 in seed
0 of its automated arm); BOFN's reach day 17,397. So tier 1's copper spending in the automated lab's BOFN and pKGFN
arms is mostly work that could never have been done in the two years, and **tier 1's spending comparison should not be
read for those arms**.

**The queue rule** (`queue`, the fifth switch; `QUEUE`, `Campaign6b.gate_ok`). A lab doesn't book years of work
ahead: it starts something else. Round 6b admits an action only if, for every role its kind's routes have used (the
atomizer, a printer, the SEM, a partner's deposition slot ...), some station that could take that step now could
start it within 28 days of other bookings, together with the station's helpers (the robot cell's transfer in the
automated lab, an operator's hands-on time), which must be free at the same start. The probe is the step's own length
(a shorter one slips into the gaps between booked jobs), at most a working day's 8 h on a day calendar, as the route
books it. A partner's own lead time doesn't count, and a station that came online since counts (the lab's own MX-Lab
after the partner's). Otherwise the policy is told "capacity" and proposes again later. This is also Sterling's
note 1 ("when a run fails or exceeds a threshold, the robots need a different routine"), read as a time threshold.
Four weeks is an assumption. It bounds what is booked ahead to weeks, not exactly to 28 days: a route's later steps,
a lot's runs and a redo book on top. In the pilot's one-year run of the automated lab (heuristic and funnel, stocked,
seed 0), the latest booking started 44 days after the run's end for aluminium (a print's chain: the partner's print,
then the lab's density, prep and SEM) and 29 days after for copper (a lot's atomizer runs and powder QC). A first
version probed the stations without their helpers and missed the robot cell's queue: aluminium's latest booking was
then 163 days after the end, with 666 robot transfers booked past it (192 with the helpers). The queue rule should
matter most for BOFN and pKGFN, whose tier-1 queues ran longest; the cheap pilot below doesn't show that.

**Other things it found:** the rows' `spent` field leaves out most scale-up-stage money (up to $141,654; `why6.py` uses
the spending categories instead); lean stock makes 97-100 % of stock draws wait, 33-82 days on average; and the
automated lab's copper optimizers propose about 19,000 actions a day in year 2, of which about 0.1 % start (most are
turned away because a station is busy).

### 12.6 What the notes change: a pilot

A preview, not the grid ([`out/twin6/checks/dec4_pilot/dec4_pilot.md`](../out/twin6/checks/dec4_pilot/dec4_pilot.md);
its rows are `pilot.jsonl`, made by `run_batch.py` and summarized by `summarize.py`): the heuristic (aluminium) and
funnel (copper), both labs and both stock rules, one year at HPC scale 1 (round 5's candidate stream, not the grid's
64x), seeds 0 and 1, with the notes off (round 6 as tier 1 ran it) and on (all five switches); and seed 0 of the
automated lab, stocked, with one switch on at a time (EBSD left out: these policies never section a part). Two seeds
of the cheap policies can't separate an effect from seed-to-seed scatter, and the queue rule should matter most for
BOFN and pKGFN, which the pilot doesn't run.

| Lab, stock | Aluminium's first target, day, off → on (seed 0; seed 1) | Copper's first target | Latest booking with the notes, days after the year (aluminium / copper; seed 0; seed 1) |
|---|---|---|---|
| automated, stocked | 57 → 159; 141 → 158 | 359 → not in the year; 321 → 328 | 44 / 29; 3 / 13 |
| automated, lean | 113 → 183; 212 → 151 | not in the year either way; 354 → 342 | 300 / 298; 257 / 271 |
| conventional, stocked | 82 → 85; 240 → 234 | not in the year either way | 2 / 4; 24 / 9 |
| conventional, lean | 109 → 176; 186 → 250 | not in the year either way | 175 / 139; 268 / 139 |

* **The literature search is the biggest single change.** In seed 0 of the automated lab, stocked, the search alone
  moved aluminium's first target from day 57 to day 136 (its search ends on day 45) and copper's out of the year (it
  was day 359; its search ends on day 62). Failures alone moved aluminium's to day 84 and copper's to 361; noise alone
  changed neither much (57 and 358); the queue rule alone left aluminium's at 57 and pushed copper's out of the year.
  All five together: day 159, and copper not in the year. Seed 1's searches are shorter (31 and 20 days) and its
  targets moved less.
* **The queue rule keeps a stocked lab's bookings within weeks of the end:** 2-44 days after the year in the stocked
  runs with it on. In seed 0's single-switch runs without it (failures, seeding or noise alone), copper's latest
  booking was 645, 582 and 50 days after the year.
* **The lean runs still book far past the end, and that isn't the queue: it's metal.** In the automated lab's lean run
  (seed 0) a charge admitted on day 351 got its metal on day 664; the median wait for metal was 27 days for aluminium
  and 67 for copper, the longest 313 and 346. The queue rule counts other bookings, not supply, so it doesn't bound
  these. The tail is round 5's lean stock rule, unchanged here; a lab would hardly start a lot whose metal is ten
  months away, and a limit on supply waits like the queue's is the obvious next switch.
* **Spending moved both ways:** aluminium's campaign spending by -27 % to +7 % between paired runs, copper's by -12 % to
  +47 %. The automated lab's copper spending rose in all four pairs (10-47 %); why wasn't looked into.
* **Run time:** CPU seconds per run with all five on over off, paired by seed: automated lab 1.02, conventional 0.92
  (four pairs each; `checks/dec4_pilot.json`). The plan uses these for the heuristic and funnel. BOFN and pKGFN weren't
  measured and are taken as 1.

### 12.7 Checks

The engine these are for is twin tree `560e1ff` (commit `6ca6923`).

* **Tier 1's engine is unchanged.** With the switches off, `python -m twin.gpcheck6` matches tier 1's reference
  exactly: every probe group, the three short runs' rows, event logs and GP states, and the two late runs from the
  day-300 checkpoints. Tier 1's 192 rows' configs are `arms_pre`'s exactly (`test_arms_pre_is_tier1`).
* **Round 6b's own reference** (`checks/gpcheck_dec4.json`, `python -m twin.gpcheck6 write-dec4`): the same three
  short runs with all five switches on, 70 days longer (290 and 270 days; at 220 days the conventional lab's copper
  had fitted no GP node yet, because of its literature search). `check` compares both references, and the slices'
  workflow runs `check`, so tier 1b's jobs check round 6b's engine before they make a row. On the engine above,
  `check` gives exit 0 on both (`checks/gpcheck_check_6ca6923.json`, 305 s with four workers on this job's EPYC 7763).
  It found one fault first: on `4b502cb` the two late runs looked tier 1's checkpoints up in `arms`, which is now tier
  1b, and failed; they now look in `arms_pre` (`gpcheck6.late_cfg`, tested). Writing the reference found another: the
  queue rule's probe asked a day-calendar station for a whole step, which a lot's charge cups (about 40 min a cup)
  can't fit into one working day ("could not book shop"). The checkpoint-resume check (`python -m twin.gpcheck6
  resume`: each run stopped half way in one fresh interpreter, carried on in another and compared with its reference
  in row, event log and GP state) gives exit 0 for all eight runs, tier 1's five and round 6b's three
  (`checks/gpcheck_resume_6ca6923.json`).
* **Tests** (`twin/tests/test_round6b.py`, 14 tests): the switches and run ids; `arms_pre` against tier 1's committed
  rows; the timings of `r6b_` groups; the failure floor; the seeding gate (and that it survives a checkpoint's
  pickle); a run with every switch off in round 6b's classes giving round 6's run; a 330-day run with all on (no
  proposal before a search ends, the search's cost booked as labour, every failed atomizer run redone or its lot
  stopped, EBSD in house only once the detector is online); the atomize node's data leaving out the runs read as
  transient; parts' scatter drawn once and the instruments' weekly offsets; noise alone; the queue rule; and its probe
  (a working day's 8 h at most, the robot cell and operators searched too, nothing booked and no random number drawn);
  and the late runs' lookup. Round 6's tests now pin round 6 (`dec4=False`), and its checkpoint test runs both
  engines. On the final engine all 14 pass, and so do the checkpoint test's four cases; round 6's other 19 tests and
  the market's 3 passed on the engine before the queue probe's two fixes and the late runs' lookup, none of which they
  reach.

### 12.8 Tier 1b

**Planned, not run.** [`out/twin6/slices/tier1b.json`](../out/twin6/slices/tier1b.json) (`python -m twin.bench6 plan
arms --name tier1b --jobs 16`, on twin tree `560e1ff`): tier 1's 192 runs with all five switches (ids `r6b_...`),
484 CPU-hours in 16 jobs, 2 waves on EPYC 9V45 runners (about 9.3 h of wall-clock) or 4 on EPYC 7763 (19.6 h). That
is the same as tier 1, since the notes barely change the measured run times. To run it, dispatch *twin round 6 slices*
(`.github/workflows/twin-slices.yml` on `main`) with branch `claude/twin-round6` and plan
`out/twin6/slices/tier1b.json`, then each next wave with `resume_run_id`, as for tier 1
([`slices/README.md`](../out/twin6/slices/README.md)). Its rows go to `runs/arms.slice-tier1b-<k>.jsonl`. Any change
to `twin/` before then needs a new plan, because the jobs refuse any other tree. (Re-cut on twin tree `4dcbd5c`, commit
`a652280`, with the same jobs: 13.14.) [`left.md`](../out/twin6/left.md):
484 core-hours left in tier 1b, about 3,570 in tiers 2-5.

### 12.9 Left for later

* The simulators' errors are still redrawn at every call (12.4). A fixed error field over composition is the fix.
* A measured result past a threshold has no routine of its own. An aluminium build that comes out unsound (density
  under 98 % or crack density 0.3 or more) was already dropped from the chain by BOFN and pKGFN
  (`opt/policies2.py`, `advance2`), and round 6b didn't change that. The thresholds round 6b adds are a failed run
  (12.1) and four weeks of booked work (12.5).
* Issue 274's damage rule (a transient failure taking the atomizer down for weeks) is left out (12.1).
* A limit on supply waits for the lean stock rule, like the queue's on bookings (12.6): added as a switch, off
  (13.4).
* A pilot of BOFN and pKGFN with the notes: their run times with the notes are taken as tier 1's.
* Tier 1's copper spending in the automated lab's BOFN and pKGFN arms should not be read (12.5). Tier 1b replaces it.

## 13. Round 6 so far: tier 1 as the baseline (PR 427, 2026-12-05, second job)

Sterling, on PR 427 (2026-12-05 18:51 UTC, [comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7443502913)):
"Round 6: fold tier 1 as the baseline, write the analysis module, and write round 6 up so far. No new grid rows, no
waves dispatched and no video in this run." This job folded tier 1's rows, counted what tier 1 booked after day 730,
added a supply limit as a switch (off), wrote [`twin/like6.py`](../twin/like6.py) and its tables, and wrote this
section. It made no new row and dispatched nothing.

> **Every number in this section is tier 1's**: twin tree `e3d828c`, every Dec 4 switch off, and the queue without an
> end. Tier 1b (the same 192 runs with the five switches on) replaces every one of them. `twin/like6.py` reads tier
> 1b's rows instead, unchanged, once all twelve of its arms have 12 seeds.

### 13.1 Tier 1, folded as the baseline

Tier 1's 192 rows (2 labs × 3 policies × 2 stock rules × 16 seeds, two years each) are now one file,
[`runs/arms_pre.jsonl.xz`](../out/twin6/runs/arms_pre.jsonl.xz), folded from the 16 slice files with `python -m
twin.bench6 fold`. Its label is in [`runs/README.md`](../out/twin6/runs/README.md): engine tree `e3d828c` in every row
(none dirty), the pin `portable`, every Dec 4 switch off (no `dec4` key, run ids `r6_...`), the queue without an end,
money tracked, the CPUs each job ran on, and the file's sha256. All 192 event logs are kept in `out/twin6/events/`.
Checked before folding, as asked on PR 405: each of the plan's 192 runs appears exactly once (192 run ids, the same set
as [`slices/tier1.json`](../out/twin6/slices/tier1.json)); every row is clean (`twin_dirty` false) on tree `e3d828c`
under the pin `portable`; and every job's GP check passed before it made a row. On four jobs whose last wave ran on an
Intel Xeon (`slices/tier1/job-{2,7,13,16}/gpcheck.json`), torch's BLAS and vector-math probe groups differ from the AMD
reference in the last bits while every run's row, event log, GP state and network output match: the one case the
workflow accepts, with a warning (Sterling allowed Intel runners on 2026-11-28).

### 13.2 What tier 1 booked after day 730

[`out/twin6/checks/late6.py`](../out/twin6/checks/late6.py) ([`late6.md`](../out/twin6/checks/late6.md)) reads every
event log and prices each booking as the engine charged it: the station's fee and hourly rate, drifted 3 % a year to
the day the step starts. Priced that way, the partners' and core facilities' fees match each row's own
`partners_services` to the dollar in 360 of 384 campaign runs, and within 2.4 % in all.

* **Why one copper run spent $60.6M.** Seed 5 of the automated lab with pKGFN, stocked: $55.8M of its $60.7M on copper
  paid for 41,799 bookings that start after day 730, the latest on day 77,219. At day-0 prices those bookings would
  cost $1.41M; the drift to their start dates (about 520 times by the last of them) made up the rest. 5,931 of its 10,779
  blend screens start after day 730. To day 730 it spent $4.85M with those fees out, about $2.75M with their stock out
  too.
* **Per arm** (shares pooled over each arm's 16 seeds; the latest start a median over seeds). Bookings that start after day 730 are under 2 % of all bookings in the
  stocked heuristic and funnel arms of both labs, 1-7 % in the conventional lab's stocked BOFN and pKGFN arms, 5-17 %
  in the lean arms, and 16-31 % in the automated lab's stocked BOFN and pKGFN arms. The latest start is day 736-1,134
  in most arms (median over seeds), but day 4,982-8,405 in the automated lab's copper with BOFN stocked and pKGFN
  stocked and lean. Their fees are 0-5 % of a campaign's booked money: the most is $187k of $4.51M (automated, BOFN,
  stocked, copper). The robot cell's transfers and the operators' time are
  booked beside almost every station job, so the count of helpers' jobs after day 730 repeats the bookings'.
* **Spending to day 730** (fees out; [`late6.md`](../out/twin6/checks/late6.md), section 4, and `tables6.md`,
  section 4): the automated lab's own money (both campaigns) $2.0-4.7M, the conventional lab's $0.20-0.50M. What stays
  high to day 730 is stock, not fees: the automated lab's copper stock with BOFN and pKGFN is $3.5M stocked and
  $1.6-1.7M lean. Stocked, two thirds of it is atomizer plates and hBN nozzles (one of each a run), then copper powder,
  copper bar and DED substrates. **Superseded by tier 1b**, whose queue rule stops the late bookings at the
  source.

### 13.3 What else bounds spending in tier 1b, and the DED blend screen's capacity

Round 6 removed every money gate (the budget, the spending plan, the stock caps tied to money, the optimizers' cap on
blend screens). What is left, in tier 1b:

* **The queue rule** (on): an action is admitted only if every role and helper its route needs could start it within
  28 days of what is already booked (12.5).
* **Capacity**: every station is physical (its units, its calendar, breakdowns and repairs, an operator or the robot
  cell beside it). In tier 1 capacity only delayed work, because admission didn't look past the gating station; with
  the queue rule it limits what is admitted.
* **The gate** (round 5, `gate_ok`): an action is admitted only if its gating station (for a blend screen, the MX-Lab
  after the doser) could start it with at most 2 h of other work ahead (`GATE_W`; plus shipping, for a partner). It
  looks at that one station and nothing after it.
* **The work-in-progress limit** (round 4, `KANBAN_WEEKS`): a new powder lot starts only while fewer lots are waiting
  for their first build (aluminium) or deposit (copper) than two weeks of that step's capacity, and at least 3. On
  partner slots alone that is 6 for aluminium (two MIDI builds and one 3D Powder Tech build a week) and 3 for copper
  (one MX-Lab session in 30 days), which holds for the conventional lab throughout; once the automated lab's own
  printer and MX-Lab are online it is several times that. A blend screen, or any step on a lot that exists, isn't
  counted.
* **Decision windows and sign-offs** delay a decision (a review: 0.5-2 days, a meeting: 2-4 days, medians, in the
  conventional lab), and a person signs off a costly action in the automated lab. They delay; they don't cap how much
  is started once decided.
* **Stock**: stocked arms buy ahead by a reorder point; a lean charge waits for its metal for as long as it takes.
  Nothing bounds that wait (the supply switch below is the proposal).

**The DED blend screen has a physical capacity.** Each one books the powder doser (0.5 h), the MX-Lab (3 h), prep
(1 h) and the SEM (1 h), then hardness (0.25 h), with the robot cell's transfer and an operator's time beside them
(`round5.CU_STEPS["blend_ded"]`). Until the lab's own MX-Lab is online
(day 186-414 in the automated lab's BOFN stocked arm, median about 228) there are only the partner's half-day sessions
at Utah (tier 1 used 6-10 hours of them a quarter in seed 5). After that there is one in-house MX-Lab, 24/7, with a
breakdown every 500 h on average and 48 h to repair: at most 8 blend screens a day, about 7 after breakdowns. Tier 1
kept it 91-93 % busy in its busiest quarter (BOFN and pKGFN). What tier 1 lacked was a limit on admission: the gate
checked the MX-Lab's slot and nothing downstream, so admitted screens queued for years at the SEM, the robot cell and
the operators (`late6.md`, section 3). In tier 1b the queue rule covers those steps too.

### 13.4 A supply limit, as a switch (off), and its pilot

**The switch** (`supply`; [`twin/round6b.py`](../twin/round6b.py) `SUPPLY`). It isn't one of the Dec 4 switches
and is off unless given: `opts['supply'] = dict(max_d=28.0)`, from `bench6._cfg(..., supply=28)` or `supply=28` on the
command line, and run ids end `_supply28` (the pilot's, one year long, `_supply28_d365`). With it on, a lot (a new one or a top-up) or a copper blend screen is not
admitted while an item its bill needs is short on hand and is to come from an order already open that arrives more
than 28 days out, or more than the item's quoted lead if that is longer; the policy is told "capacity" and proposes
again later. Two choices the code forced: a fresh order is never refused (lean stock orders only for a charge, so a
refused lot would never trigger its order), and the limit is the longer of 28 days and the item's quoted lead (the
atomizer plates are quoted at 56 days). The probe reads the stores only: no order, no consumption, no random number.
No experiment uses it, so every grid id and every row without it is as before: `bench6.by_id()` gives the same 1,584
ids, and five new tests in `twin/tests/test_round6b.py` cover it (42 of round 6's and 6b's tests pass with it).

**The pilot** ([`checks/supply_pilot/supply_pilot.md`](../out/twin6/checks/supply_pilot/supply_pilot.md); rows
`pilot.jsonl`, made by `run_pilot.py`; every wait labelled by `why_waits.py`). The heuristic and funnel, **lean**
stock, seed 0, one year at HPC scale 1, all five Dec 4 switches on, without → with the limit. One seed of the cheap
policies: a preview, not a result.

| Lab | Campaign | Charges waiting over 90 days | Longest wait (days) | Latest booking, days after the year | First target (day) | Lots | New alloys tested | Own money | Refused by the limit |
|---|---|---|---|---|---|---|---|---|---|
| automated | aluminium | 123 → 29 | 313 → 221 | 300 → 206 | 183 → 287 | 419 → 81 | 147 → 29 | $321k → $77k | 3,697 |
| automated | copper | 50 → 21 | 346 → 277 | 298 → 236 | not in the year → 364 | 23 → 16 | 2 → 4 | $237k → $94k | 1,874 |
| conventional | aluminium | 16 → 12 | 179 → 249 | 175 → 114 | 176 → 185 | 65 → 70 | 24 → 26 | $78k → $98k | 216 |
| conventional | copper | 15 → 7 | 277 → 197 | 139 → 76 | not in the year either way | 14 → 15 | 1 → 1 | $64k → $46k | 441 |

* **What it fixes.** No lot waits more than 56 days behind an order already open (without the limit, up to 143 days
  in the automated lab and 168 in the conventional one). Charges waiting over 90 days fall by half or more in three
  of the four campaigns, and the last bookings come 61-94 days earlier.
* **What it doesn't.** Every wait over 90 days that is left is a fresh order at a random lead, which the limit never
  refuses (mostly the atomizer plates, quoted at 56 days but spread widely, and copper's hBN nozzles), or a redo's new
  cup after a failed run, which it doesn't probe. The year still books work 76-236 days past its end.
* **What it costs.** The automated lab's aluminium loses most of its year: 81 lots instead of 419, and its first
  target on day 287 instead of 183. Part of that is round 5's lean rule, which readies a charge when the earliest
  open order arrives even if earlier charges have spoken for it, and so flatters the run without the limit. The
  conventional lab barely moves.

**Off in tier 1b's plan.** Whether it is on for the rest of the grid is Sterling's call (13.15). It would apply to
any arm with the option on: the probe doesn't look at the stock rule, and stocked arms' charges wait for stock too
(13.8). The pilot ran lean stock only. As built it bounds waits behind open orders but not fresh ones, so turning it on would be a half-measure
unless fresh orders whose lead runs past the limit are held too.

### 13.5 Round 6's targets

Round 6 had no targets of its own. They are now:

| Target | Aluminium | Copper |
|---|---|---|
| T1: the best existing alloy on this synthetic benchmark | 0.4232 | 0.5559 |
| T2: halfway from it to the best alloy | 0.6393 | 0.6565 |
| T3: three quarters of the way (new; to confirm) | 0.7474 | 0.7069 |

**Why.** Round 6 changed what limits the labs (money is tracked, not limited), not the synthetic truths, the search
spaces or round 2's oracle, so round 5's two targets keep their meaning and keep round 6 comparable with rounds 3-5.
With no budget, a target is reached when the work gets there, and its cost is reported beside it. T3 is new: the
automated lab's BOFN and pKGFN reach T2 at most 24 days after T1 (Kaplan-Meier medians), because their first good
alloy clears both, and they end at 0.81-0.82 (aluminium) and 0.73-0.74 (copper) against the oracle's 0.855 and
0.757.
T1 and T2 can't say how far past that first good alloy a lab gets; T3 can. It was chosen after seeing tier 1, so it's
Sterling's to confirm or replace before tier 1b is read. Its definition is in `twin/like6.py` (`targets`).

### 13.6 What tier 1 shows, both labs

From [`out/twin6/tables6.md`](../out/twin6/tables6.md) (section numbers below are its own) and
[`like6.json`](../out/twin6/like6.json). Medians over 16 seeds. Tier 1's numbers, to be replaced by tier 1b's.

* **Like with like (section 1).** The conventional lab's median day over the automated lab's, the same policy in both.
  Both stocked: aluminium 1.1-1.2x to T1, 1.2-1.6x to T2; copper 1.0-1.4x to T1, 1.3-1.7x to T2. Both lean: aluminium
  1.1-1.9x to T1, 1.7-1.9x to T2; copper 1.2-1.5x to T1, 1.4x to at least 2.4x to T2. To T3 the conventional lab often
  doesn't get there: aluminium 1.8-2.3x or more with BOFN and pKGFN, copper at least 1.3-2.2x.
* **Where it doesn't win.** Both stocked, the automated lab is not clearly faster to T1 or T2 in either campaign with
  any policy: every interval starts below 1 (aluminium 1.1-1.2x to T1, intervals from 0.70-0.99, and 1.2-1.6x to T2,
  from 0.85-0.99; copper 1.0-1.4x to T1, from 0.79-0.87, and 1.3-1.7x to T2, from 0.85-0.97). It is clearly faster
  only to T3: aluminium's with BOFN and pKGFN (1.9-2.1x, from 1.4-1.5), and copper's, which the conventional lab
  reaches in at most 3 of 16 seeds. Both lean, it is clearly faster except to aluminium's T1 with the heuristic (1.1x,
  0.85-1.52) and copper's T1 with pKGFN (1.2x, 0.96-1.72), with BOFN's on the line (1.2x, from 1.005). With the
  automated lab lean and the conventional lab stocked, the conventional lab gets to aluminium's T1 first (0.8-0.9x)
  and to copper's T1 with BOFN and pKGFN (0.9x), and the two are even to aluminium's T2 with BOFN and pKGFN
  (0.9-1.0x); every one of those intervals reaches 1: stocking matters as much as the lab there. Paired by seed, both stocked, the automated lab got to copper's T1 first in only 9-10
  of 16 seeds (`tables6.md`, section 1's paired differences).
* **Money by category, to day 730 (section 4).** The automated lab: its campaigns' own money $2.0-4.7M (stock is
  71-84 % of it), and the lab's own $5.8-5.9M (new capital $4.16M, used $68k, the facility $1.15M, labour
  $0.41-0.52M). The conventional lab: own money $0.20-0.50M (partners and services are two thirds of the heuristic's
  aluminium money), and the lab's $0.18-0.24M (no capital: its equipment is there on day 0). Over time, the automated
  lab's own money comes to $2.89-2.90M by day 91 and $4.65-4.67M by day 182, most of it capital ($2.46M and $4.02M).
* **Money to each target (sections 1 and 5).** The conventional lab spends less of its own money to get there:
  0.4-0.9x the automated lab's for aluminium and 0.1-0.5x for copper (the automated lab's copper blend-screen stock;
  at least 0.6x for the funnel's T2, both lean, where the conventional lab got there in 7 of 16 seeds). With each
  lab's own money paid by then added, the automated lab's T1 costs $1.9-3.4M and the conventional lab's $41-133k.
* **Per new alloy tested, with fixed costs from the day each item is online (section 5).** Automated: aluminium $3.9k
  (heuristic, lean) to $20k (BOFN $18-19k, pKGFN $17-20k), copper $7.9k (funnel, stocked) to $105k (BOFN and pKGFN,
  stocked). Conventional: aluminium $5.8k to $51k, copper $39-54k. Booking each item's fixed costs from its online
  day, not day 0 as round 5 did, takes the automated lab's two-year fixed costs from $2.47-2.58M to $2.11-2.22M (about
  14 % less), and its cost per alloy down 9-11 % for aluminium and 2.5-6 % for copper. The conventional lab's
  equipment is all there on day 0, so nothing changes for it. An item bought used is depreciated at what was paid for
  it. The fixed costs are shared 2 : 1, except the hands-on hours, which each campaign carries by the operators' hours
  it booked (aluminium's share: 56-69 % in the automated lab with the heuristic, 25-44 % with BOFN, 76-82 % in the
  conventional lab).
* **The shared stations (section 6).** The conventional lab has 26 station roles, the automated lab the same 26 and
  its robot cell. A partner that offers so many sessions in so many days (Utah's MIDI and MX-Lab, Mines' X2, Valimet,
  Ames, 3D Powder Tech) is measured against those sessions, not its calendar. In the automated lab the atomizer binds
  in every arm (79-90 % in its busiest quarter); copper's MX-Lab, its own with BOFN and pKGFN (91-93 %) and Utah's
  sessions before that is online (83-95 % with BOFN and pKGFN, 76 % with the funnel stocked); the operators with BOFN
  and pKGFN stocked (79-80 %); and, with the funnel, copper's immersion tanks (73-94 %) and Ames's atomization
  sessions (74-80 %; one session in 300 days, so taken over the whole run). Besides these, the operators run 49-68 %
  in the other arms, Ames 49-59 %, Mines' X2 32-57 %, the immersion tanks up to 56 % and Utah's MIDI up to 50 %; every
  other role stays under 40 %. In the conventional lab the atomizer binds (85-90 % stocked, 74 % lean with the
  heuristic, but 62 % lean with BOFN and pKGFN), and so do the partners' sessions for copper's deposits in every arm,
  Utah's MX-Lab (84-95 %) and Mines' X2 (82-100 %), and Utah's MIDI with the heuristic stocked (72 %). Its other roles
  stay at or under 60 % (3D Powder Tech's sessions, heuristic, stocked), most under 30 %.
* **Idle time (section 7).** At the pacing stations, idle stretches of a week or more are a busy station, person or
  crucible (46-71 % of idle days in the automated lab, 67-86 % in the conventional), the limit on work in progress
  (23-42 % and 13-32 %), a person's sign-off on a costly action (automated lab, 5-13 %) and the policy waiting for
  results (0-3 %). Never money.
* **Decisions (section 8).** People decide everything in the conventional lab: per campaign, 88-392 decisions held for
  a review (medians 0.5-2.0 days) and 7-168 for a meeting (2.1-3.9 days). The automated lab decides by itself, except
  aluminium's heuristic, which is a person's rule: 940-954 decisions held for a meeting (3.2-3.4 days).
* **Crucibles (section 9).** The automated lab's pre-coated pools (8 for aluminium, 6 for copper) arrive on days 43 and
  35; the derived atomizer cycle starts on day 201, when the cell is integrated (median; days 161-248 over seeds). The
  conventional lab's pools of 3 arrive on the same days. Runs that waited for a crucible: 0-6 a run (median).
* **HPC (section 10).** At 64x, 256 cores run at 100 % for both years in every arm: 89.7M candidates evaluated a
  campaign, 2.8-3.0M seen by the policies.
* **The atomizer's busiest week (section 11).** The conventional lab's atomizer never exceeds the people's limit of 8 a
  week: its busiest week is 8 in every arm, and it runs at 8 in 16 weeks of 104 (median a seed), 8 in the lean BOFN
  and pKGFN arms. The
  automated lab is at 8 for 1-4 weeks before its cell is integrated, and runs up to 76 a week after.

### 13.7 Why each lab stops, waits or keeps spending

From [`why6.md`](../out/twin6/checks/why6.md) (12.5), in plain words, with what the Dec 4 notes changed in the pilot
(12.6: the cheap policies, one year, seeds 0 and 1).

**The automated lab.** For its first 200 days it is being built: it spends about $106k a week on equipment, and its
campaigns wait for the space, the stations and the robot cell (busy stations or people, and the limit on work in
progress). From day 201 the cell runs around the clock. Then it waits only for busy stations (the atomizer, its
MX-Lab), for people (operators, sign-offs) and for the limit on work in progress; never for money. It keeps spending
because it has the capacity and always has another alloy to try: $6-14k a week on aluminium and $11-66k on copper in
the rest of year 1. It never stops, because nothing tells it to: its best alloys stop improving around day 384-494
(aluminium) and 439-583 (copper), but it is still starting new designs in the last eight weeks in 191 of 192 campaign
runs. *What the notes change:* the literature search comes first, so its first experiments start later (aluminium's
first target moved from day 57 to 159 in seed 0, stocked, and copper's out of the year); and the queue rule keeps its
bookings within 3-44 days of the end when stocked. Lean, its charges still wait months for metal.

**The conventional lab.** People and partners set its pace: a busy station or a person causes most of its idle time,
and copper's first fabrication step, the partner's deposition sessions, spends 692-702 of the 730 days in stretches
of a week or more without a start, almost all of it waiting for a free session. It keeps spending, slowly, because it isn't
finished: it reaches the halfway target in only 8-16 (aluminium) and 7-12 (copper) of 16 seeds. It never stops either:
it is still starting new designs in the last eight weeks in 160 of 192 campaign runs. *What the notes change:* stocked,
its first targets barely moved (aluminium day 82 → 85 and 240 → 234) and its bookings ended 2-24 days after the year;
lean, its first aluminium target came later (109 → 176, 186 → 250) and its bookings ran 139-268 days past the year,
again from metal.

**Neither lab ever stops.** A stopping rule would be one of three, and none is added:
1. *A target met*: stop a campaign when its best new alloy reaches T2 (or T3). Its cost to that target is then its
   whole cost.
2. *A plateau*: stop when the best new alloy hasn't improved by more than a set amount (say 0.005 of utility) in a set
   time (say 12 weeks). Tier 1's automated curves flatten around day 384-583.
3. *The horizon*: admit nothing whose results can't come back by day 730. The queue rule's 28 days is a soft version.

### 13.8 The purchasing look-back

What should have been bought, and when, to avoid the stockouts (`twin/like6.py` `lookback`; `tables6.md`, section
12). From what every seed actually used each week, a schedule for each item that ran short: an order every 8 weeks,
placed one 90 % lead time ahead (never before day 0), for the use until the next order arrives, net of what is on
hand. Bought for the heaviest seed's use, it avoids every stockout that can be avoided in every seed.

* **Some stockouts can't be avoided from day 0.** The long-lead items are needed in the first weeks: atomizer plates
  (129 days at the 90th percentile, the ordering office's delay and a failed channel included, though not a commodity
  shock), hBN nozzles (114), Zr (101), Ti powder (90), Mn (83), Al-5Li (75), Sc (74), Ce (62) and the graphite
  crucibles (57; two for aluminium and one for copper are on hand on day 0). In every arm, 56-101 item-weeks of
  shortage fall before an order placed on day 0 can arrive. That is the price of "t = 0 is when the money arrives": only buying before it, or a faster channel,
  avoids them.
* **The rest can be.** The schedule avoids them all at about what the stocked arms actually spent on stock
  (automated, BOFN, stocked: $3.23M at day-0 prices against $3.46M bought for copper, $489k against $409k for
  aluminium), and leaves $0.1-1.2M of stock at the end in the automated lab, $7-25k in the conventional.
* **Where the stocked arms' stockouts come from.** 20-67 % of their charges waited for stock. In the conventional
  lab a quarter to a half of its stockouts come in the first 90 days, from the long leads. In the automated lab nearly
  all come later, after the cell comes online around day 200 and weekly use jumps many times over (with BOFN,
  stocked, the aluminium charge-cup rod goes from about 0.4 kg a week in weeks 4-21 to about 3.8 kg in weeks 30-99,
  medians over seeds; 2.7-7.2 kg by seed). The schedule's first orders for the automated lab's BOFN stocked
  arm are in `tables6.md`, section 12.

### 13.9 The replay seed

**The rule** (`twin/like6.py` `median_seed`): for the replayed arm and the conventional arm with the same policy and
stock rule, take each lab's days to T1 and T2 on both campaigns (eight numbers a seed; 730 if never). A seed's distance
on each is how far it is from that arm's median, in interquartile ranges over seeds (at least 7 days). Pick the seed
whose largest distance of the eight is smallest; ties go to the lower seed. Round 5 picked the automated arm's median
alone. A replay never changes seed: both labs, both campaigns, one seed.

**The pick** for the video's arm (automated, BOFN, stocked, beside the conventional lab's BOFN, stocked): **seed 6**,
no further than 0.27 interquartile ranges from any of the eight medians. Every seed's eight distances are in
`tables6.md`, section 14; each automated arm's own pick by the same rule too (seeds 2-13, largest distances
0.27-0.86).

### 13.10 Copper's result, as a finding under the model's scheduling assumptions

Sterling asked on PR 393 (2026-11-26 02:49 UTC, [comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181151870))
to word copper's result "as what this simulation found under its current scheduling assumptions". That was never
answered: the run that was to do it failed while still waiting for two other runs to finish, and nothing was posted
after it. In tier 1's terms:

> Under tier 1's scheduling assumptions, tiered screening did as well as BOFN and pKGFN on copper in the automated
> lab, or better: stocked, the funnel's median day over the optimizers' was 0.9-1.0x to T1 and T2 and 0.6x to T3 (16
> of 16 seeds by day 328, against 11 of 16 by day 541-554); lean, 0.7-0.9x to all three. In the conventional lab they
> were about even to T1 (1.0-1.2x, intervals 0.6-1.6); to T2 the optimizers' medians were ahead (the funnel 1.2x as
> long stocked, at least 1.3x lean), though no interval closes; and neither reached T3 in more than 3 of 16 seeds.
> This is a finding about the model, not about copper.

The assumptions it rests on: each policy proposes one action at a time and a step takes the first free station; round
5's gate looks only at an action's gating station (for a blend screen, the MX-Lab); a 30-day immersion holds a tank for its whole month; and tier 1's
queues had no end, so the optimizers' blend screens queued for years and their copper stock was bought for work that
couldn't happen in two years. Tier 1b's queue rule changes the last of these, and may change the result.

### 13.11 Sterling's standards, and where round 6 shows them

From his pings on PRs 394, 400 and 405 (2026-11-26 to 11-27), his notes and comments on PR 427, the three he
added on 2026-12-05, his answers to round 6's six decisions later that day (rows 65-72, and the rows they
changed: 1, 3, 4, 21, 28, 41, 53, 54, 56, 58, 59 and 62; section 14), his answers to round 6c's three on
2026-12-09 (rows 73-76, and the rows they changed: 3, 21, 41, 70, 71 and 72; section 15), and his answers to round
6d's three later that day (rows 77-79, and the rows they changed: 3, 41, 73 and 74; section 16). *Where* points to this file's sections, `tables6.md` (T) and the checks.

| # | Standard | Asked | Where round 6 shows it | Still missing |
|---|---|---|---|---|
| 1 | Like with like, four ways: both lean, both stocked, the two mixed pairs | PR 394, 11-26 | T1; 13.6 (tier 1) | Round 6c's arms are all stocked, since metal is never waited for (decision 3, 14.4), so the four ways stay tier 1's |
| 2 | The same policy in both labs, beside the rule-of-thumb conventional lab | PR 394; PR 405, 11-27 | T1 (every row is one policy in both labs; its heuristic and funnel rows are the conventional lab's rule of thumb); T2 (every arm) | - |
| 3 | Stocking as its own effect, never the lab's factor | PR 400, 11-27 | T1's mixed pairs; T3's stock table (tier 1); round 6c's pilot against the reorder rule with the same draws (14.7); experiment `nostock` (14.4); round 6d's pilot, metal and the consumables each against the reorder rule (15.2); experiment `nocons` (16.2) and round 6e's pilot (16.4) | `nostock` and `nocons` not run |
| 4 | Two targets: the best existing alloy on this synthetic benchmark, and halfway | PR 394 | 13.5; T | - (T3 kept: decision 4) |
| 5 | Paired intervals, counts, lower bounds where an arm misses in some seeds | PR 394 | T1-T3 (bootstrap intervals, `>=`, hits; T1's paired differences and who got there first) | - |
| 6 | Cost on one stated basis per table, saying what's left out | PR 394; PR 400 | T4-T5 (each table states its basis) | - |
| 7 | Round 3's economics: fixed costs, cost per alloy, cost to each target with equipment | PR 400, 11-27 | T5; 13.6 | - |
| 8 | Round 4's three plans under the facility window | PR 400; PR 405 | Experiment `plans` (tier 2) | Not run |
| 9 | Say plainly where the automated lab doesn't win | PR 400 | 13.6 | - |
| 10 | One set-up per table; rows record which notes they include | PR 400 | Every row's `opts` and run id; `like6` reads one tier at a time; 13.1 | - |
| 11 | Every sensitivity with BOFN and pKGFN too | PR 405, 11-27 | `bench6.EXPERIMENTS` (tiers 2-5) | Not run |
| 12 | At least 12 seeds an arm, 16 where possible | PR 400; PR 405 | 16 seeds in tier 1; `like6` reports only arms with 12+ | - |
| 13 | Recheck claims made on few seeds | PR 405 | Tier 1 is 16 seeds throughout | - |
| 14 | An event log for every row, compressed | PR 394; PR 400 | `out/twin6/events/` (all 192) | - |
| 15 | Replay a typical seed, and say which | PR 394; PR 400 | 13.9 | - |
| 16 | One seed for both campaigns, no switching | PR 400 | 13.9 (both labs too) | - |
| 17 | Reruns reproduce committed rows exactly | PR 394; PR 405 | `twin.gpcheck6` (12.7) | - |
| 18 | Rows record pin, CPU, commit and a clean `twin/` | PR 400; PR 405 | 13.1; `runs/README.md` | - |
| 19 | Slice rows checked before folding | PR 405 | 13.1 (each planned run once, clean, one pin, every job's GP check passed) | - |
| 20 | GP rows that reproduce on any CPU; a hashed GP check in every slice | PR 405 | Section 5; 12.7 | - |
| 21 | The horizon: five years from the day the money arrives, read at two, three and five; and a decade run (two years until 12-05) | PR 400; PR 405; PR 427, 12-05 | 14.5: `arms` at `days=1826`, `decade*` at `days=3652`, `round6c.readouts`; tier 1's rows are two years | Not run; the decade's automated networks go to BYU's supercomputer (15.4) |
| 22 | All money at t = 0, no tranches | PR 400 | Section 1 | - |
| 23 | Money not limited for either lab, only tracked | PR 405; PR 427, 12-05 | Section 1; `r6.money.gates_removed` | - |
| 24 | Spending over time by lab, campaign and category; to each target; per alloy, with and without fixed costs | PR 405 | T4-T5; 13.6 | Over time by category is in `like6.json` (`arms.*.spend`) only; T4 shows totals |
| 25 | The conventional lab: the same money and time, its existing facility, both stock rules | PR 400 | Every arm | - |
| 26 | Facility ready day 60-100; equipment installed once space is ready | PR 400 | Round 5's facility window, kept | - |
| 27 | Real experiments from day 0, moving in house | PR 400 | Round 4's parallel plan, kept | - |
| 28 | Used equipment where realistic, chosen by a rule; report what it bought | PR 400 | T13; section 2; round 6c's trade-off (14.1-14.2, `market6c/decisions.md`) | - |
| 29 | Used prices, leads and risks from the market survey (issue 424) | PR 405 | Section 2; T13 | - |
| 30 | Every assumed number labelled a stand-in, with reasons | PR 400 | `twin/` sources; sections 2-4 | The queue's 28 days and the supply switch's limit are assumptions |
| 31 | Every Al and Cu step checked against the real process; copper's missing steps added | PR 400 | Round 5's steps, kept | - |
| 32 | Each shared station's use by campaign, and which bind | PR 400 | T6; 13.6 | - |
| 33 | The conventional atomizer at most 8 a week | PR 400 | T11; 13.6 | - |
| 34 | The automated atomizer 24/7, shared as needed | PR 400 | Round 5's cell, kept; T11 | - |
| 35 | The automated cycle derived step by step, labelled a design target | PR 400 | Round 5's derivation | - |
| 36 | Atomizer cycle sensitivity (derived, 3 h, slow) | PR 400; PR 405 | Experiment `atom` | Not run |
| 37 | Pre-coated crucibles explicit; the day the derived cycle starts | PR 405 | Section 3; T9 | Late-crucible sensitivity not run |
| 38 | A window for every human decision | PR 400 | Round 5's windows; T8 | - |
| 39 | The automated lab's own decisions hourly; sign-offs get a window | PR 400 | T7-T8 | - |
| 40 | Decision-time sensitivity (none, nominal, slow) | PR 400; PR 405 | Experiments `dec_none`, `dec_slow` | Not run |
| 41 | Stock by a reorder point with safety stock; report stockouts and cost | PR 400 | T12; for metal, round 6c's generous stock (14.4) and its cost (14.7); for argon, the plates, the crucibles, the hBN nozzles and the BN spray, round 6d's `consum` (15.1) and its cost (15.2), sized from each lab's own use by round 6e (16.1, 16.4) | - |
| 42 | A purchasing look-back | PR 400; PR 427, 12-05 | 13.8; T12 | - |
| 43 | Idle time by station and campaign, with causes; flag stalls with free capacity | PR 400; PR 405 | T7 (the pacing stations: every cause but a busy station is a stall with that station free); `why6.md` | An explicit flag; stations other than the two pacing ones |
| 44 | Unambiguous counters | PR 400 | T2 | - |
| 45 | "Designed" at full HPC capacity, outside the cost-aware choice and the acquisition's cost | PR 400 | Section 4; T10 | - |
| 46 | HPC use, candidates evaluated, and whether more compute would matter | PR 400; PR 405 | Section 4; T10 | Experiments `hpc`, `hpc256` not run |
| 47 | Say "simulated", narrate only what's on screen, label illustrations | PR 400 | Every file here | No video in this round yet |
| 48 | Correct earlier write-ups when numbers change | PR 394 | 13.13 (this file's corrections) | - |
| 49 | Don't change the model to save compute | PR 427, 11-27 | Sections 10-11 | - |
| 50 | Failures with a redo-or-stop routine | PR 427, 12-05 | 12.1 (switch `failures`) | In tier 1b only |
| 51 | Seeding: a literature search first, with its time and cost | PR 427, 12-05 | 12.2 (`seeding`) | In tier 1b only |
| 52 | EBSD as its own 70° set-up | PR 427, 12-05 | 12.3 (`ebsd`) | In tier 1b only |
| 53 | Noise where it was missing; where the synthetic function isn't validated | PR 427, 12-05 | 12.4 (`noise`); 14.3 (`hetero`) | A fixed error field over composition (12.9) |
| 54 | Why each lab stops, waits or keeps spending; a stopping rule described, not added | PR 427, 12-05 | 12.5; 13.7; no stopping rule (decision 5, 14.5) | - |
| 55 | Tier 1 labelled as the baseline; every number marked as tier 1's | PR 427, 12-05 | 13.1; `tables6.md`'s header | - |
| 56 | Spending only to the horizon | PR 427, 12-05 | 13.2; T4; round 6c's money as of each readout day (`spend_as_of`, 14.5) | Round 6c's rows |
| 57 | Every bound on spending named; the DED blend screen's capacity | PR 427, 12-05 | 13.3 | - |
| 58 | New limits as switches, off by default, piloted | PR 427, 12-05 | 13.4 (`supply`: off, piloted); 12 (`dec4`) and 14 (`r6c`): switches, piloted, on for the grid as he decided on 12-05 | - |
| 59 | Round 6's own targets, with reasons | PR 427, 12-05 | 13.5 (T3 kept, decision 4) | - |
| 60 | Fixed costs from the day each item is online | PR 427, 12-05 | T5; 13.6 | - |
| 61 | Money unlimited and only tracked, for both labs | PR 427, 12-05 | Section 1; T4 | - |
| 62 | Used equipment from real listings | PR 427, 12-05 | Section 2 (`out/twin6/market/`); refreshed on 12-05 (14.2, `out/twin6/market6c/`) | The sites that blocked the search (14.2) |
| 63 | Shared equipment broader than the atomizer and the SEM | PR 427, 12-05 | T6 (26 roles) | - |
| 64 | Copper's result as a finding under the model's assumptions | PR 393, 11-26; PR 427, 12-05 | 13.10 | - |
| 65 | Used equipment by a trade-off of price and days, the days weighed by what they do to the campaigns | PR 427, 12-05 (decision 1) | 14.1 (`trade_ok`, `bind_w`) | - |
| 66 | Each unit discounted by its chance of working, by type and source, a failed purchase's cost and delay included | PR 427, 12-05 (decision 1) | 14.1 (`p_dud`; the shares are assumed) | Data on duds by source |
| 67 | Many sites searched, issue 424's listings refreshed | PR 427, 12-05 (decision 1) | 14.2; `market6c/README.md` | The sites that blocked the search |
| 68 | Collecting it ourselves within the US; the partly-used arithmetic fixed | PR 427, 12-05 (decision 1) | 14.1-14.2 (`pickup`; max, not the sum) | - |
| 69 | Failures, seeding, EBSD and the queue kept; heteroscedastic noise, each scale's basis stated | PR 427, 12-05 (decision 2) | 12; 14.3 (`HETERO`) | The scales are assumed, not fitted to the lab's instruments |
| 70 | Metal never waited for, in every arm: shown, and the extra stock's cost reported; the supply limit off | PR 427, 12-05 (decision 3) | 14.4; 14.7; 15.2 (metal's extra with the consumables generous in both runs); experiment `nostock` (tier 2) | Over 16 seeds (`nostock`) not run; the pilot's two seeds are in 14.7 and 15.2 |
| 71 | No stopping rule: the grid's five years read at 2, 3 and 5; a decade run with 12+ seeds an arm and the time to within 1, 2 and 5 % of the oracle's best; CPU-hours first, and a cut proposed if too big | PR 427, 12-05 (decision 5) | 14.5; 14.9; his cut, option B split by where it runs (15.4) | Not run |
| 72 | Buying before day 0 as a sensitivity only: plates and hBN nozzles ordered 60 days ahead | PR 427, 12-05 (decision 6) | 14.6; moot with `consum`: `pre60` did exactly what the grid's run did in 4 of 4 lab-seed pairs and left the grid (15.3) | - |
| 73 | The remaining consumables never run out, as metal doesn't: reordered at the 99th percentile of the whole lead, the opening stock on the shelf at t = 0 | PR 427, 12-09 (round 6c's decision 1) | 15.1 (`consum`, on for the grid; the BN spray included, and the crucibles in rotation on the shelf at t = 0); 15.2 and 16.4 (no waits in either pilot) | Over 16 seeds: the grid, not run |
| 74 | Each consumable's use, stock over time, reorders and spend in every row, reported beside metal | PR 427, 12-09 (round 6c's decision 1) | 15.1 (`r6.r6c.consumables`, the readouts); `checks/r6c/pilot_6d/pilot.md` and `checks/r6c/pilot.md` (16.4) | `tables6` for round 6c's rows (after the waves) |
| 75 | The decade split by where it runs: the cheap arms on Actions beside the grid, the automated lab's networks on BYU's supercomputer, with what that needs written down | PR 427, 12-09 (round 6c's decision 2) | 15.4; `slices/README.md` | Not run; on ORC the wall-time limit, the GP check and the speed are unchecked |
| 76 | `like6` and `tables6` for round 6c's rows after the grid's waves | PR 427, 12-09 (round 6c's decision 3) | 14.11 | After the waves |
| 77 | The consumables' stock sized from the lab's own rate of use, not metal's cap: what each lab holds, and what it does to spend at 2, 3 and 5 years | PR 427, 12-09 (round 6d's decision 1) | 16.1 (`CONS_USE`, by policy, `checks/r6e/cons_use.md`; what each lab holds at t = 0, `checks/r6e/holdings.md`); 16.4 (the pilot, both sizings on the same draws) | Over 16 seeds: the grid, not run |
| 78 | `nocons`: the grid with the consumables allowed to run out, paired by seed, 16 seeds, in tier 2 | PR 427, 12-09 (round 6d's decision 2) | 16.2; `tier2.json` (16.5) | Not run |
| 79 | The lab learns from cold melts: the region that fails is data, and the furnace setpoint may rise for alloys like it, within the furnace's real limit; checked against seed 1's aluminum | PR 427, 12-09 (round 6d's decision 3) | 16.3 (`cold`, on for the grid; `checks/r6e/README.md`, `al_cold.py`: the trap gone in four seeds at 400 days); 16.4 | Over 16 seeds: the grid, not run |

### 13.12 Checks

* `python -m twin.like6` runs in about 45 s and gives the same `like6.json` twice (its bootstrap draws are seeded).
* The late fees are priced as the engine priced them (13.2).
* `twin/tests/test_like6.py` (3 tests): the video's names on tier 1's rows; tier 1's rows relabelled as tier 1b's
  (`dec4` on, ids `r6b_`) in a scratch `TWIN6_OUT`, where `like6` switches its basis to tier 1b and gives the same
  replay seed and median; and a slice's errors file, which must not count as a row (fix 12 below). Each runs in a
  fresh interpreter with `TWIN6_OUT` set. As first committed, the first test failed whenever it ran after
  `test_round6b.py` (so under a plain `pytest twin/tests` too): that file points `TWIN6_OUT` at a scratch directory as
  it is collected, and `bench6` fixes its output directory on first import, so `like6` found no rows.
* All 48 tests in `test_round6.py`, `test_market6.py`, `test_round6b.py` and `test_like6.py` pass in one session
  (581 s), and the last two pass together in either order.
* **Two reviews, before the last commit:** a fact-check of the summary and this section against `tables6.md` and
  `like6.json`, and a review of the code. Every finding was checked by hand before it was acted on. The fact-check's
  corrections are listed in 13.13. The code fixes, all in `twin/like6.py` and `twin/tables6.py` but the last:
  1. A partner that offers so many sessions in so many days is measured against those sessions, not its calendar
     (`tables6.md`, section 6). Before, the conventional lab's fully booked MX-Lab and Mines' X2 sessions read as
     nearly idle, and the automated lab's MX-Lab role read 45-47 %, pooled with a partner calendar it could never
     use; now those sessions bind, and the role reads 91-93 %.
  2. The look-back's 90 % lead is the engine's whole lead, drawn from its own distributions: the ordering office's
     delay and a failed channel are now in. The plates' went from 119 to 129 days, and the unavoidable item-weeks
     from 43-71 to 56-101.
  3. A seed that never reaches a target is counted at its money as booked by the end, the basis of the engine's own
     figures for the seeds that do (two cells of `tables6.md` section 1's money table changed).
  4. The look-back counts the crucibles on hand on day 0.
  5. The longest stock wait is read from the event logs, since a row keeps only its first 400 stockouts.
  6. Section 2's "tested" counter says that it includes re-made references.
  7. Each campaign carries the hands-on hours its own operators booked, not a fixed two thirds and one third.
  8. An item bought used is depreciated at what was paid for it, not at the new price.
  9. T3's money, which the engine doesn't price, is read off the weekly spend curve. Labelled, not changed: it is
     within about 2 % of the daily cash log.
  10. Section 4's lab total is the median of each seed's total, not the sum of the categories' medians.
  11. The intervals' quantiles are nearest-rank (`accel._q`), as round 3b's `like3b` takes them.
  12. `twin/bench6.py`: a slice's errors file (`<name>.slice-<K>.errors.jsonl`) matched the pattern for its rows, so
      a failed run would have counted as done, been skipped by the next wave, and been folded in as a row.
      `ci/twin_slices.py` already left those files out. Now `bench6` does too, and a new test covers it. This
      changed the tree the workflow checks, so tier 1b's plan was re-cut again (13.14).
* The GP check and its checkpoint-resume check pass on the engine with the supply option (13.14), and
  `bench6.by_id()` gives the same 1,584 ids.
* **The video's names work on round 6's rows.** `load_all`, `gk`, `median_seed`, `arm_stats`, `to_target`,
  `counters` and `HORIZON` were called on tier 1's rows the way `twin/video/data5.py` (PR 512's branch) calls them,
  and give the replayed arm, its seed and both labs' medians. One thing in `data5.py` itself will fail on a round 6
  row: `_lab_part` reads `r6.used` as round 5's flat `{item: ...}`, and round 6 nests the items under `used.items`.
  The fix is one line on that branch (read `(rx.get("used") or {}).get("items", rx.get("used") or {})`); it isn't made
  here, since this run makes no video.

### 13.13 Corrections to this file

"It made no row of the grid", in the opening and in sections 11 and 12, was true of each of those jobs but read as
true of the round. Tier 1's 192 rows were made on Actions by the workflow section 11 wrote (finished 2026-11-29), and
are now the baseline (13.1). The three places now say so.

The fact-check (13.12) corrected the draft of this section committed earlier in this job: the copper run's $60.6M (its
experiments; $60.7M with its scale-up stages); what the queue rule bounds (stocked runs; lean ones still book months
past the year); where the automated lab doesn't win (both stocked, it is clearly faster to no T1 or T2); the
conventional atomizer, which doesn't bind in the lean BOFN and pKGFN arms; the money by days 91 and 182; the
conventional lab's own money to copper's targets; the counts of decisions; the leads in the look-back (Er isn't
needed early; Ce is); the gating station and the work-in-progress limit in 13.3; the supply switch's tests and scope
in 13.4; and the conventional lab's copper T2 in 13.10. The code fixes then changed section 6, the cost per alloy and
the look-back, and the numbers here are the new ones.

### 13.14 Tier 1b, re-cut

*Superseded by 14.10: `slices/tier1b.json` now holds round 6c's five-year arms. The round 6b plan described here is
in the history (commit `e0d2106`).*

**Re-cut on the final tree; not dispatched.** [`slices/tier1b.json`](../out/twin6/slices/tier1b.json) was made on
twin tree `560e1ff`. This job changed `twin/` (the supply option, `like6.py`, `tables6.py`, their tests, and how
`bench6` reads slice files), so the workflow would have refused that plan (`ci/twin_slices.py check-tree` on it:
exit 1). It was re-cut twice with the same command and inputs (`python -m twin.bench6 plan arms --name tier1b --jobs
16 --speed 9V45=1 --speed 7763=2.1`, with the plan's note): first on twin tree `eff7533` (commit `b3dabbc`), then,
after the two reviews' fixes (13.12) changed `twin/` again, on twin tree **`4dcbd5c`**
(`4dcbd5c831f01469069e22838d009cad5e4cc9c4`, commit `a652280`, clean). Each time only the tree and the commit changed:
the same 16 jobs with the same run ids and estimates as on `560e1ff`, 192 runs and 484 CPU-hours, 2 waves on EPYC
9V45 runners (about 9.3 h of wall-clock) or 4 on EPYC 7763 (19.6 h). Every run has all five Dec 4 switches on (ids
`r6b_...`); the supply option is off.

**The checks the workflow runs on a plan, run here on `4dcbd5c`:** `check-tree` (exit 0: `twin/` at the head is the
plan's engine); `jobs` (16 jobs); `done-ids` (192 ids, all tier 1's `r6_...`, none of the plan's) and `ids` for every
job (192 run ids between them, each once: the plan's set); and `python -m twin.gpcheck6` (exit 0 in 194.1 s on this
job's AMD EPYC 9V74: tier 1's reference, round 6b's and the two late runs all match;
[`checks/gpcheck_check_a652280.json`](../out/twin6/checks/gpcheck_check_a652280.json)). The waves carry runs over on
checkpoints, so the checkpoint-resume check was run too, `python -m twin.gpcheck6 resume` (exit 0 in 199.0 s: each
run stopped half way, saved and carried on in a fresh interpreter matches the reference, round 6b's runs and the late
runs included; [`checks/gpcheck_resume_a652280.json`](../out/twin6/checks/gpcheck_resume_a652280.json)). Both had
passed on `eff7533` too ([`gpcheck_check_b3dabbc.json`](../out/twin6/checks/gpcheck_check_b3dabbc.json), 199.5 s;
[`gpcheck_resume_b3dabbc.json`](../out/twin6/checks/gpcheck_resume_b3dabbc.json), 193.7 s).

**To run it** (Actions → *twin round 6 slices*, the workflow installed on `main`):
1. Wave 1: branch `claude/twin-round6`, plan `out/twin6/slices/tier1b.json`, `resume_run_id` empty (`max_parallel`
   and `jobs` empty too). Its rows go to `runs/arms.slice-tier1b-<k>.jsonl`.
2. Each next wave: the same branch and plan, with `resume_run_id` set to the previous wave's run id (the number in its
   URL). Repeat until `out/twin6/slices/tier1b/status.md` lists nothing.
3. Then `python -m twin.bench6 fold` and `python -m twin.like6`, which reads tier 1b's rows instead of tier 1's once
   all twelve arms have 12 seeds.

Nothing under `vertical-lab/twin/` may change before the last wave, or the plan has to be re-cut again.

### 13.15 Left for later

*Sterling answered the supply switch, T3 and the other open decisions on 2026-12-05 (section 14).*

* Tier 1b itself, and tiers 2-5. `like6` reads tier 1b's rows as they land.
* The supply switch is off in tier 1b's plan unless Sterling turns it on (13.4); as built it doesn't hold fresh
  orders, whose leads cause the longest waits that are left.
* T3 needs Sterling's yes or no (13.5).
* The video's `_lab_part` fix (13.12).

## 14. Sterling's answers to round 6's six decisions: round 6c (PR 427, 2026-12-05, third job)

Sterling answered the six decisions 13.14 left open (his comment on PR 427, 2026-12-05 21:30 UTC). Three change the
model and are switches of `opts['r6c']` on top of round 6b ([`twin/round6c.py`](../twin/round6c.py)): **used**,
**hetero** and **stock**. Two change the grid ([`twin/bench6.py`](../twin/bench6.py)): no stopping rule (five years,
and a decade run) and T3 kept. One is a sensitivity (`pre0`). Run ids are `r6c_...`. Round 6b's five Dec 4 switches
stay on: failures, seeding, EBSD and the queue as they were, and noise, which `hetero` reshapes. The supply limit
stays off. Everything is simulated.

### 14.1 Used equipment by a trade-off (decision 1, switch `used`)

**The rule.** A station is bought used when what it saves in money and in days is worth it. *s* is the expected
saving as a share of the new price. *d* is the expected days sooner the station is online, negative if it is later.
*w* weights those days by how much the station binds. Buy used when

  *s* / 0.20 + *w* · *d* / 15 ≥ 2, and *d* ≥ −30.

The line passes through Sterling's three examples: 20 % cheaper and 15 days sooner; about the same price and much
sooner (30 days); much cheaper (40 %) at about the same date. "Much" is read as twice his first example. The 30-day
cap on lateness is ours: an idle station bought used never arrives more than a month after a new one would have, in
expectation, however cheap it is.

**Days count by what they do to the campaigns** (`bind_w`). *w* = clip((*u* − 0.2) / 0.6, 0.1, 1), where *u* is the
station's utilization in tier 1: its peak quarter from the third quarter on, the median over the automated lab's
96 rows ([`checks/r6c/inputs.json`](../out/twin6/checks/r6c/inputs.json)). On that scale the atomizer (*u* = 0.93),
Utah's MX-Lab (0.93) and the operators (0.74) bind. Most instruments are idle: XRD 0.0, tensile 0.02, the furnaces
0.03, ICP-MS 0.09. The robot cell's items count in full, since every automated route waits for the cell. So for an
idle station a day counts a tenth, and the saving has to carry the decision: 15 days sooner for an idle instrument
is worth 1.5 effective days.

**Each unit is discounted by the chance it works as the lab needs it** (`p_dud`). A *dud* is beyond repair at a sane
price, the wrong configuration, or a licence that won't transfer. It is separate from round 6's repairable fault
(`p_fault`, which stays). P(dud) depends on the listing's source, for which no data on used lab equipment exists, so
it is assumed and ordered by what the seller stands behind:

| Source | P(dud) | Recovered from a dud |
|---|---|---|
| Refurbished, with a warranty | 2 % | 90 % |
| Warranty | 3 % | 80 % |
| New surplus | 3 % | 50 % |
| Refurbished | 5 % | 50 % |
| Tested (a short return window) | 6 % | 50 % |
| "Used" | 10 % | 30 % |
| As-is, tested | 12 % | 20 % |
| As-is / auction (as-is, where-is) | 20 % | 15 % |

P(dud) is then multiplied by a factor for the kind of instrument, and capped at 40 %:

* 0.5 for simple bench tools (furnaces, saws, presses, polishers, shakers);
* 1.5 for vacuum and X-ray instruments (SEM, XRD, XRF, ICP-MS, EDS, EBSD, particle sizers, nanoindenters), for
  their sources, pumps, detectors and licences;
* 0.8 for frames, gloveboxes and hoods;
* 1 for machines and robots.

A station's P(dud) is averaged over the mix of sources in its listings. A dud is found at the checkout. The lab
recovers that share of the price (a refund, a return or a resale for parts) and orders the station new the same day.
The rule prices the dud in, in cost and in delay. In a run it happens or not, on a draw of round 6c's own (`rc`, one
set per item in a fixed order), so it never shifts round 6's draws.

**Collecting it ourselves within North America** (`pickup`), an option beside freight; the rule takes the better of
the two. Two people drive a rented truck to the seller and back: a 26 ft box truck with a liftgate for instruments, a
pickup and a gooseneck for a 1-2 t frame, and a hired CDL driver for a 2-5 t machine. They cover 500 miles a day on
roads 1.25 times the great circle, with a day to load (two for a machine) and riggers hired at the seller's for heavy
pieces. The costs are:

* the rental and its miles;
* diesel at $5.47 a gallon (EIA);
* two people at a loaded $40 an hour (assumed), plus the GSA per diem;
* riggers ($1,800 for a frame, $4,000 for a machine);
* $300 of cargo cover.

All the sourced numbers are in [`market6c/params.md`](../out/twin6/market6c/params.md). A sensitive instrument moved
without an air-ride truck carries 5 % more chance of a repairable fault. Collecting isn't offered for the Kardex
Shuttles, which certified fitters take down and re-erect.

**The partly-used arithmetic** (decision 1's last point). A station bought partly used now waits for its new parts
*while* its used ones are shipped and repaired, the later of the two. Round 6 added the two waits.

### 14.2 The market, refreshed, and what the rule buys

**The refresh** ([`out/twin6/market6c/`](../out/twin6/market6c/README.md)). Six searches on 2026-12-05, one per group
of stations, tried 79 sites. They folded 934 rows into issue 424's survey: 702 new listings, and 215 of its 1,220 seen
again, with their date, price and condition updated (`fold.py`, repeatable byte for byte from the raw refresh).

* **Where the listings came from:** LabX (which also reaches EquipNet, Federal Equipment, ALT and university
  surplus), Surplus Record, Machineseeker and CAE Online gave most.
* **What was blocked:** Machinio, Federal Equipment's own site, GovDeals, GSA Auctions, AllSurplus, Kitmondo,
  Exapro, DOTmed and about fifteen smaller dealers (HTTP 403 or a challenge page). Surplus Record served a reCAPTCHA
  after its first pages, and eBay gave search snippets only. GovPlanet and IronPlanet weren't tried.

What changed:

* **Four stations have a used market now:** the Instron environmental chamber, the Carvera, the EDS detector and the
  nanoindenter.
* **Used prices moved.** The lathe's used price fell from 94 % of new to 52 % (many Haas ST-10s), the VHX
  microscope's from 38 % to 20 %, and the MiR250's from 55 % to 33 %.
* **The Zwick is bought new now.** The refresh found four priced like-for-like Zwick listings in North America
  (refurbished, three with a warranty). Round 6's rule prices a station on those when there are four, so its used
  price went from $12,950 (any North American listing, mostly other makes' small frames) to $33,000, 96 % of new.

**What the rule buys** ([`decisions.md`](../out/twin6/market6c/decisions.md), in expectation): 15 of the automated
lab's 31 items, against 12 on round 6's market. The conventional lab buys no equipment: it works in its existing
facility.

| Bought used (*s*, *d* days, score) | Bought new, and why |
|---|---|
| Environmental chamber (0.84, +23, 4.4); Instron frame (0.81, +13, 4.1); micro-Vickers (0.83, −6, 4.1); XRF (0.74, −18, 3.6); couplings (0.75, −3, 3.6); wire EDM (0.68, +18, 3.5); furnaces (0.67, −6, 3.3); polishing line (0.66, −7, 3.2); Mastersizer (0.66, −21, 3.2); Carvera (0.63, −5, 3.1); SEM (0.69, −21, 3.0); nanoindenter (0.61, 0, 3.0); XRD (0.62, −21, 3.0); glovebox (0.58, −10, 2.8); EDS (0.61, −22, 2.6) | No used market: the MX-Lab, the MIDI, the PIP; too few listings: EBSD, the Kardex Shuttles; new only: cameras, UPSs. Scored under 2: the VHX (1.6), the floor unit (1.4), the ICP-MS (1.0: a quarter cheaper but 30 days later), the hoods, the robot units (0.45: a third cheaper, 18 days later, at full weight), the machining cell (31 days later), the sieve cell, the doser and the Zwick (no saving) |

The pattern follows from the weights. Every station bought used is idle in tier 1 (*w* = 0.1), apart from the
couplings (a cell item, *w* = 1), the polishing line (0.31), and the SEM and EDS (0.30), so the saving carries those
decisions. The items that bind either have no used market (the MX-Lab) or are cell items whose saving doesn't pay for
their delay at full weight (the robot units, the Shuttles). The couplings are the exception: a cell item 3 days
later, at 75 % off.

**Collecting it ourselves never wins.** At the median distance of each station's North American listings (774-3,351
km from Provo), the trip costs $7-26k against $0-9k of freight. The used units arrive before the room is ready
either way, so the trip buys no days. The trip is priced in whole driving days, two at least, which overstates a
collection close by. No station's median listing is within a day's drive, so no decision turns on that.

**In a run** whether a unit bought used is a dud, or has a repairable fault, is drawn per seed (14.7 shows the
pilot's).

### 14.3 Heteroscedastic noise (decision 2, switch `hetero`)

Round 6b's noise (12.4) had one size per quantity. With `hetero`, each size multiplies round 6b's, so the switch
changes how the noise is spread, not its typical size at the centre of the process window at a typical signal. Each
scale's basis is in `round6c.HETERO`:

* **Toward the process window's limits** (`edge`). A part's scatter (porosity, cracks, grain, strength, elongation,
  corrosion) is multiplied by 1 + *e*⁴. *e* is how far the build's or deposit's settings sit from the window's centre
  toward its nearest limit: 0 at the centre, 1 at a bound, on a log scale where the space is. That doubles the
  scatter at a limit, gives 1.4 times at 80 % of the way and 1.7 at 90 %, and leaves the middle half nearly
  unchanged. Basis: the
  direction is the process maps' (lack of fusion at low energy density, keyholing at high, for LPBF and DED alike).
  The size, double at a limit, is assumed.
* **The atomizer's usable fraction** (`usable_edge`). Its scatter is multiplied in the same way by how far the run's
  superheat, pour pressure and amplitude sit toward their limits. The lab's own runs (DAL PR 286) only span the
  middle of the window, so the rise at the limits is assumed.
* **An absolute floor beside every relative error** (`floor`), drawn per reading as a two-component error model,
  sd² = floor² + (rel · reading)² (Rocke and Lorenzato 1995). So the relative error grows as the signal falls: a slow
  corrosion rate on a balance's 0.1 mg, a fine powder's d50, a soft alloy's yield. The sizes are assumed near each
  instrument's resolution: 3 MPa on strength, 0.4 % on elongation, 2 HV, 0.3 µm on d50, 0.001 on relative density,
  0.3 µm/yr on a corrosion rate, 3-5 mV on potentials.
* **The screening instruments scatter more than the tests they stand in for** (`fast`). Their weekly offset and their
  floor are multiplied: the PIP (for tensile) ×2, the CubXL's corrosion screen (for 30 days' immersion) ×2,
  nanoindentation (for bulk hardness and strength) ×1.5. Basis, assumed: a PIP agrees with tensile to about 5-10 %,
  against tensile's own 2-3 % repeatability. None of these is fitted to the lab's own instruments.

### 14.4 Metal is never waited for (decision 3, switch `stock`; stock rule `generous`)

Every item that brings metal to a charge or a deposit (30 items: the elements' sources, the blend powders, the base
metals, substrates and build plates) is stocked on a reorder point:

* **The reorder point covers the 99th percentile of the item's whole lead.** The lead includes the market's own
  draw that day (its multiplier and spread, and a backorder at that day's chance), hazmat ground shipping, the
  purchasing office's delay, a lapsed order and a failed first channel. These are drawn together, as round 5's
  `_place` draws them, on common random numbers of its own (`lead99_d`), so nothing a run draws moves.
* **The demand it covers** is 1.5 times the most any tier 1 run used in 30 days (the 95th percentile over each
  lab's 96 rows), capped at what the atomizer and the DED could consume at full rate. That is the atomizer every
  cycle, the largest crucible's charge with every element at its upper bound, 8 blend screens and 4 builds a day.
  The cap matters for the automated lab's copper, whose tier 1 peaks were inflated by queues without an end (13.2).
* **An order brings the position up to 30 more days** of that rate.
* **The opening stock is on the shelf at t = 0**: ordered ahead and charged at t = 0.

The atomizer's plates and hBN nozzles, the crucibles and argon keep round 5's reorder rule (decision 6 is about the
first two). The lean rule, which orders each charge's metal when the charge needs it, waits by construction. It
leaves the grid, and with it the mixed stock pairs of standard 1 (13.11). The supply limit (13.4) stays off.

The first cut of the reorder point added the 99th percentiles of each part of the lead, which gave leads of 159-371
days and $1.8M of opening stock in the automated lab. A sum of 99th percentiles isn't the sum's 99th percentile.
Drawn together, the leads are 42-138 days.

**What the extra stock costs is an experiment of its own, `nostock`** (tier 2): the grid's six arms with round 5's
reorder rule for metal instead (switch `stock` off), two years each, on the grid's 16 seeds. That is 96 runs and 242
CPU-hours. Each row pairs with the grid's row of the same lab, policy and seed, read at two years: the runs share
their draws, and the grid's two-year readout is exactly a two-year run (14.5). The difference in what each bought by
then (`readouts`' money by category) is decision 3's extra cost, and the difference in charge-days waited for metal is
what it buys. The pilot's two seeds of this pairing are in 14.7.

### 14.5 No stopping rule: five years, and a decade run (decision 5)

Each lab runs to the end of its horizon:

* **The grid (`arms`) runs five years** and is read at two, three and five (`readouts`).
* **The decade run (`decade...`) runs ten years**, at 12 seeds an arm, and is read at 2, 3, 5 and 10 years and at
  the first day each campaign's best new alloy is within 5, 2 and 1 % of the oracle's best (aluminium 0.8554, copper
  0.7572).

**Every round 6c run draws its market and its breakdowns as if it ran ten years** (`DRAW_DAYS`). So a seed's 2-, 3-,
5- and 10-year runs are one run stopped at different days, and a readout is exactly what the shorter run would give.
Four details make that hold. The tests check it on a 40-day run against a 70-day run's first 40 days (the same
bookings, results, curve and money), and the pilot on two-year runs against five-year runs' two-year readouts
(14.7):

* The campaigns keep the ten years they were drawn with as their horizon. Only the loop's end and the reports read
  the run's own end, because round 5's reorder rule trims an order to the days left.
* A readout prices the lab's weekly costs as if the run had ended that day (`spend_as_of`). The reports book the last
  part-week at a run's end, so without this a longer run's money at day 730 would leave out the part-week a two-year
  run books.
* A readout counts a result when the lab knew it (`known_h`): a result held for a person's review or meeting is
  released with its measurement time kept, so a run that ends while it is held doesn't count it, and neither may
  a readout of a longer run. The first pilot caught this: a five-year run's two-year readout counted 7 new copper
  alloys against the two-year run's 6. The curves and the days to within 5, 2 and 1 % of the oracle's best stay on
  measurement times, as round 6's targets are.
* With every round 6c switch off and the draws set to the run's own length, round 6c is round 6b to the event (a
  test).

**The sensitivities run two years**, against the grid's two-year readout of the same seeds (`SENS_DAYS`).

### 14.6 Buying before day 0 (decision 6, a sensitivity: `pre0`)

`pre0=60` places the opening orders for the atomizer's plates and the hBN nozzles 60 days before t = 0. They are paid at t = 0
and arrive 60 days sooner, or are on the shelf at t = 0 if that comes first. Experiment `pre60`: both labs, three
policies, 16 seeds, two years.

### 14.7 The pilot

[`checks/r6c/pilot_6c/pilot.md`](../out/twin6/checks/r6c/pilot_6c/pilot.md) has the tables (moved there by round 6d,
whose own pilot is now `checks/r6c/pilot_6d/pilot.md`, 15.2). The set-up:

* two seeds of the heuristic (aluminium) and the funnel (copper), in both labs, at HPC scale 1, as round 6b's pilot
  was;
* 26 runs, each in a fresh interpreter, on twin tree `a6abbc2` (commit `37e4166`);
* `main` is round 6c as the grid runs it, five years; the two-year runs are compared with its two-year readout.

Two seeds show what the switches do, not how big their effects are.

* **Metal is never waited for.** No charge or screen waited for metal at two, three or five years, in any run of
  either lab or campaign.
* **Other consumables still run out, more often in the automated lab.** Argon, the atomizer's plates (`cc_plate`:
  molybdenum for aluminium, tungsten-coated carbon-carbon for copper), the pre-coated crucibles and, for copper, the
  hBN nozzles keep round 5's reorder rule.
  * **Aluminium in the automated lab:** 8,084 and 11,906 charge-days waited for these in two years. Several charges
    can wait at once, so charge-days add up faster than calendar days. That compares with 6,697 and 10,468
    charge-days for everything under round 6b's rule. Over five years there were 1,198 and 1,631 stockouts, at 11-13
    days each on average.
  * **Why:** with metal on the shelf the lab runs more charges, and runs out of argon and the atomizer's plates
    sooner.
  * **The rest:** the automated lab's copper waited 2,281 and 2,824 charge-days, the conventional lab 64-934.
  * **Early plates and nozzles (`pre60`, decision 6)** remove the waits for the opening plates in days 61-94, but
    not the later ones. Aluminium's two-year waits were 4,238 and 12,349 charge-days.

  Extending the generous rule to these items would be a switch of its own. It isn't built (14.11).
* **What the metal stock costs.** These are the extra purchases by two years, against the reorder rule with the same
  draws:

  | Campaign | Automated lab | Conventional lab |
  |---|---|---|
  | Aluminium | $201k and $249k | $46-63k |
  | Copper | $367k and $714k | $9-21k |

  The comparison is of all stock bought, metal and the other consumables. The other consumables follow the same rule
  either way, so the difference is mostly metal. At five years the automated lab still had $279-362k (aluminium) and
  $378-611k (copper) on the shelf. Its five years' purchases came to $1.6M for aluminium and $4.6-4.9M for copper;
  copper's grew as the lab tested more copper alloys each year (next point). The conventional lab's came to $0.23M
  and $0.32-0.33M. The same comparison over 16 seeds is the experiment `nostock` (14.4).
* **A two-year run is the five-year run's first two years.** They agree to the alloy and the cent in all four
  lab-seed pairs: the best new alloy, the new alloys tested, and the money by campaign and category.
* **Five years, read at two, three and five:**
  * **Automated lab, best alloys:** the heuristic found its best aluminium alloy within two years (0.669 and 0.687,
    unchanged to five), and the funnel its best copper alloy within three (0.729-0.732).
  * **Automated lab, alloys tested:** testing kept accelerating, from 485-685 new aluminium alloys and 268 copper
    alloys at two years to 1,197-1,217 and 1,011-1,022 at five.
  * **Conventional lab:** it kept improving later. Aluminium went from 0.619-0.630 at two years to 0.647-0.665 at
    five, and copper from 0.552-0.698 to 0.666-0.716.
  * **The decade question:** only the automated lab's copper came within 5 % of the oracle's best, on days 387 and
    709. Nothing came within 2 %. Aluminium's best stayed 20-24 % below the oracle's (0.8554).
* **Used equipment.** Both seeds bought the 15 items of 14.2, and each drew one dud:
  * seed 0's SEM, online 47 days later than a new one would have been;
  * seed 1's XRD, 68 days later.

  The lab saved $1.12M and $1.02M against buying everything new. The EDM came 74 days sooner (seed 0), and the
  Instron frame 45 and 57 days sooner.
* **Each switch off alone** (two years, the same draws). The results move both ways between the seeds. Aluminium's
  best without the used rule was 0.560 and 0.701, against 0.669 and 0.687 with it. Two seeds can't size these
  effects; the grid's 16 seeds and the sensitivities will.
* **The CPU it costs.** Round 6c's two-year runs took 1.07 times round 6b's CPU (automated lab) and 1.17 times
  (conventional), medians over the seeds; the two rounds draw differently.
  * The automated lab's five-year heuristic took 3.98 times its two years' CPU, not 2.5, because its cost per day
    grows as it tests more alloys.
  * At the grid's HPC scale (64x) most of a heuristic run's time is the HPC stream, which grows only with days. So
    14.9's estimates, made by days for the heuristic and funnel, are a few per cent low at five years and about
    15 % low at ten. That changes no wave count.

### 14.8 Checks

* **Tests.** [`twin/tests/test_round6c.py`](../twin/tests/test_round6c.py) has 14 tests:
  * the switches and run ids, the grid, and timings past two years;
  * the trade-off line through Sterling's three examples, the binding weights, the rule on the market, and the
    partly-used arithmetic;
  * the edge factor, and `lead99_d` drawing nothing;
  * round 6c with its switches off is round 6b to the event, and generous stock needs its switch;
  * prefix identity: a 40-day run against a 70-day run's first 40 days, including the money as of day 40 and what the
    lab knew by then;
  * a round 6c run's reports, and `pre0` moving the plates and nozzles.

  Round 6's and 6b's suites pass, with three grid tests updated for round 6c's grid (the decade's 12 seeds, generous
  stock only, and round 6c's groups priced from tier 1's). `test_like6` and `test_market6` pass. All 62 tests passed
  on `6264e08`, and again on the final tree `87e6095` (in 907 s), whose only change is the experiment `nostock` and
  its test.
* **The GP check's round 6c reference** ([`checks/gpcheck_r6c.json`](../out/twin6/checks/gpcheck_r6c.json)) comes
  from `python -m twin.gpcheck6 write-r6c`: the three short BOFN and pKGFN runs, with Sterling's answers on and
  generous stock. It was written on this job's AMD EPYC 7763 on twin tree `6264e08`. Its kernel probe matched tier 1's
  reference, which was made on an EPYC 9V45, and that is what makes it a reference for either CPU, as for round 6b's.
* **The check** (`python -m twin.gpcheck6`, every job's first step) exits 0 with no problems, against all three
  references (tier 1's, round 6b's and round 6c's) and the two late runs:
  * on `6264e08` in 664 s, beside the test suite
    ([`checks/gpcheck_check_b3b0add.json`](../out/twin6/checks/gpcheck_check_b3b0add.json));
  * on the final tree `87e6095` in 878 s, beside the resume check
    ([`checks/gpcheck_check_d53f89f.json`](../out/twin6/checks/gpcheck_check_d53f89f.json)).
* **The resume check** (`python -m twin.gpcheck6 resume`) exits 0: in 704 s on `6264e08`
  ([`checks/gpcheck_resume_b3b0add.json`](../out/twin6/checks/gpcheck_resume_b3b0add.json)) and in 873 s on `87e6095`
  ([`checks/gpcheck_resume_d53f89f.json`](../out/twin6/checks/gpcheck_resume_d53f89f.json)). Each of its 11 runs,
  round 6c's included, was stopped part way, saved, and carried on in a fresh interpreter, and its row, log and GP
  state match its reference.
* **The first check failed, for a reason worth recording.** It ran on `a6abbc2` while a description in
  `round6c.HETERO` was being corrected (the edge scatter is 1.4 times at 80 % of the way, not 90 %).
  * Round 6c's runs start in fresh interpreters. Those that started after the edit read the new text into their rows,
    because a row records the scales' descriptions, so their row hashes differed. Their logs and GP states matched.
  * The reference was re-written and both checks re-run on the corrected tree, with `twin/` left alone meanwhile.
  * The pilot ran on `a6abbc2`. That tree differs from this one only in that description, in docstrings, and in
    the id of Sterling's comment in `NOTES6C`. Of these, a row records only the description.

### 14.9 What it costs, and the cut

[`checks/r6c/budget.md`](../out/twin6/checks/r6c/budget.md) prices each piece before anything runs, packed into
jobs exactly as `bench6 plan` packs a plan. The units are CPU-hours on the EPYC 9V45 that timed round 6. The 'high'
figure prices every day past two years at tier 1's 75th-percentile late rate instead of its median. A wave is one
dispatch of 5.2 h of runs.

| Piece | Runs | CPU-hours (high) | Longest run | Waves on 9V45 (wall-clock) | On 7763 |
|---|---|---|---|---|---|
| The grid, `arms` (five years) | 96 | 1,463 (1,662) | 46 h | 9 (48 h) | 19 (101 h) |
| Decade: the cheap arms (`decade`) | 48 | 102 | 2.6 h | 1 (3 h) | 2 (6 h) |
| Decade: the automated lab's pKGFN (`decade_pkgfn3`) | 12 | 1,296 (1,544) | 108 h | 21 (113 h) | 44 (238 h) |
| Decade: the automated lab's BOFN (`decade_bofn3`) | 12 | 1,225 (1,375) | 102 h | 20 (107 h) | 42 (225 h) |
| Tiers 2-5, two years | 1,056 | 2,905 | 9.9 h | 5 (44 h) | 9 (92 h) |
| Tiers 2-5 if they ran five years (not planned) | 1,056 | 19,818 (22,601) | 47 h | - | - |

None of round 6c's own cost factors is applied in these estimates. In the pilot, the heuristic and the funnel took 1.07
(automated lab) and 1.17 (conventional) times round 6b's CPU at two years, and their work grows faster than their
days (14.7). BOFN's and pKGFN's factor isn't measured.

**How the estimates past two years are made.** The cost of a day stops growing after about day 560 in the automated
lab's network runs, because their GP nodes cap at 600 points. Tier 1's own run segments from day 560 on give a late
rate of about 120 CPU-seconds a day for both BOFN and pKGFN (the median of 19 and 13 segments; 136 and 148 at the
75th percentile; [`checks/r6c/cost.json`](../out/twin6/checks/r6c/cost.json)).
The other arms are scaled by days. None of this has been run past two years, so the waves are an estimate. A run
that overruns its wave is carried on from its checkpoint by the next.

**The waves, not the CPU-hours, are what's big.** A run can't be split across runners, so the number of waves is
set by the longest run. Each automated network run in the decade takes about 102-108 h, which is 20-21 dispatches
of 5.2 h, one after another. That is about four and a half days if each wave is dispatched the moment the last
ends. The grid's five years need 9.

Sterling allowed fewer arms, at 12 seeds an arm. Four ways to cut the decade:

* **A. The cheap arms only** (`decade`): both labs' heuristic and funnel, and the conventional lab's BOFN and pKGFN.
  This is 48 runs, about 100 CPU-hours and one wave, which fits beside the grid's first wave (8 + 12 jobs, within the
  20 a wave can run at once).
  *What it costs:* no ten-year answer for the automated lab's networks. The decade's like-for-like comparison would
  cover only the heuristic and the funnel, and the automated lab's networks would be read to five years, from the
  grid.
* **B. A, plus one automated network** (`decade_pkgfn3` or `decade_bofn3`): 12 more runs and about 1,230-1,300
  CPU-hours. It takes 20-21 waves, run beside the grid's 9.
  *What it costs:* the other network's ten-year answer.
* **C. All of it:** A and both networks. The two networks run side by side, so it is still 21 waves, at about 2,620
  CPU-hours.
* **D. Take the grid's seeds 0-11 from the decade rows** (not built). A decade run's first five years are the
  five-year run (14.5). If a decade row carried a full row at each readout day, the grid would need only seeds 12-15
  of each arm the decade covers. Under C that saves about 1,100 CPU-hours of the grid, but no waves, and it needs the
  reports made at a readout day to be shown equal to a shorter run's, as the money already is (`spend_as_of`).

**Recommendation.** Run A with the grid now. Run B or C only if a ten-year answer for the automated lab's networks
is worth about four and a half days of dispatches, and build D first if C is chosen.

**Sterling's choice (2026-12-09, 15.4):** B split by where it runs, with both networks: A on Actions beside the grid,
`decade_pkgfn3` and `decade_bofn3` on BYU's supercomputer.

### 14.10 The plans, re-cut on the final tree (not dispatched)

Every plan was made on the final twin tree **`87e6095`** (commit `d53f89f`, clean). The command is
`python -m twin.bench6 plan GROUP --name NAME --speed 9V45=1 --speed 7763=2.1 --note ...`
([`slices/`](../out/twin6/slices/README.md)); all eight, with their notes, are
[`slices/cut_r6c.sh`](../out/twin6/slices/cut_r6c.sh), which on the same tree reproduces them but for the commit.
Their notes say how each estimate was made. They were first cut on the
pilot's tree `a6abbc2` (`bea5b92`), then re-cut twice: on `6264e08` (`b3b0add`) after the description fix (14.8),
which changed only the tree and the commit, and on `87e6095` after the experiment `nostock` was added (14.4), which
added it to tier 2 and changed only the tree and the commit of the other seven. Tier 1b is now round 6c's five-year
arms: Sterling
asked for tier 1b re-cut, and round 6b's two-year plan it replaces would have run an engine he has since changed.

| Plan | What | Runs | CPU-hours | Jobs | Waves on 9V45 (wall-clock) | On 7763 |
|---|---|---|---|---|---|---|
| `tier1b.json` | the grid's arms, five years | 96 | 1,463 | 8 | 9 (48 h) | 19 (101 h) |
| `tier2.json` | `plans`, `hpc`, `pre60`, `nostock` | 576 | 1,197 | 20 | 3 (16 h) | 7 (33 h) |
| `tier3.json` | `noused`, `crucibles_late` | 96 | 441 | 16 | 2 (9 h) | 4 (20 h) |
| `tier4.json` | `atom`, `dec_none`, `dec_slow` | 288 | 926 | 18 | 3 (14 h) | 6 (30 h) |
| `tier5.json` | `hpc256` | 96 | 340 | 9 | 2 (10 h) | 4 (22 h) |
| `decade.json` | the decade's cheap arms (option A) | 48 | 102 | 12 | 1 (3 h) | 2 (6 h) |
| `decade_pkgfn3.json` | the automated lab's pKGFN, ten years | 12 | 1,296 | 3 | 21 (113 h) | 44 (238 h) |
| `decade_bofn3.json` | the automated lab's BOFN, ten years | 12 | 1,225 | 3 | 20 (107 h) | 42 (225 h) |

**The checks the workflow runs on a plan, run here on `87e6095` for all eight:**

* `check-tree` exits 0.
* `jobs` lists every job.
* `done-ids` gives 192 ids, all tier 1's `r6_...`, none of them a plan's.
* `ids` for every job gives the plan's run ids, each once.

Each plan's runs are also exactly `bench6`'s for its experiments: tier 1b `arms`; tier 2 `plans`, `hpc`, `pre60` and
`nostock`; tier 3 `noused` and `crucibles_late`; tier 4 `atom`, `dec_none` and `dec_slow`; tier 5 `hpc256`; and the
three decade plans together `decade`, `decade_pkgfn3` and `decade_bofn3`.

The GP check and its resume check, which every job runs first, are in 14.8.

**To run one** (Actions → *twin round 6 slices*, the workflow on `main`):

1. Wave 1: branch `claude/twin-round6`, plan `out/twin6/slices/<plan>.json`, and `resume_run_id` empty (leave
   `max_parallel` and `jobs` empty too). The rows go to `runs/<experiment>.slice-<plan>-<k>.jsonl`.
2. Each next wave: the same branch and plan, with `resume_run_id` set to the previous wave's run id. Repeat until
   `out/twin6/slices/<plan>/status.md` lists nothing.
3. Then run `python -m twin.bench6 fold`.

Plans can run side by side within the 20 jobs a wave can run at once. Tier 1b and the decade's cheap arms fill
exactly 20. Nothing under `vertical-lab/twin/` may change before a plan's last wave, or that plan has to be re-cut.
Two other costs grow with the horizon. Each row's event log is committed: tier 1's two-year logs are up to 1.5 MB
each, xz-compressed. A checkpoint is uploaded with each wave: a network run's is 13 MB at day 300.

### 14.11 Left for later

* **Dispatching any plan**, and Sterling's choice of the decade cut (14.9). *He chose on 2026-12-09 (15.4).*
* **`like6` and `tables6` for round 6c's rows.** They read tier 1's rows (`arms_pre`), and switch only once round
  6b's twelve two-year arms (`r6b_...`, reorder and lean) have 12 seeds each, which will now never happen. Round 6c's
  tier 1b is six five-year arms (`r6c_...`, generous stock only) whose rows carry readouts at two, three and five
  years. Reading them, with each table at a stated readout, is the next piece of code; until then `like6.json` and
  `tables6.md` stay tier 1's.
* **Generous stock for argon, the atomizer's plates, the crucibles and the hBN nozzles** (14.7): a switch beside
  `stock`, if Sterling wants these never waited for too. *Done in round 6d: `consum` (15.1).*
* **Option D** (14.9): a full row at each readout day, so the grid's seeds 0-11 come from the decade rows.
* **The market:** the sites that blocked the search (14.2). There are also no data on duds by source; the P(dud)
  table in 14.1 is assumed. The refreshed listings are in `out/twin6/market6c/`; nothing was posted to issue 424.

Any of the code above (`like6`/`tables6`, the switch, option D) changes `twin/`, and with it the tree every plan is
pinned to. Build it before a plan's first wave and then re-cut the plans (14.10), re-run the tests and both GP checks
(and `gpcheck6 write-r6c`, if a reference run changes). Or build it after the plan's last wave.

## 15. Sterling's answers to round 6c's three decisions: round 6d (PR 427, 2026-12-09)

Sterling answered the three decisions round 6c left open (its final comment on PR 427, and 14.11) on 2026-12-09:

1. **The remaining consumables never run out**: argon, the atomizer's plates, the crucibles and the hBN nozzles,
   treated as decision 3 treats metal (reorder at the 99th percentile of the whole lead, opening stock on the shelf
   at t = 0), with their use, stock over time, reorders and spend in every row and reported beside metal. `pre60`
   stays a sensitivity unless this makes it moot.
2. **The decade is option B, split by where it runs**: `decade.json` on GitHub Actions beside the grid; the automated
   lab's two network plans, `decade_pkgfn3.json` and `decade_bofn3.json`, on BYU's supercomputer, written up but not
   submitted.
3. **`like6` and `tables6` for round 6c's rows come after the grid's waves**, not in this job (14.11 stands).

This job built answer 1 in as a switch, piloted and checked it, re-wrote round 6c's GP reference on the new engine,
re-cut every plan, and wrote down what the supercomputer needs for answer 2. Nothing was dispatched or submitted.
Everything is simulated.

### 15.1 The consumables never run out (switch `consum`)

`twin/round6c.py` has a fourth switch, `consum`, beside `stock`, on for the grid (`R6C = ("used", "hetero", "stock",
"consum")`; `r6c="no-consum"` turns it off alone, run id suffix `no6c-consum`).

* **The items** are the five that round 6c's pilot found short (14.7): argon, the atomizer's plates (`cc_plate`), the
  coated crucibles (`crucible_coated`), the hBN nozzles (`bn_nozzle`) and the BN spray (`bn_spray`) that coats
  copper's nozzles. Sterling's answer names the first four. The spray waited the same way, so it is in too; it costs
  next to nothing (CONS_SPRAY).
* **The rule is metal's** (14.4, `generous`, `GEN`), with each consumable's own numbers:
  * a planning rate, the larger of 1.5 times the most any tier 1 run used in 30 days (`STOCK_PEAK_CONS`, by lab,
    campaign and item) capped at the full rate, and 1.5 times the current rate;
  * the full rate (`full_rate_cons`) is the atomizer every cycle (24/7 in the automated lab, 8 runs a week in the
    conventional), each run's consumables from its charge plan at the larger crucible, and for aluminium a cylinder
    of argon a build at 4 builds a day;
  * a reorder point of that rate times `lead99_d`, the 99th percentile of the item's whole lead (the market's lead, a
    backorder, hazmat ground shipping, the office's delay, a lapsed order and a failed first channel, drawn
    together, as for metal), and an order that brings the position up to 30 more days of that rate;
  * the opening stock: ordered at t = 0 and on the shelf then, as metal's is.
* **The crucibles in rotation are part of the opening stock.** With `consum` on, each family's pool is on the shelf at
  t = 0 instead of arriving after its order's lead (31.8 days for aluminium's, 50.4 for copper's, in the pilot's
  seed 1). `crucibles_late` still sets it later.
* **It needs stock for metal**: `consum` with lean stock raises. The grid runs generous stock, and `nostock` round 5's
  reorder rule for metal with the consumables still generous, so that pair differs in metal's rule alone.
* **What each row carries** (`r6.r6c.consumables`): for each campaign and item, the rule (planning rate, reorder
  point, order-up-to level, `lead99_d`), units used, every order (day placed, units, dollars, day it arrived), units
  and dollars bought, units on hand and their value, the charge-days waited, and the stock at the end of every week.
  `r6.r6c.stock` puts metal's and the consumables' money and waits side by side, and so does each readout
  (`readouts.at[day].campaigns[k]`: `metal_usd`, `cons_usd`, the value left on the shelf of each, the waits, and each
  consumable's use, purchases, stock and waits as of that day). The readouts are prefix-identical like the rest
  (15.2).
* **Off, it is round 6c to the event** ([`checks/r6d/`](../out/twin6/checks/r6d/README.md)): with `consum` off, round
  6d's engine (twin tree `895a2d7`) and round 6c's (`87e6095`) give the same row and event log for the heuristic and
  funnel, seed 0, two years: 58,112 bookings and 7,354 results in the automated lab, 7,766 and 1,085 in the
  conventional. So every round 6c number in section 14 stands for `consum` off.

### 15.2 The pilot

Round 6c's pilot was run again with `consum` in: two seeds of the heuristic (aluminium) and the funnel (copper), both
labs, HPC scale 1, 30 runs on twin tree `895a2d7`, each in a fresh interpreter
([`checks/r6c/pilot_6d/pilot.md`](../out/twin6/checks/r6c/pilot_6d/pilot.md), moved there by round 6e, 16.4; round 6c's
own pilot is in [`checks/r6c/pilot_6c/`](../out/twin6/checks/r6c/pilot_6c/pilot.md)). `main` is the grid as it now runs (every
switch on, five years, read at two, three and five), the two-year runs are against its two-year readout, and two runs
are new: `no-consum` (round 5's reorder rule for the consumables, metal still generous) and `pre60` with `consum` on.
Two seeds show what the switch does, not how big its effects are.

* **Nothing waits.** No charge or screen waited for metal or for any consumable at two, three or five years, in any
  run of either lab or campaign. With round 5's rule for the consumables instead (`no-consum`, the same draws), the
  waits come back exactly as round 6c's pilot had them: 8,084 and 11,906 charge-days for the automated lab's
  aluminium in two years, 2,281 and 2,824 for its copper, 633-934 and 64-664 in the conventional lab.
* **What it costs.** Bought by two years, against the reorder rule with the same draws:

  | Campaign | Lab | Consumables bought (reorder rule) | Extra | On the shelf at two years (reorder rule) |
  |---|---|---|---|---|
  | Aluminium | automated | $631-644k ($454-475k) | $156-191k | $315-352k ($39-99k) |
  | Copper | automated | $2.21-2.37M ($1.03-1.33M) | $0.88-1.34M | $1.18-1.21M ($122-213k) |
  | Aluminium | conventional | $76-79k ($49k) | $27-30k | $26-31k ($4k) |
  | Copper | conventional | $229-232k ($92-100k) | $132-137k | $136-146k ($14-24k) |

  Metal's own extra, now measured with the consumables never waiting in both runs (`no-stock`), is $198-228k
  (automated aluminium), $408-566k (automated copper) and $27-47k in the conventional lab. (Round 6c's figures in 14.7
  compared all stock, the consumables on the reorder rule in both.) Over five years the automated lab bought
  $1.06-1.18M of aluminium's consumables and $4.72-4.89M of copper's, with $0.29-0.37M and $1.15-1.19M still on the
  shelf at the end; the conventional lab $138-146k and $357-367k. Every row reports both kinds side by side (14.7's
  question, answered for the consumables).
* **Where the money goes: copper's plates and nozzles.** The automated lab's copper uses one tungsten-coated plate and
  one hBN nozzle a run. Their planning rate is the rule's cap, 1.5 times the atomizer running copper 24 hours a day
  (10.7 a day), and their lead's 99th percentile is 228 days (plates) and 198 (nozzles). So the opening stock is
  2,767 plates ($969k) and 2,447 nozzles ($294k), and the lab kept 1,440-1,790 of each on the shelf at its lowest
  week; it used 6,325-6,887 of each in five years, 3.5-3.8 a day. Aluminium's plates (molybdenum) are 838 to start
  ($293k). Argon is 476 cylinders to start for aluminium and 159 for copper (43 days' lead at the 99th percentile); in
  practice a lab this size would take bulk liquid argon, which the model doesn't have. The rule is the one decision
  3 set for metal, as Sterling asked. Copper's plates and nozzles are used at about a third of their planning
  rate, so a rate from the lab's own use rather than the cap would keep about a third of that shelf (15.7).
* **`pre60` did exactly what `on2y` did** in 4 of 4 lab-seed pairs (15.3).
* **A two-year run is still the five-year run's first two years**, in all four lab-seed pairs: the results and the
  money as before, and now each consumable's use, money, stock, its value and its waits, and metal's and the
  consumables' money (11 checks a pair).
* **Seed 1's aluminium in the automated lab** tested 186 new alloys in two years (470 in five), against 685 with
  `consum` off and the same draws. From about day 150 more than half its atomizer runs failed as cold melts, so
  its lots seldom reached the 30 g a print takes: 497 alloys printed in five years against 1,388 in round 6c.
  [`checks/r6d/al_fails.md`](../out/twin6/checks/r6d/al_fails.md) runs it down over four seeds and 400 days:
  * **The trap is the heuristic's.** It sets the melt by the open database's liquidus, which for these aluminium
    alloys is below their own (a failed run's true superheat was -70 K, with zirconium left undissolved), and it
    searches around its best alloy so far without learning from a cold melt. Once such a melt succeeds and becomes
    the best, it keeps choosing that alloy's neighbours: in seed 2 with `consum` on, 382 of the 385 alloys it
    atomized had 0.8 wt% zirconium, most with 0.12 wt% scandium, and 58 % of their runs failed.
  * **With `consum` on, 2 of 4 seeds fell in (1 and 2); with it off, none did.** Melting earlier, without waiting for
    argon, plates or crucibles, gives such a melt more chances to succeed early. Whether that makes the trap likelier
    or only moves it between seeds, four seeds can't say: seed 1 with `consum` and any one other switch off stayed out
    (602-639 alloys tested in two years), and seed 3 stayed out either way. The grid's 16 seeds will show how often
    it happens; `nocons` (15.7) would pair it seed by seed.
  * Nothing here changes the stock rule. Whether the lab should learn from a cold melt is a model decision (15.7).
* **The crucibles in rotation** are on the shelf at t = 0 with `consum` (31.8-50.4 days earlier than without); no run
  waited for a crucible either way in two years.
* **The CPU it costs.** Timed again with nothing else on the runner
  ([`checks/r6d/retime.md`](../out/twin6/checks/r6d/retime.md); some of the pilot's own runs shared it with a third
  process), round 6d's two-year runs took 1.01 times round 6b's CPU in the automated lab and 1.24 times in the
  conventional (round 6c's pilot: 1.07 and 1.17), and 0.90 and 1.05 times the same runs without `consum`. The
  automated lab's 0.90 is seed 1's aluminium doing less; the stock rule itself costs next to nothing. Every re-timed
  run gave the pilot's row again. The plans' estimates don't apply these factors, as before (14.9).

### 15.3 `pre60` is moot

Decision 6's sensitivity orders the plates and hBN nozzles 60 days before t = 0. With `consum` on, their opening
stock is ordered at t = 0 and on the shelf then anyway, so ordering them earlier changes nothing: in the pilot
`pre60` did exactly what `on2y` did in all four lab-seed pairs (the results, the money by category, the stock's money
and its waits). Sterling kept it as a sensitivity unless `consum` made it moot. It does, so the experiment `pre60` has
left the grid (`bench6.EXPERIMENTS` and `TIERS`): tier 2 is now `plans`, `hpc` and `nostock`, 480 runs and 955
CPU-hours instead of 576 and 1,197. `pre0` stays an option of the engine; with `r6c="no-consum"` it still moves the
plates and nozzles, as in round 6c's pilot (14.7, and the test `test_pre0_moves_the_plates_and_nozzles`).

### 15.4 The decade, split by where it runs

* **On Actions:** `decade.json`, the cheap arms (both labs' heuristic and funnel and the conventional lab's BOFN and
  pKGFN, ten years, 12 seeds, 48 runs, about 102 CPU-hours), one wave beside the grid's first. Tier 1b's 8 jobs and
  its 12 fill the 20 a wave can run at once.
* **On BYU's supercomputer (ORC):** `decade_pkgfn3.json` and `decade_bofn3.json`, 12 runs each in 3 jobs of 4, through
  `hpc/byu_rc/orc.sh` on `main`. They are now cut for its tasks: `bench6 plan ... --hours 23`, orc.sh's
  `TIME=24:00:00` less an hour. A plan's `hours` sets only its estimates (the workflow always runs `--hours 5.2`, and
  orc.sh its own `HOURS`), so the plan files run either way.

What they need there is written up in [`slices/README.md`](../out/twin6/slices/README.md) (round 6d's section), read
from `main` at `4549479` (`hpc/README.md`, `hpc/byu_rc/README.md`, `orc.sh`, `twin_orc.py`, `twin_slices.sbatch`). In
short:

* **No change to `twin_orc.py`, `orc.sh` or the batch script.** A decade plan is an ordinary plan to them.
* **CPU family: Zen 3** (`CONSTRAINT=zen3`, partition `m12`, on every submit, cron included). It is the EPYC 7763's
  family, on which the GP check matched the reference in every part and round 6c's reference was first written.
  On ORC it is untested: the first task's GP check says, and a node that fails it makes no row.
* **Wall time: a run doesn't fit one task, and almost surely not one job.** A run is about 102-108 CPU-hours on the
  9V45 (115-129 at the 'high' late rate). At the 7763's 2.1 times that is 9 to 9.5 days, and it would fit one job only
  if `normal` on `m12` allowed about 11 days or more. ORC's README gives no limit for `normal` on its CPU partitions;
  `sacctmgr` and `sinfo` on a login node say (read-only, written out in the README).
* **Checkpoints: the chain that exists.** `bench6 ids --hours 23` saves each run at its next simulated day after
  23 hours, in the job's own worktree, and the job's next task reruns the GP check and carries it on: about 10 tasks
  a job at the 7763's speed, 5 at the 9V45's (`budget.md`). Keep `QOS=normal`, which isn't preempted, since a run saves
  only at `HOURS`.
* **Rows back:** none until a run reaches day 3,652. Then `orc.sh fetch twin <plan>` from an ORC session, the
  `git add -f` it prints and a push, and `python -m twin.bench6 fold` once both plans are complete.
* **Unchecked:** the wall-time limit, the GP check on ORC's nodes, a decade run's memory (16 GB for four, as on a
  runner) and ORC's per-core speed. `setup twin`, `submit twin` and `fetch twin` have never run on ORC, so the first
  session tests them too. Both plans at once are 6 tasks of 4 CPUs for about ten days, plus the gaps between tasks.

### 15.5 Checks, the reference and the re-cut

* **The engine is final at twin tree `895a2d7`** (commit `afdedc4`). Round 6d changed three files under `twin/`:
  `round6c.py` (the switch, the consumables' stock rule and their tracking), `bench6.py` (`consum` in `R6C_KEYS`,
  and `pre60` out of `EXPERIMENTS` and `TIERS`) and `test_round6c.py`. Every commit since changed only `out/` and
  `notes/`.
* **The tests.** `test_round6c.py` gains three: each consumable's planning rate against tier 1's busiest month and
  the full rate (`test_consum_rates`), the opening stock and the crucible pools on the shelf at t = 0
  (`test_consum_opening_stock_and_pools`), and a run that tracks every consumable and waits for none
  (`test_consum_tracked_and_never_waited`). The prefix-identity test now covers the consumables, the grid's test
  holds `pre60` out of it, and `test_pre0_moves_the_plates_and_nozzles` checks both ways: with `no-consum`, `pre0`
  brings the opening orders 60 days sooner; with `consum` on, they are on the shelf at t = 0 with or without it.
  All 65 tests of round 6's suites (`test_round6`, `test_round6b`, `test_round6c`, `test_like6` and
  `test_market6`; round 6c's 62 and these three) pass on the final tree `895a2d7`, in 598 s with nothing else running.
* **Off is round 6c** ([`checks/r6d/`](../out/twin6/checks/r6d/README.md), 15.1): with `consum` off, round 6d's
  engine gives round 6c's row and event log, both labs, two years.
* **The GP check's round 6c reference** ([`checks/gpcheck_r6c.json`](../out/twin6/checks/gpcheck_r6c.json)) was
  written again with `python -m twin.gpcheck6 write-r6c` on the final tree (commit `f3ccee7`), in 387 s on this job's
  AMD EPYC 9V74. Its three short BOFN and pKGFN runs now run with `consum` on, so their rows, logs and GP states
  differ from round 6c's, as they should. Its kernel probe equals tier 1's reference (made on an EPYC 9V45) in all
  seven groups, which is what makes it a reference for any CPU, as round 6c's was. Tier 1's and round 6b's references
  are unchanged: `consum` is a round 6c switch, and their runs have none.
* **The check** (`python -m twin.gpcheck6`, every job's first step, on Actions and on ORC) exits 0 with no problems
  on the final tree `895a2d7` (commit `517b98b`, clean), against all three references, in 694 s beside the resume
  check on this job's EPYC 9V74. The kernel probe, the nine short runs (tier 1's, round 6b's and round 6c's, three
  each) and the two late runs each equal their reference
  ([`checks/gpcheck_check_517b98b.json`](../out/twin6/checks/gpcheck_check_517b98b.json)).
* **The resume check** (`python -m twin.gpcheck6 resume`) exits 0 on the same tree in 672 s
  ([`checks/gpcheck_resume_517b98b.json`](../out/twin6/checks/gpcheck_resume_517b98b.json)). Each of its 11 runs,
  round 6c's three with `consum` on included, was stopped part way, saved, and carried on in a fresh interpreter,
  and its row, log and GP state match its reference.
* **The re-cut.** `TWIN_PIN=portable PYTHONHASHSEED=0 out/twin6/slices/cut_r6c.sh` from `vertical-lab` made all eight
  plans on twin tree `895a2d7` (commit `517b98b`, `twin/` clean). The workflow's own steps accept every one
  (`ci/twin_slices.py check-tree`, `jobs` and `ids`). Each plan's run ids are exactly its experiments' in `bench6`,
  each once, and none is among the 192 runs already folded.

  | Plan | Runs | CPU-hours (9V45) | Jobs | Waves (9V45 / 7763) | Where |
  |---|---|---|---|---|---|
  | `tier1b.json` | 96 | 1,463 | 8 | 9 / 19 | Actions |
  | `tier2.json` | 480 | 955 | 20 | 3 / 6 | Actions |
  | `tier3.json` | 96 | 441 | 16 | 2 / 4 | Actions |
  | `tier4.json` | 288 | 926 | 18 | 3 / 6 | Actions |
  | `tier5.json` | 96 | 340 | 9 | 2 / 4 | Actions |
  | `decade.json` | 48 | 102 | 12 | 1 / 2 | Actions |
  | `decade_pkgfn3.json` | 12 | 1,296 | 3 | 5 / 10 tasks of 23 h | ORC |
  | `decade_bofn3.json` | 12 | 1,225 | 3 | 5 / 10 tasks of 23 h | ORC |

  Tier 2 lost `pre60` (576 runs and 1,197 CPU-hours before). Tier 1b, tiers 3-5 and `decade.json` changed only
  their tree, their commit and their notes. The two ORC plans keep their jobs and runs, now cut for 23-hour tasks
  instead of 5.2-hour waves. [`checks/r6c/budget.md`](../out/twin6/checks/r6c/budget.md) prices each piece, with
  where it runs.

### 15.6 To run

On Actions, from the workflow on `main`, with the branch's final tree (`895a2d7`, the plans' `twin_tree`). Give each
plan its own `jobs` list: the workflow's concurrency group is the branch and `jobs`, so two dispatches with `jobs`
empty would queue one behind the other instead of running side by side. Tier 1b's 8 jobs and the decade's 12 fill
the 20 a wave can run at once.

```bash
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/tier1b.json -f jobs=1,2,3,4,5,6,7,8
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/decade.json -f jobs=1,2,3,4,5,6,7,8,9,10,11,12
```

Each next wave: the same command with `-f resume_run_id=<the previous wave's run id>` added, until
`out/twin6/slices/<plan>/status.md` lists nothing (tier 1b about 9 waves on 9V45 runners and 19 on 7763s; the decade's
cheap arms 1 or 2). Then `python -m twin.bench6 fold`. Nothing under `vertical-lab/twin/` may change until the last
wave of every plan in flight. The two network decade plans go to ORC instead (15.4), never also to Actions.

### 15.7 Left for later

* **Dispatching** `tier1b.json` and `decade.json` (15.6; the local session chains the waves), then tiers 2-5.
* **The supercomputer's two decade plans**: an ORC session (Sterling's) to set up, check the wall-time limit and
  submit them, the cron lines, and `fetch` ten days later (15.4).
* **`like6` and `tables6` for round 6c's rows**, after the grid's waves (14.11, unchanged). They will need the
  consumables' columns beside metal's; the rows carry them.
* **The consumables' extra stock over 16 seeds.** `nostock` prices metal's over the grid's seeds; nothing does the
  same for the consumables. An experiment `nocons` (the grid's arms with `r6c="no-consum"`, two years, 96 runs, about
  240 CPU-hours, like `nostock`) would. Offered, not added.
* **How the consumables' stock is sized.** The rule is metal's, as asked, and it keeps about $1.2M of copper's plates
  and nozzles on the automated lab's shelf (15.2), because their planning rate is the cap (the atomizer running copper
  around the clock) while copper gets about a third of it. A rate from the lab's own use, and bulk liquid argon
  instead of cylinders, are Sterling's to choose; neither is built.
* **The cold-melt trap** (15.2): the heuristic sets the melt by the open database's liquidus, which is too low for
  zirconium-bearing aluminium alloys, and it doesn't learn from a cold melt. Whether the lab should (a higher
  superheat after a cold melt, or Thermo-Calc's liquidus for alloys with zirconium) is a model decision, not made here.
* **Option D** (14.9) and **the market** (14.11) as before.

Nothing in `twin/` may change before a plan's last wave (or its last ORC task), or that plan has to be re-cut (14.11).

## 16. Sterling's answers to round 6d's decisions: round 6e (PR 427, 2026-12-09, second job)

Sterling answered round 6d's open decisions (its final comment on PR 427, and 15.7) the same day, to be built before
the grid is dispatched:

1. **Size the consumables' stock from the lab's own use.** Argon, the atomizer's plates, the crucibles and the hBN
   nozzles still never run out, and their use, stock, reorders and spend are still tracked, but each one's reorder
   point and order size are planned from the lab's own rate of use, not from metal's cap. Round 6d's rule put about
   $1.2M of copper's plates and nozzles on the automated lab's shelf while the lab used about a third of that.
2. **Add `nocons` to tier 2:** the grid's settings with the consumables allowed to run out, as before round 6d,
   paired by seed, 16 seeds, like `nostock` for metal.
3. **The cold-melt trap: the lab learns from cold melts.** A melt that fails cold is data, the way a real lab would
   treat it: the policy learns that the region fails, and the furnace setpoint may be raised for alloys like it,
   within the furnace's real limit. Check it against seed 1's aluminum, where the trap showed (15.2).

Then the same six steps as round 6d: the switch, the pilot, the reference, both GP checks, the tests and the re-cut
of every plan, with the supercomputer's write-up kept current. Every arm keeps at least 12 seeds (the grid 16) and
runs to its horizon's end. This job built all three, checked them, piloted them, re-wrote round 6c's GP reference
and re-cut every plan. Nothing was dispatched or submitted. Everything is simulated.

### 16.1 The consumables sized from each lab's own use

`consum` (15.1) keeps its items, its tracking and its shape: a reorder point covering the lead's 99th percentile
drawn whole, an order up to 30 more days, the opening stock on the shelf at t = 0. What changes is the planning rate
those are multiples of (`round6c.CONS_USE`, rule `use`, the grid's; round 6d's rule stays as `cons_rule=cap`, run id
suffix `_cons_rule-cap`, for pilots):

* **Each policy's own use.** The planning rate is the most the campaign used of the item in any 52 weeks of every
  run measured with its own policy: tier 1's 32 two-year runs a lab and policy (16 seeds, both stock rules) and, for
  the heuristic and the funnel, round 6d's two five-year pilot runs, which never waited for a consumable
  ([`checks/r6e/cons_use.md`](../out/twin6/checks/r6e/cons_use.md), made by `cons_use.py`). It is never above the full
  rate, the atomizer running that campaign every cycle: tier 1 took a consumable when it booked the work, and its
  queue had no end (12.5, 13.2), so the automated lab's copper with BOFN shows a busiest year of 9.9 plates a day
  against an atomizer that can use 7.1. A policy nothing measured (the SAASBO branch's, 16.7) takes the most of the
  three.
* **1.5 times the lab's own recent rate** replaces it when higher, as for metal (round 5's estimate: the last 60 days
  blended with the prior, or the last 30 days if higher). At t = 0 that estimate is its prior, a month of round 2's
  standing stock, which is what sets most of the conventional lab's consumables (its measured use is lower still).
* **Why the margin stays.** It was left out at first, and the pilot on that tree (`f460531`) showed why it is needed:
  in seed 1 the automated lab's copper waited 0.9 charge-days for argon in year four. An order placed on day 1,326
  took 47 days, past the 43-day 99th percentile, while use ran near the planning rate, so a reorder point of the
  planning rate times the 99th percentile ran out before it arrived. Metal's rule has always planned on 1.5 times the
  recent rate, which covers a lead that long; round 6d's rule for the consumables had it too, so the identity (16.5)
  is unaffected.
* **Why by policy.** A first version took every policy's rate from round 6d's pilot, which ran only the heuristic and
  the funnel. Tier 1 shows the automated lab's copper using about 1.6 times the funnel's plates, nozzles, crucibles
  and argon with BOFN and pKGFN, so a network arm with the funnel's stock could have run short in its first months,
  before its own rate caught up. That would have broken "never run out", which the pilot (heuristic and funnel only)
  could not have shown.

| Automated lab, a day | Heuristic or funnel | BOFN | pKGFN | Round 6d (every policy) | Full rate |
|---|---|---|---|---|---|
| Copper: plates, hBN nozzles | 4.55 | 7.15 | 7.15 | 10.72 | 7.15 |
| Copper: crucibles | 0.76 | 1.65 | 1.31 | 2.78 | 1.85 |
| Copper: argon cylinders | 0.81 | 1.47 | 1.40 | 2.21 | 1.47 |
| Aluminum: plates | 1.39 | 1.46 | 1.23 | 3.26 | 2.17 |
| Aluminum: crucibles | 0.58 | 0.61 | 0.51 | 1.70 | 1.41 |
| Aluminum: argon cylinders | 3.01 | 1.11 | 1.18 | 6.57 | 4.73 |

**What each lab now holds at t = 0** ([`checks/r6e/holdings.md`](../out/twin6/checks/r6e/holdings.md): each lab's twin
built at t = 0 with each rule, no day simulated):

| Lab | Policy | Opening stock, round 6e | Round 6d | 6e / 6d |
|---|---|---|---|---|
| automated | heuristic and funnel | $717k | $1,725k | 0.42 |
| automated | BOFN | $1,045k | $1,725k | 0.61 |
| automated | pKGFN | $1,013k | $1,725k | 0.59 |
| conventional | any of the three | $75k | $186k | 0.40 |

The automated lab's copper plates go from 2,767 ($969k) to 1,173 ($411k) with the funnel and 1,844 ($646k) with
BOFN, and its hBN nozzles from 2,447 ($294k) to 1,037 ($124k) and 1,631 ($196k). The margin leaves the automated
lab's opening stock as it was without it (its busiest-year rates are above 1.5 times its prior) and raises the
conventional lab's from $50k to $75k.

### 16.2 `nocons` in tier 2

`bench6.EXPERIMENTS["nocons"]`: the grid's settings (both labs, the three policies, 16 seeds, generous stock for
metal, every switch on) with `consum` off (`r6c="no-consum"`): the consumables back on round 5's reorder rule,
allowed to run out as before round 6d. Two years (`SENS_DAYS`), paired by seed with the grid's two-year readout,
which its runs equal to the day they first differ (round 6c's runs are prefix-identical). It prices the consumables'
stock rule as `nostock` prices metal's: 96 runs, run ids ending `_no6c-consum_d730`, tier 2 (`TIERS["nocons"] = 2`),
now `plans`, `hpc`, `nostock` and `nocons`.

### 16.3 The lab learns from cold melts (switch `cold`)

`twin/round6c.py` has a fifth switch, `cold`, on for the grid (`R6C = ("used", "hetero", "stock", "consum", "cold")`;
`r6c="no-cold"` turns it off alone, run id suffix `no6c-cold`). The model (`COLD`, `Campaign6c._cold_read`,
`_melt_tl`; the hooks are in round 6b's atomizer routine, where round 6b itself draws and changes nothing):

* **Reading a freeze.** The lab sets a melt at the liquidus it believes (its best simulation: Thermo-Calc's if run,
  else the open database's) plus the design's superheat. A failed run that round 6b's diagnosis reads as caused by
  its inputs (80 % accurate, 12.2) is checked for a freeze: it froze with the chance the cold-melt term of
  `physics.atomize` (0.55 / (1 + exp((superheat - 70) / 14))) makes of the run's failure chance less round 6b's chance
  failure, drawn from a stream of its own. A run read as transient is redone as before, at the same temperature; one
  read as caused by its inputs but not a freeze (flooding, wear) stops the lot as before.
* **What a freeze teaches.** From then on the lab melts that alloy, and every alloy like it, at least 75 K hotter
  than the melt that froze (`step_K`, assumed: about half the 150 K superheat the lab designs to). Each freeze it reads
  raises that floor again. The induction module's real limit caps it: the AMAZEMET rePOWDER melts to about 1,300 degC
  under argon (DAL's Edison assessment, `edison-trajectories/ultrasonic-atomization-temperature-assessment.md` at
  `535d3dd`); `physics.atomize` already wears copper's crucible and plate above it. A pour uses only the freezes read
  before it, so nothing learned later reaches back.
* **Alloys like it** carry at least as much of every element that raises the liquidus as the alloy that froze, less
  20 % of that element's range (`like_frac`, assumed). For aluminum those are its primary-phase formers
  (`thermo.AL_PRIMARY`: Zr, Sc, Ti, Cr, Mn, Fe and Er); for copper, Ni (a full solid solution to nickel's 1,455 degC)
  and the peritectic or high-melting additions Fe, Cr, Nb and Ti (Al, Mn and Si lower copper's liquidus). The
  liquidus rises with each, so an alloy with more of all of them melts no lower.
* **This lot:** a freeze read is redone with a new cup poured at the new floor, instead of the lot stopping (round
  6b's one redo). If the hotter cup freezes too, the lot stops ("froze again after a hotter redo").
* **The policies:** the frozen run stays in the atomize node's data (a run read as transient is the only one left
  out, 12.2), so BOFN's and pKGFN's atomize nodes learn that the region fails until the lab melts it hotter. The
  heuristic searches around its best alloy as before; with the melt raised, the alloys it keeps choosing now melt.
* **Each row reports it** (`r6.r6c.cold`, by campaign: the freezes read with their day, design and temperature, the
  melts raised, those the limit capped, the hotter redos and the stops; each readout's `cold_reads`).

**Checked against seed 1's aluminum** ([`checks/r6e/README.md`](../out/twin6/checks/r6e/README.md), `al_cold.py`: four
seeds, 400 days, the automated lab, `cold` on and off, as `checks/r6d/al_fails.md` ran them, on twin tree
`4080d34`):

| Seed | Failed share, `cold` on / off | Freezes read | Hottest melt, degC | Prints, on / off | New alloys tested, on / off | Best, on / off |
|---|---|---|---|---|---|---|
| 0 | 6 % / 18 % | 12 | 1,108 | 469 / 367 | 288 / 203 | 0.745 / 0.653 |
| 1 | 6 % / 56 % | 12 | 1,108 | 577 / 191 | 346 / 119 | 0.769 / 0.673 |
| 2 | 6 % / 58 % | 10 | 1,033 | 539 / 138 | 329 / 88 | 0.667 / 0.000 |
| 3 | 7 % / 10 % | 7 | 1,033 | 363 / 410 | 219 / 229 | 0.657 / 0.737 |

* **With `cold` off, each seed does exactly what round 6d's did** (the same failed share and prints), so round 6e's
  sizing changes nothing else here, and the trap is the same one.
* **With `cold` on, no seed falls into it.** Seed 1's lab read two freezes at 808 degC on day 37 and one at 958 degC on
  day 51, and from then on melted alloys like those at 1,033 degC or more. In 400 days it printed 577 lots instead of
  191 and tested 346 new alloys instead of 119.
* **The limit never binds for aluminum** (hottest melt 1,108 degC). The rule is conservative: most of the
  heuristic's later alloys are melted hotter than they need (in seed 0 nearly every one at 1,108 degC), which in
  `physics.atomize` costs only oxygen, 2.5 ppm a kelvin of superheat.
* **It doesn't make the search better in general.** Seed 3, which wasn't trapped, made fewer aluminum runs with
  `cold` on (794 against 938) and its best at 400 days is lower (0.657 against 0.737): from the first freeze the lab
  reads, the run takes another path, and the atomizer is shared with copper, whose lab read 2-5 freezes a seed and
  raised 189-434 melts, the limit capping 4-42. Four seeds show the trap gone, not how much `cold` moves the
  comparison; the grid's 16 seeds will.

### 16.4 The pilot

Round 6d's pilot was run again on round 6e's engine: two seeds of the heuristic (aluminum) and the funnel (copper),
both labs, HPC scale 1, 20 runs on twin tree `4080d34`, each in a fresh interpreter
([`checks/r6c/pilot.md`](../out/twin6/checks/r6c/pilot.md), `pilot.py`; round 6d's own pilot moved to
[`checks/r6c/pilot_6d/`](../out/twin6/checks/r6c/pilot_6d/pilot.md)). `main` is the grid as it now runs: every switch
on, the consumables sized from the lab's own use, five years, read at two, three and five. `cap` is the same run with
round 6d's sizing (`cons_rule=cap`), on the same draws. The two-year runs are against `main`'s two-year readout:
`on2y` (every switch on), `no-cold`, and `no-consum` (round 5's reorder rule for the consumables, tier 2's `nocons`).
Two seeds show what the changes do, not how big their effects are. A first pilot on the tree without the margin was
stopped at the wait it found (16.1).

* **Nothing waits.** No charge or screen waited for metal or for a consumable at two, three or five years, in any run
  of either lab or campaign, with either sizing. With the consumables allowed to run out (`no-consum`, the same
  draws), the automated lab's aluminum waited 4,469 and 6,684 charge-days in two years and its copper 1,319 and
  1,662; the conventional lab's 534-630 and 66-656.
* **What the change does to spend.** The consumables bought by each readout, the opening stock included, with the
  lab's own use and with round 6d's sizing (seeds 0 and 1):

  | Lab | Campaign | By 2 years: own use / round 6d's | By 3 years | By 5 years | Less, own use |
  |---|---|---|---|---|---|
  | automated | aluminum | $461-490k / $639-644k | $638-672k / $847-848k | $1.00-1.06M / $1.19-1.22M | $154-210k |
  | automated | copper | $1.66-1.94M / $2.20-2.37M | $2.57-2.60M / $2.91-3.04M | $4.19M / $4.56-4.71M | $349-544k |
  | conventional | aluminum | $62-70k / $72-73k | $78-85k / $96-98k | $125-130k / $134-140k | $4-17k |
  | conventional | copper | $134-143k / $212-228k | $182-232k / $254-268k | $273-299k / $347-360k | $22-86k |

  The saving is mostly at the start, the smaller opening stock, and it stays: by five years the automated lab's
  campaigns had spent $2.97M (aluminum) and $6.75-6.81M (copper) in all, against $3.14-3.16M and $7.18-7.25M.
* **What each lab holds.** The opening stock and what is on the shelf later, all consumables, seeds 0 and 1:

  | Lab | Campaign | At t = 0: own use / round 6d's | At 2 years | At 3 years | At 5 years |
  |---|---|---|---|---|---|
  | automated | aluminum | $158k / $378k | $141-179k / $332-339k | $137-139k / $305-346k | $154-165k / $314-340k |
  | automated | copper | $559k / $1,347k | $617-666k / $992k-1,157k | $709-864k / $1,124-1,232k | $684-795k / $1,129-1,283k |
  | conventional | aluminum | $22k / $35k | $21-25k / $27-33k | $17-23k / $30-32k | $17-19k / $32-34k |
  | conventional | copper | $53k / $152k | $53-66k / $133-140k | $52-55k / $135-141k | $52-88k / $138-139k |

  The automated lab's copper plates open at 1,173 ($411k) instead of 2,767 ($969k), and its hBN nozzles at 1,037
  ($124k) instead of 2,447 ($294k). In seed 0 the lab used 6,133 of each in five years (3.4 a day), and its lowest
  week still had 964 plates and 816 nozzles on the shelf (1,898 and 1,542 with round 6d's sizing): the reorder point
  covers the plates' 228-day 99th-percentile lead. Copper's shelf grows after the opening stock, to $617-864k, because
  1.5 times its recent rate overtakes the funnel's busiest year as its use ramps up; aluminum's stays near its
  opening stock. The conventional lab's argon and BN spray are planned from round 5's estimate under either rule
  (their measured use is lower), so only its plates, nozzles and crucibles change.
* **Both sizings do the same work** to every readout, in all four lab-seed pairs: the same best new alloy, new alloys
  tested, metal's waits, and money for the work itself (the consumables a run uses, partners and services, the lab's
  stages). Metal's own money moves by up to 3 %, either way: the market draws every order's lead, office delay,
  backorder and fees from one stream (`supply.Market.rng`), so different consumable orders move metal's later draws.
* **A two-year run is still the five-year run's first two years**, in all four lab-seed pairs: the results and the
  money as before, each consumable's use, money, stock, its value and its waits, metal's and the consumables' money,
  and now the freezes read before day 730 (13 checks a pair). A two-year run also reads freezes after day 730, in
  atomizer runs it booked before then, and its own total counts them (one, in the conventional lab's seed 0).
* **Learning from cold melts, two years** (`on2y` against `no-cold`, the same draws):

  | Lab | Seed | Campaign | Freezes read | Melts raised (capped at 1,300 degC) | Best new: on / off | New alloys tested: on / off |
  |---|---|---|---|---|---|---|
  | automated | 0 | aluminum | 13 | 2,283 (0) | 0.745 / 0.653 | 675 / 495 |
  | automated | 1 | aluminum | 13 | 2,262 (0) | 0.772 / 0.673 | 675 / 186 |
  | automated | 0 | copper | 4 | 767 (37) | 0.719 / 0.716 | 286 / 288 |
  | automated | 1 | copper | 3 | 783 (340) | 0.767 / 0.740 | 335 / 327 |
  | conventional | 0 | aluminum | 10 | 423 (0) | 0.744 / 0.621 | 123 / 109 |
  | conventional | 1 | aluminum | 7 | 436 (0) | 0.679 / 0.673 | 123 / 120 |
  | conventional | 0 | copper | 1 | 0 (0) | 0.700 / 0.698 | 7 / 5 |
  | conventional | 1 | copper | 2 | 61 (0) | 0.551 / 0.551 | 8 / 5 |

  Seed 1's automated aluminum, the trap of 15.2, tested 675 new alloys in two years instead of 186; seed 0's 675
  instead of 495. Both read their first freeze at 808 degC, on day 50 (seed 0) and day 37 (seed 1). Copper read 3-4
  freezes in the automated lab, at 1,128-1,259 degC, and moved little. Its alloys like those that froze near 1,250
  degC need a floor past the 1,300 degC limit, so the limit caps them: over five years 1,278-1,285 of the automated
  lab's 3,273-3,510 raised copper melts were capped. A hotter redo that froze too stopped 0-4 lots a campaign in five
  years.
* **The consumables allowed to run out** (`no-consum`, two years): besides the waits above, the automated lab bought
  $49-125k less of aluminum's consumables and $507-751k less of copper's than `on2y`, and held $32-137k on the shelf
  at two years instead of $141-666k. The results moved both ways (aluminum's best 0.747 and 0.796 against 0.745 and
  0.772; copper's 0.721 and 0.747 against 0.719 and 0.767): two seeds can't price the waits, which is what `nocons`
  is for.
* **The CPU it costs.** Seed 0's two years took 1.16 times round 6d's engine's CPU on the same runner in the automated
  lab and 1.02 times in the conventional (`../r6e/identity_<lab>.json`, both two runs at a time). Most of that is
  `cold`: 1.13 and 1.02 times the same runs without it, because aluminum out of the trap does more work (675 new
  alloys against 495 and 186). The sizing costs nothing measurable (five years: 818 CPU s with the lab's own use, 805
  with round 6d's). The five-year runs took 4.7 times the two-year runs' CPU in the automated lab and 2.8 in the
  conventional. The plans' estimates don't apply these factors, as before (14.9).

### 16.5 Checks, the reference and the re-cut

* **The engine is final at twin tree `4080d34`** (commit `d17392b`). Round 6e changed four files under `twin/`:
  `round6c.py` (`CONS_USE` by lab, campaign and policy, the `use` rule and `cons_rule`, the switch `cold` with `COLD`,
  `_cold_read`, `_melt_tl` and its report), `round6b.py` (the two hooks, `_cold_read` and `_melt_tl`, which round 6b
  itself leaves inert, and the redo after a freeze read), `bench6.py` (`cold` in `R6C_KEYS`, `nocons` in
  `EXPERIMENTS` and tier 2) and `test_round6c.py`. Every commit since changed only `out/` and `notes/`.
* **The tests.** `test_round6c.py` gains three: each consumable's rule at t = 0 under both sizings, round 6d's
  ordering at least as much of each and more of the plates and nozzles (`test_consum_sizing_levels`); the likeness
  rule, the floor, the step and the 1,300 degC cap (`test_cold_like_and_floor`); and seed 1's automated lab for 45
  days, which with `cold` on reads its aluminum's first freeze on day 37 and pours the lot's next cup at least a step
  hotter, and with it off reads none and never draws the cold stream (`test_cold_learns_and_pours_hotter`).
  `test_consum_rates` now checks every policy's rates against `CONS_USE` and the full rate, the fallback for a policy
  nothing measured, and round 6d's rule; the switch and run-id tests cover `cold` and `cons_rule`, and the grid's test
  `nocons`. All 68 tests of round 6's suites (`test_round6`, `test_round6b`, `test_round6c`, `test_like6` and
  `test_market6`; round 6d's 65 and these three) pass on the final tree `4080d34`, in 985 s beside the GP
  reference and check on this job's EPYC 7763.
* **Off is round 6d** ([`checks/r6e/`](../out/twin6/checks/r6e/README.md)): with `cold` off and round 6d's sizing,
  round 6e's engine gives round 6d's row and event log, both labs, two years: 59,206 bookings and 7,802 results in
  the automated lab, 8,310 and 1,153 in the conventional, every one the same.
* **The GP check's round 6c reference** ([`checks/gpcheck_r6c.json`](../out/twin6/checks/gpcheck_r6c.json)) was
  written again with `python -m twin.gpcheck6 write-r6c` on the final tree (commit `f1e6af7`), in 509 s
  on this job's EPYC 7763. Its three short BOFN and pKGFN runs now run with round 6e's sizing and `cold` on, so
  their rows, logs and GP states differ from round 6d's, as they should. Its kernel probe equals tier 1's reference
  (made on an EPYC 9V45) in all seven groups, which is what makes it a reference for any CPU, as before. Tier 1's and
  round 6b's references are unchanged: `cold` and the sizing are round 6c switches, and their runs have neither.
* **The check** (`python -m twin.gpcheck6`, every job's first step, on Actions and on ORC) exits 0 with no problems
  on the final tree `4080d34` (commit `f7e7d77`, clean), against all three references, in 1,028 s on this
  job's EPYC 7763, beside the resume check for its first eight minutes. The kernel probe, the nine short runs (tier
  1's, round 6b's and round 6c's, three each) and the two late runs each equal their reference
  ([`checks/gpcheck_check_f7e7d77.json`](../out/twin6/checks/gpcheck_check_f7e7d77.json)). It had passed
  once before, in 1,044 s, on commit `a5ec210`, with the new reference written but not yet committed; the record kept
  is the run on the commit that has it.
* **The resume check** (`python -m twin.gpcheck6 resume`) exits 0 on the same commit in 1,075 s, beside the check
  ([`checks/gpcheck_resume_f7e7d77.json`](../out/twin6/checks/gpcheck_resume_f7e7d77.json)). Each of its
  11 runs, round 6c's three with round 6e's switches included, was stopped part way, saved with its new state (the
  freezes read, the policy's name) and carried on in a fresh interpreter, and its row, log and GP state match its
  reference.
* **The re-cut.** `TWIN_PIN=portable PYTHONHASHSEED=0 out/twin6/slices/cut_r6c.sh` from `vertical-lab` made all eight
  plans on twin tree `4080d34` (commit `8b998c7`, `twin/` clean).
  [`checks/r6e/plans_check.py`](../out/twin6/checks/r6e/plans_check.py) checks them the way the workflow will use
  them: the workflow's own steps accept every one (`ci/twin_slices.py check-tree`, `jobs` and `ids`), each plan's run
  ids are exactly its experiments' in `bench6`, each once, and none is among the 192 runs already folded.

  | Plan | Runs | CPU-hours (9V45) | Jobs | Waves (9V45 / 7763) | Where |
  |---|---|---|---|---|---|
  | `tier1b.json` | 96 | 1,463 | 8 | 9 / 19 | Actions |
  | `tier2.json` | 576 | 1,197 | 20 | 3 / 7 | Actions |
  | `tier3.json` | 96 | 441 | 16 | 2 / 4 | Actions |
  | `tier4.json` | 288 | 926 | 18 | 3 / 6 | Actions |
  | `tier5.json` | 96 | 340 | 9 | 2 / 4 | Actions |
  | `decade.json` | 48 | 102 | 12 | 1 / 2 | Actions |
  | `decade_pkgfn3.json` | 12 | 1,296 | 3 | 5 / 10 tasks of 23 h | ORC |
  | `decade_bofn3.json` | 12 | 1,225 | 3 | 5 / 10 tasks of 23 h | ORC |

  Tier 2 gained `nocons`: 576 runs and 1,197 CPU-hours, 480 and 955 before. Tier 1b, tiers 3-5 and the three
  decade plans changed only their tree, their commit and their notes, which now give round 6e's CPU factor for the
  heuristic and funnel (16.4, not applied).
  [`checks/r6c/budget.md`](../out/twin6/checks/r6c/budget.md) prices each piece, with where it runs.


### 16.6 To run

On Actions, from the workflow on `main`, with the branch's final tree (`4080d34`, the plans' `twin_tree`). Give each
plan its own `jobs` list, so the two run side by side (the workflow's concurrency group is the branch and `jobs`).
Tier 1b's 8 jobs and the decade's 12 fill the 20 a wave can run at once.

```bash
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/tier1b.json -f jobs=1,2,3,4,5,6,7,8
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/decade.json -f jobs=1,2,3,4,5,6,7,8,9,10,11,12
```

Each next wave: the same command with `-f resume_run_id=<the previous wave's run id>` added, until
`out/twin6/slices/<plan>/status.md` lists nothing (tier 1b about 9 waves on 9V45 runners and 19 on 7763s; the
decade's cheap arms 1 or 2). Then `python -m twin.bench6 fold`. Nothing under `vertical-lab/twin/` may change until
the last wave of every plan in flight (so issue 551's SAASBO branch runs from its own branch, 16.7). The two network
decade plans go to ORC instead (15.4), never also to Actions.

### 16.7 What issue 551's SAASBO branch needs to rebase onto round 6e

`claude/issue-551-20261209-0414` (15 commits, head `c90d08e` at 09:00 UTC) starts from `8abda27`, round 6c's cut
script, twin tree `87e6095`: round 6c's tree, not round 6d's. Rebasing it onto round 6e's final commit brings in
rounds 6d and 6e at once. Checked here without changing that branch (`git merge-tree` against this branch's head; its
own notes, `twin_saas6.md` section 6, checked a merge with round 6e before the margin, 16.1):

* **No textual conflicts.** Its changes under `twin/` (`bench6.py`: the SAAS experiments, their tiers 8 and 9,
  `make_policies` and `timings`; `opt/policies3.py`; the new `opt/saas6.py`, `opt/saas6_cost.py` and
  `tests/test_saas6.py`; one line each in `test_round6.py`'s and `test_round6c.py`'s grid tests) merge cleanly with
  6d's and 6e's.
* **Its arms inherit round 6e's engine**, since `_arms6c` builds them with every switch on: the consumables never
  run out, sized by the fallback rate (`CONS_USE[...]["*"]`, the most of the three measured policies, since GP-BO,
  SAASBO and BOFN-SAAS have no measured use), and the lab learns from cold melts. To size them by their own use
  instead, add their measured rates to `CONS_USE` once a run of each exists (by adding their rows to
  `cons_use.py`'s sources, which then reports the table to paste).
* **Its five rows** (the automated lab's SAASBO at 180 and 330 days and GP-BO at five years, the conventional lab's
  SAASBO at two years and BOFN-SAAS at one) and the cost model calibrated on them were made on round 6c's engine.
  Round 6d changed the heuristic's and funnel's CPU by 1.01-1.24 times and round 6e by 1.02-1.16 (15.2, 16.4),
  neither measured for SAASBO: re-time one short run after the rebase before cutting its plans.
* **Its plans are its own.** Merging it into `claude/twin-round6` while tier 1b, `decade.json` or the ORC decade
  plans are in flight would change `twin/` under them (14.11): rebase it onto round 6e's final commit and cut and run
  its plans from its own branch (`-f branch=claude/issue-551-...`), or merge it only after the last wave.
* **After the rebase:** `test_round6`, `test_round6c` and `test_saas6` (the last needs `requirements-saas.txt`), and
  the GP check, which its experiments don't touch.

### 16.8 Left for later

* **Dispatching** `tier1b.json` and `decade.json` (16.6; the local session chains the waves), then tiers 2-5, `nocons`
  in tier 2.
* **The supercomputer's two decade plans** (15.4, the slices README): an ORC session, Sterling's.
* **`like6` and `tables6` for round 6c's rows**, after the grid's waves (14.11). They will need the consumables'
  columns beside metal's and the cold-melt counts; the rows carry both.
* **The consumables' rates for policies nothing measured** (the SAASBO branch's GP-BO, SAASBO and BOFN-SAAS): the
  fallback is the most of the three measured. Once their runs exist, their rows can be added to `cons_use.py`'s
  sources (16.7).
* **Bulk liquid argon** instead of cylinders (15.7): not built.
* **How conservative the cold rule is.** Alloys like one that froze are melted at least 75 K above it, so most of the
  heuristic's later aluminum melts are hotter than they need (16.3), which costs only oxygen in this model. A rule
  that tracks each alloy's own liquidus (Thermo-Calc's for zirconium-bearing alloys) would be closer to a real lab;
  the 75 K step and the 20 % likeness are assumed.
* **Copper at the furnace's limit.** Copper's freezes come at 1,128-1,259 degC, so the floor for alloys like them is
  past 1,300 degC and the limit caps it: over five years about 1,280 of the automated lab's 3,300-3,500 raised copper
  melts were capped (16.4). Those alloys are melted at the limit and may freeze again; a lab might stop choosing them
  instead, which the policies don't do. Few lots stopped (2-3 a seed), so it is left as it is.
* **Option D** (14.9) and **the market** (14.11) as before.

Nothing in `twin/` may change before a plan's last wave (or its last ORC task), or that plan has to be re-cut (14.11).

## 17. Sterling's round 6f: GPs learn from every result, SAASBO joins the grid, and suggestion time costs simulated time (PR 427, 2026-12-09, third job)

Sterling, on PR 427 (2026-12-09), starting from round 6e (twin tree `4080d34`):

1. **Remove the 600-row cap.** `gp.Node.fit` kept the first rows past its cap and never changed again. Fit every GP
   on all its data: the default GP, BOFN's and pKGFN's nodes, SAASBO's. Time the uncapped fits first (fit plus
   acquisition at n = 600, 1,000, 1,500 and 2,000, in both campaigns' dimensions, for each model), record them in
   PR 552's timing record, then re-estimate every plan's CPU-hours and wall time.
2. **Merge PR 552** (SAASBO at BoTorch's defaults) and add SAASBO arms to the grid for both labs at 16 seeds and
   five years; BOFN-SAAS too if its cost allows.
3. **Suggestion time is simulated time, and SAASBO falls back to the default GP when it gets slow.** Each fit's and
   acquisition's time on a stated reference machine holds back the next experiment. SAASBO switches to the default
   GP once that would delay the lab enough to matter: propose the threshold, run a small sensitivity, and record when
   each run switched, at what n and why. Every GP arm pays for its time, and each arm's total delay is reported.
4. **Route any arm too slow for 6-hour waves** (SAASBO's, and the network decades already) to BYU's supercomputer,
   with the same write-up as the decade plans.

Then the six steps again: the pilot, the reference, both GP checks, the tests and the re-cut of every plan. Every arm
keeps at least 12 seeds (the grid 16) and runs to its horizon's end. This job did all of it. Nothing was dispatched
or submitted. Everything is simulated.

**Read this first: the automated lab's GP arms now cost 10-50 times what they did.** Once its GPs stop being frozen
at 600 rows, its nodes grow to thousands of rows: aluminum's print node to about 4,900 rows in five years and
copper's DED node to about 6,800-7,500. A network decision then takes minutes, and a five-year BOFN or pKGFN run about
700-1,000 CPU-hours (20-24 capped). That is also 700-1,000 hours the simulated lab waits for its suggestions. A
network run needs about 25 GB of memory by year five and 100 GB by year ten. The grid's runnable plans come to about
540 CPU-hours on Actions and 62,000 on ORC. The two network decade plans are about 85,000 and 109,000 CPU-hours,
close to a year of 23-hour tasks back to back: they are cut, but can't run as they stand. 17.12 sets out what could
bring them back within reach; that is Sterling's call.

### 17.1 The cap, and the switch `uncap`

**What the cap did.** `gp.Node(max_n=600)` (300-400 for a network's nodes, `policies2.BOFN`) subsampled its rows to
`max_n` once it had more: the newest half and a random half of the rest, drawn from a generator seeded with the row
count. The very next line returned early whenever the subsample's length equaled the model's `n`. Past the cap that
length is always `max_n`, so from its first fit past the cap a GP never changed again: no refit, no rebuild, nothing
learned from any later result. In round 6 that froze every GP the automated lab had within its first year: copper's
PIP and screen nodes in months (2,250 PIPs and 1,950 screens in two years, PR 552's note), aluminum's print node
(9 rows a print) in weeks.

**The switch.** `uncap` is round 6c's sixth switch, on for the grid (`R6C = ("used", "hetero", "stock", "consum",
"cold", "uncap", "think")`; `r6c="no-uncap"` turns it off alone, run id suffix `no6c-uncap`). With it, `Twin6c` sets
every GP node's `max_n` to `None` when it builds the policies, and `Node.fit` (and `SaasNode.fit`) skip the subsample
when `max_n` is `None`. Every GP then fits on all its rows: GP-BO's and SAASBO's GP, and every node of BOFN, pKGFN
and BOFN-SAAS. Nothing else changes: each refits its hyperparameters on the same schedule as before (GP-BO every 4
new results, a network node at its `refit_every` and 40 % growth, a SAAS GP at every new result), and is rebuilt with
its last hyperparameters in between.

**Off is round 6e.** With `uncap` and `think` off, round 6f's engine gives round 6e's GP reference runs exactly
([`checks/r6f/identity.json`](../out/twin6/checks/r6f/identity.json), `identity.py`): each of round 6c's three short
BOFN and pKGFN runs, in a fresh interpreter, has the same row, event log and GP state as the committed reference. That
is 462 results and 4,806 bookings for the automated lab's BOFN, and 141 results and 1,876-1,968 bookings for the
conventional lab's two.

### 17.2 What a fit and a suggestion cost: the timing study

Before anything else in the engine changed, each model was timed uncapped on this job's runner: one core of an AMD
EPYC 9V74 (a GitHub-hosted 4-vCPU runner), round 6's pin, torch 2.15.0, BoTorch 0.18.1, gpytorch 1.15.2, and JAX 0.9.2
in float32 for NUTS ([`checks/r6f/timing.py`](../out/twin6/checks/r6f/timing.py)). The 119 rows went into PR 552's
record, [`saas/timings.jsonl`](../out/twin6/saas/timings.jsonl), in its schema, with a `model` field
(`gp_map`, `saas_nuts`, `net_bofn3`, `net_pkgfn3`) and three new events: `bench_acq`, `bench_grad` and `bench_mem`
([`saas/README.md`](../out/twin6/saas/README.md); the table is in [`saas/timings.md`](../out/twin6/saas/timings.md)).
Each model was timed at n = 600, 1,000, 1,500 and 2,000, in aluminum's 23 inputs and copper's 14:

* **The default GP** (GP-BO's, and SAASBO's after it switches): a MAP fit of its hyperparameters and a rebuild with
  them, then GP-BO's acquisition over 384 candidates. A full fit runs until L-BFGS-B stops, which took 34
  evaluations (aluminum, 600 rows), 199 (copper, 600) and 305 (copper, 1,000). Aluminum's at 1,000 rows passed 1,400
  in 11 minutes and was stopped. So past those, a fit was stopped after 12 evaluations and timed per evaluation. The
  law charges a fit 199 evaluations, the median of the three full fits, at the per-evaluation cost.
* **SAAS** (SAASBO's GP): one leapfrog gradient of NUTS's potential at each n, and full chains at BoTorch's defaults
  (512 warm-up, 256 samples, thinning 16) at n = 100-600. Also SAASBO's acquisition over the 16 kept draws.
* **The networks** (BOFN and pKGFN): round 6's committed day-300 checkpoints of the automated lab
  (`checks/late/`), every node of both campaigns grown to n rows. Each node is rebuilt on its rows, then a whole
  decision is made (`_candidates`) and the new designs are valued alone (`_refresh_new`). The process's memory is
  read after each.

**The laws** (`twin/opt/think6.py`, `LAWS`; fitted by [`checks/r6f/laws.py`](../out/twin6/checks/r6f/laws.py), with
each law's errors in `laws.json`): non-negative polynomials in n / 1000 (and n²d for the kernel), seconds on the
reference machine. What they give:

| One call, seconds on the reference machine | n = 600 | 1,000 | 1,500 | 2,000 |
|---|---|---|---|---|
| Default GP: MAP fit (199 evaluations) | 28 | 128 | 433 | 1,026 |
| Default GP: rebuild | 0.07 | 0.28 | 0.9 | 2.1 |
| GP-BO's acquisition | 0.65 | 1.1 | 2.5 | 5.3 |
| SAAS: one NUTS chain, aluminum (copper) | 620 (533) | 2,392 (2,149) | 7,331 (6,786) | 16,527 (15,558) |
| SAASBO's acquisition | 6 | 19 | 50 | 99 |
| A network's whole decision, every node at n (BOFN and pKGFN, measured) | 5-14 | 14-30 | 30-77 | 31-113 |

A chain is JAX's compile (15.7 s) plus 15,375 gradient-equivalents (the warm-up's and the samples' leapfrog steps,
fitted to the full chains) at the gradient law. At 4.6 hours for 2,000 rows, each of the automated lab's aluminum
results, about one a day, would hold the lab back that long.
At 4,000 rows a network decision takes 163-505 s and at 7,000 rows 462-1,837 s. **The memory** of the networks' process
grew from 1.1 GB with every node of both campaigns at 600 rows to 2.2, 4.1 and 6.9 GB at 1,000, 1,500 and 2,000:
about 0.6 GB plus 78 bytes for each row squared, per output (20 outputs at n), read after a decision. Between
decisions a run keeps about half that (17.10).

### 17.3 Suggestion time is simulated time (switch `think`)

`think` is round 6c's seventh switch, on for the grid (`r6c="no-think"` turns it off alone, run id suffix
`no6c-think`). The lab's computer is a stated reference machine: **one core of an AMD EPYC 9V74 under round 6's pin**,
the runner the timing study ran on (`think6.REF`). Each GP's work is charged what it takes there:

* **What is charged.** Each policy has one ledger, shared by its GP nodes (`think6.attach`). It is charged:
  * every hyperparameter fit (`map_fit_s`) and every rebuild (`rebuild_s`) of a default GP or a network node, at its
    rows and inputs;
  * every NUTS chain of a SAAS GP (`nuts_s`);
  * every acquisition: GP-BO's (`gpbo_acq_s`), SAASBO's on its mixture (`saas_acq_s`), and a network's whole decision
    or its new designs alone (`net_acq_s`, at its nodes' sizes).

  The heuristic and the funnel have no GP and are charged nothing. A call's charge is the ledger after it less
  before it.
* **What it delays.** The twin asks a campaign's policy for its next experiments at hour g. If that call was charged
  s hours, its actions go in at g + s, not g. Under the twin's one-hour step they go in within the same step;
  longer, they are held until the step that holds g + s, and the policy isn't asked again meanwhile: the lab is
  waiting for its computer. A pending suggestion is part of the run's state (`_loop["thk"]`), so a run stopped
  and carried on by checkpoint holds it too.
* **Laws, not the clock.** The charge is the law's seconds at the call's n and d, not the wall time of the machine
  running the twin. A row is the same on any CPU that passes the GP check, and a faster or busier runner doesn't
  change what the simulated lab waits. The CPU-hours a run costs are a separate matter (17.6).
* **What a row reports** (`r6.r6c.r6f`, `round6c.report6f`). By campaign:
  * the GP outputs and their rows (largest and in all), and any cap;
  * the hours charged and their delay, by kind (fits, rebuilds, NUTS chains, acquisitions, with counts);
  * the calls charged, those held past the hour, and those over 0.25, 1, 4 and 24 hours;
  * the hours by week;
  * for SAASBO and BOFN-SAAS, the SAAS nodes, their NUTS fits and each switch (17.4).

  Each readout (two, three and five years, ten for the decade) carries the hours charged by its day (`think_h`), so a
  shorter run's readout equals the longer run's, as round 6c's readouts do.

The delay is an upper bound on what thinking costs the lab: a suggestion that is late while nothing could start
anyway costs nothing. Comparing a run with `think` on and off on the same draws would price it.

### 17.4 SAASBO's switch to the default GP, and its threshold

**The rule** (`SaasNode.fit`, `_switch`). Before each NUTS chain, a SAAS GP predicts how long the suggestion it is
about to make would take on the reference machine: a chain at its rows and inputs plus SAASBO's acquisition
(`think6.saas_suggest_s`). Past the threshold, it becomes the default GP it stands in for, for good. For SAASBO that
is GP-BO's (`gp.Node('gp', refit_every=4)`); for a BOFN-SAAS node, the network node's own refit rule. Its first fit is a
fresh hyperparameter fit on every row. The node records `switched`: the simulated day, n and d, the predicted hours,
the threshold, its NUTS fits until then and the reason ("the next SAAS suggestion would take 0.52 h on the
reference machine (a NUTS chain at n = 898 and the acquisition), more than 0.5 h"). The row reports it by campaign.
From then on SAASBO's posterior in numpy is the default GP's (`TinyGP`) instead of the SAAS mixture's (`TinySAAS`):
`SAASBO6.TINY` picks by the node's kind.

**The threshold: 0.5 hours a suggestion** (`round6c.SAAS_MAX_H`, the run option `saas_max_h`). The experiment
cycle that binds both labs is the atomizer's run: 2.2 hours for aluminum and 3.4 for copper in the automated lab
(`round5.ATOM_RUN_H`). Half an hour is about a quarter of aluminum's run and a sixth of copper's. A suggestion that
takes longer holds the lab's bottleneck idle for a large share of a run every time the next run waits on it, and in
the automated lab a result comes in every hour or two. The SAAS GP reaches it at 898 rows with aluminum's 23 inputs
and 936 with copper's 14 (0.50 h; 0.17 h at 600 rows, 0.67 h at 1,000).

* **In the automated lab** (the cost model, 17.6): aluminum's GP gets there around day 1,295, in year four. Copper's
  stays below it for five years (502 rows) and reaches it around day 3,568.
* **In the conventional lab**: aluminum reaches 898 rows only around day 3,224 of the decade (about 500 rows in five
  years), and copper never gets close.

One threshold serves both labs, so the two run the same policy.

**The sensitivity** (`saas_max`, `bench6.SAAS_MAX_SENS`): the automated lab's SAASBO with the switch at 0.25 h and at
1 h, 12 seeds each, five years (24 runs, run ids ending `_saas_max_h-0.25` and `_saas_max_h-1.0`). They are paired by
seed with the grid's SAASBO at 0.5 h (`saas`, seeds 0-11). At 0.25 h the switch comes at 691 rows (aluminum) and 727
(copper), about day 1,194 for aluminum. At 1 h it comes at 1,159 and 1,198, about day 1,464. The conventional lab
isn't in it: its SAAS GP reaches none of the three thresholds in five years.

### 17.5 SAASBO and GP-BO in the grid, and BOFN-SAAS in the conventional lab only

**PR 552 is merged** (commit `57fb8e6`, no conflicts). It brings issue 551's SAAS comparison:
* the policies (`twin/opt/saas6.py`): SAASBO at BoTorch's defaults (512 warm-up, 256 samples, thinning 16, a chain
  at every new result), GP-BO with BoTorch's default GP (round 2's pair, which round 6 lacked), and BOFN-SAAS;
* the timing record and its cost model (`saas6_cost.py`), and its notes ([`twin_saas6.md`](twin_saas6.md)).

Its experiments are now built on round 6f's engine, every switch on (`uncap` and `think` included):

* **`saas`**: both labs' GP-BO and SAASBO, **16 seeds, five years** like the grid's arms (64 runs; 12 seeds in PR 552),
  read at two, three and five years. SAASBO switches at 0.5 h (17.4).
* **`saas_max`**: the threshold's sensitivity (17.4), 24 runs.
* **`saas_bofn`, the conventional lab only.** BOFN-SAAS puts a SAAS GP on each node BOFN builds with its node kind:
  aluminum's print, section and pip nodes, copper's ded, pip and screen. Each runs a chain for each output at every
  decision that brings the node rows, until the node switches at the same threshold. Priced by round 6f's cost model
  (`think6_cost`, BOFN's rates and decisions with those chains, decisions at BOFN's law, a lower bound):
  * **The automated lab: 1,254 hours a run by two years, 1,913 by five, 8,273 by ten.** Copper's three nodes reach
    the threshold in their first year (ded on day 247, pip 306, screen 355). Until then each runs a chain an output
    at almost every decision, about 1,000 hours of NUTS in copper alone. Twelve seeds would be about 23,000
    CPU-hours, and each run about 80 days on one core. **Its cost doesn't allow it.**
  * **The conventional lab: 9 hours a run by two years and 105 by five.** No node reaches the threshold in five years;
    aluminum's print node gets there around day 2,416 of a decade. Twelve seeds are about 1,250 CPU-hours, about 5
    tasks of 23 hours a run on ORC. **It runs**: 12 seeds, five years, paired by seed with the grid's conventional
    BOFN (`arms`), on ORC (17.10).

  So `saas_bofn` has the conventional lab's 12 runs (`EXPERIMENTS["saas_bofn"]`, `test_saas6` and `test_think6` check
  it). It still answers whether SAAS nodes help BOFN, in the lab where their cost allows it. It doesn't compare the
  two labs with BOFN-SAAS.
* **`decade_saas`** (PR 552's: both labs' GP-BO and SAASBO, ten years) **is not cut**. Sterling asked for five
  years, and uncapped, the automated lab's runs would take about 2,850 CPU-hours a run (GP-BO) and 3,100 (SAASBO).
  The conventional lab's would take 5 and 75.

**The consumables** of GP-BO, SAASBO and BOFN-SAAS are planned on the fallback rate, the most of the three measured
policies (16.7), until their own runs exist.

### 17.6 What each arm's suggestions cost and delay

[`checks/r6f/cost6f.md`](../out/twin6/checks/r6f/cost6f.md) (`python -m twin.opt.think6_cost`) prices one run of
each GP arm from the laws. It uses how big each GP gets by when:
* **GP-BO's and SAASBO's GP**: the results by day of round 6c's kept GP-BO runs (the automated lab's five-year run,
  the conventional lab's pilot). SAASBO's chains per new result are as its own runs made them.
* **A network's nodes**: tier 1's step counts (the median run's, linear in days) times each node's rows a step,
  from round 6's day-300 checkpoints. Each node refits on its own rule and is rebuilt at each decision that brings it
  rows, and each decision is charged at the nodes' sizes.

Its hours are the suggestions' time on the reference machine. That is what the simulated lab waits (`think`), and
on a runner like the reference it is also the CPU time the run spends on its GPs. `capped` is the same with round 6e's
rule. A plan's run is priced as round 6e's estimate plus the uncapped GP work less the capped
(`bench6.timings`, which reads `cost6f.json`'s `groups`); GP-BO and SAASBO are priced as the SAAS cost model's engine
plus their uncapped GP work.

| Arm | Lab | Hours of suggestions a run: 2 y / 5 y / 10 y | Capped, 5 y | A five-year run, CPU-hours (high) | GP rows at 5 y |
|---|---|---|---|---|---|
| GP-BO | automated | 0.2 / 34 / 2,839 | 1.3 | 37 (56) | aluminum 1,950 |
| GP-BO | conventional | 0.2 / 0.7 / 3.8 | 0.7 | 1.3 (1.9) | aluminum 500 |
| SAASBO, 0.5 h | automated | 4.1 / 172 / 3,089 | 50 | 175 (263) | switched at 898 (day 1,295) |
| SAASBO, 0.25 h | automated | 4.1 / 98 / 2,940 | 50 | 101 (152) | switched at 691 (day 1,194) |
| SAASBO, 1 h | automated | 4.1 / 357 / 3,286 | 50 | 360 (540) | switched at 1,159 (day 1,464) |
| SAASBO, 0.5 h | conventional | 0.9 / 10 / 73 | 10 | 11 (16) | aluminum 500, no switch |
| BOFN | automated | 44 / 704 / 7,044 | 20 | 726 (1,073) | print 4,896; ded 6,841 |
| BOFN | conventional | 0.8 / 2.3 / 7.1 | 2.1 | 1.4 (1.5) | print 675; ded 225 |
| pKGFN | automated | 67 / 983 / 8,995 | 24 | 1,005 (1,492) | print 4,030; ded 7,504 |
| pKGFN | conventional | 0.1 / 1.0 / 5.5 | 0.7 | 1.6 (1.8) | print 630; ded 225 |
| BOFN-SAAS, 0.5 h | automated | 1,254 / 1,913 / 8,273 | 69 | not cut | ded, pip, screen switched in year one |
| BOFN-SAAS, 0.5 h | conventional | 9.3 / 105 / 295 | 18 | 104 (155) | print 675, no switch |

* **Each arm's total delay** is its hours of suggestions: what the simulated lab waits for its computer, at most.
  The automated lab's networks wait about 700 and 1,000 hours over five years, a month or more, most of it in years
  three to five. Late in a run a decision takes about 10-30 minutes, many times a day. GP-BO waits 34 hours, and
  SAASBO 172 hours before and after its switch. The conventional lab's arms wait at most 11 hours in five years
  (BOFN-SAAS 105).
* **Where it goes.** In the automated lab, mostly decisions (the networks' 425-704 hours), NUTS chains (SAASBO's 137
  hours before its switch) and fits (GP-BO's 32 hours of MAP fits at 1,000-2,000 rows). A GP-BO fit at aluminum's
  1,950 rows takes about 15 minutes, every 4 results.
* **The rows the grid makes will say** what each run actually waited: `r6.r6c.r6f`, its hours, held calls and the
  calls over an hour.
* **Rough where it says so.** Node rows are linear in days. The networks' law is the automated lab's day-300
  decision, so with fewer candidates the conventional lab's decisions are likely overcharged, by hours over five
  years. That shows as think hours above the run's own CPU-hours, as for the conventional BOFN. A fit is charged the median full fit's 199 evaluations, but the optimizer's count varies widely. Aluminum's
  full fit at 1,000 rows passed 1,400 evaluations (13 minutes) and was stopped. So a run's real CPU in fits could
  be several times the estimate, mostly GP-BO's, whose GP work is fits. The lab's wait stays the law's, the same
  on every CPU. Below 600 rows, every law is an extrapolation.

### 17.7 SAASBO's chains kept their memory: fixed

The first pilot (17.8) showed it: the conventional lab's SAASBO run grew by about 200 MB each time its GP ran a NUTS
chain. [`checks/r6f/jax_cache.py`](../out/twin6/checks/r6f/jax_cache.py) isolates it
([`jax_cache.json`](../out/twin6/checks/r6f/jax_cache.json)). Ten `saas6.fit_nuts` chains at n = 20-56, each in the
same process, left it **222 MB larger after each chain**: JAX keeps every program it compiles, and each chain compiles
anew, with new data in a new model. A five-year SAASBO run in the automated lab runs about 1,400 chains before and
after its switch (aluminum's 898 and copper's 500). At 222 MB a chain that is about 300 GB, more than any runner or
ORC task has. The conventional lab's would have stopped a hosted runner within a year. PR 552's runs were short
enough (95 chains at most) not to show it.

**The fix** (`saas6.fit_nuts`, commit `78ca9de`): `jax.clear_caches()` after each chain. The same ten chains then
leave the process 5.6 MB larger each. Compiling is deterministic, so the draws don't change. The model's state after
each of four chains (the fourth repeating the second) hashes the same with and without the fix, each in a fresh
interpreter. A chain compiles a few seconds longer (about 12 s against 9 s on that busy core), and the laws already
charge a whole compile at every chain (15.7 s, timed in fresh processes). `test_think6` checks that each fit clears
the caches. The first pilot was stopped and run again on the fixed engine.

### 17.8 The pilot

[`checks/r6f/pilot.py`](../out/twin6/checks/r6f/pilot.py) runs seed 0 of the grid's config, shortened, one run a
process under round 6's pin, on this job's runner (an EPYC 9V74, the reference machine's kind): every round 6c switch
on, with `uncap` and `think`. [`pilot.md`](../out/twin6/checks/r6f/pilot.md) has the table; the rows and the timing
record of every SAAS chain and acquisition are in [`pilot_rows/`](../out/twin6/checks/r6f/pilot_rows/). All four
runs were on the fixed engine (17.7); the SAASBO runs' first tries were stopped.

| Run | Days | Threshold | Aluminum's GP | Charged (both campaigns) | Longest | Switched | Wall-clock |
|---|---|---|---|---|---|---|---|
| The automated lab's SAASBO | 365 | 0.0055 h (19.8 s) | 147 rows; 37 chains, then 26 MAP fits and 74 rebuilds | 0.24 h | 19.8 s | day 263.75, n = 44 | 29 min |
| The conventional lab's SAASBO | 730 | 0.5 h (the grid's) | 77 rows; 43 chains | 0.24 h | 23 s | no | 43 min |
| The automated lab's GP-BO | 365 | - | 183 rows; 44 MAP fits, 118 rebuilds | 0.066 h | 1.4 s | - | 16 min |
| The conventional lab's BOFN | 730 | - | largest node 288 rows | 0.44 h | 10 s | - | 28 min |

* **The switch works.** At the grid's 0.5 h the automated lab's aluminum switches at about 898 rows in year four, past
  a pilot's reach, so this run's threshold was lowered until the law put the switch within the year (n = 43; a chain
  is at least JAX's 15.7 s compile). On day 263.75, with 44 rows, the next suggestion was predicted at 0.0055 h, over
  the threshold: the GP became the default GP, and the run recorded the day, n, the predicted hours, the threshold,
  the 37 chains before it and the reason. It carried on to day 365 on the default GP (26 MAP fits, 74 rebuilds).
  Copper's GP had 4 rows by then, after one chain.
* **No suggestion was held past the hour** in either run, and each moved later the actions that waited for it: 1,310
  in the automated lab and 855 in the conventional lab. Copper's campaign gave the conventional lab's GP no rows
  in two years.
* **The NUTS law holds.** The 81 chains, at 4-77 rows, took a median 1.05-1.07 times the CPU time the law charges
  (1.02-1.04 in total). The acquisition laws, fitted at 600-2,000 rows, are off at these few rows: SAAS's
  acquisitions took about 0.2 s each against the law's 0.01-0.02 s, and the default GP's about 0.1 s against 0.5 s.
  Over a year either way that is under two minutes.
* **One thing to watch:** the conventional lab's SAASBO made 77 aluminum results in two years. PR 552's run made 115
  on round 6c's engine. The cost model says about 196, from the conventional lab's stand-in rates (round 6c's
  pilot's fast arm, until a five-year GP-BO run is kept). Rounds 6d and 6e changed the conventional lab's stock and
  consumables since, and SAASBO may choose differently from that arm; I haven't traced it. Fewer rows means the cost
  model overstates this arm's charges rather than understating them.
* **The other arms' charges.** The automated lab's GP-BO, over a year: aluminum's GP reached 183 rows (the cost
  model's source run, round 6c's GP-BO, had about 170 by day 365), and its 44 MAP fits, 118 rebuilds and 429
  acquisitions were charged 0.066 hours, none held. The conventional lab's BOFN, over two years: its largest
  aluminum node reached 288 rows (the cost model has 270), and its 352 suggestions were charged 0.44 hours, nearly
  all of it decisions, the longest 10 s. The cost model charges that arm 0.8 hours by two years, so it overstates
  the conventional networks, as 17.6 expected.

The pilot doesn't cover a five-year run or the automated lab's networks. 17.6's charges for those come from the
laws, checked here only at small n.

### 17.9 The reference, the checks, the tests and the plans

Everything here ran on this job's EPYC 9V74 under round 6's pin. Round 6f's final twin tree is `619127a`. It differs
from `71bb2c7`, on which the reference was written, only in one test (below), so the engine is the same.

* **Round 6c's GP reference, re-written** ([`checks/gpcheck_r6c.json`](../out/twin6/checks/gpcheck_r6c.json),
  `python -m twin.gpcheck6 write-r6c`, commit `8e905f2`, 621 s). Its three short runs have every round 6c switch on,
  so from round 6f they keep every GP row and wait for their suggestions. Its kernel probe equals tier 1's.

  | Short run | Days | Results (round 6e's reference) | Bookings | GP fits |
  |---|---|---|---|---|
  | The conventional lab's BOFN | 290 | 155 (141) | 1,986 (1,876) | 31 (31) |
  | The conventional lab's pKGFN | 290 | 144 (141) | 1,938 (1,968) | 31 (31) |
  | The automated lab's BOFN | 270 | 512 (462) | 6,162 (4,806) | 60 (55) |

  Each run changes because each suggestion now takes simulated time, and the automated BOFN also because its nodes
  pass the old cap within the run.
* **Both GP checks match**, on `71bb2c7` (commit `8e905f2`) and again on the final tree `619127a` (commit `8ceda91`):
  * `python -m twin.gpcheck6` ([`gpcheck_check_8ceda91.json`](../out/twin6/checks/gpcheck_check_8ceda91.json),
    1,261 s; 1,285 s on `71bb2c7`): the kernel probe, the short runs against all three references (round 6's, the
    Dec 4 switches' and round 6c's), and the day-300 network states. No problems; no versions differ.
  * `python -m twin.gpcheck6 resume` ([`gpcheck_resume_8ceda91.json`](../out/twin6/checks/gpcheck_resume_8ceda91.json),
    1,341 s; 1,316 s on `71bb2c7`): all 11 runs, stopped at a checkpoint (days 100-145, or day 301 for the day-300
    states), saved, loaded in a new process and carried on, give their uninterrupted runs' rows, logs and GP states.
    Their checkpoints were 0.7-1.9 MB, and 10.8-13.2 MB from day 300.

  Neither check runs a SAAS GP: JAX is outside them (17.10, 17.12).
* **A suggestion held past the hour** ([`checks/r6f/hold.py`](../out/twin6/checks/r6f/hold.py), [`hold.json`](../out/twin6/checks/r6f/hold.json)).
  No test or pilot reaches it: the grid's runs get there only late, with GPs of thousands of rows.
  So the check runs the GP check's short run of the conventional lab's BOFN (290 days) with `think6.charge` patched
  to charge 20,000 times the law, three times in fresh interpreters. 83 of its 111 charged suggestions were held,
  the longest 32.9 hours, and no campaign was asked again before its held suggestion was ready. Stopped on day 155
  with aluminum's 9 actions pending, saved and carried on in a new process, the run gave the uninterrupted run's
  row, event log and GP state. At 3,000 times, 94 suggestions were held (up to 4.8 hours), but none was still
  pending at a midnight, where a checkpoint is taken.
* **The tests.** Round 6's suites and round 6f's, in two processes: `test_round6`, `test_round6b`, `test_like6` and
  `test_market6` (48 tests), and `test_round6c`, `test_saas6` and `test_think6` (39). On `71bb2c7` 86 passed and one
  failed: PR 552's `test_policies` still asked for SAASBO's posterior in numpy as the bare `TinySAAS` class, and
  round 6f's SAASBO uses `TinySAAS` before its switch and `TinyGP` after (17.4). The test now checks both (commit
  `adf3b41`), the only change from `71bb2c7` to the final tree `619127a`. On `619127a` all 87 pass: the 39 in 482 s,
  the 48 in 944 s. `test_think6` (8 tests) covers the laws, the ledger and its charges, the cap that
  froze a GP and `uncap`, SAASBO's switch and its record, the grid's new experiments and where each runs, the cost
  model, and that each NUTS fit clears JAX's caches. No test reaches a suggestion held past the hour; `hold.py`
  checks it (above).
* **The plans** (`slices/cut_r6c.sh`): all 17 cut on `71bb2c7` (commit `29ae139`), and again on the final tree
  `619127a` (commit `8ceda91`), where each differs only in its tree and commit, and a third time on `619127a` with each
  ORC plan cut for its `HOURS` (17.10; committed in `c60c4c9`, the plans record commit `54b34a1`).
  [`checks/r6f/plans_check.py`](../out/twin6/checks/r6f/plans_check.py) checks that each plan is one side of its
  experiments' split and that every one of their runs is in exactly one plan: 1,324 runs, each plan's tree the branch head's
  ([`plans_check.json`](../out/twin6/checks/r6f/plans_check.json)). `bench6.job_waves` had refused a plan past 100
  waves as a run that never ends; the decade networks need 309-394 tasks a job, so it now allows 20,000.
  [`checks/r6f/budget.md`](../out/twin6/checks/r6f/budget.md) tabulates the plans (17.10).

### 17.10 Where each plan runs, and what ORC needs

Sterling asked for any arm too slow for 6-hour waves to go to BYU's supercomputer. Uncapped, that is every GP arm of
the automated lab. So `bench6.heavy` splits each experiment:

* **To ORC**, every GP arm of the automated lab (GP-BO, SAASBO, BOFN, pKGFN) and every SAAS arm in either lab.
* **To Actions**, the heuristic, the funnel, and the conventional lab's GP-BO, BOFN and pKGFN.

The SAAS arms go to ORC even where they are small (the conventional lab's SAASBO is about 11 CPU-hours a run),
because their draws come from JAX. An ORC plan stays on one CPU family; an Actions run carried across waves may not
(17.12). `cut_r6c.sh` cuts each experiment's two sides as `<plan>.json` (`--where light`) and `<plan>_orc.json`
(`--where heavy`, `--hours` the plan's `HOURS`: 19-22, or 23 for the two decade network plans), 17 plans in all. The slices README
([`slices/README.md`](../out/twin6/slices/README.md#round-6f-every-gp-on-all-its-rows-and-where-each-plan-runs-sterling-2026-12-09))
has the write-up for ORC, in the form of the decade plans' (15.4), and the steps.

| Plan | Runs | CPU-hours (9V45) | Jobs | Hours a wave or task | Waves or tasks (9V45 / 7763) | Where | `MEM` a task |
|---|---|---|---|---|---|---|---|
| [`tier1b.json`](../out/twin6/slices/tier1b.json) | 64 | 76 | 16 | 5.2 | 1 / 1 | Actions | - |
| [`tier2.json`](../out/twin6/slices/tier2.json) | 352 | 89 | 20 | 5.2 | 1 / 1 | Actions | - |
| [`tier3.json`](../out/twin6/slices/tier3.json) | 32 | 12 | 8 | 5.2 | 1 / 1 | Actions | - |
| [`tier4.json`](../out/twin6/slices/tier4.json) | 160 | 66 | 20 | 5.2 | 1 / 1 | Actions | - |
| [`tier5.json`](../out/twin6/slices/tier5.json) | 64 | 93 | 16 | 5.2 | 1 / 1 | Actions | - |
| [`decade.json`](../out/twin6/slices/decade.json) | 48 | 179 | 8 | 5.2 | 2 / 3 | Actions | - |
| [`saas.json`](../out/twin6/slices/saas.json) | 16 | 20 | 4 | 5.2 | 1 / 1 | Actions | - |
| [`tier1b_orc.json`](../out/twin6/slices/tier1b_orc.json) | 32 | 27,689 | 8 | 19 | 53 / 112 | ORC | 192G |
| [`tier2_orc.json`](../out/twin6/slices/tier2_orc.json) | 224 | 11,784 | 20 | 22 | 8 / 16 | ORC | 48G |
| [`tier3_orc.json`](../out/twin6/slices/tier3_orc.json) | 64 | 3,480 | 16 | 22 | 4 / 7 | ORC | 48G |
| [`tier4_orc.json`](../out/twin6/slices/tier4_orc.json) | 128 | 6,960 | 16 | 22 | 5 / 11 | ORC | 48G |
| [`tier5_orc.json`](../out/twin6/slices/tier5_orc.json) | 32 | 1,772 | 8 | 22 | 4 / 7 | ORC | 48G |
| [`saas_orc.json`](../out/twin6/slices/saas_orc.json) | 48 | 3,569 | 6 | 22 | 8 / 17 | ORC | 16G |
| [`saas_max.json`](../out/twin6/slices/saas_max.json) | 24 | 5,532 | 4 | 21 | 18 / 36 | ORC | 16G |
| [`saas_bofn.json`](../out/twin6/slices/saas_bofn.json) | 12 | 1,244 | 3 | 22 | 5 / 10 | ORC | 16G |
| [`decade_pkgfn3.json`](../out/twin6/slices/decade_pkgfn3.json) | 12 | 108,590 | 3 | 23 | 394 / 827 | ORC, not runnable as cut | - |
| [`decade_bofn3.json`](../out/twin6/slices/decade_bofn3.json) | 12 | 85,253 | 3 | 23 | 309 / 649 | ORC, not runnable as cut | - |

* **Actions: 7 plans, 736 runs, 536 CPU-hours.** Each tier is now one wave; the decade's cheap arms take 2-3.
* **ORC: 8 plans, 564 runs, about 62,000 CPU-hours**, 81 tasks a wave if all were submitted at once.
  `tier1b_orc.json` is the longest: 53 tasks of 19 hours a job at the 9V45's speed, 112 at the 7763's.
* **The two network decade plans** are cut as asked, but can't run as they stand (17.12).

**What an ORC task must hold, late in an uncapped run.** A task runs its job's four runs at once until `HOURS`, then
lets each finish its simulated day and save. Uncapped, both of those grow with the GPs:

* **The last day.** Late in a five-year run, a day of the automated lab's networks is 1.1 hours of GP work (BOFN) or
  1.5 (pKGFN) on the reference machine (the cost model's last week), so 2.3-3.2 hours on Zen 3. At two years it is
  0.15-0.24 hours. SAASBO's chains are up to 0.5 hours each (1 hour at `saas_max`'s 1 h), about one a day.
* **The save.** [`checks/r6f/ckpt_size.py`](../out/twin6/checks/r6f/ckpt_size.py) grows every node of both campaigns of
  round 6's day-300 network state to 600, 1,000 and 1,500 rows, then pickles and compresses it as `ckpt6.save` does
  ([`ckpt_size.json`](../out/twin6/checks/r6f/ckpt_size.json)). A checkpoint holds about 33 bytes for each output's
  rows squared, 19 after xz. At 1,500 rows that is 1.4 GB, 0.8 GB on disk, and xz takes 221 s on the 9V74. A
  five-year automated network run's is about 11 GB (6 GB on disk), and xz takes about 30 minutes on the 9V74 and an
  hour on Zen 3. A two-year run's is about 1 GB.
* **Memory.** The live run holds about 39 bytes per output-row squared plus 0.6 GB. Its decisions peak at about 78
  (17.2). Its save peaks at about 105, because `ckpt6.save` builds the whole pickle in memory and copies it once. That
  is about 6 GB a run at two years and 36 GB at five, and the four runs of a task save together.

So each ORC plan is cut for the `HOURS` its submit line sets, below `TIME=24:00:00` by the GP check, the loads, the
last day and the save:

| Plan | `HOURS` | `MEM` a task | Why |
|---|---|---|---|
| `tier1b_orc.json` | 19 | 192G | five-year networks: a last day of up to 3.2 hours and an hour's save on Zen 3; four saves of about 36 GB |
| `tier2_orc.json` ... `tier5_orc.json` | 22 | 48G | two-year networks: four saves of about 6 GB |
| `saas_orc.json`, `saas_bofn.json` | 22 | 16G | chains of up to 0.5 hours; one GP a campaign, under 1 GB a run |
| `saas_max.json` | 21 | 16G | chains of up to an hour at its 1 h threshold |

orc.sh's own default (`TIME` less an hour) would end `tier1b_orc.json`'s late tasks mid-save, losing the task each
time. `tier1b_orc.json`'s 32 checkpoints come to about 200 GB on disk by its last task. Whether m12's nodes have 192 GB
free for a task is for `sinfo -p m12 -o '%P %m'` to say; nothing here measured ORC.

**The environment:** `out/twin6/requirements.txt` now pins JAX 0.9.2, jaxlib 0.9.2 and NumPyro 0.22.0 (and their
three small dependencies). Neither the workflow nor `orc.sh setup twin` would have installed them before, and
SAASBO's runs would have failed at their first chain. Both install the file, so re-run `setup twin` on ORC.

### 17.11 To run

**On Actions**, from the workflow on `main`, with the branch's final tree (`619127a`, the plans' `twin_tree`). The
workflow's concurrency group is the branch and `jobs`. A pending run with the same group is cancelled when a third
arrives, so give plans that run side by side different `jobs` lists, and keep them to the 20 jobs a wave can run.
Tier 1b and the SAAS comparison's GP-BO first (16 + 4 jobs, one wave each):

```bash
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/tier1b.json -f jobs=1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/saas.json -f jobs=1,2,3,4
```

then, as those finish:

```bash
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/decade.json -f jobs=1,2,3,4,5,6,7,8
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/tier3.json -f jobs=8,7,6,5,4,3,2,1
```

and the remaining tiers one at a time (`-f plan=out/twin6/slices/tier2.json -f jobs=1,...,20`, `tier4.json` with
`jobs=1,...,20`, `tier5.json` with `jobs=1,...,16`). Each next wave of a plan is the same command with
`-f resume_run_id=<the previous wave's run id>`, until `out/twin6/slices/<plan>/status.md` lists nothing. Then
`python -m twin.bench6 fold`.

**On ORC**, from an ORC session (Sterling's; the slices README has the details):

```bash
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
bash $ORC setup twin
CONSTRAINT=zen3 MEM=192G HOURS=19 bash $ORC submit twin out/twin6/slices/tier1b_orc.json
for t in 2 3 4 5; do CONSTRAINT=zen3 MEM=48G HOURS=22 bash $ORC submit twin out/twin6/slices/tier${t}_orc.json; done
CONSTRAINT=zen3 HOURS=22 bash $ORC submit twin out/twin6/slices/saas_orc.json
CONSTRAINT=zen3 HOURS=21 bash $ORC submit twin out/twin6/slices/saas_max.json
CONSTRAINT=zen3 HOURS=22 bash $ORC submit twin out/twin6/slices/saas_bofn.json
```

then one cron line a plan with the same settings (e.g. `17 */3 * * * bash -lc 'CONSTRAINT=zen3 MEM=192G HOURS=19 bash
~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/tier1b_orc.json' >> ~/vcl_hpc/logs/cron.log 2>&1`), and
`fetch` as each finishes. Every submit and cron line sets its plan's `HOURS` (17.10): orc.sh's default, `TIME` less
an hour, would end the late five-year network tasks mid-save. Not `decade_pkgfn3.json` or `decade_bofn3.json` until
Sterling decides (17.12). Submit every ORC plan before anything in `twin/` changes: `submit`'s first call refuses
unless the branch head's `twin/` is the plan's tree.

### 17.12 Left for later, and what Sterling decides

**Decisions for Sterling.**

1. **The automated lab's networks, uncapped.** As cut they are most of the bill:
   * `tier1b_orc.json`: 27,700 CPU-hours, 53 tasks of 19 hours a job at the 9V45's speed (about 6 weeks back to back)
     and 112 at the 7763's;
   * tiers 2-5's automated BOFN and pKGFN: 24,000 more, two-year runs of 39-68 CPU-hours each;
   * memory: about 25 GB a five-year run, 36 GB while it saves, and a 6 GB checkpoint that takes an hour to save on
     Zen 3 (17.10).

   In the simulated lab, a five-year network run waits 700-1,000 hours for its suggestions. That is the cost Sterling
   asked the slow models to pay, and the rows will show it. Four ways to bring the CPU down, none built:
   * **(a) Run as cut** on ORC. About 62,000 CPU-hours in all, and weeks of tasks.
   * **(b) A suggestion-time switch for every GP, like SAASBO's.** Past a threshold, a node fits on a fixed number of
     rows: the newest half and a random half of the rest, drawn afresh at each refit. Unlike the old cap, it keeps
     learning from each new result, at a bounded cost (about round 6e's capped estimate, 20-25 hours a five-year
     network run). It is a switch of the same kind as `uncap`, and its threshold needs the same argument as SAASBO's.
   * **(c) Sparse GPs for the large nodes** (inducing points, as gpytorch's SGPR, at 500-1,000 of them). Every row is
     used, at about n m² instead of n³, but it changes the networks' model and needs its own validation against the
     exact GP.
   * **(d) A shorter horizon for the automated lab's networks** than the grid's five years, which the comparison of
     the labs at five years would lose.
2. **The two network decade plans** are not runnable as cut: about 85,000 and 109,000 CPU-hours, 309-394 tasks of 23
   hours a job, and about 100 GB a run by year ten. They need (b) or (c), or to be dropped, before anything is
   submitted.
3. **SAASBO's threshold**, 0.5 hours a suggestion (17.4), with `saas_max` at 0.25 and 1 hour. The proposal ties it to
   the atomizer's run, the lab's bottleneck. A threshold as a fraction of each lab's own cycle would let the
   conventional lab keep its SAAS GP longer, but it would no longer be one policy in both labs.
4. **BOFN-SAAS in the automated lab**: not cut (17.5). `saas_bofn` has the conventional lab only.

**Left for later.**

* **Dispatching and submitting** (17.11): nothing was.
* **JAX across CPUs.** The GP check covers torch's GPs, not JAX's NUTS, so every SAAS arm runs on ORC with one
  `CONSTRAINT`. Whether a SAASBO row is the same on a 7763, a 9V45 and a 9V74 isn't known. XLA compiles for the
  host's instruction set, so it may not be. A SAAS run in the GP check, or an XLA flag that caps the instruction set
  like round 6's pin, would settle it.
* **The laws below 600 rows** are extrapolations. The network law is the automated lab's day-300 decision, so the
  conventional lab's charges are likely overstated, by hours over five years (17.6). A pilot of the conventional
  networks with `think` on and off would show how much.
* **Checkpoints of uncapped runs** are measured to 1,500 rows a node (17.10) and extrapolated past that. `ckpt6.save`
  builds the whole pickle in memory before compressing it, so a save's peak is about 105 bytes per output-row squared
  against the live run's 39. A save that streams the pickle into xz would bring the peak down near the live run's,
  and `tier1b_orc.json`'s `MEM` from 192G to about 128G. It is an engine change (`twin/`), so it isn't made here.
  The first ORC tasks will say how big the checkpoints really get (`ls -l` in a job's `out/twin6/checkpoints/`).
* **A held suggestion** (past the hour) is checked by `checks/r6f/hold.py` (17.9), not by a test; a test would change
  the tree.
* **The consumables' rates** for GP-BO, SAASBO and BOFN-SAAS are the fallback, until their runs exist (16.7, 16.8).
* **`like6` and `tables6` for round 6c's rows** will need the `r6f` columns: each run's hours charged, held calls and
  SAAS switches.
* The rest of 16.8 stands.

Nothing in `twin/` may change before a plan's last wave, or its last ORC task, or that plan has to be re-cut (14.11).

## 18. Round 6g: why aluminum ties, and the comparison to lead with (PR 427, 2026-12-18)

Sterling watched the Dec 18 video (issue 577, the final cut from `video-dec18-v2`). For aluminum the automated lab
and the conventional lab came out about the same: the medians cross the hardest aluminum target on days 242 and 253,
and cost per alloy is $7,490 against $7,680. He asked why, for a fix to whatever the twin gets wrong, and for the
right comparison. The steps he set, in order: diagnose from the existing rows; fix what's wrong without tuning toward
a result; audit the heuristic and model the conventional lab on published practice, with the time a researcher takes
to decide; show the 2 × 2 of lab by planner, both campaigns, 16 seeds, five years; commit plans for the rows that
don't exist; recommend the comparison and the numbers the video's cards should show.

This job did the diagnosis, two fixes to the network policies, the conventional planner, pilots and the plans. **Nothing
was dispatched.** Everything is simulated.

**Read this first.**

* **The video has no AI in it.** Its curves are tier 1b's `arms` with both labs on `fast` (the heuristic for aluminum,
  the funnel for copper). Tier 1b never had the automated lab's BOFN or pKGFN: that is `tier1b_orc.json`, which was
  cut and never submitted. So the video compares two labs running the same rule-based picker.
* **Before about day 180 the two labs are the same lab** (18.1). Both make aluminum powder on BYU's shared ultrasonic
  atomizer, which aluminum and copper together keep 90-95 % busy, and both print at Utah's MIDI at about 6 builds a
  month. The automated lab's `parallel` plan already uses every outside route the conventional lab uses, as much; there
  is no queue cap or booking that never fires to fix. Its own printer is online at a median day 180.
* **Aluminum's T3 sits one step from a published alloy, and the heuristic stops just above it** (18.1). T3 is 0.747.
  The reference alloy Al-3.6Mn-0.5Cr-0.9Zr prints porous or cracked at the standard settings (utility 0, yield 374
  MPa); with 1 wt % less Mn it scores 0.77. Three seeds of 16 reach T3 with their first or second new alloy, in both
  labs. The heuristic then stalls at about 0.78 in either lab, so five times the throughput buys nothing: both labs
  reach T3 near day 250 (medians 248 and 251 days) though the automated lab tests 606 alloys by year two against 123.
  It spends $620k of its campaign's own money to get there against $180k ($3.3M against $0.24M with its share of the
  lab's capital, facility and labor).
* **The network policies need far fewer alloys, and two mis-settings kept most of theirs from being printed** (18.2,
  18.3). To T3, BOFN tested a median 8 new alloys and pKGFN 12.5 (the heuristic 31-39, GP-BO 82 where it got there at
  all). But in the conventional lab they printed 20-22 % of the aluminum designs they made powder of (the heuristic
  94 %), for two reasons:
  * a candidate a network chose from the HPC stream could be dropped from memory while its powder waited for the
    atomizer, and came back with no simulation, so it was never printed (fixed: switch `keepsim`);
  * the network set the atomizer for each new composition from a GP that can't predict yield, so most of its lots
    were too small to print: in a diagnostic run, 64 of 80 lots were under the 30 g a print needs. At the standard
    settings about 21 % of a charge falls in the powder cut and 97 % of lots reach 30 g (fixed: switch `atomstd`, the
    standard settings unless the GP is confident of better ones).

  With both fixes the conventional lab's pKGFN (two-year pilots, 6 seeds) reached aluminum's T3 in all 6 (median day
  258) and came within 5 % of the oracle's best in 5 of 6; BOFN (3 seeds) reached T3 in all 3 (median day 263) and
  within 5 % in 2. In the same lab the heuristic reaches T3 in a median 251 days and within 5 % in 2 of 16 seeds in five
  years, and the expert reached T3 in 2 of 6 in two years (18.5).
* **Past the heuristic's ceiling only the networks go on** (18.3). Within 5 % of the oracle's best (0.813, round 6c's
  decade measure): BOFN 10 of 16 seeds in five years and pKGFN 7, even before the fixes; the heuristic 2-3 in either
  lab.
* **The heuristic doesn't read the truth on aluminum, but it isn't a conventional lab either** (18.4). It starts a new
  composition the moment a slot opens, with no one deciding, which in the automated lab is a median 8 new compositions a
  week and up to 27. Copper's funnel ranks by the truth's own coefficients, so it is no baseline at all. The new
  conventional planner, `expert`, picks from the known systems, varies one factor at a time, screens with open CALPHAD,
  chooses at most 4 at the weekly meeting and spends 4 researcher-hours on each.
* **The comparison to lead with** (18.7) is the automated lab with an AI planner against the conventional lab with the
  expert planner, on days and money to aluminum's and copper's hardest targets, with the full 2 × 2 behind it so the
  shares of automation and AI are separate. Until the 2 × 2's rows exist, the automated lab's only AI rows are tier 1's
  (an older engine, GPs capped, two years). There, with pKGFN or BOFN, it reached aluminum's T3 in 16 of 16 seeds
  (median days 257 and 245) and came within 5 % of the oracle's best in 11 of 16. The conventional lab with the same
  planners did so in 10-11 and 2 of 16. The pilots hint that on aluminum most of the gain is the AI's (the conventional
  lab's pKGFN with both fixes reached T3 in 6 of 6 seeds, median day 258; its expert in 2 of 6 in two years) and on
  copper most is automation's (the expert reached copper's T3 in 5 of 6 seeds in the automated lab and 0 of 6 in the
  conventional one).
* **The plans** (18.6). Four plans, 352 runs, cut on twin tree `b44b98b`; none was dispatched:
  * `r6g_arms`: the expert in both labs and the conventional lab's networks, 64 runs, one 2.3 h wave on Actions;
  * `r6g_arms_orc`: the automated lab's networks uncapped, 32 runs, 27,689 CPU-hours, about six weeks on ORC;
  * `r6g_arms_cap`: the same with capped GPs, the fallback, 32 runs, about 52 h on Actions;
  * `r6g_sens`: the sensitivities, 224 runs, one wave on Actions.

### 18.1 What the video compared, and what limits aluminum

**The video's arms.** `video-dec18-v2/twin_v2.py` reads tier 1b's `arms` slices: the automated lab on `parallel`
and the conventional lab on `external`, both `fast`, generous stock, 16 seeds, read at day 1096. The median of the 16
seeds' days to aluminum's T3 is 248 (automated) and 251 (conventional); the video's 242 and 253 are where the median
best-so-far curves cross T3, a different statistic of the same rows. The per-alloy cost divides the whole lab's money
by both campaigns' new alloys.

**Where the automated lab's aluminum work goes before its floor is up** (tier 1b, `fast`, each 30-day window from
day 60 to day 180, the median over the 16 seeds; the range is over the four windows):

| Per 30 days | Automated (`parallel`) | Conventional (`external`) |
|---|---|---|
| Atomizer runs (BYU's shared ultrasonic unit) | 19.5-21 | 19-20.5 |
| Prints at Utah's MIDI | 6-8 | 6-8 |
| Prints at 3D Powder Tech | 3 | 2-3.5 |
| Tensile tests | 7-9 | 6.5-8.5 |
| Its own printer and tensile frame | from day 150-180 | none |

From day 180 the automated lab moves its prints in house (18 of its own prints in days 180-210, then 53, then about
66 a month) and its own atomizers take over (100 runs in days 210-240, about 125 a month after).

* **The binding step is powder.** BYU's shared atomizer (attended, 1 h a run, three starts a day, six days a week,
  aluminum Monday-Thursday and copper Friday-Saturday) is 90-95 % busy in both labs over the build-out quarter (of
  261 attended hours in each 87-day stretch). The only outside powder route is Valimet's gas atomization: 50 kg or
  more, about $8k, monthly, three weeks' turnaround, which suits one chosen alloy, not screening.
* **The partners are used, not saturated.** Utah's MIDI is booked at about 6.3 builds a month of its standing 8.7
  (72 %). Neither lab waits for a slot that never comes. Any outside capacity the automated lab could buy, the
  conventional lab could buy too, so outside routes alone can't separate them.
* **The facility.** Room ready at a median day 81 (61-100 over seeds), the automated lab's own MIDI online at a median
  day 180 (152-216), the cell integrated at 201 (161-248), everything at 247.

**What limits aluminum, in numbers** (tier 1b, five years):

| | Automated `fast` | Conventional `fast` |
|---|---|---|
| Days to T1 / T2 / T3 (median) | 73 / 90 / 248 | 82 / 89 / 251 |
| T3 reached in five years | 15 of 16 | 14 of 16 |
| New aluminum alloys tested by years 2 / 3 / 5 | 606 / 964 / 1,705 | 123 / 190 / 321 |
| Best new alloy by years 2 / 3 / 5 (median) | 0.778 / 0.779 / 0.789 | 0.776 / 0.776 / 0.777 |
| Money to T3: campaign's own / with its share of the lab | $620k / $3.31M | $180k / $0.24M |

* **Not the oracle's ceiling.** The best aluminum alloy in the truth scores 0.855; T3 is 0.747.
* **The target sits near what is known on day 1.** T1 is AlSi10Mg's own utility, which the heuristic tests as a
  reference. T3 is one step from Al-Mn-Cr-Zr: seed 12's first new alloy, in both labs, is Al-2.6Mn-0.5Cr-0.9Zr (0.77);
  seeds 13 and 15 reach T3 with their first or second. The 16 seeds' days to T3 run from 45 to never in both labs, so
  the median is mostly how soon a seed stumbles on that neighborhood.
* **The heuristic stalls.** By year two it is at 0.776-0.778 in both labs and gains about 0.01 in three more years.
  It reached within 5 % of the oracle's best (0.813) in 2-3 seeds of 16 in five years in either lab.
* **So throughput isn't what binds.** The automated lab's five times as many alloys buy nothing on this target: the
  extra alloys are more mutations around the same plateau. Among the decision-window sensitivities (18.4), removing
  every meeting or halving their frequency moves the conventional heuristic's T3 median from 251 days to 228 or 304,
  inside its interquartile range.

**Copper is different.** There the conventional lab is held by its partners' DED sessions (Utah's MX-Lab one in 30
days, Mines' X2 one in 52): 7 new copper alloys by year two with the funnel against the automated lab's 329, and T3 in
8 of 16 seeds in five years against 16 of 16 at a median day 349. The video's copper claim stands.

### 18.2 The network policies' bug, fixed (switch `keepsim`)

Round 5's HPC stream keeps 8,192 candidates visible and makes 4,096 new ones a day at 64×. A candidate that leaves
the visible pool stays in limbo for a day (`GRACE_H`) and is then forgotten. A network policy (BOFN, pKGFN) proposes
powder for a candidate it chose from the stream. In the conventional lab the atomizer is run by people, so that
proposal can wait days to be admitted, and by then the stream may have forgotten the candidate. When it was admitted,
its composition was registered as a new design with a new id that no stream batch holds, so round 6's
`_keep_visible` took it for the policy's own design and kept no simulation. The network's print step needs the
simulation (`Net3._cands_al` skips a lot without one), and the atomize and print nodes leave it out of their data
(`BOFN.datasets`). So the powder was made, paid for and never printed.

Instrumented on seed 0 of the conventional lab's pKGFN, the old and new ids differed for the admitted designs and the
new ids were in no batch. Over two years the conventional lab's BOFN and pKGFN printed 20-22 % of the aluminum
designs they made powder of; the heuristic, which makes its own compositions, 94 %. Seed 0 made its first powder on
day 49 and its first print on day 302.

A second, smaller case: the reference alloys a model-based policy starts from (`Base2.reference_seeds`) are not stream
candidates, so they never had an open-CALPHAD result either, and the networks never printed them.

**The fix** (`twin/round6g.py`, `Twin6g`, switch `keepsim`, on for every round 6g run):

* before a network's action is submitted, a stream candidate it chose under `a['_did']` that has been forgotten is
  restored under that id, if its composition is the one the action carries and isn't a design under another id;
* a design a network policy starts always gets the open-CALPHAD result, as the lab has it for any composition it makes
  (`Campaign.believed_liquidus` sets the melt by it).

The heuristic and the funnel never carry `_did` to submission and aren't network policies, so their runs are round 6c's
event for event (`test_keepsim_leaves_the_heuristic_alone`); their tier 1b rows stand as round 6g rows. Each row
reports the counts under `r6.r6g.keepsim`: about 31-32 restored and admitted a year on aluminum in the conventional
lab.

**One-year pilots** (the conventional lab's pKGFN, 365 days):

| Seed | T1 / T2 / T3 before | Alloys by day 365 | T1 / T2 / T3 with `keepsim` | Alloys by day 365 | Best by day 365 |
|---|---|---|---|---|---|
| 0 | 507 / 507 / 722 | 1 | 249 / 249 / 270 | 16 | 0.775 |
| 2 | 203 / 203 / 429 | 9 | 227 / 249 / 299 | 42 | 0.821 |

The two-year pilots are in 18.5.

**What remained slow.** A network's lots were often smaller than the 30 g a print needs: in a seed 0 diagnostic run 21
of the first 26 aluminum lots were under 30 g and 8 yielded nothing in the cut. The heuristic uses the atomizer's
standard settings for every composition; the network chose its own, which is the second fix (`atomstd`, 18.3).

### 18.3 Why the heuristic beat the networks on aluminum, the atomizer fix (`atomstd`), and the GP fits

Sterling's candidates were priors, costs, the time-aware acquisition and a bug. What the rows and two diagnostic runs
show, in order of size:

1. **Days, not alloys.** To T3 the networks used far fewer alloys (conventional lab, five years):

   | Planner | New alloys tested up to the first one past T3 (median) | T3 reached | Within 5 % of the oracle (0.813) |
   |---|---|---|---|
   | BOFN | 8 | 16 of 16 | 10 of 16 |
   | pKGFN | 12.5 | 16 of 16 | 7 of 16 |
   | heuristic | 31.5 | 14 of 16 | 2 of 16 |
   | GP-BO | 82 | 6 of 16 | 0 of 16 |

   They are slower in days because few of their alloys reach a test: in the conventional lab they tested 27-31
   aluminum alloys by year two against the heuristic's 123, from about as many atomizer runs.
2. **Most of the networks' aluminum powder never reached a print, for two reasons, both mis-set and both fixed.**
   * *The candidate lost its simulation* while its powder waited for the atomizer (18.2, `keepsim`).
   * *The atomizer settings.* With `keepsim` on, the conventional lab's networks still printed only 21-39 % of their
     aluminum lots in the two-year pilots, where the expert, at the standard settings, printed 95 %. A diagnostic run of
     pKGFN (seed 0, `keepsim` on) stopped on day 300 shows why. 64 of its 80 aluminum lots had under the 30 g a print
     needs in the 20-63 um cut (median 9.6 g; 12 had none) and 15 were printed. The runs mostly didn't fail: a median 72
     % of each charge was collected, and a median 2.8 % of it fell in the cut (quartiles 1.5 % and 9 %). 77 of the 80
     lots were made at settings of the network's choosing (medians 231 K superheat, 351 mbar pour pressure, amplitude
     0.57; the standard settings are 150 K, 200 mbar and 0.8), and all 15 printed lots among them. The network chose
     each new composition's settings as the best of 64 trials (its own and 63 random) by the atomize node's mean in-cut
     yield plus half a standard deviation. That node can't predict yield (cross-validated R² -0.20 on 115 lots, below),
     so the pick went to unexplored settings. In the truth's atomizer the standard settings put about 21 % of an
     AlSi10Mg or Al-2Cu-1Mg charge in the cut, and 97 % of two-run lots reach 30 g; at the network's median settings it
     is 3.4 %, and none do. The network also counted powder as usable at 3 % of the charge, a third of what a print
     needs (9.5 % of a two-run lot). On the attended shared atomizer, the conventional lab's binding step, that wasted
     most of its runs. **Fixed** (switch `atomstd`, on for every round 6g run): an aluminum network keeps the standard
     settings unless another trial's pessimistic yield (mean less one standard deviation) beats the standard settings'
     mean, and counts powder as usable at what a print needs (`Net3._powder_need`). It draws the same 63 random trials,
     so only the choice differs. Copper's networks screen with blended powder and are unchanged. With both fixes, the
     two-year pilots built 85-143 times from 211-231 aluminum lots and tested 53-92 new alloys. On the seeds run both
     ways, builds went from 74, 86 and 125 to 143, 125 and 112 for pKGFN (seed 2 already printed well) and from 48 and
     79 to 136 and 85 for BOFN. pKGFN's first target came on a median day 144, against 227 with `keepsim` alone (18.5).
3. **Priors.** The networks' prescreen and cold-start prior use the funnel's aluminum proxy, whose coefficients are
   `truth_al.H_SS` (`policies.Tiered.proxy`: "assumed"). That is a mild leak of the truth, in the networks' favor, so it
   can't explain their losing. Noted for a later round.
4. **Costs and the time-aware acquisition.** The networks value a step by its gain per dollar and per day. Nothing
   in them reads the horizon. No sign that either is mis-set; they choose fewer, better alloys, which is their design.

**The GP fits** ([`checks/r6g/gpfit6g.py`](../out/twin6/checks/r6g/gpfit6g.py),
[`gpfit6g.jsonl`](../out/twin6/checks/r6g/gpfit6g.jsonl)). Each run is the grid's (built by `simulate`, stopped and
saved on day 400, loaded), and for every node of the aluminum network a fresh GP of the same kind is scored on the
node's own rows by 5-fold cross-validation: R² of the held-out means, and the share of held-out rows inside the 95 %
interval of an observation (the fitted noise added; the share inside the latent function's interval, which the policies
use, is in the file too). The node rows are saved beside it (`gpfit6g_<policy>_s<seed>_d<day>_<engine>.npz`) so they can
be rescored without simulating again.

The conventional lab's pKGFN, seed 0, day 400, `keepsim` on, before `atomstd` (115 lots, 31 builds, 21 tested
alloys, the two-year pilot's run exactly):

| Node (output) | Rows | R² | In the 95 % interval |
|---|---|---|---|
| atomize (in-cut yield) | 115 | -0.20 | 84 % |
| print (density) | 279 | 0.37 | 93 % |
| print (cracking) | 279 | -0.04 | 96 % |
| section (two outputs) | 25 | 0.44, 0.06 | 68 %, 80 % |
| PIP (three outputs) | 21 | 0.37, 0.64, -0.05 | 71 %, 81 %, 81 % |
| test (yield strength, elongation) | 21 | 0.92, 0.44 | 76 %, 81 % |

* **The atomize node can't predict yield** and is somewhat overconfident (84 % inside a 95 % interval). It is the
  node that set the atomizer for every new composition, which is why `atomstd` keeps the standard settings unless it
  is confident of better ones.
* **Cracking at the print is mostly noise** (R² near zero), and the GP knows it: 96 % of held-out rows fall inside its
  interval. Density it predicts fairly.
* **The downstream nodes fit fairly to well on 21-25 rows** (the test node's yield strength, R² 0.92) and are a little
  overconfident, as small GPs are.
* **The network ranks what it tested as the lab measured it**: Spearman's rho 0.885 between its utility and the
  measured one over the 21 tested alloys (in sample).

So the networks' models are not what lost aluminum: their choice of alloys is good (they need 8-12.5 to T3), and what
held them back was getting those alloys made and printed.

With both fixes, BOFN's seed 0 at day 400 (the same check, `gpfit6g_bofn3_s0_d400_r6g.npz`) had made 114 lots, 61
builds and 42 tested alloys, twice pKGFN's builds and tests above, with the best measured at 0.868. Its atomize node
is still uninformative (R² -0.27, 82 % inside), which is why `atomstd` doesn't lean on it. Its test node fits better
with twice the rows (yield strength R² 0.95, elongation 0.78; 90 % inside), and its ranking of the 42 tested alloys
agrees with the lab's (Spearman's rho 0.859).

The check's first version imported numpy before `twin`, so round 6's pin was set after numpy had loaded its AVX-512
kernels (`repro.STATE['late']`). Its runs were other runs: the same 115 aluminum lots by day 400 (the atomizer is the
limit) but 15 prints and 8 tests where the grid's seed 0 has 31 and 21. Re-run to day 400 under the pin, seed 0 gives
the two-year pilot's 21 test days exactly. The check now imports `twin` first and records the pin in each line; any
script that runs the twin should do the same.

### 18.4 The heuristic audit, the time to decide, and the conventional planner (`expert`)

**The heuristic doesn't use the truth on aluminum.** It starts from the reference alloys, varies one or two elements
up or down from the best alloy it has measured, at the atomizer's standard settings, and ranks by the utility the lab
measures (`policies.al_obs_utility`: the measured yield strength, elongation, density and cracking, and the
composition's mineral burden from USGS data). Nothing reads `truth_al`'s coefficients or the oracle.

**Copper's funnel does read the truth.** `fast` is the heuristic for aluminum and the funnel (`policies.Tiered`) for
copper, and the funnel ranks its screened candidates by a proxy whose copper coefficients are `truth_cu`'s own (14 MPa
per wt % Al, 2.6 Ni, 6 Mn: `CuTruth.strength`), which no real screen would know (`TieredMis`'s docstring says so). So
the video's copper baseline uses knowledge a lab wouldn't have, and it is no longer a baseline: the expert replaces it
in both campaigns. The networks' aluminum prior uses the funnel's aluminum proxy, whose coefficients equal
`truth_al.H_SS` (18.3), a mild leak in their favor.

**It isn't a conventional lab.** It starts a new composition the moment a slot opens, without anyone choosing it.
New aluminum compositions a week (tier 1b, weeks 13-104, every seed):

| | Median | 90th percentile | Most |
|---|---|---|---|
| Conventional lab, heuristic | 1 | 2 | 4 |
| Conventional lab, BOFN and pKGFN | 2 | 3 | 4 |
| Automated lab, heuristic (weeks 35-104) | 8 | 15 | 27 |

Published groups choose 1-4 compositions a loop: Xue et al. 2016 ran 9 loops of 4 alloys (36 in all); BIRDSHOT
(arXiv 2405.08900) about 16 every 6 weeks, about 2.7 a week; Paramore et al. 2024 batches of 24 by high-throughput
synthesis; Rao et al. 2022 17 alloys. High-throughput DED (HT-READ, Nelaturu et al. 2023) makes over 100 compositions a
week, but those are chosen as a library, not one by one. So the conventional lab's rate is in the published range;
the automated lab's heuristic rate is what a robot cell can absorb, not what people choose.

**The time to decide.** Round 5's `DECISIONS` holds each test result until the weekly Friday meeting, and the
conventional lab's other results (powder, prints) until a working-day review; the heuristic counts as a person in either
lab (`round5.HUMAN_POLICIES`), the networks in the conventional lab only. Once a result is released, the planner acts on
it at once: no time is charged for deciding, and nothing limits how many new compositions it starts, at the meeting or
between meetings as slots open. Published effort: reading a paper takes about 31 minutes (Tenopir and King 2008), a
Scheil run about 10-25 s (Gao et al. 2023), and custom powder costs up to three times as much and takes months (Kantzos
et al., NASA 2023). No published figure gives a group's hours per new composition; the expert's 4 working hours is a
stand-in, half a day for the literature, the CALPHAD runs and the charge and build plan, and `xdecide` sets it in a run.

**The decision windows for aluminum's T3** (730-day sensitivities, 16 seeds; median day, interquartile range, seeds
reaching it by day 730):

| | `dec_none` | nominal | `dec_slow` |
|---|---|---|---|
| Conventional, heuristic | 228 (186-297) 14/16 | 251 (190-never) 11/16 | 304 (179-647) 12/16 |
| Conventional, pKGFN | 378 (297-613) 15/16 | 345 (246-589) 14/16 | 350 (269-577) 14/16 |
| Conventional, BOFN | 445 (387-571) 14/16 | 314 (264-366) 15/16 | 487 (290-645) 15/16 |
| Automated, heuristic | 196 (157-221) 15/16 | 248 (106-491) 13/16 | 168 (106-240) 14/16 |

The nominal rows are the five-year runs read at day 730, which is exact for round 6c (prefix-identical). The windows
move the medians by less than the seeds do, and not always the same way. These networks are before both fixes.

**The conventional planner, `expert`** ([`twin/opt/expert6.py`](../twin/opt/expert6.py); `HUMAN6G`, so its campaigns
are always in human mode). Its rules follow what alloy-development groups publish:

* **Known systems first.** The campaign's reference alloys, each the base of a family (Martin et al. 2017 started from
  7075 and 6061 and added Zr nucleants; Bahl et al. 2021 from Al-Cu-Ce with prior knowledge).
* **One factor at a time around the best alloy so far, then a small factorial.** Each element of the base up and down
  a step of one fifth of its range, then the additions the known systems use, then the rest; the best tested alloy
  becomes the new base. When a base's moves run out the step halves, down to a twentieth; then the next known system;
  then two factors at once. One-factor-at-a-time is the common practice (Czitrom 1999); small designed experiments are
  the next step (Fang et al. 2017, Taguchi; Bahl et al. 2021's 49-set print DOE).
* **A CALPHAD screen while deciding** (Thapliyal et al. 2020 fixed a composition by CALPHAD): every candidate is run on
  the open databases and dropped if it fails the funnel's hot-cracking and mineral gates. Nothing reads the truth.
* **Batches at the meeting.** At most 4 new compositions a meeting, never more than 4 chosen and not yet started,
  each released after 4 working hours of a researcher's time (Monday-Friday, 9:00-17:00) after the meeting.
* The routine steps (prints, tests) are the heuristic's, at the lab's review windows. Process settings stay the
  standard ones for every composition, as the heuristic's do.
* Its first meeting chooses the three reference alloys themselves. They count as references, not new alloys
  (bench6's 0.06 wt % match, checked on the pilots' rows), so a target is reached only by a new composition, as for
  every other planner. The CALPHAD screen passes the Al-Mn-Cr-Zr family's one-factor moves (Kou's index and the
  liquidus of 3.6, 3.1, 2.6 and 1.6 wt % Mn, and of 0.3 Cr and 0.7 Zr, checked on the open databases), so the screen
  is not what keeps it from T3.

What it doesn't do: it bases its search on the best alloy measured, so a strong alloy that prints porous or cracked at
the standard settings (Al-Mn-Cr-Zr, utility 0) waits for the family switch, where a person might have tried leaner
variants at once. That is a judgment the twin can't settle; the heuristic, which mutates every reference alloy, is the
bound on the other side.

**BO software in a conventional lab.** Plausible but a minority practice (Kotthoff et al. 2021; Honegumi; Shields et
al. 2021 and Kanarik et al. 2023 compare people with BO). The conventional lab with BOFN and pKGFN is that arm: the
2 × 2 has it.

### 18.5 The 2 × 2, and the pilots

**The 2 × 2** is lab by planner, both campaigns, 16 seeds, five years, read at two, three and five (`g_arms`):

| | AI planner (pKGFN; BOFN second) | Conventional planner (`expert`) |
|---|---|---|
| **Automated lab** (`parallel`) | `r6g_arms_orc` (uncapped, BYU's supercomputer) or `r6g_arms_cap` (capped, Actions) | `r6g_arms` |
| **Conventional lab** (`external`) | `r6g_arms` | `r6g_arms` |

Automation's share is a column's difference; the AI's share is a row's. The heuristic and funnel arms are tier 1b's own
rows (round 6g's switches leave them event for event as they were). The `decade_pkgfn3` and `decade_bofn3` rows can't
stand in for the conventional lab's networks: they are the networks before both fixes, so they are this round's
"before" rows, as tier 1b's are. None of the 2 × 2's rows exist yet: this job made pilots and plans.

**The only 2 × 2 that exists is tier 1's** (`arms_pre`: the older engine, before the Dec 4 notes and round 6c, GPs
capped, two years, stocked; it had the networks' bug too). Aluminum's T3, median day and seeds reaching it by day 730:

| | BOFN | pKGFN | heuristic |
|---|---|---|---|
| Automated lab | 245 (16 of 16) | 257 (16 of 16) | never (2 of 16) |
| Conventional lab | 458 (11 of 16) | 569 (10 of 16) | never (1 of 16) |

There the automated lab with a network got to T3 about twice as fast as the conventional lab with the same network,
with a best alloy of 0.82 by year two against 0.77-0.78. Its heuristic was held back by a cold-melt trap that round
6e's `cold` removed (16.3), so its heuristic column doesn't carry over.

**The pilots** (two years on this job's runner, under the pin; rows in
[`checks/r6g/pilot_rows`](../out/twin6/checks/r6g/pilot_rows), the arms in
[`table6g.md`](../out/twin6/checks/r6g/table6g.md) and each seed in
[`perseed6g.md`](../out/twin6/checks/r6g/perseed6g.md)). The expert ran seeds 0, 1, 2, 3, 4 and 5 in the conventional
lab and 0, 1, 2, 3, 4 and 5 in the automated one; the conventional lab's pKGFN seeds 0, 1 and 2 with `keepsim` alone and
0, 1, 2, 3, 4 and 5 with both fixes; its BOFN seeds 0 and 1 with `keepsim` alone and 0, 1 and 2 with both fixes. Each is
set beside the same seed's tier 1b row: the networks before the fixes, and for the expert the heuristic (aluminum) or
the funnel (copper).

**Aluminum** (two years; `-` is not reached by day 730)

| Lab, planner (round 6g pilot) | Against (tier 1b, same seed) | Seed | T3 day | Within 5 % day | New alloys by year 2 | Best by year 2 |
|---|---|---|---|---|---|---|
| Conventional, pKGFN (keepsim only) | pKGFN | 0 | 722 → 270 | - → - | 27 → 52 | 0.760 → 0.789 |
| Conventional, pKGFN (keepsim only) | pKGFN | 1 | 221 → 254 | - → 429 | 49 → 49 | 0.807 → 0.818 |
| Conventional, pKGFN (keepsim only) | pKGFN | 2 | 429 → 299 | - → 355 | 24 → 97 | 0.785 → 0.827 |
| Conventional, pKGFN (both fixes) | pKGFN | 0 | 722 → 243 | - → - | 27 → 85 | 0.760 → 0.790 |
| Conventional, pKGFN (both fixes) | pKGFN | 1 | 221 → 274 | - → 325 | 49 → 84 | 0.807 → 0.827 |
| Conventional, pKGFN (both fixes) | pKGFN | 2 | 429 → 277 | - → 449 | 24 → 78 | 0.785 → 0.850 |
| Conventional, pKGFN (both fixes) | pKGFN | 3 | 589 → 523 | 589 → 659 | 31 → 53 | 0.836 → 0.835 |
| Conventional, pKGFN (both fixes) | pKGFN | 4 | 345 → 151 | - → 308 | 43 → 76 | 0.792 → 0.837 |
| Conventional, pKGFN (both fixes) | pKGFN | 5 | 204 → 128 | 613 → 151 | 43 → 91 | 0.868 → 0.837 |
| Conventional, BOFN (keepsim only) | BOFN | 0 | 542 → - | - → - | 16 → 29 | 0.795 → 0.744 |
| Conventional, BOFN (keepsim only) | BOFN | 1 | 316 → 337 | - → - | 37 → 39 | 0.791 → 0.806 |
| Conventional, BOFN (both fixes) | BOFN | 0 | 542 → 263 | - → 649 | 16 → 92 | 0.795 → 0.813 |
| Conventional, BOFN (both fixes) | BOFN | 1 | 316 → 402 | - → - | 37 → 54 | 0.791 → 0.808 |
| Conventional, BOFN (both fixes) | BOFN | 2 | 285 → 249 | - → 654 | 26 → 59 | 0.804 → 0.824 |
| Conventional, expert | heuristic | 0 | - → - | - → - | 117 → 184 | 0.740 → 0.747 |
| Conventional, expert | heuristic | 1 | 249 → - | - → - | 125 → 195 | 0.784 → 0.661 |
| Conventional, expert | heuristic | 2 | - → 618 | - → - | 125 → 183 | 0.656 → 0.781 |
| Conventional, expert | heuristic | 3 | 190 → 561 | - → - | 115 → 187 | 0.789 → 0.766 |
| Conventional, expert | heuristic | 4 | 284 → - | - → - | 153 → 195 | 0.752 → 0.725 |
| Conventional, expert | heuristic | 5 | 207 → - | - → - | 114 → 182 | 0.778 → 0.684 |
| Automated, expert | heuristic | 0 | 673 → 389 | - → - | 635 → 229 | 0.755 → 0.750 |
| Automated, expert | heuristic | 1 | 189 → - | - → - | 738 → 279 | 0.778 → 0.697 |
| Automated, expert | heuristic | 2 | - → 347 | - → - | 688 → 209 | 0.689 → 0.782 |
| Automated, expert | heuristic | 3 | - → 439 | - → - | 518 → 204 | 0.698 → 0.767 |
| Automated, expert | heuristic | 4 | 491 → - | - → - | 563 → 284 | 0.769 → 0.726 |
| Automated, expert | heuristic | 5 | - → 352 | - → - | 534 → 217 | 0.739 → 0.763 |

**Copper** (two years; `-` is not reached by day 730)

| Lab, planner (round 6g pilot) | Against (tier 1b, same seed) | Seed | T3 day | Within 5 % day | New alloys by year 2 | Best by year 2 |
|---|---|---|---|---|---|---|
| Conventional, pKGFN (keepsim only) | pKGFN | 0 | 649 → - | - → - | 5 → 5 | 0.710 → 0.665 |
| Conventional, pKGFN (keepsim only) | pKGFN | 1 | - → - | - → - | 2 → 3 | 0.000 → 0.672 |
| Conventional, pKGFN (keepsim only) | pKGFN | 2 | 415 → - | 415 → - | 3 → 4 | 0.721 → 0.450 |
| Conventional, pKGFN (both fixes) | pKGFN | 0 | 649 → - | - → - | 5 → 4 | 0.710 → 0.673 |
| Conventional, pKGFN (both fixes) | pKGFN | 1 | - → - | - → - | 2 → 4 | 0.000 → 0.665 |
| Conventional, pKGFN (both fixes) | pKGFN | 2 | 415 → - | 415 → - | 3 → 3 | 0.721 → 0.675 |
| Conventional, pKGFN (both fixes) | pKGFN | 3 | - → - | - → - | 1 → 2 | 0.703 → 0.703 |
| Conventional, pKGFN (both fixes) | pKGFN | 4 | - → - | - → - | 3 → 7 | 0.695 → 0.611 |
| Conventional, pKGFN (both fixes) | pKGFN | 5 | 648 → - | 648 → - | 3 → 4 | 0.720 → 0.692 |
| Conventional, BOFN (keepsim only) | BOFN | 0 | - → - | - → - | 5 → 4 | 0.691 → 0.640 |
| Conventional, BOFN (keepsim only) | BOFN | 1 | - → - | - → - | 3 → 3 | 0.633 → 0.672 |
| Conventional, BOFN (both fixes) | BOFN | 0 | - → - | - → - | 5 → 4 | 0.691 → 0.681 |
| Conventional, BOFN (both fixes) | BOFN | 1 | - → - | - → - | 3 → 5 | 0.633 → 0.641 |
| Conventional, BOFN (both fixes) | BOFN | 2 | - → 564 | - → - | 4 → 6 | 0.694 → 0.709 |
| Conventional, expert | funnel | 0 | - → - | - → - | 6 → 6 | 0.684 → 0.641 |
| Conventional, expert | funnel | 1 | - → - | - → - | 6 → 6 | 0.693 → 0.399 |
| Conventional, expert | funnel | 2 | - → - | - → - | 5 → 7 | 0.686 → 0.623 |
| Conventional, expert | funnel | 3 | 353 → - | 353 → - | 7 → 6 | 0.741 → 0.614 |
| Conventional, expert | funnel | 4 | - → - | - → - | 3 → 8 | 0.343 → 0.430 |
| Conventional, expert | funnel | 5 | 148 → - | 148 → - | 7 → 7 | 0.727 → 0.399 |
| Automated, expert | funnel | 0 | 373 → 451 | 435 → 451 | 291 → 77 | 0.744 → 0.722 |
| Automated, expert | funnel | 1 | 485 → 400 | - → 400 | 329 → 166 | 0.711 → 0.722 |
| Automated, expert | funnel | 2 | 572 → 466 | - → - | 260 → 81 | 0.716 → 0.717 |
| Automated, expert | funnel | 3 | 269 → 569 | 269 → 614 | 355 → 180 | 0.754 → 0.732 |
| Automated, expert | funnel | 4 | 282 → - | 282 → - | 360 → 106 | 0.758 → 0.662 |
| Automated, expert | funnel | 5 | 135 → 417 | 135 → 417 | 322 → 96 | 0.741 → 0.720 |

Aluminum lots made, builds and new alloys tested by year two (each pilot):

| Conventional lab | Seeds | Lots | Builds | New alloys tested |
|---|---|---|---|---|
| pKGFN, `keepsim` only | 0, 1, 2 | 219, 220, 210 | 74, 86, 125 | 52, 49, 97 |
| pKGFN, both fixes | 0, 1, 2, 3, 4, 5 | 211, 212, 220, 221, 231, 212 | 143, 125, 112, 109, 118, 138 | 85, 84, 78, 53, 76, 91 |
| BOFN, `keepsim` only | 0, 1 | 225, 223 | 48, 79 | 29, 39 |
| BOFN, both fixes | 0, 1, 2 | 220, 218, 220 | 136, 85, 115 | 92, 54, 59 |
| expert | 0, 1, 2, 3, 4, 5 | 208, 218, 206, 208, 213, 205 | 197, 204, 194, 196, 206, 190 | 184, 195, 183, 187, 195, 182 |

**The 2 × 2 so far** (two years; tier 1's cell is an older engine with GPs capped and the networks' mis-settings, so it
stands in until `r6g_arms_orc` or `r6g_arms_cap` runs):

| Aluminum | AI planner (pKGFN) | Conventional planner (`expert`) |
|---|---|---|
| **Automated lab** | T3: day 257, 16 of 16; within 5 %: day 515, 11 of 16; best 0.823 (tier 1, older engine) | T3 in 4 of 6 (days 347, 352, 389, 439); within 5 % in 0 of 6; best 0.750 (pilots) |
| **Conventional lab** | T3 in 6 of 6 (days 128, 151, 243, 274, 277, 523); within 5 % in 5 of 6 (days 151, 308, 325, 449, 659); best 0.835 (pilots, both fixes) | T3 in 2 of 6 (days 561, 618); within 5 % in 0 of 6; best 0.725 (pilots) |

| Copper | AI planner (pKGFN) | Conventional planner (`expert`) |
|---|---|---|
| **Automated lab** | T3: day 552, 11 of 16; within 5 %: day 595, 11 of 16; best 0.741 (tier 1, older engine) | T3 in 5 of 6 (days 400, 417, 451, 466, 569); within 5 % in 4 of 6 (days 400, 417, 451, 614); best 0.720 (pilots) |
| **Conventional lab** | T3 in 0 of 6; within 5 % in 0 of 6; best 0.673 (pilots, both fixes) | T3 in 0 of 6; within 5 % in 0 of 6; best 0.430 (pilots) |

What it says so far, on few seeds:

* **Aluminum: the AI's share is large in both labs.** In the conventional lab, pKGFN with both fixes reached T3 in all 6
  seeds and came within 5 % of the oracle's best in 5; the expert reached T3 in 2 of 6 and never came within 5 %.
  Automation's share with the expert is modest: T3 in 4 of 6 seeds against 2 of 6, and best alloys of 0.750 against
  0.725. The expert's search, not its throughput, is what limits it.
* **Copper: automation's share is large.** The conventional lab's partners' DED sessions bind it whatever plans its
  alloys: no pKGFN or expert seed reached T3 in two years, and one BOFN seed of 3 did. The automated lab with the expert
  reached it in 5 of 6 seeds.
* **Whether automation adds to the AI on aluminum can't be read yet.** The conventional lab's pKGFN with both fixes (T3
  at a median 258 days, within 5 % in 5 of 6) is about where tier 1's automated pKGFN was (257 days, 11 of 16 within 5
  %), but tier 1 is an older engine with both mis-settings, and on copper its rows are slower than the automated lab's
  expert pilots. If the 2 × 2 bears it out, aluminum is bound by search, where the AI's share is, and copper by
  throughput, where automation's is: an AI planner needs 8-12 new alloys to aluminum's T3, which the shared atomizer can
  make during the build-out, while copper's DED sessions hold the conventional lab to a handful a year whatever plans
  them.

### 18.6 The plans and what they cost

Cut on the final twin tree `b44b98b` (commit `b6ddfa2`, which added `atomstd`) by
[`slices/cut_r6g.sh`](../out/twin6/slices/cut_r6g.sh), with the seconds from
[`checks/r6g/cost6g.py`](../out/twin6/checks/r6g/cost6g.py) reading the pilots' rows
([`checks/r6g/pilot_rows`](../out/twin6/checks/r6g/pilot_rows)). The tree moved twice after the first cut (on
`b2525a3`): two older grid tests failed on round 6g's five-year 2 × 2 (round 6's asked every sensitivity for its three
policies, round 6c's asked every sensitivity to run two years), and fixing them gave `a29fb72` with no run changed;
then `atomstd` gave `b44b98b`, which changes the networks' aluminum runs. The plans were re-cut each time.
[`checks/r6g/plans_check.py`](../out/twin6/checks/r6g/plans_check.py) checks that each plan's tree is the branch
head's, its jobs and ids check (`ci/twin_slices.py`), and each of the 352 runs is in exactly one plan
([`plans_check.json`](../out/twin6/checks/r6g/plans_check.json)). Nothing was dispatched.

| Plan | What | Runs | CPU-hours | Where | Wall time |
|---|---|---|---|---|---|
| `r6g_arms` | the expert in both labs, the conventional lab's BOFN and pKGFN with both fixes, five years | 64 | 91 | Actions, 12 jobs | one wave, 2.3 h on a 9V45 |
| `r6g_arms_orc` | the automated lab's BOFN and pKGFN with both fixes, uncapped, five years | 32 | 27,689 | ORC, 8 jobs | 53 waves of 19 h: about six weeks, as each run is sequential |
| `r6g_arms_cap` | the same with their GPs capped (`no6c-uncap`), the fallback | 32 | 1,417 | Actions, 8 jobs | 10 waves, about 52 h on a 9V45 |
| `r6g_sens` | `dec_none` and `dec_slow` (the expert in both labs, the conventional lab's networks), `xbatch-8`, `xdecide-0` and `xdecide-8`, two years | 224 | 103 | Actions, 18 jobs | one wave, 1.7 h |

What each costs: the expert from its two-year pilots on this job's EPYC 9V45 (0.31 h for two years, scaled to five); the
conventional lab's networks from tier 1b's own rows, times 1.25 for the larger nodes the fixes give them (their two-year
pilots took 0.39-0.63 CPU-hours with both fixes, 0.47-0.59 with `keepsim` alone; scaled to five years both are under
tier 1b's own rows, so the packing didn't change); the automated lab's uncapped networks from round 6f's cost model
(about 1,005 and 726 CPU-hours a run for pKGFN and BOFN); their capped fallback from tier 1's own capped two-year runs
plus tier 1's rate a day after. `cost6g.json` holds the pilots that existed when the plans were cut; those run after
(pKGFN's seeds 4 and 5 and the expert's seeds 4 and 5 in each lab) are in 18.5's tables, not in the costs.

**Which automated × AI plan.** The uncapped runs are round 6f's standard and take about six weeks on ORC. The capped
fallback runs in about two days on Actions, with GPs as they were before round 6f (600 rows), which is the engine
tier 1's 2 × 2 used. For the video, the capped fallback gives numbers this month; the uncapped plan is the one to
cite. Both can run.

**To run**, on Actions from the workflow on `main`, with the plans' tree `b44b98b`, the 2 × 2 first:

```bash
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/r6g_arms.json -f jobs=1,2,3,4,5,6,7,8,9,10,11,12
gh workflow run twin-slices.yml --repo vertical-cloud-lab/byu-vcl --ref main \
  -f branch=claude/twin-round6 -f plan=out/twin6/slices/r6g_arms_cap.json -f jobs=8,7,6,5,4,3,2,1
```

then, when those have started their waves, `r6g_sens.json` with `jobs=1,...,18`. Each next wave of `r6g_arms_cap` is
the same command with `-f resume_run_id=<the previous wave's run id>`, until its `status.md` lists nothing. On ORC:

```bash
CONSTRAINT=zen3 MEM=192G HOURS=19 bash ~/byu-vcl/hpc/byu_rc/orc.sh submit twin out/twin6/slices/r6g_arms_orc.json
```

with a cron line like 17.11's. Submit it before anything in `twin/` changes. Then `python -m twin.bench6 fold`, and
`python out/twin6/checks/r6g/table6g.py` and `fig6g.py` read the new rows.

### 18.7 The comparison to lead with, and the video's cards

**Lead with the automated lab and an AI planner against the conventional lab and the expert planner**, on days to
each metal's hardest target and the money spent by then, with the 2 × 2 behind it:

* **It is the comparison the video's story makes** (a lab with AI and automation against one with neither), and the
  only one where each lab runs a planner it would plausibly run: a robot cell fed by a model, a group of people
  choosing at their meeting.
* **The 2 × 2 splits the gain.** Automation's share is the automated lab against the conventional lab with the same
  planner (the expert, or pKGFN); the AI's share is pKGFN against the expert in the same lab. BOFN is the second AI
  planner.
* **Not the heuristic.** It isn't a conventional lab (18.4), and on aluminum it stops at about 0.78, so it can't show
  what more throughput buys. Copper's funnel reads the truth's coefficients, so it is no baseline there either. It stays
  in the record as tier 1b's arm and as the bound on a group that would try every reference alloy's neighbors at once.
* **Hardest target, and a harder one for aluminum.** T3 is 0.747 and one step from a published alloy (18.1). Report
  the days to within 5 % of the oracle's best (0.813, round 6c's decade measure) beside it: that is where the planners
  differ.
* **Be ready for aluminum to credit the AI more than automation** (18.5). The lead comparison holds either way; the
  2 × 2 then says which part of the gain is which, per metal.

**Close on days and money to the hardest target, not cost per alloy.** Cost per alloy rewards testing many cheap
alloys and punishes choosing well. The automated lab's heuristic tests eight times as many alloys as the conventional
lab's and comes out level per alloy, while reaching aluminum's T3 on the same day. With an AI planner it goes the other
way: tier 1's automated lab with pKGFN tested 149 new alloys in two years at $71k each, against $8.4k for the
conventional lab's heuristic, yet reached aluminum's T3 in 16 of 16 seeds and came within 5 % of the oracle's best in
11 (the heuristic: T3 in 11 of 16 by day 730, within 5 % in 2 of 16 in five years). Days to the hardest target is what a
sponsor buys; the money spent by then, build-out included, is what it cost. Show the equipment part of that money
apart, since it keeps working after the campaign. By the day it reached aluminum's T3 the automated lab (tier 1b) had
spent $5.71M, $3.44M of it on equipment; by year three $11.8M, $3.48M of it equipment. Drop "alloys tested" from the
close for the same reason as cost per alloy: with an AI planner, fewer alloys is the point.

**The cards.** The video reads three years (day 1096) and 16 seeds. The middle column is the video's own numbers. The
recommended ones should come from the 2 × 2's rows once they are folded (`table6g.py` reads them: medians, a seed that
never reaches a target counting as later than any that did); until then the provisional numbers are from the rows that
exist, two years, with tier 1 standing in for the automated lab with pKGFN and 6 pilots for the expert.

| Card | What it shows now (tier 1b `fast`, both labs) | Recommended |
|---|---|---|
| Y2: best alloy found, 3 years | aluminum bands level (T3 near day 250 in both); copper: automated reaches T3 in 16 of 16 (day 349), conventional in 8 of 16 in five years | the lead arms' bands, with the within-5 % line drawn. Provisional, best by year two: aluminum 0.823 (automated, pKGFN, tier 1) against 0.725 (conventional, expert, 6 pilots); copper 0.741 against 0.430 (the conventional expert's seeds split, three at 0.40-0.43 and three at 0.61-0.64; for an even count the table takes one of the two middle seeds) |
| Y3: days to the first aluminum target, conventional lab | pKGFN 204, GP-BO 264, heuristic 82 | the 2 × 2 on days to aluminum's T3 and to within 5 % of the oracle's best. Provisional: automated × pKGFN 257 and 515 days (16 and 11 of 16 seeds, tier 1); automated × expert, T3 in 4 of 6 by day 730 (median 414 days); conventional × pKGFN with both fixes, T3 in 6 of 6 (median 258 days) and within 5 % in 5 of 6; conventional × expert, T3 in 2 of 6 (days 561 and 618) |
| Close: days to the hardest copper target | automated 349 days, 16 of 16; conventional 8 of 16 reach it | days to each metal's T3, lead arms. Provisional: aluminum 257 days (16 of 16) against 2 of 6 seeds by day 730; copper 552 days (11 of 16) against 0 of 6 by day 730 |
| Close: alloys tested in 3 years | 1,579 against 197 | drop: with an AI planner, fewer alloys is the point. If it stays, beside the days: provisional, 149 against 190 new alloys by year two (both metals) |
| Close: cost per alloy, build-out included | $7,490 against $7,680 | replace with the whole lab's spending by the day aluminum's T3 was reached, the equipment part shown apart. Provisional: $5.27M, $4.23M of it equipment (automated × pKGFN, tier 1), against $0.78M and $0.87M for the 2 of 6 conventional expert seeds that got there (days 561 and 618) |

With the arms that exist now (tier 1b `fast`), the money spent by the day each lab reached aluminum's T3 was $5.7M
(the whole automated lab, build-out included) against $0.41M; $3.31M against $0.24M as aluminum's share of each lab.
For copper's T3 it was $6.9M for the automated lab; the conventional lab's 8 seeds that got there in five years had
spent $1.19M.

### 18.8 Checks

* **Prefix identity holds within a CPU family, not always across Intel and AMD, for the networks.** The grid ran
  the conventional lab's pKGFN and BOFN twice on the same twin tree (`619127a`): five years (tier 1b) and ten (the
  decade plans), 12 seeds each. All 16 seed pairs that ran on AMD EPYCs both times give the same aluminum results to
  day 1826. Of the 8 pairs with one copy on an Intel Xeon, 4 part, on days 137, 438, 1583 and 1654, and 4 match. The
  heuristic's 12 pairs all match, mixed ones included. So the Intel runners' last-bit differences in torch's BLAS and
  vector math (13.1: accepted with a warning because the short check runs matched) do reach the long network runs.
  Each such row is a valid run of the model but not the row an AMD runner makes. Pinning the network plans to AMD
  runners, or a longer check run, is for a later round. Reusing decade rows as five-year rows is exact on AMD.
* **Tests** on tree `b44b98b`: all 71 tests of `test_round6g.py` (9: the switches and ids, the experiments, working
  hours and meetings, the expert's binding and one-factor moves, the switches leaving the heuristic alone, keepsim
  restoring a dropped candidate, atomstd keeping the standard settings and the 30 g need for aluminum and leaving copper
  alone, the expert in both labs), `test_round6.py`, `test_round6c.py`, `test_saas6.py` and `test_think6.py` pass (13
  minutes on this runner), and so do `test_round6b.py`'s grid tests. The first cut's tree failed two older grid tests
  (18.6), now fixed.
* **The GP checks on the final tree.** `python -m twin.gpcheck6` and `python -m twin.gpcheck6 resume` on tree
  `b44b98b` (commit `b6ddfa2`), on this job's EPYC 9V45 under the portable pin: every probe and short run matches the
  references, and every run stopped and carried on in a second interpreter matches the unbroken one
  ([`gpcheck_check_b6ddfa2.json`](../out/twin6/checks/gpcheck_check_b6ddfa2.json),
  [`gpcheck_resume_b6ddfa2.json`](../out/twin6/checks/gpcheck_resume_b6ddfa2.json)). The check passed on `a29fb72` too
  ([`gpcheck_check_8cb6ca4.json`](../out/twin6/checks/gpcheck_check_8cb6ca4.json)). A round 6g twin saved and loaded
  by the checkpoint's pickler keeps its switches (`r6g` and each network's `atom_std`).
* **The plans** (`plans_check.py`): every plan's tree is the branch head's, its jobs and ids pass
  `ci/twin_slices.py`, and the 352 runs are each in exactly one plan.
* **Pinned runs stop and carry on exactly.** A round 6g pilot of the conventional lab's pKGFN (seed 0) stopped and
  saved on day 160 (horizons 730 and 1826 alike: 34 lots, 7 builds, 6 tests) or day 400 (115 lots, 31 builds, 21
  tests) matches the unbroken two-year run's test days exactly; so do the GP-fit check's runs (18.3).

### 18.9 Left for later

* **A round 6g GP reference.** The GP checks pass on the final tree, but their short runs are round 6, 6b and 6c's
  engines: none has round 6g's switches on or the expert. `keepsim` adds no numerics (it restores a candidate and its
  open-CALPHAD result) and `atomstd` changes which atomizer setting is chosen, not how a GP is fitted; a round 6g
  pilot stopped on day 160 or 400 and saved gave the unbroken run's tests exactly. A `write-r6g` reference would make
  that a check.
* **The Intel runners** (18.8): pin the network plans to AMD runners, or make the slice check run long enough to catch
  what the short runs miss.
* **The networks' prior.** Their aluminum prior uses the funnel's proxy, whose coefficients are the truth's (18.3).
  It helps them, so it can't explain this round's result, but it should be replaced by literature values.
* **The expert's base rule** (18.4): a variant that treats a strong alloy that prints porous or cracked as promising,
  and tunes the print, would sit between the expert and the heuristic. Its sensitivities (`xbatch`, `xdecide`) don't
  cover that.
* **An R&D atomization service.** Small-batch custom atomization services exist (Amazemet sells runs from 50 g); a
  route like it would let either lab make more aluminum powder during the build-out. It would help both labs the
  same way unless only the automated lab used it.
* **Aluminum's T3.** It sits one step from a published alloy (18.1). A target past the heuristic's ceiling (within 5 %
  of the oracle's best is round 6c's) separates the planners; whether T3 should move is Sterling's call.
