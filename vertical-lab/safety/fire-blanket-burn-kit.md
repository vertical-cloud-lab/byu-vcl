# Fire blankets, burn first aid and hot work near molten metal (#463, for #303 and PR #318)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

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
- working at height on the 30 ft Shuttles: [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456).

Physical items are listed in [`placements/fire-blanket-burn-kit.tsv`](placements/fire-blanket-burn-kit.tsv) with #318's
scene coordinates (mm, `setup_lab.py`'s floor: x along the aisle, the north row's fronts at y -1562, the south row's at
-6238); the combining step adds the props. The walks below are from
[`burn_cooling_walks.py`](burn_cooling_walks.py). Public pages were read on 2026-12-01. **Nothing was ordered and nobody
was contacted.** This is planning, not legal, medical or engineering advice: the fire marshal, a safety professional
and the lab's first-aid trainer would settle each point.

**Building assumptions** (from #343): about 36 ft clear, with the Shuttles at the model's 9.15 m, about 30 ft
([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m (the 10.5 m units in
[`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md)'s height table are
PR #344's 13-unit array at its own height);
floor options of 3,000 to 10,000 ft²
([`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
*Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* "34 ft" became
"30 ft" in four places. NFPA 51B's 35 ft is a horizontal distance and is unchanged.

## Short answer

- **Seven stations get hot enough to burn badly:** the rePowder's melt, the two Shuttle openings (tray F's 650 °C
  furnace and water quench, the printers, the reflow oven), the Aconity MIDI, the MX-Lab DED and, with the scale-up,
  the EOS M 400-4 and the Meltio cell. Maintenance adds welding, cutting, grinding and brazing anywhere.
- **A fire blanket and a hydrogel burn kit at each,** hung on the Class D post #318 already stands there
  (`out/safety.json`), so each station has one fire point: four posts for round 11 (the Shuttles share one), six with
  the EOS and the Meltio cell (one new post).
- **The water conflict, resolved by place and by order.** Water on the *person* is fine: the powder's own SDS says to
  wash skin with soap and water. Water on *powder, a metal fire or molten metal* is not. So:
  - **at the hot work:** sealed gel dressings only, no free water;
  - **water in one place:** a cold-water hand spray on the fume hood's shower, which #318 already put on the side away
    from the powder. It is 2.3-2.8 m from the DED and 4.5 m or more from every other powder machine, and **4.3-11.7 m
    (under 10 s) from every hot station**;
  - **in this order:** put out burning clothing (stop, drop and roll, the blanket), walk out of the powder area, brush
    powder off dry, then cool for 20 minutes.
- **Heat-resistant landing plates** (steel on a steel stand) where a person sets down a hot crucible, build plate or
  part: the rePowder, the Aconity, the DED, the EOS and the Meltio cell. Never bare concrete under molten metal.
- **Yes, maintenance needs a hot-work permit system.** `facility/zoning-and-safety.md` already lists hot-work permits
  among the powder's ignition controls; the fire code says how (IFC 2024 §105.5.25 and chapter 35), and near dust allows
  hot work "only in safe, designated areas" and never on operating equipment (§2203.4.3). NFPA 51B, OSHA 1910.252 and
  NFPA 484 add the 35 ft, the cleaning and the fire watch.
  **On #318's floor no spot is 35 ft from every machine that holds powder** (the farthest is 9.9 m), so hot work on the
  floor means closing up and cleaning around the powder first. Better: take the part to a designated hot-work area (a
  walled workshop in 6,000 ft² or more; on campus for 3,000 ft²) or use cold methods.
- **About $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up,** mostly the burn kits, the cooling point's
  plumbing and the welding blankets. Upkeep is a few minutes a month, added to the Class D units' monthly check, and
  dressings replaced on expiry.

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
alight; the person stops, drops and rolls, and someone smothers the flames with the blanket. No rule found requires
one, and MIT's EHS calls them "no longer required in a laboratory", preferring a shower within 5 ft; here no shower may
stand by the powder, so the blanket is recommended. EN 1869:2019 counts only blankets of at least 1.2 × 1.8 m as
suitable for a person (§7). Three points for training and the sign:
- **Get the person on the floor first.** Wrapping someone standing makes "a chimney" that drives the flames to the face
  (MIT, UMCES).
- **Not for metal or powder fires.** EN 1869's fire tests are cooking oil and heptane only; metal fires are the Class D
  unit's and the sand's, on the same post.
- **Not the shower in a powder area.** Elsewhere in a lab the drench shower puts out burning clothing; #318 has no
  shower near powder, and shouldn't, so the blanket does that job at the hot stations.

**What the burn kit is: sealed hydrogel dressings and nothing that spills.** Gel dressings cool and cover a burn when
running water isn't at hand, but they are "not as effective as cool running water" (ANZBA) and the evidence for them
"is limited" (British Burn Association). The kit at each station holds gel dressings in hand, arm and face sizes,
gauze, gloves and the card in §4. The larger burn station at the cooling point adds a 36 × 30 in burn wrap, cling film
and a foil blanket (cooling a big burn chills the person).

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

**The two rules collide only if they share a place.** Burns want cool running water, soon and for a long time: 20
minutes, within 3 hours (British Burn Association; ANZBA, best within the first hour); "cooled immediately,
preferably with clean running water", for 5 to 20 minutes (AHA and Red Cross, 2024); at least 10 and ideally 20, and
not over 40 for fear of hypothermia (Red Cross, 2019). Aluminium powder wants none: it makes hydrogen with water
(H261), water spreads a metal fire (SDS §5.2; AA F-1 p. 7), and water under molten metal flashes to steam (zoning
§3). But the powder's own first aid for skin is soap and water (SDS §4.2): water on a person is fine. The
hazard is water reaching powder, a metal fire or a melt. So keep the water in one place away from them, and keep the
order:

1. **Stop the burning.** Stop, drop and roll; the fire blanket. Never water on burning metal or powder.
2. **Leave the powder area and the hot work.** Walk to the cooling point. A gel dressing is for the walk only if it is
   long or help is slow; it doesn't replace the water.
3. **Brush powder off dry,** never with compressed air (SDS §8.2). Take off contaminated clothing, rings and watches,
   but leave molten or stuck clothing in place (BBA).
4. **Cool the burn under cool running water for 20 minutes.** No ice or iced water. Keep the rest of the person warm.
5. **Cover it** with loose strips of cling film (not round a limb, not on the face) or a non-adherent pad (BBA). Get
   medical care for a deep burn, or one larger than the person's palm, or on the face, hands, feet or genitals; call
   911 for smoke inhalation (AHA and Red Cross, 2024).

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
  (`notes/safety.md`): tepid for a 15-minute eyewash, but the guidance asks for cool tap water. A hand spray on its
  own **cold** feed, teed off before the mixing valve, aims cool water at the burn alone, and drains to the same floor
  drain. Add a folding stool and the burn station cabinet on the column, both out of the 32 in spray square.
- **The water stays on the clean side.** The spray reaches no powder machine; the drain takes it, not the floor
  towards the DED. #464 should count this drain among its wet places.

**What doesn't change:** the only open water at a hot station stays tray F's quench tank, on a tray with no powder.
No wet cloths, spray bottles or water to cool hot parts at any powder station: hot parts cool on the landing plates (§5).

**If the 6,000 or 10,000 ft² building has a powder room,** its kit and blanket go outside its door, and the cooling
point stays outside the room, as here.

## 5. Heat-resistant surfaces, welding blankets and screens

**Landing plates where a person sets down something hot.** The arms set their own hot parts down on fixtures (the
tongs on the MiR, the plate pocket on its cabinet); people need a place too, when they take out a build or a crucible
by hand. A steel plate on a steel stand (or a steel bench top), with a HOT sign, at the rePowder, the Aconity, the DED,
the EOS and the Meltio cell. Firebrick in a steel tray takes a 700 °C crucible; the 1,200 °F grade of calcium
silicate board doesn't. Three rules from molten-metal practice:
- **Nothing wet near the melt.** Water or wet scrap under molten metal is the classic cause of explosions
  ([HSE](https://www.hse.gov.uk/moltenmetals/safety-topics.htm);
  [ReMA](https://www.recycledmaterials.org/scrap-article/molten-aluminum-safety/)); zoning §3's chilled-water rule.
- **Tools and moulds that touch molten metal are dry and preheated** (the same sources).
- **Molten metal lands on dry sand, not bare concrete or steel:** casthouse reports list metal falling on bare concrete
  or steel floors among explosion causes (a 2025 ICSOBA paper, snippet). So the hot solid goes on the firebrick, and a
  spill under the rePowder's door would want a dry-sand tray (question 8).

**Welding blankets and screens for maintenance hot work,** stored in the workshop or plant room: blankets to cover what
can't move (the Shuttles' fronts, the cable tray, the floor plates) and screens to fence sparks in. FM 4950 approves
three classes: a **pad** goes directly under the work and takes molten metal, a **blanket** is for light to moderate
exposure laid flat, and a **curtain** hangs vertically only
([FM 4950](https://www.fmapprovals.com/-/media/Feature/Approval-Standards/4950-pdf.pdf)). Buy the class the job needs.

**Lasers.** An open Class 4 beam also burns skin. The laser-controlled area and the laser safety officer are already
settled (zoning §2); the burn kit at the printer covers the first aid, and an eye exposure goes to an ophthalmologist.

## 6. Hot work in maintenance: yes, a permit system

**Is one needed?** Yes.
- **The fire code.** Hot work is "cutting, welding, Thermit welding, brazing, soldering, grinding, thermal spraying,
  thawing pipe ... or any other similar activity" (IFC 2024 §202, as Utah adopts it). Portable hot-work equipment used
  inside a building needs an operational permit, and the fire code official may instead issue a **hot work program**
  permit under which the lab's own trained people issue permits (§105.5.25). Hot work goes only where designed or
  authorized for it, and needs the fire code official's approval where dust or an explosive atmosphere may be present
  (§3501.3). Near combustible dust: none "unless precautions have been taken", "only in safe, designated areas", and
  "prohibited on equipment that is operating" (§2203.4.3), with a NO WELDING sign (§2203.4.3.1).
- **OSHA.** An authorizing person inspects first and sets the precautions, "preferably in the form of a written
  permit" (1910.252(a)(2)(iv)); none where an explosive atmosphere "may develop in areas with an accumulation of
  combustible dusts" (1910.252(a)(2)(vi)(C)).
- **NFPA 51B and NFPA 484.** The permit-authorizing individual, the 35 ft, the fire watch; and for metal dust, the
  area "thoroughly cleaned of combustible dust prior to commencing any hot work", equipment holding dust shut down,
  shielded or cleaned, openings covered (NFPA 484-2022 first draft §8.5).
- **What isn't hot work here.** We'd treat the lab's own heat (the melt, the furnace, the printers) as process equipment
  under its SOPs, each enclosure a designated area. NFPA 51B-2019's scope names heat treating, though, so question 4
  asks.

**Why it matters more here than in most labs:**
- **No spot on #318's floor is 35 ft (10.7 m) from every machine that holds powder.** The farthest is 9.9 m, in the
  south-east corner (without the EOS, 3.7 m² in the south-west corner clears it). So any hot work on the floor itself
  falls inside the 35 ft that NFPA 51B and OSHA want cleared or covered.
- **3,000 ft² is too small for a hot-work area.** At 74 × 41 ft, a 35 ft circle from the middle of the floor reaches to
  within 2 ft of both end walls.
- **30 ft Shuttles.** Sparks from work at height fall into the whole aisle and through tray openings. NFPA 51B's 35 ft
  is a minimum; for elevated work an NFPA staff engineer has written of hot-work residue travelling more than 100 ft
  ([NFPA Journal, May/June 2017](https://nxtbook.com/nxtbooks/nfpa/journal_20170506/index.php?startid=45), snippet).
- **OSHA bars cutting and welding where combustible dust can make an explosive atmosphere** (1910.252(a)(2)(vi)(C)).

**The program (a written procedure, NFPA 51B's shape):**
1. **Avoid it first,** NFPA's "number one safety recommendation"
   ([fact sheet](https://content.nfpa.org/-/media/project/storefront/catalog/files/code-or-topic-fact-sheets/hotworkfactsheet2021.pdf)).
   Bolted, press-fit or crimped joints instead of brazed or welded ones, for the chilled-water and gas lines too; take
   the part out to a designated area.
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
   - a fire watch during the work and after it: at least 30 minutes by the fire code and OSHA (IFC §3504.2.1;
     1910.252(a)(2)(iii)(B)), 60 minutes by NFPA 51B-2019 (§5.6.1.1; the 2024 edition lets the permit's signer cut it
     to 30), then monitoring for up to 3 hours. **Take the 60 minutes** near powder. The watch carries the fire code's
     2-A:20-B:C unit (§3504.2.6) and a Class D unit, and knows which is for what;
   - the permit available to the fire code official during the work and for 48 hours after (§3503.3), then kept with
     the job's record.
4. **Never** in the powder room, during a melt, a print or a powder transfer, or on a Shuttle that holds powder trays
   unless those trays are moved to another unit first (13 units under 36 ft make that possible).
5. **Training** for whoever authorizes permits, does the work or watches; contractors work under the lab's permit.

## 7. Items, rules and costs

Counts are for round 11 (in a 3,000 ft² building), then with the EOS and the Meltio cell (6,000 ft² and up). The
13 shorter Shuttles of the 10,000 ft² option add trays, not hot stations. Prices were read on 2026-12-01; "ours" is an
estimate.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
| --- | --- | --- | --- | --- | --- |
| **Fire blanket,** wool, about 66 × 90 in, quick-release pouch | **Recommended.** No rule requiring one was found; MIT EHS calls them "no longer required in a laboratory" and prefers a shower within 5 ft, else stop, drop and roll ([MIT](https://ehs.mit.edu/fire-safety/)). Here no shower may stand by the powder, so the blanket takes that job. At least 1.2 × 1.8 m for a person (EN 1869:2019); used on a person lying down ([UMCES](https://support.al.umces.edu/safety/fire-safety/fire-safety-equipment/fire-blankets/)) | 4; 6 | each hot station's Class D post; a new post at the Meltio cell | $110 each ([Uline S-18904](https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket)); $440; $660 | a look in the Class D units' monthly round; replace after use, or at 5 years (MIT: flame retardancy "may be lost") |
| **Hydrogel burn kit,** small (12 × 16 in face mask, 4 × 16 and 4 × 4 in dressings, gauze, card) | **Recommended,** on top of the first-aid supplies **OSHA 1910.151(b) requires** "readily available"; ANSI/ISEA Z308.1-2021 Class B holds only two 4 × 4 in gel dressings ([UNMC's summary](https://www.unmc.edu/ehs/_documents/occ_health/first_aid_kit_guideline.pdf)) | 4; 6 | the same posts | $116.49 each ([Water-Jel 86401, Webstaurant](https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html)); $466; $699 | monthly look; replace dressings at expiry, 5 years from manufacture ([Saftgard](https://www.saftgard.com/products/water-jel-b0404-60-burn-dressing-b0404-60)): about $100-140 a year |
| **Burn-cooling hand spray** on its own cold feed, with a vacuum breaker | **Recommended:** burn first aid is cool running water for 20 minutes (BBA, ANZBA; 5-20 minutes, AHA and Red Cross 2024). Not an ANSI Z358.1 device; the shower it sits on is #452's | 1 | the fume hood's shower column, (450, -7300) | $246.97 list ([Guardian G5025](https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html)), plus a plumber's tee before the mixing valve: $500-1,500 (ours) | run it with the shower's weekly activation (ANSI Z358.1, `notes/safety.md`): a minute |
| **Burn station:** a metal wall cabinet of hydrogel dressings (six 4 × 4, three 8 × 8, one 12 × 12 in) and gel, plus a large kit with a 36 × 30 in burn wrap; cling film, foil blanket, the card | **Recommended** (as above) | 1 + 1 | beside the hand spray, out of the 32 in spray square | $253.93 ([First Aid Supplies Online, 20 IND 01](https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/)) + $236.49 ([Water-Jel 86601](https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html)) | monthly look; restock after use; dressings at expiry |
| **General first-aid cabinet,** ANSI Z308.1 Class B | **Required in substance:** OSHA 1910.151(b), "Adequate first aid supplies shall be readily available"; its non-mandatory Appendix A points to ANSI Z308.1. Listed here because no other issue in the set covers it; the combining step may move it | 1 | at the burn station | $186.99 ([First Aid Only 91338](https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html)) | monthly look; restock. Z308.1-2026 takes effect 2027-03-15 with the same burn items ([First Aid Supplies Online](https://firstaidsuppliesonline.com/new-ansi-standard)) |
| Folding stool | Recommended (20 minutes of cooling, for one person alone) | 1 | hung on the shower column | about $40 (ours) | none |
| **Landing plate:** four firebricks in a steel tray on a steel stand, HOT sign | **Recommended:** foundry practice, dry and never bare concrete under molten metal (§5) | 3; 5 | the rePowder, the Aconity and the DED; the EOS and the Meltio cell | $70.03 per 4 bricks delivered ([Sheffield Pottery](https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs)), the tray and stand about $150 (ours): about $660; $1,100 | keep dry; replace cracked bricks |
| Signs: FIRE BLANKET - NOT FOR METAL FIRES; BURNS - COOL AT THE SHOWER, 20 MIN | Recommended | 8; 12 | on each blanket and kit | about $20 each (ours) | none |
| New post at the Meltio cell (as `notes/safety.md`'s) | Recommended | 0; 1 | placeholder (7100, -9600) | about $150 (`notes/safety.md`'s estimate) | none |
| **FM 4950 welding blankets,** 6 × 8 ft silica, and one pad for under the work | **Required whenever hot work can't move combustibles 35 ft:** OSHA 1910.252(a)(2)(vii), "protected with flameproofed covers"; NFPA 51B's blankets, curtains and pads are listed or approved ones, FM 4950's classes (§5) | 4 + 1 | the workshop or plant room; on campus for 3,000 ft² | $101.83 each ([Tillman 594B68, Airgas](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68)) + $114 ([Auburn AS3600 pad](https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets)): about $520 | inspect before each use; replace when holed |
| **FM 4950 welding screens,** 6 × 8 ft with frame | As above (curtain class, vertical only) | 2 | as above | $175.87 each ([Tillman 6031068, Airgas](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068)): $352 | as above |
| **Hot-work program:** written procedure, permit forms, a designated area | **Required:** IFC 2024 §105.5.25, §2203.4.3 and chapter 35; OSHA 1910.252(a)(2)(iv) and (xiii); NFPA 51B; NFPA 484; `facility/zoning-and-safety.md` §3 already lists it | 1 | the workshop (6,000 ft² and up), the campus shop (3,000 ft²) | staff time: a day or two to write (ours) | 15-30 minutes per permit, plus the fire watch's time; a yearly review |
| **First-aid training** for whoever is on shift | **Required** where no clinic is near: OSHA 1910.151(b), "a person or persons shall be adequately trained to render first aid" | 2 people | | about $102-107 each ([Red Cross Adult First Aid/CPR/AED, blended](https://www.redcross.org/take-a-class/classes/adult-first-aid%2Fcpr%2Faed-bl/LP-00016200.html)) | renew every 2 years |

**Total: about $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up,** of which $500-1,500 is the plumbing for
the hand spray (ours, not quoted). Gel-soaked alternatives exist (a Water-Jel Fire Blanket Plus, wool in gel, $199.95
at [Darley](https://shop.darley.com/product/waterjel-fire-blanket/01t2E00000QZci5QAD)), but they put water on the scene:
at most for the Meltio cell or the workshop, never at a powder station.

## 8. Questions for a safety professional or the fire marshal

1. **The permit.** Will the city issue the site a hot work program permit (IFC §105.5.25 item 6), so the lab signs its
   own, or want an operational permit per job? Who in a lab this size may authorize permits?
2. **Hot work in a powder building.** Is in-place hot work allowed at all while combustible metal powder is in the
   building, and on what terms: how clean, how far the powder goes, whether the dust collector and the Shuttles' gas
   suppression and aspirating detection may be impaired for the work, and under what procedure?
3. **At height.** For work on or above the 30 ft Shuttles, how far beyond 35 ft should the cleared area reach, and must
   powder trays leave a unit before anyone works on it?
4. **Process heat.** NFPA 51B-2019's scope names heat treating. Are the induction melt, the 650 °C furnace and its
   water quench, and the laser printers process equipment under their own rules (NFPA 86 for the furnace? not checked
   here), each enclosure a designated area, or part of the hot-work program?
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

Read on 2026-12-01. "Snippet" marks a fact seen only in a search result.

**This repo**
- [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/zoning-and-safety.md)
  §2-§3, [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4e3f8d0/facility/utilities.md),
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md) and
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
  (PR #344 and the branches stacked on it).
- [`notes/safety.md`](../notes/safety.md), `out/safety.json`, `out/safety_other.json`, `out/tray_plan.json`,
  [`notes/atomizer_automation.md`](../notes/atomizer_automation.md), [`notes/alloy_atomize.md`](../notes/alloy_atomize.md)
  and the [README](../README.md) (PR #318).
- The [AlSi10Mg SDS](../../AlSi10Mg-sds-from-heegermaterials%20%5Bnot%20MSE%20supplies%5D.pdf), §4.2, §5.2 and §8.2.

**Rules**
- IFC 2024 as Utah adopts it (UpCodes): [§202](https://up.codes/viewer/utah/ifc-2024/chapter/2/definitions),
  [§105.5.25](https://up.codes/viewer/utah/ifc-2024/chapter/1/scope-and-administration),
  [chapter 22](https://up.codes/viewer/utah/ifc-2024/chapter/22/combustible-dust-producing-operations) (§2203.4.3) and
  [chapter 35](https://up.codes/viewer/utah/ifc-2024/chapter/35/welding-and-other-hot-work) (§3501.3, §3503.3,
  §3504.2.1, §3504.2.6). Chapter 35 itself has no 35 ft rule; that is OSHA's and NFPA 51B's.
- OSHA [1910.252](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.252)(a)(2)(iii), (iv), (vi)(C),
  (vii) and (xiii); [1910.151](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.151)(b) and its
  non-mandatory [Appendix A](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.151AppA).
- NFPA 51B (the text is behind a login; read through NFPA's committee documents):
  [2019 public inputs](https://docinfofiles.nfpa.org/files/AboutTheCodes/51B/51B_A2023_HWO_AAA_FD_PIResponses.pdf)
  (§5.6.1.1's 1 hour, the 3 hours' monitoring, §1.3.1's scope),
  [2024 first revisions](https://docinfofiles.nfpa.org/files/AboutTheCodes/51B/51B_A2023_HWO_AAA_FD_FRStatements.pdf)
  (§5.6.1.2, not confirmed in the published text), NFPA's
  [hot work fact sheet](https://content.nfpa.org/-/media/project/storefront/catalog/files/code-or-topic-fact-sheets/hotworkfactsheet2021.pdf),
  and the [NFPA Journal, May/June 2017](https://nxtbook.com/nxtbooks/nfpa/journal_20170506/index.php?startid=45)
  (snippet) on elevated work.
- NFPA 484-2022, [first draft](https://docinfofiles.nfpa.org/files/AboutTheCodes/484/484_A2021_CMD_CMM_FD_FRStatements.pdf)
  §8.5 and §17.9.4. Whether NFPA 660-2025 has absorbed it is unsettled in NFPA's own documents; its hot-work text was
  not found.
- [ANSI/FM 4950](https://www.fmapprovals.com/-/media/Feature/Approval-Standards/4950-pdf.pdf) (May 2024): pads,
  blankets and curtains.
- ANSI/ISEA Z308.1-2021 Class A and B burn items, via [UNMC's guideline](https://www.unmc.edu/ehs/_documents/occ_health/first_aid_kit_guideline.pdf);
  Z308.1-2026 takes effect 2027-03-15 ([First Aid Supplies Online](https://firstaidsuppliesonline.com/new-ansi-standard)).
- Fire blankets: EN 1869:2019 ([preview](https://cdn.standards.iteh.ai/samples/66432/810635d18d0242e1a5251fc4c023b55c/SIST-EN-1869-2019.pdf));
  ASTM F1989 is for cooking fires ([ASTM](https://store.astm.org/f1989-05r13.html));
  [MIT EHS](https://ehs.mit.edu/fire-safety/);
  [UMCES](https://support.al.umces.edu/safety/fire-safety/fire-safety-equipment/fire-blankets/).

**Burn first aid**
- AHA and Red Cross, 2024 First Aid Guidelines: [guidelines](https://www.heart.org/-/media/23A881B56D8948F9B10728666FD04E2C.ashx)
  and [highlights](https://u1-cd-cpr.sc.heart.org/en/-/media/CPR-Files/CPR-Guidelines-Files/2024-Highlights/Highlights-2024-FA-240927.pdf).
- Red Cross, [burn cooling advisory](https://www.redcross.org/content/dam/redcross/docs/Burn%20Cooling%E2%80%94ADVISORY.pdf) (2019).
- British Burn Association, [first aid guidelines](https://www.salisbury.nhs.uk/media/kgklfbxt/british-burn-association-first-aid-clinical-practice-guidelines.pdf) (2018; an NHS trust's copy).
- ANZBA, [first aid and hydrogels](https://www.anzba.org/public/259/files/Fact%20Sheets/First%20Aid%20Consensus_Hydrogel%20v3_Aug%202021.pdf) (2021).

**Molten metal:** [HSE](https://www.hse.gov.uk/moltenmetals/safety-topics.htm);
[ReMA](https://www.recycledmaterials.org/scrap-article/molten-aluminum-safety/). The Aluminum Association's
[*Guidelines for Handling Molten Aluminum*](https://www.aluminum.org/guidelines-handling-molten-aluminum) are paywalled
and were not read.

**Vendors** are linked in the table in §7.
