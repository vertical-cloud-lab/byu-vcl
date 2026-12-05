# Cold storage, and keeping food and drink out of the lab (#459)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*If we were to build a facility like the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
visualizations* ([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)): what needs a refrigerator, which
kind, how lab refrigerators are labelled, the rule on eating and drinking, and where a break room goes.

This is one of a set of safety topics ([#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)-[#469](https://github.com/vertical-cloud-lab/byu-vcl/issues/469)),
to be combined later. It stays on its own topic and points to the others:
- flammable and corrosive cabinets: [#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457);
- the Chemical Hygiene Plan the rule below goes into: [#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454);
- gowning and PPE: [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452);
- hand-wash sinks at the lab's exits: [#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462);
- GFCI and other electrical points: [#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466);
- visitors: [#468](https://github.com/vertical-cloud-lab/byu-vcl/issues/468).

What's physical is listed in [`placements/cold-storage-and-food.tsv`](placements/cold-storage-and-food.tsv) for the
combining step; no scene file was edited.

- **Building assumptions** (from [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343)):
  - about 36 ft clear, with the Shuttles at the model's 9.15 m, about 30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof
    steel at 10.97 m; the 10.5 m units in [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
    are PR #344's 13-unit array at its own height. *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles
    under a 36 ft (10.97 m) clear roof:* only this line changed (it said 34 ft, 10.5 m units);
  - 3,000-10,000 ft² of floor, laid out in [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)
    (on the branch stacked on PR #344).
- **Read on 2026-12-01 from public pages. Nobody was contacted and nothing was ordered.** Prices are list prices on
  the pages linked, not quotes. *ours* marks our own estimate. This is planning research, not a safety ruling.

## Short answer

- **Almost nothing in this lab needs to be kept cold.**
  - **The one item:** tray H's lead-free solder paste. The repo already says "Solder paste lives in a fridge and needs
    time to warm up" ([`README.md`](../README.md#fabrication-compact-metal-printers-resin-printing-and-pcb-assembly), the
    fabrication trays) and "keep the jar sealed and cold so it
    doesn't expire" ([`notes/waste.md`](../notes/waste.md#solvents-and-chemicals)).
  - **The CubXL's stocks need no fridge.** DAL makes the sulfide stocks fresh every night
    ([`waste.md`](../notes/waste.md#solvents-and-chemicals), [`cubxl_pipettes.md`](../notes/cubxl_pipettes.md)), and
    the rest are salt solutions.
  - **Neither do the ICP-MS tubes,** which are acidified.
  - **The alloy powders must never go in a fridge.** A cold jar sweats when it is opened, and AlSi10Mg "in contact
    with water releases flammable gas" (H261).
- **One small lab-safe refrigerator,** listed for flammable-material storage, about 5 cu ft, under-counter: $2,349-2,779.
  - **Strictly, it's required only if a flammable liquid goes in,** even briefly (NFPA 45).
  - **It's recommended anyway,** because what's in a lab fridge changes. The cheaper alternative is a household unit
    marked "unsafe for flammable storage".
  - **Or none at all:** a two-part solder paste keeps for more than 24 months unrefrigerated before mixing, which
    removes the only cold item.
- **Explosion-proof: not needed.** It's for a fridge standing *in* a classified location, and none will: no fridge
  goes in the powder room or near a powder station.
  - **It wouldn't help with powder anyway.** Every explosion-proof lab fridge found is rated for flammable *vapours*
    (Class I), and none for metal dust (Class II, Group E).
- **Labels:**
  - every lab fridge: "chemicals and samples only, no food or drink", plus whether it is safe for flammables;
  - the break-room fridge: "food only";
  - every door into the lab zone: a "no eating or drinking" sign.
- **The rule:** no eating, drinking, gum, tobacco, cosmetics or medicine anywhere in the lab zone, and no food, drink
  or cups stored there. OSHA makes the core of it mandatory (1910.141(g)(2) and (g)(4)).
- **A break room outside the lab zone,** with its own fridge, sink, drinking water and covered bin, on the street-clothes
  side of the gowning point: 100-170 ft² (*ours*).
  - **3,000 ft²:** no room on the floor; use the unit's built office.
  - **6,000 ft²:** the west end of the control-room strip.
  - **10,000 ft²:** the north-west corner of the office block.

## 1. What needs cold storage, and what must not

The lab's liquids are few: "IPA under about 20 L (Form Wash holds most of it), mL-scale electrolytes and HNO₃, pump and
hydraulic oils, the EDM's deionised water" ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#4-water-and-other-liquids)).
[`notes/waste.md`](../notes/waste.md#the-streams) lists every chemical stream, which gives the rest.

| Item | Where it's used | Cold? | Why |
|---|---|---|---|
| **Lead-free solder paste** (SAC305) | Tray H, the PCB line (stencil printer) | **Yes, 3-8 °C** | Chip Quik's SMD291SNL, a typical SAC305 no-clean paste: refrigerate at 3-8 °C, shelf life 6 months ([Digi-Key](https://www.digikey.com/en/products/detail/chip-quik-inc/SMD291SNL10/2057272)). Little is used: paste and stencil wipes come to 0.3 kg of waste a year ([`waste.md`](../notes/waste.md#the-streams)). **Two-part paste** keeps more than 24 months at 3-25 °C before it is mixed ([Mouser](https://www.mouser.com/new/chip-quick/chipquick-two-piece-solder-paste/), [TestEquity](https://www.testequity.com/product/319SO607-SMD291SNL15T4)), so buying it in small kits would remove the need |
| **CubXL electrolyte stocks:** 0.6, 0.06 and 0.006 M NaCl; ASTM D1141 seawater; 10 mg/L sulfide (as Na₂S) in seawater; a FeSO₄ vial | Tray A | **No** | DAL makes the sulfide stocks fresh every night ([`waste.md`](../notes/waste.md#solvents-and-chemicals), [`cubxl_pipettes.md`](../notes/cubxl_pipettes.md)). The sulfide is lost by opening the vial, about 0.47 % per draw, which cold doesn't fix. The NaCl and seawater stocks are salt solutions, kept capped at room temperature (*ours*). A cold stock would also need warming before a measurement at room temperature, and would sweat on the deck |
| **The CubXL's reference electrode** (a leak-free Ag/AgCl element, [#365](https://github.com/vertical-cloud-lab/byu-vcl/issues/365)) | Tray A | **No** | Parked in sulfide-free seawater on the deck between nights, about 50 µL to refill a week ([`cubxl_pipettes.md`](../notes/cubxl_pipettes.md)) |
| **Solid Na₂S** for the sulfide stock | Made up on tray A | **No** | "Keep it dry, away from acids" ([`waste.md`](../notes/waste.md#solvents-and-chemicals)): a corrosives cabinet ([#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457)), not a fridge, where it would pick up moisture |
| **ICP-MS tubes:** 0.5 mL, 320 µL each with 20 µL of 1 M HNO₃, capped, nine a night | CubXL to the ICP-MS station, or sent to the Spectroscopic Facility | **No** | Acidified. For metals preserved with HNO₃ to pH < 2, EPA's holding time is 6 months with no cooling ([40 CFR 136.3](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-D/part-136/section-136.3), Table II). The open-tube losses in [`cubxl_pipettes.md`](../notes/cubxl_pipettes.md) are evaporation, which caps fix |
| **ICP-MS acids, tune and calibration standards** | The ICP-MS station ([`icpms.md`](../notes/icpms.md)) | **No** (*ours*) | Acids stay in the hood and the acid cabinet. Check each standard's certificate: if one ever asks for 2-8 °C, it goes in the lab fridge, in a sealed bag apart from the paste |
| **Alloy powders:** 204 feedstock jars, 377 atomized lots ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)) | The Shuttles' jar trays, the powder room | **Never** | AlSi10Mg is a flammable solid that releases flammable gas in contact with water (H228, H261; [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)). A jar taken cold into room air collects condensation, which oxidises fine powder and can make hydrogen. A fridge's compressor and fan are also an ignition source, and its coils gather dust. Powder stays dry, at room temperature, under argon |
| **IPA:** sieve wash, bar rinse, Form Wash | Sieving cell, wire EDM, tray G | **No** | Nothing about IPA needs cold. BYU's plan: "Flammable chemicals are to be stored in Flammable Storage Cabinets unless permission by the College is otherwise granted" ([lab safety plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf), p. 9). See [#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457) |
| **Weck's etchant** (KMnO₄ and NaOH) | Fume hood | **No** | About 5 mL an alloy tested, so mixed as needed. An oxidizer: "away from IPA and every organic" ([`waste.md`](../notes/waste.md#solvents-and-chemicals)), which a shared fridge can't promise |
| **Form 4 resin** | Tray G | Not checked | Room-temperature storage is usual for SLA resin (*ours*). Check Formlabs' SDS before tray G is bought |
| **BN spray** (aerosol cans) | The atomizer's crucibles | **No** | Room temperature, with the flammables if its propellant is flammable ([#457](https://github.com/vertical-cloud-lab/byu-vcl/issues/457)). A leaking can in a household fridge is the classic way one ignites (*ours*) |
| **Specimens, mounts, retained plates** | Tray J (sample storage) | **No** | Metal at room temperature |
| **Liquid argon** (the ICP-MS station's 180 L dewar) | ICP-MS station | Not this topic | A cryogenic gas, not cold storage. Covered with cylinders ([#458](https://github.com/vertical-cloud-lab/byu-vcl/issues/458)) and its O₂ monitor ([`notes/safety.md`](../notes/safety.md#the-other-safety-assets-ordinary-extinguishers-showers-o2-monitors)) |
| **Food and drink** | | **Never in the lab zone** | §3 |

**So the lab needs one small fridge at most.** It holds a jar or two of paste, and whatever cold item turns up later.
No robot needs to reach it. Paste is a weekday-shift job (the lab's one person on the weekday day shift,
[`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md)), and the paste has to warm
up before use anyway. An automated cold store for the arms (a 4 °C plate hotel) would cost tens of thousands of dollars
for one jar (*ours*), so it isn't proposed.

## 2. Lab-safe or explosion-proof?

**The rule is NFPA 45's "Refrigeration and Cooling Equipment."** The section number moves between editions: §11.3.2 as
[Michigan State](https://ehs.msu.edu/lab-clinic/chem/storage-labeling/flam-lab-fridge.html) cites it, §12.2.2 in
[Harvard's](https://www.ehs.harvard.edu/sites/default/files/refrigeration_freezing%20of_flammable_liquids_fact_sheet.pdf)
and Duke's guides. NFPA 45's own text wasn't read here (it's free to read after registering with NFPA). As these
offices paraphrase it:
- **A unit used to store or cool flammable liquids, even temporarily, must be designed for it.** A household
  refrigerator must not be used for that.
- **Two kinds qualify:**
  - **Laboratory-safe, or flammable-material storage.** "All electrical components and compressors located outside
    of the refrigerated storage compartment" (Michigan State), so vapour *inside* can't find a spark. It does nothing
    about the room's air. Such units are approved for flammable storage by UL or another agency
    ([Illinois](https://drs.illinois.edu/SafetyLibrary/FlammableLiquids/)).
  - **Explosion-proof.** No spark inside or outside, "required only when storing flammable materials in an area with
    an explosive atmosphere" (Illinois): a hazardous (classified) location under the NEC, Articles 500-502 (the 2023
    NEC in Utah from 2026-07-01,
    [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).
    Michigan State: "Explosion-proof refrigerators are not commonly required in research facilities."
- **Michigan State also asks for every lab fridge to be marked** "SAFE FOR FLAMMABLE STORAGE" or "UNSAFE FOR
  FLAMMABLE STORAGE".

**For this lab:**
- **Lab-safe, recommended.** Strictly it's required only if a flammable liquid goes in, and nothing in §1 needs to.
  But a fridge's contents drift, and the difference is about $2,000 over a household compact (*ours*). Even a lab-safe
  unit needs the College's permission before a flammable goes in it, under BYU's p. 9 rule above.
- **Explosion-proof, not needed.**
  - **The fridge stands on the general floor,** outside any area the dust hazard analysis classifies
    ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
    No solvent room is planned.
  - **And an explosion-proof unit wouldn't be rated for the powder room anyway.** The ones on the market are rated for
    vapours: Class I, Division 2, Groups C and D
    ([VWR](https://www.avantorsciences.com/us/en/product/40101125/vwr-hazardous-location-explosion-proof-laboratory-refrigerators-standard-series-with-natural-refrigerants)),
    or Class I, Groups C and D and Zone 1, Group IIB
    ([Thermo Fisher](https://assets.thermofisher.com/TFS-Assets/LED/brochures/Explosion-Proof%20LR-F%20Brochure%2060Hz%200116.pdf)).
    No listing found covers Class II, Group E, the class for metal dust. So: **no fridge in the powder room, in an
    inerted enclosure, or in any area the dust hazard analysis classifies.**
- **Away from the powder, and its coils kept clean.** The condenser fan pulls room air through the coils. Where
  aluminium dust may be about, they are a place for it to collect next to a warm motor. Vacuum them with the lab's
  combustible-dust vacuum when the dust is checked (*ours*), never with compressed air (the SDS's rule,
  [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#3-safety-systems-wed-build-in)).
- **Strapped down.** The site is Seismic Design Category D, and the code wants hazardous-materials shelving braced and
  anchored (IFC §5003.9.9, [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#electrical-and-seismic)).
  BYU's plan asks the same of shelving, and says "Do not store chemicals above shoulder level" (p. 9). An under-counter
  unit meets that by its height.
- **Watched remotely.** The lab runs lights-out, so a warm fridge should raise an alarm like everything else
  ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)).
  - **Best:** the unit's own alarm contacts, if it has them.
  - **Otherwise:** a probe through its access port, read by a Pico W outside the cabinet and published over the lab's
    MQTT, as the colour sensor already is. Alarm above 8 °C for an hour (*ours*, from the paste's range).
  - **Never a battery logger or Wi-Fi sensor inside** a flammable-material unit: that puts back the ignition source
    the design keeps out.

**Where on #318's floor** ([`placements/cold-storage-and-food.tsv`](placements/cold-storage-and-food.tsv)): x 200,
y −9100 mm, south of the fume hood, door facing north. It is near the hood, the shower and the chemistry, and:
- 1.5 m south of the hood's shower and eyewash, on the side away from the aisle, so not in the way to it
  ([`safety_other.py`](../safety_other.py));
- 1.7 m from the machining cell's fence, and off the MiR corridor to its dock ([`machining.py`](../machining.py));
- about 3.2 m from the DED, the nearest powder station, and 7 m or more from the rest.

It needs one 115 V receptacle (a 5 cu ft unit draws about 1.2 A,
[VWR](https://www.avantorsciences.com/ca/en/product/18374775/vwr-plus-series-flammable-storage-undercounter-refrigerators)),
on a power drop from the cable tray like the stations'. In the 6,000 and 10,000 ft² buildings it takes the same spot.
In the 3,000 ft² one that spot is the south wall, so it stands against the wall behind the hood (the TSV gives both).

## 3. Labels, signs and the rule on eating and drinking

**What OSHA requires** ([1910.141](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.141)) wherever
employees may eat on the premises:
- (g)(2): "No employee shall be allowed to consume food or beverages in a toilet room nor in any area exposed to a toxic
  material."
- (g)(4): "No food or beverages shall be stored in toilet rooms or in an area exposed to a toxic material."
- (g)(3): food waste in smooth, corrosion-resistant, easily cleaned receptacles with a tight-fitting cover, emptied
  at least once each working day.
- (b)(1)(i): potable water "for drinking, washing of the person".

**What the Laboratory standard's appendix recommends** ([1910.1450 App. A](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450AppA),
non-mandatory, from the National Research Council's 2011 *Prudent Practices*):
- "Eating, drinking, smoking, gum chewing, applying cosmetics, and taking medicine in laboratories where hazardous
  chemicals are used or stored should be strictly prohibited" (§5.1).
- "Laboratory refrigerators, ice chests, cold rooms, and ovens should not be used for food storage or preparation"
  (§5.1); "Do not store food or beverages in the laboratory refrigerator" (§4.2).

**Why it matters here:**
- The powder is the obvious exposure: aluminium dust has a PEL of 15 mg/m³ total
  ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)).
- The CubXL's corrosion coupons are copper-nickel and nickel aluminium bronze (C71500 and C95800,
  [`cubxl_corrosion.md`](../notes/cubxl_corrosion.md)), and the benches hold nitric acid and permanganate.
- Hand to mouth is the route this rule closes.
- BYU's own plan ([lab safety plan](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf)) says nothing
  about food or refrigerators, so the vertical lab's Chemical Hygiene Plan
  ([#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454)) has to.

**The rule, for the Chemical Hygiene Plan:**
1. **In the lab zone, no** eating, drinking (water included), chewing gum or tobacco, vaping, applying cosmetics or lip
   balm, handling contact lenses, or taking medicine.
2. **No food, drink, cups, bottles or utensils stored in the lab zone,** in a fridge, a drawer, a tray or a pocket.
3. **Lab equipment is never used for food:** the lab fridge, the ovens, the furnace, the hot block, the ice from any
   lab ice maker, lab glassware.
4. **Leaving to eat:** gloves and lab coat off at the gowning point
   ([#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)), hands washed at the exit's sink
   ([#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462)), then the break room. The break-room sink is for
   dishes, not for washing powder off.
5. **Food waste** only in the break room's covered bin, emptied every working day.
6. **It applies to everyone:** staff, the person called in at night, contractors and visitors
   ([#468](https://github.com/vertical-cloud-lab/byu-vcl/issues/468)). Remote users never enter, so nothing changes
   for them.

**Where the lab zone ends:**
- **Inside it:** the lab floor with the Shuttles or the array, the powder room, the plant room, receiving and staging,
  the workshop and the waste station. Anywhere powder, chemicals or samples go, including the robots' routes.
- **Outside it:** the break room, and the control room and offices if they are walled off with a door, hold no samples
  or chemicals, and are entered after de-gowning. Closed drinks there are a choice for the safety professional
  (question 3 below).
- **Restrooms are outside it but not for food:** OSHA bans eating and storing food in toilet rooms too.

**The labels and signs:**
- **Each lab fridge (and freezer, oven, furnace, ice maker):** "No food or drink to be stored in this refrigerator"
  ([Brady 45233](https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233),
  $31.79 for 100). Lab-safe units come marked for flammable storage; a household unit gets "UNSAFE FOR FLAMMABLE
  STORAGE" as well. A contents list goes on the door: item, owner, date in, date to discard (*ours*). The contents
  count toward the control area's inventory like any other storage.
- **The break-room fridge:** "Food only: no chemicals, samples or lab items" (*ours*; printed in-house).
- **Each person door into the lab zone:** a "No eating or drinking in this area" sign, 14 × 10 in aluminium, at eye
  level beside the door ([Zoro, Lyle LCU5-0166-NA](https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/),
  $10.49; [Staples, National Marker N306AB](https://staples.com/notice-signs-no-eating-or-drinking-in-this-area-graphic-10x14-040-aluminum/product_559395),
  $26.79). It sits with [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452)'s PPE sign at the same doors,
  so the two can share one panel.

## 4. A break room outside the lab zone

**What it holds** (*ours*):
- a household fridge;
- a sink with hot and cold water, for dishes (the hand-wash sinks at the lab's exits are
  [#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462));
- drinking water, from the sink's tap or a bottle filler;
- a microwave and a kettle;
- a table for the shift;
- a covered bin.

**Size:** the lab has one person on the weekday day shift at round 11, and 5-6 FTE at ten a day (2.5-3 with crucible
robots), per [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md). So **about 100
ft² at first and 170 ft² at ten a day** (*ours*: a counter run plus about 25 ft² a seat).

**Where, in each building.** Coordinates are in feet, in
[`small_footprint.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small_footprint.py)'s frame:
origin at the building's south-west corner, x east, y north. Its green rooms are "one way the rest could go, not a
design", and so is this.

| Building | Where the break room goes | Size | Its nearest lab room |
|---|---|---|---|
| **About 3,000 ft²** (74 × 41 ft) | **Not on the floor.** Round 11's floor and the 5.6 ft service strip take all of it. **Take a unit with a built office** and use that: the small units listed come with 357-1,644 ft² of office (Ironworks Bldg 2, Skyline Bldg 1, the Orem sublease, [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)). Otherwise the building has to be about 100 ft² bigger, or the person takes breaks off site | 100 ft² | the floor itself, through one door |
| **About 6,000 ft²** (100 × 60 ft) | **The west end of "control room, lockers":** x 0-12, y 48.6-60, with outside walls north and west. The control room and lockers keep 22 × 11.4 ft (251 ft²), and stand between the break room and the floor, so de-gowning comes first | 137 ft² | the powder room, about 73 ft away |
| **About 10,000 ft²** (125 × 80 ft) | **The north-west corner of "control room, offices":** x 0-14, y 68-80, outside walls north and west. The offices keep 672 ft² | 168 ft² | the powder room, about 82 ft away; PR #344's array is across the building, at its own heights: 8 units of 15.15 m or, under 36 ft, 13 of 10.5 m |
| 20,000 ft² ([`footprint.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/footprint.py)) | In the 1,980 ft² of offices, control room and gallery ([`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md#6-floor-area)) | 170 ft² | |

**Things that follow from the building:**
- **Reach it without crossing the floor.** Neither figure draws a person door, so put one on the north or west wall,
  at the break-room end (*ours*). The break room is then reached from outside or through the control room, and the lab
  zone starts at the control room's door.
- **Under a 36 ft roof, a new room is a room inside the building**, with its own lid. It will very likely need its own
  sprinkler heads, as [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#4-what-else-to-look-for-in-a-building)
  notes for lab rooms under ESFR (not confirmed). A built office avoids this, which is another reason to prefer one.
- **Put it on the restrooms' wet wall** (*ours*). The sink then shares their supply and drain. "A new warehouse shell
  has lights, ESFR sprinklers, restrooms, docks and some power, and little else"
  ([`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md)).
  A drain anywhere else means cutting the slab, which needs the landlord's consent and a slab that isn't
  post-tensioned ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#4-what-else-to-look-for-in-a-building)).
- **Its counter receptacles are near a sink,** which brings GFCI rules: [#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466).
- **No robot route and no lab storage in it,** and no lab trolley parked in it.

## 5. What to buy and do

| Item | Required or recommended (the rule) | Count | Where | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| **Lab-safe (flammable-material storage) fridge, about 5 cu ft, under-counter** | **Recommended.** Required only if a flammable liquid is kept or cooled in it, even briefly (NFPA 45, refrigeration and cooling equipment; §11.3.2 or §12.2.2 by edition). Flammables in it also need the College's permission (BYU plan, p. 9) | 1 | #318 floor: x 200, y −9100 mm, south of the fume hood. In each building: on the lab floor near the fume hood | **$2,349** ([ABT-FRP-04, Global Industrial](https://www.globalindustrial.com/p/premier-undercounter-freestanding-flammable-storage-refrigerator-5-cu-ft-abt-frp-04)) to **$2,779** ([Corepoint White Diamond, Global Industrial](https://www.globalindustrial.com/p/white-diamond-series-undercounter-flammable-storage-refrigerator-5-cu-ft)) | Temperature on the dashboard; clear out expired stock and vacuum the coils quarterly; defrost yearly (*ours*). Power: a few dollars a month (*ours*) |
| *Or:* two-part solder paste, and no lab fridge | Recommended if nothing else needs cold: more than 24 months unrefrigerated before mixing (Chip Quik) | | Tray H's stock, at room temperature | Similar to jar paste (*ours*; [Mouser](https://www.mouser.com/new/chip-quick/chipquick-two-piece-solder-paste/)) | Mix one kit at a time |
| Explosion-proof fridge | **Not needed:** only for a fridge inside a classified location (NEC Articles 500-502). None is planned, and none found is rated for metal dust (Class II, Group E) | 0 | | $4,528 plus a $245 surcharge, 14 cu ft ([ABT-HC-ERP-14, Zoro](https://www.zoro.com/american-biotech-supply-refrigerator-explosion-proof-application-abt-hc-erp-14/i/G802485835/)) | |
| Fridge temperature alarm: the unit's alarm contacts, or a probe with a Pico W outside the cabinet, on the lab's MQTT | Recommended (*ours*): the paste's 3-8 °C ([Digi-Key](https://www.digikey.com/en/products/detail/chip-quik-inc/SMD291SNL10/2057272)), and the lab's rule that alarms reach someone ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#running-it-remotely)) | 1 | On the lab fridge | Under $20: a [Pico W](https://www.adafruit.com/product/5526) and a [DS18B20 probe](https://www.adafruit.com/product/381) (Adafruit), or $0 with built-in contacts | Check the reading against a thermometer yearly (*ours*) |
| "No food or drink to be stored in this refrigerator" label, and the flammable-storage marking | Recommended: 1910.1450 App. A §4.2, §5.1 (non-mandatory); safe/unsafe marking as EHS offices citing NFPA 45 ask (Michigan State) | 1 per lab fridge, freezer, oven, furnace | On each door | $31.79 for 100 ([Brady 45233](https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233)) | Replace when worn |
| "No eating or drinking in this area" sign | Recommended: it posts the rule 1910.141(g)(2) and (g)(4) make mandatory | 1 per person door into the lab zone: about 1-2 at 3,000 ft², 2-3 at 6,000 and 10,000 (*ours*) | Beside each door, at eye level, with #452's PPE sign | $10.49 each ([Lyle, Zoro](https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/)) to $26.79 ([Staples](https://staples.com/notice-signs-no-eating-or-drinking-in-this-area-graphic-10x14-040-aluminum/product_559395)) | None |
| **The rule in the Chemical Hygiene Plan, and training** | **Required:** 1910.141(g)(2) and (g)(4); a Chemical Hygiene Plan for the parts that are a laboratory (1910.1450(e), [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)), reviewed at least yearly (1910.1450(e)(4)) | 1 | [#454](https://github.com/vertical-cloud-lab/byu-vcl/issues/454)'s plan | Staff time: about an hour to write (*ours*) | A few minutes in each person's training; yearly review |
| **Break room** | Recommended. The rule it serves is required: if people eat on site, it has to be outside any area exposed to a toxic material (1910.141(g)(1)-(2)) | 1 | §4: the built office at 3,000 ft²; x 0-12, y 48.6-60 ft at 6,000; x 0-14, y 68-80 ft at 10,000 | $0 in a built office. A new room-in-a-room needs walls, a door, a lid, a light and likely a sprinkler head: a contractor's quote, not priced here | Cleaning, with the building's janitorial (*ours*) |
| Break-room fridge, household top-freezer, about 18 cu ft | Recommended: food needs somewhere outside the lab (1910.141(g)(4)) | 1 | Break room | $449 ([Vissani MDTF18WH, Home Depot](https://homedepot.com/p/Vissani-18-0-cu-ft-Top-Freezer-Refrigerator-in-White-MDTF18WH/314197170)) to $808 ([Whirlpool WRT318FZDW, Home Depot](https://www.homedepot.com/p/Whirlpool-18-2-cu-ft-Top-Freezer-Refrigerator-in-White-WRT318FZDW/205730499)) | Weekly clear-out (*ours*) |
| Break-room sink, hot and cold, with base cabinet | Recommended (*ours*). Not the hand-wash sink at the lab's exit ([#462](https://github.com/vertical-cloud-lab/byu-vcl/issues/462)) | 1 | Break room, on the restrooms' wet wall | Not priced: a plumber's quote. Far more if the slab must be cut for a drain | None beyond cleaning |
| Drinking water: the sink's tap, or a bottle filler | **Required:** potable water for drinking (1910.141(b)(1)(i)); in the break room, not the lab (*ours*) | 1 | Break room | $0 with the sink | Filter changes, if a filler is fitted |
| Covered food-waste bin | **Required** where food is allowed: smooth, cleanable, tight cover, emptied each working day (1910.141(g)(3)) | 1 | Break room | Tens of dollars (*ours*) | Emptied every working day |
| Microwave, kettle, table and chairs | Optional (*ours*) | 1 set | Break room | A few hundred dollars (*ours*) | None |

**In total:** about $2,400-2,900 on the lab side, or about $100 of labels and signs with two-part paste and no fridge. About $500-850 plus
the sink's plumbing on the break-room side, if the unit already has an office to put it in.

## 6. Questions for a safety professional or the fire marshal

1. **The fridge's type.** Does BYU, or whoever runs the lab, require every new lab fridge to be flammable-rated even
   when nothing flammable is planned for it? Would the College permit a flammable in it (the plan's p. 9 rule)?
2. **Its spot.** Will the dust hazard analysis classify any area around the powder stations (NEC Article 502,
   Class II)? If so, is x 200, y −9100 mm outside it, and how often should a fridge's coils be cleaned where aluminium
   dust may be about?
3. **Where the food rule ends.** May closed drinks be kept in the control room, if it is walled off, holds no samples
   or chemicals, and is entered after de-gowning? Or is the break room the only place?
4. **The break room's construction.** If it is a new room inside a 36 ft ESFR building, does it need its own sprinkler
   heads under its lid, and anything else for a room built inside a high bay?
5. **The paste.** Is lead-free SAC305 paste in a lab fridge, at a jar or two, worth listing on the hazardous materials
   inventory, or is it below anything the fire code counts?

## Sources

**Repo**, on PR #318's branch unless a commit is given:
- [`notes/waste.md`](../notes/waste.md), [`notes/cubxl_pipettes.md`](../notes/cubxl_pipettes.md),
  [`notes/icpms.md`](../notes/icpms.md), [`notes/safety.md`](../notes/safety.md), [`README.md`](../README.md);
- [`safety_other.py`](../safety_other.py) (shower, hood and powder-station positions) and
  [`machining.py`](../machining.py) (the machining cell and its dock);
- PR #344 at `13e3002`: [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/zoning-and-safety.md),
  [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/needs.md),
  [`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/13e3002/facility/utilities.md);
- the branch stacked on it at `a8c4d41`: [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md),
  [`small_footprint.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small_footprint.py),
  [`sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md);
- BYU Engineering's [Laboratory & Shop Safety Plan (Including Chemical Hygiene Plan)](../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf),
  p. 9, "Chemical Storage".

**Rules:**
- OSHA [1910.141](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.141),
  [1910.1450](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450) and its
  [Appendix A](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.1450AppA);
- EPA [40 CFR 136.3](https://www.ecfr.gov/current/title-40/chapter-I/subchapter-D/part-136/section-136.3), Table II;
- NFPA 45 as paraphrased by [Michigan State](https://ehs.msu.edu/lab-clinic/chem/storage-labeling/flam-lab-fridge.html),
  [Harvard](https://www.ehs.harvard.edu/sites/default/files/refrigeration_freezing%20of_flammable_liquids_fact_sheet.pdf)
  and [Illinois](https://drs.illinois.edu/SafetyLibrary/FlammableLiquids/).

**Products:** linked in the table, read 2026-12-01.

**Not done or not verified:**
- NFPA 45's own text, and which edition Utah's fire code calls up;
- whether any listed fridge is rated for Class II, Group E (none found);
- Formlabs' storage temperature for Form 4 resin;
- the break room's construction cost;
- energy use of the two fridges.
