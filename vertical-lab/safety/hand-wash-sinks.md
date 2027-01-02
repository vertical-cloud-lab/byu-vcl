# Hand-wash sinks at the lab exits and the powder boundary (#462, for #303 and PR #318)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

This page covers the vertical lab's hand-wash sinks: how many, where, what each needs, how they are plumbed, and how
they fit the doffing order at the powder boundary. It is one of a set of single-topic pages that will be combined with
each other and with #452 (eyewash, safety showers, extinguishers, PPE and gowning). So it stops at the sink:
- the coat racks, glove bins, wrist straps, tacky mats and eyewashes are #452's;
- door hardware and exits are #467's;
- GFCI and the rest of the electrical work is #466's;
- hydrogen from wet aluminium powder is #464's.

Anything physical is listed in [`placements/hand-wash-sinks.tsv`](placements/hand-wash-sinks.tsv) for the combining
step to draw. No scene file was edited.

- **Building assumed:** about 36 ft clear (the Newmark feedback on #343), with the Shuttles at the model's 9.15 m,
  about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m (the 10.5 m units in
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md) are PR #344's
  13-unit array at its own height). *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft
  (10.97 m) clear roof:* only this line changed; nothing about the sinks depends on the unit height. The
  floor is 3,000-10,000 ft², in the three layouts of
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
  (the 2026-11-28 request on #343).
- **Labels, as in `facility/`:** *published* (read on the source's own page), *snippet* (seen only in a search result
  or a secondary summary), *ours* (our own estimate). Prices were read on 2026-12-01.
- **Nothing was ordered, and nobody was contacted.**

## Short answer

- **Count:**
  - **3,000 ft²:** one sink. The lab's exit is also its powder boundary (§3).
  - **6,000 or 10,000 ft²:** two sinks. One is at the exit to the control room and lockers. The other is on the lab
    side of the powder room's door.
  - **Any size:** one more at receiving, if people use its door as an everyday way out.
- **Where:** a sink goes wherever gloves come off for good. That means the lab side of each door people use every day
  to leave for a clean area, and just outside the powder room's door. Emergency-only exits don't get one.
- **What each sink has:**
  - hands-free operation: a knee valve, plus a sensor faucet on the one accessible sink in each room;
  - hot water from a 4 gal point-of-use heater, through a thermostatic mixing valve set to about 105 °F;
  - touch-free soap and paper towels (no air dryer);
  - a step-on bin;
  - a HAND WASH ONLY sign.
- **Kept apart from process sinks:** #318 draws no process sink, and `needs.md` has no process drain. Any utility sink
  added later (for example for the polisher's tank swaps) is a separate fixture with its own sign.
- **New plumbing: yes.**
  - A warehouse shell brings water and sewer only to its restrooms.
  - **Water** is easy: an overhead branch and a drop at each sink, as #318's two showers already have.
  - **The drain is the cost:** a trench in the slab, a sink backed onto the restroom wet wall, or a gray-water pump.
  - **Shared with #452:** the cold main and the drain trenches, wherever a sink and an eyewash or shower stand at the
    same boundary. By default, not the emergency fixtures' tempered water (question 4).
- **Order at the powder boundary:** No. 32's sequence (close containers, vacuum the coat, coat off, gloves off, strap
  off, out, tacky mat, wash hands, clean coat on). The sink is its last fixed point, placed so washed hands don't
  touch anything before the clean coat goes on.
- **Cost (*ours*):**
  - about **$4,000-11,000 per sink installed** with a slab trench, less on an existing wet wall. Most of it is the drain
    and the runs; $1,000-2,300 is the fixture and fittings;
  - **$5,000-11,000** for 3,000 ft², and **$9,000-22,000** for 6,000-10,000 ft²;
  - **recurring:** about $5-30 a month per sink for soap and towels, and about 10 minutes a week of someone's time.

## 1. What the other documents already settle

| Settled | Where |
|---|---|
| "**The real water need is a plumbed eyewash and safety shower,** tested weekly in #318's upkeep model, plus restrooms." "**No process drain:** the polisher's waste goes to a tank." "**No powder goes down a drain,** because fine aluminium in water makes hydrogen." | [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md) (PR #344) |
| People: "one person on the weekday day shift (31 h a week)" for round 11; 5-6 FTE for ten a day | the same, table |
| "A new warehouse shell has lights, ESFR sprinklers, restrooms, docks and some power, and little else." Water for "Sinks, eyewashes and safety showers": "**Hook up** to the city main. **Build** backflow preventers, a tempered-water mix for the showers and eyewashes". Sewer: "**Hook up**, under the sewer district's rules for non-domestic wastewater" | [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md) |
| "**No water piping over powder,** and a room that keeps water out if water-reactive powder goes over its limit." The slab: not post-tensioned, with the landlord's consent to cut it, because "We'd cut trenches for drains and conduit". "**Office and restrooms already built**" as something to look for | [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md) §3, §4 |
| Above the quantity limits the powder room becomes H-2 or H-3, with "waterproof rooms for water-reactive materials", on an outside wall | [`facility/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/README.md), "Codes that decide the building" |
| The three layouts. **3,000 ft²:** round 11's floor; cabinets, an eyewash and panels along one wall; offices on campus; no powder room. **6,000 ft²:** adds the EOS and the Meltio cell, "a 440 ft² powder room on an outside wall", plant, receiving, "control room, lockers", workshop, staging. **10,000 ft²:** the same, with bigger rooms and the array | [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md) §1 and its figure |
| #318's two Guardian G1902 showers stand at the fume hood (x 450, y -7,300 mm) and the ICP-MS hood (11,015, -5,750). They take "hot and cold down from the roof steel" through a mixing valve, and "a floor drain under each shower" (*ours* there; ANSI asks for neither) | [`notes/safety.md`](../notes/safety.md), [`out/safety_other.json`](../out/safety_other.json) |
| The powder zones are 88 m² of the 305 m² of open floor, and they include **the whole 61.2 m² aisle** "because the units carry jars, cups and plates along it" | [`notes/floor_cleaning.md`](../notes/floor_cleaning.md), "Where the powder lands" |
| The alloy families are Al and Cu ("a thermite pair") | [`notes/waste.md`](../notes/waste.md) |
| The doffing order at an enclosure's exit, ending "Tacky mat. Wash hands". It also asks: "**Is there a sink on the clean side of that exit?**" "If the nearest one is down the hall, everyone walks the hall with powder on their hands and the boundary leaks regardless of procedure. That's plumbing, not procedure" | No. 32, [first answer](https://github.com/vertical-cloud-lab/byu-vcl/issues/32#issuecomment-5719890109) and [the nine steps](https://github.com/vertical-cloud-lab/byu-vcl/issues/32#issuecomment-5720051295) |

## 2. The rules

| Rule | What it says | What it means here |
|---|---|---|
| **OSHA 29 CFR 1910.141(d)(2)** ([osha.gov](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.141), *published*) | "(i) Lavatories shall be made available in all places of employment." "(ii) Each lavatory shall be provided with hot and cold running water, or tepid running water." "(iii) Hand soap or similar cleansing agents shall be provided." "(iv) Individual hand towels or sections thereof, of cloth or paper, air blowers or clean individual sections of continuous cloth toweling, convenient to the lavatories, shall be provided." | The building's restrooms meet (i). Every lab hand-wash sink gets the fittings of (ii)-(iv): hot water, soap and towels |
| **AlSi10Mg SDS §7.1** ([PDF in this repo](../../AlSi10Mg-sds-from-heegermaterials%20%5Bnot%20MSE%20supplies%5D.pdf), as quoted in No. 32) | "Wash hands and face thoroughly after working with material." | A sink where powder work ends, with a bowl big enough for the face |
| **OSHA 1910.1450, Appendix A** ([osha.gov](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450AppA), non-mandatory) | §5.1.10: "Hands should be washed with soap and water immediately after working with any laboratory chemicals". §1.3: "Never wear gloves or laboratory coats outside the laboratory or into areas where food is stored and consumed." | Gloves and coats come off at the lab's exits, and hands are washed there. The Chemical Hygiene Plan (1910.1450(e)) is where that becomes a written rule |
| **University lab design standards** (*snippet*) | UW EH&S: "Each laboratory must have a sink for hand washing. The sink for hand washing should be located near the exit door" ([biohazard lab design](https://facilities.uw.edu/files/media/uwf-ds-eh-and-s-biohazard-laboratory-design.pdf)). Cambridge: hand-wash sinks "close to the entrance / exit" of the labs it covers, and "Hands-free, elbow operated taps are a good way to avoid contaminating laboratory taps" ([HSD085C](https://www.safety.admin.cam.ac.uk/system/files/hsd085c.pdf)) | By the exit, and hands-free. Neither is written for a metals lab, and neither binds this one |
| **FDA Food Code 5-205.11(B)** (by analogy) | "A handwashing sink may not be used for purposes other than handwashing." | The same rule for keeping hand sinks apart from process sinks, from kitchens, where it is law |
| **IPC, hot and tempered water** (*snippet*: secondary summaries, not the ICC text) | Tempered water at public hand-washing fixtures is capped at 110 °F through an ASSE 1070 device (§416.5, §607.1.2). The developed length of hot or tempered water piping from its source to a fixture may not exceed 50 ft (§607.2, as quoted by Collier and Broward counties) | A lab sink isn't a public restroom, but a hands-free tap has no temperature handle, so an ASSE 1070 valve sets it. Few sinks will be within 50 ft of a water heater on a warehouse floor, so each gets its own heater |
| **2010 ADA Standards** ([access-board.gov](https://www.access-board.gov/ada/)) | §212.3: where sinks are provided, at least 5 %, and no fewer than one, of each type in each accessible room. §606: clear floor space and knee clearance for a forward approach, rim at most 34 in, faucet controls per §309 (one hand, no tight grasping or twisting, 5 lbf at most). §203.9 exempts employee work areas from most of this | One accessible sink per room. **A knee valve occupies the knee space, and a floor pedal is outside the reach ranges** (*ours*), so the accessible sink gets a sensor faucet. Whether the lab is an employee work area, with students working in it, is question 3 |
| **NEC 210.8(B)** | GFCI protection for receptacles within 6 ft of a sink in non-dwelling buildings | The heater's receptacle is GFCI (#466) |
| Substance-specific OSHA standards (lead, cadmium, beryllium, arsenic and others require washing facilities and change rooms) | — | **Don't apply:** the families are Al and Cu ([`waste.md`](../notes/waste.md)). If a Be-bearing or Pb-bearing alloy ever comes in, they would |

So **no single rule requires a sink at a lab's exit**. It is required in practice by the SDS, OSHA's own laboratory
guidance and every design standard read. Once the sink is there, OSHA's lavatory rules set its fittings, and the ADA
sets the accessible one.

## 3. Where they go, and how many

**The principle:** a sink wherever gloves come off for good, which means:
1. the lab side of each door people use every day to leave the lab floor for a clean area (lockers, control room,
   offices, the way out);
2. just outside the powder room's door, on the lab floor.

Doors between lab-side rooms (the floor, workshop, staging, plant) don't need one, nor do emergency-only exits. In an
emergency nobody stops to wash, and an unused sink's trap dries out.

**In #318's open plan, the lab's exit is the powder boundary.** `floor_cleaning.md`'s powder zones include the whole
aisle, so everywhere a person walks on the lab floor is on the dirty side. There is no clean corridor to reach before
washing.
- **3,000 ft²:** no powder room (stock stays in cabinets). One sink at the exit serves as the lab-exit sink and the
  powder-boundary sink at once.
- **6,000 and 10,000 ft²:** add the powder room. It is a second, inner boundary around the powder stock, so its door
  gets a sink of its own.

| Sink | 3,000 ft² | 6,000 ft² | 10,000 ft² | Where |
|---|---|---|---|---|
| **S1**, lab exit (the accessible one: ADA basin, sensor faucet) | 1 | 1 | 1 | Lab side of the everyday exit: the building's own door at 3,000 ft² (`small_footprint.py` draws it at the aisle's west end). At 6,000 and 10,000 ft², the door to "control room, lockers" or "control room, offices" (north-west) |
| **S2**, powder room (knee valve, 21 × 20 in bowl for hands and face) | (S1 serves) | 1 | 1 | Lab side of the powder room's door (south-east): past the tacky mat, outside the door's swing, 1.5-3 m along the path out |
| **S3**, receiving (knee valve) | 0-1 | 0-1 | 0-1 | Beside receiving's personnel door, only if it's an everyday way out |
| **Total** | **1-2** | **2-3** | **2-3** | |

- **One basin per point is enough,** even for ten a day's 5-6 FTE. A wash takes under a minute. A second basin at S1
  is only worth it if a shift leaves all at once.
- **S2 stands outside the powder room, not in it.** Water stays out of a room that may have to be waterproof for
  water-reactive powder (`facility/README.md`, `zoning-and-safety.md`). Wet hands also pick powder up. Feed S2 from
  the lab side, and don't run its pipes through or over the room. Whether the room's own wall may carry them is
  question 2. Keep the sink's drips off the tacky mat (*ours*: a wet mat stops holding).
- **No water over the Shuttles or the powder zones.** The Shuttles hold the powder jars (trays N-Q). In a 36 ft
  building, run each sink's branch along a perimeter wall at 10-12 ft, not across the roof steel over the floor.
- **In #318's scene, S1 is proposed at the aisle's west end.**
  - **Why there:** #318 draws no doors, and its racking stands with its back to the walls (`warehouse.RACKS`).
    `small_footprint.py` puts the 3,000 ft² building's door at the aisle's west end.
  - **Where exactly:** on a free-standing wet-wall panel against rack W's aisle face (x -11,833 mm), bowl centre at
    **x -11,500, y -6,300**, facing +x. That is 0.9 m south of the aisle (`tray_plan.json`: y -5,400) and 2.9 m north
    of the EOS's powder zone.
  - **The cost:** the panel takes 1.2 m of the front of rack W's bay between the uprights at y -9,200 and -6,457.
  - **Not yet checked:** it hasn't been run through `safety_other.places_check`.
  - **The gowning bay:** the strip between S1 and the aisle (x -11,833 to -9,500, y -5,400 to -7,000) is a natural
    place for #452's coat rack and glove bin.
- **If the exit is at the aisle's east end instead,** S1 belongs by the ICP-MS station's G1902 (11,015, -5,750), where
  it could share that shower's drop and drain. The 253 mm between that hood and rack E is too tight for anything else
  (`notes/safety.md`).

## 4. Hands-free, hot water, soap and towels

- **Hands-free at every sink.** Every sink here stands where gloves have just come off, so hands touch nothing on the
  way in or out of the wash.
  - **Knee valve** for S2 and S3: no power, nothing on the floor for the cleaning robot to meet, $320-1,020 with the
    sink.
  - **Sensor faucet** for S1, the accessible one (§2).
  - Floor pedals work too. Wrist blades are the fallback if a pedal has to be made accessible.
- **0.5 gpm** at the spout, the usual public-lavatory flow.
- **Hot water:**
  - **A 4 gal, 120 V mini-tank under or beside each sink** (Bosch ES4 class: 1.44 kW, plugs into a GFCI receptacle).
    Mount it beside S1 rather than under it, to keep the knee space clear.
  - **An ASSE 1070 mixing valve** set to about 105 °F feeds the single-temperature tap.
  - **Sizing (*ours*):** a 20-30 s wash at 0.5 gpm uses about 0.2 gal of mixed water. The tank gives a dozen or more
    washes back to back before it runs cool.
  - **Why not a central heater:** the IPC's 50 ft rule would mean a recirculating loop across the floor.
- **Soap:** touch-free and ordinary. Fine aluminium with water or alkali makes hydrogen (SDS; #464). At the milligrams
  left on washed-off hands, neither the water nor a mildly alkaline soap matters. That is why nothing but hands goes
  in these sinks: no tools, sieves, gloves, wipes or spill debris (`needs.md`: "No powder goes down a drain").
- **Towels:**
  - **Touch-free paper roll towels, no air dryer.** OSHA allows "air blowers", but at a powder boundary a dryer blows
    what's left on wet hands back into the air.
  - **The bin:** an 18 gal step-on can. Ordinary trash, unless EHS decides otherwise (question 6).
- **Sign:** HAND WASH ONLY over each sink. Any process or utility sink added later gets NOT FOR HAND WASHING. Hand
  sanitizer is no substitute here: it leaves particles on the skin. CDC notes that sanitizers might not remove heavy
  metals.
- **Accessible:** S1 has its rim at 34 in, knee clearance, insulated pipes, a 30 × 48 in clear floor space in front,
  and the soap and towel outlets within the 48 in reach.

## 5. Plumbing in a typical high-bay building, and sharing it with #452

**What a shell has** (`utilities.md`): restrooms and the water and sewer lines that serve them, usually at the office
end. Nothing comes out onto the floor: no hot water and no floor drains. So every sink here needs new runs.

| Run | How | Note |
|---|---|---|
| **Cold water** | An overhead branch from the main, behind the lab's backflow preventer (`utilities.md`), dropped down a wall or column to each sink, as #318's showers are | Cheap. In a 36 ft building, run it along the walls at 10-12 ft rather than at the roof steel: shorter drops, and nothing over the Shuttles |
| **Hot water** | A heater at each sink (§4) | No hot-water loop needed |
| **Drain, by gravity** | A trench in the slab to the nearest sanitary line, at the usual 1/4 in per foot of fall, with a vent or an air admittance valve | The expensive part. It needs a slab that isn't post-tensioned and the landlord's consent (`zoning-and-safety.md` §4) |
| **Drain, cheaper** | Back S1 onto the restroom core's wet wall if the lab's exit is near it: little or no trench | Depends on the building's plan. Worth asking for at the tour |
| **Drain, no trench** | A gray-water pump under the sink (Saniflo Saniswift class: up to 14 ft up or 140 ft across) to an overhead sanitary line | Needs the code official's acceptance and some upkeep. Its 14 ft lift doesn't reach the roof steel of a 36 ft building, so it discharges to a line along the wall |
| **Power** | A 120 V GFCI receptacle at each sink for the heater, and for the sensor faucet unless it runs on batteries or solar | #466 |

**Sharing with #452's eyewash and shower plumbing:**
- **The same cold main,** with separate branches.
- **The same drain trench.** #318 already draws a floor drain under each of its two showers. If #452 puts an eyewash
  or shower at the same boundary as a sink, mount the two on one wet wall: one drop, one trench. The sink stays at
  least 1 m outside the shower's kept-clear square and the eyewash's approach.
- **Not the same tempered water, by default.** The showers' mixing valve (85 °F in #318) would satisfy OSHA's "tepid
  running water", and a hand sink's 0.5 gpm is nothing against a shower's 20 gpm. Even so, an emergency fixture's
  supply is usually kept to emergency fixtures. Question 4.
- **A combined fixture, if #452 wants an eyewash at the powder room's door:** a swing-down, deck-mounted eyewash on S2
  (Guardian G1805 class, $325-456). Then S2's water has to stay at 60-100 °F for the eyewash's 15 minutes at 0.4 gpm,
  about 6 gal. **A 4 gal tank is marginal for that** (*ours*), so it would need a larger tank or an instantaneous
  heater. It is #452's call.

## 6. The order of steps at the powder boundary

No. 32's nine steps, with the fixtures named. Items marked #452 are that issue's to count and place.

**Inside the powder room, by the door (dirty side):**
1. **Close every container.** "No open powder while anyone is doffing" (No. 32).
2. **Vacuum the coat down** with the family's explosion-proof vacuum. Never use compressed air (SDS §8, quoted in
   No. 32).
3. **Coat off with the wrist strap still on.** It goes on its hook inside (#452).
4. **Gloves off** into the lidded bin inside (#452). Dirty gloves don't cross the line.
5. **Wrist strap off,** and hang it with the coat.

**Through the door:**

6. **Push the door with a forearm or hip, not a palm.** If the powder room is an H room, its door swings out, in the
   direction of exit travel, with panic hardware (IBC §1010; #467). Where an enclosure has strips instead, go through
   them forearm-first; No. 32 wants them static-dissipative.
7. **Tacky mat** (#452).

**Outside the powder room:**

8. **Wash at S2,** 1.5-3 m on:
   - knee valve on, touch-free soap, at least 20 s, hands and face as the SDS asks;
   - a towel from the touch-free dispenser, into the step-on bin.
   - Nothing between the door and the sink should need a hand.
9. **Clean coat on,** from hooks past the sink (#452). Only then touch anything else.

**At the lab's exit (S1)** the same order repeats: the lab coat on its rack by the door, then gloves into the bin
beside it, wash, and out through a door that can be pushed open (#467). At 3,000 ft², where S1 is the powder boundary, all
nine steps happen there, with #452's coat hooks and glove bin in the gowning bay inside the exit. Nobody washes on the
way in; the sinks are for the way out.

## 7. Upkeep

- **Weekly, about 10 minutes per sink** (*ours*):
  - restock the soap and towels, empty the bin, and wipe the bowl;
  - check that the water warms within a few seconds and that the knee valve shuts off.
- **A sink used less than weekly:** run it, so its trap doesn't dry out.
- **Yearly:** flush the heater, check the mixing valve's setting, and change the batteries as needed.
- **For the combining step:** this is a candidate entry for #318's `upkeep.TASKS`. It adds about 0.3-0.5 h a week for
  two or three sinks. It isn't added here.

## 8. The table

| Item | Required or recommended (rule) | Count (3k / 6k / 10k ft²) | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| **S1: accessible hand-wash sink at the lab exit.** Wall-hung basin, 0.5 gpm sensor faucet | **Recommended:** SDS §7.1; 1910.1450 App. A §5.1.10, §1.3; UW and Cambridge design standards. Its fittings: **required** by 1910.141(d)(2)(ii)-(iv). Accessible: **required** by ADA §212.3/§606 unless §203.9 exempts the lab | 1 / 1 / 1 | Lab side of the everyday exit, 1-3 m from the door; #318 scene: x -11,500, y -6,300 | Basin $75-190, American Standard Lucerne 0355.012 ([WebstaurantStore](https://www.webstaurantstore.com/american-standard-0355012-020-lucerne-21-1-4-x-18-1-4-white-vitreous-china-wall-mounted-lavatory-with-4-centers-and-wall-hanger/76A0355012020.html); *snippet*). Faucet $820-1,010, Sloan EAF-275 with mixer ([SupplyHouse](https://www.supplyhouse.com/Sloan-3335017-Optima-EAF-275-Solar-Powered-Deck-Mounted-Bathroom-Faucet-w-Integrated-Side-Mixer-Polished-Chrome); *snippet*) | Wipe weekly; the faucet's batteries every few years |
| **S2: powder-room sink.** Wall-hung stainless, knee valve, 0.5 gpm, 21 × 20 in | **Recommended:** SDS §7.1 ("hands and face"); No. 32. Fittings: **required**, 1910.141(d)(2) | 0 / 1 / 1 | Lab side of the powder room's door, past the tacky mat, 1.5-3 m out | About $1,020, Sani-Lav 5251-0.5 ([WebstaurantStore](https://www.webstaurantstore.com/sani-lav-model-5251-with-flow-rate-of-0-5-gpm/484525105.html); *snippet*). Or $320-390 for a 17 × 15 in Regency 600HS17KO ([WebstaurantStore](https://www.webstaurantstore.com/regency-17-x-15-hands-free-hand-sink-with-knee-operated-valve/600HS17KO.html); *snippet*), which is small for the face | Wipe weekly; knee valve serviced as needed |
| **S3: receiving sink** (as S2) | **Recommended,** only if receiving's door is an everyday way out | 0-1 / 0-1 / 0-1 | Beside receiving's personnel door | As S2 | As S2; run weekly if little used |
| **Point-of-use heater,** 4 gal, 120 V, 1.44 kW | **Required:** hot and cold or tepid water, 1910.141(d)(2)(ii) | 1 per sink | Under S2/S3; beside S1 | $180-260, Bosch Tronic 3000 T ES4 ([Home Depot](https://www.homedepot.com/p/Bosch-4-Gal-Mini-Tank-Electric-Water-Heater-ES-4/206393135); *snippet*) | Flush yearly; about $1-2 a month of electricity (*ours*) |
| **Thermostatic mixing valve,** ASSE 1070, set to about 105 °F | **Recommended:** the IPC's 110 °F cap for public hand-washing (§607.1.2, *snippet*) and scald protection at a hands-free tap | 1 per sink | Under the sink | $160-260, Watts LFUSG-B ([Zoro](https://zoro.com/watts-thermostatic-mixing-valve-38-lfusg-b-m3/i/G809112628); *snippet*) | Check the setting yearly |
| **Touch-free soap dispenser** | **Required:** soap, 1910.141(d)(2)(iii). Touch-free: **recommended** | 1 per sink | Beside the bowl, nozzle 38-44 in up | $55 (Purell CS6 at Staples) to $209 (Advance Tabco 7-PS-104, [WebstaurantStore](https://www.webstaurantstore.com/advance-tabco-7-ps-104-electronic-20-oz-stainless-steel-wall-mounted-soap-dispenser/1097PS104.html)); *snippet* | A $15-30 refill every 1-6 months, by headcount (*ours*) |
| **Touch-free paper towel dispenser** (no air dryer) | **Required:** towels, 1910.141(d)(2)(iv). Touch-free and paper rather than air: **recommended** (§4) | 1 per sink | Beside the sink, away from the door, outlet at most 48 in up | $72-150, Georgia-Pacific enMotion 59460A ([Zoro](https://www.zoro.com/georgia-pacific-enmotion-automated-touchless-paper-towel-dispenser-gray-59460a/i/G0393863); *snippet*) | Rolls about $5-25 a month per sink, by headcount (*ours*) |
| **Step-on waste can,** 18 gal | **Recommended:** no hand contact after washing | 1 per sink | Under the towel dispenser, out of the knee space | $150-180, Rubbermaid Slim Jim 1883551 ([WebstaurantStore](https://www.webstaurantstore.com/rubbermaid-1883551-slim-jim-resin-beige-end-step-on-trash-can-with-rigid-plastic-liner-18-gallon/6901883551BG.html); *snippet*) | Empty with the weekly check, or daily at ten a day |
| **Signs:** HAND WASH ONLY on each sink; NOT FOR HAND WASHING on any process sink | **Recommended:** FDA Food Code 5-205.11(B), by analogy | 1 per sink | Over the sink | About $15 each (*ours*) | — |
| **Plumbing per sink:** cold branch and drop, trap, vent or AAV, waste | **Required for the sink** (plumbing code) | 1 per sink | Branch along the wall at 10-12 ft; waste to the sanitary line | **$3,000-8,000 with a slab trench, $1,000-3,000 on an existing wet wall** (*ours*; a plumber's quote at the tour) | None |
| **Gray-water pump** (only where the slab can't be cut) | **Option,** subject to the code official | 0-1 per sink | Under or beside the sink | $290-350, Saniflo Saniswift 021 ([SupplyHouse](https://www.supplyhouse.com/Saniflo-021-Saniswift-Residential-Water-Pump-Grey); *snippet*), plus $500-1,500 to fit (*ours*) | A yearly check |
| **120 V GFCI receptacle** per sink | **Required:** NEC 210.8(B) (#466) | 1 per sink | Under or beside the sink | $300-800 each (*ours*) | Test monthly with the other GFCIs |
| **Deck-mounted eyewash on S2** (optional) | **Option,** if #452 wants an eyewash-only point at the powder room's door. ANSI/ISEA Z358.1 then sets the water at 60-100 °F for 15 minutes | 0 / 0-1 / 0-1 | On S2's deck | $325-456, Guardian G1805 ([WebstaurantStore](https://www.webstaurantstore.com/guardian-equipment-g1805-autoflow-right-hand-deck-mounted-eyewash-station-with-90-degree-swivel/436G1805.html); *snippet*), plus a bigger heater | Weekly activation, in #452's schedule |

**Totals (*ours*):**

| Building | Sinks | Installed | Recurring |
|---|---|---|---|
| 3,000 ft² | 1 (S1) | **about $5,000-11,000** | about $5-15 a month; 10 min a week |
| 6,000 or 10,000 ft² | 2 (S1, S2) | **about $9,000-22,000** | about $10-40 a month; 20 min a week |
| with S3 | 3 | about $13,000-33,000 | about $15-60 a month; 30 min a week |

- **Fixtures and fittings** are $1,000-2,300 a sink. The rest is drains, runs and wiring.
- **Sharing #452's trenches** cuts the biggest line.
- **Ten a day's 5-6 FTE** moves soap and towels to the top of each recurring range, not the sink count.

## 9. Questions for a safety professional or the fire marshal

1. **Every everyday exit, or the powder boundary only?** Does EHS want a hand-wash sink at each everyday lab exit as
   well as the restroom lavatories, and is it right to leave emergency-only exits without one?
2. **How close to an H room?** If the powder room becomes an H room for water-reactive powder, how close to its door
   may a sink and its splash be? May the sink's pipes run in the room's own wall, on its outer face, or must they
   stay off that wall?
3. **Is the lab an employee work area?** Is the lab floor an "employee work area" under ADA §203.9, given that
   students work there? If not, one sink per room must meet §606, which is why S1 has a sensor faucet.
4. **Can a hand sink share the emergency tempered water?** May a hand sink tee off the emergency fixtures' tempered
   water, or must that supply serve emergency fixtures alone? Would a deck-mounted eyewash on S2 count as the
   eyewash #452 needs at that door?
5. **What if the slab can't be cut?** Where the landlord won't allow trenching, will the plumbing official accept a
   gray-water pump discharging to an overhead line, and an air admittance valve instead of a vent?
6. **Paper towels only, and where do they go?** Paper towels only at the powder boundary, no air dryer: agreed? Do
   towels go in ordinary trash, or in the family's waste pail (`notes/waste.md`) if they show powder?

## Sources

- OSHA [1910.141](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.141) (read 2026-12-01, quoted
  verbatim); [1910.1450 Appendix A](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450AppA).
- [AlSi10Mg SDS](../../AlSi10Mg-sds-from-heegermaterials%20%5Bnot%20MSE%20supplies%5D.pdf) §7.1 and §8, as quoted in
  No. 32 ([1](https://github.com/vertical-cloud-lab/byu-vcl/issues/32#issuecomment-5719890109),
  [2](https://github.com/vertical-cloud-lab/byu-vcl/issues/32#issuecomment-5720051295)).
- University of Washington EH&S,
  [biohazard laboratory design](https://facilities.uw.edu/files/media/uwf-ds-eh-and-s-biohazard-laboratory-design.pdf);
  University of Cambridge, [HSD085C](https://www.safety.admin.cam.ac.uk/system/files/hsd085c.pdf) (both *snippet*).
- IPC tempered and hot water: ICC's
  [hot-water safety article](https://www.iccsafe.org/building-safety-journal/bsj-technical/week-three-building-safety-month-event-covers-hot-water-safety/);
  Collier County's [quotation of §607.2](https://colliercountyfl.gov/home/showpublisheddocument/86008/636885025672130000)
  (both *snippet*).
- [2010 ADA Standards](https://www.access-board.gov/ada/) §203.9, §212.3, §306, §308, §309, §606.
- The facility documents on PR #344 at [`13e3002`](https://github.com/vertical-cloud-lab/byu-vcl/tree/13e3002/facility)
  and the stacked branch at [`a8c4d41`](https://github.com/vertical-cloud-lab/byu-vcl/tree/a8c4d41/facility); PR #318's
  notes at this page's base.
- The vendor pages in the table, read 2026-12-01.
