# Round 6e's pilot: the consumables sized from each lab's own use, and learning from cold melts

Made by `python out/twin6/checks/r6c/pilot.py table` from `pilot.jsonl` (`pilot.py run`), on twin tree `4080d34`. Two seeds of the heuristic (aluminum) and the funnel (copper), both labs, HPC scale 1. `main` is the grid as it now runs: every switch on (`used`, `hetero`, `stock`, `consum`, `cold`), the consumables (argon, the plates, the crucibles, the hBN nozzles, the BN spray) sized from the lab's own use, generous stock, five years, read at 2, 3 and 5 years. `cap` is the same with round 6d's sizing (`cons_rule=cap`), on the same draws. The two-year runs are against `main`'s two-year readout. Round 6d's pilot is in [`pilot_6d/`](pilot_6d/pilot.md), round 6c's in [`pilot_6c/`](pilot_6c/pilot.md). Everything is simulated.

## 1. What waited

Charge-days waited (each charge or screen's wait, summed; several can wait at once) for metal and for a consumable, to each readout, with each sizing; and the consumables' waits with round 5's reorder rule for them instead (`no-consum`, tier 2's `nocons`, two years, the same draws).

| Lab | Seed | Campaign | Metal at 2 / 3 / 5 y | Consumables, own use, at 2 / 3 / 5 y | Consumables, round 6d's sizing, at 2 / 3 / 5 y | `no-consum`: consumables at 2 y (items short) |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4,469 (argon, cc_plate, crucible_coated) |
| automated | 0 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1,319 (argon, bn_nozzle, cc_plate, crucible_coated) |
| automated | 1 | Al | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 6,684 (argon, cc_plate, crucible_coated) |
| automated | 1 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1,662 (argon, bn_nozzle, cc_plate, crucible_coated) |
| conventional | 0 | Al | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 630 (argon, cc_plate, crucible_coated) |
| conventional | 0 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 66 (argon, bn_nozzle, crucible_coated) |
| conventional | 1 | Al | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 534 (argon, cc_plate) |
| conventional | 1 | Cu | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 656 (argon, bn_nozzle, cc_plate, crucible_coated) |

## 2. What each lab holds

Each consumable's rule at t = 0 (the planning rate a day, the lead's 99th percentile drawn whole, the reorder point and the order-up-to level), the opening stock (everything ordered at t = 0 and on the shelf then; for the crucibles, the pool in rotation included), the stock's value on the shelf at 2, 3 and 5 years, and the lowest stock at any week's end in five years, with the lab's own use (round 6e) and round 6d's sizing on the same draws. Seed 0 (seed 1's rules are the same; its stock is in the rows).

| Lab | Campaign | Item | Sizing | Rate a day / lead99, d / reorder point / order-up-to | Opening stock (units, $) | On the shelf at 2 / 3 / 5 y | Lowest week (units) | Used in 5 y |
|---|---|---|---|---|---|---|---|---|
| automated | Al | argon (cylinders) | own use | 3.01 / 43 / 129 / 219 | 216 ($19k) | $16k / $11k / $13k | 35.3 | 3,182.3 |
| automated | Al | argon (cylinders) | round 6d | 6.57 / 43 / 282 / 479 | 476 ($43k) | $29k / $45k / $47k | 203.1 | 3,182.3 |
| automated | Al | plates | own use | 1.39 / 228 / 316 / 358 | 354 ($124k) | $148k / $113k / $142k | 255.4 | 1,232.8 |
| automated | Al | plates | round 6d | 3.26 / 228 / 744 / 842 | 838 ($293k) | $275k / $263k / $257k | 624.1 | 1,232.8 |
| automated | Al | crucibles | own use | 0.577 / 96 / 55 / 73 | 71 ($14k) | $16k / $13k / $10k | 43.0 | 513.7 |
| automated | Al | crucibles | round 6d | 1.7 / 96 / 163 / 213 | 211 ($42k) | $36k / $37k / $35k | 149.5 | 513.7 |
| automated | Cu | argon (cylinders) | own use | 0.814 / 43 / 35 / 59 | 57 ($5k) | $7k / $6k / $9k | 23.0 | 1,097.9 |
| automated | Cu | argon (cylinders) | round 6d | 2.21 / 43 / 95 / 161 | 159 ($14k) | $13k / $13k / $13k | 69.6 | 1,097.9 |
| automated | Cu | hBN nozzles | own use | 4.55 / 198 / 902 / 1,039 | 1,037 ($124k) | $135k / $177k / $221k | 816.0 | 6,133.0 |
| automated | Cu | hBN nozzles | round 6d | 10.7 / 198 / 2,127 / 2,449 | 2,447 ($294k) | $227k / $245k / $296k | 1,542.0 | 6,133.0 |
| automated | Cu | BN spray (cans) | own use | 0.1 / 46 / 5 / 8 | 7 ($0k) | $0k / $0k / $0k | 0.4 | 20.4 |
| automated | Cu | BN spray (cans) | round 6d | 0.1 / 46 / 5 / 8 | 7 ($0k) | $0k / $0k / $0k | 1.3 | 20.4 |
| automated | Cu | plates | own use | 4.55 / 228 / 1,038 / 1,175 | 1,173 ($411k) | $509k / $656k / $536k | 963.9 | 6,133.0 |
| automated | Cu | plates | round 6d | 10.7 / 228 / 2,448 / 2,769 | 2,767 ($969k) | $866k / $797k / $918k | 1,898.4 | 6,133.0 |
| automated | Cu | crucibles | own use | 0.758 / 96 / 73 / 95 | 94 ($19k) | $15k / $26k / $29k | 35.1 | 1,022.2 |
| automated | Cu | crucibles | round 6d | 2.78 / 96 / 266 / 350 | 349 ($70k) | $50k / $69k / $55k | 225.8 | 1,022.2 |
| conventional | Al | argon (cylinders) | own use | 0.35 / 43 / 15 / 26 | 23 ($2k) | $0k / $0k / $0k | 1.3 | 70.6 |
| conventional | Al | argon (cylinders) | round 6d | 0.35 / 43 / 15 / 26 | 23 ($2k) | $1k / $1k / $1k | 3.1 | 70.6 |
| conventional | Al | plates | own use | 0.21 / 228 / 48 / 54 | 50 ($18k) | $22k / $20k / $16k | 33.5 | 228.4 |
| conventional | Al | plates | round 6d | 0.343 / 228 / 78 / 89 | 85 ($30k) | $29k / $28k / $30k | 60.7 | 228.4 |
| conventional | Al | crucibles | own use | 0.105 / 96 / 10 / 13 | 11 ($2k) | $3k / $2k / $2k | 5.1 | 95.2 |
| conventional | Al | crucibles | round 6d | 0.143 / 96 / 14 / 18 | 16 ($3k) | $3k / $3k / $3k | 8.1 | 95.2 |
| conventional | Cu | argon (cylinders) | own use | 0.35 / 43 / 15 / 26 | 24 ($2k) | $0k / $1k / $1k | 1.2 | 71.2 |
| conventional | Cu | argon (cylinders) | round 6d | 0.35 / 43 / 15 / 26 | 24 ($2k) | $1k / $1k / $2k | 8.0 | 71.2 |
| conventional | Cu | hBN nozzles | own use | 0.42 / 198 / 83 / 96 | 94 ($11k) | $14k / $15k / $18k | 63.6 | 398.0 |
| conventional | Cu | hBN nozzles | round 6d | 1.23 / 198 / 244 / 281 | 279 ($34k) | $32k / $32k / $32k | 219.4 | 398.0 |
| conventional | Cu | BN spray (cans) | own use | 0.07 / 46 / 3 / 5 | 4 ($0k) | $0k / $0k / $0k | 4.0 | 1.3 |
| conventional | Cu | BN spray (cans) | round 6d | 0.07 / 46 / 3 / 5 | 4 ($0k) | $0k / $0k / $0k | 4.0 | 1.3 |
| conventional | Cu | plates | own use | 0.42 / 228 / 96 / 108 | 106 ($37k) | $36k / $35k / $67k | 86.0 | 398.0 |
| conventional | Cu | plates | round 6d | 1.23 / 228 / 281 / 318 | 316 ($111k) | $102k / $103k / $99k | 235.2 | 398.0 |
| conventional | Cu | crucibles | own use | 0.105 / 96 / 10 / 13 | 12 ($2k) | $2k / $4k / $2k | 4.4 | 66.3 |
| conventional | Cu | crucibles | round 6d | 0.205 / 96 / 20 / 26 | 25 ($5k) | $4k / $4k / $5k | 15.5 | 66.3 |

The consumables' value on the shelf, all items, each campaign (seeds 0 and 1):

| Lab | Seed | Campaign | Opening stock: own use / round 6d's | On the shelf at 2 y | At 3 y | At 5 y |
|---|---|---|---|---|---|---|
| automated | 0 | Al | $158k / $378k | $179k / $339k | $137k / $346k | $165k / $340k |
| automated | 0 | Cu | $559k / $1,347k | $666k / $1,157k | $864k / $1,124k | $795k / $1,283k |
| automated | 1 | Al | $158k / $378k | $141k / $332k | $139k / $305k | $154k / $314k |
| automated | 1 | Cu | $559k / $1,347k | $617k / $992k | $709k / $1,232k | $684k / $1,129k |
| conventional | 0 | Al | $22k / $35k | $25k / $33k | $23k / $32k | $19k / $34k |
| conventional | 0 | Cu | $53k / $152k | $53k / $140k | $55k / $141k | $88k / $138k |
| conventional | 1 | Al | $22k / $35k | $21k / $27k | $17k / $30k | $17k / $32k |
| conventional | 1 | Cu | $53k / $152k | $66k / $133k | $52k / $135k | $52k / $139k |

## 3. What the change does to spend

The consumables bought by each readout (the opening stock included) with each sizing, and the change; and the campaign's own money in all (stock, consumables, partners and services, the lab's stages: the row's `spend`), with each sizing. Same work: whether the two runs did the same work to each readout (best new alloy, new alloys tested, metal's waits, and the money for the work itself: the consumables a run uses, partners and services, the lab's stages). Metal's money is beside it: the market draws every order's lead, office delay, backorder and fees from one stream, so the consumables' different orders move metal's later draws, and its money by a little; no metal waited with either sizing (section 1). The lab's shared money (equipment, staff, buildings) doesn't depend on the sizing.

| Lab | Seed | Campaign | Consumables bought at 2 y: own use / round 6d's (change) | At 3 y | At 5 y | Campaign's money at 5 y: own use / round 6d's | Metal bought at 5 y: own use / round 6d's | Same work |
|---|---|---|---|---|---|---|---|---|
| automated | 0 | Al | $490k / $644k ($-154k) | $638k / $847k ($-210k) | $1,056k / $1,224k ($-169k) | $2,974k / $3,144k | $560k / $561k | yes |
| automated | 0 | Cu | $1,660k / $2,204k ($-544k) | $2,565k / $2,914k ($-349k) | $4,187k / $4,714k ($-527k) | $6,746k / $7,249k | $1,494k / $1,470k | yes |
| automated | 1 | Al | $461k / $639k ($-179k) | $672k / $848k ($-175k) | $998k / $1,191k ($-193k) | $2,970k / $3,159k | $641k / $637k | yes |
| automated | 1 | Cu | $1,938k / $2,365k ($-427k) | $2,602k / $3,041k ($-439k) | $4,190k / $4,561k ($-371k) | $6,812k / $7,183k | $1,508k / $1,508k | yes |
| conventional | 0 | Al | $70k / $73k ($-4k) | $85k / $98k ($-13k) | $130k / $140k ($-10k) | $1,393k / $1,402k | $104k / $104k | yes |
| conventional | 0 | Cu | $134k / $212k ($-78k) | $232k / $254k ($-22k) | $299k / $360k ($-61k) | $537k / $600k | $89k / $90k | yes |
| conventional | 1 | Al | $62k / $72k ($-10k) | $78k / $96k ($-17k) | $125k / $134k ($-9k) | $1,366k / $1,378k | $107k / $110k | yes |
| conventional | 1 | Cu | $143k / $228k ($-86k) | $182k / $268k ($-86k) | $273k / $347k ($-75k) | $453k / $528k | $86k / $86k | yes |

## 4. A two-year run is the five-year run's first two years

`on2y` (two years) against `main`'s two-year readout: best new alloy, new alloys tested, the money by campaign and category, each consumable's use, money bought, stock, its value and its waits, metal's and the consumables' money, and (round 6e) the freezes read before day 730 (a two-year run also reads freezes after day 730, in atomizer runs it booked before then, and its own total counts them). They should be equal.

| Lab | Seed | Results and money | Consumables, stock money, freezes |
|---|---|---|---|
| automated | 0 | yes | yes (13 checks) |
| automated | 1 | yes | yes (13 checks) |
| conventional | 0 | yes | yes (13 checks) |
| conventional | 1 | yes | yes (13 checks) |

## 5. Learning from cold melts (`cold`), two years

`on2y` (`cold` on) against `no-cold` (off, the same draws): the freezes the lab read, the melts it raised (pours set hotter than the believed liquidus plus the design's superheat), those the furnace's 1,300 degC capped, the lots poured hotter after a freeze and those stopped after a second freeze; and each campaign's best new alloy and new alloys tested with `cold` on and off.

| Lab | Seed | Campaign | Freezes read | Melts raised | Capped | Hotter redos / stops | First freezes (day, degC) | Best new: on / off | Tested: on / off |
|---|---|---|---|---|---|---|---|---|---|
| automated | 0 | Al | 13 | 2283 | 0 | 10 / 3 | 50: 808, 51: 883, 51: 808, 56: 883 | 0.745 / 0.653 | 675 / 495 |
| automated | 0 | Cu | 4 | 767 | 37 | 2 / 2 | 310: 1,167, 347: 1,259, 523: 1,242, 663: 1,242 | 0.719 / 0.716 | 286 / 288 |
| automated | 1 | Al | 13 | 2262 | 0 | 9 / 4 | 37: 808, 37: 808, 50: 883, 51: 958 | 0.772 / 0.673 | 675 / 186 |
| automated | 1 | Cu | 3 | 783 | 340 | 2 / 1 | 212: 1,128, 370: 1,240, 693: 1,203 | 0.767 / 0.740 | 335 / 327 |
| conventional | 0 | Al | 10 | 423 | 0 | 7 / 3 | 50: 808, 51: 883, 51: 808, 56: 883 | 0.744 / 0.621 | 123 / 109 |
| conventional | 0 | Cu | 1 | 0 | 0 | 0 / 1 | 718: 1,132 | 0.700 / 0.698 | 7 / 5 |
| conventional | 1 | Al | 7 | 436 | 0 | 3 / 4 | 37: 808, 37: 808, 50: 883, 51: 958 | 0.679 / 0.673 | 123 / 120 |
| conventional | 1 | Cu | 2 | 61 | 0 | 2 / 0 | 179: 1,134, 347: 1,209 | 0.551 / 0.551 | 8 / 5 |

And over five years (`main`): freezes read and melts raised to each readout.

| Lab | Seed | Campaign | Freezes read by 2 / 3 / 5 y | Melts raised in 5 y | Capped | Hotter redos / stops |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 13 / 13 / 14 | 6107 | 0 | 11 / 3 |
| automated | 0 | Cu | 4 / 6 / 8 | 3273 | 1278 | 6 / 2 |
| automated | 1 | Al | 13 / 14 / 14 | 6136 | 0 | 10 / 4 |
| automated | 1 | Cu | 3 / 7 / 10 | 3510 | 1285 | 7 / 3 |
| conventional | 0 | Al | 9 / 11 / 11 | 1109 | 0 | 8 / 3 |
| conventional | 0 | Cu | 1 / 2 / 4 | 72 | 3 | 3 / 1 |
| conventional | 1 | Al | 7 / 8 / 8 | 1092 | 0 | 4 / 4 |
| conventional | 1 | Cu | 2 / 2 / 2 | 172 | 0 | 2 / 0 |

## 6. The consumables allowed to run out (`no-consum`, tier 2's `nocons`), two years

`no-consum` against `on2y` (the same draws): what waited for a consumable, what was bought and left on the shelf, and the results.

| Lab | Seed | Campaign | Charge-days waited (items short) | Consumables bought / left: `no-consum` | `on2y` | Best new: `no-consum` / `on2y` | Tested |
|---|---|---|---|---|---|---|---|
| automated | 0 | Al | 4,469 (argon, cc_plate, crucible_coated) | $365k / $32k | $490k / $179k | 0.747 / 0.745 | 653 / 675 |
| automated | 0 | Cu | 1,319 (argon, bn_nozzle, cc_plate, crucible_coated) | $1,153k / $93k | $1,660k / $666k | 0.721 / 0.719 | 273 / 286 |
| automated | 1 | Al | 6,684 (argon, cc_plate, crucible_coated) | $412k / $55k | $461k / $141k | 0.796 / 0.772 | 754 / 675 |
| automated | 1 | Cu | 1,662 (argon, bn_nozzle, cc_plate, crucible_coated) | $1,187k / $137k | $1,938k / $617k | 0.747 / 0.767 | 293 / 335 |
| conventional | 0 | Al | 630 (argon, cc_plate, crucible_coated) | $47k / $6k | $70k / $25k | 0.752 / 0.744 | 124 / 123 |
| conventional | 0 | Cu | 66 (argon, bn_nozzle, crucible_coated) | $103k / $22k | $134k / $53k | 0.457 / 0.700 | 5 / 7 |
| conventional | 1 | Al | 534 (argon, cc_plate) | $46k / $5k | $62k / $21k | 0.560 / 0.679 | 111 / 123 |
| conventional | 1 | Cu | 656 (argon, bn_nozzle, cc_plate, crucible_coated) | $93k / $23k | $143k / $66k | 0.552 / 0.551 | 5 / 8 |

## 7. The five-year runs, read at 2, 3 and 5 years

Best new alloy (utility) and new alloys tested by each readout; the decade question's first day within 5, 2 and 1 % of the oracle's best (none: not within five years); the lab's money at five years.

| Lab | Seed | Campaign | Best new at 2 / 3 / 5 y | New alloys at 2 / 3 / 5 y | Day within 5 / 2 / 1 % | Lab's money at 5 y |
|---|---|---|---|---|---|---|
| automated | 0 | Al | 0.745 / 0.751 / 0.761 | 675 / 1024 / 1785 | - / - / - | $7,132k |
| automated | 0 | Cu | 0.720 / 0.731 / 0.731 | 286 / 565 / 1127 | 598 / - / - | $7,132k |
| automated | 1 | Al | 0.772 / 0.772 / 0.775 | 675 / 1065 / 1798 | - / - / - | $7,232k |
| automated | 1 | Cu | 0.767 / 0.767 / 0.767 | 335 / 619 / 1188 | 372 / 499 / 499 | $7,232k |
| conventional | 0 | Al | 0.744 / 0.744 / 0.744 | 123 / 188 / 313 | - / - / - | $652k |
| conventional | 0 | Cu | 0.700 / 0.700 / 0.715 | 7 / 10 / 19 | - / - / - | $652k |
| conventional | 1 | Al | 0.679 / 0.679 / 0.679 | 123 / 190 / 340 | - / - / - | $649k |
| conventional | 1 | Cu | 0.551 / 0.618 / 0.644 | 8 / 11 / 20 | - / - / - | $649k |

## 8. CPU

The pilot's own CPU seconds on an EPYC 7763 runner (4 vCPU, two runs at a time), about 2.1 times a 9V45's for the same code (`../batch.md`). Round 6d's two-year run of seed 0 on the same runner is `../r6e/identity_<lab>.json`'s (round 6d's engine; also two at a time).

* automated: two years 173 CPU s (median of the seeds), without `cold` 153 (1.13 with it), with the consumables allowed to run out 161; five years 818 (4.72 times two years), with round 6d's sizing 805; seed 0's two years against round 6d's engine on the same runner: 1.16
* conventional: two years 48 CPU s (median of the seeds), without `cold` 47 (1.02 with it), with the consumables allowed to run out 45; five years 136 (2.81 times two years), with round 6d's sizing 135; seed 0's two years against round 6d's engine on the same runner: 1.02

## In one line

* Waits: none: no metal or consumable waited in either lab at 2, 3 or 5 years with either sizing
* Prefix identity: 4 of 4 lab-seed pairs equal
* automated Al: sizing the consumables from the lab's own use changes what they cost by $-181k by five years (median of the seeds; $-166k by 2 y, $-192k by 3 y)
* automated Cu: sizing the consumables from the lab's own use changes what they cost by $-449k by five years (median of the seeds; $-486k by 2 y, $-394k by 3 y)
* conventional Al: sizing the consumables from the lab's own use changes what they cost by $-9k by five years (median of the seeds; $-7k by 2 y, $-15k by 3 y)
* conventional Cu: sizing the consumables from the lab's own use changes what they cost by $-68k by five years (median of the seeds; $-82k by 2 y, $-54k by 3 y)
