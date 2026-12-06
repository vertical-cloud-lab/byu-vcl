# Unit heights in the safety docs, rechecked against the model (2026-12-01)

Several child PRs took 10.5 m (about 34 ft) Shuttles from the 36 ft row of PR #344's height table
([`facility/sites.md` @ 13e3002](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/sites.md#height-is-a-variable-not-a-cut-off):
"36 ft | 13 × 10.5 m"). That row is PR #344's 352-tray array. The same section says "The lab floor's own two Shuttles
are 3.95 m". The model has drawn them at 9.15 m since round 14.

**The facts used:**
- **The units:** `vlm.UNIT_H = 9150.0` mm (30 ft 0.2 in). The drive bay runs from `Z_TOP_IN` 8,890 mm to 9,150 mm.
- **The building:** `setup_lab.Z_CEIL = 10970.0` mm (36 ft, PR #344's high bay), with the LED high-bays at z 10,200 mm.
- **The gap:** 10,970 − 9,150 = 1,820 mm (6.0 ft) from a unit's roof to the roof steel. The lights' undersides are
  975 mm above a unit's roof.
- **Sprinklers:** [`kardex_height.md`](../../notes/kardex_height.md) says a 9.15 m unit needs "31.5 ft to the sprinkler
  deflectors under NFPA 13's 18 in, or 33.0 ft under ESFR's 36 in (PR #344's clearances). That fits PR #344's 36 ft
  buildings."
- **Trays:** PR #344's slot rule gives 48 trays in two units at 9.2 m, against 58 at 10.5 m
  ([`small-high-bay.md` @ a8c4d41](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#what-the-high-ceiling-buys-in-a-small-building)).
  The model's own plan uses 18 slots and leaves 21.4 m of column free (`notes/tray_plan.md`).

Every doc changed below also carries a dated line: "Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles
under a 36 ft (10.97 m) clear roof: …". Line numbers are after the edit. "Ours" means our arithmetic.

## What changed

| File | Line / section | Old → new | Consequence |
|---|---|---|---|
| `working-at-height.md` | title (1) | "34 ft VLMs" → "30 ft VLMs" | none |
| `working-at-height.md` | The building this assumes (18-36) | 10.5 m (34.4 ft) units, "the model is a step behind" → the model's 9.15 m units. They need 31.5 ft (NFPA 13) or 33 ft (ESFR); 1.82 m to the roof steel. 10.5 m kept only as PR #344's array height. "Two such units, holding 58 trays" → about 48 (PR #344's 9.2 m row) | The doc now follows the model |
| `working-at-height.md` | Short answer 1 (40-41); §2 item 2 (143-144); §3 last paragraph (169-176) | "18-20 in below the sprinkler deflectors: no room to kneel, no platform fits" → 1.82 m (6.0 ft) to the roof steel. That is room to kneel, but the roof is an unprotected edge 30 ft up with no rated anchor. A 32 ft scissor's deck stands 0.63 m above a unit's roof (9.78 − 9.15 m, ours), and the booms reach only 12-14 ft up and over | **Conclusion unchanged** (nobody on a unit's roof; nothing serviceable over the middle of a unit), on new grounds |
| `working-at-height.md` | §2, Kardex and Modula (88-90) | "A 10.5 m unit is standard for both" → 9.15 m. Modula's 200 mm steps give 9,100 or 9,300 mm (ours) | none |
| `working-at-height.md` | §2 item 1 (136); §7 cost row (387) | "on a 10.5 m unit" → "on a 9.15 m unit" | none |
| `working-at-height.md` | §4 Scissor or boom (185-187) | added: a unit's top at 30 ft is below the lights (10.2 m) and the roof steel (10.97 m), so the roof items set the lift class | **Lift class unchanged:** 32 ft electric scissor (working height 38 ft); boom unchanged; rental cost unchanged |
| `working-at-height.md` | §5 table, inside a Shuttle (255) | "up to about 10 m" → "up to about 9 m (the drive bay at 8.89-9.15 m)" | still over 24 ft, so the ladder-safety rule still applies |
| `working-at-height.md` | §8 fire marshal Q1 (406-407), Q2 (410-412) | "a head 18-20 in over a unit's roof" → "over the middle of a unit's roof, up to 1.82 m above it". ESFR: the 9.15 m units meet 36 in either way; the 10.05 or 10.45 m choice is now only PR #344's array's | One question narrowed |
| `exhausted-enclosures-combitac-exhaust.md` | Building assumptions (16-19), dated line (24-27) | "the Shuttles are 10.5 m (34 ft) units, 13 of them" → the model's 9.15 m units; 13 × 10.5 m named as PR #344's array | none |
| `exhausted-enclosures-combitac-exhaust.md` | Short answer "Down, not up" (53-54); §6 "Why down" (216-219) | "the 18 in left belong to the sprinklers" → 1.82 m to the roof steel, so a header would fit. But its cleanouts and dampers would be 30 ft up, out of reach over the units | **Route unchanged** (down to a floor header); the reason is now reach and the collector, not sprinkler space |
| `exhausted-enclosures-combitac-exhaust.md` | §5 table, one branch (192) | "2.7 kPa with a 10 m drop (top slots of a 10.5 m unit)" → "2.5 kPa with a 9 m drop": 9.6 m at 144 Pa/m (1,385 Pa) + 1,161 Pa = 2,546 Pa. Same formula as `coupling.exhaust_line()` (`_duct`), recomputed by hand; it reproduces the JSON's 2,690 Pa for 10 m | worst branch −144 Pa |
| `exhausted-enclosures-combitac-exhaust.md` | §6 downcomers (213); §8 cost row (299) | "at most about 10 m each" / "up to 10 m each" → 9 m | Downcomer cost estimate (USD 1,000-2,000 each) left as is; it is a rough range |
| `exhausted-enclosures-combitac-exhaust.md` | §6 the fan (251-253); §8 fan row (304) | 5.9 kPa (24 in w.c.), 1.8 kW → **5.8 kPa (23 in w.c.), 1.7 kW**: 2,546 + 1,000 + 300 + 1,800 + 150 = 5,796 Pa; 0.178 m³/s × 5,796 Pa / 0.6 = 1.72 kW. Running cost USD 1,400 → **USD 1,350 a year** (1.72 kW × 8,760 h × USD 0.09) | **Small cost change** (about −USD 50 a year); the 3 kW blower stands. Fume fan: 895 → 876 Pa, still "0.9 kPa, 0.3 kW", no text change |
| `hydrogen-detection.md` | Building assumed (18-24) | "a Shuttle tops out around 34 ft: 10.5 m units" → the model's 9.15 m; 10.5 m named as PR #344's array | none; the volumes (78 m³, 4.3 m³) were already 9.15 m |
| `hydrogen-detection.md` | §4 Where, inside each Shuttle (227-230) | "about 9.0 m up, and about 10.3 m for 10.5 m units. The 0.5-1.8 m between …" → 9.0 m is inside the drive bay (8.89-9.15 m), 125 mm under the 25 mm roof panel, within the top 0.5 m §3 counts. The gap is 1.82 m | **Placement z 9,000 confirmed** for a 9,150 mm unit |
| `placements/hydrogen-detection.tsv` | row 9; row 11 | "over the 13 x 10.5 m array" → "over PR #344's 13 x 10.5 m array, at that array's own height"; "(vlm.UNIT_H 9150; about 10300 for a 10.5 m unit)" → "(vlm.UNIT_H 9150, drive bay 8890-9150; …)" | No coordinate changed: (0, 0, 9000) and (3630, 0, 9000) stand |
| `gas-cylinders.md` | Building assumptions (16-19) | 34 ft, 10.5 m → the model's 9.15 m; 10.5 m as PR #344's array | none |
| `gas-cylinders.md` | gas table, fire-suppression row (99) | "only the 50 ft array, or the 13 units of 10.5 m" → names it PR #344's array, at its own heights | none |
| `gas-cylinders.md` | §5 Inside a Shuttle (243-248) | 90 m³ → **78 m³** (2.78 × 3.07 × 9.15). Using the doc's O₂ = 20.9 % × e^(−V_gas/V_room): a full 8.2 m³ helium cylinder 19.1 % → **18.8 %**; a 2 m³ cylinder "above 20.4 %" → "about 20.4 %" (20.37 %); the limit for 19.5 % 6 m³ → **5.4 m³** (78 × ln(20.9/19.5)) | **The 2 m³ cylinder limit on tray M still holds**; no count or cost change |
| `gas-cylinders.md` | argon line (307, 309); fire-marshal Q5 (363) | "backs of the 10.5 m Shuttles", "a 34 ft Shuttle" → 9.15 m, 30 ft | none |
| `lockout-tagout.md` | Building assumed (20-31) | "At 10.5 m they hold up to 58 trays" → "at 9.15 m about 48 by PR #344's slot rule (its 9.2 m row; the model's plan uses 18 slots, 21.4 m free)"; the array row now says PR #344's, at its own height | No lockout point or count changes |
| `lockout-tagout.md` | Stored energy (58-59); energy table, gravity row (144) | "some 10 m up" → "nearly 9 m up (the column ends at 8.89 m)"; "about 10 m of travel at 10.5 m" → "about 8.6 m of travel at 9.15 m (0.3 to 8.89 m)" | none |
| `electrical-safety.md` | Building assumptions (21-25) | 34 ft, 10.5 m → the model's 9.15 m; 10.5 m as PR #344's array | none |
| `electrical-safety.md` | "With 9.15 m Shuttles" (256-258); question 8 (580) | drive bay "about 10.2-10.5 m up on a 10.5 m unit" → "about 8.9-9.15 m up on a 9.15 m unit (`vlm.Z_TOP_IN` 8,890 mm)" | still a lift's platform for its working space; no label count changes |
| `chemical-hygiene-plan.md` | The building assumed (24-37) | "top out at 10.5 m, about 34 ft"; "about four times the trays of #318's 3.95 m one" → 9.15 m, about 30 ft; "about three and a half times" (48 against 14 in two units, PR #344's slot rule at 9.2 m) | none; the plan doesn't depend on it |
| `cold-storage-and-food.md` | Building assumptions (20-23); 10,000 ft² row (246) | 34 ft, 10.5 m → 9.15 m; "the array is across the building, … 13 of 10.5 m" → "PR #344's array …, at its own heights" | none |
| `egress-and-emergency-info.md` | The building (22-26); sight lines (363); hazards on the door card (470) | 34 ft, 10.5 m → 9.15 m, 30 ft | none |
| `exposure-monitoring.md` | The building (14-17), dated line (20-21); task table, cleaning the high surfaces (219) | "34 ft, 13 units of 10.5 m" → the model's 9.15 m, 13 × 10.5 m named as PR #344's array; "the Shuttles' roofs at about 34 ft" → "about 30 ft (9.15 m)" | none |
| `fire-blanket-burn-kit.md` | sibling list (15); Building assumptions (24-31); 30 ft Shuttles bullet (239); question 3 (303) | 34 ft, 10.5 m → 9.15 m, 30 ft | none. NFPA 51B's 35 ft is a horizontal distance and was left |
| `flammable-corrosive-storage.md` | The building assumed (38-43); §6 code (331, 339-341); question 2 (405) | "13 Shuttles of 10.5 m topping out around 34 ft" → #318's two at 9.15 m (PR #344's array keeps 13 × 10.5 m); "34 ft of steel box", "34 ft Shuttles" → 30 ft; "A tray parked 30 ft up" → "near the top, about 28 ft up (under the drive bay at 8.89 m)" | none |
| `hand-wash-sinks.md` | Building assumed (14-18) | 10.5 m, 34 ft → 9.15 m, 30 ft | none |
| `powder-grounding-bonding.md` | Building assumptions (10-19); ground shoes (50); slot contacts row (166) | "10.5 m (34 ft) units, and two of them hold 58 trays" → 9.15 m, about 48 trays; "34 ft" → 30 ft; "up to 58 slots and 34 ft up" → "up to about 48 slots and 30 ft up" | none (that row's answer was already "no need") |
| `respiratory-protection.md` | Building assumptions (21-24), dated line (29-30); §1 (134); §5 table (348) | 34 ft, 10.5 m → 9.15 m, 30 ft; "the 50 ft or 34 ft array" → "PR #344's array: 8 units of 15.15 m, or 13 of 10.5 m under 36 ft" | none |
| `sharps-broken-glass.md` | Short answer (63); The building this assumes (73-80); what that changes (85-86); §5 (292); question 6 (371) | "10.5 m units" → 9.15 m; "two Shuttles hold 58 trays … against 14 at the drawn 3.95 m" → about 48 (PR #344's 9.2 m row) against 14 at the 3.95 m drawn before round 14 | none |
| `visitors.md` | The building assumed (14-20); sibling list (77); gallery (127, 172); control room row (214) | "10.5 m units, topping out around 34 ft" → 9.15 m, about 30 ft; "34 ft units" → 30 ft | none |
| `visitors.md` | How tall the glass has to be (132-136) | the nearer unit's top shows under a 9 ft head within 1.7 m of the glass → **2.1 m**; under a 10 ft head within 2.3 m → **2.7 m**. The doc's own geometry: glass x −13,000, Shuttle 1's west face x −1,415, 11.6 m out, 12.8 m on the slant from the glazing's south end; 1.14 × 11.6 / (7.55 − 1.14) = 2.1 m. It gives back 1.7 m for 10.5 m | **The 9 ft (2.74 m) glazing stands**, with more margin; no cost change |

## Found but left as they are

| File | Where | Why left |
|---|---|---|
| `cold-storage-and-food.md` 246, `gas-cylinders.md` 99, `lockout-tagout.md` 31, `respiratory-protection.md` 348, `working-at-height.md` 23-29 and 412, `placements/hydrogen-detection.tsv` 9, every header | "13 × 10.5 m" | PR #344's 13-unit array at its own height, now said plainly each time |
| `working-at-height.md` 328-329, 339, 397 | "work 9-11 m up", "a 1 kg spanner dropped from 10 m", "the platform 10 m up" | These are lift and roof work, not the units. A 32 ft scissor's deck reaches 9.78 m and the roof steel is 10.97 m, so 10 m and 9-11 m still fit. The 3 m drop zone stands |
| `working-at-height.md` §2 item 3; `placements/working-at-height.tsv` last row | "a row of thirteen units side by side"; "one per unit (2 or 13)" | Counts of PR #344's array, not heights |
| `hydrogen-detection.md`, `placements/hydrogen-detection.tsv` rows 2-7 | roof-deck heads at z 10,820 mm; "about 36 ft up" | Tied to the roof (150 mm under the steel at 10,970), not the units. Unchanged: they sit 1.67 m over a unit's roof |
| `placements/hydrogen-detection.tsv` row 22 | top vents at z 9,150 | Already the model's unit roof |
| `fire-blanket-burn-kit.md` 54-55, 226-254, 339 | "35 ft" | NFPA 51B and OSHA's horizontal clearance for hot work, not a height |
| `electrical-safety.md` 26, 63; `placements/electrical-safety.tsv` 11 | "drawn 9.15 m tall since round 14"; "a 36 ft array of 13 units would add 26 more" | Already right, or an array count |
| `exposure-monitoring.md` 349 | "13 in the 36 ft array" | An array count, no height |
| `placements/sharps-broken-glass.tsv` 11, 18; `placements/visitors.tsv` 18; `placements/electrical-safety.tsv` 16 | 10300, 10500, -10300, 10400 | Plan x or y coordinates, not heights |
| `electrical_plan.py`, `burn_cooling_walks.py` | `10.5` | SVG font sizes. Neither script holds a unit height. Not edited (out of scope) |
| `notes/point_of_use.md` | 7.4-10.3 m | Walking distances to extinguishers. No unit height found. Not edited (out of scope) |
| `coupling.py` `exhaust_line(riser_m=(4.0, 10.0))` and `out/coupling_exhaust.json` | the 10 m riser, 2,690 Pa, 5,940 Pa, 1.76 kW | **Not edited (outside `safety/`).** The exhaust doc now quotes the 9 m case and says the function's default is still 10 m. To match, change the default to `(4.0, 9.0)` and re-run `python3 coupling.py exhaust --no-render` |
| `facility/` on PR #344 | the 36 ft row "13 × 10.5 m"; "The lab floor's own two Shuttles are 3.95 m" | PR #344's own file, not on this branch. Its 3.95 m sentence is stale since round 14 |
