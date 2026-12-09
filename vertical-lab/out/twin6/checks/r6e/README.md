# Round 6e's checks

Round 6e (Sterling's answers to round 6d's decisions, PR 427, 2026-12-09) changes three things in
`twin/round6c.py` and `twin/bench6.py` (notes, section 16):

1. **The consumables are sized from each lab's own use.** Argon, the atomizer's plates, the crucibles, the hBN nozzles
   and the BN spray still never run out (`consum`) and are still tracked, but each one's planning rate is the lab's own
   rate of use with the campaign's policy (`CONS_USE`), not 1.5 times tier 1's busiest month capped at the full rate.
   Both rules keep metal's margin: 1.5 times the lab's recent rate replaces the planning rate when it is higher.
   Round 6d's rule stays as `cons_rule=cap`.
2. **`nocons` in tier 2:** the grid's settings with the consumables allowed to run out (`r6c=no-consum`), 16 seeds,
   paired by seed with the grid's two-year readout.
3. **The lab learns from cold melts** (a fifth switch, `cold`).

The checks here:

| File | What it checks |
|---|---|
| [`cons_use.py`](cons_use.py), [`cons_use.md`](cons_use.md), [`cons_use.json`](cons_use.json) | Where `CONS_USE` comes from: by lab, campaign, policy and item, the busiest 52 weeks of every run measured with that policy (tier 1's, and round 6d's pilot for the heuristic and the funnel), never above the full rate, beside round 6d's rate. Exits 1 if `CONS_USE` differs. |
| [`identity.py`](identity.py), `identity_<lab>.json` | With `cold` off and round 6d's sizing, round 6e does exactly what round 6d did. |
| [`al_cold.py`](al_cold.py), [`al_cold_table.md`](al_cold_table.md), `al_cold.jsonl` | `cold` against aluminum's cold-melt trap (`../r6d/al_fails.md`), four seeds, 400 days. |
| [`holdings.py`](holdings.py), [`holdings.md`](holdings.md), [`holdings.json`](holdings.json) | What each lab holds of the consumables at t = 0 for every policy of the grid, under round 6e's sizing and round 6d's: each consumable's rule and opening stock, in units and dollars. No day is simulated. |
| [`plans_check.py`](plans_check.py), `plans_check.json` | The eight re-cut plans the way the workflow will use them: their twin tree is HEAD's and clean, the workflow helper accepts every job, and their run ids are exactly `bench6`'s experiments, each once, none already folded. Nothing is run. |

The pilot is [`../r6c/pilot.md`](../r6c/pilot.md) (`../r6c/pilot.py`). Everything is simulated.

## The planning rates: each lab's own use, by policy

Each consumable's planning rate a day is the most the campaign used of it in any 52 weeks of every run measured with
its own policy, never above the full rate (the atomizer running that campaign every cycle). The runs are tier 1's 32
two-year runs a lab and policy (`../../runs/arms_pre.jsonl.xz`; the consumables on round 5's reorder rule) and, for
the heuristic and the funnel, round 6d's two five-year pilot runs (`../r6c/pilot_6d/`; the consumables never
waiting). A policy nothing measured takes the most of the three. As for metal, 1.5 times the lab's own recent rate
(round 5's estimate: the last 60 days blended with the prior, or the last 30 days if higher) replaces it when that is
higher, and the reorder point still covers the lead's 99th percentile.

That margin was left out at first, and the pilot on twin tree `f460531` showed why it is needed: in seed 1 the
automated lab's copper waited 0.9 charge-days for argon in year four. An order placed on day 1,326 took 47 days, past
the 43-day 99th percentile, while use ran near the planning rate, so the reorder point (the planning rate times the
99th percentile) ran out before it arrived. Metal's rule has always planned on 1.5 times the recent rate, which covers
a lead that long. Round 6d's rule had the same margin, so the identity below is unaffected. With the margin the
automated lab's opening stock is unchanged (its busiest-year rates are above 1.5 times the recent rate at t = 0); the
conventional lab's rises from $50k to $75k ([`holdings.md`](holdings.md)).

A first version took every policy's rate from round 6d's pilot, which ran only the heuristic and the funnel. Tier 1
shows the automated lab's copper using about 1.6 times the funnel's plates, nozzles, crucibles and argon with BOFN
and pKGFN (their busiest years up to 9.9 plates a day, the funnel's 3.9), so the network arms could have run short
early on. Tier 1 took a consumable when it booked the work, and its queue had no end (notes 12.5 and 13.2), which is
how its busiest year can exceed what the atomizer could use: the full rate caps it.

| Automated lab, a day | Heuristic or funnel | BOFN | pKGFN | Round 6d (every policy) | Full rate |
|---|---|---|---|---|---|
| Copper: plates, hBN nozzles | 4.55 | 7.15 | 7.15 | 10.72 | 7.15 |
| Copper: crucibles | 0.76 | 1.65 | 1.31 | 2.78 | 1.85 |
| Copper: argon cylinders | 0.81 | 1.47 | 1.40 | 2.21 | 1.47 |
| Aluminum: plates | 1.39 | 1.46 | 1.23 | 3.26 | 2.17 |
| Aluminum: crucibles | 0.58 | 0.61 | 0.51 | 1.70 | 1.41 |
| Aluminum: argon cylinders | 3.01 | 1.11 | 1.18 | 6.57 | 4.73 |

The conventional lab's rates are between a hundredth (the BN spray) and a half of round 6d's (`cons_use.md`). The policies on the SAASBO
branch (issue 551) aren't measured, so they take the most of the three.

## Identity: `cold` off with round 6d's sizing is round 6d

[`identity.py`](identity.py) runs the heuristic on aluminum and the funnel on copper (seed 0, HPC scale 1, generous
metal stock, two years) twice. The first run uses round 6d's engine (twin tree `895a2d7`, commit `98a0dc0`, a worktree
of that commit, `r6c=True`). The second uses round 6e's (twin tree `4080d34`, commit `d17392b`, `r6c=no-cold`,
`cons_rule=cap`). Each writes its row (without the config, code, timing and environment) and its event log (the
bookings, the results, and round 6's stock, cash, crucible and held-results logs). The two are then compared key by
key. Round 6e's new report fields (the sizing rule's name, the fifth switch, `CONS_USE` beside round 6d's rule) are
left out of both. Round 6d's tracking of the consumables is compared in full.

```bash
git worktree add --detach /tmp/r6d_tree 98a0dc0
TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6e/identity.py run /tmp/r6d_tree/vertical-lab vertical true '{}' old.json
TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6e/identity.py run . vertical no-cold '{"cons_rule": "cap"}' new.json
python out/twin6/checks/r6e/identity.py compare old.json new.json identity_vertical.json
```

| Lab | Row equal | Event log equal | Bookings | Results | Differences | CPU s, round 6d / 6e | Record |
|---|---|---|---|---|---|---|---|
| automated | yes | yes | 59,206 | 7,802 | none | 143 / 147 | [`identity_vertical.json`](identity_vertical.json) |
| conventional | yes | yes | 8,310 | 1,153 | none | 48 / 48 | [`identity_conventional.json`](identity_conventional.json) |

So with `cold` off and round 6d's sizing, round 6e is round 6d, and every round 6d number in notes section 15 stands
for that pair of settings. The CPU seconds are from an EPYC 7763 runner, two runs at a time. The same check on round
6e's earlier trees (`6ee9750`, before the planning rates were made per policy, and `f460531`, before the margin) gave
the same.

## Aluminum's cold-melt trap, with the lab learning from cold melts

Round 6d found aluminum's cold-melt trap in the automated lab ([`../r6d/al_fails.md`](../r6d/al_fails.md)): the
heuristic sets a melt by the open database's liquidus, which for zirconium-rich alloys is below their own, so the run
freezes, the lot stays under the 30 g a print takes, and the heuristic keeps choosing those alloys. In 400 days, more
than 40 % of aluminum's runs failed in seeds 1 and 2. [`al_cold.py`](al_cold.py) runs the same four seeds for 400
days with every round 6e switch on and with `cold` off ([`al_cold_table.md`](al_cold_table.md), `al_cold.jsonl`):

| Seed | `cold` | Atomizer runs | Failed (true superheat < 0) | Failed share | Freezes read | Melts raised | Median / hottest melt, degC | Prints | New alloys tested | Best |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | on | 1,020 | 64 (6) | 6 % | 12 | 1,002 | 1,108 / 1,108 | 469 | 288 | 0.745 |
| 0 | off | 971 | 173 (20) | 18 % | - | - | 768 / 811 | 367 | 203 | 0.653 |
| **1** | **on** | 1,235 | 77 (4) | **6 %** | 12 | 1,207 | 1,033 / 1,108 | **577** | **346** | **0.769** |
| **1** | **off** | 1,172 | 653 (649) | **56 %** | - | - | 788 / 813 | **191** | **119** | **0.673** |
| 2 | on | 1,157 | 71 (7) | 6 % | 10 | 1,069 | 823 / 1,033 | 539 | 329 | 0.667 |
| 2 | off | 953 | 550 (545) | 58 % | - | - | 800 / 810 | 138 | 88 | 0.000 |
| 3 | on | 794 | 57 (4) | 7 % | 7 | 248 | 773 / 1,033 | 363 | 219 | 0.657 |
| 3 | off | 938 | 98 (23) | 10 % | - | - | 776 / 808 | 410 | 229 | 0.737 |

* **With `cold` off, each seed does exactly what round 6d's did** with `consum` on: the same failed share and prints
  in all four. So round 6e's sizing of the consumables changed nothing else in these runs, and the trap is the same
  one.
* **With `cold` on, no seed falls into it.** Seed 1's lab read its first two freezes on day 37 (melts at 808 degC)
  and its fourth on day 51 (958 degC). From then on it melted alloys like those at 1,033 degC or more. Its failed share
  stayed at 6 % instead of 56 %, and in 400 days it printed 577 lots instead of 191 and tested 346 new alloys
  instead of 119. Seed 2's (58 % off) stayed at 6 % too.
* **The limit never binds for aluminum.** The hottest melt any seed set was 1,108 degC, under the induction module's
  1,300 degC. The rule is conservative: an alloy like one that froze carries at least as much of each element that
  raises the liquidus, less 20 % of its range, so most of the heuristic's later alloys are melted hotter than they
  need. In seed 0 nearly every later melt was at 1,108 degC. In `physics.atomize` a hotter melt picks up more oxygen
  (2.5 ppm a kelvin of superheat) and has no other cost.
* **It doesn't make the search better in general.** In seed 3, which wasn't trapped, the lab with `cold` on made
  fewer aluminum runs (794 against 938) and its best at 400 days is lower (0.657 against 0.737). From the first freeze
  it reads, a run's path differs from the run without, and the atomizer is shared with copper, whose lab read 2-5
  freezes a seed and raised 189-434 melts, the 1,300 degC limit capping 4-42 of them. Four seeds show that the trap
  is gone, not how much `cold` changes the comparison. The pilot (`../r6c/pilot.md`) and the grid say more.

```bash
TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6e/al_cold.py run --days 400 --seeds 0,1,2,3 --workers 2
python out/twin6/checks/r6e/al_cold.py table
```

Eight runs in 231 s on an EPYC 7763 runner, two at a time, on twin tree `4080d34` (commit `d17392b`); on round 6e's
earlier trees (`6ee9750` and `f460531`) every run gave the same. Everything is simulated.
