# Fire blankets, burn first aid and hot work near molten metal (#463, for #303 and PR #318)

What the vertical lab in [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318) needs for burns: where
fire blankets and burn kits go, how burns are cooled with water in a lab whose aluminium powder must never meet water,
what hot parts are set down on, and whether maintenance needs a hot-work permit. It is one of a set of issues opened
together ([#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452) to
[#467](https://github.com/vertical-cloud-lab/byu-vcl/issues/467)) that will be combined later, so it stays on its own
topic and points to the others:

- eyewash, safety showers, extinguishers, PPE and gowning: [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)
  (molten-metal clothing and face shields included);
- hydrogen from wet powder: [#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464);
- hand-wash sinks: [#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462);
- lockout/tagout: [#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455);
- working at height on the 34 ft Shuttles: [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456).

Physical items are listed in [`placements/fire-blanket-burn-kit.tsv`](placements/fire-blanket-burn-kit.tsv) with #318's
scene coordinates (mm, `setup_lab.py`'s floor: x along the aisle, the north row's fronts at y -1562, the south row's at
-6238); the combining step adds the props. The walks below are from
[`burn_cooling_walks.py`](burn_cooling_walks.py). Public pages were read on 2026-12-01. **Nothing was ordered and nobody
was contacted.** This is planning, not legal, medical or engineering advice: the fire marshal, a safety professional
and the lab's first-aid trainer would settle each point.

**Building assumptions** (from #343): about 36 ft clear, so the Shuttles are the 10.5 m units and top out around 34 ft
([`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md)'s height table);
floor options of 3,000 to 10,000 ft²
([`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).

## Short answer

- **Seven stations get hot enough to burn badly:** the rePowder's melt, the two Shuttle openings (tray F's 650 °C
  furnace and water quench, the printers, the reflow oven), the Aconity MIDI, the MX-Lab DED and, with the scale-up,
  the EOS M 400-4 and the Meltio cell. Maintenance adds welding, cutting, grinding and brazing anywhere.
- **A fire blanket and a hydrogel burn kit at each,** hung on the Class D post #318 already stands there
  (`out/safety.json`), so each station has one fire point: four posts for round 11 (the Shuttles share one), six with
  the EOS and the Meltio cell (one new post).
- **The water conflict, resolved by place and by order.** Water on the *person* is fine: the powder's own SDS says to wash
  skin with soap and water. Water on *powder, a metal fire or molten metal* is not. So:
  - **at the hot work:** sealed gel dressings only, no free water;
  - **water in one place:** a cold-water hand spray on the fume hood's shower, which #318 already put on the side away
    from the powder. It is 2.3-2.8 m from the DED and 4.5 m or more from every other powder machine, and **4.3-11.7 m
    (under 10 s) from every hot station**;
  - **in this order:** put out burning clothing (stop, drop and roll, the blanket), walk out of the powder area, brush
    powder off dry, then cool for 20 minutes.
- **Heat-resistant landing plates** (steel on a steel stand) where a person sets down a hot crucible, build plate or
  part: the rePowder, the Aconity, the DED, the EOS and the Meltio cell. Never bare concrete under molten metal.
- **Yes, maintenance needs a hot-work permit system.** `facility/zoning-and-safety.md` already lists hot-work permits
  among the powder's ignition controls; the fire code (IFC chapter 35), NFPA 51B, OSHA 1910.252 and NFPA 484 say how.
  **On #318's floor no spot is 35 ft from every machine that holds powder** (the farthest is 9.9 m), so hot work on the
  floor means closing up and cleaning around the powder first. Better: take the part to a designated hot-work area (a
  walled workshop in 6,000 ft² or more; on campus for 3,000 ft²) or use cold methods.
- **About $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up,** mostly the burn kits, the cooling point's
  plumbing and the welding blankets. Upkeep is a few minutes a month, added to the Class D units' monthly check, and dressings replaced on expiry.

## 1. What's already settled

| Settled | Where |
| --- | --- |
| **Hot-work permits** are one of the powder's ignition controls | [`facility/zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion), from IFC chapter 22, the SDS and AA F-1 pp. 4, 6 |
| **No water, CO₂ or Halon on powder;** Class D units and dry sand | the same §3, and the [AlSi10Mg SDS](../../AlSi10Mg-sds-from-heegermaterials%20%5Bnot%20MSE%20supplies%5D.pdf) §5.2: "Do not use water (explosion hazard)" |
| **No water piping over powder;** sieves washed in IPA; no powder down a drain | §3 "Water and aluminium make hydrogen"; [`facility/needs.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#4-water-and-other-liquids) |
| **Water under molten metal flashes to steam:** chilled-water lines and fittings kept away from the melts, with leak detection | §3 "Lasers, heat and molten metal" |
| **The printers' Class 4 lasers** need a laser-controlled area and a laser safety officer when opened | §2 and §3 |
| **The skin first aid for the powder** is soap and water; never compressed air on skin or clothing | the SDS §4.2 and §8 |
| **Where every Class D unit stands,** chosen by a search that clears every dock, lane and turning circle | [`notes/safety.md`](../notes/safety.md), `out/safety.json` |
| **A G1902 shower and eyewash at the fume hood,** "west of the hood ... the side away from the DED's powder", with a floor drain | [`notes/safety.md`](../notes/safety.md#an-eyewash-and-drench-shower-at-each-hood), `out/safety_other.json` |
| **Tray F's heat treatment:** a Nabertherm NAT 15/65 (650 °C), a T6 at 530 °C, a water quench in a 7.5 L tank with a lift basket, the rack handled with 300 mm tongs on the MiR | [`README.md`](../README.md), chapter 5; [`facility/needs.md` §4](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#4-water-and-other-liquids) |
| **The atomizer cools before anyone opens it:** about 400 °C before air, about 100 °C before a person shuts off water and air | [`notes/atomizer_automation.md`](../notes/atomizer_automation.md#cooldown-and-shut-down-dal-sop-cooldown-and-shut-down) |
| **One person on the weekday day shift** | [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md) |

So this doc adds only the blankets, the kits, the cooling point, the landing plates and the permit system.

## 2. Where the heat is

| Station | What's hot | Powder there? | When a person meets it | Scene (x, y) |
| --- | --- | --- | --- | --- |
| **rePowder** (floor) | The induction melt: about 100 g, held at about 750-800 °C for the Al-Si alloys and hotter for Cu-10Ni (copper melts at 1,085 °C); a 10 kW coil; the crucible, its nut and the slag after a run ([`notes/alloy_atomize.md`](../notes/alloy_atomize.md)) | **Yes**, the finest in the lab | The arms do the runs; a person does the yearly work, faults, and anything the checks stop on | fire point (-5150, -1400) |
| **Shuttle 1's opening** | Tray F: the 650 °C furnace, the 530 °C rack and the quench's steam; tray C: the H2D's and A1 mini's hot ends and beds | Yes, in the same unit: tray B's dosing, tray E's particle sizing | Service at the opening, a dropped specimen, clearing a jam | post (1750, -1150) |
| **Shuttle 2's opening** | Tray I: two SnowPods (desktop LPBF) opened for service; tray H: the T-962A reflow oven | **Yes**: the powder stores (trays N-Q) and tray I | Service at the opening | the same post |
| **Aconity MIDI** | A hot build plate and part; the laser, if opened in service | **Yes** | Taking out a build, service | post (5380, -1250) |
| **MX-Lab DED** | The substrate and deposit after a build; the laser | **Yes** (powder-fed) | Taking out a part, service | post (4900, -6650) |
| **EOS M 400-4** (scale-up) | As the MIDI, larger | **Yes**, 100 kg | As the MIDI | post (-9450, -9550) |
| **Meltio cell** (scale-up) | Laser-melted wire; the part and substrate | No: wire | Taking out a part, service | new post, placeholder (7100, -9600) |
| Instron 68FM-100 | The 3119-608 chamber: specimens pulled at 200 °C | No | Clearing a test | (contact burns only) |
| **Maintenance hot work** | Welding, cutting, grinding, brazing, soldering | Anywhere | Repairs | §6 |

Not hot: the wire EDM (it cuts under deionised water), the glovebox, packaging and sieving.

## 3. Fire blankets and burn kits at each hot station

**What a fire blanket is for here: a person whose clothing is on fire.** Molten metal or a hot part sets clothing
alight; the person stops, drops and rolls, and someone smothers the flames with the blanket. Stocking one is not
required by any rule found (§7); it is recommended practice. Three points for training and the sign:
- **Get the person on the floor first.** Wrapping someone standing funnels the flames up to the face.
- **Not for metal or powder fires.** Those are the Class D unit's and the sand's, on the same post.
- **Not the shower in a powder area.** Elsewhere in a lab the drench shower puts out burning clothing; #318 has no
  shower near powder, and shouldn't, so the blanket does that job at the hot stations.

**What the burn kit is: sealed hydrogel dressings and nothing that spills.** Gel dressings cool and cover a burn when
running water isn't at hand; first-aid bodies rank them below running water (§4). The kit at each station holds gel
dressings in hand, arm and face sizes, a burn sheet, non-adherent pads, gloves, and the card in §4. The larger burn
station at the cooling point adds cling film and a foil blanket (cooling a big burn chills the person).

**Where: on the station's Class D post.** #318 placed each post outside its station's own powder area, seen from the
aisle and clear of every dock and lane ([`notes/safety.md`](../notes/safety.md#where-each-unit-stands-a-search-not-a-guess)).
Hanging the blanket and the kit on its side faces, above the B570, gives one fire point per station, which is what
people will remember. The faces have 184-619 mm to the nearest machine (the TSV gives each); the combining step
re-runs `places_check` with them on.

| Post | Covers | Blanket | Burn kit |
| --- | --- | --- | --- |
| rePowder, (-5150, -1400) | the melt and the crucible | west face | east face |
| Between the Shuttles, (1750, -1150) | trays F, C, H and I at either opening (1.9-2.0 m) | east face | west face |
| Aconity, (5380, -1250) | the MIDI and Shuttle 2 | east face | west face |
| DED, (4900, -6650) | the DED | east face | west face |
| EOS, (-9450, -9550), scale-up | the EOS | east face | west face |
| **New:** Meltio cell, placeholder (7100, -9600), scale-up | the cell, which has no Class D unit (wire, not powder) | on the post | on the post |

**One person per shift** ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md))
means the kit has to work for the injured person alone: dressings that open one-handed, the card in pictures, and the
cooling point close enough to walk to. Who is alerted, and how, is left to the lone-worker decision, which is not part
of this set.

## 4. Water for burns, no water near powder or molten metal

**The two rules collide only if they share a place.** Burns want cool running water, soon and for a long time (§7):
20 minutes in the British, Australian and international burn societies' guidance. Aluminium powder wants none: it makes
hydrogen with water (H261), water spreads a metal fire (SDS §5.2; AA F-1 p. 7), and water under molten metal flashes to
steam (zoning §3). But the powder's own first aid for skin is soap and water (SDS §4.2): water on a person is fine. The
hazard is water reaching powder, a metal fire or a melt. So keep the water in one place away from them, and keep the
order:

1. **Stop the burning.** Stop, drop and roll; the fire blanket. Never water on burning metal or powder.
2. **Leave the powder area and the hot work.** Walk to the cooling point. A gel dressing is for the walk only if it is
   long or help is slow; it doesn't replace the water.
3. **Brush powder off dry,** never with compressed air (SDS §8). Take off contaminated clothing, rings and watches,
   but not anything stuck to the burn.
4. **Cool the burn under running water for 20 minutes.** Not ice. Keep the rest of the person warm.
5. **Cover it** loosely with cling film or a non-adherent pad, and get medical care as the card says (§7).

**The cooling point: a cold-water hand spray on the fume hood's shower** (its G1902's column at (450, -7300),
`out/safety_other.json`):
- **It is already the farthest water from the powder.** #318 put this shower "west of the hood ... the side away from
  the DED's powder", with a floor drain. Straight-line, it is 2.3 m (its floor square) to 2.8 m (its column) from the
  DED's machine (its powder is in its six hoppers), and 4.5 m or more from every other machine that holds powder
  (`burn_cooling_walks.py`).
- **It is close to every hot station** (walks round the machines grown 250 mm, the Class D walks' rules):

  | From | Walk | At 1.2 m/s |
  | --- | --- | --- |
  | MX-Lab DED | 4.3 m (14 ft) | 4 s |
  | Shuttle 1's opening (tray F) | 5.4 m (18 ft) | 4 s |
  | rePowder | 6.4 m (21 ft) | 5 s |
  | Shuttle 2's opening (tray I) | 6.4 m (21 ft) | 5 s |
  | Instron 68FM-100 | 7.3 m (24 ft) | 6 s |
  | Aconity MIDI | 8.9 m (29 ft) | 7 s |
  | EOS M 400-4 (scale-up) | 10.9 m (36 ft) | 9 s |
  | Meltio cell (scale-up; its door not modelled) | 11.7 m (38 ft) | 10 s |

- **A hand spray, not the drench.** The drench is 20 gpm for the whole body, and its mixing valve holds 85 °F
  (`notes/safety.md`), tepid for a 15-minute eyewash but warmer than burn guidance asks. A hand spray on its own **cold**
  feed, teed off before the mixing valve, aims cool water at the burn alone, and drains to the same floor drain. Add a
  folding stool and the burn station cabinet on the column, both out of the 32 in spray square.
- **The water stays on the clean side.** The spray reaches no machine; the drain takes it, not the floor towards the
  DED. #464 should count this drain among its wet places.

**What doesn't change:** the only open water at a hot station stays tray F's quench tank, on a tray with no powder.
No wet cloths, spray bottles or water to cool hot parts at any powder station: hot parts cool on the landing plates (§5).

**If the 6,000 or 10,000 ft² building has a powder room,** its kit and blanket go outside its door, and the cooling
point stays outside the room, as here.

## 5. Heat-resistant surfaces, welding blankets and screens

**Landing plates where a person sets down something hot.** The arms set their own hot parts down on fixtures (the
tongs on the MiR, the plate pocket on its cabinet); people need a place too, when they take out a build or a crucible
by hand. A steel plate on a steel stand (or a steel bench top), with a HOT sign, at the rePowder, the Aconity, the DED,
the EOS and the Meltio cell. Three rules from foundry practice (§7):
- **Never bare concrete under molten metal or a crucible**: the water in concrete flashes to steam and the surface
  spalls.
- **Tools that touch molten metal are dry and preheated.**
- **Nothing wet near the melt** (zoning §3's chilled-water rule, said again).

**Welding blankets and screens for maintenance hot work,** stored in the workshop or plant room: blankets to cover what
can't move (the Shuttles' fronts, the cable tray, the floor plates) and screens to fence sparks in. Use ones approved to
FM 4950 (§7).

**Lasers.** An open Class 4 beam also burns skin. The laser-controlled area and the laser safety officer are already
settled (zoning §2); the burn kit at the printer covers the first aid, and an eye exposure goes to an ophthalmologist.

## 6. Hot work in maintenance: yes, a permit system

**Is one needed?** Yes. Hot work under the fire code is welding, cutting, brazing, soldering, grinding, thermal
spraying, pipe thawing and similar work (IFC chapter 2), and it needs a permit (IFC chapter 35, NFPA 51B; OSHA
1910.252(a)(2)(iv) asks for authorization, "preferably in the form of a written permit"). Combustible metal areas add
their own rules (NFPA 484, now NFPA 660). The lab's own processes, the melt, the furnace and the printers, are process
equipment under their own SOPs and the machines' rules, not permit-by-permit hot work.

**Why it matters more here than in most labs:**
- **No spot on #318's floor is 35 ft (10.7 m) from every machine that holds powder.** The farthest is 9.9 m, in the
  south-east corner (without the EOS, 3.7 m² in the south-west corner clears it). So any hot work on the floor itself
  falls inside the 35 ft that NFPA 51B and OSHA want cleared or covered.
- **3,000 ft² is too small for a hot-work area.** At 74 × 41 ft, a 35 ft circle from the middle of the floor reaches to
  within 2 ft of both end walls.
- **34 ft Shuttles.** Sparks from work at height fall into the whole aisle and through tray openings. NFPA 51B's 35 ft
  is a minimum; for elevated work an NFPA staff engineer has written of hot-work residue travelling more than 100 ft
  ([NFPA Journal, May/June 2017](https://nxtbook.com/nxtbooks/nfpa/journal_20170506/index.php?startid=45), snippet).
- **OSHA bars cutting and welding where combustible dust can make an explosive atmosphere** (1910.252(a)(2)(vi)(C)).

**The program (a written procedure, NFPA 51B's shape):**
1. **Avoid it first.** Bolted, press-fit or crimped joints instead of brazed or welded ones, for the chilled-water and
   gas lines too; take the part out to a designated area.
2. **A designated hot-work area** where it can be done without a permit each time: a walled, noncombustible workshop
   room with a closed door and no powder, in the 6,000 or 10,000 ft² building; for 3,000 ft², the campus shop.
3. **Anywhere else, a permit for each job,** signed by a trained permit-authorizing person after looking at the site:
   - powder processes stopped, open powder sealed and taken out of the 35 ft, the area cleaned to no visible dust
     (zoning §3's 1/32 in limit is the floor, not the target), the dust collector stopped;
   - combustibles moved 35 ft away or covered with FM 4950 blankets; floor openings, the Shuttles' openings and the
     tray docks closed;
   - the robots parked and locked out ([#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455));
   - sprinklers and the fire alarm in service; any detector covered for the work is on an impairment procedure, and the
     Shuttles' gas suppression is not locked out for hot work without the fire marshal's agreement;
   - a fire watch with a Class D unit (and the ABC unit away from powder) during the work and for the time the code
     says after it (§7), then a check later;
   - the permit posted, then kept with the job's record.
4. **Never** in the powder room, during a melt, a print or a powder transfer, or on a Shuttle that holds powder trays
   unless those trays are moved to another unit first (13 units under 36 ft make that possible).
5. **Training** for whoever authorizes permits, does the work or watches; contractors work under the lab's permit.

## 7. Items, rules and costs

Counts are for round 11 (in a 3,000 ft² building), then with the EOS and the Meltio cell (6,000 ft² and up). The
13 shorter Shuttles of the 10,000 ft² option add trays, not hot stations. Prices were read on 2026-12-01; "ours" is an
estimate.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
| --- | --- | --- | --- | --- | --- |
| **Fire blanket,** wool, about 66 × 90 in, quick-release pouch | **Recommended.** No rule requiring one was found; MIT EHS calls them "no longer required in a laboratory" and prefers a shower within 5 ft, else stop, drop and roll ([MIT](https://ehs.mit.edu/fire-safety/)). Here no shower may stand by the powder, so the blanket takes that job. Used on a person lying down ([UMCES](https://support.al.umces.edu/safety/fire-safety/fire-safety-equipment/fire-blankets/)) | 4; 6 | each hot station's Class D post; a new post at the Meltio cell | $110 each ([Uline S-18904](https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket)); $440; $660 | a look in the Class D units' monthly round; replace after use |
| **Hydrogel burn kit,** small (12 × 16 in face mask, 4 × 16 and 4 × 4 in dressings, gauze, card) | **Recommended,** on top of the first-aid supplies **OSHA 1910.151(b) requires** "readily available"; ANSI/ISEA Z308.1-2021 Class B holds only two 4 × 4 in gel dressings ([UNMC's summary](https://www.unmc.edu/ehs/_documents/occ_health/first_aid_kit_guideline.pdf)) | 4; 6 | the same posts | $116.49 each ([Water-Jel 86401, Webstaurant](https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html)); $466; $699 | monthly look; replace dressings at expiry, 5 years from manufacture ([Saftgard](https://www.saftgard.com/products/water-jel-b0404-60-burn-dressing-b0404-60)): about $100-140 a year |
| **Burn-cooling hand spray** on its own cold feed, with a vacuum breaker | **Recommended:** burn first aid is cool running water for 20 minutes (§8 sources). Not an ANSI Z358.1 device; the shower it sits on is #452's | 1 | the fume hood's shower column, (450, -7300) | $246.97 list ([Guardian G5025](https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html)), plus a plumber's tee before the mixing valve: $500-1,500 (ours) | run it with the shower's weekly activation (ANSI Z358.1, `notes/safety.md`): a minute |
| **Burn station:** a metal wall cabinet of hydrogel dressings (six 4 × 4, three 8 × 8, one 12 × 12 in) and gel, plus a large kit with a 36 × 30 in burn wrap; cling film, foil blanket, the card | **Recommended** (as above) | 1 + 1 | beside the hand spray, out of the 32 in spray square | $253.93 ([First Aid Supplies Online, 20 IND 01](https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/)) + $236.49 ([Water-Jel 86601](https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html)) | monthly look; restock after use; dressings at expiry |
| **General first-aid cabinet,** ANSI Z308.1 Class B | **Required in substance:** OSHA 1910.151(b) asks for adequate supplies; Appendix A points to ANSI Z308.1. Listed here because no other issue in the set covers it; the combining step may move it | 1 | at the burn station | $186.99 ([First Aid Only 91338](https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html)) | monthly look; restock. Z308.1-2026 takes effect 2027-03-15 with the same burn items ([First Aid Supplies Online](https://firstaidsuppliesonline.com/new-ansi-standard)) |
| Folding stool | Recommended (20 minutes of cooling, for one person alone) | 1 | hung on the shower column | about $40 (ours) | none |
| **Landing plate:** four firebricks in a steel tray on a steel stand, HOT sign | **Recommended:** foundry practice, dry and never bare concrete under molten metal (§5) | 3; 5 | the rePowder, the Aconity and the DED; the EOS and the Meltio cell | $70.03 per 4 bricks delivered ([Sheffield Pottery](https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs)), the tray and stand about $150 (ours): about $660; $1,100 | keep dry; replace cracked bricks |
| Signs: FIRE BLANKET - NOT FOR METAL FIRES; BURNS - COOL AT THE SHOWER, 20 MIN | Recommended | 8; 12 | on each blanket and kit | about $20 each (ours) | none |
| New post at the Meltio cell (as `notes/safety.md`'s) | Recommended | 0; 1 | placeholder (7100, -9600) | about $150 (`notes/safety.md`'s estimate) | none |
| **FM 4950 welding blankets,** 6 × 8 ft silica, and one pad for under the work | **Required whenever hot work can't move combustibles 35 ft:** OSHA 1910.252(a)(2)(vii) asks for "flameproofed covers"; NFPA 51B and FM 4950 classes (pad, blanket, curtain) ([FM 4950](https://www.fmapprovals.com/-/media/Feature/Approval-Standards/4950-pdf.pdf)) | 4 + 1 | the workshop or plant room; on campus for 3,000 ft² | $101.83 each ([Tillman 594B68, Airgas](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68)) + $114 ([Auburn AS3600 pad](https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets)): about $520 | inspect before each use; replace when holed |
| **FM 4950 welding screens,** 6 × 8 ft with frame | As above (curtain class, vertical only) | 2 | as above | $175.87 each ([Tillman 6031068, Airgas](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068)): $352 | as above |
| **Hot-work program:** written procedure, permit forms, a designated area | **Required:** IFC chapter 35, NFPA 51B, OSHA 1910.252(a)(2)(iv), NFPA 484; `facility/zoning-and-safety.md` §3 already lists it | 1 | the workshop (6,000 ft² and up), the campus shop (3,000 ft²) | staff time: a day or two to write (ours) | 15-30 minutes per permit, plus the fire watch's time; a yearly review |
| **First-aid training** for whoever is on shift | **Required** where no clinic is near: OSHA 1910.151(b), "a person or persons shall be adequately trained to render first aid" | 2 people | | about $102-107 each ([Red Cross Adult First Aid/CPR/AED, blended](https://www.redcross.org/take-a-class/classes/adult-first-aid%2Fcpr%2Faed-bl/LP-00016200.html)) | renew every 2 years |

**Total: about $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up,** of which $500-1,500 is the plumbing for
the hand spray (ours, not quoted). Gel-soaked alternatives exist (a Water-Jel Fire Blanket Plus, wool in gel, $199.95
at [Darley](https://shop.darley.com/product/waterjel-fire-blanket/01t2E00000QZci5QAD)), but they put water on the scene:
at most for the Meltio cell or the workshop, never at a powder station.

## 8. Questions for a safety professional or the fire marshal

1. **The permit.** Does the city want a hot-work permit per job, or will it issue the site a hot-work program permit so
   the lab signs its own? Who in a lab this size may authorize permits?
2. **Hot work in a powder building.** Is in-place hot work allowed at all while combustible metal powder is in the
   building, and on what terms: how clean, how far the powder goes, whether the dust collector and the Shuttles' gas
   suppression and aspirating detection may be impaired for the work, and under what procedure?
3. **At height.** For work on or above the 34 ft Shuttles, how far beyond 35 ft should the cleared area reach, and must
   powder trays leave a unit before anyone works on it?
4. **Process heat.** Are the induction melt, the 650 °C furnace and its water quench, and the laser printers process
   equipment under their own rules (NFPA 86 for the furnace?), or part of the hot-work program?
5. **Fire blankets.** Wanted at the melt and the printers at all, or is stop, drop and roll with the right clothing
   (#452) preferred? Wool or fibreglass, and to which standard?
6. **Water.** Is a cold, untempered hand spray acceptable on an ANSI Z358.1 shower's supply? Is 2.3-2.8 m from the DED
   far enough for the one water outlet near hot work, or should it move? Any concern with gel dressings (mostly water)
   kept at the powder stations?
7. **First aid with one person per shift.** How many people need first-aid training, which kit class (ANSI Z308.1 A or
   B) per station, and does a fire watch mean hot work always needs two people?
8. **A melt that gets out.** For a breach of the rePowder's chamber or a dropped crucible, is a dry-sand tray under the
   chamber door wanted, and are the rePowder's bonded floor plates an acceptable surface for molten metal?

## Sources

TODO
