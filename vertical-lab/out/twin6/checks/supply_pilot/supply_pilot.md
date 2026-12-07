# The supply limit: a one-seed pilot

Made by `run_pilot.py` beside this file (the rows are `pilot.jsonl`; twin tree 5b03845). The heuristic (aluminium) and funnel (copper), **lean stock**, seed 0, one year at HPC scale 1, all five Dec 4 switches on (round 6b, as tier 1b runs), without and with the supply limit (`supply=28`, twin/round6b.py `SUPPLY`). Each cell is without → with. One seed of the cheap policies is a preview, not a result. Everything is simulated.

| Lab | Campaign | Charges that waited for stock, > 28 d / > 90 d | Longest wait, d (day charged) | Latest booking, days after the year | First target (T1), day | Higher target (T2), day | Lots | New alloys tested | Own spend | Refused by the limit |
|---|---|---|---|---|---|---|---|---|---|---|
| automated | aluminium | 571 / 123 → 131 / 29 | 313 (351) → 221 (348) | 300 → 206 | 183 → 287 | 192 → not in the year | 419 → 81 | 147 → 29 | $321k → $77k | 3697 |
| automated | copper | 129 / 50 → 50 / 21 | 346 (316) → 277 (269) | 298 → 236 | not in the year → 364 | not in the year → 364 | 23 → 16 | 2 → 4 | $237k → $94k | 1874 |
| conventional | aluminium | 74 / 16 → 54 / 12 | 179 (355) → 249 (155) | 175 → 114 | 176 → 185 | not in the year → not in the year | 65 → 70 | 24 → 26 | $78k → $98k | 216 |
| conventional | copper | 31 / 15 → 22 / 7 | 277 (108) → 197 (231) | 139 → 76 | not in the year → not in the year | not in the year → not in the year | 14 → 15 | 1 → 1 | $64k → $46k | 441 |

**Where the waits over 90 days come from** (`why_waits.py`, `why_waits.json`: the same four runs, every charge that waited labelled by where it was drawn and by what set its wait).

| Lab | Campaign | Lots behind an open order | Lots on their own fresh order | Redo cups | Longest a lot waited behind an open order, d |
|---|---|---|---|---|---|
| automated | aluminium | 37 → 0 | 82 → 27 | 4 → 2 | 143 → 56 |
| automated | copper | 3 → 0 | 43 → 18 | 4 → 3 | 124 → - |
| conventional | aluminium | 7 → 0 | 9 → 11 | 0 → 1 | 168 → 35 |
| conventional | copper | 2 → 0 | 11 → 5 | 2 → 2 | 120 → - |

**What it changes.** The limit does what it says for a lot that would queue behind an order already open:
with it, no lot waits more than 56 days for metal that is on order (the atomizer plates' quoted lead; without it, up
to 143 days in the automated lab and 168 in the conventional one), and the policies are told "capacity" 216 to 3,697
times a campaign instead. Charges that wait more than 90 days fall by half or more in three of the four campaigns,
and the latest booking comes 61 to 94 days earlier. It does not end waits of months. Every wait over 90 days that is
left is set by a fresh order, the lab's own new order at a random lead, which the limit never refuses (mostly the
atomizer plates, quoted at 56 days with a geometric spread of 1.8, and copper's hBN nozzles), or by a redo's new cup
after a failed run, which it does not probe. So the year still books work 76 to 236 days past its end.

In the automated lab it costs aluminium most of its year: 419 lots become 81, 147 new alloys tested become 29, and
the first target comes on day 287 instead of 183 while the higher one (day 192 without the limit) is not reached.
Without the limit, 702 of that campaign's lot charges waited for stock and enough of them still ran in the year to
reach both targets. Round 5's lean rule (`Stores.ensure`), which the limit's probe mirrors, readies a charge at the
earliest open order's arrival even when earlier charges have spoken for that order, which is generous to the run
without the limit. Copper reaches both targets on day 364 with the limit and neither without: one day from the end,
on one seed. The conventional lab barely moves: aluminium makes 65 lots, then 70, and its first target comes on day
176, then 185; copper makes 14, then 15, and reaches no target either way.

CPU seconds: automated on 23; automated off 37; conventional off 15; conventional on 12.
