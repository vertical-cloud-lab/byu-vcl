# Procurement pack: the infrastructure (VLMs, robots, docks, power, gas, hoods, cameras, packaging, jars, ICP-MS, safety equipment)

Part of Sterling's ask on PR #318 (2026-11-07): "find all the contact information, specs, requests, etc. for the
individual parts ... Include specific emails and answer the typical questions people would be asking us in order for
them to give a budgetary quote." This file covers the lab's **infrastructure**. The instruments are in
`characterization.md` and `production.md`. The answers every vendor asks for (who, where, utilities, budget, timeline,
purchasing) are in [`lab_answers.md`](lab_answers.md); each section here answers only what is specific to the product.
The machine-readable list is [`infrastructure.csv`](infrastructure.csv). The build-it-ourselves question is in
[`build_our_own_vlm.md`](build_our_own_vlm.md).

**Conventions.**
- **Checked** is 2026-11-07 UTC, from 04:00 to 07:30. **Via Pi** says whether the page was fetched through the
  stream-cam Pi because the runner was blocked (403, 404 or a JS-only page), one fetch at a time, nothing left on its disk.
- **[to confirm]** marks a site fact only the lab can supply, or a contact detail that a search snippet gave and no
  official page confirmed. **Check every number before sending an email.**
- **Second pass (2026-11-07, about 22:15-23:00 UTC):** every contact below is marked `(verified: <url>, 2026-11-07)`, `(partial: ...)` or `(unverified: <reason>)`; the CSV has `contact_status` and `contact_status_note` columns. Contact status is about the vendor's own page only; nothing was sent or submitted.
- **Business contacts only.** For the lab's existing quotes (Kardex via Hoj Engineering; Modula via Outsource
  Equipment) the thread is cited, not the addresses: [issue #53](https://github.com/vertical-cloud-lab/byu-vcl/issues/53),
  comments [4165070381](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4165070381),
  [4165074412](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4165074412) and
  [4179678435](https://github.com/vertical-cloud-lab/byu-vcl/issues/53#issuecomment-4179678435).
- **Every vendor is also asked** (and every draft below says so in one line): the preventive-maintenance schedule,
  consumables and spares with prices, a service-contract price, and the response time in Utah. The lab is modelling
  upkeep over years (`notes/upkeep.md`). The safety batch's drafts (sections 22-41) ask only the parts that apply:
  all of it for the showers, the gas detection, the collector and the plumbing; less, or nothing, for catalogue
  goods, rentals and services. Since 2026-12-01 [`lab_answers.md`](lab_answers.md) also asks every quote for the
  **sound level at 1 m**, and the drafts for the loud machines (the VLMs, the compressor, the chiller, the
  collector) ask it outright (`safety/exposure-monitoring.md` §4).
- Specs are the maker's published figures where cited, and the model's numbers (`vertical-lab/notes/`) where it says so.
- **Safety batch (sections 22-41, 2026-12-01).** Items, counts, prices and links come from the safety docs merged into PR #318 (`vertical-lab/safety/*.md`, their `placements/*.tsv`, `notes/point_of_use.md` and `notes/safety.md`). Their prices were read on vendor or reseller pages, or only in search snippets (marked), on 2026-12-01; *ours* marks the docs' own estimates. **Contacts were looked up afterwards** (2026-12-01, on the makers' own pages and locators, from the runner: no Pi, no form submitted, names of individuals left out) and are tagged verified, partial or unverified like the rest; the sellers this pack had already verified (Uline §19, Airgas §11, Labconco §12) are cited, and contractors the lab must choose (plumbing, fire alarm, the arc-flash engineer, a hood certifier, a CIH) read **to choose**. Counts are for #318's two Shuttles in a 3,000 ft² building unless a row says "3,000 / 6,000 / 10,000 ft²". Where the docs disagreed or left a count open, the count is the **combined bill's** (`safety/README.md` and `safety/out/bill.json`, 2026-12-01, "One count and one spot"), and the text says so. Nothing was sent.

## Contents

| # | Section | Qty | Pi needed |
|---|---|---|---|
| 1 | Kardex Shuttle XP 500 (9,150 mm) and Shuttle 700/1000 | 2 | yes (contact page) |
| 2 | Modula Lift (9,100 or 9,300 mm; MC50D, MC75D, MC1000D; Bay M and XL) | 2 | yes (contact, dealers) |
| 3 | Used-VLM dealers | 1-2 | no |
| 4 | Teradyne Robotics: MiR250 and UR10e | 2 + 2 | tried (JS pages) |
| 5 | Robotiq 2F-85 | 2 | no |
| 6 | Intel RealSense D405 | 2 | tried |
| 7 | Stäubli CombiTac | 12 tray halves + 14 docks (12 slots, 2 bays) | tried |
| 8 | Tray UPSs: Vertiv Liebert PSI5 and GXT5 lithium-ion; Eaton 9PX Li-ion and 5PX G2 as the alternative | 12 (6 + 5 + 1) | no |
| 9 | Parker Balston UHPN2-1100 nitrogen generator | 1 | no |
| 10 | Thermo ThermoFlex 900 chiller | 1 | no |
| 11 | Gas supply: Airgas, Linde, Norco | | no |
| 12 | Labconco Protector XStream, 4 ft | 1 | no |
| 13 | Sentry Air 24 in ductless hood | 1 | no |
| 14 | Tray glovebox: Vigor and others | 1 | no |
| 15 | Stream cameras: Raspberry Pi 5, HQ Camera, Camera Module 3 Wide | 28 (24 on 12 trays, 2 in each bay) | no |
| 16 | PiKVM V4 Mini | 1+ | no |
| 17 | Primera LX500c + AP380 | 1 + 1 | no |
| 18 | Zebra ZD621t | 1 | tried |
| 19 | Uline H-190 impulse sealer | 1 | no |
| 20 | Powder jars, grounded racks, gasketed cans | hundreds | no |
| 21 | BYU Spectroscopic Facility (Agilent 8900 ICP-MS/MS) | service | yes |
| 22 | Guardian Equipment: showers, eyewashes, mixing valves, drench hoses | 3 showers, 2 hoses, valves | no |
| 23 | Amerex: Class D and ABC extinguishers, and their service | 9 + 2 wheeled + 4 ABC | no |
| 24 | PureAire: oxygen monitors, an MPS hydrogen head | 8 + 1 | no |
| 25 | Hydrogen and leak detection: CTI, ACI, Honeywell, Macurco, RLE, ASCO | 7-11 heads (5 / 7 / 9 roof + 2 Shuttle), 1 controller | no |
| 26 | Justrite: cabinets, safety cans, cylinder brackets | 2 cabinets, 9 trays, 12 brackets | no |
| 27 | Master Lock and Brady: lockout, labels, spill kits, tape | 2 stations, 50 locks | no |
| 28 | Electrical safety hardware and the arc-flash study | 1 study, 12 tray switches | no |
| 29 | 3M: respirators, PAPR, fall protection | 3 wearers, 1 PAPR, 2 harnesses | no |
| 30 | AirGradient monitors and a rented TSI DustTrak | 27 + 1 outdoor | no |
| 31 | Dust collection: Diversitech, Ruwac, Fike/RICO, Labconco XPert (Stäubli: none) | 1 collector | no |
| 32 | Static control and bonding: McMaster-Carr, DENIOS, Newson Gale, Desco and others | 12 bars, 5 leads, floor | no |
| 33 | Aerial lift rental and fall-protection training | rent 2 weeks a year | no |
| 34 | Gas-cylinder hardware: Matheson, Saf-T-Cart, Harper, Victor, Accuform | 2 manifolds, 1 valve | no |
| 35 | Hand-wash sinks and tempered water | 2 sinks (1-3 by building), 1 heater | no |
| 36 | Lab-safe fridge and break-room items | 1 | no |
| 37 | Egress, fire alarm, e-stops and emergency information | building-dependent | no |
| 38 | First aid, burn care, AED, hot-work blankets | 6 posts | no |
| 39 | Spill, sharps, PPE, gowning, visitor and sign supplies | many | no |
| 40 | Chemical inventory, SDS stations, labels, hood checks | 1-3 stations | no |
| 41 | Services: CIH survey, lab analyses, clinics, training | service | no |

---

## 1. Kardex: Shuttle XP 500 (two, 9,150 mm tall), and the Shuttle 700/1000

### 1. What we'd buy
- **Maker and model:** Kardex Shuttle XP 500 (sold now as the Shuttle 250/500; see the model check), **two units**,
  each **9,150 mm (30 ft 0.2 in) tall**, trays **2450 × 864 mm**.
  - **The height is the model's since round 14** (`vlm.UNIT_H`; Sterling, PR #318, 2026-11-20: "maybe something
    closer to 30'"). It is 2,550 mm plus 66 steps of 100 mm, so it is on Kardex's grid, inside the Shuttle 250/500's
    published 2,550-30,050 mm (`notes/kardex_height.md`). If 30 ft is a cap rather than a target, the grid gives
    9,050 mm.
  - **The building:** a 36 ft (10.97 m) clear high bay, the one the safety sections (22-41) assume. That leaves 1.82 m
    over a unit's roof, under roof steel the model hangs its high-bay lights from at 10.2 m. A 9.15 m unit needs 31.5 ft
    to the sprinkler deflectors under NFPA 13's 18 in, or 33.0 ft under ESFR's 36 in (`notes/kardex_height.md`).
  - **Earlier rounds:** rounds 3-13 drew the unit 3,950 mm tall, the tallest under #53's 13 ft. The April 2026 quote was
    for a unit under 13 ft.
- **Trays: 18 to start,** 8 in Shuttle 1 and 10 in Shuttle 2 (`notes/tray_plan.md`, round 14).
  - The 15 trays of rounds 7-11 keep their slots. Round 14 added three passive stores at the new height: a second sample
    store (S) and two more powder racks (P, Q).
  - **12 trays are powered** and carry instruments. **6 are passive stores:** 1,506 powder jars in four racks, and
    two sample stores.
  - **21.4 m of column is left free,** 5.1-5.5 m in each of the four columns. That is room for about **48 trays in the
    two units**, 24 a unit, by PR #344's slot rule at 9,150 mm (*ours*, re-run from `facility/footprint.py`).
  - The tray type quoted in #53 is the Strong, 500 kg per tray (the quote says 490).
- **Load at 9,150 mm** (*ours*, from the figures in `notes/kardex_height.md`):
  - **About 4.0 t a unit, empty.** Kardex's order sheet gives 2,936 kg without trays at 6,750 mm, scaled here by height.
  - **The trays** weigh 35, 47 or 58 kg each (light, medium or strong), from the same order sheets.
  - **Shuttle 2, the fuller unit,** with 10 strong trays each at #53's 490 kg: about 9.5 t, or **11 kN/m² (230 psf)** on
    the 2,780 × 3,074 mm footprint. With its column filled (24 trays): about 17 t, 20 kN/m² (410 psf).
  - **Kardex's cap,** "TOTAL UNIT LOAD (Unit Capacity): 70000 kg", would be about 85 kN/m² (1,770 psf). So the trays
    and the floor limit the load, not the unit.
- **Price per vertical foot (published):** Kardex's cost guide (2025-12-11) says a VLM "will cost you around
  $6,000 - $8,000 per vertical foot, as a starting point", and "The baseline price for a standard Vertical Lift Module
  is around $95,000".
  - **By that rule,** a 30 ft unit is about **$180,000-240,000** (*ours*). The April 2026 quote was $97,000 for one unit
    under 13 ft, about $7,500 a foot (*ours*).
  - **The same guide says height is the cheap part:** "Extending the static storage height is relatively
    inexpensive", and "Most of the expense is in the controls, lift mechanism, and access opening". So the 17 ft
    added may cost less than the rule implies.
  - **Ask for the price at 9,150 mm,** and per 100 mm step (question 17).
- **Options we need (open):** a **996 mm opening** (the used XP 500 listing, "Bedienöffnung frontseitig auf 833 mm,
  Höhe 996 mm") where the usual product height is 727.5 mm; **full tray extraction** at the opening; a **rear opening**
  for a second robot; powered tray at the opening (Kardex powers a tray in its slot and at the opening but not in
  transit, #53).
- **Role:** the lab's backbone. Instruments stand on trays; the VLM brings a tray to the opening and a UR10e on a MiR250
  loads it. Cited to the `README.md` round-9 section and `notes/kardex_opening.md`, `notes/tray_plan.md`.
- **Alternative to ask about:** the **Shuttle 700 and 1000** (taller product height; the Shuttle 1000's mesh-box trays
  imply about 1 m, `notes/kardex_opening.md`).
- **Model check (2026-11-07):** **current**. Kardex's Shuttle page now lists the line as the Kardex Shuttle 250/500, 700 and 1000 (560, 725 and 1,000 kg per tray), without "XP" in the name, and names no successor. Since 2025 the Shuttle ships with Kardex's new TIC control system, "a significant update" to Logicontrol, with a 12.1 in touch panel, the ILA application programming interface and a faster shutter (North America from spring 2025), so the interface our scheduler and robot talk to has changed. Ask whether today's Shuttle 500 is the XP 500 we priced, whether its 560 kg tray rating replaces the 490 kg in the quote, and for the ILA documentation. (<https://www.kardex.com/products/vertical-lift/kardex-shuttle>, <https://www.kardex.com/en/company/news/kardex-introduces-the-upgraded-vertical-lift-module>)

### 2. Published specs that matter for integration
- **Height:** Shuttle 250/500 units come 2,550-30,050 mm tall in 100 mm steps; the Shuttle 700 and 1000 come
  2,550-20,050 mm (factsheet 8103-US-2112, 2024; Shuttle XP brochure, 2014). Kardex's global page adds "standard device
  heights extending up to 30 m" (`notes/kardex_height.md`).
- **The room over a unit:** "The required room height (unit height + 20mm /0.79") is the absolute minimum measure"
  (the order sheet). For ours that is 9,170 mm. How the top modules go in with 20 mm to spare is not published.
- **Raising a unit later:** the 2014 brochure says "The height of the unit can be modified quickly and easily, and
  additional access openings can be retrofitted to meet future needs". Kardex's page now says only that the Shuttle
  "can be expanded or adapted at any time without disrupting ongoing operations". No procedure, cost or downtime is
  published.
- **Load per unit:** "TOTAL UNIT LOAD (Unit Capacity): 70000 kg" (the 2026 order sheet), and "Unit Weight without
  Trays: 2936 kg" for a 6,750 mm unit (SHUTTLE-01-500-2450x864x6750). **No floor pressure or slab specification is
  published.**
- **Seismic:** Kardex lists "Vertical Lift Module Kardex Shuttles up to 15 meters in height" among its standard
  solutions "designed for peak ground acceleration up to 0.5 g-force in accordance with Eurocode 8", with "Robust wall
  bracing and floor anchoring". The order sheet: "External supports are Only for stand-alone units (not for units
  positioned side by side)!" (`notes/kardex_height.md`).
- **Trays:** the POF order sheets give the 2450 × 864 mm Strong tray 500 kg (the #53 quote says 490), and
  992 lb per tray with a 32.8 in floor-to-tray height on the AC's XP 500 quote (#372; `notes/kardex_opening.md`).
  Ratings fall as width grows (265 kg at 3050 mm). **Point-load ratings are not published.**
- **Utilities:** 208 V three-phase (#53); a used 2450 × 864 unit lists 400 V, 17 A (`notes/services.md`).
- **Interfaces:** Kardex's own control software with a host connection (Power Pick Global is Kardex's WMS name; **[to confirm]**); what an API looks like is **not published** (the dealer replies in #53 said software integration is possible and
  priced by the host software).
- **Robot loading and doors:** the opening is at a delivery height of 833 mm with a shutter; there is no published
  robot interface and no door actuation beyond the shutter.
- **Size:** the enclosure is about 2.83 × 3.12 × 9.15 m with its cladding (the model: a 2,780 × 3,074 mm module,
  9,150 mm tall). The model puts the drive bay at 8,890-9,150 mm, its own guess, since Kardex publishes no
  top-section height. Weight: see "Load per unit" above.

### 3. Contact
- **Web form (US):** <https://www.kardex.com/en-us/company/get-in-touch> ("I have a question regarding a system or
  product"); the page lists no email or phone. The same page group has a "find a local contact" route.
- **Address:** Kardex Remstar Support & Service Center, 41 Eisenhower Dr, Westbrook, ME 04092 (verified: <https://www.kardex.com/en/company/kardex-locations>, 2026-11-07; the page gives no phone or email for it).
- **Phone:** **800-639-5805** appeared only in press releases of 2013-2018; no current Kardex US page lists a phone (unverified: the get-in-touch, service, imprint and locations pages show none, 2026-11-07). Third pass, in headed Chromium on the stream-cam Pi: the get-in-touch page (now <https://www.kardex.com/en-us/company_people/about-kardex/get-in-touch>) is a form with no phone; the locations page's "Find a Local Contact" box, searched for "Provo, Utah", returns "105 representatives and distributors" with Europe first and no US phone in its text; the US entries are pins on a map. Still unverified.
- **Regional:** Kardex's own locations page lists US distributor points in MA, MI, CT, NY, CA (Concord) and OH and **none in Utah or the Mountain West**; each links back to the get-in-touch form (verified: <https://www.kardex.com/en/company/kardex-locations>, 2026-11-07).
  The lab's earlier quote came through **Hoj Engineering** (thread cited above). **Hoj Innovations (Hoj Engineering & Sales Co.)**, 862 West Fine Drive, Salt Lake City, UT 84119, is a Utah firm that
  lists Kardex miniload and AS/RS systems; Utah material-handling sales **801-266-8881**, main **(385) 437-6275**, `info@hoj.net`, `inquiry@hoj.net`, Mon-Fri 9-5 MST
  (verified: <https://hoj.net/pages/utah-locations>, <https://hoj.net/pages/contact-us>, <https://hoj.net/pages/automated-storage-retrieval-systems>, 2026-11-07).
  Whether Hoj is an authorized Kardex dealer for the Shuttle VLM, and for Utah, is **unverified**: its pages show the miniload and AS/RS lines but no Shuttle VLM page, and Kardex names no Utah dealer. Ask both.
- **Education programs:** none found.

### 4. Our open questions for them
From `notes/kardex_opening.md` "Ask Kardex" and `notes/lab_r8.md`:
1. The **maximum product height through the opening** on the **Shuttle 700 and 1000**, standard and as a special; and on
   the XP 500, whether the used unit's **996 mm opening** is orderable and what height of goods it takes (we estimate
   856 mm).
2. **Full tray extraction** on the XP 500 2450 × 864 and at a **rear opening**: is it a standard option, and how far does
   the tray come out?
3. The **extraction table's size**, and the **trolley's load** (can it take a 500 kg tray with a 250 kg point load on
   0.47 m²?).
4. The product height and **concentrated-load rating** of the Shuttle 1000's pallet and mesh-box trays.
5. Does a tall opening change the **833 mm delivery height**, or the slots it leaves in the front column of a
   **9,150 mm** unit (the model's upper front column starts at 1,950 mm, over the opening's header)?
6. A **powered tray** at the opening: the dealer offered a quick-connect cord; we want a tray that docks at the opening
   (CombiTac, section 7) without voiding the warranty.
7. **Dock windows** in the column side walls (for the CombiTac dock, about 290 × 165 mm with about 140 mm of depth behind the tray's side and a 75 mm stroke, `notes/coupling.md`; at the 8 exhausted slots and both bays, a second for the duct dock, Ø64 mm and two rod holes, #480) and a **riser** for air, N2, water and vacuum:
   allowed? **Heat:** a stored tray gives off 60-2,800 W; what temperature limit does the enclosure have?
8. **A robot at the opening:** a shutter or light curtain interface (I/O or fieldbus) the robot controller can read.
9. **Seismic anchoring** and the floor load (point loads) for a 9,150 mm unit at a Utah site (details in question 17).
10. PM schedule, consumables and spares with prices, a service contract price, response time in Utah.
11. **Reaching the top of a unit (safety batch, 2026-12-01).** On a 9.15 m (30 ft) unit in the US, the height #318's model now draws, how does a technician reach the drive, the belts, the sensors and the top of the column: an internal ladder or platforms, and with what fall protection? Does Kardex's US procedure allow riding the extractor (EN 15095 §5.2.3.5)? If a lift works outside the unit, how much floor beside or in front of it, and where does the side service panel swing? Are there rated anchors on the unit? What does in-unit fire protection need at height? Where are the drive cabinet and main switch on a 9.15 m Shuttle (the model's drive bay is at 8.89-9.15 m), and can the drive be serviced from inside? (`safety/working-at-height.md` §2 makes the answer a selection criterion.)
12. **Lockout and fire alarm.** Is the main switch lockable; how is the lift parked or blocked for service; is there a lockout on the suppression? Will the unit take a fire-alarm input that stores the tray at the opening and closes it ("store and close"), and shut down on sprinkler flow (IFC §3209)? What suppression inside the unit suits trays of aluminium powder (no water, no CO₂)?
13. **Penetrations and fittings, each needing Kardex's consent:** a hydrogen detector (ppm) in each unit's top section with its cable out through the roof, and a top vent and fan; an O₂ sensor at the service door (nitrogen through the docks; helium on tray M); copper-graphite collector shoes and a bond meter on the lift, so a tray is grounded at the opening; a second window (Ø64 mm, two rod holes) in each slot's side wall for an exhaust dock.
14. **What may ride in a tray,** given Kardex's rule that volatile materials "should never be stored in a VLM": a capped 20 mL vial of 1 M nitric acid, and the Form Wash with Resin Washing Solution (Class IIIB) in place of IPA. And the procedure, and Kardex's service rate, for a glass vial of powder dropped inside a unit.
15. **Sound level at 1 m** in the quote, for a noise survey (`safety/exposure-monitoring.md` §4).
16. **From the combined question list** (`safety/README.md`, "Questions", 2026-12-01, "For Kardex"): does the main switch lock in OFF with an auxiliary contact; is the lift counterweighted; what is Kardex's own lockout procedure, and may anyone but Kardex's technicians enter the column? The clear floor at each unit's swinging service panel isn't clear on #318's floor (the sieving cell stands west of Shuttle 1, the Aconity east of Shuttle 2): how much does the panel need, and can it swing into the 800 mm gap between the units? The aspirating detector's test points at the floor, and one roof penetration for a hydrogen sample pipe that could serve the aspirating smoke detection too; a top vent and fan sized for the trays' heat (460-790 m³/h a unit). Is the lift earthed through its supply cable, and are a tray's bearing surfaces bare metal or coated? How rare is a dropped jar with pocketed racks and the height check; does a powder cloud in a unit trip the aspirating detection and so the suppression (with Fike); on an alarm from the column's own detector, should a tray move at all; and what do the shutter and the extractor do when power fails?
17. **The 9,150 mm configuration (2026-12-01).** The model now draws 30 ft units (section 1), so before the order:
    - **Price:** each unit at 9,150 mm with our 18 trays, and with its column filled (about 24 trays). The price per
      100 mm step (or per vertical foot) added or taken off, and per extra tray; and, if 30 ft is a cap, the price at
      9,050 mm. Your cost guide's "$6,000 - $8,000 per vertical foot" is the only figure we have.
    - **Trays:** how many trays of our heights (slots 150-900 mm tall) a 9,150 mm unit holds by your own layout, and
      whether the support profiles can be fitted only at our slot heights (`notes/tray_plan.md`).
    - **Load and floor:** the unit's weight at 9,150 mm without trays, the point loads under its feet, and the slab,
      flatness and levelness it needs. Does the 70,000 kg unit capacity change with height?
    - **Seismic:** does a 9,150 mm unit meet IBC and ASCE 7 at Provo (seismic design category D, per PR #344; to
      confirm)? Your earthquake page gives 0.5 g to Eurocode 8 for Shuttles up to 15 m. Wall bracing, floor anchoring,
      or both? Do two units 800 mm apart count as "stand-alone" and need external supports? Those would stand in the
      gap a MiR250 turns in. Or does the "additional seismic absorption structure" serve? And stamped calculations for
      the building permit.
    - **Delivery and installation:** how a 9,150 mm unit ships (how many modules, the largest piece's size and
      weight). The door and the floor the installers need, and the lifts and rigging they bring or need from us. How
      the top modules go in when the minimum room is the unit plus 20 mm. Whether the roof's lights (hung at 10.2 m
      in the model, their undersides about 1 m over a unit's roof) or the sprinkler branch lines must move during
      erection. The days on site for two units.
    - **Raising or lowering later:** the procedure, price and downtime to add or remove modules on a unit in service.
      The building isn't chosen: in a 32 ft building under ESFR the tallest unit is 8,750 mm.
    - **Speed, drive and heat:** the time from the top slot (about 8.9 m) to the opening, and the mean delivery time at
      this height, since every tray goes through one opening (#332). Do the drive, its supply (208 V three-phase) or a
      counterweight change with height? How much warmer is the top of the column than the bottom, with a top vent
      (question 16)?
    - **Service:** do the PM schedule, a visit's length or the service-contract price change with height, beyond
      question 11's access to the top?

### 5. Their intake questions, answered
| They will ask | Answer |
|---|---|
| Model and quantity | Shuttle XP 500 (Shuttle 250/500), 2 units, each 9,150 mm tall; 18 trays to start, 8 and 10 (slots per unit: see `notes/tray_plan.md`), with room for about 48 |
| Tray size and load | 2450 × 864 mm; heaviest tray load per the model about 236-500 kg; the HIP and a wire EDM are the heavy items **[to confirm]**. A unit is about 4.0 t empty at 9,150 mm (*ours*), well under the 70 t unit capacity |
| Product height | 727.5 mm standard; we need 856.5 mm (the 996 mm opening) |
| Unit height | **9,150 mm (30 ft 0.2 in)**, on your 100 mm grid (9,050 mm if 30 ft is a cap). The room must be at least 9,170 mm. We plan a 36 ft (10.97 m) clear high bay: 1.82 m over a unit, and 31.5 ft to the sprinkler deflectors under NFPA 13's 18 in (33.0 ft under ESFR's 36 in) **[to confirm the building]**. The April 2026 quote was for a unit under 13 ft, when the model drew 3,950 mm |
| What is stored | Instruments, mostly electric, not goods, on 12 powered trays; and six passive stores on short trays (1,506 powder jars in four racks, and two sample stores) |
| Environment | Indoor, temperature-controlled; heat from instruments up to about 7 kW into the unit with everything on |
| Hazards | Al fines as combustible dust (NFPA 484); sealed jars only; no HF |
| Throughput | Low: a tray fetch every few minutes, not picks per hour |
| Access | One robot opening per unit, plus a rear opening if available |
| Software | Our own scheduler (Python) over an API; no WMS **[to confirm]** |
| Power | 208 V three-phase **[to confirm the panel]** |
| Floor and seismic | Concrete slab **[to confirm]**. At 9,150 mm, about 11 kN/m² (230 psf) under the fuller unit with 10 strong trays at 490 kg each, and 20 kN/m² (410 psf) with its column filled (*ours*). Wasatch Front, seismic design category D-E likely **[to confirm with BYU Facilities]** |
| Install | Delivered to Provo; rigging and installation itemised. Erected under a 36 ft roof, with 1.82 m over each unit **[to confirm the building, its doors and the route in]** |

### 6. Draft email
> **To:** Kardex Remstar US sales (web form, <https://www.kardex.com/en-us/company/get-in-touch>), copy Hoj Engineering
> **Subject:** Budgetary quote: 2 × Shuttle 500 at 9,150 mm (30 ft), 2450 × 864 mm, 996 mm opening, robot loading, BYU (Provo, UT)
>
> Hello,
>
> The BYU Vertical Cloud Lab is planning two Shuttle XP 500 (Shuttle 250/500) units, each 9,150 mm (30 ft) tall, with
> 2450 × 864 mm trays: 18 trays to start (8 and 10), with room for about 48. They hold laboratory instruments that a
> mobile robot loads at the opening, in a 36 ft clear high bay. You quoted one unit under 13 ft through Hoj Engineering
> (April 2026). We would like a budgetary quote, list and academic, valid 90 days, for two, and answers to these:
> 1. The price of a unit at 9,150 mm, and per 100 mm (or vertical foot) added or taken off and per extra tray, now and
>    as a later change. The procedure and downtime to raise or lower a unit in service.
> 2. The tallest product height through the opening on the XP 500 (is the 996 mm opening orderable?) and on the Shuttle
>    700 and 1000.
> 3. Full tray extraction at the front opening and at a rear opening on the XP 500; the extraction table size and the
>    trolley's load.
> 4. Point-load ratings (for example 250 kg on 0.47 m²), and a powered or docked tray at the opening.
> 5. An I/O or fieldbus interface for a robot to read the shutter and tray state.
> 6. At 9,150 mm: the unit's weight, the point loads under its feet and the slab it needs. The seismic anchorage for
>    Provo, Utah (category D likely), and whether two units 800 mm apart need external supports. How the units ship and
>    go in: the largest module, the door, lifts and days on site, and the top modules under the roof. The time from the
>    top slot to the opening. And whether the drive, the supply, the temperature at the top or the service price change
>    with height.
> 7. On a 9.15 m (30 ft) unit in the US, how a technician reaches the drive, belts, sensors and top of the column (ladder or platforms, fall protection, rated anchors, riding the extractor, lift and floor needed), and where the drive cabinet and main switch are.
> 8. A lockable main switch, a lift block and a suppression lockout; a fire-alarm input that stores and closes; suppression suited to aluminium powder; your consent to a hydrogen head, a top vent, an O₂ sensor, lift collector shoes and a second slot-wall window; and the sound level at 1 m.
> 9. Whether the lift is counterweighted; your own lockout procedure, and who may enter the column; the clear floor your swinging service panel needs, and whether it can swing into an 800 mm gap between two units; whether the lift is earthed through its supply cable and a tray's bearing surfaces are bare metal; and what the shutter and the extractor do on a fire alarm and on a power failure.
>
> Please include the preventive-maintenance schedule, consumables and spares with prices, a service-contract price and
> the response time to Provo, Utah. Our site answers are in the attached sheet. Thank you.
>
> [name, BYU Mechanical Engineering, email, phone **[to confirm]**]

### 7. Sources (checked 2026-11-07 UTC)
- [Kardex US get-in-touch page](https://www.kardex.com/en-us/company/get-in-touch), via Pi (the runner's fetch of `/en-us/contact` was a 404).
- [Kardex Shuttle product page](https://www.kardex.com/en-us/products/vertical-lift-module/kardex-shuttle), cited in `notes/kardex_opening.md`.
- Address: [Kardex locations page](https://www.kardex.com/en/company/kardex-locations) (runner, 2026-11-07); the 800-639-5805 phone is from old press releases (<https://www.pr.com/press-release/532174>) and is unverified. Hoj: [hoj.net Utah locations](https://hoj.net/pages/utah-locations) (runner, 2026-11-07).
- [The used XP 500 listing with a 996 mm opening](https://www.lagersysteme-paternoster.de/gebrauchte-lagertechnik/kardex-shuttle-xp500-3050x864-pos-89/), cited in the notes.
- Issue #53 comments cited above.
- Model check: [Kardex Shuttle page, current models](https://www.kardex.com/products/vertical-lift/kardex-shuttle) and [Kardex news, 30 January 2025, upgraded VLM with TIC](https://www.kardex.com/en/company/news/kardex-introduces-the-upgraded-vertical-lift-module) (2026-11-07, runner).
- **The 9,150 mm configuration (2026-12-01, runner):**
  - Kardex's cost guide, ["How Much Does a Vertical Lift Module Cost?"](https://www.kardex.com/en-us/blog/how-much-does-a-vertical-lift-module-cost) (dated 2025-12-11), for the price per vertical foot and the quotes on height.
  - The height range, the room over a unit, raising a unit, the unit's weight and capacity, and seismic, all from PR #318's [`notes/kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/bc3a756/vertical-lab/notes/kardex_height.md) and the sources it quotes. Those are Kardex's factsheet 8103-US-2112, the 2014 Shuttle XP brochure, the POF order sheets at StoreMoreStore, and Kardex's earthquake page.
  - The trays and slots from [`notes/tray_plan.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/bc3a756/vertical-lab/notes/tray_plan.md) (round 14) and `vlm.COLUMNS`.
  - The 24 trays a unit from PR #344's slot rule (`facility/footprint.py` at [`a8c4d41`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/footprint.py), re-run at 9,150 mm).
  - The building, the 1.82 m and the lights from [`safety/out/heights_recheck.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/bc3a756/vertical-lab/safety/out/heights_recheck.md).

---

## 2. Modula: Lift VLMs (9,100 or 9,300 mm; MC50D, MC75D, MC1000D; Bay M and XL)

### 1. What we'd buy
- **Maker and model:** Modula Lift, **two units**; tray types **MC50D (500 kg), MC75D (750 kg) and MC1000D (990 kg)**,
  2,500 × 857 mm; **Bay M (895 mm)** or **Bay XL (1,295 mm)** of product height, against Bay S (695 mm) in the April 2026 quote
  (`notes/lab_r8.md`, "Modula's taller bays").
- **Height: about 9.15 m, to match the Kardex units (section 1).** Modula builds in 200 mm steps from 3,300 mm, so the
  nearest are **9,100 mm (29 ft 10 in) or 9,300 mm (30 ft 6 in)** (*ours*, from the catalogue's steps;
  `safety/working-at-height.md` §2).
  - Under the 36 ft (10.97 m) roof both fit. 9,300 mm needs 32.0 ft to the sprinkler deflectors under NFPA 13's 18 in,
    or 33.5 ft under ESFR's 36 in (*ours*).
  - Modula publishes no clearance over a unit.
  - The April 2026 quote was for one unit under #53's 13 ft.
- **Trays:** the same **18 to start** (8 and 10; section 1), with room for more. How many of our trays a 9,100 or
  9,300 mm Lift holds is Modula's to say: PR #344's slot rule is for Kardex's columns.
- **Price:** the April 2026 quote was $118,000 for one unit under 13 ft (#53). Modula publishes no price per foot;
  ask for the price per 200 mm module.
- **Role:** the alternative to Kardex. A taller bay would fit the Lasefinity Fusion X and the Parker Balston generator
  (Bay M), and the Sharebot MetalONE and Kings 3D DiMetal-100 (Bay XL).
- **Options to ask:** Modula's **Robot Interface** (anthropomorphic robots) and **AMR integration**, Modula
  **OPC-UA Telemetry**, Climate Control, and the Modula Lift's powered tray options.
- **Model check (2026-11-07):** **current**. Modula's September 2025 US Lift catalogue still lists the MC50D, MC75D and MC1000D (500, 750 and 990 kg, 857 mm deep) and Bay S, M and XL (695, 895 and 1,295 mm). It gives the MC1000D tray as 2,460 mm wide, not 2,500, and the unit footprint as 2,917 × 3,165 mm with an internal bay. (<https://modula.us/wp-content/uploads/2025/11/USA_MODULA_CAT-LIFT_SEPT2025_WEB.pdf>)

### 2. Published specs
- **Height and capacity** (US Lift catalogue, September 2025, read 2026-12-01):
  - Unit heights "from 10’10” (3,300 mm) to 68’11” (21,000 mm)", in a "UNIT HEIGHT INCREMENT" of "7.87” (200 mm)".
  - "GROSS TOTAL PAYLOAD up to 200,000 lbs (90,000 kg) depending on the configuration".
  - Throughput "up to 120 trays/hr".
  - Tray positions adjust in 25 mm steps.
  - On a later change: "The height can be modified and adjusted to optimize the unit for the ceiling height by adding
    or removing modules".
  - The MC75D and MC1000D footprint with an internal bay is 2,917 × 3,165 mm.
- **Trays:** 500, 750, 990 kg at 2,500 × 857 mm; Bay S, M, XL = 695, 895, 1,295 mm (Modula's brochure, found by
  Sterling, PR #318 2026-11-04). Tray fitting to Kardex's 2450 × 864 mm is open.
- **Software and interfaces:** Modula WMS packages, Modula Web Analytics (remote support), **OPC-UA Telemetry**,
  a **Robot Interface** and an **AMR** page on modula.us (page list fetched via Pi, 2026-11-07).
- **Made in the USA:** Franklin, Ohio and Lewiston, Maine production facilities.
- Power, the unit's own weight and a floor or seismic specification: **not published** on the pages read. The
  footprint is above.

### 3. Contact
- **Email:** `info.usa@modula.com` (a mailto link on the contact page) (verified: <https://modula.us/contact/> (the old `/contact-us/` redirects there), maker's page, read in **headed Chromium on the stream-cam Pi**, 2026-11-07 22:44 UTC, past the Cloudflare block that stopped the runner, curl and headless Chromium).
- **Phone:** general **937-365-7860**; customer care **800-361-0785**; toll-free **877-648-9755**; fax 937-574-7496 (same page and read).
- **Address:** Modula Headquarters, 5000 Commerce Center Drive, Franklin, OH 45005; Maine production facility, 90 Alfred
  A. Plourde Parkway, Lewiston, ME 04240 (same page and read).
- **Web form:** <https://modula.us/contact/>. **Dealers:** <https://modula.us/sales-and-support/dealer-network/> (read the same way): the dealers are
  pins on a Google map, and the page's "Schedule a conversation" form asks for a ZIP code, so the dealer is assigned from it. The map
  (screenshot read, 2026-11-07 22:59 UTC) has **no pin in Utah, Colorado, Idaho, Nevada or Wyoming**. The nearest is a single pin in Arizona,
  **Storage Equipment Systems, Inc.**, whose "Contact" button leads only back to Modula's form; there are clusters in Washington (3) and
  California (2). **Ask Modula which dealer serves Provo, UT 84602.**
- **West-coast and Mountain West dealer candidates** (their own pages, 2026-11-07): **Pacific Integrated** says it is "an authorized distributor for Modula Vertical Lift Modules"; **(888) 550-5888**, `sales@pacificintegrated.com`; offices in Tacoma WA, Addison TX, Hayward CA and a sales office in Surprise AZ; no Utah office listed
  (verified: <https://www.pacificintegrated.com/?p=1662>, 2026-11-07). **Associated** (Raymond; "Platinum Level Modula Sales & Service Center"), 6450 Muirfield Dr, Hanover Park, IL 60133, **800-755-7201**, no service area stated
  (verified: <https://prod-cms-associated-solutions.raymondcorp.com/modula>, 2026-11-07). **Hoj Innovations** (Salt Lake City) is Kardex-oriented; no Modula listing found.
- **Lab's existing channel:** Outsource Equipment (thread cited above).

### 4. Our open questions
1. Re-quote with **Bay M or XL**; the price against Bay S.
2. Fitting **our trays** (a 2450 × 864 mm layout) to Modula's 2,500 × 857 mm trays.
3. **Full tray extraction** at the opening, and a **rear opening**.
4. The **Robot Interface** and **AMR Integration** pages: what does the robot's controller see (shutter, tray position,
   a door actuator)?
5. A **powered tray** at the opening (Modula Lift tray options), the dock windows in the column walls, and heat limits.
6. **Point loads** of the 750/990 kg trays; weight and footprint; floor loading (details for the 9.15 m unit in question 10).
7. Software: which of the WMS packages is the lightest, and the API or **OPC-UA** nodes for a Python scheduler (the
   question in #53: "what software do we want to run the machine").
8. PM schedule, consumables, spares, service contract price, Utah response time.
9. **Reaching the top of a unit (safety batch, 2026-12-01).** On a Modula Lift of about 9.15 m (30 ft) in the US (9,100 or 9,300 mm in Modula's 200 mm steps): how a technician reaches the drive (a Bonfiglioli gearmotor, brake and inverter), the belts and the top of the column; ladders or platforms, fall protection and rated anchors; whether anyone rides the extractor; and the floor a lift needs. The answer is a selection criterion (`safety/working-at-height.md` §2). And the sound level at 1 m.
10. **The 9.15 m configuration (2026-12-01).** The same questions as Kardex's question 17:
    - **Height:** 9,100 or 9,300 mm, and which Modula would advise under a 36 ft roof. What clearance does a unit need
      over it?
    - **Trays and price:** how many trays of our heights (slots 150-900 mm tall) each height holds. The price at that
      height, per 200 mm module (or vertical foot) added or taken off, and per extra tray.
    - **Load and seismic:** the unit's weight, the point loads and the slab. Seismic anchorage for Provo (category D,
      per PR #344; to confirm), and two units 800 mm apart.
    - **Delivery and installation:** the largest module, the door, the lifts and the days on site. And the price and
      downtime of adding or removing modules later, which the catalogue offers.
    - **Speed, drive, heat and service:** the delivery time from the top tray; and whether the drive, the supply, the
      temperature at the top or the service price change with height.

### 5. Their intake questions, answered
As Kardex (section 1), plus: **height** about 9.15 m, so 9,100 or 9,300 mm in your steps, in a 36 ft clear high bay
**[to confirm the building]**; **trays** 18 to start, with room for more; **tray type** MC75D or MC1000D (the HIP and
the Aconity MIDI exceed even 990 kg); **bay** M or XL; **number of units** 2; **WMS** minimal, our own scheduler over
OPC-UA **[to confirm]**; **robot** UR10e on a MiR250 at the opening; **power** per `lab_answers.md`.

### 6. Draft email
> **To:** `info.usa@modula.com`; copy Outsource Equipment
> **Subject:** Budgetary re-quote: 2 × Modula Lift at 9,100 or 9,300 mm (30 ft), Bay M or XL, MC75D/MC1000D, robot loading, BYU (Provo, UT)
>
> Hello,
>
> We received a Modula quote in April 2026 through Outsource Equipment (one unit under 13 ft, Bay S, 695 mm). Our
> instruments are taller, and we now plan 30 ft units in a 36 ft clear high bay. Please quote **two Modula Lifts of
> 9,100 or 9,300 mm, with Bay M (895 mm) and Bay XL (1,295 mm)**, MC75D or MC1000D trays, 18 trays to start, a robot
> loading opening, and a rear opening if possible, as a budgetary list and academic price valid 90 days. Please tell us:
> 1. Whether the trays can follow a 2450 × 864 mm layout, and the point-load ratings.
> 2. What the Robot Interface and AMR Integration options give a UR10e/MiR250 pair: shutter and tray status, door actuation.
> 3. A powered tray at the opening, and the OPC-UA data a Python scheduler can read.
> 4. Weight at that height, footprint and the electrical supply.
> 5. On a unit of about 9.15 m (30 ft) in the US, how a technician reaches the drive, belts and top of the column (ladder or platforms, fall protection, anchors, riding the extractor, lift floor), and the sound level at 1 m.
> 6. Which of the two heights you'd advise, the clearance over a unit, and how many trays of our heights it holds. The
>    price per 200 mm module (or vertical foot) and per extra tray, and the price and downtime of adding or removing
>    modules later.
> 7. The point loads and slab; seismic anchorage for Provo, Utah, for two units 800 mm apart; how the units ship and
>    go in (the largest module, the door, lifts and days on site); the delivery time from the top tray; and whether
>    the drive, the temperature at the top or the service price change with height.
>
> Please include the PM schedule, consumables and spares with prices, a service-contract price and the response time to
> Provo, Utah. Thank you.
>
> [name, BYU Mechanical Engineering, email, phone **[to confirm]**]

### 7. Sources (2026-11-07 UTC)
- [Modula contact page](https://modula.us/contact-us/) and [dealer network](https://modula.us/dealer-network/), both via Pi (the runner got 403).
- [Modula's government capability statement](https://modula.us/wp-content/uploads/2021/04/Modula-Inc-Government-Capability-Statement.pdf), downloaded 2026-11-07 (200) but the PDF text could not be extracted here, so nothing in it is relied on.
- `notes/lab_r8.md`; issue #53 comments.
- Model check: [Modula Lift US catalogue, September 2025](https://modula.us/wp-content/uploads/2025/11/USA_MODULA_CAT-LIFT_SEPT2025_WEB.pdf) (2026-11-07, runner; the PDF downloaded although modula.us pages give a Cloudflare challenge).
- The 9.15 m configuration: the same catalogue, downloaded again on 2026-12-01 from the runner and read for its height range, height step, gross payload, throughput and footprint (page 2 and the MC table). The 9,100 and 9,300 mm heights are *ours*, from its steps, as in `safety/working-at-height.md` §2.

---

## 3. Used-VLM dealers

### 1. What we'd buy
One or two used Shuttle XP 500 (or equivalent) units, trays about 2450 × 864 mm, ideally with a tall opening. #53 records two
used units from Outsource Equipment (on behalf of Vertical Storage USA) at $110,000 and $120,000, "far too large for us" (comment
4165070381), and four earlier ones that are gone. #53 was looking for units under 13 ft (the model then drew 3,950 mm). The lab now plans 9,150 mm
(section 1), so a used unit should be that tall, or able to be built up to it.
- **The two "far too large" units:** #53 doesn't say whether they were too tall or too wide. If it was height, they may suit a
  36 ft building now. Ask Outsource Equipment for their heights and tray sizes.
- **Building a used unit up:** Kardex's 2014 brochure says a Shuttle's height "can be modified quickly and easily", and a dealer
  writes "(height Kardex is adjustable to available height)" (`notes/kardex_height.md`). So a shorter unit may be raised
  with new modules, and a taller one lowered. The cost, and whether Kardex US would do it on an imported unit, are open.
- **Model check (2026-11-07):** n/a: dealers, not a model. The used units are the Shuttle XP 500 of section 1, which Kardex now lists as the Kardex Shuttle 250/500.

### 2. Specs and prices found
| Listing | Year | Size | Ask | Note |
|---|---|---|---|---|
| Sindelfingen/Flensburg, DE | 2017 | XP 500 2450 × 813 | EUR 26,950 net | dismantled and loaded; transport and reassembly extra |
| Frankfurt, DE | 2006 | XP 500 3050 × 864 | EUR 14,500 each for three | same terms |
| Sold, resale.info | 2002 | XP 500 2500 × 812 | EUR 15,950 (2021) | sale record |
| Sold, resale.info | 1995 | 2450 × 863 | EUR 17,500 (2013) | sale record |
| UK | 2017 | Modula ML50 | EUR 11,000 ex VAT | Fareham |

Transport from Europe, rigging, reassembly, a CE-to-US electrical conversion (400 V to 208 V) and an NRTL field evaluation are not
in these asks (`build_our_own_vlm.md` prices them as estimates).

### 3. Contact
- **Marketplaces (published business sites; enquiry forms not re-fetched this pass: unverified):** machineseeker (<https://www.machineseeker.com/>), werktuigen
  (<https://www.werktuigen.com/>), resale.info, used-machines.com: each listing has an enquiry form.
- **Dealer in Germany with the 996 mm unit:** [lagersysteme-paternoster.de](https://www.lagersysteme-paternoster.de/) (enquiry form).
- **US:** Vertical Storage USA / Outsource Equipment (existing contact, thread cited). No US used-VLM specialist found; Raymond West
  (California) sells new VLMs (unverified: not fetched). For a used Kardex unit in Utah, **Hoj Innovations** (Salt Lake City, 801-266-8881, `inquiry@hoj.net`; verified: <https://hoj.net/pages/contact-us>, 2026-11-07) services Kardex systems and may know of units; ask.

### 4. Open questions
The unit's **height** and how many modules it has, and whether it can be built up to (or down to) **9,150 mm**. Year, tray count and
**tray load**, the **opening height** (996 mm?), controller and software version and whether it is supported,
service history, **voltage** (400 V three-phase vs 208 V), **EN to US** conversion, whether Kardex US will **service** a unit imported from
Europe, and re-erect or raise it, and whether the seller dismantles and loads.

### 5. Their intake questions, answered
Pickup or delivery to Provo, UT; **[to confirm]** whether the lab has a forklift or crane and a dock; a 36 ft (10.97 m) clear high bay,
so a unit up to 9,150 mm (the room must be the unit's height plus 20 mm) **[to confirm the building]**; purchase
by BYU purchase order; payment terms **[to confirm]**.

### 6. Draft email
> **Subject:** Enquiry: Kardex Shuttle XP 500, 2450 × 864 mm, tall opening, up to 9,150 mm, shipping to Utah, USA
>
> Hello, we are a university laboratory (BYU, Provo, Utah, USA) looking for one or two Shuttle XP 500 units with 2450 × 864 mm
> trays, an opening of about 996 mm and full-extraction trays if available. We plan units 9,150 mm (30 ft) tall and would raise a
> shorter one. For your unit: its height and number of modules, the year, tray count and load, the opening height, the voltage,
> the service history and the price dismantled and loaded; and whether it can be inspected under power.
> We would ship to Utah and re-commission with a US Kardex service engineer. Thank you. [name, email **[to confirm]**]

### 7. Sources (2026-11-07 UTC, search snippets, not fetched)
[machineseeker.ie listing](https://www.machineseeker.ie/kardex+remstar-shuttle+xp+500+2450x813/i-18477291), [resale.info](https://resale.info/en/kardex-shuttle-xp-500-2450x813-челночный-складской-лифт-патерностер-циркуляция/No-163239111),
[the 996 mm unit](https://www.lagersysteme-paternoster.de/gebrauchte-lagertechnik/kardex-shuttle-xp500-3050x864-pos-89/),
[UK Modula ML50](https://www.machineseeker.ie/modula+s.p.a.-ml50/i-21201335), Raymond West
[VLM page](https://www.raymondwest.com/orange-county-ca/material-handling-equipment-supplier/warehouse-automation/vlm).

---

## 4. Teradyne Robotics: MiR250 and UR10e (two mobile manipulators)

### 1. What we'd buy
- **Maker and models:** Teradyne Robotics (Universal Robots + Mobile Industrial Robots): **MiR250 ×2** (autonomous mobile robot,
  97 kg) each carrying a **UR10e ×2** (33.3 kg arm, 12 kg control box, 12.5 kg payload) with a **Robotiq 2F-85** and a
  **RealSense D405** (sections 5-6). Mounted on the MiR's top module: about 52 kg on top (arm 33.3, payload 12.5, gripper 0.9, plate).
- **Options:** MiR Hook or top module with a **48 V power feed**, a UR **mounting plate**, MiR **markers** (L or VL) for docking, **MiR
  Fleet**, a UR-MiR synchronisation URCap, a **charger** per unit (the model draws a marker).
- **Role:** the robots drive between the VLMs and the floor machines and load instruments through the openings.
  Cited to `notes/warehouse.md`, `notes/arm_collisions.md`, README.
- **Product status:** a search listing says the UR12e superseded the UR10e in May 2025 **[to confirm current availability]**.
- **Model check (2026-11-07):** UR10e **renamed UR12e**; MiR250 **current**. Universal Robots raised the UR10e's payload to 12.5 kg and renamed it the UR12e (reported by Automation World on 5 June 2025); UR's UR12e page gives the same 1300 mm reach, a 33.5 kg arm and a Ø190 mm base, and says it is "now running on Gen 7 compute" with a TP7 pendant and PolyScope X, so the remote interfaces (RTDE, Dashboard, the Robotiq URCap) need checking. On 14 September 2026 UR launched Gen 7: a CB7 controller ("40% more compute in a 30% smaller footprint") with the TP7 pendant and PolyScope X, compatible with e-Series arms, plus new g-Series arms (UR10g-1750, UR17g-1300, UR18g-950) that are "larger than some of its previous models"; the e-Series is not discontinued. MiR's own page still sells the MiR250 (250 kg, 580 × 800 × 300 mm); since 23 January 2024 it is sold as the "MiR250 Base Robot", partly completed machinery shipped with a Declaration of Incorporation and an integrator manual, so whoever integrates the arm certifies the whole robot; MiR says nothing changed in hardware or software (distributor notice, search snippet). (<https://www.automationworld.com/factory/robotics/article/55293382/universal-robots-unveils-latest-cobot-tech-in-collaboration-with-nvidia>, <https://www.universal-robots.com/products/ur12e/>, <https://www.therobotreport.com/universal-robots-launches-its-seventh-generation-robot-platform-at-imts/>, <https://mobile-industrial-robots.com/products/robots/mir250>)

### 2. Published specs
- **MiR250:** top speed 2.0 m/s (drawn at 1.5 m/s); corridor for one 1450 mm; two MiR250s passing 3000 mm (2100-2450 with dynamic
  set-ups); dock docked 80 mm off the face; payload and 97 kg (MiR250 Specifications, 2023-06-28, hosted by the distributor Hartfiel).
- **Power to a top module:** **48 V at 10 A combined, 480 W** (MiR). **UR10e maximum 615 W** (UR data sheet) and its control box runs
  on **100-240 V AC**. **Open:** how MiR and UR power this pair (`notes/warehouse.md`).
- **Tip risk:** UR's manual warns that an arm's loads can tip a mobile robot; MiR250 + UR10e at 12.5 kg needs reduced accelerations
  (`notes/warehouse.md`). **Pose repeatability** at a station ±3-6 mm, ±1° with an L-marker (needs a camera target or touch-off).
- **Interfaces:** the UR has RTDE, Modbus, Dashboard, ROS drivers; the MiR a REST API and an I/O module; both Ethernet.

### 3. Contact
- **Universal Robots USA:** `sales@universal-robots.com`, **+1 844-462-6268** (844-GO-COBOT), 27175 Haggerty Road, Suite 160, Novi, MI
  48377; get-started form <https://www.universal-robots.com/contact-us/get-started/>; partner portal <https://partners.universal-robots.com/>
  (verified: <https://www.universal-robots.com/contact-us/>, 2026-11-07; the partner portal itself was not opened).
- **MiR:** global `mail@mir-robots.com` (verified: <https://www.mobile-industrial-robots.com/distributors>, 2026-11-07); the +45 20 37 75 77 Denmark number is not on that page (unverified: first pass read it on the contact page, which now returns 404).
  The distributors page is a locator; no North America MiR sales email or phone is published there (unverified: none found; go through a distributor).
- **Distributors found:** **Hartfiel Automation** (distributes SICK, Universal Robots and MiR) **1-800-331-7301**; its MiR page lists **Utah, Colorado, Wyoming and Nevada** among the states where the MiR line is available
  (verified: <https://www.hartfiel.com/mir-robots/>, via the Pi's headless Chromium, 2026-11-07; the list sits under the MiR page, not specifically the MiR250). Hartfiel's Wheat Ridge, Colorado office is unverified (the runner got 403 and the pages carry no address). **Cross Company** (UR Certified System Integrator): location unverified, site blocks both runner and Pi (403).
  **Automation Distribution** (lists the UR10e with prices; not re-fetched, unverified).
- **Utah-based UR or MiR integrator:** none found (unverified: the UR partner locator is a script-driven page; two web searches named none). **Hoj Innovations** (Salt Lake City; <https://hoj.net/pages/autonomous-mobile-robots>) sells autonomous mobile robots but names no brand on the page, so ask whether it carries MiR.
- **Academic:** UR Academy and UR's university discounts exist (unverified: ask the distributor).

### 4. Open questions
1. **How to power a UR10e (615 W) from a MiR250 top module (480 W)**: a battery, a second battery, a DC-DC converter, or the 24 V
   bus? Is the MiR's own battery sized for it, and what does it do to runtime?
2. **Tipping and stopping** with a UR10e at full reach at 12.5 kg: the lowest acceleration limits and a validated stack.
3. **Docking accuracy** at the VLM's opening and at floor stations (±3-6 mm), and a **wrist camera** touch-off at each station.
4. **Safety:** MiR's SICK scanners with the arm up; ISO 3691-4 and ISO 10218 for the combined machine; who certifies the pair.
5. Charging docks: two robots, one dock each; charge time and the floor space (0.84 m dock).
6. The **UR10e vs UR12e**; a MiR250 vs MiR600 for the load; pricing for 2 + 2, academic.
7. The URCap for MiR-UR synchronisation, and what the VLM's controller (OPC-UA or I/O) can tell the robot.
8. PM schedule, consumables (MiR wheels, battery), spares, service contract, **Utah response time**.
9. **UR12e in place of the UR10e** (renamed in 2025): what changed in arm and control-box size and weight (the Gen 7 CB7 box is said to be 30% smaller), power, and the remote interfaces (PolyScope X, RTDE, Dashboard, the Robotiq URCap); is an e-Series UR10e with the older controller still orderable?
10. **Safety batch (2026-12-01):** a lockable cover for the MiR250's battery lever, and a lockable breaker on any inverter or pack (lockout); a fire-alarm input to MiR Fleet with evacuation zones that park the robots off the exit routes (MiR's fire-alarm module is not priced); the 1 m hazard-zone marking where two docks share floor (the Shuttles' openings, the rePowder and sieving cell) and speed and sound zones at a pedestrian crossing; a 200 mm overhang on the top module for a Class D extinguisher, and the footprint and protective-field settings for it; whether a blue pedestrian spot light can run from the 48 V supply; and a bare-metal bond point MiR approves on the anodized top plate (`safety/README.md`, "Questions", 2026-12-01, "For vendors" 1).

### 5. Their intake questions, answered
| They will ask | Answer |
|---|---|
| Application | Loading and unloading laboratory instruments (up to 12.5 kg, vials, jars, mounts) at VLM openings |
| Payload | 12.5 kg on the UR; about 52 kg on the MiR's top |
| Reach and heights | Openings about 857 mm up; the top of a 1000 mm machine about 1857 mm up |
| Floor | Flat, clean, sealed concrete; aisle 3.0 m **[to confirm the room]**; docks 0.84 m wide |
| Speed and cycle | Low; minutes per tray; MiR at 1.5 m/s, 0.3 m/s² ramp |
| Environment | Indoor lab; powders (sealed jars only), no HF; ESD care |
| Interfaces | Ethernet; REST/RTDE; our Python scheduler |
| Safety | Shared with students; cage-free; EHS review **[to confirm]** |
| Fleet | 2 robots; Fleet software for traffic |

### 6. Draft email
> **To:** `sales@universal-robots.com` and a MiR distributor (Hartfiel Automation, 1-800-331-7301, or the one the partner locator names for Utah)
> **Subject:** Budgetary quote: 2 × MiR250 + 2 × UR10e (mobile manipulators), university lab, Provo UT
>
> Hello,
>
> The BYU Vertical Cloud Lab plans two mobile manipulators: a UR10e on a MiR250, each with a Robotiq 2F-85 gripper and a RealSense D405 wrist
> camera, loading instruments at vertical lift modules. We would like a budgetary quote (academic and list, valid 90 days) for 2 + 2, the top
> plates and a charger per unit. Our open questions:
> 1. How is the UR10e (615 W; its control box takes 100-240 V AC) powered from the MiR250's top module (48 V, 10 A, 480 W)?
> 2. Validated limits for a 12.5 kg payload at full reach (tip risk), and docking accuracy at a VLM opening.
> 3. Who certifies the combined machine's safety; is a Utah or Mountain West integrator available?
> 4. UR10e vs UR12e availability.
> 5. Universal Robots now sells the UR10e as the UR12e: please quote the UR12e and say what changed against the UR10e in size, weight, utilities (power to the control box) and remote control (the CB7 controller, PolyScope X, RTDE and the Dashboard server).
> 6. For our safety plan: a lockable cover for the battery lever, a fire-alarm input and evacuation zones in MiR Fleet, the 1 m hazard-zone marking where docks share floor, and the protective-field settings for a 200 mm overhang carrying a Class D extinguisher; the input range of a blue pedestrian spot light against the 48 V supply; and a bare-metal bond point you approve on the anodized top plate.
>
> Please include the PM schedule, consumables and spares with prices, a service-contract price and the response time to Provo, Utah.
> [name, BYU Mechanical Engineering, email, phone **[to confirm]**]

### 7. Sources (2026-11-07 UTC)
- [UR contact page](https://www.universal-robots.com/contact-us/) (runner); [UR distributors page](https://www.universal-robots.com/distributors/) (runner; no Utah list).
- [MiR contact](https://www.mobile-industrial-robots.com/contact) (first pass via Pi; now 404); [MiR distributors](https://www.mobile-industrial-robots.com/distributors) (runner, 2026-11-07); [UR contact](https://www.universal-robots.com/contact-us/) (runner, 2026-11-07); [Hartfiel MiR page](https://www.hartfiel.com/mir-robots/) (Pi Chromium, 2026-11-07).
- [MiR250 Specifications](https://www.hartfiel.com/wp-content/uploads/2024/04/MiR250-Specs.pdf) (cited in `notes/warehouse.md`).
- Hartfiel: [web](https://www.hartfiel.com/) (search snippets); UR12e note: [revelationmachinery.com listing](https://revelationmachinery.com/product/universal-robot-ur10e-2023/).
- Model check: [Automation World, 5 June 2025, UR10e renamed UR12e](https://www.automationworld.com/factory/robotics/article/55293382/universal-robots-unveils-latest-cobot-tech-in-collaboration-with-nvidia) (2026-11-07, runner); [UR12e page](https://www.universal-robots.com/products/ur12e/) (2026-11-07, runner; UR's UR10e URL now opens a general page listing the g-Series, UR Series and e-Series families, with no UR10e); [The Robot Report, 14 September 2026, Gen 7 launch](https://www.therobotreport.com/universal-robots-launches-its-seventh-generation-robot-platform-at-imts/) (2026-11-07, runner); [MiR250 page](https://mobile-industrial-robots.com/products/robots/mir250) (2026-11-07, runner); [Hartfiel MiR product release notice, 2024-01-23](https://hartfiel.zendesk.com/hc/en-us/articles/22313890972315-MiR-Product-Release-Date-01-23-2024) and [MiR250 manual, intended use](https://mirsupport.netlify.app/manuals/mir250/manual/product_presentation/intended_use) (2026-11-07, search snippet; the notice gave the runner 403).

---

## 5. Robotiq 2F-85 (two)

### 1. What we'd buy
Robotiq **2F-85 adaptive gripper ×2** (UR e-Series kit, "AGC-ES-UR-KIT-85"), one per UR10e. Knuckle span 127-138 mm; weighs about
0.9 kg. Optional: a **Robotiq FT 300-S** force-torque sensor (0.1 N resolution; `notes/alloy_atomize.md` discusses it for the atomizer's lid).
Role: grips instruments, trays' lids, jars; the multi-doser's pan is out of reach with it (README round 9).
- **Model check (2026-11-07):** **current**. Robotiq's adaptive-gripper page still lists the 2F-85 and 2F-140, with no successor or end-of-life notice; Robotiq says the 2F-85 is fully supported on PolyScope X (the UR12e's software, section 4) through its Gripper URCap X. Whether the gripper's socket on port 63352, which Python drivers use, still works on PolyScope X is an open question on UR's forum, so ask. (<https://robotiq.com/products/adaptive-grippers>)

### 2. Specs that matter
Stroke 85 mm; the lab's design friction figure **141 N** against a 200 N design load (`notes/alloy_atomize.md`); 24 V, 3 A max (Robotiq data sheet,
**[to confirm]**); Modbus RTU/URCap over the UR wrist; no door actuation of its own.

### 3. Contact
- **Phone:** **1-888-762-6847** (head office, Lévis, QC); outside US/Canada +1 418 380 2788 (verified: <https://robotiq.com/contact-us>, 2026-11-07).
- **Quote page:** <https://robotiq.com/quote>; partners <https://robotiq.com/robotiq-partners> (the partners page lists no Utah distributor; a web search found none either; unverified: ask Robotiq, whose support page offers "Contact Your Local Distributor").
- **Email:** none published on the contact page. **Price:** Robotiq publishes none; distributors list the 2F-85 from about **$4,999-$9,271**
  (Automation Distribution $9,271 list, UR Kit $5,885; the Robotics Center $5,825): wide spread (unverified: reseller listings, not re-fetched).

### 4. Open questions
Fingers for the jars and vial racks (custom pads, ESD?); **friction pads vs force** for a 12.5 kg payload; life in cycles; the **FT 300-S**
on the UR10e with the 2F-85 and the D405; whether **dust** (Al fines, sealed jars) voids the IP rating; PM, spares (finger pads), service price, Utah response.

### 5. Their intake questions
Robot: UR10e; payload object 0.5-12 kg; grip width 85 mm; ~20 grasps per tray visit; environment: indoor lab, clean, ESD; cycle time slow.
Parts: custom fingers by us; quantity 2.

### 6. Draft email
> **To:** Robotiq (<https://robotiq.com/quote>, 1-888-762-6847), or the Utah-area distributor
> **Subject:** Budgetary quote: 2 × 2F-85 for UR10e (e-Series kit), university lab
>
> We need two 2F-85 grippers with the UR e-Series kit, and a quote for one FT 300-S. Our fingers will be our own (jar and rack pads). Please give
> the academic and list price, delivery, a Utah distributor, and the PM schedule, spare finger pads and prices, and expected cycles to service.
> [name, email, phone **[to confirm]**]

### 7. Sources
[Robotiq contact](https://robotiq.com/contact-us) (runner, 2026-11-07); prices: [Automation Distribution](https://automationdistribution.com/robotiq-agc-grp-2f85-2f-85),
[Robotics Center](https://www.roboticscenter.ai/blog/robotiq-gripper-guide) (search snippets).
- Model check: [Robotiq adaptive grippers](https://robotiq.com/products/adaptive-grippers) (2026-11-07, runner); [Robotiq Gripper URCap X](https://blog.robotiq.com/knowledge/robotiq-gripper-urcap-x) and [UR forum, 2F-85 on PolyScope X, port 63352](https://forum.universal-robots.com/t/robotiq-2f-85-on-polyscope-x-is-socket-communication-on-port-63352-still-supported/42885) (2026-11-07, search snippet).

---

## 6. Intel RealSense D405 (two)

### 1. What we'd buy
**RealSense D405** stereo depth camera ×2, one per UR10e wrist (camera-only or with cable, 99ACXD / 99ACXC at DigiKey).
It is made now by **RealSense** after its spin-out from Intel (the product page lists a D405 series; the company site is realsenseai.com;
**[to confirm the spin-out and who warrants Intel-labelled stock]**). Role: touch-off at each station (`notes/warehouse.md`, the wrist camera in the hood in `notes/alloy_atomize.md`).
- **Model check (2026-11-07):** **maker changed**. RealSense completed its spin-out from Intel in July 2025, with a $50 million Series A; the maker is now RealSense, Inc., whose own D405 page sells the camera with no end-of-life notice and says Intel-branded RealSense products are sold "by RealSense, Inc. under license from Intel Corporation". Its June 2026 D585 Pro launch plans SDK work for the D405, so the camera is still supported. (<https://realsenseai.com/products/stereo-depth-camera-d405/>)

### 2. Specs
USB 3, close-range depth (about 7-50 cm), about 42 × 42 mm face; 5 V from the UR's tool or a USB hub (**[to confirm]** against the datasheet).
Open SDK (librealsense) and ROS wrapper; calibration is on the camera.

### 3. Contact
Site <https://www.realsenseai.com/>; sales through the form at <https://www.realsenseai.com/contact/> ("Talk with Sales", with a phone field but no published email or number) and the maker's own store <https://store.realsenseai.com/> (which lists the D405) (verified: both, runner, 2026-11-07). Buy through **DigiKey** (list $1,761-2,374, zero stock on
2026-11-07), or resellers at **$260-300** (Aztekc $273, Ichome $279). One reseller shows the D405 discontinued in Japan: ask RealSense.
**No sales email or phone is published; use the Contact page's "Talk with Sales" form.** The D405 series page is <https://www.realsenseai.com/products/d405-series/> (verified, 2026-11-07). Reseller prices are unverified (search snippets).

### 4. Open questions
Is the D405 **still sold and supported**; the successor; the **firmware** for UR tool-flange cables; the accuracy at 10-30 cm; mounting to the 2F-85.

### 5. Intake
Quantity 2; use: robot wrist at 10-30 cm; reflective metals and glass jars; indoor.

### 6. Draft email
> **To:** RealSense via the website's contact form (<https://www.realsenseai.com/>), copy DigiKey
> **Subject:** D405 availability and support (2 units, university lab)
>
> We plan two D405 wrist cameras on UR10e arms. Is the D405 current, who supports it after the Intel spin-out, and what is the lead time through
> DigiKey or a US distributor? Please give the academic price and a successor if it is being retired. [name, email **[to confirm]**]

### 7. Sources
[DigiKey D405](https://www.digikey.hk/en/product-highlight/i/intel-realsense/d405-depth-camera), [Aztekc](https://aztekc.com/intel-realsense-depth-camera-d405-intel/p),
[Ichome](https://ichome.com/product-detail/intel/82635dsd405mp) (search snippets, 2026-11-07); RealSense site via Pi.
- Model check: [RealSense D405 page](https://realsenseai.com/products/stereo-depth-camera-d405/) (2026-11-07, runner); [TechCrunch, 11 July 2025, RealSense spins out of Intel](https://techcrunch.com/2025/07/11/realsense-spins-out-of-intel-to-scale-its-stereoscopic-imaging-technology) and [The Robot Report, D585 Pro launch](https://www.therobotreport.com/realsense-unveils-ai-native-d585-pro-depth-camera-for-robots/) (2026-11-07, search snippet).

---

## 7. Stäubli CombiTac (12 powered trays; 14 docks: 12 slots and 2 bays)

### 1. What we'd buy
One **CombiTac uniq** coupling for each powered tray, and a dock for each slot a powered tray uses and for each Shuttle's bay: **12 tray halves and 14 dock halves**, the docks in the VLMs' side walls (`notes/services.md`, `notes/coupling.md`).
- **Which trays:** the 12 powered trays, A-F in Shuttle 1 and G, H, I, K, L and M in Shuttle 2 (`setup_lab.TRAYS` on PR #318, [`fb00a1d`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/setup_lab.py)). The six passive stores carry no plate, and their slots get no dock: J, N and O since round 11, and S, P and Q, which round 14 added at the new height (`notes/tray_plan.md`, `setup_lab.PASSIVE`).
- **Until 2026-12-01 this section counted 15 plates and 16 docks:** round 8's 15 trays, all powered, and one bay. Round 11 took the plates and docks off the three stores, and the second Shuttle has a bay of its own.
- **The coupling as the model now has it** (`notes/coupling.md`, 2026-11-18, and its vacuum module, 2026-11-20, from Stäubli's [CombiTac uniq catalogue CT-Main-11014009-en](https://www.staubli.com/content/dam/spot/CT-Main-11014009-en.pdf), 08.2026). Two frames, the electrical one above the fluid one, as Stäubli asks for fixed installations (p. 137). The sockets and the cones go on the tray, so nothing stands proud of an unmated tray; the pins and the plugs go on the dock.

| Frame | Module | Carries |
|---|---|---|
| Electrical | CT-LMFB | the last-mate-first-break pair: the dock closes its contactor only once it is made |
| | CT-E3-2+PE | PE on a Ø3 mm contact, the long pin that mates first; two spare poles, blind-plugged |
| | CT-E3-3 | L1, L2 and N on Ø3 mm contacts, 39 A each: 208Y/120 V on a 30 A breaker |
| | CT-DIP4 | a spacer |
| | CT-10GBIT-RJ45 | Ethernet, Cat 6A, 10 Gbit/s |
| Fluid | CT-E8-2 + 2 × SCT03 | compressed air and N₂: G1/8, shut-off both sides (round 4's list had an RCT06 for the air) |
| | CT-E-UCT08-2 + 2 × LCT06 | chilled water in and out: G1/4, shut-off both sides, 8.48 L/min at 5 m/s |
| | CT-E-UCT08-1 + UCT08/10 | vacuum: 8 mm bore, open flow, for a 10 mm tube. The socket (CT-B-UCT08/10, 33.0194) only on trays B, K and M; the plug (CT-S-UCT08/10, 33.0594) only on their slots' docks (R3, 2R1, 2R3) and both bays. Elsewhere the carrier is empty and blind-plugged, so every tray's frames are the same and any tray can stand in either bay |
| Ends | CombiTac align 4, at both ends of each frame | CT-HME-B/4 cones on the tray, CT-HME-S/4 pins on the dock: 4 mm radial and ±2° of misalignment, 100,000 mating cycles; CT-SHR-HS hard-stop screws |

- **So the quantities are:** 12 tray halves and 14 dock halves; 24 SCT03 sockets and 28 plugs, and the same of LCT06; 3 UCT08/10 sockets and 5 plugs; 48 align 4 cones and 56 pins. The product is now sold as **CombiTac uniq**: use both names.
- **The duct dock (#480) changes nothing in the coupling.** CombiTac's largest bore is 8 mm, so each exhausted tray's 160 m³/h gets a dock of its own: a 2 in nose with its own 30 mm stroke, on the far side of the column's service riser (y −25 mm in the slot's frame, against the CombiTac dock's y 170-442), run in the same docking cycle (`safety/exhausted-enclosures-combitac-exhaust.md` §3-4: "Not changed: the CombiTac frames, modules, plate and dock"). It needs no new contacts: the tray's exhaust class comes over the coupling's Ethernet, its interlock is local to the tray, its cylinders use the dock's own air, and the tray is earthed through the CombiTac's PE pin, which mates first. What it does change:
  - the **sequence:** the nose runs inside the CombiTac's cycle, and, letting go, the damper shuts and the nose pulls back before the CombiTac head does;
  - two **questions for Stäubli** (question 8): the PE contact as the tray's bond path, and which modules suit a classified interior;
  - a **second window** in each exhausted slot's side wall (Ø64 mm and two rod holes), which is Kardex's to allow (section 1, question 7).

  The duct docks are ours, priced in section 31.
- **Price:** none published. Stäubli's online configurator shows prices only to a logged-in account, and distributors list only loose parts: RS lists the Ø3 mm contacts at about £3-6 each (search snippets, 2026-12-01). The only figure the project has is the safety batch's hand-off for PR #410, which counts **14 couplings at about $4,000 each** (its estimate; `safety/handoffs.md`, "410-6"). The quote is what settles it.
- **Order numbers,** as the configurator's parts data gives them (read 2026-12-01; to confirm with Stäubli), tray side / dock side: CT-LMFB 33.4557 / 33.4257; CT-E3-2+PE 33.4149 / 33.4132; CT-E3-3 33.4001; the Ø3 mm contacts 33.0131 / 33.0531; CT-DIP4 33.4042; CT-10GBIT-RJ45 33.0130 / 33.0530; CT-E8-2 33.4000 (not its IP2X version, 33.4139, which takes no SCT03); SCT03 33.0198 / 33.0598; CT-E-UCT08-2 33.4031; LCT06 33.0229 / 33.0629; CT-E-UCT08-1 33.4032; UCT08/10 33.0194 / 33.0594; CT-HME-B/4 33.0244 / CT-HME-S/4 33.0245. The configurator lists the hard stop with end pieces of its own (13003361 / 13003360), not with align 4's, so ask how the two go together.
- **Model check (2026-11-07):** **current**. Stäubli's CombiTac uniq page is still live in search results; uniq is the name the original CombiTac took when Stäubli split the family into uniq and direqt in 2020. No successor or end-of-life notice was found; the maker's page was not read (403 to the runner). (<https://www.staubli.com/en/electrical-connectors/modular-connector-combitac/combitac-uniq>)

### 2. Specs
As above. The frames are 138 mm (electrical) and 168 mm (fluid, with the vacuum carrier) long, each in Stäubli's L + 54 × 41 mm cut-out, on a 180 mm plate. **The dock is ours** (`notes/coupling.md`): the dock half on a floating plate on a carriage on two HIWIN MGN12H guides, driven **75 mm** by a slider-crank and a 24 V worm gearmotor, with an igus chain down to a valve bank under the dock (the contactor, the LMFB relay, a solenoid valve and a pressure sensor for each fluid line, and a vacuum block in the bays and the slots of B, K and M). It needs a window about 290 × 165 mm in the side wall, and about 140 mm of depth behind the tray's side. Plugging force about 302 N with the vacuum pair (286 N without).

Stäubli prohibits connecting or disconnecting the pneumatic and fluid inserts **under pressure**, and the power **under load**. So the dock opens its contactor, and shuts and vents its valves, before it pulls back. The valves are ours. Stäubli rates its couplings to 14 mbar absolute, with "Vacuum compatibility only when mated" (p. 62, p. 75).

### 3. Contact
- **Stäubli Electrical Connectors, Inc.**, 100 Market Street, Windsor, CA 95492, **+1 707 838 0530**; no sales email published; e-mail
  contact form <https://www.staubli.com/us/en/contacts.html>, and a **CONTACT COMBITAC TEAM** button and a CombiTac configurator on the
  CombiTac uniq page (verified: Stäubli's North America page, "Locations and contacts" → "Stäubli Electrical Connectors USA, Windsor",
  <https://www.staubli.com/us/en/about-us/our-business-units/staubli-north-america.html>, read in **headed Chromium on the stream-cam Pi**,
  2026-11-07 22:47-22:52 UTC; the runner, curl and headless Chromium had all got 403). The page says Electrical Connectors (formerly Multi-Contact)
  "operates its business in Windsor, California", while Duncan, SC (+1 864 433 1980) serves fluid connectors, robotics and textile; the
  Cypress, CA office "operated until 2026". The directory-only `ec.us@staubli.com` and 855-583-1201 stay unused.
- **Fluid connectors** (air, N2, water) come from the Duncan, SC fluid-connectors business (unverified: staubli.com blocked, 2026-11-07).
- **Distributors:** none found for Utah (the North America page lists sales staff in Michigan, South Carolina, the West Coast, Canada and Mexico, but no distributor).

### 4. Open questions
1. **Mating cycles** per insert, and the **life of the water, air, N₂ and vacuum inserts.** In the model's year (`out/upkeep_model.json`), Shuttle 1's bay dock mates about **9,400 times** (10.6 years to the 100,000 rating), Shuttle 2's 4,855, and the busiest tray half (D) 4,546.
2. The **module list** above: right as a whole? May one align 4 frame carry both rows, if the fluid row is below? Do the align 4 end pieces float in the cut-out, or must the panel float? (Our plate floats, so either works.) Can align 4's end pieces take the hard stop (CT-SHR-HS), which the configurator lists only with end pieces of its own?
3. **Misalignment** at the slots and the bays: the model's tray stopped 2.9 mm off (2.5 mm across, 1.5 mm low), inside align 4's 4 mm. Kardex is asked for the extractor's repeatability.
4. **Pin lengths:** how many mm apart PE, power and LMFB make. Stäubli permits connecting live but not under load; our contactor opens before any pin parts, and the LMFB pair breaks first if it doesn't.
5. **Water:** for 3 bar and 8 L/min, is an LCT06 pair right, or a larger bore in a second frame? And the **dry-break** rule (no drip).
6. **Vacuum:** the UCT08 pair's leak rate under 14 mbar (the vacuum press holds its die under 1 mbar), or leave to helium-leak-test one; and may it mate and part with N₂ at atmospheric pressure on both sides, as planned?
7. Quote per tray half and per dock half, with and without the vacuum pair, and a **mock-up kit** to test a dock and a plate on a bench; PM, spares, service.
8. **Safety batch** (`safety/README.md`, "Questions", 2026-12-01, "For Stäubli"; the hand-off had none for Stäubli): confirm that no CombiTac module carries exhaust (the largest bore is 8 mm; the large bores are single couplings), so each exhausted slot keeps the separate 2 in duct dock described above, beside the CombiTac dock (#480), and whether Stäubli makes a self-closing DN50 coupling for a docking plate (#480 found only hand-operated single couplings, GPL DN25-50 and RVS DN33, and RMI plates up to 16 mm, in search snippets); whether the two spare poles may carry a bond loop that proves the tray body's bond through the coupling, and the PE contact's resistance as a static ground path, which the duct dock's bond relies on too; and, if a Shuttle's interior is classified (Class II) once trays are exhausted, which modules are rated for it.

### 5. Intake
Quantity: 12 tray halves and 14 dock halves (12 slots plus the two bays), with the vacuum pair on 3 tray halves and 5 dock halves. Cycles: up to about 9,400 a year at the busier bay's dock and 4,546 at the busiest tray half (`out/upkeep_model.json`). Media as listed; ambient 15-40 °C. Supply: 208Y/120 V per tray on a 30 A breaker (L1, L2, N and PE; 5 kVA continuous at 80 %); N₂ 99.9999 % at low flow; chilled water at 20 °C; vacuum from a scroll pump on the floor, one per Shuttle, to about 0.05 mbar.

### 6. Draft email
> **To:** Stäubli Electrical Connectors, Windsor CA (website form or the CombiTac team contact; +1 707 838 0530)
> **Subject:** Budgetary quote: CombiTac uniq docking couplings, 12 tray halves and 14 dock halves (power, 10 Gbit, air, N2, water, vacuum)
>
> We are building docking couplings for the instrument trays of two vertical lift modules. Each coupling is two CombiTac align 4 frames, the electrical one above the fluid one:
> CT-LMFB, CT-E3-2+PE, CT-E3-3, CT-DIP4 and CT-10GBIT-RJ45; then CT-E8-2 with two SCT03 (air, N2), CT-E-UCT08-2 with two LCT06 (water) and CT-E-UCT08-1 with a UCT08/10 (vacuum).
> Please quote 12 tray halves (sockets and CT-HME-B/4 ends; the UCT08/10 socket on 3 of them, the carrier blind-plugged on the other 9) and 14 dock halves (pins, plugs and CT-HME-S/4 ends;
> the UCT08/10 plug on 5 of them), budgetary, academic. The busiest dock mates about 9,400 times a year. Please confirm the module list, and tell us the rated cycles per insert, the allowed misalignment,
> the pin lengths (how far apart PE, power and LMFB make), whether an LCT06 pair suits water at 3 bar and 8 L/min, the UCT08 pair's leak rate under 14 mbar and whether it may mate with N2 at atmospheric pressure on both sides,
> whether align 4 end pieces can take your hard stop, whether you offer a bench kit, and who supplies the fluid inserts in Utah. The order numbers we read from your configurator, to confirm:
> 33.4557/33.4257, 33.4149/33.4132, 33.4001 with contacts 33.0131/33.0531, 33.4042, 33.0130/33.0530, 33.4000, 33.0198/33.0598, 33.4031, 33.0229/33.0629, 33.4032, 33.0194/33.0594, 33.0244/33.0245.
> Three more for our safety plan. We understand no module can carry a tray's exhaust (160 m3/h), so each exhausted slot gets its own 2 in duct dock beside yours, run in the same docking cycle: please confirm, and tell us if you make a self-closing DN50 coupling for a docking plate. May the two spare poles carry a bond loop that proves the tray's bond through the coupling, and what is the PE contact's resistance as a static ground path? Which modules are rated for a Class II location, if the lift's interior is classified?
> Please include maintenance intervals, spares and prices. [name, email **[to confirm]**]

### 7. Sources
[Stäubli North America](https://staubli.com/us/en/about-us/who-we-are/staubli-north-america.html) (search snippet; the runner got 403, and the Pi's fetch of
the electrical-connectors page returned a stub), [CombiTac catalogue](https://m.keiconn.com/assets/pdf/Staubli-CombiTac-MainCatalog.pdf) (search result).
- Model check: [Stäubli CombiTac uniq page](https://www.staubli.com/en/electrical-connectors/modular-connector-combitac/combitac-uniq) and [CombiTac direqt launch, 2020](https://www.news-medical.net/news/20200724/Staubli-Introduces-CombiTac-direqt.aspx) (2026-11-07, search snippet; the CombiTac uniq page gave the runner 403).
- Counts and modules (2026-12-01): PR #318 at [`fb00a1d`](https://github.com/vertical-cloud-lab/byu-vcl/tree/fb00a1d/vertical-lab): `setup_lab.py` (`TRAYS`, `PASSIVE`, `TALL_TRAYS`), `notes/tray_plan.md`, [`notes/coupling.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/notes/coupling.md) and `out/upkeep_model.json` (`realism.bay_docks`, `realism.tray_couplings`); the duct dock, [`safety/exhausted-enclosures-combitac-exhaust.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md) §3-4 (#480); Stäubli's [CombiTac uniq catalogue CT-Main-11014009-en](https://www.staubli.com/content/dam/spot/CT-Main-11014009-en.pdf) (as `notes/coupling.md` read it, 2026-11-18; not re-read here).
- Order numbers and prices (2026-12-01): the parts data of Stäubli's [CombiTac configurator](https://configurator.combitac.com/) (v1.7.3, read from its script; no prices without an account); RS [33.0131](https://uk.rs-online.com/web/p/heavy-duty-power-connector-contacts/1792444) and [33.0531](https://uk.rs-online.com/web/p/heavy-duty-power-connector-contacts/1792450) (search snippets; RS answered 403). Mouser, Digi-Key, Newark, Allied, Heilind, TTI, Conrad and Distrelec showed no CombiTac price.

---

## 8. Tray UPSs: Vertiv Liebert lithium-ion (twelve, in three sizes), and Eaton

### 1. What we'd buy
**Twelve UPSs, one on each powered tray, in three sizes** (`notes/ups.md`, round 12; Sterling, PR #318, 2026-11-18: "identify real UPS's ... multiple capacities depending on the tray requirements"). Each tray's machines are split, plug by plug, between a **backed** branch through its UPS and an **unbacked** one straight from the dock (heaters, presses, vacuum pumps, printers). Each tray gets the smallest real unit that carries its backed branch at its rated draw and runs 10 minutes at its typical draw. The six trays with a PC, a vacuum, a beam or a measurement in progress (A, D, E, K, L, M) take an online unit.

| Unit (with the RDU120 network card) | Kind | As it stands (H × thickness × depth), mass | Trays | Qty |
|---|---|---|---|---|
| Vertiv Liebert **PSI5-800SRT2ULIN** | 800 VA / 720 W, line-interactive | 439 × 86 × 300 mm, 8.4 kg | B, C, F, G, H, I | 6 |
| Vertiv Liebert **GXT5LI-1500LVRT2UXLN** | 1500 VA / 1350 W, online | 430 × 85 × 476 mm, 18.0 kg | A, E, K, L, M | 5 |
| Vertiv Liebert **GXT5LI-3000LVRT2UXLN** | 3000 VA / 2700 W, online | 430 × 85 × 546 mm, 21.5 kg | D | 1 |

- **Mind the N.** `notes/ups.md` names the GXT5s as GXT5LI-1500LVRT2UXL and -3000LVRT2UXL, but Vertiv's pages for those two give the RDU120 card as optional; the versions with it included end in N (pages read, 2026-12-01: "w/optional" against "with included" RDU120). The PSI5-800SRT2ULIN already includes its card. Order the N versions, or the plain ones and six RDU120 cards.
- All three are lithium iron phosphate and carry Vertiv's 5-year warranty on the unit and the battery. They take the same IntelliSlot RDU120 card, so one card, one piece of software (SNMP, or NUT for the lab's own monitoring) and one spares kit cover all twelve.
- Each stands on its side at the tray's back right, display up, in a cradle of two steel angles and two ratchet straps (ours).
- **The six passive stores need none:** J, N and O since round 11, and S, P and Q since round 14.
- **Until round 11 the model put an Eaton 5PX1500RTNG2 on every tray, and this section quoted 15 of them.** Round 12 found that couldn't work. Tray F put 3.7 kW through a 1440 W unit, tray C's printers would have overloaded it, and tray D's backed branch alone reaches 2.5 kVA, which needs the 3000 VA unit. Eaton stays below, as the alternative.
- **Why lithium, and why Vertiv** (`notes/ups.md`). Every tray goes on battery once per transit, 34 to 4,546 times a year, so heat, weight and getting the battery out of a tray in a lift matter more than cycles. Vertiv was the only maker with a short (300 mm) lithium line-interactive unit, lithium online units shallow enough for trays K and M (530 mm in front of their camera posts), and one card across the range.
- **Price (2026-12-01):**
  - **PSI5-800SRT2ULIN:** $1,465-1,708 (Newegg Business $1,465.00, Avendor $1,621.99, Connection $1,708.05, out of stock; SHI's list price $2,265.00; all search snippets). CDW lists only the version without the N, which it marks "discontinued on September 07, 2026" in its own listing.
  - **GXT5LI-1500LVRT2UXLN:** no US price found; Graybar lists it but takes no online orders (1-855-347-2839). Without the card, the GXT5LI-1500LVRT2UXL is **$2,706.99** at CDW (list $3,851.00, in stock). At the 3000 VA size the card adds $302, so about **$3,000** each (*ours*).
  - **GXT5LI-3000LVRT2UXLN:** **$5,673.99** at CDW (list $7,599.00, in stock); $5,371.99 without the card. CDW names the card RDU101 where Vertiv's page says RDU120: ask.
  - **Twelve:** about **$29,500-31,000** (*ours*: 6 × $1,465-1,708, 5 × $3,000 and $5,674). Round 11's 15 Eatons came to $23,500-26,500.
- **Model check (2026-12-01):** **current**. Vertiv's pages for the PSI5-800SRT2ULIN and all four GXT5LI SKUs (with and without the N) show them as normal products, with no discontinued notice and no successor (page read). Vertiv publishes no lead time.
- **Model check (2026-11-07), Eaton:** 5PX1500RTNG2 **current**; 9PX lithium-ion **current**; APC Smart-UPS Ultra at 1.5 kVA 2U **unconfirmed** (none found). DigiKey lists the 5PX1500RTNG2 as "Active" with a 2-week factory lead time, and Eaton names the 5PX G2 as the replacement for the end-of-life 5PX. Eaton's own SKU page (<https://www.eaton.com/us/en-us/skuPage.5PX1500RTNG2.html>), which timed out on the runner, opened in headed Chromium on the stream-cam Pi (2026-11-07 22:51 UTC): live, with no discontinued notice; "5PX G2 UPS, 2U, 1440 VA, 1440 W, 5-15P input, Outputs: (8) 5-15R, 120V, Network card", 50.7 lb, user-replaceable battery, the Gigabit Network Card (NETWORK-M2) "included and pre-installed", and a ship-in-rack option with the RK4PRS rail kit. No lithium 5PX G2 SKU was found: the lithium options are the Eaton 9PX1500RT-L and 9PX1500RTN-L (1500 VA but 1350 W, 2U, 8 × 5-15R), or Eaton's separate 5P lithium-ion line; the only Smart-UPS Ultra found is 2,200 VA in 1U, and APC's 1500 VA lithium-ion Smart-UPS (SMTL1500RM3UC) is 3U, so it takes more room on a tray. (<https://www.digikey.ca/en/products/detail/eaton-tripp-lite/5PX1500RTNG2/17766528>)

**Eaton, the alternative** (`notes/ups.md`).
- **For the six online trays,** Eaton's 9PX Li-ion: 5 × **9PX1500RTN-L** (1500 VA / 1350 W, network card included, **$3,198.99** at CDW, backordered) and 1 × **9PX3000RTN-L** for tray D (**$5,826.99** at CDW, 4-6+ weeks; page read, 2026-12-01).
  - CDW rates the 9PX3000RTN-L at **2400 W**, which is under tray D's 2,541 W rated backed branch. Eaton's own page shows 2700 W (search snippet). Ask.
  - It is 605 mm deep against the GXT5LI-3000's 546 mm, so check it against tray D's room.
  - Its plug is a NEMA L5-30P.
- **For the six light trays** Eaton has nothing short enough in lithium: its smallest lithium unit, the 5P1500R-L, is 554 mm deep, more than tray F has in front of its furnace. The lead-acid **5PX1500RTNG2** is 447 mm deep and was rounds 4-11's box there. It carries any of their backed branches (114-514 W) at $1,566-1,767 each (resellers, 2026-11-07), but weighs 50.7 lb and needs a battery change every 3-5 years.
- **All twelve from Eaton:** about **$31,200-32,400** (*ours*).

### 2. Specs
- **PSI5-800SRT2ULIN:** 800 VA / 720 W, line-interactive (4-6 ms transfer), 2U short depth, 3.39 × 17.28 × 11.81 in, 18.5 lb (Vertiv's catalogue page). Its no-load draw isn't published; the model assumes 4 W.
- **GXT5LI-1500LVRT2UXLN and -3000LVRT2UXLN:** online double conversion, 2U; 18.0 kg and 476 mm deep, and 21.5 kg and 546 mm (Vertiv). Runtime: Vertiv's guide gives 14 and 6 min at full load, ENERGY STAR 9 min at 50 % and 3 min at 100 % for both. The sizing uses the lower.
- **Runtime at each tray's typical draw** (`notes/ups.md`, *ours* from those figures): 19-36 min on the online trays (22 min on D), 103-360 min on the light ones.
- **All three:** LiFePO4, with "up to 10 years" of battery life (Vertiv); the IntelliSlot RDU120 card; a 5-year warranty.
- **Eaton 5PX1500RTNG2:** 1440 VA / 1440 W, 120 V, 2U, 86 × 437 × 447 mm, 50.7 lb, 8 × NEMA 5-15R, the Gigabit network card (NETWORK-M2) included, a user-replaceable battery (Eaton's SKU page, 2026-11-07).
- **Eaton 9PX Li-ion:** the 9PX1500RTN-L is 1500 VA / 1350 W, 2U, 8 × 5-15R, 450 mm deep; the 9PX3000RTN-L is 605 mm deep (`notes/ups.md`).

### 3. Contact
- **Vertiv** (verified: <https://www.vertiv.com/en-us/contacts/>, page read 2026-12-01): headquarters, Westerville, OH, +1 614 888 0246; Americas headquarters +1 614 841 6400. No sales email is published. Sales goes through a "contact sales" search by ZIP code and product type, with an e-mail form (<https://www.vertiv.com/en-us/contacts/sales/>, which needs JavaScript, so it wasn't searched), the "How to buy" page (<https://www.vertiv.com/en-us/contacts/how-to-buy/>), and a single-phase UPS form whose specialist "will reach out ... connect you with the right reseller" (<https://www.vertiv.com/en-us/campaigns/single-phase-ups/>, search snippet). Service and support: **Vertiv Services, +1 800 543 2378**, on every product page (support, not sales).
- **No Utah partner found:** Vertiv's partner locator needs JavaScript. **Resellers:** CDW (the GXT5LIs in stock), Graybar (1-855-347-2839; the national line, and its Orem branch is in section 28), Connection, SHI, Newegg Business.
- **Eaton** (Tripp Lite): **cpdipresaleshelp@eaton.com**, +1 773-869-1776, 10000 Woodward Avenue, Woodridge, IL 60517 (as shown on a Tripp Lite compare page;
(unverified: `tripplite.eaton.com` redirects the runner and the Pi to the Eaton site's pages, which list no presales address or phone, 2026-11-07; a web search of the Eaton-hosted 5PX G2 product page returned the same address, phone, +1 773-869-1329 and `cpdipresaleshelp@eaton.com`, so it is plausible but not re-read). No Utah Eaton rep found. Eaton's 5PX1500RTNG2 page, read in headed Chromium on the Pi (2026-11-07), offers only "Contact me about this product" and "How to buy" buttons, with no phone or email in its text, so the presales address above is still not re-read.
Resellers: CompSource **800-356-5794** (seller listing; compsource.com returned 403, unverified), Provantage 800-336-1166 (search result, unverified), Barcodes Inc. (quote form), DigiKey, CDW (the 9PX Li-ion).

### 4. Open questions
**For Vertiv:**
1. **Runtime** at each tray's typical draw (16-540 W), including below the lightest load Vertiv publishes, where the model scaled it as 1/W; and the PSI5-800's no-load draw.
2. **On its side, strapped into a cradle** on a tray that starts and stops at up to about 1 m/s²: the allowed orientations, and vibration limits.
3. **Temperature inside a Shuttle:** the operating and charging limits (up to 40 °C?), and the battery's life there.
4. **A transfer per transit,** 34 to 4,546 a year a tray, at most about 0.44 % depth of discharge each (`out/upkeep_model.json`): any limit on the number of transfers?
5. **A hard-wired remote emergency power-off input** on the GXT5LI and the PSI5, and whether a **GFCI downstream** of a GXT5's output still trips while it runs on battery (`safety/electrical-safety.md` §10, question 7).
6. **"On battery" to the tray's controller:** a dry contact, or the RDU120's SNMP traps; NUT support. Which card ships in the N bundles (CDW says RDU101 for the 3000 VA)?
7. **UL 1973 and UL 9540A data** for the batteries, in a closed lift with metal powders.
8. PM, the battery's replacement interval and price, spares, a service contract and the response time in Utah.

**For Eaton (the alternative):** the same for the 9PX Li-ion; the 9PX3000RTN-L's real output (2400 W at CDW, 2700 W on Eaton's page); and, for the 5PX1500RTNG2, the battery's life when recharged at every transit, side mounting, the temperature limit, and a relay for "on battery".

### 5. Intake
Quantity 12: 6 × PSI5-800SRT2ULIN, 5 × GXT5LI-1500LVRT2UXLN and 1 × GXT5LI-3000LVRT2UXLN. Backed load per tray 114-2,541 W rated and 16-540 W typical (`notes/ups.md`, tray by tray); at least 10 minutes at the typical draw; 6-8 s on battery per transit; 120 V from the dock's 208Y/120 V; rack/tower, mounted on its side; network management (SNMP, NUT); ambient inside a ventilated VLM.

### Alternatives
| Option | Why | Caution |
|---|---|---|
| Eaton **9PX Li-ion**, 1500 and 3000 VA, for the online trays | Eaton's own lithium, with the fullest runtime tables | 450 and 605 mm deep; the 3000 VA's rating (2400 or 2700 W) to confirm; nothing as short as the PSI5 for the light trays |
| Eaton **5PX1500RTNG2**, for the light trays | rounds 4-11's box; current; cheaper | lead-acid: heavier, heat-sensitive, and a battery change every 3-5 years on a tray inside a lift |
| **APC Smart-UPS Ultra** (lithium-ion) | 10-year battery, short charge | starts at 2.2 kVA and 560 mm deep (`notes/ups.md`): too deep for trays K and M |
| A **supercapacitor or LiFePO4** DC bus on the tray | no chemistry limit for a 6 s transit | custom, needs a certified supply, and the rule is now 10 minutes, not 6 s |
Lithium's pros: longer life and about 1/3 the weight, and quicker recharge for one transfer per transit. Its cons: **fire risk in a sealed, enclosed VLM** (a lithium cell in a closed enclosure with powders; ask the
AHJ about NFPA 855's small-system rules and the sprinkler design), the temperature limit for charging, and cost. Ask each maker for UL 1973/UL 9540A data.

### 6. Draft email
> **To:** Vertiv, through its single-phase UPS form or "contact sales" (searched by a Provo ZIP code), and a reseller (CDW)
> **Subject:** Budgetary quote: 12 Liebert lithium-ion UPSs (6 × PSI5-800SRT2ULIN, 5 × GXT5LI-1500LVRT2UXLN, 1 × GXT5LI-3000LVRT2UXLN), university lab
>
> We plan one UPS on each of 12 instrument trays in two vertical lift modules: 6 × PSI5-800SRT2ULIN, 5 × GXT5LI-1500LVRT2UXLN and 1 × GXT5LI-3000LVRT2UXLN, all with the RDU120 card.
> Each carries its tray's backed loads (16-540 W typical, up to 2.5 kW rated) through every transfer in the lift, 6-8 s on battery up to about 4,500 times a year, and for at least 10 minutes if a tray is stranded.
> Please quote them (budgetary, academic) with lead times, and tell us: the runtime at our loads; whether they may be mounted on their side in a strapped cradle on a moving tray; the operating and charging temperature limits;
> whether the GXT5LI and PSI5 accept a hard-wired remote emergency power-off; whether a GFCI downstream of a GXT5's output still trips on battery; how a unit signals "on battery" to a controller, and which card the N bundles ship with;
> and the batteries' UL 1973 / UL 9540A data. Please include the PM schedule, the battery replacement interval and price, spares, a service contract and your response time in Utah. [name, email **[to confirm]**]

> **To:** `cpdipresaleshelp@eaton.com` (confirm on eaton.com) and a reseller (CompSource, CDW)
> **Subject:** Quote: Eaton 9PX Li-ion (5 × 9PX1500RTN-L, 1 × 9PX3000RTN-L) and 6 × 5PX1500RTNG2, as an alternative, university lab
>
> We are comparing UPSs for 12 instrument trays in a vertical lift module, each recharged at every transfer (up to about 4,500 a year). As the alternative to our first choice, please quote 5 × 9PX1500RTN-L and 1 × 9PX3000RTN-L
> for six online trays (one of them carries 2.5 kW rated: please confirm the 9PX3000RTN-L's output in watts), and 6 × 5PX1500RTNG2 for six lighter trays, or a lithium unit under 300 mm deep if you have one.
> Please give the battery chemistry, rated cycles, side mounting, temperature limits and a relay for "on battery", with the PM schedule, the battery replacement interval and price, and a service contract. [name, email **[to confirm]**]

### 7. Sources
[Tripp Lite compare page](https://blog.tripplite.com/products/products-compare/mids/5PX1500HRTG2,5PX1500RTNG2), [CompSource](https://www.compsource.com/buy/5PX1500RTNG2/Eaton-1191),
[Eaton Tripp Lite 5PX1500RTG2 support](https://tripplite.eaton.com/support/5PX1500RTG2) (search results, 2026-11-07, not fetched); `notes/services.md`.
- Model check: [DigiKey 5PX1500RTNG2](https://www.digikey.ca/en/products/detail/eaton-tripp-lite/5PX1500RTNG2/17766528) and [Eaton 5PX end-of-life page](https://www.eaton.com/us/en-us/catalog/backup-power-ups-surge-it-power-distribution/eaton-5px-ups.html) (2026-11-07, search snippet; the [Eaton SKU page](https://www.eaton.com/us/en-us/skuPage.5PX1500RTNG2.html) timed out twice from the runner); [Crescent Electric 9PX lithium-ion 1500 VA](https://www.crescentelectric.com/product/1347128/eaton-9px-lithium-ion-ups-2u-1500-va-1350-w-5-15p-input-outputs-8-5-15r-120v) and [CDW 9PX1500RTN-L](https://www.cdw.com/product/eaton-9px-1500-120v-rt-li-ion-w-nmc/6405815) (2026-11-07, search snippet); [Eaton single-phase lithium-ion brochure](https://www.eaton.com/content/dam/eaton/products/backup-power-ups-surge-it-power-distribution/backup-power-ups/lithium-ion-batteries/eaton-single-phase-ups-lithium-ion-solutions-brochure.pdf) (2026-11-07, search snippet); APC [Smart-UPS Ultra 2200 VA 1U](https://shop.se.com/pro/us/en/product/apc-smart-ups-ultra-on-line-2200va-lithium-ion-rack-tower-1u-120v-5x-5-20r-1x-l5-20r-nema-outlets-smartconnect-extended-runtime-w-rail-kit/) and [SMTL1500RM3UC](https://www.apc.com/ca/en/product/SMTL1500RM3UC/apc-smartups-line-interactive-1500va-lithiumion-rackmount-3u-120v-6x-nema-515r-outlets-smartconnect-port+smartslot-short-depth-avr-lcd/) (2026-11-07, search snippet).
- **The twelve, by tray (2026-12-01):** PR #318 at [`fb00a1d`](https://github.com/vertical-cloud-lab/byu-vcl/tree/fb00a1d/vertical-lab): [`notes/ups.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/notes/ups.md) (round 12: the units, the sizing rule, the tray table; "#331's quote list should add all three"), `notes/services.md`, `out/upkeep_model.json` and `safety/electrical-safety.md` §5 and §10.
- **Vertiv (2026-12-01, page read):** [PSI5-800SRT2ULIN](https://www.vertiv.com/en-us/products-catalog/critical-power/uninterruptible-power-supplies-ups/psi5-800srt2ulin/) ("an included network management card"); [GXT5LI-1500LVRT2UXL](https://www.vertiv.com/en-us/products-catalog/critical-power/uninterruptible-power-supplies-ups/gxt5li-1500lvrt2uxl/), [-1500LVRT2UXLN](https://www.vertiv.com/en-us/products-catalog/critical-power/uninterruptible-power-supplies-ups/gxt5li-1500lvrt2uxln/), [-3000LVRT2UXL](https://www.vertiv.com/en-us/products-catalog/critical-power/uninterruptible-power-supplies-ups/gxt5li-3000lvrt2uxl/) and [-3000LVRT2UXLN](https://www.vertiv.com/en-us/products-catalog/critical-power/uninterruptible-power-supplies-ups/gxt5li-3000lvrt2uxln/); [contacts](https://www.vertiv.com/en-us/contacts/) and [how to buy](https://www.vertiv.com/en-us/contacts/how-to-buy/).
- **Prices (2026-12-01):** CDW, page read: [GXT5LI-1500LVRT2UXL](https://www.cdw.com/product/vertiv-liebert-gxt5-lithium-ion-online-ups-1500va-1350w-120v-rack-tower/6994432), [GXT5LI-3000LVRT2UXL](https://www.cdw.com/product/gxt5-li-ion-3000va-ups-120v-rck-twr/7155549), [GXT5LI-3000LVRT2UXLN](https://www.cdw.com/product/vertiv-liebert-gxt5-lithium-ion-n-online-ups-3000va-2700w-120v-rack-tower/6877602), [PSI5-800SRT2ULI](https://www.cdw.com/product/vertiv-psi5-800va-li-ion-short-ups/8123454), [9PX1500RTN-L](https://www.cdw.com/product/eaton-9px-lithium-ion-ups-1500va-1350w-120v-2u-rack-tower-net-card-included/6405815) and [9PX3000RTN-L](https://www.cdw.com/product/eaton-9px-lithium-ion-ups-3000va-2400w-120v-2u-rack-tower-network-card-incl/6405813); [Graybar GXT5LI-1500LVRT2UXLN](https://graybar.com/gxt5-lithium-ion-n-ups-1500va-1350-120v/p/26579405) (page read, no price). Search snippets: PSI5-800SRT2ULIN at [Newegg Business](https://www.neweggbusiness.com/vertiv-psi5-800srt2ulin-nema-5-15r/p/9B-42-988-112), [Avendor](https://www.avendor.com/products/vertiv-liebert-psi5-lithium-800va-short-depth-2u-rack-tower-w-rdu120-120v), [Connection](https://www.connection.com/product/vertiv-vertiv-liebert-psi5-lithium-80/psi5-800srt2ulin/41998518) and [SHI](https://www.shidirect.com/product/49016391/Liebert-PSI5-PSI5-800SRT2ULIN).

---

## 9. Parker Balston UHPN2-1100 nitrogen generator

### 1. What we'd buy
**Parker Balston UHPN2-1100** ×1 (99.9999 % N2 at 1,100 cc/min, 120 V), beside the VLM, piped to each tray's N2 inlet (`notes/services.md`). It needs **clean dry compressed air at 60-125 psig**
and has no compressor: buy a **Powerex compressor** or use house air. It is 889 mm tall, so it fits **Bay M** (895 mm) of a Modula but not a Kardex tray.
- **Model check (2026-11-07):** **current**. Distributors still list the UHPN2-1100 (Fisher; GovSci, "call for lead time"), and no end-of-life notice or successor was found. Parker's own pages were not read (403). (<https://www.fishersci.com/shop/products/parker-balston-nitrogen-generators-uhpn2-series-1/06711710>)

### 2. Specs
120 V / 60 Hz, about **700 W**; inlet 1/4 in, outlet 1/8 in; **35 × 12 × 16 in (889 × 305 × 406 mm)**, shipping 137 lb (62 kg), about 50 kg dry; output to 85 psig.
Resellers: Marshall Scientific **$17,910**, Chromtech **$18,917**; GovSci, GMI, GenTech, Fisher.

### 3. Contact
Parker Balston technical services **1-800-343-4048**, 8 AM-5 PM Eastern, `balstontechsupport@parker.com` (North America), Industrial Gas Filtration and Generation Division, 242 Neck Road, Haverhill, MA 01835, <https://www.parker.com/labgas> (partial: a web search reports these from Parker's own UHPN2 upgrade-instructions PDF, <https://www.parker.com/content/dam/Parker-com/Literature/IGFG/PDF-Files/TI-UHPN2-UPG_RevA.pdf>, but parker.com returned 403 to the runner, the Pi and WebFetch, and balstonlabgasgenerators.com did not connect, 2026-11-07).
Third pass (2026-11-07 22:48-22:50 UTC): parker.com answered **Akamai "Access Denied" even to headed Chromium on the stream-cam Pi**, for <https://www.parker.com/labgas> and for the home page, so the Parker contact stays **partial**; ask a person on a normal browser, or a Fisher or VWR rep, to confirm it.
Sales through a lab-supply distributor (above). No Utah distributor found (unverified).

### 4. Open questions
Is **1.1 L/min** enough for the trays' purge (how many trays at once)? A larger model; **air quality** (dew point, oil) needed; the **compressor** pairing; **catalyst module**; PM (filter
elements, catalyst), consumable prices, service contract; piping to 15 couplings; **O2 monitoring**.

**Safety batch (2026-12-01):** the paired compressor's **sound level at 1 m**, and an enclosed version (at 3,000 ft² the plant shares the room). `gas-cylinders.md` buffers the generator with **two N₂ cylinders on a changeover regulator, teed into its outlet with a check valve** (a receiver tank of 6 in or more would need an ASME stamp in Utah): does Parker allow that on the outlet? The O₂ monitor beside it is PureAire's (section 24).

### 5. Intake
N2 demand: purge-only glovebox plus inerting vessels, about 1-5 L/min peak **[to confirm]**; purity 99.999 %+; house air **[to confirm pressure and dew point]**; space beside the VLM; 120 V circuit.

### 6. Draft email
> **To:** a Parker Balston distributor (Marshall Scientific; Parker 1-800-343-4048)
> **Subject:** Quote: UHPN2-1100 with compressor, university lab, Utah
>
> Please quote a UHPN2-1100 nitrogen generator with a matching air compressor, academic price, delivery to Provo, UT. Our N2 demand is about 1-5 L/min peak to a purge-only glovebox and
> instrument purges. Please advise if a larger model is needed, and the filter and catalyst PM schedule with prices and a service contract.
> For our safety plan: the compressor's sound level at 1 m (and an enclosed version), and whether two N2 cylinders on a changeover regulator may tee into the generator's outlet through a check valve as a buffer. [name, email **[to confirm]**]

### 7. Sources
[Marshall Scientific](https://new.marshallscientific.com/Parker-Balston-UHPN2-1100-Ultra-Pure-Nitrogen-Gas-p/uhpn2-1100.htm), [Chromtech](https://chromtech.com/uhpn2-1100-nitrogen-generator-11lpm-with-catalyst-mod),
[GMI spec page](https://supplies.gmi-inc.com/product/parker-nitrogen-generator-uhpn2-1100-model-ultra-high-purity-zero-grade/) (search results, 2026-11-07, not fetched).
- Model check: [Fisher Scientific UHPN2 listing](https://www.fishersci.com/shop/products/parker-balston-nitrogen-generators-uhpn2-series-1/06711710) and [GovSci UHPN2-1100](https://www.govsci.com/product-detail/Parker--Hannifin/UHPN2-1100/EA) (2026-11-07, search snippet; Parker's own pages not read, 403).

---

## 10. Thermo Scientific ThermoFlex 900 recirculating chiller

### 1. What we'd buy
**ThermoFlex 900** (TF900, 120 V) ×1 beside the VLM, 900 W at 20 °C (`notes/services.md`), feeding the trays' LCT06 couplings. The model draws a placeholder box; **size and electrical input were not found**.
For the **rePowder atomizer** the notes use a separate chiller (`notes/services.md`).
- **Model check (2026-11-07):** **current**. Thermo's TF900 page still offers the TF900 for quote, beside a low-noise TF900-LN; Fisher's discontinued flags are on 2500-5000 W ThermoFlex units, not the 900. (<https://www.thermofisher.com/order/catalog/product/TF900>)

### 2. Specs
Up to 900 W at 60 Hz (750 W at 50 Hz); 5-40 °C; CE and CSA. Resellers give **conflicting** weights (125 lb vs 250 lb for 120 V) and dimensions (32 × 19 × 32 in?). Use Thermo's manual for catalog number TF900.

### 3. Contact
Thermo Fisher Scientific US: the order page <https://www.thermofisher.com/order/catalog/product/TF900>; Fisher Scientific customer service **1-800-766-7000** (partial: shown as the number to call in Fisher's own page text, <https://www.fishersci.com/us/en/contact-us.html>, via the Pi's Chromium, 2026-11-07; the page lists no sales-specific line). thermofisher.com's contact page lists no number in its page text (the TF900 order page loaded but gave no phone). No Utah rep found (unverified).

### 4. Open questions
Dimensions, weight, **electrical input (120 V circuit, A)**, **heat rejected into the room**, pump pressure/flow at the trays' 2 × LCT06 inserts (8.48 L/min at 5 m/s is the insert's rating), coolant (water + inhibitor), whether 900 W is enough for the 12 powered trays (14 docks, with the two bays), PM, spares and service.

**Safety batch (2026-12-01):** quote the **TF900-LN** (low noise) beside the TF900 and give both **sound levels at 1 m**; a **low-level alarm contact** the gas-detection controller can read as a leak (section 25); and whether it may stand on a GFCI receptacle (`electrical-safety.md` §2 puts the plant on one).

### 5. Intake
Heat load: up to about 7 kW into the VLM with everything on (most is **air**, not water; **[to confirm]** the water share per tray: furnace, polisher, atomizer); temperature 20 °C; flow per tray; 120 V.

### 6. Draft email
> **To:** Thermo Fisher Scientific (TF900 order page / Fisher US sales)
> **Subject:** TF900 specifications and quote for a laboratory tray cooling loop
>
> Please send the TF900's dimensions, weight, input current at 120 V, flow and pressure curve, and a budgetary quote with a coolant kit and a PM schedule, spares and service price. We will tap about
> 2 × G1/4 at each of 14 docks (12 instrument trays and two loading bays), **[to confirm]** total water load. Please quote the TF900-LN (low noise) beside it, with both
> sound levels at 1 m, a low-level alarm contact we can wire to a leak input, and whether it may run from a GFCI receptacle. [name, email]

### 7. Sources
[Thermo TF900 page](https://www.thermofisher.com/order/catalog/product/TF900), [Fisher listing](https://www.fishersci.com/shop/products/thermoflex-recirculating-chillers/13875057), a used listing (search results, 2026-11-07).
- Model check: [Thermo TF900 page](https://www.thermofisher.com/order/catalog/product/TF900) (2026-11-07, runner); [Fisher ThermoFlex listing](https://www.fishersci.com/shop/products/thermoflex-recirculating-chillers/13875057) (2026-11-07, search snippet).

---

## 11. Gas supply in Utah: Airgas, Linde, Norco

### 1. What we'd buy
**Argon** (atomizer and LPBF printer; cylinders, MicroBulk or a bulk tank) and **nitrogen** (backup to the generator; liquid N2 dewars), with a cylinder-rental contract.
Volumes are **[to confirm]**: the atomizer's argon per run (about 700 runs a year) is in `notes/alloy_atomize.md`.
- **Safety batch (2026-12-01), `safety/gas-cylinders.md`:** a **microbulk argon tank on the lab's own pad** feeding the house line (about $470 a month plus $50 telemetry and the gas, per `facility/utilities.md` as cited there), with **two argon cylinders on an automatic switchover as the reserve**; **two nitrogen cylinders** as the N₂ generator's buffer; **helium** for the XRF on tray M in a cylinder of **2 m³ (80 ft³) or less**, and one small cylinder for the ICP-MS collision cell (not the H₂ option); **forming gas as 5 % H₂ in nitrogen** (non-flammable, UN1956), half a 50 L cylinder a year, with a **restrictive flow orifice** in its valve if it must be argon-based; the ICP-MS's 180 L liquid-argon dewar every 2-3 weeks until the ICP-MS is on the house line. Bank: 8 positions (2 argon reserve, 2 N₂ buffer, 1 forming gas, 3 for swaps and empties). Benchmarks for rental: about $3 a month per high-pressure cylinder and $30 per liquid cylinder on Maine's 2024 Airgas contract, $6.25 at ASU. The bank's hardware (carts, tags, manifolds, an excess-flow valve) is section 34.
- **Model check (2026-11-07):** n/a: gas supply, not a model.

### 2. Specs
Argon 99.999 % (UHP) for LPBF and atomizing; N2 UHP; CGA 580 outlet; cylinder cage and **oxygen deficiency monitors** in rooms with bulk or many cylinders.

### 3. Contact
- **Airgas:** customer service **866-935-3370**; Salt Lake City: the **Airgas Store at 3415 South 700 West (84119), (801) 288-5010**, and an **Airgas Dry Ice site at 1211 South Pioneer Road (84104), (801) 977-9215** (the first pass wrongly listed the Pioneer Road site as a gas branch)
  (verified: <https://locations.airgas.com/ut/saltlakecity/>, 2026-11-07; 866-935-3370 is on that page too). Airgas's general contact form is <https://www.airgas.com/contact-us> (verified). MicroBulk argon is offered company-wide; bulk at these branches is unverified (ask).
- **Linde:** Linde Gas & Equipment cylinders and welding supplies: product orders **1-800-225-8247**, customer service and technical support **1-877-772-9247**; general **1-844-44LINDE (1-844-445-4633)**, `contactus@linde.com`
  (verified: <https://www.lindeus.com/contact-us>, 2026-11-07). Salt Lake City sites 6880 S 2300 E (84121), welding center 1884 S 300 W (84115) and a Magna plant at 12385 W Alternate Hwy 50 (84044) come from directory listings; Linde's page names no Utah branch phone (unverified: use the national lines to be routed).
- **Norco:** 2006 W 1500 S, Salt Lake City 84104 and 3750 W 2100 S, 84120, plus West Jordan (directory listings); Norco serves ID, OR, WA, MT, NV, UT, WY and runs its own ASUs (unverified: <https://www.norco-inc.com/> loads but its branch finder is script-driven and gave no branch address or phone to the runner or the Pi's Chromium on 2026-11-07; a phone-less "Contact Us" and "Branch Finder" are the only routes found).
- **Academic:** university cylinder contracts through BYU Purchasing (unverified). BYU Financial Services' tax pages say a vendor needs the University's Utah charitable exemption certificate (purchases of $1,000 or more) or a TC-73 seller contract (under $1,000); see <https://finserve.byu.edu/sales-tax-faqs> (search result, 2026-11-07); BYU tax-exempt status is for BYU Purchasing to confirm.

### 4. Open questions
Bulk vs cylinders at our consumption; delivery schedule, tank siting and the **vaporizer and regulators**; gas purity certificates; cylinder rental rates; **LN2 for the XRF or SEM**; the delivery truck's access to the room.

**Safety batch (2026-12-01):** the microbulk tank's rent, telemetry and fill schedule, and its setbacks (IFC Table 5504.3.1.1); BYU's contract rental rate against the benchmarks above; **5 % H₂ in nitrogen** forming gas, and the price of a **restrictive flow orifice** in the cylinder valve; a helium cylinder of 2 m³ or less; and prices for the cylinder hardware Airgas lists (Saf-T-Cart 750-10, Harper 8547 dewar dolly, Accuform FULL / IN USE / EMPTY tags, Victor manifolds; section 34) and the Tillman welding blankets and screens (section 38).

### 5. Intake
Gases and purity; usage per month **[to confirm]**; delivery address and dock; cylinder storage plan and fire marshal approval; account type (BYU PO).

### 6. Draft email
> **To:** Airgas (866-935-3370), Linde and Norco Salt Lake City branches
> **Subject:** Argon and nitrogen supply for a university metal-powder laboratory, Provo UT
>
> We need UHP argon (atomizer and LPBF printer) and nitrogen, about **[to confirm]** cylinders a month, delivered to BYU in Provo. Please quote cylinder rental, MicroBulk or a bulk argon tank if the volume
> justifies it, delivery schedule and regulators/manifold options, and the BYU academic price.
>
> Our safety plan settles on a MicroBulk argon tank on our own pad feeding a house line: please give its rent, telemetry, fill schedule and setbacks, with two argon cylinders on automatic switchover as the reserve. Please also quote two N2 cylinders as a buffer for a nitrogen generator, helium in a cylinder of 2 m3 (80 ft3) or less, forming gas as 5 % H2 in nitrogen (and the price of a restrictive flow orifice in its valve), and our cylinder hardware list (carts, a dewar dolly, FULL / IN USE / EMPTY tags, manifolds, an excess-flow valve, welding blankets and screens). [name, email **[to confirm]**]

### 7. Sources
[Airgas Utah locator](https://locations.airgas.com/ut/), [SLC branch](https://locations.airgas.com/ut/saltlakecity/airgas-store-c250.html), [Airgas locator](https://locations.airgas.com/ut/saltlakecity/) and [Linde contact page](https://www.lindeus.com/contact-us) (runner, 2026-11-07); Norco and Linde Utah addresses from directory listings and job postings (search snippets).

---


## 12. Labconco Protector XStream, 4 ft ducted hood

### 1. What we'd buy
**Labconco Protector XStream laboratory hood, 4 ft (1219 mm)**, on a base cabinet (1219 × 958 × 2581 mm, about 260 kg, on the floor), 18 in (457 mm) sash stop, ducted to the building exhaust (`notes/instruments_r7.md`).
Role: wet work (etching without HF, solvents, the sieve's IPA bath). Round 8 removed HF: Keller's reagent goes to the BYU facility, not this hood (`notes/lab_r8.md`).
- **Model check (2026-11-07):** **superseded by catalog 110410000** (same name). Labconco marks the 4 ft XStream catalog numbers 9840400-9840403 discontinued and names 110410000, a "4' Protector XStream Laboratory Hood", as the replacement; distributors list it at 100-115 V and 48.0 × 37.7 × 59.0 in (1219 × 958 × 1499 mm, hood only; the same width and depth the model uses), 400-440 lb shipping, with the remote blower, ductwork, work surface and base cabinet still sold separately. What else changed (airflow, monitor) is not stated, so ask. (<https://labconco.com/product/4-protector-xstream-laboratory-hood/791>)

### 2. Specs
Labconco's page (`labconco.com/p/protector-xstream-laboratory-hoods`); the spec PDF was blocked. Ducted: airflow per the sash stop and face velocity (typically 100 fpm); **a blower and duct routing are separate**
(Labconco sells blowers and the Protector hood's Optional Basecabinet). Electrical 115 V, **[to confirm]**.

### 3. Contact
- **Labconco:** sales **(816) 333-8811**, toll-free **(800) 821-5525**, fax (816) 363-0130, 8811 Prospect Ave, Kansas City, MO 64132-2696; form <https://www.labconco.com/contact> ("Request a Quote") (verified: <https://www.labconco.com/contact>, 2026-11-07).
- **Utah representative:** **Jackson Corning**, Sales Representative (Northern California, Nevada, Utah), <https://www.labconco.com/sales/us-and-canada-sales/jackson-corning>; no email or direct phone listed (use the main line) (verified: <https://www.labconco.com/sales/us-and-canada-sales>, 2026-11-07). Distributors: <https://www.labconco.com/distributors>.
- **Academic:** state contract / GSA pricing via distributors (unverified: ask).

### 4. Open questions
Exact **exhaust CFM** and static pressure for a 4 ft with the 18 in sash stop; a **VAV controller** and its BMS (BACnet) interface for a hood that a robot may feed; **can a robot reach through the sash** (a motorised sash?);
service after install: certification (ASHRAE 110 test) and PM; consumables (filters not used), spares, service price.

**Model (2026-11-07):** catalog 110410000 replaces the 4 ft XStream 9840400-9840403. What changed in dimensions, weight, exhaust flow and static pressure, and the airflow monitor and its BMS output?

**Safety batch (2026-12-01):**
- **Acid cabinet under the hood:** Protector acid storage cabinet **9901000**, two doors, manual close, **$2,493** (Core & Main, search snippet), acid waste only; the solvent cabinet beside it is about $2,500 (*ours*). Both are in #371's waste-station design and vent into the hood's exhaust if the fire marshal agrees.
- **A ducted 3 ft XPert Filtered Balance System** for weighing powder by hand in the powder room: from **USD 8,040** at Fisher (search snippet; the recirculating 3 ft System is about USD 10,320, and must not be used for aluminium). Face velocity 60-80 fpm, alarm below 50 fpm (Labconco's figures, as `exhausted-enclosures-combitac-exhaust.md` cites them).
- **An airflow monitor on this hood**, alarmed locally and to the dashboard, and on two more ducted hoods only if the ICP-MS station and the BN coating hood are built (the combined bill cut the doc's three to one now): usually a factory option; the retrofit priced in the docs is a Dwyer 670 at $1,205 (section 40). Hood tests: ASHRAE 110 as installed, then face velocity and smoke yearly ($200-500 a hood a year, one vendor's figure), on this hood and tray M's ductless hood now.

### 5. Intake
Hood use: acids, solvents, IPA; **no HF**, no perchloric; ducted exhaust **[to confirm routing and capacity]**; floor load; ceiling height 2581 mm hood fits; compliance with ANSI/AIHA Z9.5 **[to confirm]**.

### 6. Draft email
> **To:** Jackson Corning, Labconco (via 800-821-5525 or the contact form), and the Utah distributor
> **Subject:** Budgetary quote: Protector XStream 4 ft with base cabinet and blower, BYU Provo
>
> Labconco lists the 4 ft XStream catalog numbers 9840400-9840403 as discontinued, with 110410000 as the replacement: please quote the current model and say what changed in size, weight, utilities (exhaust flow, static pressure, electrical) and remote monitoring.
>
> Please quote a 4 ft Protector XStream with the 18 in sash stop, a base cabinet (acid or flammable), a sash-position sensor and a motorised sash if available, and a blower. Please give the exhaust flow and static pressure,
> the BMS interface, and the ASHRAE 110 certification, PM schedule, spares and a service contract in Utah.
>
> For our safety plan, please also quote a Protector acid storage cabinet 9901000 for under the hood, a ducted 3 ft XPert Filtered Balance System (for weighing aluminium powder, so not the recirculating one), and an airflow monitor with an alarm output on this hood (and on two more ducted hoods later, if we build them). [name, email **[to confirm]**]

### 7. Sources
[Labconco contact page](https://www.labconco.com/contact) and [US & Canada sales](https://www.labconco.com/sales/us-and-canada-sales) (runner, 2026-11-07); [product page](https://www.labconco.com/p/protector-xstream-laboratory-hoods) as cited in `notes/instruments_r7.md`.
- Model check: [Labconco 9840400 page naming 110410000 as its replacement](https://labconco.com/product/4-protector-xstream-laboratory-hood/791) (2026-11-07, search snippet; 404 to the runner); [Marshall Scientific 110410000](https://new.marshallscientific.com/Labconco-110410000-4-Protector-XStream-Laboratory-p/110410000.htm) and [Fisher 10369100 (supplier number 110410000)](https://www.fishersci.com/shop/products/labconco-protector-xstream-high-performance-by-pass-hoods-4-ft-width-115v/10369100) (2026-11-07, search snippet).

---

## 13. Sentry Air Systems ductless hood, 24 in (on a tray)

### 1. What we'd buy
**Sentry Air 24 in ductless hood** with its blower, 1030 × 610 × 715 mm, about 41 kg, on a VLM tray (`notes/instruments_r7.md`): the only ductless hood found under 856.5 mm (Air Science's Purair Basic is 889 mm tall; Erlab's Captair is taller).
Candidate catalogue numbers seen: SAS-224-DCH (24 in, 80 cfm, acrylic), SAS-324-HEMS. **[to confirm the model]** with Sentry.
- **Model check (2026-11-07):** **unconfirmed**. Sentry's ductless-hood page lists a 24 in "Basic Hood" but shows no model numbers; SS-224-DCH appears only in Sentry's brochure PDF and on Cal-Pac's listing (as SAS-224-DCH, 80 cfm), and another Sentry sheet calls a 24 in ductless hood SS-324-DCH. No discontinuation notice was found; ask Sentry for the current 24 in model number. (<https://www.sentryair.com/ductless-fume-hood.htm>)

### 2. Specs
24 D × 26 W × 25 H in outside (610 × 660 × 635 mm); carbon filters (solvent vapours, **not HF**); the air returns to the room, i.e. into the VLM. Mains 115 V.

### 3. Contact
**sales@sentryair.com**, **1.800.799.4609**, Sentry Air Systems, 21221 FM 529 Rd, Cypress, TX 77433 (verified: <https://www.sentryair.com/>, 800-799-4609 and `sales@sentryair.com` shown on the page, also 877-780-7452 and 713-690-2153 international; via the Pi's Chromium, 2026-11-07, since the runner got 406; the Cypress, TX address is from the product sheet, unverified). Dealers: Cal-Pac Lab (calpaclab.com), SPER Direct (not re-fetched, unverified).

### 4. Open questions
Filter **life and the vapour list** (IPA, ethanol, etchants); **air return into the VLM** (is it acceptable, and the flow); a **robot-actuated sash** or access door; blower noise and heat; **PM** (filter swap hours, price), spares, service.

**Safety batch (2026-12-01):** a **filter sensor** that alarms locally and to the dashboard (`chemical-hygiene-plan.md` §9). Whether this hood counts as an indoor dry collector for aluminium is a question for the fire marshal (`exhausted-enclosures-combitac-exhaust.md` §9 Q6), not for Sentry.

### 5. Intake
Chemicals and volumes (IPA, ethanol; no HF); duty cycle; on a tray with 15 mm clearance from instruments; location in the VLM enclosure; 115 V.

### 6. Draft email
> **To:** `sales@sentryair.com`
> **Subject:** Quote: 24 in ductless hood (low profile) for a laboratory tray, BYU
>
> We want a 24 in ductless hood that fits under 856 mm total height (your standard is 635 mm outside). Please quote it with the blower and carbon filter set, state the filter life for IPA and ethanol, whether a motorised sash is possible,
> the PM schedule, filter and spare prices and a service contract, and a filter-saturation sensor with an alarm output we can wire to our dashboard. [name, email **[to confirm]**]

### 7. Sources
[Sentry Air page](https://www.sentryair.com/dfhapp.htm) as cited in `notes/instruments_r7.md`; contact details from a [Cal-Pac listing](https://calpaclab.com/24-ductless-fume-hood-acrylic-80-cfm/sas-224-dch) and a search snippet quoting the product sheet (2026-11-07).
- Model check: [Sentry Air ductless fume hood page](https://www.sentryair.com/ductless-fume-hood.htm) (2026-11-07, runner); [SS-224-DCH brochure](https://www.sentryair.com/brochures/ss-224-dch.pdf), [Cal-Pac SAS-224-DCH](https://calpaclab.com/24-ductless-fume-hood-acrylic-80-cfm/sas-224-dch) and [SS-324-DCH sheet](https://spectraservices.com/mm5/graphics/00000001/SS-324-DCH-web.pdf) (2026-11-07, search snippet).

---

## 14. Tray glovebox: Vigor and others

### 1. What we'd buy
A **custom N2 glovebox, purge-only, with a mini antechamber at the front**, 1390 × 830 × 810 mm, about 140 kg (estimate), on a VLM tray (`notes/instruments_r7.md`); for Mg, Li master alloys and fines under about 63 µm (`notes/lab_r8.md`).
Vigor's standard box is 1200 × 750 × 900 mm, **too tall** for a tray at 856.5 mm: we need a **custom height** (810 mm).
- **Model check (2026-11-07):** **current** (custom builds, so there is no model to supersede). Vigor Tech USA (Houston, founded 2005) and Plas-Labs (Lansing, MI) still trade under those names; no acquisition or rename was found. (<https://us.metoree.com/companies/143896/>, <https://www.bsilab.com/suppliers/plas-labs-inc/>)

### 2. Specs (Vigor)
Lengths 1200, 1500, 1800, 2400 mm; width 750; height 900. Antechambers: large (370 mm ID × 600 mm) and **small (150 mm ID × 300 mm, manual only)**; 220 mm aluminium glove ports; "each glovebox is custom made". N2 purge is not mentioned, so ask.

### 3. Contact
- **Vigor Tech USA:** 5718 Westheimer Rd, Suite 1000, Houston, TX 77057; **no email or phone published**, product enquiry form on <https://www.pharmaceutical-tech.com/products/vigor-tech-usa/standard-gloveboxes> (the distributor's page) (unverified: vigortechusa.com gave no readable contact to the runner or the Pi's Chromium, 2026-11-07; the address is from the first pass).
- **Plas-Labs** (Lansing, MI): US sales **(800) 866-7527**, also (517) 372-7177 and (517) 372-2857 (verified: <https://www.plas-labs.com/contact>, 2026-11-07); it lists "Custom Glove Boxes" as a product line.
- **Others to ask:** MBraun (<https://www.mbraunusa.com/>; unverified: its contact page was not readable, 2026-11-07), Terra Universal (unverified: Cloudflare challenge, 2026-11-07), Inert Technology (PureLab) (unverified: contact page 404).

### 4. Open questions
**Custom height of 810 mm** and the 1390 mm length; **robot loading** through an antechamber door or a glove-free port; **O2/H2O sensor** (purge-only: target ppm); N2 consumption (L/min) against the 1.1 L/min generator; **door actuators**
for the antechamber; a **catalyst/regeneration** option; PM, spares, a leak-test schedule, service.

**Safety batch (2026-12-01), for Inert (PureLab):** may the purifier be regenerated with **5 % H₂ in nitrogen**, or with argon holding **under 3 % H₂**? Either keeps the lab free of flammable gas; 5 % H₂ in argon is a flammable gas (UN1954) and would bring a permit, a hydrogen detector and a ducted regeneration vent. If it must be argon-based: a restrictive flow orifice in the cylinder valve and an auto shut-off valve ($300-800, *ours*, `hydrogen-detection.md`). **Round 19:** can the purifier's regeneration vent also be ducted to the exhaust? The nitrogen mix and a ducted vent together make the roof's hydrogen head over the glovebox optional: one fewer in every layout, 4 / 6 / 8 heads for 3,000 / 6,000 / 10,000 ft² rather than 5 / 7 / 9, and 5 on #318's floor rather than 6 (section 25; `hydrogen-detection.md` §4).

### 5. Intake
Application: handling Mg, Li master alloys and fines in sealed cans; atmosphere N2 with O2 under **[to confirm]** ppm; interior size; weight limit on a tray (about 140 kg); glove ports; robot access; gas supply (the N2 coupling); power 120 V.

### 6. Draft email
> **To:** Vigor Tech USA (website form), MBraun and Plas-Labs; Inert Technology (PureLab) for the purifier question
> **Subject:** Custom purge-only glovebox, 810 mm tall, for a laboratory tray: budgetary quote
>
> We need a glovebox no taller than 810 mm, 1390 mm long, 830 mm deep, with a mini antechamber at the front that a robot (not a person) loads, and N2 purge only. Please quote it with an O2 sensor and a door actuator,
> state the N2 consumption, glove-port options, and the PM and leak-test schedule, spares and service price. If you quote a purifier, may it
> regenerate with 5 % H2 in nitrogen, or with argon holding under 3 % H2, rather than 5 % H2 in argon? And can its regeneration vent be ducted to our exhaust? [name, email **[to confirm]**]

### 7. Sources
[Vigor Tech USA standard gloveboxes](https://www.pharmaceutical-tech.com/products/vigor-tech-usa/standard-gloveboxes) (runner, 2026-11-07); `notes/instruments_r7.md`.
- Model check: [Metoree, Vigor Tech USA](https://us.metoree.com/companies/143896/) and [BSI, Plas-Labs](https://www.bsilab.com/suppliers/plas-labs-inc/) (2026-11-07, search snippet).

---

## 15. Stream cameras: Raspberry Pi 5, HQ Camera, Camera Module 3 Wide (28 units)

### 1. What we'd buy
**28 camera units: 24 on the 12 powered trays and 2 in each Shuttle's bay** (`notes/services.md`).
- **On the trays:** A 2, B 1, C 2, D 3, E 3 and F 2 in Shuttle 1; G 2, H 2, I 2, K 1, L 2 and M 2 in Shuttle 2 (`services.TRAY_CAMS` and `setup_lab.CAMS` on PR #318, [`fb00a1d`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/services.py)).
- **In the bays** (round 14): each bay now has a roof, and two units hang from it, middle back and middle front (`services.BAY_UNITS`; both bays get both, `setup_lab.py`).
- **The six passive stores have none:** J, N and O since round 11, and S, P and Q since round 14. A store changes only at the opening, where the bay's units see it and the D405 on the arm's wrist sees each seat it picks from.
- **Until 2026-12-01 this section counted 15 trays × 2-3 units, 30-45 sets.** Round 11 took the six units off the stores, and round 14 put a second unit in each bay. (`timelapse.cameras()` and `notes/security_cameras.md` still count one unit a bay, 26 in all.)
- **Each unit** (`notes/services.md`, `notes/security_cameras.md`): a **Raspberry Pi 5** with its Active Cooler, a **Raspberry Pi HQ Camera** with the **16 mm C-mount lens** (22.2 × 16.8° view), a **Camera Module 3 Wide** (102 × 67°; 120° diagonal), two ribbons, a microSD card, and the 27 W USB-C supply on the tray's power strip. A PoE HAT is the other way to power it, but Raspberry Pi's PoE+ HAT lists only the Pi 4 and 3B+, so for a Pi 5 it would be Waveshare's (H) or (J). The unit stands on a 2020 post with a printed pan-tilt head (ours). The lab already runs Pi streams (picam-ot2 at 144p; `CLAUDE.md`).
- **Price: $345.80 a unit** at PiShop's prices of 2026-11-20 (`notes/security_cameras.md`, "Bill of materials and cost"): a 4 GB Pi 5 $110.00, the Active Cooler $12.95, the 27 W supply $12.95, a 64 GB high-endurance microSD $29.00 (snippet), the HQ Camera $55.00, the 16 mm lens $62.50, the Camera Module 3 Wide $38.50, two ribbons at $2.45, and the post and printed head $15 (ours). So about **$9,700 for 28, or $10,400 with two spares** (*ours*).
- **Under study, not adopted:** `notes/security_cameras.md` (PR #318, 2026-11-20) recommends IP cameras instead: Hanwha QNE-8011R turrets on the trays' 24 posts and Axis cameras in the bays, with one Pi 5 for each powered tray and each bay (14) only relaying the streams. That comes to about $17,300 for the lab with NDAA-compliant cameras, or $8,600 with Reolink turrets. The model keeps the Pi units until that is decided; if it changes, this section's order becomes 14 Pi 5s and those cameras.
- **Model check (2026-11-07):** **current**. Raspberry Pi's pages sell all three: the Pi 5 "will remain in production until at least January 2036", and the HQ Camera and Camera Module 3 (Wide included) until at least January 2030. No successors are named. (<https://www.raspberrypi.com/products/raspberry-pi-5/>)

### 2. Specs
Raspberry Pi's figures (`notes/services.md`). A Pi 5 takes about 4 W typical (800 mA at 5 V) on its 27 W supply. **Price shock:** Raspberry Pi raised its prices in April 2026 because of memory costs. The 4 GB Pi 5 is $110.00 at PiShop (2026-11-20), and the 16 GB rose to **$385** on 2 Nov 2026 (reported), from $305. The camera study prices the 4 GB for a stream unit; the 8 GB's price is **[to confirm]**.

### 3. Contact
No sales email: buy from **Raspberry Pi Approved Resellers** (<https://www.raspberrypi.com/resellers/>; unverified: raspberrypi.com returned 403 to the runner and a bot page to the Pi, 2026-11-07). US: **PiShop.us**, **Adafruit**, **SparkFun**, **CanaKit**, **Digi-Key**.
**PiShop.us:** contact form at <https://www.pishop.us/contact-us/>, `support@pishop.us`, **844-774-4338** (it is an online-only store) (verified: <https://www.pishop.us/contact-us/>, 2026-11-07). **Adafruit:** <https://www.adafruit.com/contact> loads (verified) but lists a support forum and no sales email or number that we could extract; ask for a quote through its site (unverified).
`compliance@raspberrypi.com` is for compliance questions only (first pass; unverified now). Education: Raspberry Pi has an education programme (unverified).

### 4. Open questions
Stock and lead time for **28-30** Pi 5s and as many HQ Cameras, 16 mm lenses and Camera Module 3 Wides; the price in bulk (Raspberry Pi's "industrial" sales team for 100+); the **HQ Camera**'s availability, and lens options; the **Pi 5's heat** inside the enclosure (about 4 W each, typical; with the UPSs and every backed branch, about 1.3 kW idle in Shuttle 1 and 0.8 kW in Shuttle 2, `notes/ups.md`); a PoE HAT for the Pi 5; and an industrial Pi (Compute Module 5) alternative.

### 5. Intake
Quantity: 28 units (24 on the 12 powered trays, 2 in each of the two bays), plus 2 spares; use: streaming and QA to YouTube and a scheduler over Ethernet; environment up to 40 °C inside a VLM.

### 6. Draft email
> **To:** PiShop.us and Adafruit sales (their quote forms)
> **Subject:** Quote: 30 × Raspberry Pi 5 (4 GB), 30 × HQ Camera, 30 × 16 mm C-mount lens, 30 × Camera Module 3 Wide, 30 × Active Cooler, 30 × 27 W USB-C supply
>
> These are for 28 camera units in a laboratory (24 on instrument trays, 4 in two loading bays) and 2 spares. Please quote them with academic pricing, and tell us the stock, the lead time,
> whether a volume discount applies, and which PoE HAT you sell for the Pi 5. [name, email **[to confirm]**]

### 7. Sources
[Raspberry Pi 5 product page](https://www.raspberrypi.com/products/raspberry-pi-5/) (runner), price news [techenclave](https://techenclave.com/news/items/raspberry-pi-raises-the-16gb-pi-5-price-by-80-to-385) (search snippet), 2026-11-07.
- Model check: [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/), [HQ Camera](https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/) and [Camera Module 3](https://www.raspberrypi.com/products/camera-module-3/) pages (2026-11-07, runner).
- Counts and prices (2026-12-01): PR #318 at [`fb00a1d`](https://github.com/vertical-cloud-lab/byu-vcl/tree/fb00a1d/vertical-lab): `services.py` (`TRAY_CAMS`, `BAY_UNITS`, `add_bay_camera`), `setup_lab.py` (`CAMS`, `PASSIVE`), [`notes/services.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/notes/services.md) (round 11 and round 14) and [`notes/security_cameras.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/fb00a1d/vertical-lab/notes/security_cameras.md), whose prices were read on [PiShop](https://www.pishop.us/product/raspberry-pi-hq-camera/) on 2026-11-20 (not re-read here).

---

## 16. PiKVM V4 Mini

### 1. What we'd buy
**PiKVM V4 Mini** ×1+ (120 × 68 × 24 mm, 0.35 kg; HDMI capture to 1920 × 1200; USB keyboard and mouse emulation; ATX control board in the kit): remote screen and keyboard for the VHX-7000's controller PC (`notes/instruments_r7.md`).
- **Model check (2026-11-07):** **current**. PiKVM's home page lists the V4 Mini ("Compact single-host device") beside the V4 Plus, V3 HAT, Switch and V3; there is no V5 and no end-of-life notice. (<https://pikvm.org/>)

### 2. Specs
PiKVM V4 Mini datasheet (<https://docs.pikvm.org/v4/v4mini_datasheet.pdf>): no USB-C display input (the **V4 Plus** is the model with KVM switching). Ethernet; power by USB-C or PoE **[to confirm]**.

### 3. Contact
No support or sales email is published. PiKVM's own buy page lists its resellers: **HiPi** (shop.hipi.io), **CloudFree** (cloudfree.shop), **Pimoroni** and others, and its support page points to a Discord (<https://discord.gg/bpmXfz5>), Reddit (r/pikvm) and GitHub
(verified: <https://pikvm.org/buy/> and <https://pikvm.org/support/>, 2026-11-07). PiShop.us and Newegg ($589.88) stock it too (reseller listings, unverified as authorised). Contact CloudFree or HiPi for a quote; neither store's contact page was read.

### 4. Open questions
Does the VHX-7000's PC accept a USB HID emulation and a capture of its HDMI at its resolution; **Remote Desktop** as an alternative; stock and a 2-3 unit price.

### 5. Intake
Quantity 1-3; target: Windows PCs of instruments (VHX-7000, EZware PC); network: tray Ethernet.

### 6. Draft email
> **To:** PiShop.us (quote form)
> **Subject:** Quote: PiKVM V4 Mini, 3 units, academic
>
> Please give the price, stock and lead time, and whether the V4 Mini is supported for Windows 7 and Windows 10 targets over HDMI. [name, email **[to confirm]**]

### 7. Sources
[Pimoroni](https://shop.pimoroni.com/products/pikvm-v4-mini), [PiShop.us](https://www.pishop.us/product/pikvm-v4-mini/), [Newegg](https://www.newegg.com/p/3D0-0001-000K4) (search results, 2026-11-07, not fetched).
- Model check: [PiKVM home page](https://pikvm.org/) (2026-11-07, runner).

---

## 17. Primera LX500c + AP380 (packaging station)

### 1. What we'd buy
**Primera LX500c** colour label printer (print width 19-108 mm; 264 × 389 × 180 mm closed, 3.2 kg) **×1** and **AP380** wrap-around label applicator (containers 15-170 mm across; 340 × 508 × 226 mm, 9.07 kg) **×1**, at the packaging station (`notes/instruments_lab.md`).
Primera sells **no print-and-apply bundle**, and labels die-cut on the LX610 are not compatible (the notes).
- **Model check (2026-11-07):** **current**. Primera's LX500 page still sells the LX500 and links the LX500c configuration, with no discontinuation note (CDW and Adorama have dropped their LX500 listings, a reseller matter). The AP380 launched in March 2024 as the faster successor to the AP360/362, and no newer applicator was found. (<https://www.primera.com/lx500-color-label-printer.html>)

### 2. Specs
Interfaces: USB; the AP380 has a foot pedal or a start signal **[to confirm]**; the LX500c has a Windows driver and a Mac driver (no Linux driver **[to confirm]**). Labels and ribbons are consumables.

### 3. Contact
**sales@primera.com**, **+1-763-475-6676**, toll-free **800-797-2772**, fax +1-763-475-6677, Primera Technology, Two Carlson Parkway North, Plymouth, MN 55447; live chat (Mon-Fri 7:00-22:00 CDT, Sat 11:00-20:00). No sales form (verified: <https://www.primera.com/contact-us>, `sales@primera.com`, +1 763 475-6676 and +1 800 797-2772 on the page, 2026-11-07). No Utah distributor found.

### 4. Open questions
A **robot start signal** (a dry contact) for the AP380; a **Linux or API** way to print from the scheduler (SDK, CUPS); **label stock** for glass jars and the AP380's wrap on 30-500 mL jars; ink cost per label; PM, **printheads and ink as consumables with prices**, service.

### 5. Intake
Items: jars 30-500 mL (15-170 mm diameter), about 1,000-2,000 a year **[to confirm]**; label size; environment: indoor; workflow: robot places the jar in a nest.

### 6. Draft email
> **To:** `sales@primera.com`
> **Subject:** LX500c + AP380 for robot-loaded jar labelling: budgetary quote and integration questions
>
> We want one LX500c and one AP380 at a robot cell. Please quote them, and tell us how a controller starts the applicator (a contact closure), whether there is a Linux/API interface for the LX500c, which label stock suits glass jars of 30-500 mL, and the consumable cost per label,
> the PM schedule and spares. Academic price, please. [name, email **[to confirm]**]

### 7. Sources
[Primera contact page](https://www.primera.com/contact-us) (runner, 2026-11-07); product sizes from `notes/instruments_lab.md` (primera.com).
- Model check: [Primera LX500 page](https://www.primera.com/lx500-color-label-printer.html) (2026-11-07, runner); [AP380 launch, Wine Industry Advisor, 29 March 2024](https://wineindustryadvisor.com/2024/03/29/primera-announces-ap380-label-applicator/) and [CDW LX500 listing](https://www.cdw.com/product/primera-lx500-color-label-printer-label-printer-color-ink-jet/4024742) (2026-11-07, search snippet); Primera's AP380 page was not found at <https://www.primera.com/ap380-label-applicator.html> (404).

---

## 18. Zebra ZD621t

### 1. What we'd buy
**Zebra ZD621t**, 4 in thermal transfer, 203 dpi (104 mm print width; 202 × 267 × 192 mm, 2.5 kg) ×1, printing the 4 × 6 in label for the lid (`notes/instruments_lab.md`; Uline S-6802 labels).
- **Model check (2026-11-07):** **current**. Zebra's ZD621 FAQ names the ZD621t as the replacement for the ZD620t, ZD500t, GX420t and GX430t, a Zebra model list in search results shows it under "Current Global Models", and no successor or end-of-life notice was found. Zebra's own pages returned 406 to the runner, so the maker's page was not read. (<https://www.zebra.com/content/dam/zebra_dam/en/faq/zd621-faq-en-us.pdf>)

### 2. Specs
USB, Ethernet and serial; **ZPL** over TCP 9100 (printable from a Python scheduler); Zebra's own site refused the runner earlier (the notes).

### 3. Contact
Zebra's own contact page (<https://www.zebra.com/us/en/about-zebra/contact-zebra.html>) offers a "Contact Sales" pre-sales form and lists no phone or email; its partner page offers "Buying From an Authorized Zebra Reseller" and "Find a Partner" (<https://www.zebra.com/us/en/partners/find-a-partner.html>)
(verified: both, via the Pi, 2026-11-07, since the runner got 406). Buy from a **Zebra Authorized Partner**. Zebra's US sales phone is not published on that page (unverified).

### 4. Open questions
Ribbon type for glass-jar lids; **auto-peel** and a presenter for robot pick-up; ZPL printing from Python; PM (printhead life), consumable and service prices.

### 5. Intake
Label 4 × 6 in; volumes **[to confirm]**; ribbon wax/resin; network Ethernet.

### 6. Draft email
> **To:** a Zebra Authorized Partner (via the locator)
> **Subject:** Quote: ZD621t with peeler and ribbon, university lab
>
> One ZD621t (203 dpi, Ethernet) with a label peeler/presenter, 12 rolls of 4 × 6 in thermal-transfer labels and ribbons, academic price; please give printhead life and the PM schedule and service price. [name, email **[to confirm]**]

### 7. Sources
Zebra pages attempted via the runner (HTTP 406) and the Pi (no content, 2026-11-07); size and print width from `notes/instruments_lab.md`.
- Model check: [Zebra ZD621 FAQ](https://www.zebra.com/content/dam/zebra_dam/en/faq/zd621-faq-en-us.pdf) (2026-11-07, search snippet); [Zebra ZD621 series page](https://www.zebra.com/us/en/products/printers/desktop/zd621-series.html) (406 to the runner).

---

## 19. Uline H-190 impulse sealer

### 1. What we'd buy
**Uline H-190 12 in impulse sealer** ×1 (452 × 84 × 188 mm, 4.2 kg; seals up to 8 mil poly) plus the pick-and-pack foam shipper **S-23611** (324 × 311 × 108 mm), labels **S-6802** (`notes/instruments_lab.md`).
- **Model check (2026-11-07):** **current**. Uline's H-190 page still lists the 12 in tabletop impulse sealer (12 × 1/16 in seal, 8 mil maximum), with the H-191 service kit and the H-190-006 sealing bar as spares. (<https://www.uline.com/Product/Detail/H-190/Poly-Bag-Sealers/Tabletop-Impulse-Sealer-12>)

### 2. Specs
Uline's catalogue; mains 120 V; a foot-pedal or timer; **no robot interface**.

### 3. Contact
Uline sales **1-800-295-5510**, `customer.service@uline.com`; <https://www.uline.com/> (verified: <https://www.uline.com/>, 2026-11-07). Uline's locations page (<https://www.uline.com/Corporate/About_Locations>) lists no Utah or Salt Lake City site; the nearest listed are Ontario, CA (Los Angeles) at 4810 South Hellman Avenue and Dallas, TX (verified, 2026-11-07), so expect shipping from there, not a Utah pickup.

### 4. Open questions
Whether the sealer can run from a **relay** (timer) for a robot; sealing thickness; **spares**: replacement heating element and Teflon tape, with prices; warranty.

### 5. Intake
Bag 8 mil max; volumes **[to confirm]**; BYU purchase account.

### 6. Draft email
Order through the website or call 1-800-295-5510 with the part numbers above (no quote needed); ask for the element and Teflon-tape spares.

### 7. Sources
[Uline poly bags page](https://www.uline.com/Cls_01/Impulse-Sealers) (runner, 2026-11-07; only the phone number was usable); sizes from `notes/instruments_lab.md`.
- Model check: [Uline H-190 page](https://www.uline.com/Product/Detail/H-190/Poly-Bag-Sealers/Tabletop-Impulse-Sealer-12) (2026-11-07, search snippet).

---

## 20. Powder jars, grounded racks, gasketed metal cans

### 1. What we'd buy
**Clear glass wide-mouth jars with PTFE-lined caps, 30-500 mL, hundreds: 581 in the model** (trays N and O, the sample store on tray J and the packaging station; `notes/lab_r8.md`), in **grounded racks** (conductive, ESD, with a bond wire to the tray)
and **gasketed metal cans** for fines under about 63 µm, Mg and the Al-Li master alloy (`notes/lab_r8.md`: "sealed gasketed metal cans, or glovebox only").
The model's jar sizes are "typical wide-mouth straight-sided jars, not a supplier's drawing (estimates)".
- **Model check (2026-11-07):** **unconfirmed**: no supplier part numbers are chosen yet, so there is no model to check. Glass wide-mouth jars with PTFE-lined caps and gasketed steel cans are stock lines at the suppliers listed under Contact below.
- **Safety batch (2026-12-01):**
  - **Every aluminium lot in a conductive, covered container** while stored or moved, coarse lots included (NFPA 484 (2015) 12.4.1.4, as `powder-grounding-bonding.md` §4 reads it; stricter than `notes/lab_r8.md`, which kept glass for coarse lots): stainless or aluminium with gasketed lids. The one stainless container priced, GW Kent ST-1513, shows $206.99 on its own page but is out of stock (2026-12-01); a 304 funnel is McMaster 4359T5, $69.86 (section 32). Glass stays for non-aluminium lots, and only where the dust hazard analysis accepts it.
  - **Plastisol-coated glass** for the jars that stay glass: 753 when bought (264 × 500 mL, 489 × 125 mL; 1,506 with more racks), about $6-8 a jar (Flinn AP4378, amber; DWK W217964, $95 for 12; clear DWK W217928), about $4,500-6,000 for all 753 (`sharps-broken-glass.md`). Whether the coating charges differently from bare glass is for the dust hazard analysis.
  - **Racks, seats and turntables metal or dissipative, and bonded:** a metal can on a plastic rack is still an isolated conductor.
  - **Unlined 1 gal steel cans** (Uline S-7342, $156 for 34) for broken glass with powder, one per alloy family (section 39).

### 2. Specs to fix
Material: borosilicate or soda-lime glass; **PTFE-lined phenolic or PP caps**; mouth 38-70 mm; label 20-60 mm; **cans:** steel or tinplate, **gasket** (silicone or Viton), a **UN-rated** can if shipped; static-dissipative racks (surface resistance 10⁶-10⁹ Ω).

### 3. Contact (candidate suppliers, none fetched)
- **Uline**, **1-800-295-5510**, glass jars and steel cans (<https://www.uline.com/>).
- **Qorpak** (clear glass jars with PTFE-lined caps; part of Berlin Packaging): `Qorpak@BerlinPackaging.com`, **800-922-7558** (verified: <https://www.qorpak.com/contact>, 2026-11-07). **Berlin Packaging**: **800-363-9822**, contact form (verified: <https://www.berlinpackaging.com/contact>, 2026-11-07).
  **Fisher Scientific**: customer service **1-800-766-7000** (partial: in Fisher's own page text, <https://www.fishersci.com/us/en/contact-us.html>, 2026-11-07); VWR not checked (unverified).
- Racks: a **custom ESD rack** (laser-cut or 3D-printed in conductive material) by us; an ESD supplier is not yet named (open gap).

### 4. Open questions
Lot-controlled **glass with certificates**; cap liners that do not shed PTFE; **jars for ICP** (acid-washed); static buildup in glass versus HDPE (combustible metal dust): **grounding practice for NFPA 484**; can-style gaskets; pricing at 500-1,000 quantity; **breakage** by a robot gripper (use of 85 mm 2F-85 pads).

**Safety batch (2026-12-01):** stainless or aluminium containers with gasketed lids, in stock, sized for 30-500 mL of powder, and their price at 300-600; plastisol-coated clear jars at 125 and 500 mL and their price at 750; static-dissipative or metal racks.

### 5. Intake
Quantity: 581 jars at the start, then growth **[to confirm]**; size mix **[to confirm]**; contents: Al, Cu alloys, Mg and Li master alloys; labels by our Primera printer.

### 6. Draft email
> **To:** Uline (1-800-295-5510), Qorpak (`Qorpak@BerlinPackaging.com`, 800-922-7558) and Berlin Packaging
> **Subject:** Quote: 600 glass jars, PTFE-lined caps (30, 60, 125, 250, 500 mL), 100 steel gasketed cans
>
> We store metal powders in sealed glass jars (clear, wide-mouth, PTFE-lined caps) and in gasketed metal cans for fines. Please quote 600 jars in these sizes and 100 cans with silicone or Viton gaskets, and tell us whether you have static-dissipative options, lot certificates and the lead time. Our safety plan also needs stainless or aluminium containers with gasketed lids for 30-500 mL of aluminium powder (price at 300-600), plastisol-coated clear jars at 125 and 500 mL (price at 750), and static-dissipative or metal racks. [name, email **[to confirm]**]

### 7. Sources
`notes/lab_r8.md` (jars, 2026-11-05 and 2026-11-07); Uline phone number from the runner fetch, 2026-11-07.

---

## 21. BYU Spectroscopic Facility: Agilent 8900 ICP-MS/MS (a service, not a purchase)

### 1. What we'd use
The **Agilent 8900 ICP-MS Triple Quadrupole** at the BYU Spectroscopic Facility, as an **internal service** (the facility does its own sample digestion, so nothing in the lab uses HF; `notes/lab_r8.md`).
About 112 15 mL ICP-MS tubes in the model, plus the CubXL's 0.5 mL tubes (`notes/instruments_r7.md`).
- **Model check (2026-11-07):** **current** (as a BYU service). Agilent launched the 9500 Triple Quadrupole ICP-MS on 22 May 2026, for single-quadrupole labs moving to triple quad. The release does not mention the 8900; Agilent's 9500 material in search results calls it an additional instrument, not an 8900 replacement, and keeps the 8900 for harder work (low-level S, P, Si). The 8900 is the facility's existing instrument, so nothing changes for the service request. (<https://www.investor.agilent.com/news-and-events/news/news-details/2026/Agilent-Unveils-the-9500-ICP-MS-Redefining-Trace-Element-Analysis/default.aspx>)

### 2. Published
**$35/hour for internal BYU users and $70/hour for external users** (the facility's atomic-analysis page, 2026-11-07).

### 3. Contact
**Faculty advisor: Jason J. Sorensen**, `jason.sorensen@byu.edu`, C203 BNSN, **(801) 422-7083** (verified: the facility's own contact page, <https://labs.chem.byu.edu/byu-spectroscopic-facility/contact>, via the Pi, 2026-11-07). Facility page: <https://labs.chem.byu.edu/byu-spectroscopic-facility/atomic-analysis>.

### 4. Open questions
Sample **turnaround**; **acceptable matrices** and digestion for Al, Cu, Ni alloys (no HF: Si, Al-Li master alloy, Ti?); **batch size** (hundreds of tubes), **the hourly rate per sample**; whether the facility can **accept robot-delivered racks** or needs people; data format and an
**API/LIMS**; the **Training** pathway; the publication policy.

### 5. Intake
Elements and ranges (Al, Si, Cu, Ni, Fe, Mg, Li, Ce) **[to confirm]**; volume (hundreds a year); digest method; the lab's own sample prep (1.5 in mounts to a rinse; 150 µL rinses).

### 6. Draft email
> **To:** `jason.sorensen@byu.edu`
> **Subject:** ICP-MS service for the BYU Vertical Cloud Lab: sample preparation, turnaround and batch rates
>
> Hello Dr. Sorensen, the Vertical Cloud Lab (Mechanical Engineering) would like to send alloy digests (Al, Cu, Ni, Mg, Li) to the Agilent 8900 as an internal user ($35/h). Could you tell us which digestion you run (we avoid HF), the number of samples per hour,
> the turnaround, the minimum batch, the data format and who loads samples? [name, email **[to confirm]**]

### 7. Sources
[Atomic analysis page](https://labs.chem.byu.edu/byu-spectroscopic-facility/atomic-analysis) and [contact page](https://labs.chem.byu.edu/byu-spectroscopic-facility/contact), both via Pi (the runner got 403), 2026-11-07.
- Model check: [Agilent 9500 ICP-MS release, 22 May 2026](https://www.investor.agilent.com/news-and-events/news/news-details/2026/Agilent-Unveils-the-9500-ICP-MS-Redefining-Trace-Element-Analysis/default.aspx) (2026-11-07, runner); [Agilent 9500 page](https://agilent.com/en/product/atomic-spectroscopy/inductively-coupled-plasma-mass-spectrometry-icp-ms/icp-ms-instruments/9500-triple-quadrupole-icp-ms) and [9500 brochure](https://www.agilent.com/cs/library/brochures/br-interactive-9500-icp-ms-5994-9105en-agilent.pdf) (2026-11-07, search snippet); [Agilent 8900 page](https://www.agilent.com/en/product/icp-ms/icp-ms-systems/8900-triple-quadrupole-icp-ms) (403 to the runner).

---

## 22. Guardian Equipment: showers, eyewashes, mixing valves, drench hoses, flow alarms

### 1. What we'd buy
- **Three plumbed G1902 combination shower and eyewash units** (stainless bowl, with their signs): the fume hood's and the east end's at the ICP-MS spot (both in PR #318's bill; the combined bill builds the east end's whether or not the ICP-MS station is), and a new one at the west end against rack W, so no work point crosses the MiR aisle to reach water. List $967.75 each at Webstaurant (Global Industrial $1,025.81): **$2,903**.
- **Three G6040 thermostatic mixing valves** in cabinets, one per G1902 (list $1,073.04 each, **$3,219**). The G3800LF that `notes/safety.md` first drew is discontinued; the G6040 is its successor.
- **Three AP275-705 flow alarms** (1-1/4 in flow switch, strobe, 100 dB horn, contacts) so a person under a shower at night is noticed (list $1,941 each, **$5,822**).
- **Two G5022 two-head deck drench hoses**, one on each hand-wash sink ($450 each published at Global Industrial, **$900**), on **two G6020 mixing valves** (list $583 each, **$1,166**).
- **One G5025 wall drench hose with squeeze valve** as the burn-cooling hand spray on the fume hood's shower column (list **$246.97**), on its own cold feed with a vacuum breaker; the plumber's tee is $500-1,500 (*ours*). Not an ANSI Z358.1 device.
- **Options:** a G1805 deck-mounted eyewash on sink S2 ($325-456, snippet; 6,000 and 10,000 ft² only; not added in the combined bill, decision 8, since the drench hoses stay); a G1760 pedestal eye/face wash ($502) instead of the west G1902; a self-contained G1540 ($324) or Honeywell Pure Flow 1000 ($675) only if a drain or supply can't reach the west end.
- **Role:** ANSI/ISEA Z358.1-2014 (R2020): reached within 10 s, immediately adjacent to the strong caustic (Weck's) at the hood and the acids at the ICP-MS hood (`notes/point_of_use.md` §1.2-§1.3).
- **Model check (2026-12-01):** **current** on Guardian's own pages: the G1902, AP275-705, G5022, G5025, G1805, G1760 and G1540, and the G6040 and G6020 lines (the G3800LF is gone from them). The G6040 in a cabinet has model numbers of its own, **G6041-G6044**: quote one of those. The Pure Flow 1000 is current as **PIP's Fendall Pure Flow 1000**. The G1902's spec sheet (rev. 0615) says it is tested to ANSI Z358.1-2014; Guardian says its faucet-mounted G1100 does not meet Z358.1 as an eyewash, which is why the G1805 or G5022 is used on sinks.

### 2. Specs
G1902: 20 gpm shower and 0.4 gpm eyewash at once, 1-1/4 in NPT top inlet at 30 psi, showerhead underside 84 in up, eyewash heads 37.5 in, pull rod 65.5 in, 9 in floor flange (spec sheet rev. 0615). Each needs **tempered water at 60-100 °F**: one shower's 15 minutes is 300 gal at 85 °F, about 117 gal of it 140 °F water, from a dedicated heater (section 35), and a floor drain under each (*ours*: 1,100 L near metal powder).

### 3. Contact
- **Guardian Equipment** (Chicago): customer service **312-447-8100**, `customerservice@gesafety.com` (parts, service, pricing), purchase orders `orders@gesafety.com` (fax 312-447-8101); form <https://www.gesafety.com/contact/contact.shtml> (verified: <https://www.gesafety.com/contact/customer-service.shtml>, 2026-12-01).
- **No Utah distributor is published.** Guardian sells factory-direct by region: Utah is in its Northwest plumbing region and its West safety region, each with one factory sales manager (<https://www.gesafety.com/contact/regional_plumbing.shtml>, <https://www.gesafety.com/contact/regional_safety.shtml>; verified, 2026-12-01, names not copied). Ask customer service for the Utah stocking distributor, or the regional manager for a quote on several units.
- **The Pure Flow 1000 fallback is now PIP's,** sold as the Fendall Pure Flow 1000: Honeywell's US PPE pages redirect to PIP. Sales form <https://campaign.pipglobal.com/fendall-pure-flow-1000> (partial: PIP's US site answered 403, so its phones, +1 855 284 6800 and (518) 861-0133, come from search snippets, 2026-12-01).
- Resellers in the docs: WebstaurantStore (list prices; its own price shows only in the cart, about 10 % lower) and Global Industrial.

### 4. Open questions
The G6040's flow at three units; the AP275-705's contacts into the on-call alarms; whether the G5022 counts as an eyewash on a hand sink (Guardian rates two-head units "as both an eyewash and a drench hose"); yearly inspection and mixing-valve service as Guardian says; the lead time, and a distributor in Utah.

### 5. Intake
3 units on 1-1/4 in tempered water, plumbed down from the roof steel, never over powder; weekly activation (about 5 min a unit); one person on the day shift, lights-out at night.

### 6. Draft email
> **To:** Guardian Equipment customer service (`customerservice@gesafety.com`, 312-447-8100), for the West-region sales manager or a Utah stocking distributor
> **Subject:** Quote: 3 × G1902 with G6040 valves and AP275-705 flow alarms, 2 × G5022 with G6020 valves, 1 × G5025, BYU
>
> Hello, please quote three G1902 combination units with G6040 mixing valves in cabinets and AP275-705 flow alarms, two G5022 deck drench hoses with G6020 valves, and one G5025 drench hose, academic price, delivered to Provo, UT. Please give the lead time, the inspection and valve-service schedule, spares with prices, a service-contract price and the response time to Provo, and a Utah distributor. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the safety docs)
- `notes/point_of_use.md` §1.3-§1.5 and §5 (its bill links each item); [G1902 at Webstaurant](https://www.webstaurantstore.com/guardian-equipment-g1902-safety-station-with-eyewash-and-stainless-steel-bowl/436G1902.html); [G5022 at Global Industrial](https://www.globalindustrial.com/p/eye-wash-drench-hose-unit-deck-mounted-g5022); [G1902 spec sheet](https://www.cooneybrothers.com/userfiles/ad/documents/Guardian_G1902_Specification_Sheet.pdf) (via `notes/safety.md`).
- `safety/fire-blanket-burn-kit.md` §7: [G5025](https://www.webstaurantstore.com/guardian-equipment-g5025-wall-mounted-drench-unit-with-squeeze-valve-and-8-pvc-hose/436G5025.html). `safety/hand-wash-sinks.md` §8: [G1805](https://www.webstaurantstore.com/guardian-equipment-g1805-autoflow-right-hand-deck-mounted-eyewash-station-with-90-degree-swivel/436G1805.html) (snippet).

---

## 23. Amerex: Class D and ABC extinguishers, brackets, agent, and their service

### 1. What we'd buy
- **Nine B570** 30 lb Class D (Super D, P/N 16882) with wall hooks: seven on posts at the powder stations, one on each MiR250. **$958.01** each (Grainger 8C249, the lab's own unit, DAL #126). In PR #318's bill.
- **Two 811 vehicle brackets** for the MiR units ($79.95, Fire Supply Depot), each with an adapter plate (about $60, *ours*).
- **Two 680R** 150 lb wheeled Class D units (P/N 10897) at the atomizer and the EOS: **$11,541** each (Tiger Medical's sale price; list $16,589.79; All Security Equipment $10,932; up to $22,573). EHS to confirm they are wanted.
- **Two 50 lb Super D pails** (Brooks 50DPAIL, about **$519**, absupply.net) and metal scoops (Safety Emporium 09461, price not found).
- **Three B456** 10 lb ABC units with 801 brackets on the racking (**$92.99**, Webstaurant; in PR #318's bill), and **a fourth** within 20 ft of the MiR chargers (IFC §309.5): the combined bill puts it on the fume hood's back, 2.6-4.3 m from the three chargers, since `electrical-safety.md` §5's spot (x −2300, y −12150) was a dead end behind the machining cell.
- Posts, signs, flag signs and tape are *ours* (about $150, $20, $35 and $30 each). In all about **$34,500** for the Class D set and **$444** for the ABC units (`notes/safety.md`).
- **Service:** monthly checks; an annual service by a contractor (BYU Risk Management doesn't service Class D; the College's industrial hygienist suggested **Associated Fire Protection, Salt Lake City**); 6-year maintenance and 12-year hydrostatic test; recharge after any use.
- **Model check (2026-12-01):** **current** on Amerex's own pages and catalogues: the B570 (P/N 16882), the 680R (P/N 10897), the 811 bracket, the B456 (P/N 14967) and Super D in 50 lb pails (Amerex Charge 545; Brooks 50DPAIL is Brooks' number for it). `notes/safety.md` corrected an earlier B402 (a 5 lb unit) to the B456.

### 2. Specs
B570: 35 × 13 × 8 in (the 35 in includes the hose coil), 53 lb shipping, 195 psig, 3-6 ft range, 24 s. 680R: 52 × 28 × 45 in, 444 lb shipping, argon-driven at 125 psi, 25 ft hose. B456: 4-A:80-B:C, 20 × 7.75 × 5 in. Heights to NFPA 10 6.1.3.8.

### 3. Contact
- **Amerex** (Trussville, AL): **205-655-3271**; form <https://amerex-fire.com/about/contact-us> (Customer Service, Industrial Systems Sales); no email published (verified, 2026-12-01). Amerex sells through distributors; its locator (<https://amerex-fire.com/distributors/find-a-distributor>) shows results only after a name-and-email form, which was not filled in.
- **Associated Fire Protection, Inc.:** its Utah office is at **404 W 6110 S, Murray, UT 84107**, about 40 mi from Provo (the docs say Salt Lake City): **801-973-4306** (Mon-Fri 8:00-4:30), `info@associatedfire.com`; service requests <https://www.associatedfire.com/schedule-appointment/> (verified: <https://www.associatedfire.com/contact-salt-lake-city-ut/>, 2026-12-01). Its own page says it distributes Amerex, Ansul, Badger, Buckeye and Kidde (<https://www.associatedfire.com/fire-protection-services/fire-equipment/>), so it can quote the units as well as service them. Whether it services Class D and wheeled units, and its price a unit, are to ask.
- The 50 lb pail is listed by its reseller as Brooks 50DPAIL: confirm with Amerex or Associated that it is Amerex Super D. Other resellers in the docs: Grainger, Fire Supply Depot, Tiger Medical, All Security Equipment, absupply.net, Webstaurant.

### 4. Open questions
Is Super D (or Ansul's Met-L-X or Lith-X) **listed for aluminium powder**? May a B570 ride vertical in an 811 on a MiR250 that accelerates at 0.3 m/s² and turns on the spot? The 680R's real cylinder sizes. Who services wheeled and Class D units in Utah, and at what price a unit a year.

### 5. Intake
9 Class D + 2 wheeled + 4 ABC; two units ride mobile robots; aluminium and copper alloy powders; no water, no CO₂ on the powder.

### 6. Draft email
> **To:** Associated Fire Protection, Murray, UT (`info@associatedfire.com`, 801-973-4306), an Amerex distributor; copy Amerex customer service (205-655-3271, web form)
> **Subject:** Class D for aluminium powder: 9 × B570, 2 × 680R, 2 × 811, 4 × B456, and annual service, BYU
>
> Hello, please quote nine B570s, two 680Rs, two 811 brackets, two 50 lb Super D pails and four B456s, academic price, and an annual service price in Utah. Is Super D listed for aluminium powder, and may a B570 ride vertical in an 811 on a mobile robot? [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 or earlier in the docs)
`notes/safety.md` (bills and sources: [Amerex Class D datasheet](https://amerex-fire.com/upl/downloads/library/class-d-extinguishers.pdf), [wheeled catalogue](https://amerex-fire.com/upl/downloads/library/wheeled-extinguisher-catalog-english.pdf), [811](https://www.firesupplydepot.com/amerex-811-vehicle-extinguisher-bracket.html), [680R](https://tigermedical.com/products/150-lbs-wheeled-sodium-chloride-dry-powder-fire-extinguisher-amr680r), [Brooks 50DPAIL](https://absupply.net/brooks-50dpail-univ-dc-class-d-dry-powder-sodium-chloride-50-lbs.aspx), [B456](https://www.webstaurantstore.com/amerex-fe-b456-10-lb-dry-chemical-abc-fire-extinguisher-with-wall-bracket-14967-ul-rating-4a-80b-c/62B14967.html)); `notes/point_of_use.md` §2.1; `safety/electrical-safety.md` §5.

---

## 24. PureAire Monitoring Systems: oxygen monitors, and an MPS hydrogen head

### 1. What we'd buy
- **Eight 99028 O₂ deficiency monitors with remote sensors** (zirconium oxide, 0-25 % O₂, alarms at 19.5 % and 18.0 %), each with a **42002 horn/strobe**, a post and a CAUTION sign: the gas manifold, glovebox, rePowder, MIDI, DED, EOS, the ICP-MS dewar, and the N₂ generator. **$2,375** each ($2,375-2,755; **$2,255** on PureAire's page on 2026-12-01) and **$220** a strobe ($220-315). In PR #318's bill; about $26,100 with the showers and ABC units (`notes/safety.md`). In the 6,000 and 10,000 ft² layouts the manifold's unit moves to the plant room with the gas bank (0 new).
- **One more, inside Shuttle 2** at its service door, since tray M carries the XRF's helium (the combined bill, decision 12): about **$2,500** with its horn and strobe (`gas-cylinders.md` §5).
- **Option: MPS hydrogen heads (98001)** for the roof deck, **$2,765** each, if MPS is chosen over catalytic beads (section 25): 5 / 7 / 9 heads for 3,000 / 6,000 / 10,000 ft², $2,500-4,500 each installed (*ours*).
- **Model check (2026-12-01):** **current** on PureAire's own pages: the 99028 ($2,375 list), the 42002 horn and strobe, and the 98001 MPS hydrogen head ($2,765, in stock).

### 2. Specs
99028: zirconium-oxide sensor, over 10 years' life, 10-30 ft cable, two relays and a fault relay, 90 dB horn, 4-20 mA, 24 VDC. The sensor goes 12 in up for argon (PureAire's lowest), at 5 ft for nitrogen.

### 3. Contact
- **PureAire Monitoring Systems** (Lake Zurich, IL): **1-888-788-8050** and 1-847-726-6000, `info@pureaire.net`, form <https://www.pureairemonitoring.com/request-information/> (verified, 2026-12-01).
- It sells direct by territory: Utah is in its in-house Rockies territory, with no Utah distributor listed (<https://www.pureairemonitoring.com/map-page/>, "as of August 26, 2026"; verified 2026-12-01, the rep's name not copied).

### 4. Open questions
The sensor head's size, and a mounting height for argon (`notes/safety.md`); a central panel and alarms at the entrances instead of standalone units; a strobe colour apart from the hydrogen alarms' amber; the MPS head's "zero calibration" and "15+ years" claims, its listing (UL 2075 or FM 6320) and a bump test at 36 ft; calibration intervals.

### 5. Intake
Argon (5N) and nitrogen in a lab with a 36 ft roof; 8-9 monitors, one inside a Shuttle; the alarms reach an on-call person.

### 6. Draft email
> **To:** PureAire (`info@pureaire.net`, 1-888-788-8050), for the Rockies territory
> **Subject:** Quote: 9 × 99028 O₂ monitors with 42002 strobes, and 98001 MPS hydrogen heads, BYU
>
> Hello, please quote nine 99028 monitors with 42002 horn/strobes, and six 98001 MPS LEL heads for hydrogen at a 36 ft roof deck (five, seven or nine by the building's size, so the price per head too), academic price. Please give the sensor head's size, the mounting height you advise for argon, the 98001's listing, the PM schedule (calibration and bump tests), spare sensors with prices, a service-contract price and the response time to Provo. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 or earlier in the docs)
[99028 product page](https://www.pureairemonitoring.com/product/oxygen-deficiency-monitor-with-remote-sensor/) and [manual](https://www.pureairemonitoring.com/wp-content/uploads/2024/04/99028-Air-Check-O2-Remote-25-Manual.pdf) (via `notes/safety.md`); [O₂ monitors](https://www.pureairemonitoring.com/product-category/oxygen-monitors-o2/) (`gas-cylinders.md` §7); [98001 MPS](https://www.pureairemonitoring.com/mps-lel-flammable-gas-monitor/) (`hydrogen-detection.md`).

---

## 25. Hydrogen and leak detection: CTI, ACI, Honeywell, Macurco, RLE, ASCO, calibration gas

### 1. What we'd buy
All **recommended**, none found to be required (the fire marshal may require it through the dust hazard analysis). Wet aluminium powder can make hydrogen; it collects at the roof deck and in the Shuttles' tops.
- **Roof-deck %LEL heads**, catalytic bead or MPS, calibrated on hydrogen: **5 / 7 / 9** heads (3,000 / 6,000 / 10,000 ft², each with the glovebox's; the combined bill draws **6** on #318's floor: the four source clusters, the EOS, and the glovebox with the gas bank, each with a remote-calibration tube at about $200), one in the joist bay over each source cluster, within 12 in of the deck. CTI **GG-LEL2-H2** (CTI lists the GG-LEL2 line at $1,275-2,051, snippet) or ACI **Q5-H2-100L-0-X** (about $1,050-1,100, snippet), or PureAire's MPS 98001 (section 24). About $2,500-4,500 each installed (*ours*). If Inert confirms a nitrogen-balance forming gas and a regeneration vent ducted to the exhaust (section 14), the glovebox's head becomes optional and every count drops by one: 4 / 6 / 8, and 5 on #318's floor (`hydrogen-detection.md` §4, round 19).
- **Shuttle-top ppm heads, 2:** CTI **GG-H2-EC-1000** (0-1,000 ppm, $1,249, snippet; a new cell $444) or ACI **Q5-H2-1000P-O-X** with Modbus ($1,700, snippet). About $1,800-2,500 each installed.
- **For the 13-unit array only:** a Honeywell **VESDA Sensepoint XCL** with the XCL-LB-H2 cartridge on short sample pipes (quote only; about $10,000-20,000 if it shares the smoke detection's pipes, *ours*). It replaced the discontinued VESDA ECO.
- **One controller:** Macurco **DVP-120M** (12 analog and 87 Modbus inputs, 3 relays, **$1,913**) or Honeywell **Touchpoint Plus** with battery backup ($4,404, snippet); $4,000-8,000 installed with relay modules and programming.
- **4 amber horn/strobes**, 2 on the floor at racks W and E and 2 outside the exits (the combined bill; the doc said 4-6), Macurco **HS-A** ($203, snippet), signs about $20; an **entrance monitor**, CTI **EM2-24** ($993, snippet).
- **Leak sensors:** RLE **LD310** controllers ($267-312, snippet) and **SC-50** cable ($531 for 50 ft, snippet): a cable and a spot per Shuttle, a spot under each chiller (about 6 on #318's floor); $800-1,200 per Shuttle installed.
- **Four normally closed valves** on the Shuttles' chilled water, ASCO **Redhat 8210G004LF**, 1 in, 24 VDC ($314, snippet; $600-900 each installed).
- **Calibration gas:** Portagas 2 % H₂ in air (50 % of the LEL), 100 L, **$158**, with a 0.5 L/min regulator, **$136**; Sensidyne 500 ppm H₂, 103 L, **$271**; 1-2 cylinders a year.
- **At the forming-gas cylinder, only if it is argon-based:** a Macurco **HD-11** ($348.54, `gas-cylinders.md` §7).
- **Totals (*ours*):** about $30,000-60,000 for #318's floor in a 3,000-6,000 ft² building before the exhaust fans; $100,000-150,000 with the 13-unit array; upkeep $3,000-6,000 a year.
- **Model check (2026-12-01):** **current:** CTI's GG-LEL2-H2 ($1,275), GG-H2-EC-1000 ($1,249) and EM2-24 ($758) on CTI's own pages; ACI's two heads at a distributor, whose part numbers have a letter O (**Q5-H2-100L-O-X**, Q5-H2-1000P-O-X); Macurco's DVP-120M and HS-A; Honeywell's Touchpoint Plus (the code TPPLBAWA4NNBNNN includes **no relay module**: add one); Parameter's LD310 and SC-50 ($490.08); the ASCO 8210G004 line (the lead-free 24 VDC part only at resellers); both calibration gases. **Discontinued:** the **VESDA Sensepoint XCL and its H₂ cartridge**, on Honeywell's own pages, with no successor named, so the aspirating option for the 13-unit array needs another product. **Superseded:** Macurco's **HD-11, by the GD-6** (or the hydrogen-specific HD-6), so the HD-11's price is for a discontinued unit.

### 2. Specs
Setpoints: early 400 ppm for 5 minutes (Shuttle ppm heads), warning 10 % LEL (4,000 ppm), alarm 25 % LEL (10,000 ppm; IFC §916.8), fault. Alarms latch. Interlocks by relay, locally: water shut, docking stopped, exhaust to full, power to the alarming Shuttle cut from outside it (`hydrogen-detection.md` §6).

### 3. Contact
- **CTI (Calibration Technologies)**, Columbia, MO: **866-394-5861**, `sales@ctigas.com`, quote form <https://ctigas.com/quote-request/> (verified: <https://ctigas.com/contact-cti/>, 2026-12-01). No Utah rep is published: factory-direct.
- **ACI (Automation Components Inc.)**, Middleton, WI: **1-888-967-5224**, form <https://www.workaci.com/contact-us>, no email published. Its locator lists **Utah distributors:** Building Controls & Solutions and Relevant Solutions, 3186 S. Washington St., Salt Lake City, **801-214-3300** (Relevant Solutions also in St George, (435) 319-8620), and RSP Supply, North Salt Lake, (801) 532-2706 (verified: <https://www.workaci.com/resources/distributor-locator?location=101>, 2026-12-01).
- **Macurco** (now a DwyerOmega brand), Sioux Falls, SD: **1-877-367-7891**, `Macurco_info@dwyeromega.com`, form <https://macurco.com/contact/> (verified, 2026-12-01). It publishes no Utah rep: the form or the phone connects you to the local distributor.
- **Honeywell, VESDA** (Xtralis Americas): **(800) 229-4434**, `customerservice@xtralis.com`, sales form <https://xtralis.com/page/1176/request-information> (verified, 2026-12-01). VESDA is sold through certified dealers, whose list isn't published: ask for the Utah one.
- **Honeywell gas detection** (the Touchpoint Plus): sales form <https://automation.honeywell.com/us/en/contact-us/detection-measurement-control/gas-detection> (verified, 2026-12-01); +1 800 538 0363 and `detectgas@honeywell.com` come from a Honeywell brochure dated 12/2020, so confirm them. Its partner locator is a JavaScript map that showed no Utah result.
- **RLE Technologies**, now **Parameter** after merging with Cellwatch, Fort Collins, CO: **(800) 518-1519**, `sales@parameter-tech.com`, form <https://parameter-tech.com/contact/> (verified, 2026-12-01). No Utah partner is published.
- **ASCO** (Emerson Discrete Automation): sales form <https://cloud.emersondiscreteautomation.com/contact-sales>, support form <https://discreteautomation.emerson.com/services-support/contact-support>, Emerson's general line +1 888 889 9170 (partial: 1-800-972-2726 appears only in search snippets of older brochures, and the distributor locator needs an interactive search, 2026-12-01). The docs price the valve at Zoro.
- **Calibration gas:** Portagas is now sold through **Linde Direct**: **1-800-225-8247**, `lindedirect@linde.com`, quote form <https://www.lindedirect.com/request-a-quote>; Linde's **Provo** store is at 1211 S Industrial Parkway, **(801) 374-2556** (verified, 2026-12-01; whether it stocks Portagas wasn't checked). **Sensidyne**, St. Petersburg, FL: **800-451-9444**, `info@sensidyne.com`; its Utah partner for fixed gas detection is **FLW** (888-267-6280) (verified: <https://sensidyne.com/about-us/distributors/>, 2026-12-01).
- Other sellers in the docs: Keep Supply, Kele, Building Controls Group, Zoro, absupply.net, Gas Detectors USA.

### 4. Open questions
Listing (UL 2075 or FM 6310/6320) and Class I, Division 2, Group B where needed; hydrogen calibration intervals and remote calibration through a tube at 36 ft; the electrochemical cell's humidity rating for dry Utah winters; Modbus or BACnet to the dashboard; standby power or a trouble signal (IFC §916.5); a supervisory signal through the fire alarm, if the fire marshal approves (§916.10).

### 5. Intake
A 36 ft high bay, two 9.15 m Shuttles (13 of 10.5 m in PR #344's array) holding powder and chilled water, 5, 7 or 9 roof heads by building size (3,000, 6,000 or 10,000 ft²; 6 on #318's floor), 2 Shuttle heads, one controller, horns at each zone and entrance.

### 6. Draft email
> **To:** ACI's Utah distributor (Building Controls & Solutions or Relevant Solutions, Salt Lake City, 801-214-3300); CTI (`sales@ctigas.com`) and Macurco (`Macurco_info@dwyeromega.com`) for their heads
> **Subject:** Budgetary quote: hydrogen detection at a 36 ft roof and inside two storage lifts, with leak interlocks, BYU
>
> Hello, please quote 6 roof-deck %LEL hydrogen heads (5, 7 or 9 by the building's size, so the price per head too), 2 ppm heads, a controller with relays and Modbus, 4 amber horn/strobes, an entrance monitor, leak sensing for two units and calibration gas, installed if you install. Please give listings, the PM schedule (calibration intervals, and remote calibration at 36 ft), spare sensors with prices, a service-contract price and the response time to Provo. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/hydrogen-detection.md` "What to buy and do" links each item: [CTI GG-LEL2-H2](https://www.keepsupply.com/cti-gg-lel2-h2-gas-sensor-hydrogen-0-100-lel-4-20-ma-output-explosion-proof-housing), [ACI Q5-H2-100L-0-X](https://www.kele.com/product/gas-and-specialty-sensors/toxic-combustible/aci/q5h2100l0x), [CTI GG-H2-EC-1000](https://www.keepsupply.com/gg-h2-ec-1000-cti-gas-sensor-hydrogen-0-1-000-ppm-electrochemical-4-20-ma-output), [VESDA Sensepoint XCL](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor), [Macurco DVP-120M](https://buildingcontrolsgroup.com/products/dvp-120m), [Macurco HS-A](https://www.kele.com/product/gas-and-specialty-sensors/gas-accessories/macurco/hs-a), [CTI EM2-24](https://www.keepsupply.com/em2-24-calibration-technologies-gas-detection-entrance-monitor-lcd-24vdc-does-not-include-sensor-or-power-supply), [RLE LD310](https://www.kele.com/product/leak/leak-detection/rle-technologies/ld310), [ASCO 8210G004LF](https://zoro.com/redhat-24v-dc-brass-solenoid-valve-normally-closed-1-in-pipe-size-8210g004lf-24dc/i/G7718691), [Portagas](https://www.gasdetectorsusa.com/GDUSA/Product.asp?pid=2453), [Sensidyne](https://sensidyne.com/shop/hydrogen-h2-500-ppm-in-air-103-sl/); `gas-cylinders.md` §7: [Macurco HD-11](https://absupply.net/macurco-hd11-hydrogen-gas-detector.aspx).

---

## 26. Justrite: flammable and corrosive cabinets, safety cans, bonding wires, cylinder brackets, a battery cabinet

### 1. What we'd buy
- **Flammable-liquid cabinet, 45 gal, self-closing, double door, 894520:** **$1,875** (Global Industrial), for stock solvents and new aerosol cans (BYU's plan, p. 9, puts flammables in cabinets).
- **Corrosive cabinet, 12 gal, steel, self-closing, 891222:** $1,260 (Zoro, snippet), for Weck's reagent, KMnO₄, NaOH and Na₂S, kept out of the acid cabinet (IFC §5003.9.8).
- **Nine polyethylene cabinet trays, 29053:** $141.99 each (snippet), one chemical class to a tray.
- **Safety cans:** two Type I 1 gal **7110100** ($55.22, snippet) and one Type II 5 gal **7250130** ($126.92); a waste-IPA can **14765** ($240.71, snippet) unless BYU's free 5 gal container is used; two **08496** bonding wires ($57.56, snippet); one 6 gal self-closing wipes can **09100** ($90.95, snippet).
- **Cylinder brackets with chains:** eight two-cylinder **35268** ($178.47, CP Lab Safety) and four one-cylinder **35254** ($70.79, DK Hardware), about **$1,710**, two restraints per cylinder for Seismic Design Category D.
- **Option:** a lithium-ion charging cabinet **231703** ($2,950-3,600, snippet), only if spare or tool batteries are kept.
- In all about **$5,900** new for the storage items (`flammable-corrosive-storage.md` §7), plus about **$5,000** for #371's two hood-base cabinets (Labconco's acid cabinet, section 12, and a solvent cabinet, about $2,500).
- **Model check (2026-12-01):** **current**, from search snippets of Justrite's own pages (justrite.com answers a Cloudflare check): the 894520, 891222, 29053, 7110100, 7250130, 14765 (temporarily out of stock), 08496, 09100, 35268, 35254 and 231703. The 231703 battery cabinet is now rated **4 kWh** where older listings say 2 kWh.

### 2. Specs
894520: 1092 × 457 × 1651 mm, anchored to the slab; unvented with its bungs in unless the fire marshal asks for a vent. At most 60 gal of Category 1-3 liquid inside (OSHA 1910.106(d)(3)(i)). Safety cans listed to UL 30.

### 3. Contact
- **Justrite** (Justrite Safety Group; made in Mattoon, IL): customer service **800-798-9250**, group form <https://www.justritesafetygroup.com/contact-us/> (partial: read on the group's site, 2026-12-01; justrite.com and its distributor locator sit behind a Cloudflare check, so no Utah distributor was read). Justrite sells through distributors: ask the 800 line for the Utah one.
- Resellers in the docs: Global Industrial, Zoro, Hisco, Airgas (section 11), TestEquity, CP Lab Safety, DK Hardware, Gempler's.

### 4. Open questions
Whether the 12 gal steel cabinet counts as a §5003.8.7 cabinet; venting into the hood's duct (NFPA 30 §9.5); a divided cabinet as two; seismic anchoring kits; lead times.

### 5. Intake
IPA under about 20 L on site, mL-scale acids, Weck's reagent (an oxidizer), a 5 gal acid-waste container; Seismic Design Category D.

### 6. Draft email
> **To:** Justrite customer service (800-798-9250, or the group's form), for its Utah distributor; or Airgas Salt Lake City with the gas order
> **Subject:** Quote: 894520, 891222, 9 × 29053, safety cans, 8 × 35268, 4 × 35254, BYU
>
> Hello, please quote these with seismic anchoring and delivery to Provo, UT, academic price, and say whether the 891222 is a steel cabinet to NFPA 30. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/flammable-corrosive-storage.md` §7 ([894520](https://www.globalindustrial.com/p/flammable-cabinet-self-close-double-door-45-gallon-capacity-43w-x-18d-x-65h), [891222](https://zoro.com/justrite-corrosive-safety-cabinet-12-gal-blue-891222/i/G2812652), [29053](https://www.zoro.com/justrite-safety-cabinet-tray-yellow-polyethylene-29053/i/G604258903/), [7110100](https://www.hisco.com/Catalog/Cleanroom-Laboratory/Lab-Equipment-Supplies/Carboys-Jerricans/7110100-27725), [7250130](https://www.globalindustrial.com/p/safety-filling-can-type-2-with-flexible-nozzle-five-gallon-galvanized-steel), [08496](https://www.testequity.com/product/10068325-08496), [09100](https://newemarket.airgas.com/product/Safety-Products/Environmental/Safety-Cabinets-%26-Cans/p/JTR09100)); `gas-cylinders.md` §7 ([35268](https://www.cplabsafety.com/gas-cylinder-support-bracket-chain-2-cylinder-capacity-wall-mount-steel-justrite/jp-35268), [35254](https://www.dkhardware.com/justrite-35254-gas-cylinder-storage-bracket-wall-mount-1-cylinder-capacity-chain-strap-steel-product-8280167.html)); `electrical-safety.md` §9 ([231703](https://gemplers.com/products/justrite-lithium-ion-battery-charging-cabinet)).

---

## 27. Master Lock and Brady: lockout hardware, labels, spill kits, floor tape, a label printer

### 1. What we'd buy
**Master Lock** (lockout, `lockout-tagout.md` §8): two covered ten-lock **1483BP410** stations with ten padlocks ($321 each, snippet); **50 red 410RED** personal padlocks, 20 of which come with the stations ($19.64 list; about $590 for 30); **10 keyed-alike** operations locks in a third colour (about $200); two **498A** group lockout boxes ($56.49, snippet); twelve **420** hasps ($7.20 list); 24 **493B** breaker lock-offs ($8-11, snippet; check the fit once the panels are chosen); ten **S3068** universal valve lockouts ($55.55 list), plus those on the P2 isolation boards; ten **487** plug lockouts ($19.04 list), one large enough for the rePowder's 32 A plugs; four **S3910** cylinder-valve lockouts ($23.39, snippet); 120 **497A** tags with 50 lb ties ($15.15 for 12, snippet). The stations, locks, devices and testers come to about **$4,000** (*ours*).

**Brady:** **121104** arc-flash labels, 4 × 6 in, for 16 points (18 with the EOS and Meltio cell; 26 more with a 13-unit array), $2.76-3.15 each in packs of 5 (Zoro); small warning labels on the 14 dock contactor boxes (about $3); an electrical lockout kit **153669/153670** ($65-116; dropped in the combined bill, since the two lockout stations cover it); six **65645** pneumatic quick-disconnect lockouts (about $111 for six, snippet); **SKH-20** 20 gal chemical spill kits ($269.99, snippet; neutralizer not priced): none on #318's floor, where the combined bill makes the hood's KIT311 (section 39) the kit between the cabinets, and one only with the ICP-MS station; **45233** "No food or drink to be stored in this refrigerator" labels ($31.79 for 100); **104371** 4 in floor tape for the exits' keep-clear zones (1 / 2 / 2 rolls, about $94); and an **M611** portable label printer kit for GHS labels on bottles, racks and cylinders ($1,089.99, CDW), or a Zebra ZD421t (section 40).
- **Model check (2026-12-01):** **current** on Master Lock's own pages: the 1483BP410 ($451.84 list), 410RED, 410KAYLW (the yellow keyed-alike Zenex), 498A, 420, 493B, S3068, 487, S3910 and 497A. Master Lock calls the **S3068 a handle-on ball-valve lockout**, not a universal one: check it fits the lab's valves. Brady's 153669/153670, 65645 (sold in **packs of 6**), SKH-20, 104371 and the M611-SFID kit are current at distributors (bradyid.com blocks automated reads; Brady has retired older M611 part numbers). **Unconfirmed:** Brady 121104 and 45233.

### 2. Specs
Personal locks keyed differently, one key each, labelled with the holder's name and photo; operations locks keyed alike; tags "DANGER, DO NOT OPERATE" on every lock (1910.147(c)(5)(ii)(C)). Arc-flash labels come from the study (section 28).

### 3. Contact
- **Master Lock** (lockout): US customer service **1-800-308-9244**, form <https://masterlock.custhelp.com/app/contactus/ask>, and a "contact a Master Lock safety expert" form for lockout programs and a free assessment on <https://www.masterlock.com/lockout-tagout-solutions/professional-safety-services/professional-lockout-services> (partial: a safety line, 800-604-9258, only in a snippet; the distributor page lists online sellers only, 2026-12-01).
- **Brady:** US line **888-250-3082** (unverified: bradyid.com sits behind a captcha, so the number is from a snippet and no Utah distributor was read, 2026-12-01). Brady also sells direct on bradyid.com.
- Resellers in the docs: Zoro, CDW, mc-mc.com.

### 4. Open questions
Breaker lock-offs that fit the chosen panels; a plug lockout for 32 A CEE plugs; keyed-alike sets in a third colour; arc-flash label stock that survives the plant room; label printer software on Linux.

### 5. Intake
2 lockout stations, 6-10 authorized people, about 50 isolation points (about 550 with the 13-unit array); contractors bring their own locks.

### 6. Draft email
> **To:** Master Lock's safety team (the lockout-services form; 1-800-308-9244) and Brady (888-250-3082)
> **Subject:** Quote: lockout program hardware (2 × 1483BP410, 30 × 410RED, 10 keyed-alike, devices, tags) and Brady labels, BYU
>
> Hello, please quote the items in our list (attached), academic price, with keyed-alike and keyed-different options and lead times. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/lockout-tagout.md` §8 ([1483BP410](https://www.zoro.com/master-lock-lockout-station-wall-mounted-10-lock-covered-station-with-410red-zenex-thermoplastic-padlocks-1483bp410/i/G1725577/), [410RED](https://www.masterlock.com/products/product/410RED), [498A](https://zoro.com/master-lock-lockout-tagout-portable-group-lock-box-steel-hinged-12-padlocks-6-in-x-925-in-x-375-in-red-498a/i/G1073861), [420](https://www.masterlock.com/products/product/420), [493B](https://www.zoro.com/master-lock-circuit-breaker-lockout-standard-single-and-double-toggles-493b/i/G1042212/), [S3068](https://www.masterlock.com/products/product/S3068), [487](https://www.masterlock.com/products/product/487), [S3910](https://www.zoro.com/master-lock-pressurized-gas-valve-lockout-use-for-up-to-3in-dia-valves-s3910/i/G208576397/), [497A](https://www.masterlock.com/products/product/497A), [Brady 65645](https://mc-mc.com/Product/brady-65645)); `electrical-safety.md` §9 ([121104](https://zoro.com/brady-label-vinyl-4inhx6inw-danger-pk5-121104/i/G9387287), [153670](https://www.bradyid.com/lockout-tagout/kits/electrical-lockout-tagout-kit-nylon-safety-lockout-padlocks-in-toolbox-pid-153670)); `flammable-corrosive-storage.md` §7 ([SKH-20](https://zoro.com/brady-spill-kit-chemhazmat-yellow-skh-20/i/G0547382)); `cold-storage-and-food.md` §3 ([45233](https://www.bradyid.com/products/no-food-drink-to-be-stored-in-this-refrigerator-labels-pid-45233)); `egress-and-emergency-info.md` §10 ([104371](https://zoro.com/brady-floor-marking-tape-roll-4in-w-100-ft-l-104371/i/G4297605)); `chemical-hygiene-plan.md` §9 ([M611](https://www.cdw.com/product/brady-m611-label-printer-b-w-thermal-transfer/8325083)).

---

## 28. Electrical safety and isolation hardware, and the arc-flash study

### 1. What we'd buy
- **An arc-flash study** (short-circuit, coordination, incident energy) by an electrical engineer once the design is fixed: **$3,000-10,000** (*ours*, between e-Hazard's $3,000 and $70,000 examples). Its labels are Brady's (section 27).
- **The electrical bay** in rack N's bays 5-6: **T1** 480-208Y/120 V and **T2** 480-400Y/230 V, 112.5 kVA ventilated dry-type, and panelboards **LP-N, LP-S** (208Y/120 V) and **PP-4** (400Y/230 V), on a 480 V feeder of about 400 A. **No maker is named and nothing is priced**: they are part of the electrical fit-out (`facility/utilities.md` §4), with 30-65 weeks' lead time.
- **GFCI:** about 10 Leviton **GFNT2** self-test receptacles in 5 boxes ($22-42 each); two Square D **QO230GFI** 30 A 2-pole breakers on tray F ($90-390); optionally one Littelfuse **Shock-Block SB6100-200-0** (UL 943C, 480 V, about $4,100, snippet).
- **EPO (recommended, not required):** two STI **SS2231PO-EN** stations ($89.99), hard-wired to shunt-trip mains on LP-N, LP-S and PP-4; shunt trips and wiring $2,000-6,000 (*ours*).
- **Lockable isolation (lockout P1-P4):** twelve Altech **KEM325UL** 25 A padlockable switches with auxiliary contacts, one per powered tray ($124, snippet; $250-400 a tray installed, *ours*; 352 in a 13-unit array); about 14 padlockable valves on each P2 board and about 25 at P3 (ARO **104390-2**, about $50, snippet, or a ball valve with a Master Lock S3068); about 4 Meltric **DS** 30 A switch-rated receptacles ($205-394, snippets; the rePowder's 32 A plugs need the next size, price not found).
- **Testers:** two Fluke **T6-1000** ($349.99, snippet) and two **PRV240FS** proving units ($236.88, snippet).
- **Batteries:** a Vesco **CellSafe** pail with CellBlockEX ($225, snippet) by the MiR chargers. A Justrite 231703 cabinet (section 26) only if spares are kept.
- **Working-space marking:** 7 KEEP CLEAR 36/42 IN kits ($63-150: Superior Mark at Webstaurant, Accuform stencil at Staples).
- In all about **$8,000-27,000** for `electrical-safety.md`'s list, and about $19,000-32,000 for the lockout hardware with two Shuttles (`lockout-tagout.md` §8).
- **Vertiv** (the tray UPSs in `notes/ups.md`): not added here; its question (does a GFCI downstream of a GXT5 trip on battery; a remote EPO input) stays in `electrical-safety.md` §10 Q7.
- **Model check (2026-12-01):** **current:** Leviton's GFNT2 (its store link now 404s, so re-source the price), Square D's QO230GFI, STI's SS2231PO-EN (active at a distributor; STI's own page redirects to its search), Vesco's CellSafe pail, Altech's KEM325UL, Meltric's DS series, Fluke's PRV240FS, and the floor-marking kit. **Superseded:** the **Fluke T6-1000, by the T6-1000 PRO** ($391.99; the PRV240FS proves it too). **Unconfirmed:** the Littelfuse SB6100-200-0 (only a broker says active; Littelfuse lists other SB6100 parts as obsolete) and the ARO 104390-2.

### 2. Specs
Working space per NEC 110.26 (42 in at Condition 2 over 150 V); disconnect handles at most 2.0 m, 1.5 m recommended for lockout; GFCI within 6 ft of the showers if the inspector reads them as wet locations (NEC 210.8(B)).

### 3. Contact
- **The arc-flash study and the fit-out:** an electrical engineer and an electrical contractor **[to choose]**; BYU Facilities or the landlord may name them (`lab_answers.md`). None was looked up.
- **Meltric** (Franklin, WI): **414-433-2700**, sales `mail@meltric.com` ("connect with a MELTRIC sales representative"), `engineering@meltric.com` for sizing (verified: its microsite <https://pages.meltric.com/meltric-microsite>, 2026-12-01; meltric.com says it is "temporarily unavailable", so the rep locator is too). Ask for the Utah rep and the DS size for 32 A plugs.
- **STI (Safety Technology International):** **248-673-9898**, `sales@sti-usa.com`, form <https://www.sti-global.com/en-us/contact-us> (verified, 2026-12-01). **Fluke:** sales **877-864-5880**, <https://www.fluke.com/en-us/support/about-us/contact-us>, GSA page <https://www.fluke.com/en-us/where-to-buy/gsa> (verified, 2026-12-01). **Leviton:** B2B customer service **1-800-323-8920** (verified: <https://leviton.com/support>, 2026-12-01). **Square D (Schneider Electric):** **888-778-2733** (888-SQUARED), sales form <https://www.se.com/us/en/work/support/customer-care/contact-sales.jsp> (verified, 2026-12-01). **Vesco** (the battery pail): **1-800-527-5358**, `batteryhelp@vescocleanenergy.com` (verified: <https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions>, 2026-12-01). **Superior Mark** (Stop-Painting.com): (866) 284-1541, `sales@stop-painting.com` (verified, 2026-12-01).
- **Unverified** (their sites answered 403 or a bot check, 2026-12-01; numbers from snippets or directories): Littelfuse 773-628-1000; Altech (908) 806-9400; ARO (Ingersoll Rand) 800-495-0276; Accuform 800-237-1001 (partial, read on the Justrite group's site).
- Every distributor locator reached (Leviton, Schneider, Fluke, STI) builds its list by script, so **no Utah distributor was read**. Sellers in the docs: Leviton's store, SupplyHouse, ichome, Webstaurant, Vesco, TestEquity, Zoro, MRO Supply, CDW, Mouser, Staples.

### 4. Open questions
Breaker lock-offs and shunt trips that fit the panels chosen; whether the tray's distribution box can be bought with the KEM325UL in it (at 352 trays); Meltric's size for 32 A plugs; who owns the arc-flash labels, us or the landlord.

### 5. Intake
About 117 kVA connected at round 11, 186 kVA with the EOS and Meltio cell; 480 V service; 208Y/120 V and 400Y/230 V panels; 12 powered trays on UPSs.

### 6. Draft email
> **To:** an electrical engineer for the arc-flash study, and an electrical distributor for the hardware **[both to choose; BYU Facilities may name them]**
> **Subject:** Arc-flash study for a 480 V lab fit-out, and GFCI, EPO and lockout hardware, BYU
>
> Hello, please quote an arc-flash and coordination study for a 480 V feeder, two 112.5 kVA transformers and three panelboards, and the hardware in our list (attached). [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/electrical-safety.md` §4 and §9 ([e-Hazard](https://e-hazard.com/how-much-does-an-arc-flash-study-cost/), [GFNT2](https://store.leviton.com/products/20-amp-125-volt-receptacle-20-amp-feed-through-self-test-smartlockpro-slim-gfci-gfnt2-pw), [QO230GFI](https://www.supplyhouse.com/Square-D-QO230GFI-QO-Quik-Gard-2-Pole-Ground-Fault-Protection-Miniature-Circuit-Breaker-120-240V-30A-10kA), [SB6100-200-0](https://ichome.com/product-detail/littelfuse/sb6100-200-0), [SS2231PO-EN](https://www.webstaurantstore.com/safety-technology-international-stopper-station-yellow-emergency-power-off-turn-to-reset-push-button-switch-with-flush-mount-universal-stopper-cover-ss2231po-en/472SS2231POEN.html), [Vesco](https://vescooil.com/products-services/environmental-services/battery-management-packaging-solutions)); `placements/electrical-safety.tsv`; `safety/lockout-tagout.md` §8 ([KEM325UL](https://www.testequity.com/category/Electronic-Production-Supplies/Electromechanical/Switches/Disconnect-Switches/10106178-KEM325UL), [ARO 104390-2](https://zoro.com/aro-lockout-valve-14-in-61-cfm-250-psi-104390-2/i/G2843827), [Meltric DS](https://www.mrosupply.com/products/96743361/as-markdown/), [T6-1000](https://www.cdw.com/product/fluke-networks-t6-1000-electrical-tester/7213910), [PRV240FS](https://www.mouser.com/ProductDetail/676-PRV240FS)).

---

## 29. 3M: respirators, PAPR and fall protection (via Uline, Global Industrial and others)

### 1. What we'd buy
- **Respirators for three wearers** (5-6 at ten a day): **6800** full-face (3 + 1 spare, **$295** at Uline H-1471; $177-231 at Zoro, snippet) with **2091 P100** filters (**$15** a pair, about 80 pairs a year, *ours*); **6502QL** half masks (3 + 1 spare, **$43**); a **Versaflo TR-800-ECK** intrinsically safe PAPR (1, 2 at ten a day; **$2,324-2,707**, $2,386 on sale at Enviro Safety Products) with **TR-6710N** HE filters ($95) and **S-433L** hoods ($100), 4-6 of each a year, and a spare **TR-830** battery (**$1,595**); **8210 N95s** for voluntary users ($28 a box of 20); **504** cleaning wipes ($60-95 a box of 100); optionally an **FT-30** qualitative fit-test kit ($540; refills $38).
- **3M RespExam** online medical evaluations, $25-29 a wearer a year (or $0 if the university pays).
- **Fall protection** (`working-at-height.md` §7): two DBI-SALA **ExoFit 1107813** harnesses (**$249.95**, Global Industrial), two **1231104** 4 ft restraint lanyards (**$165.95**), and only if the building's roof ladder lacks one, a **Lad-Saf 6118040** 40 ft cable kit (**$799**) with two **6160054** sleeves ($615-766).
- **Hearing:** two Peltor Optime 105 earmuffs come in the machining board's earplug set (section 39).
- About **$6,300-7,000** up front for the respirators (two cabinets add about $300) and **$2,500-4,000 a year** (`respiratory-protection.md` §6).
- **Model check (2026-12-01):** **current** at distributors (3m.com blocks automated reads): the 6800, 2091, 6502QL, TR-800-ECK kit (Envirosafety, $2,386.49), TR-6710N, S-433L, TR-830, 8210, 504 and FT-30, RespExam, and the DBI-SALA 1107813 harness, 1231104 lanyard and Lad-Saf 6118040 and 6160054. Two sibling ExoFit vests have been replaced by the **ExoFit X200**, so confirm the 1107813 with 3M or the distributor. **The TR-800 advisory** (3M's letter of November 2025, read from a copy on Air Liquide's site): some blowers made September 2024 to April 2025, a broken run of serials between **TR802N665329 and TR802N676563** (on the label under the blower), have a battery contact that can overheat past the intrinsic-safety rating. They must not be used where intrinsic safety is required, and replacements go through 3M's form at 3m.com/VersafloTR800-Replace. The Easy Clean Kit is on the list, so check the delivered blower's serial. The TR-600 is not intrinsically safe (3M's FAQ, snippet), so the TR-800 is chosen for Class II Division 1 areas.

### 2. Specs
APF 50 (full face, quantitative fit test), 10 (half mask), 25 or 1,000 (PAPR hood). The TR-800 with the TR-830 battery is UL-classified intrinsically safe for Class I, II, III, Division 1, Groups C-G, T4; its charger is not, and batteries and filters are changed only in non-hazardous locations.

### 3. Contact
- **Uline** (most items): `customer.service@uline.com`, 1-800-295-5510 (section 19).
- **3M Personal Safety:** customer service **1-800-328-1667**, technical service 1-800-243-4630; **3M Fall Protection (DBI-SALA):** +1 800-328-6146 (unverified: 3m.com answered 403 to every request, so these come from snippets of 3M documents, 2026-12-01). Contact pages: <https://www.3m.com/3M/en_US/personal-safety-us/contact-us/> and <https://www.3m.com/3M/en_US/fall-protection-us/contact-us/>.
- **3M RespExam** (run by Damarco Solutions): account support **952-767-9613**, forms <https://www.respexam.com/contactus.asp> (verified, 2026-12-01).
- **Before buying the TR-800:** 3M's advisory on blowers made September 2024 to April 2025 (section 1's Model check; 3M's page <https://www.3m.com/3M/en_US/worker-health-safety-us/safety-resources-training-news/safety-news/ppe-notifications-and-advisories/versaflotr800-replace/> answered 403; a follow-up is dated 2026-03-24). Intrinsic safety is why the TR-800 is chosen, so ask (section 4).
- Global Industrial, Enviro Safety Products, Zoro and Airgas list the rest.

### 4. Open questions
Academic pricing at Uline or a 3M distributor; the TR-800's lead time, and whether the unit shipped is outside 3M's advisory on blowers made September 2024 to April 2025 (serials between TR802N665329 and TR802N676563, not all of them) that may not meet their intrinsic-safety rating (section 1, Model check); whether BYU Risk Management supplies respirators and cartridges (its procedure says it will) so the lab buys only the PAPR and stock.

### 5. Intake
3 wearers, aluminium and copper alloy powder, no vapour cartridges needed (IPA under 20 L in closed vessels); classified (Class II Div 1) areas possible.

### 6. Draft email
> **To:** Uline (1-800-295-5510, `customer.service@uline.com`); for the TR-800, Enviro Safety Products or 3M Personal Safety (1-800-328-1667)
> **Subject:** Quote: 4 × 6800, 4 × 6502QL, 1 × TR-800-ECK with spare TR-830, filters, hoods, N95s, wipes; 2 harnesses and lanyards, BYU
>
> Hello, please quote these with academic pricing and lead times, and the PAPR's maintenance schedule with battery, filter and spare prices. Please confirm the TR-800 you would ship is not among the blowers made September 2024 to April 2025 in 3M's intrinsic-safety advisory. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/respiratory-protection.md` §6 ([6800](https://www.uline.com/Product/Detail/H-1471/3M-Reusable-Respirators/3M-6800-Full-Face-Respirator-Medium), [2091](https://www.uline.com/Product/Detail/S-17120/Reusable-Respirators/3M-2091-Particulate-Filter-P100), [6502QL](https://www.uline.com/Product/Detail/H-9542/Reusable-Respirators/3M-6502QL-Half-Face-Respirator-Medium), [TR-800-ECK](https://envirosafetyproducts.com/3m-versaflo-tr-800-eck-powered-air-purifying-respirator-easy-clean-kit.html), [TR-830](https://www.uline.com/Product/Detail/S-26518/Reusable-Respirators/3M-TR-830-Intrinsically-Safe-Battery), [8210](https://www.uline.com/Product/Detail/S-5688/Disposable-Masks/3M-8210-N95-Industrial-Respirator), [504](https://www.uline.com/Product/Detail/S-19288/Reusable-Respirators/3M-504-Respirator-Cleaning-Wipes), [FT-30](https://www.uline.com/Product/Detail/S-20379/Reusable-Respirators/3M-FT-30-Fit-Test-Kit-Bitter), [RespExam](https://respexam.com/faq.asp)); `safety/working-at-height.md` §7 ([1107813](https://www.globalindustrial.com/p/hi-visibility-orange-vest-style-harness-1107813-w-front-back-d-ring-x-large), [1231104](https://www.globalindustrial.com/p/1231104-web-lanyard-4l-310-cap-lbs), [6118040](https://www.globalindustrial.com/p/dbi-sala-lad-saf-40-ft-vertical-safety-system-galvanized-steel-cable-6118040), [6160054](https://envirosafetyproducts.com/products/3m-dbi-sala-6160054-lad-saf-x3-detachable-cable-sleeve-9-5mm-1-each)).

---

## 30. AirGradient monitors, and a TSI DustTrak to calibrate them (rented)

### 1. What we'd buy
- **AirGradient ONE (I-9PSL), assembled, $230:** the **23** already in #318's bill (12 powered trays, 11 floor stations; $5,290); **1 more** on the lab floor, at the machining cell ($230); and **3** with PR #344's rooms: outside the powder-room door, on the clean side of the lab door, and in the powder room to log RH (`powder-grounding-bonding.md` §8) ($690). The combined bill (decision 15) settled that split; the docs had 3 more (2 at 3,000 ft²) and the powder room's.
- **AirGradient Open Air (O-1PST), $225:** 1 outdoors at the make-up air intake, the reference the alarms subtract.
- **A TSI DustTrak II 8530 or DRX 8533, rented** for the baseline month: $1,200 or $2,100 a month (Field Environmental); new by quote only; a used DRX 8533 about $9,500 (Raeco).
- **Use:** a process alarm (notice at about 25 µg/m³ PM2.5 over the outdoor reference; stop powder work at about 250 µg/m³), never a life-safety alarm (`exposure-monitoring.md` §6).
- **Model check (2026-12-01):** **current:** the ONE I-9PSL and the Open Air O-1PST on AirGradient's pages, and the DustTrak II 8530 and DRX 8533. `notes/airgradient.md` (2026-11-20) found only the ONE and the Open Air on sale; the DIY kits are marked "Replaced by newer instructions".

### 2. Specs
ONE: Plantower PMS5003, Senseair S8, Sensirion SGP41 and SHT40; Wi-Fi only (no Ethernet or PoE); USB-C, needs a 5 V supply of at least 2 A; about 1 W typical (*ours*); limit about 50 °C from its parts. Open Air: PMS5003T, reads warm; parts stop at about −10 °C.

### 3. Contact
- **AirGradient** (Chiang Mai, Thailand) sells direct from its site and publishes **no sales email or phone**: the route is the Support Form, <https://www.airgradient.com/support/>, and its schools page says "Volume discounts available for schools" (ONE kit $138, assembled $230). Its reseller page lists no US reseller (verified: <https://www.airgradient.com/professional/schools/>, <https://www.airgradient.com/professional/resellers/>, 2026-12-01).
- **TSI** (Shoreview, MN): **1-800-680-1220**, +1 651-490-2860, `answers@tsi.com`, form <https://tsi.com/contact-us/> (verified: <https://tsi.com/contact-us/locations/>, 2026-12-01). Its distributor locator answers only a search, so no Utah result was read.
- **Renting the DustTrak:** **Field Environmental Instruments** (Pittsburgh, 800-393-4009; nearest branches Los Angeles 866-278-2382, Portland, Seattle; no Utah branch): a DustTrak II 8530 at $150 a day, $400 a week, $1,200 a month; a DRX 8533 at $315, $735 and $2,100 (verified with curl after WebFetch got 403, <https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html>, 2026-12-01). **RAECO Rents** has a Utah office, 154 East Ford Ave, Suite B, **South Salt Lake**, 866-736-8347, `rents@raecorents.com` (verified: <https://www.raecorents.com/contact-us>, 2026-12-01); whether it rents DustTraks, or still sells used ones, isn't on that page.

### 4. Open questions
The price of the **no-display ONE** the spec sheet says exists ("Also available without display") for the trays; a bulk price for 27 units; firmware support for local MQTT; the PM sensor's replacement (MTTF at least 3 years: budget a third of the units a year, about $2,000, *ours*).

### 5. Intake
27 indoor units (24 on the lab floor's trays and stations, 3 in the building's rooms), 1 outdoor; readings every 60 s to the lab's MQTT and MongoDB.

### 6. Draft email
> **To:** AirGradient, through its Support Form (<https://www.airgradient.com/support/>; no sales email published), for the education team
> **Subject:** 27 × ONE (some without display) and 1 × Open Air, university lab
>
> Hello, please quote 27 assembled ONE monitors, some without the display, and one Open Air, with a volume price and the lead time, the sensors' expected life, and spare sensors with prices. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01; `notes/airgradient.md` 2026-11-20)
[AirGradient ONE](https://www.airgradient.com/indoor/), [Open Air](https://www.airgradient.com/outdoor/), [ONE spec sheet](https://www.airgradient.com/documents/spec-sheets/Spec_Sheet_AirGradient_ONE_I-9PSL.pdf); [DustTrak rental](https://www.fieldenvironmental.com/equipment-rentals/air-rentals/air-quality/particulate-monitors-personal/tsi-dusttrak-ii-aerosol-monitor.html), [used DRX 8533](https://raecorents.com/products/dusttrak-drx-8533-by-tsi-area-particulate-monitors) (`exposure-monitoring.md` §7).

---

## 31. Dust collection and exhausted enclosures: Diversitech, Ruwac, Fike/RICO, Labconco XPert (Stäubli: none)

### 1. What we'd buy
- **A wet collector for aluminium, about 640 m³/h (377 cfm):** outside, or a wet-type listed for the dust indoors, interlocked to water and airflow, its sump vented for hydrogen. Diversitech **Typhoon WX-1200** (explosion proof, 1,200 cfm), **USD 23,332** (snippet), or a Ruwac **NA 35**-class wet separator (price not found): about USD 20,000-30,000.
- **A passive explosion-isolation valve, DN100**, Fike/RICO **Ventex ESI**, where the header leaves the building (price not found; probably required, ask). The docs call it a flap valve, but the Ventex is a float (poppet) valve; Fike's flap valve is the DFI (model check, 2026-12-01).
- **A spark-resistant fan** on the collector's clean side, 640 m³/h at about 5.8 kPa (23 in w.c.) and 1.7 kW (USD 3,000-8,000, *ours*; Global Industrial's HADP9 at USD 1,609 has only 1 in of static), and **a fume fan and stack**, 640 m³/h at 0.9 kPa (USD 3,000-8,000, *ours*).
- **A ducted 3 ft Labconco XPert** filtered balance enclosure in the powder room, from USD 8,040 at Fisher (section 12).
- **Ours, no maker:** tray enclosures (about USD 3,000-5,000 for tray B; 2,000-5,000 each on E, I and M; 1,000-3,000 each on the fume trays), airflow monitors (about USD 300-600 each, not quoted), the duct docks (USD 2,000-3,500 each), 2 in and 3 in downcomers and a DN100 header.
- **Stäubli: none.** CombiTac's largest bore is 8 mm (a tray's 160 m³/h through it would be about 880 m/s), so the exhaust gets a dock of its own beside the CombiTac dock (`exhausted-enclosures-combitac-exhaust.md` §3-§4). Nothing is added to section 7.
- **Model check (2026-12-01):** **the Diversitech Typhoon WX-1200 looks discontinued**: Diversitech's wet-collector page lists only the WX-3000 (3,000 cfm) and larger, its WX-1200 link redirects there, and resellers show it sold out (inferred; no notice). Ask whether a 1,200 cfm unit is still built to order. Ruwac's NA 35 is current in Germany, but **Ruwac USA sells the MX200 and MX360EX instead** (a 2023 blog says the MX360 was formerly the NA35-HD). Fike's Ventex ESI is current, and it is a **float (poppet) valve, not a flap valve**: Fike's flap valve is the DFI, so ask which suits the header. The HADP9 blower is current at Americraft, its maker.

### 2. Specs
160 m³/h a tray; 2 in tube at 24 m/s, above the Aluminum Association's 4,500 ft/min; powder trays (B, E, I, M) and fume trays (C, F, G, H) on separate systems; sludge out daily as hazardous waste.

### 3. Contact
- **Diversitech** (Montreal; part of the Absolent Air Care Group): **1-855-976-5195**, technical support 1-888-241-3993, `info@diversitech.ca`; "Request a Quote" form <https://www.diversitech-air.com/contact-us/> (verified, 2026-12-01). No US distributor is published; the contact page names a US sales director for the West (not copied). Its wet collectors: <https://www.diversitech-air.com/products/wet-dust-collectors/> (not read).
- **Ruwac USA** (Holyoke, MA): **(800) 736-6288**, (413) 532-4030, `info@ruwac.com`, application-specialist form <https://www.ruwac.com/contact/> (verified, 2026-12-01). No western rep is published. Ruwac USA lists no NA 35: it sells the MX200 and MX360EX (model check, 2026-12-01).
- **Fike** (Blue Springs, MO), for the RICO Ventex ESI valve: **1-800-937-3453** (1-800-YES-FIKE), +1 816-229-3405; form <https://www.fike.com/contact-us/> with "Request a quote (EP|PR|FR)"; no email or rep list published (verified, 2026-12-01). Ask which rep covers Utah for explosion isolation.
- **Labconco** (the XPert enclosure): section 12. Sellers in the docs: airpurifiersandcleaners.com (WX-1200), DirectIndustry (Ruwac).

### 4. Open questions
Listing of the wet collector for aluminium indoors (IFC 2203.3.1.1 exception); its water and airflow interlocks and hydrogen venting; the DN100 valve's price and whether one valve serves all powder branches; **sound level at 1 m** (`exposure-monitoring.md` §4); sludge handling and water use.

### 5. Intake
640 m³/h of aluminium-laden air from up to 6 downcomers, the hand-weighing enclosure and the sieving cell's downdraft; collector outside on the exterior wall by the powder room.

### 6. Draft email
> **To:** Diversitech (quote form, `info@diversitech.ca`) and Ruwac USA (`info@ruwac.com`); copy Fike (quote form, 1-800-937-3453)
> **Subject:** Wet collector for aluminium powder, about 640 m³/h, with DN100 isolation, BYU
>
> Hello, please quote a wet collector listed for aluminium dust at about 640 m³/h, with its fan, interlocks and sump vent, and a DN100 passive isolation valve; give the listing, the sound level at 1 m, the PM schedule (sludge and water upkeep), spares with prices, a service-contract price and the response time to Provo. [name, email **[to confirm]**]

### 7. Sources (2026-12-01, search snippets as marked)
`safety/exhausted-enclosures-combitac-exhaust.md` §8: [Diversitech WX-1200](https://www.airpurifiersandcleaners.com/diversitech-wx-1200-wet-dust-collector), [Ruwac NA 35](https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html), [Fike/RICO Ventex ESI](https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf), [Global Industrial HADP9](https://www.globalindustrial.com/p/hazardous-location-blower-hadp9-12-hp-1-ph-explosion-proof-ccw-top-horizontal), [Labconco XPert at Fisher](https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962); [Stäubli CT-Overview](https://www.staubli.com/content/dam/spot/CT-Overview-11014010-en.pdf) (§3).

---

## 32. Static control and bonding: McMaster-Carr, DENIOS, Newson Gale, Conductix, Desco, SCS, Extech, Red Wing, Statguard and others

### 1. What we'd buy
- **Bonding:** 12 copper ground bars, McMaster **71375K18** ($109.92), and about 100 ft of braided strap **69925K46** ($6.31/ft): about **$1,950** plus the electrician; 5 clamp leads, DENIOS **M320075W** retracting 10 ft with FM-approved clamps ($71), or a Newson Gale **Cen-Stat VESX45** clamp ($162.06, JME) on a DENIOS **M320115W** 16 ft ATEX lead ($579); 1-2 self-testing clamps, Newson Gale **Bond-Rite REMOTE** ($1,518.84) or **EZ** ($1,722.58).
- **The Shuttles' lifts (needs Kardex's consent):** two Conductix **11157** copper-graphite shoes a lift ($58.20) or McMaster **65705K28** carbon brushes ($19.09 a pair); meter, relay, lamp and chain conductor $500-1,000 a Shuttle (*ours*). Bonded floor plates at six more MiR spots are *ours* ($1,000-2,000 a spot).
- **Containers and consumables:** stainless containers (GW Kent **ST-1513**, a 2 L 316 stainless container with a screw-on lid: $206.99 on its page but out of stock, 2026-12-01) and a 304 funnel **4359T5** ($69.86); conductive drum liners **9772T25/9772T53** ($19.19/$12.73) and antistatic bags **2053T26** ($12.57 per 25); two aluminium-bronze FM-approved scoops **6535A3** ($276.54); about 3 kg of MatterHackers **PETG-ESD** ($37.99/kg); an A&D **AD-1683** ionizer for the balance (not priced; optional after the DHA).
- **Floor:** a static-dissipative epoxy with a grounding grid if the bare slab fails: **$6-15/ft² installed** (DG Floors guide, 2026), $8-21k for the powder side (about 1,400 ft²) or $22-56k for the whole floor; material about $2.76/ft² a coat (Statguard **46057**, Hisco).
- **People:** 6-10 pairs of Red Wing **5497** SD 35 shoes ($159.99); 10 Desco **17250** heel grounders ($15.86); 1 Desco **19282** footwear tester ($510.86) at the clean-side board, and a second at the powder room's door with PR #344's rooms (the combined bill; the doc had 2 on the floor), or a Botron **B88015** turnstile ($7,125); 6 Desco **09100** wrist straps ($25.11, snippet; 9 at ten a day); Transforming Technologies **SC1207C** conductive shoe covers for visitors (150 pairs, $113).
- **Meters:** an Extech **380560** milliohm meter (from $619) and an SCS **SRMETER2** surface-resistance meter ($428.35) or a Desco **19784** kit ($825.15).
- In all about **$15-29k** without the floor and containers (`powder-grounding-bonding.md` §8).
- **Model check (2026-12-01):** **current:** DENIOS's M320075W and M320115W, Newson Gale's Cen-Stat and Bond-Rite, Conductix's 11157, GW Kent's ST-1513 (out of stock, $206.99; it holds 2 L, though its page title says 15 L), MatterHackers' PETG-ESD, Red Wing's 5497, Desco's 17250 (it has **no resistor**: the 17260 is the 2 MΩ one), 19282 and 09100, Botron's B88015, Extech's 380560 and SCS's SRMETER2, at the makers or at DigiKey and TestEquity where Desco's sites block. **Superseded, softly:** the A&D **AD-1683, by the AD-1683A** ("new and improved" for lab balances; the AD-1683 is still sold). **Renamed:** Transforming Technologies' **SC1207C** is ordered as **SC1207C-CA300** (150 pairs, $115.79). **Unconfirmed:** the seven McMaster-Carr parts, whose pages show nothing without JavaScript.

### 2. Specs
Targets: 10 Ω or less through a clamp; floor under 10⁸ Ω to ground (NFPA 77 8.2.2.1); ASTM F2413 SD 35 is 10⁶-3.5 × 10⁷ Ω. Powder kept at about 25 % RH.

### 3. Contact
- **McMaster-Carr** (a catalogue seller, not the maker): orders `chi.sales@mcmaster.com` or **(630) 833-0300** (the line its site shows without JavaScript); the nearest branch to Utah is Los Angeles (Santa Fe Springs), 562-692-5911 (partial: the branch from a search snippet and a directory; the site picks the branch from the visitor's location, 2026-12-01).
- **DENIOS US** (Louisville, KY): **1-877-388-0187**, `info1@denios-us.com`, form and chat <https://www.denios-us.com/contact> (verified, 2026-12-01). **Newson Gale** (IEP Technologies, Marlborough, MA): **+1 732 961 7610**, `groundit@newson-gale.com`, form <https://www.newson-gale.com/contact-us> (verified, 2026-12-01). Neither publishes a western rep.
- **Desco, SCS and Statguard** (all Desco Industries): every Desco Industries site answered **403** to the runner, so their contacts are **unverified**: Desco West (Chino, CA) (909) 627-8178 and `Service@Desco.com` from snippets; SCS 919-718-0000 and `service@staticcontrol.com` from directories. Their parts are stocked by DigiKey, TestEquity and Hisco (the docs' sources). Recheck from a browser.
- **Conductix** (Omaha, NE): order hotline **+1 (402) 339-9300**, form <https://www.conductix.us/en/global-contact-search> (partial: (800) 521-4888 and `info.us@conductix.com` only in a snippet; its distributor and rep finders answer only a form, 2026-12-01). Ace Industries stocks the 11157 shoe.
- **GW Kent** (Milan, MI): **734-572-1300**, `info@gwkent.com`, quote link <https://www.gwkent.com/contact/>; the ST-1513 shows out of stock at **$206.99** (verified, 2026-12-01). **MatterHackers** (Lake Forest, CA; it makes the PETG-ESD): **+1 (800) 613-4290**, `support@matterhackers.com`, education store <https://www.matterhackers.com/education> (verified, 2026-12-01).
- **Red Wing for Business:** **1 (800) 239-1064**, form <https://www.redwingforbusiness.com/contact> ("interested in a safety program") (verified, 2026-12-01); Utah stores in Draper, Layton, South Jordan and West Valley City (the Orem page is gone). **Transforming Technologies** (Toledo, OH): 419-841-9552, form <https://transforming-technologies.com/contact-us/> (verified, 2026-12-01). **Botron** (Phoenix, AZ): (623) 582-6700, (888) 257-3680, "Contact Sales" <https://www.botron.com/contact-us> (partial: `sales@botron.com` only in a catalogue on TestEquity's site, 2026-12-01). **Extech** (Teledyne FLIR): +1 (866) 477-3687 from a snippet (unverified: extech.com timed out, then 403, 2026-12-01); Instrumart stocks the 380560.
- Other sellers in the docs: JME, Ace Industries, Hisco, DigiKey, TestEquity, Instrumart.

### 4. Open questions
Stainless or aluminium containers with gasketed lids in stock; the self-testing clamp's listing; the epoxy floor's tested resistance after cleaning; footwear testers' calibration; ESD filament resistance figures.

### 5. Intake
About 12 bars, 5-7 clamps, 6-10 people in the zones, a 1,400-3,700 ft² floor, aluminium powder with a low MIE.

### 6. Draft email
> **To:** DENIOS US (`info1@denios-us.com`, 1-877-388-0187) and Newson Gale (`groundit@newson-gale.com`); McMaster-Carr online for the catalogue parts
> **Subject:** Quote: grounding and bonding for metal-powder stations, BYU
>
> Hello, please quote the clamps, leads and self-testing clamps in our list, and say which are FM approved and their lead times. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/powder-grounding-bonding.md` §8 links each item ([ground bars](https://www.mcmaster.com/products/ground-bars/), [M320075W](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-fm-approved-hand-clamps-M320075/Drum%20and%20IBC%20Tote%20Accessories), [VESX45](https://www.jmesales.com/newson-gale-cen-stat-x45-medium-duty-static-grounding-clamp), [Bond-Rite REMOTE](https://jmesales.com/newson-gale-bond-rite-remote-self-testing-static-grounding-clamps), [Conductix 11157](https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/), [GW Kent ST-1513](https://www.gwkent.com/pharmaceutical-container-1513.html), [6535A3](https://www.mcmaster.com/products/nonsparking-metal-scoops/), [PETG-ESD](https://www.matterhackers.com/store/l/black-mh-build-series-petg-esd-filament-175mm-1kg/sk/MN34V3Z2), [DG Floors](https://dgfloors.com/esd-flooring-cost/), [Red Wing 5497](https://www.redwingshoes.com/worx/antimatter-05497.html), [Desco 19282](https://www.digikey.com/en/products/detail/desco/19282/5027979), [Extech 380560](https://instrumart.com/products/22976), [SRMETER2](https://www.digikey.com/en/products/detail/scs/SRMETER2/5347754)); `notes/point_of_use.md` §5 ([Desco 09100](https://www.testequity.com/product/211ST9100-09100)); `visitors.md` §8 ([SC1207C](https://www.testequity.com/product/10069555-SC1207C)).

---

## 33. Aerial lift rental and fall-protection training: DOZR (Genie GS-3246 class), Sunbelt, Guardian Fall Protection, Bilco, MSA

### 1. What we'd buy
- **Rent, don't own,** a **32 ft electric slab scissor** (Genie **GS-3246** class; JLG ES3246 or Skyjack SJIII 4632 do too) with the **anti-entrapment option**, about two weeks a year: in Provo **$328-565 a day, $738-1,244 a week, $1,501-2,737 for 4 weeks** (DOZR, quoted for 2026-12-02 to 04), so **$1,500-2,500 a year** (*ours*). New: $26,950 (JLG ES3246) to $31,550 (Genie GS-3232) at Aerial Titans (from a search engine's copy); used GS-3246 auction median $3,750. Owning means $27,000-32,000 new or about $9,000 used, then about $3,000-5,000 a year (*ours*).
- **Only for items over machines:** a compact electric boom, Genie **Z-33/18** (it and the Z-30/20N are the compact electric booms checked that reach a 36 ft ceiling; it weighs about half as much), rented at $270-835 a day, $725-1,834 a week.
- **Training:** MEWP operator training (ANSI/SAIA A92.24) for 3 people at **Sunbelt**, $275 a seat in person (United Rentals' virtual course is $299 plus a hands-on check); fall-protection training at **Guardian Fall Protection**, $360 a person (authorized, 3) and $1,150 (competent person, 1).
- **If the building lacks them:** a Bilco **Bil-Guard 2.0** hatch rail with a self-closing gate ($1,675-2,060, Big Rock Supply) and skylight screens ($460 each, Fall Protect).
- **Gear:** four MSA **V-Gard 475367** hard hats ($26.19, Zoro); two Ergodyne **Squids 3182** tether kits ($55-75); a Uline barricade kit (posts $38, chain $10 per 8 ft; about $400 with signs, *ours*); a gear cabinet (about $400, *ours*). The harnesses and lanyards are 3M's (section 29).
- **Model check (2026-12-01):** **current:** the Genie GS-3246 and Z-33/18, the Bil-Guard 2.0, Fall Protect's skylight screen, MSA's V-Gard 475367, Ergodyne's Squids 3182 and Guardian's EDU-100 and EDU-120; the Sunbelt course page is behind a bot check. Spec sheets were read on 2026-12-01 (`working-at-height.md` §4).

### 2. Specs
GS-3246: 32 ft 1 in platform, 38 ft 1 in working height, 3 ft 10 in × 8 ft, 5,218 lb, up to 2,227 lb a tire (210 psf overall), 700 lb and 2 people indoors, 115 V charger. Z-33/18: 38 ft 10 in working, 14 ft 1 in up and over, 8,094 lb.

### 3. Contact
- **DOZR** (a rental marketplace): sales **1-888-598-6510**, support 1-877-638-1898, `equipment@dozr.com`, <https://help.dozr.com/contact> (verified: its Provo listings, <https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT>, 2026-12-01). For Provo it shows a 32 ft electric scissor from **Wheeler Machinery (CAT), Lindon, UT** at $565 a day, $1,244 a week, $2,737 for 4 weeks, and from its unnamed supplier network at $328, $738 and $1,501: the range in section 1. A 34 ft electric boom (Genie Z-33/18 class) is $270-835 a day. Its FAQ also names Sunstate, Patriot and United Rentals for Provo.
- **Sunbelt Rentals, Provo** (branch #1117): 1281 S Industrial Pkwy, Provo, UT 84606, **801-607-9664**, Mon-Fri 7-5, aerial work platforms in stock. Training: **1-888-846-1078**, `customersafetytraining@sunbeltrentals.com`, MEWP course page <https://www.sunbeltrentals.com/training/safety/mewp-training/> (verified, 2026-12-01; the course price sits behind a CAPTCHA).
- **Guardian Fall Protection** (training): **+1-800-466-6385**, `Customer.Service@guardianfall.com`, training form <https://guardianfall.com/training/inquiry>; EDU-100 $360 and EDU-120 $1,150 a person; its training sites are in Pasadena, TX and Franklin, MA, none in the West (verified, 2026-12-01).
- **Fall Protect** (Diversified Fall Protection) has a **Utah office: 875 S 600 W, Heber City, UT 84032, (801) 839-2900**; main 1-844-958-1144; quote form <https://www.fallprotect.com/contact> (verified, 2026-12-01; closed Dec 24 to Jan 1). **Bilco** (commercial products): (800) 366-6530, `commercial@quanex.com`, <https://www.bilco.com/Contactus> (verified, 2026-12-01; its rep locator answers only a form). **MSA:** 1-800-672-2222, `us.cs@msasafety.com` (verified: <https://us.msasafety.com/contact-us>, 2026-12-01). **Ergodyne:** 800-225-8238, `Support@ergodyne.com` (verified, 2026-12-01). **Genie** (Terex AWP), for model questions: sales 800-536-1810, form <https://www.genielift.com/en/about-genie/contact-us> (verified, 2026-12-01).

### 4. Open questions
Delivery to the site, the lift's anti-entrapment option and battery type (AGM or lithium, not flooded lead-acid indoors); familiarization on each rented model; who carries the frequent and annual inspections (the rental house); training on site for 3 people.

### 5. Intake
A 36 ft clear building, rare ceiling jobs (lights, sprinkler heads, a damper every four years), 14 × 16 ft grade-level doors.

### 6. Draft email
> **To:** DOZR (1-888-598-6510; Wheeler Machinery in Lindon is its Provo partner) or Sunbelt Rentals Provo (801-607-9664), and Sunbelt training (`customersafetytraining@sunbeltrentals.com`)
> **Subject:** Rental: 32 ft electric slab scissor with anti-entrapment, about two weeks a year; MEWP training for 3, Provo
>
> Hello, please quote day, week and 4-week rates for a GS-3246-class scissor with anti-entrapment, delivered to Provo, and MEWP training for three people. [name, email **[to confirm]**]

### 7. Sources (2026-12-01)
`safety/working-at-height.md` §4 and §7: [DOZR scissor, Provo](https://dozr.com/rent/scissor-lift/32-ft-electric/Provo-UT), [DOZR boom, Provo](https://dozr.com/rent/articulating-boom-lift/Provo-UT), [GS-3246 sheet](https://www.genielift.com/docs/default-source/product-specifications/slab-scissor-lifts-%28ansi%29-or-electric-and-bi-energy-lifts-%28ce%29/en/2025/gs-3232-gs-3246-product-specifications---2025---en-us.pdf), [Aerial Titans ES3246](https://www.aerialtitans.com/products/new-2025-jlg-es3246/), [Sunbelt](https://training.sunbeltrentals.com/products/mewp-boom-3b-and-scissor-3a-lift-operator-certification.aspx), [Guardian authorized](https://guardianfall.com/training/courses/edu-100-authorized-person-1), [Guardian competent](https://guardianfall.com/training/courses/edu-120-competent-person-1), [Bil-Guard 2.0](https://www.bigrocksupply.com/Bilco-RL2-S-36-in-x-30-in-Bil-Guard-2-0-Hatch-Railing-System.html), [skylight screens](https://store.fallprotect.com/products/flat-skylight-screens), [MSA 475367](https://www.zoro.com/msa-full-brim-hard-hat-type-1-class-e-ratchet-4-point-gray-475367/i/G0009913), [Squids 3182](https://www.tractorsupply.com/tsc/product/squids-3182-tool-tethering-kit-10-lb-45kg-19652-1863838).

---

## 34. Gas-cylinder hardware: Matheson, Saf-T-Cart, Harper, Victor, Accuform, USA Safety (mostly via Airgas)

### 1. What we'd buy
- **Two automatic switchover manifolds**, Matheson **SwitchPro** 2-cylinder brass, **$2,803** each: the argon reserve, and the nitrogen buffer teed into the generator's outlet with a check valve. A larger Victor **VM1000** is up to $12,928 (Airgas).
- **An excess-flow valve** behind the shut-off where the house line enters: Matheson **6290** stainless (**$1,149**) or Parker **FS190SBP** ($1,088, snippet).
- **A cylinder hand truck,** Saf-T-Cart **750-10** ($296.17; the two-cylinder 750-20 $401.66), and a **dewar dolly,** Harper **8547** ($283), or a Saf-T-Cart **LCT-12-6** liquid-cylinder truck ($1,411), all at Airgas.
- **FULL / IN USE / EMPTY tags,** Accuform **A81MGT206CTP** card ($21.18 a pack) or plastic **A81MGT206PTP** ($53.40), about $50-100 a year.
- **Restraints:** the Justrite brackets (section 26), or a Uline **H-9680** six-cylinder floor rack ($825) where there's no wall; straps and a foot cradle for tray M's helium (about $100, *ours*); cap hooks (about $50, *ours*).
- **Point-of-use panels** (isolation valve, regulator, gauge): 4 now, 6 with the EOS and ICP-MS, about $300-800 each (*ours*, no maker). Pipe labels, about 40 at $5 (*ours*); flexible hose loops into the Shuttles, $100-300 each (*ours*); bollards in the larger layouts, $200-400 each (*ours*).
- **Not required:** an exhausted gas cabinet, USA Safety 1-cylinder (**$2,695** plus its duct), only for an argon-based forming gas.
- In all about **$11,000-16,000** one-off (*ours*), most of it the two manifolds and the panels.
- **Model check (2026-12-01):** **current:** Nippon Sanso Matheson's SwitchPro and 6290; Victor's VM1000; Saf-T-Cart's 750-10 and LCT-12-6 (which has a caster trail wheel, so it isn't strictly a two-wheel truck); Harper's 8547; Accuform's cylinder tags; Uline's H-9680; USA Safety's cabinet. **Unconfirmed:** the Parker FS190SBP (Parker and Zoro block automated reads).

### 2. Specs
Two restraints per cylinder (IFC §5303.5.3; SDC D); caps on (§5303.6); pipe labels at valves, penetrations and every 20 ft (§5303.4.3, ASME A13.1); the excess-flow valve set well above the peak draw (about 30 m³/h at ten a day, *ours*).

### 3. Contact
- **Airgas** (most items): 866-935-3370; Airgas Store Salt Lake City (801) 288-5010 (section 11).
- **Matheson** now trades as **Nippon Sanso Matheson**: **800-416-2505**, `info@us.nipponsanso.com`, form <https://us.nipponsanso.com/contact-us/>, online store store.mathesongas.com (verified, 2026-12-01). It has **no Utah store**: the nearest are Farmington, NM (505-326-4359) and Denver (303-373-5633).
- **Victor** (ESAB): **1-800-372-2123**, form <https://esab.com/us/nam_en/contact-us/> (verified, 2026-12-01). ESAB's own dealer locator for Provo lists **Norco Welding, Orem, 801-471-2478**; **Rocky Mountain Air Solutions, Orem, 801-224-7495**; Humphries Inc, Spanish Fork 801-794-0334 and American Fork 801-756-3566; DJB Gas Services, Pleasant Grove, 801-373-8872. Whether they stock the VM1000 manifold is to ask.
- **Saf-T-Cart** (Clarksdale, MS): 800-542-2278, `sales@saftcart.com` (verified, 2026-12-01); it doesn't sell to the public, so buy through Airgas. **Harper Trucks** (Wichita, KS): 800-835-4099, `sales@harpertrucks.com` (verified, 2026-12-01). **USA Safety** (Madison, WI): 1-877-805-8650, "Write Us" form <https://www.usasafety.com/contact> (verified, 2026-12-01); it sells direct. **Accuform** (AccuformNMC, the cylinder tags): (800) 237-1001, `customerservice@accuformnmc.com` (unverified: accuform.com is behind a bot wall, 2026-12-01).

### 4. Open questions
Airgas's academic or contract price for the carts, tags and manifolds; the SwitchPro's flow for the house line; a restrictive flow orifice price (section 11).

### 5. Intake
An 8-position bank (2 argon reserve, 2 N₂ buffer, 1 forming gas, 3 swaps and empties) by the west door at 3,000 ft², in the plant room at 6,000-10,000 ft²; argon 5N to 8 bar.

### 6. Draft email
> **To:** Airgas Salt Lake City ((801) 288-5010), and Nippon Sanso Matheson (`info@us.nipponsanso.com`) for the SwitchPro manifolds
> **Subject:** Quote: 2 × SwitchPro manifolds, a 6290 excess-flow valve, cylinder carts, a dewar dolly and tags, BYU
>
> Hello, please quote these with our cylinder contract, and advise on the manifold for a house argon line at 8 bar. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/gas-cylinders.md` §7 ([SwitchPro](https://store.mathesongas.com/switchpro-automatic-switchover-system-2-cylinder-brass/), [VM1000](https://www.airgas.com/p/VIC1132-4130), [6290](https://store.mathesongas.com/6290-excess-flow-valve-ss/), [FS190SBP](https://www.zoro.com/parker-excess-flow-shut-off-valve-316-ss-fs190sbp/i/G5918740/), [750-10](https://www.airgas.com/p/STC750-10), [750-20](https://www.airgas.com/p/STC750-20), [Harper 8547](https://www.airgas.com/p/HRP8547), [LCT-12-6](https://www.airgas.com/p/STCLCT-12-6), [tags](https://www.airgas.com/p/A81MGT206CTP), [H-9680](https://www.uline.com/Product/Detail/H-9680/Gas-Cylinder-Storage/Gas-Cylinder-Rack-6-Cylinder-Capacity), [USA Safety cabinet](https://www.usasafety.com/1-cylinder-exhaust-vent-gas-cabinet.html)).

---

## 35. Hand-wash sinks and tempered water: American Standard, Sloan, Sani-Lav, Bosch, Watts, Georgia-Pacific, Rubbermaid, Saniflo; the plumbing contractor

### 1. What we'd buy
- **S1, accessible, at the lab exit** (every layout): an American Standard **Lucerne 0355.012** basin ($75-190, snippet) with a Sloan **Optima EAF-275** sensor faucet and side mixer ($820-1,010, snippet).
- **S2 at the powder room's door** (6,000 and 10,000 ft²) and **S3 at receiving** (only if that door is an everyday exit): a Sani-Lav **5251-0.5** wall-hung stainless sink with a knee valve (about $1,020, snippet), or the smaller Regency **600HS17KO** ($320-390, snippet).
- **Per sink:** a Bosch **Tronic 3000 T ES4** 4 gal mini-tank ($180-260, snippet) on a GFCI receptacle; a Watts **LFUSG-B** ASSE 1070 mixing valve at about 105 °F ($160-260, snippet); a touch-free soap dispenser (Purell CS6 $55 to Advance Tabco 7-PS-104 $209); a Georgia-Pacific **enMotion 59460A** towel dispenser, no air dryer ($72-150, snippet); a Rubbermaid **Slim Jim 1883551** step-on can ($150-180, snippet); a HAND WASH ONLY sign (about $15, *ours*); a Saniflo **Saniswift 021** gray-water pump only where the slab can't be cut ($290-350, snippet, plus $500-1,500 to fit).
- **Two sinks on #318's floor,** as the combined bill settles them (decision 8): S1 at the people's door is the accessible one above (sensor faucet), and the powder boundary's (west) is `notes/point_of_use.md`'s Global Industrial hands-free 14 × 10 × 5 in stainless knee-valve sink ($376, snippet). Each has its own 4 gal heater, ASSE 1070 valve, soap and towel dispensers, step can, GFCI and a Guardian G5022 drench hose (section 22). `point_of_use.md`'s second sink at the door is dropped ($376); S2 and S3 go with PR #344's rooms.
- **The showers' tempered water** (`notes/point_of_use.md` §5-§6): a **dedicated electric storage heater of about 120 gal at 140 °F with 18 kW recovery** on a 480 V three-phase circuit of about 25 A ($9,000, *ours*); plumbing runs to the 3 showers ($2,500 each, *ours*) and 3 floor drains ($3,000 each, *ours*). The heater serves the emergency units only: the combined bill dropped `point_of_use.md`'s 2 sink runs, since each sink has its own plumbing and heater. A tankless unit for 20 gpm would need about 100 kW in a Utah winter.
- **Totals (*ours*):** sinks installed about $5,000-11,000 (3,000 ft², S1), $9,000-22,000 (S1 and S2), $13,000-33,000 with S3. `notes/point_of_use.md` §5 puts emergency water (units, valves, alarms, drains) at about $24,000 and building work (the heater, the plumbing runs and the e-stop network) at about $24,000.
- **Model check (2026-12-01):** **current:** American Standard's Lucerne 0355.012, Sloan's Optima EAF-275 (code 3335017), Sani-Lav's 5251-0.5, Global Industrial's hands-free sink, Rubbermaid's Slim Jim 1883551, the soap dispensers, and Watts' LFUSG-B: order the **M3** (0204152 for 3/8 in compression), since the M2 is discontinued. Bosch's catalogue still lists the Tronic 3000 T, but Zoro marks part **7738004997** discontinued: confirm the ES4's part number. **Renamed:** Regency's **600HS17KO is now 600HS17KOC** ($286.99). **Unconfirmed:** GP PRO's enMotion 59460A and the Saniflo Saniswift 021 (both sites block).

### 2. Specs
0.5 gpm at the spout; 34 in rim and knee clearance at S1 (ADA §606); a 20-30 s wash uses about 0.2 gal of mixed water (*ours*); hot water within the IPC's 50 ft rule is why each sink has its own tank.

### 3. Contact
- **A plumbing contractor** for the heater, runs and drains: **[to choose]**, with a quote at the building tour; none was looked up.
- **Utah reps the makers' own locators name** (verified, 2026-12-01): American Standard (LIXIL), **RKR, 631 W 3900 S #B1, Salt Lake City, (303) 321-7610**; Bosch commercial water heaters, **Mechanical Products NSW, Midvale, 801-352-9003**, or Pacwest, Salt Lake City, 425-493-9717; Advance Tabco, plumbing rep **Best Western Marketing, 801-888-7260**, food-service rep Johnson Pike, 303-572-0084. Rubbermaid Commercial lists 45 Utah sellers, among them Hy-Ko Supply in Orem and WAXIE in Salt Lake City. Sloan's Utah rep looks to be **R.E. Fitzpatrick Sales, West Jordan** (partial: only in a 2023 rep list seen as a snippet).
- **Makers' lines:** American Standard wholesale and trade 800-442-1902; Sloan customer care 800-982-5839; Bosch commercial 800-326-1400, `commercial.salessupport@us.bosch.com`; Watts 1-978-689-6066 (its rep finder needs a search, not run); GOJO (Purell) 1-800-321-9647; Advance Tabco 631-242-4800, `customer@advancetabco.com`; Rubbermaid Commercial 800-347-9800 (all verified, 2026-12-01). Georgia-Pacific (GP PRO) 1-866-435-5647 and Saniflo 1-800-571-8191 are unverified (bot walls); Sani-Lav's site didn't answer. Regency is WebstaurantStore's own brand (717-392-7472).
- Sellers in the docs: WebstaurantStore, SupplyHouse, Home Depot, Zoro, Staples, Global Industrial.

### 4. Open questions
Whether the showers' supply may also feed the sinks (emergency fixtures usually kept apart); a deck eyewash on S2 needs a larger heater; drains and vents in the slab, or an existing wet wall.

### 5. Intake
1-3 sinks, hands only (no tools, sieves or spill debris), at a powder boundary; 3 emergency showers at 20 gpm each for 15 minutes.

### 6. Draft email
> **To:** a plumbing contractor **[to choose; quote at the building tour]**
> **Subject:** Quote: 3 emergency showers on tempered water (about 120 gal at 140 °F, 18 kW), 3 floor drains, 1-3 hand-wash sinks, Provo
>
> Hello, please quote a dedicated tempered-water heater and runs for three combination showers, three floor drains, and one to three hand-wash sinks with point-of-use heaters, for a slab-on-grade high bay, and the heater's and mixing valves' yearly service with its price. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/hand-wash-sinks.md` §8 ([Lucerne](https://www.webstaurantstore.com/american-standard-0355012-020-lucerne-21-1-4-x-18-1-4-white-vitreous-china-wall-mounted-lavatory-with-4-centers-and-wall-hanger/76A0355012020.html), [EAF-275](https://www.supplyhouse.com/Sloan-3335017-Optima-EAF-275-Solar-Powered-Deck-Mounted-Bathroom-Faucet-w-Integrated-Side-Mixer-Polished-Chrome), [Sani-Lav 5251](https://www.webstaurantstore.com/sani-lav-model-5251-with-flow-rate-of-0-5-gpm/484525105.html), [ES4](https://www.homedepot.com/p/Bosch-4-Gal-Mini-Tank-Electric-Water-Heater-ES-4/206393135), [LFUSG-B](https://zoro.com/watts-thermostatic-mixing-valve-38-lfusg-b-m3/i/G809112628), [enMotion](https://www.zoro.com/georgia-pacific-enmotion-automated-touchless-paper-towel-dispenser-gray-59460a/i/G0393863), [Saniswift](https://www.supplyhouse.com/Saniflo-021-Saniswift-Residential-Water-Pump-Grey)); `notes/point_of_use.md` §5-§6 ([Global Industrial sink](https://www.globalindustrial.com/p/stainless-steel-hands-free-wall-mount-sink-14-x-10-x-5-deep)).

---

## 36. Lab-safe fridge and break-room items: American Biotech Supply, Corepoint

### 1. What we'd buy
- **One lab-safe (flammable-material storage) under-counter fridge, about 5 cu ft:** American Biotech Supply **ABT-FRP-04** (**$2,349**) or Corepoint **White Diamond** (**$2,779**), both at Global Industrial. It holds lead-free solder paste at 3-8 °C and little else; it stands at x 200, y −9100 mm south of the fume hood, never in the powder room or a classified area. Two-part paste would remove the need.
- **Not needed:** an explosion-proof fridge (ABT-HC-ERP-14, $4,528 plus a $245 surcharge, Zoro): none on the market is rated for metal dust (Class II, Group E).
- **A temperature alarm:** the unit's own alarm contacts, or a Pico W and DS18B20 probe outside the cabinet (Adafruit, under $20) on the lab's MQTT.
- **Labels and signs:** Brady 45233 labels (section 27); "No eating or drinking in this area" signs, Lyle LCU5-0166-NA ($10.49, Zoro) or National Marker N306AB ($26.79, Staples): 3, one at each person door (exits W and E and the people's door), as the combined bill settles it (the doc had 1-2 at 3,000 ft², 2-3 at 6,000-10,000 ft²).
- **Break room** (outside the lab zone): a household top-freezer fridge, Vissani **MDTF18WH** ($449) to Whirlpool **WRT318FZDW** ($808) at Home Depot; a sink (a plumber's quote); a covered bin.
- In all about **$2,400-2,900** on the lab side.
- **Model check (2026-12-01):** **current:** American Biotech Supply's ABT-FRP-04 and ABT-HC-ERP-14, Corepoint's White Diamond Series, Whirlpool's WRT318FZDW (temporarily out of stock), and the Pico W and DS18B20 (both out of stock at Adafruit, not discontinued). **Unconfirmed:** the no-food signs (Zoro blocks).

### 2. Specs
5 cu ft, about 600 × 650 × 850 mm (*ours*), 115 V at about 1.2 A; seismic floor brackets (SDC D).

### 3. Contact
- **American Biotech Supply** and **Corepoint Scientific** are both brands of **Horizon Scientific** (Summerville, SC, a Standex business; verified: <https://horizonscientific.com/>, 2026-12-01). Their own sites are behind bot walls, so the line **843-821-8010** (option 1 sales, per snippets) and the Contact Sales forms <https://americanbiotechsupply.com/contact-us/> and <https://corepointscientific.com/contact/> are **unverified**. American Biotech Supply sells only through authorized distributors: ask which serves Utah, or buy through Global Industrial, which lists both.
- The temperature alarm's parts: **Adafruit** publishes no phone or sales email, only a log-in form (verified: <https://www.adafruit.com/contact_us>, 2026-12-01). The break-room fridge is retail (Home Depot; Whirlpool 1-866-698-2538). The no-food signs: **Lyle** `sales@lylesigns.com` (verified, 2026-12-01); National Marker is now part of AccuformNMC (800) 237-1001 (unverified).

### 4. Open questions
Alarm contacts on the ABT-FRP-04; the listing for flammable storage (UL); a seismic bracket kit; lead time.

### 5. Intake
One small fridge, no robot access, on the general floor; nothing flammable planned in it.

### 6. Draft email
> **To:** Horizon Scientific for American Biotech Supply (843-821-8010, unverified; Contact Sales form), for a Utah distributor; or Global Industrial
> **Subject:** Quote: ABT-FRP-04 under-counter flammable-storage fridge with alarm contacts, BYU
>
> Hello, please quote one ABT-FRP-04 with alarm contacts and seismic brackets, delivered to Provo, with the warranty and spares with prices. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/cold-storage-and-food.md` §5 ([ABT-FRP-04](https://www.globalindustrial.com/p/premier-undercounter-freestanding-flammable-storage-refrigerator-5-cu-ft-abt-frp-04), [White Diamond](https://www.globalindustrial.com/p/white-diamond-series-undercounter-flammable-storage-refrigerator-5-cu-ft), [ABT-HC-ERP-14](https://www.zoro.com/american-biotech-supply-refrigerator-explosion-proof-application-abt-hc-erp-14/i/G802485835/), [Pico W](https://www.adafruit.com/product/5526), [DS18B20](https://www.adafruit.com/product/381), [Lyle sign](https://www.zoro.com/lyle-notice-no-eating-or-drinking-in-this-area-14-in-w-x-10-in-h-aluminum-lcu5-0166-na14x10-lcu5-0166-na14x10/i/G9176636/), [WRT318FZDW](https://www.homedepot.com/p/Whirlpool-18-2-cu-ft-Top-Freezer-Refrigerator-in-White-WRT318FZDW/205730499)).

---

## 37. Egress, fire alarm, e-stops and emergency information: Lithonia, Bodine, Fire-Lite, Knox, Viking, AlarmRelay, Accuform, Schneider, Banner

### 1. What we'd buy
Counts are for 3,000 / 6,000 / 10,000 ft²; prices are listings seen in search results on 2026-12-01 unless marked.
- **Egress lighting:** Lithonia **LHQM LED** exit and emergency combos (2 / 2 / 3) and directional signs (2 / 4 / 6), $108-256 each; Bodine **BSL20** emergency drivers in about a third of the high bays (4 / 8 / 13), $212-375; 15 W battery wall packs outside each exit (2 / 2 / 3), about $93.
- **Fire alarm:** Fire-Lite **BG-12** pull stations (2 / 2 / 3, plus 0 / 1 / 2 at the powder-room doors), $35-48 ($95-146 addressable); Fire-Lite **CRF-300** relay modules for the robots, Shuttles, gas, lighting and dashboard (6 / 6 / 7), $52-97, **listed as discontinued by Honeywell**, so the contractor picks the equivalent; the system work at $1-7/ft² (about $3,000-70,000 by building, extending the shell's panel at the low end); monitoring from $29.95 a month (AlarmRelay).
- **For the fire department:** a Knox **3200** key box ($308-354, ordered through the fire department); NFPA 704 placards (Accuform, $89-91.69): 4 on #318's floor, outside exits W and E, at the people's door and on the clean side; the plant room's goes with PR #344's rooms (the combined bill; the docs had 2 / 4 / 5 and 3).
- **Information:** evacuation map holders (Accuform/Zoro Select DTA241, $82-110; 2 / 6 / 8), door card holders (HD Supply, 10 for $65.99), assembly point signs (Uline S-23490A, $28-32, 2), a Viking **K-1900W-2** E911 hotline phone ($198; a plain red phone about $40; 1 / 2 / 2).
- **Robots and the floor** (`notes/point_of_use.md` §5): five Schneider **XALK178FH7** e-stop stations ($108.13) on one network (safety relay and wiring $2,750, *ours*); Mighty Line 3 in yellow/black tape round the 13 docks (5 rolls at $153, Uline); a blue spot light on each MiR250 ($83.95, Global Industrial); AMR CROSSING and CAUTION AGVs signs ($18.50, $18.99, Creative Safety Supply).
- **Visitors:** a Banner **TL50GRQ** tour beacon ($106; about $250 with a key switch and wiring, *ours*).
- **Cameras** at the exits (Hanwha QNE-8011R $389, or Reolink RLC-520A $60) are `notes/security_cameras.md`'s; the network UPS is Vertiv's (`notes/ups.md`).
- **Totals (*ours*):** devices, signs, cameras and the UPS about $5,700-9,200 at 3,000 ft² and $9,400-16,800 at 10,000 ft²; the fire-alarm work $3,000-70,000.
- **Model check (2026-12-01):** **current:** the Lithonia LHQM, the Beyond LED wall pack, the Knox 3200, Viking's K-1900W-2, Schneider's XALK178FH7, Banner's TL50GRQ, the cameras, the floor and wall signs. **Discontinued, on Honeywell's own pages, with no successor:** the Fire-Lite **CRF-300** relay module and the **BG-12** pull stations (distributors still stock the BG-12LX, about $134); the fire-alarm contractor picks the equivalents. **Superseded:** Bodine's **BSL20, by the BSL20B** (the Zoro part BSL20B2UEK55C1I1 already is one). **Unconfirmed:** the Accuform placards and map holder, and HD Supply's card holder (both sites block).

### 2. Specs
90 min emergency light at 1 fc average (IBC §1008.3); pull stations within 5 ft of each exit, 42-48 in up (IFC §907.4.2); a multi-line phone system must dial 911 directly and send the location (47 CFR 9.16).

### 3. Contact
- **A fire-alarm contractor** in Utah County: **[to choose]**; none was looked up. It buys and fits the Fire-Lite parts.
- **Utah channels the makers' own locators name** (verified, 2026-12-01): Viking, **Graybar Orem, 24 S 1500 W, 801-919-2900**, and Graybar, ADI and Wesco in Salt Lake City; Bodine (Signify), agent **Stevens Sales Company, Salt Lake City, 801-487-8971**; Banner, distributor **Heitek Automation, Sandy, 801-618-0108**, with factory-direct sales from Parker, CO (720-648-6988).
- **Knox** (key box): ordered direct from <https://www.knoxbox.com/how-to-buy> after choosing the fire department for the address, which decides what is allowed; customer service 800-566-9269 (verified, 2026-12-01). Confirm with Provo Fire & Rescue; no Provo Knox page turned up.
- **Makers' lines** (verified, 2026-12-01): Fire-Lite (Honeywell) 203-484-7161 and a Contact Sales form, sold through distributors such as ADI and Wesco; AlarmRelay sales (800) 624-6866, `customerservice@alarmrelay.com`; Viking (715) 386-8861, `info@vikingelectronics.com`; Banner 1-888-373-6767; Bodine 1-888-263-4638, `BodineTech@Signify.com`; Schneider 888-778-2733 and a sales form; Beyond LED (866) 786-1117, `sales@beyondledtechnology.com`; Creative Safety Supply 1-866-777-1360, `info@creativesafetysupply.com`; Hanwha Vision 877-213-1222; Reolink +1 888-895-1558. **Unverified** (bot walls): Lithonia (Acuity) 1-800-705-7378, whose Utah agent looks to be JRC (snippet); HD Supply 1-877-694-4932; Accuform (800) 237-1001.
- Sellers in the docs: Home Depot, Zoro, 1000Bulbs, FireAlarm.com, Nassau National Cable, Uline (section 19), Standard Electric Supply, Steiner Electric.

### 4. Open questions
The CRF-300's current equivalent; the fire-alarm panel in the building's shell and what it can take; Kardex's fire-alarm input (section 1) and MiR Fleet's (section 4).

### 5. Intake
A 3,000-10,000 ft² high bay with two exits, two or thirteen Shuttles, two or three MiR250s, one person on the day shift.

### 6. Draft email
> **To:** a fire-alarm contractor in Utah County **[to choose]**
> **Subject:** Quote: pull stations, relay modules to robots and storage lifts, monitoring, in a 3,000-10,000 ft² lab, Provo
>
> Hello, please quote extending (or installing) a fire-alarm system with pull stations at two exits, six or seven relay modules (robots, storage lifts, gas, lighting), monitoring and yearly inspection, and the emergency lighting in our list. [name, email **[to confirm]**]

### 7. Sources (2026-12-01, search snippets as the docs mark)
`safety/egress-and-emergency-info.md` §10 ([LHQM](https://www.homedepot.com/p/Lithonia-Lighting-Contractor-Select-LHQM-120-Volt-277-Volt-Integrated-LED-White-Exit-Emergency-Combo-High-Output-with-9-6-Volt-Battery-LHQM-LED-R-HO-M6/205527663), [BSL20](https://www.zoro.com/bodine-led-emergency-driver-galvanized-stl-20-w-bsl20b2uek55c1i1/i/G510988710/), [BG-12](https://firealarm.com/series/bg-12-series-non-coded-manual-pull-stations/?add-to-cart=30553), [CRF-300](https://firealarm.com/product/fire-lite-crf-300/), [Safe and Sound](https://getsafeandsound.com/blog/commercial-fire-alarm-system-installation-cost/), [AlarmRelay](https://alarmrelay.com/monitoring/commercial/), [Knox 3200](https://crfr.com/_files/ugd/663325_244ccf264be64eba9afe03f562ed2bba.pdf), [K-1900W-2](https://nassaunationalcable.com/products/red-hot-line-wall-phone-vik-k-1900w-2), [704 placard](https://www.zoro.com/accuform-nfpa-safety-placard-15-in-diamond-15-in-zfd515pa/i/G711744504/)); `notes/point_of_use.md` §5 ([XALK178FH7](https://www.standardelectricsupply.com/2272000-Schneider-Electric-XALK178FH7)); `visitors.md` §8 ([TL50GRQ](https://steinerelectric.com/Catalog/SignalingAlarms-And-Security/Stack-Lights-And-Accessories/Assembled-Stack-Lights/Banner-Engineering-TL50GRQ-TL50-Indicator-Tower-Light24-VAC-18-30-VDC50-mm-DiaSurface-MountGreen-Red-Lens-495277)).

---

## 38. First aid, burn care, AED and hot-work blankets: Water-Jel, First Aid Only, ZOLL, Uline, Tillman, Auburn, Sheffield Pottery

### 1. What we'd buy
Counts: round 11, then with the EOS and Meltio cell.
- **Fire blankets** (wool, about 66 × 90 in, quick-release pouch), Uline **S-18904**, $110: **6**, on the posts at the rePowder, between the Shuttles, the Aconity, the DED, the EOS and a new post at the Meltio cell. `notes/point_of_use.md` §2.5 said "No fire blankets"; `fire-blanket-burn-kit.md` (later, #463) recommends them, for a person whose clothing is alight where no shower may stand; the combined bill settles on 6 (decision 5).
- **Hydrogel burn kits,** Water-Jel **86401** (small), $116.49: 6, on the same posts (with the Uline kit below, 7 burn kits). A **burn station** by the burn-cooling hand spray (section 22): First Aid Supplies Online **20 IND 01** ($253.93) and Water-Jel **86601** large kit ($236.49). Uline **H-4172** single-use burn kit ($56) on the powder area's clean-side board.
- **First aid** (OSHA 1910.151(b)): two First Aid Only **91376** Class B 50-person cabinets ($365.95, Global Industrial), with a First Voice Class B kit's laceration supplies ($88, Zoro) put in them. The combined bill (decision 6) dropped the **91338** 75-person cabinet at the burn station ($186.99, Webstaurant) and the separate kit.
- **AED:** a ZOLL **AED Plus** ($2,583.99, Quill), its alarmed wall cabinet with strobe ($476.20, Northern Safety) and a 3-way sign (Uline S-21990, $28).
- **Hot work:** four Tillman **594B68** 6 × 8 ft silica welding blankets ($101.83, Airgas), one Auburn **AS3600** pad ($114), two Tillman **6031068** 6 × 8 ft screens with frames ($175.87, Airgas); landing plates of Sheffield Pottery super-duty firebrick ($70.03 per 4 delivered; tray and stand about $150, *ours*): 4, behind the Aconity, behind the DED, at the EOS, and the rePowder's on its own bench (the combined bill, decision 5).
- **Not at a powder station:** Water-Jel's gel-soaked Fire Blanket Plus ($199.95, Darley) puts water on the scene.
- **Totals:** about $4,300-5,300 for round 11 and $5,400-6,400 with the scale-up (`fire-blanket-burn-kit.md` §7); spills, first aid and the AED about $6,400 in `notes/point_of_use.md` §5.
- **Model check (2026-12-01):** **current:** Uline's S-18904, H-4172 and S-21990; the Water-Jel kits 86401 and 86601; the burn station; First Aid Only's 91376 and 91338; ZOLL's AED Plus (8000-004007-01) and its cabinet; Tillman's 594B68 and 6031068; Auburn's AS3600 (out of stock); Sheffield Pottery's firebrick. **Renamed:** Water-Jel's **Fire Blanket Plus** is sold as **Waterjel First Responder Fire Blankets**. **Unconfirmed:** the First Voice kit. ANSI/ISEA Z308.1-2026 takes effect 2027-03-15 with the same burn items.

### 2. Specs
Fire blankets at least 1.2 × 1.8 m for a person (EN 1869:2019); gel dressings expire 5 years from manufacture; FM 4950 classes: pad (under the work), blanket (flat), curtain (vertical only).

### 3. Contact
- **ZOLL** (the AED): US customer service **800-348-9011**, `esales@zoll.com`, sales form <https://www.zoll.com/en-us/contact>; pads and batteries at <https://zollwebstore.com/> (verified, 2026-12-01). No sales-rep locator is published.
- **Tillman** (welding blankets and screens): **800-255-5480**, `customerservice@jtillman.com` (verified, 2026-12-01). Its locator's nearest dealers to Provo: **Linde Gas & Equipment, 1211 S Industrial Parkway, Provo, (801) 374-2556**; Norco, Orem, (801) 471-2478; Rocky Mountain Air Solutions, Orem, (801) 224-7495; and Airgas.
- **Water-Jel** now redirects to **Safeguard Medical**: 855-428-6074, `sales@safeguardmedical.com`; the Medi-First kits' packager is Medique Products, 800-634-7680. **First Aid Only** (Acme United): 800-835-2263, form only. **First Aid Supplies Online:** 1-800-874-8767, `customerservice@firstaidsuppliesonline.com`. **Sheffield Pottery:** 1-888-774-2529, form (all verified, 2026-12-01). **Auburn Manufacturing:** 800-264-6689 (unverified: auburnmfg.com answered 403).
- Uline (section 19) and Airgas (section 11) carry several; Webstaurant, Global Industrial, Quill, Northern Safety, Zoro and usmadesupply.com list the rest.

### 4. Open questions
The AED's pads and battery prices and dates; Z308.1-2026 refills. (Fire blankets and the first-aid cabinets are settled in the combined bill.)

### 5. Intake
6 posts at the hot stations (the rePowder, between the Shuttles, the Aconity, the DED, the EOS, the Meltio cell); one person on shift; no water at the powder stations.

### 6. Draft email
Order online (Uline, Webstaurant, Global Industrial, Quill, Airgas) with the part numbers above; no quote needed. Ask Airgas for the Tillman items with the gas order.

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/fire-blanket-burn-kit.md` §7 ([S-18904](https://www.uline.com/Product/Detail/S-18904/Fire-Protection/Fire-Blanket), [86401](https://www.webstaurantstore.com/medi-first-water-jel-small-9-piece-soft-sided-burn-kit/57786401.html), [20 IND 01](https://firstaidsuppliesonline.com/first-aid-products/burn-treatment/emergency-burn-kits/industrial-emergency-burn-care-kit/), [86601](https://www.webstaurantstore.com/medi-first-water-jel-large-13-piece-burn-kit/57786601.html), [91338](https://www.webstaurantstore.com/first-aid-only-91338-75-person-2-shelf-class-b-first-aid-cabinet/86691338.html), [594B68](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL594B68), [AS3600](https://usmadesupply.com/safety/hot-work-protection/usms-marketplace/products/welding-pad-36-oz-amorphous-silica-with-grommets), [6031068](https://www.airgas.com/product/Welding-Products/Welding-Support-Equipment/Blankets%2C-Curtains%2C-Pads-%26-Screens/p/TIL6031068), [firebrick](https://sheffield-pottery.com/products/super-duty-fire-brick-straights-2-5-4-pack-lvsdfs)); `notes/point_of_use.md` §5 ([91376](https://www.globalindustrial.com/p/fao-smartcompliance-large-metal-first-aid-cabinet-w-medications-ansi-b), [H-4172](https://www.uline.com/Product/Detail/H-4172/First-Aid/Uline-Burn-Kit-Single-Use), [AED Plus](https://www.quill.com/zoll-aed-plus-fully-automatic-defibrillator-8000-004007-01/cbs/55477662.html), [cabinet](https://www.northernsafety.com/Product/285753/ZOLL-AED-PlusStandard-Metal-Wall-Cabinet-with-Red-Strobe-Light)); `sharps-broken-glass.md` ([First Voice](https://www.zoro.com/first-voice-2021-ansi-standard-first-aid-kit-25-50-people-ansi-2021-class-b/i/G022631050/)).

---

## 39. Spill, sharps, PPE, gowning, visitor and sign supplies: Uline, Zoro, Flinn, New Pig, Ansul, Ampco, Uvex, Ansell, Portwest and others

### 1. What we'd buy
Catalogue items, ordered online with the part numbers; the CSV has a row for each.
- **Spills** (`notes/point_of_use.md` §5): New Pig **KIT311** HazMat drum kit ($419.99, snippet) with Ansul **Spill-X 78774** neutralizers ($812.15, Spill911); two metal-powder kits with an Ampco **S-43** scoop and **D-50** dustpan (about $430 a kit, snippet); Uline **S-6597** antistatic bags (1,000, $189); a Uline **S-18303** oil and coolant kit ($230); four dry-sand bins (Behrens 1211 can $37.99, Quikrete sand $9.99 a bag, Ampco **S-81FG** shovel $311.99: about $370 a bin).
- **Sharps and glass** (`sharps-broken-glass.md`): Flinn **AP8830** floor and **AP8829** benchtop Broken Glass boxes ($79-85, $59-65); Uline **H-839** blade banks ($16); Uline **S-7342** 1 gal unlined steel cans ($156 for 34), **S-7343** 1 qt cans, **S-7344** 5 gal pails ($24, for chips); A4 cut-resistant gloves (BDG $11.69 to Ansell 97-505 $28.55 a pair); Penn Tool chip hooks ($30-45). The kits themselves are $150-300 each (*ours*). About **$1,500** for round 11's floor, $600 more with the machining cell and receiving.
- **PPE and gowning** (`notes/point_of_use.md` §5, about $9,700): Uvex **Genesis S3200** glasses ($136 a box of 10), **Stealth S3960HS** goggles ($23), **Bionic S8510** face shields ($35.59); Ansell **Sol-Vex 37-175** gloves ($33 for 12 pairs) and **HyFlex 11-738** ($13.39); Uline nitrile gloves (50 boxes a year at $17); Chicago Protective **234-ZP** ZetexPlus gloves ($79.99); a Tempshield cryogen set ($632); an aluminized set (Tillman 8230 jacket, 993 gloves, NSA H58NLHG hood, $858); 8 Portwest **UFR21** FR and antistatic coveralls ($107; the lab's three Portwest AS10 coats are antistatic but not FR); Uline **H-1239** tacky mats (12 cartons a year, $89); Genius Lab Gear **Louis** coats ($87.95); Phillips Safety **KG5+ 9014** laser eyewear ($290) and its laser sign kit ($239); Uline coat racks, glasses and glove dispensers; a two-bottle eyewash station (about $100) and eyewash tags ($44).
- **Hearing:** a Howard Leight **LS-500** dispenser with a refill and two **Peltor Optime 105** earmuffs on the machining board ($462, Uline H-5103), and a dispenser at the rePowder ($270; refills $83 per 500 pairs) (`exposure-monitoring.md` §7).
- **Respirator storage** (`respiratory-protection.md` §6): a Durham **052-50** cabinet (about $180, snippet) or an Allegro **4500** case ($145); Allegro **2000** bags ($8.69) and an **4001** cleaning kit ($134).
- **Visitor station** (`visitors.md` §8, about $2,400 up front without the glazing): Uline **H-3736B/Y** stanchions (3 cartons, $357), **S-16870** yellow tape ($35), 24 **S-7022** Visitor Specs ($48), an **H-3572** dispenser ($182), 12 reusable coats (about $35 each), an **H-2515** coat rack ($335), an **H-8473** dispenser ($108), an **H-3009ST** bench ($170); Transforming Technologies shoe covers (section 32).
- **Signs:** EMERGENCY SHOWER/EYE WASH (Accuform MFSD550VA, $31.61, Airgas), SAFETY GLASSES REQUIRED (Uline S-9962A, $32), an ESD-area sign (about $30, custom), DO NOT USE WATER ON FIRES (MySafetySign S-1659, $19.67), the visitor route's 9 signs ($12-38 each, about $250).
- **Settled in the combined bill** (decision 10): `visitors.md`'s station at the people's door (24 Uline S-7022 visitor specs, 12 reusable coats, 150 pairs of conductive shoe covers) replaces `notes/point_of_use.md`'s 6 Uvex Ultra-spec 2001 OTG specs ($9.49) and its disposable polypropylene visitor coats (Uline S-10483, $39 a box), which charge up and melt.
- **Model check (2026-12-01):** **current:** New Pig's KIT311, Ansul's Spill-X 78774, Ampco's S-43, D-50 and S-81FG, Flinn's AP8830 and AP8829, the Uline parts (the H-8473 dispenser is now $114), the Uvex glasses, goggles and shield (now PIP's), Ansell's gloves (the Sol-Vex 37-175 is now sold as AlphaTec Solvex, same number), the Tillman and Chicago Protective heat gear, the Tempshield cryo gloves, Portwest's UFR21, Genius Lab Gear's coat, the hearing items, the Durham and Allegro respirator cabinets and kits, and Phillips Safety's laser eyewear and sign. **Renamed:** Behrens' 1211 can is stock number **1211K**. **Unconfirmed:** NSA's H58NLHG hood (its site blocks; Airgas sells the H58 family), and the custom signs and the bin, which have no part number.

### 2. Specs
Z87.1+ eyewear everywhere on the floor; D3 splash goggles for corrosives; ANSI/ISEA 105 A4 cut gloves; EN 1149-5 and ASTM F1506 for the coveralls.

### 3. Contact
- **Uline** (most items): `customer.service@uline.com`, 1-800-295-5510 (section 19).
- **Uvex and Howard Leight** have moved from Honeywell to **PIP Global Safety** (verified: <https://automation.honeywell.com/us/en/pip-hsp>, 2026-12-01); PIP's US site answered a bot check, so its +1 855 284 6800 is from a snippet. Three of those rows are bought at Uline anyway.
- **Makers' lines** (verified, 2026-12-01): Ansul (Johnson Controls) 800-862-6785, `portables.us@jci.com` (its distributor locator needs a search); Ampco Safety Tools 800-580-9835; Flinn Scientific 800-452-1261, `flinn@flinnsci.com` (partial: read in the site's own script); Ansell 800-800-0444; Phillips Safety 1-866-575-1307, `service@phillips-safety.com`; Chicago Protective Apparel (now on Mechanix Wear's B2B site) 847-674-7900, `sales@chicagoprotective.com`; Tempshield 1-800-680-2796 (no Utah dealer; McMaster-Carr carries it); National Safety Apparel 800-553-0672; Portwest US +1 844 992 0111, `customerservice@portwest.us`; Genius Lab Gear `orders@geniuslabgear.com`; Allegro 800-622-3530, whose Utah rep firm is **Shur-Sales and Marketing** (Englewood, CO); Durham Mfg 800-243-3774; Mighty Line 800-714-9980; ComplianceSigns 800-578-1245; MySafetySign (800) 952-1457; Penn Tool Co 800-526-4956, `quotes@penntoolco.com`; Behrens (800) 657-4939; Multicomp Pro via Newark 1 800 463 9275; Lyle (877) 898-5852.
- **Unverified** (2026-12-01): New Pig 1-855-493-4647, `hothogs@newpig.com` (its site is behind a bot wall); BDG has no maker site found, so buy it from the Zoro listing.
- Others in the docs: Zoro, Spill911, PK Safety, Fullsource, Global Industrial, Thermo Fisher, Tractor Supply.

### 4. Open questions
Academic pricing at Uline; whether BYU's stores carry the gloves and glasses; Flinn's Broken Glass boxes in bulk.

### 5. Intake
1-2 people on the day shift at round 11, 5-6 at ten a day; tours of 8-10 visitors.

### 6. Draft email
Order online with the part numbers (no quote needed); for Uline, call 1-800-295-5510 for an academic account.

### 7. Sources (prices read 2026-12-01 in the docs)
Every item is linked in its row of `notes/point_of_use.md` §5, `safety/sharps-broken-glass.md` "The bill", `safety/visitors.md` §8, `safety/respiratory-protection.md` §6 and `safety/exposure-monitoring.md` §7, and in `infrastructure.csv`.

---

## 40. Chemical inventory, SDS stations, labels and hood checks: ChemInventory, Quartzy, ChemicalSafety, SDS Manager, Compulocks, Zebra, Avery, Dwyer, TSI

### 1. What we'd buy
- **Inventory software** (or 3-6 weeks of the lab's own, extending the jar store and MongoDB): ChemInventory (free to $99 a year), Quartzy Academia ($50 a month), ChemicalSafety ($1,099 a year with barcode labels) or eLabFTW (free, self-hosted).
- **An SDS service:** SDS Manager (free to 200 SDSs), ChemicalSafety ($699 a year for 1,000) or VelocityEHS (by quote).
- **SDS stations:** a Compulocks **Apex** lockable tablet enclosure ($114.99, CDW) and a tablet (about $350): about **$465** each, 1 at 3,000 ft², 3 at 6,000-10,000 ft². A Uline **S-15383** SDS center ($86) for the printed set.
- **Labels:** the packaging station's Primera LX500c already prints GHS pictograms on jar labels (section 17; $64 for 750 labels, `notes/colour_bom.md`). For bottles, racks and cylinders, a **Zebra ZD421t** ($723.94, CDW) with Z-Ultimate 3000T polyester labels ($525.99 for 16,560), or a Brady M611 ($1,089.99, section 27); Avery **60505** GHS labels ($83.76 for 500).
- **Hoods:** an airflow monitor on the fume hood, and on the ICP-MS and BN coating hoods only if they are built (the combined bill cut the doc's 3 to 1 now), usually a factory option (section 12); as a retrofit a Dwyer **670** ($1,205, Alpha Controls). A TSI **VelociCalc 9545-A** thermoanemometer ($1,768.50; Alnor AVM440-A $1,769) for quarterly checks. Certification: ASHRAE 110 as installed, then $200-500 a hood a year (one vendor's figure, not verified) on 2 hoods now, the fume hood and tray M's ductless hood (about $400-1,000, *ours*; the doc's $800-2,000 was for 4).
- **Model check (2026-12-01):** **current:** ChemInventory, ChemicalSafety, Quartzy Academia, eLabFTW, SDS Manager's free plan and VelocityEHS (by quote); the Compulocks Apex enclosure (209APXB); Uline's S-15383; Zebra's ZD421t (ZD4A042-301E00EZ); Avery's 60505; Dwyer's 670; TSI's VelociCalc 9545-A ($1,768.50 at TruTech). **Unconfirmed:** the Alnor AVM440-A (no TSI page found, and not on TSI's discontinued list).

### 2. Specs
SDSs readily accessible on every shift (1910.1200(g)(8)); stations cache the library and run on the UPS; polyester labels that survive IPA and dilute acids.

### 3. Contact
- **Inventory and SDS software** (verified, 2026-12-01): **ChemicalSafety** sales +1 (510) 594-1000, `sales@chemicalsafety.com`; **Quartzy** 855-782-7899, `sales@quartzy.com`; **SDS Manager** +1 252 370 9657, `support_en@mail.sdsmanager.com`; **VelocityEHS** 1.866.919.7922 and a demo form; **ChemInventory** `support@antipodes.dev`; **eLabFTW** (Deltablot) `contact@deltablot.email`.
- **Compulocks:** `sales@compulocks.com` (in its own 2026 US catalogue), 1.562.600.9721 (partial: the phones from a snippet, 2026-12-01); also through CDW.
- **TSI (Alnor)**, for the thermoanemometer: 800-680-1220, form <https://tsi.com/contact-us/>; TSI's locator for the 9545-A at Provo returns **TruTech Tools** (Mogadore, OH, +1 888-224-3437, `support@trutechtools.com`) (verified, 2026-12-01). **Dwyer** (DwyerOmega): 1-800-872-9141 (unverified: dwyeromega.com answered 403); Alpha Controls lists the 670. **Avery:** (800) 462-8379 (verified, 2026-12-01).
- A hood certifier: **[to choose]**. Zebra: section 18. Primera: section 17.

### 4. Open questions
Offline caching and kiosk mode on the tablets; label printing from Python (ZPL, section 18); the hood monitors' alarm outputs to the dashboard.

### 5. Intake
About 14 SOPs, a few dozen chemicals, 581+ powder jars, 1-3 entrances, 3 ducted hoods and 1 ductless.

### 6. Draft email
> **To:** ChemicalSafety (`sales@chemicalsafety.com`) and SDS Manager (`support_en@mail.sdsmanager.com`); Compulocks (`sales@compulocks.com`) or CDW for the kiosks and the printer
> **Subject:** Quote: chemical inventory and SDS service for a university lab; 3 tablet kiosks; a ZD421t with polyester labels
>
> Hello, please quote an inventory with barcode labels and an SDS library for about 50 products and 600 containers, academic price. [name, email **[to confirm]**]

### 7. Sources (prices read 2026-12-01 in the docs)
`safety/chemical-hygiene-plan.md` §9: [ChemInventory](https://www.cheminventory.net/pricing/), [Quartzy](https://www.quartzy.com/pricing), [ChemicalSafety](https://chemicalsafety.com/pricing/), [eLabFTW](https://www.elabftw.net/), [SDS Manager](https://sdsmanager.com/pricing/), [ChemicalSafety SDS](https://chemicalsafety.com/sds-pricing/), [VelocityEHS](https://www.ehs.com/pricing/), [Compulocks Apex](https://www.cdw.com/product/ipad-10th-11th-a16-gen-apex-enclosure-wall-mount-black/8500115), [S-15383](https://www.uline.com/Product/Detail/S-15383/Safety-Compliance/SDS-Compliance-Center), [ZD421t](https://www.cdw.com/product/zebra-zd421-203dpi-thermal-transfer-desktop-printer/6480133), [Avery 60505](https://www.avery.com/products/labels/60505), [Dwyer 670](https://usa.alphacontrols.com/products/670-fume-hood-monitor), [VelociCalc 9545-A](https://trutechtools.com/tsi-9545a-velocicalc-air-velocity-meter/), [Alnor AVM440-A](https://www.globaltestsupply.com/product/alnor-avm440-a-velometer-thermal-anemometer-articulated-probe-humidity).

---

## 41. Services: exposure assessment, lab analyses, medical surveillance, training (services, not purchases)

### 1. What we'd use
- **A baseline exposure assessment by a CIH** (respirable and inhalable dust, ten metals, wipes, IPA, and a noise survey): about **$25,000**, or about **$14,000** if the university's own hygienist does it and only analyses and the DustTrak rental are paid. The CIH's 80 h at federal ceiling rates ($129/h industrial hygienist, $144/h CIH) is $10,000-11,500. UOSH's consultation is free for employers of up to 250. After the baseline, $1,500-4,000 a year (round 11).
- **Analyses at an AIHA-accredited lab:** WOHL's 2026 fee schedule, $30 a filter weighed and $95 for ten metals: about $9,000 at the first visit (60 filters), $3,750 at the follow-up.
- **Medical surveillance:** online respirator evaluations ($17-22 at RespiratorTest; $25-29 at 3M RespExam, section 29); fit tests at a Utah clinic $50-150 per mask model; spirometry $35-75; audiograms only if anyone reaches 85 dBA ($30-75, $25-60 in a van) (BlueHive's Utah listings); urinary nickel only if the air calls for it (about $103, Quest via FindLabTest).
- **Training:** Red Cross Adult First Aid/CPR/AED, blended, $102-107 (2 people, every 2 years); NFPA 70E for qualified persons, $40-295 a seat (OSHAcampus, Brainfiller; 2-3 people, every 3 years); lockout courses $29-99 a seat (Lion OSH 270) and OSHA 7115 for the program lead ($275-305, snippets); MEWP and fall-protection training (section 33). A commercial written respiratory program is $250 (undated) if neither university's program applies.
- **Model check:** n/a (services).

### 2. Published
As above; every figure is from a public page read on 2026-12-01 (search snippets where marked in the docs).

### 3. Contact
- **BYU Risk Management and Safety**, RMB, 795 N. 500 E., Provo: main line 801-422-4468, Industrial Hygiene Office 801-422-4897, `risk_mgmt@byu.edu` (unverified: risk.byu.edu answered 403, so these come from a snippet of its contact page, 2026-12-01). A snippet also says the College of Engineering has its own health and safety office.
- **A CIH:** **[to choose]**, through AIHA's consultants directory, <https://www.aiha.org/consultants-directory> (verified, 2026-12-01).
- **WOHL** (Wisconsin Occupational Health Laboratory): **800-446-0403**, `WOHLservice@slh.wisc.edu`, media orders <https://www.slh.wisc.edu/occupational/wohl/customer-service/> (verified, 2026-12-01).
- **Clinics:** **Intermountain Health WorkMed, Orem**, 830 North 980 West, **(801) 724-4000**, and Springville (801) 491-6400; there is no Provo WorkMed (verified, 2026-12-01). BlueHive lists three Orem fit-test providers ((260) 217-5328). **RespiratorTest:** 1-866-898-0484, `sales@respiratortest.com`. **Quest** via FindLabTest, `support@findlabtest.com`.
- **Training:** American Red Cross workplace training 1-800-567-1487, `support@redcrosstraining.org` (classes by ZIP; groups of 8 or more); the **Mountain West OSHA Education Center**, Salt Lake City (Rocky Mountain Center for Occupational and Environmental Health), 801-581-4055, for OSHA 7115; Lion Technology (888) 546-6511; OSHAcampus (360training) 888.360.8764; Brainfiller 800-874-8883 (all verified, 2026-12-01).

### 4. Open questions
Whether BYU EHS or the U's EHS does the baseline and pays for evaluations and fit tests; WOHL's turnaround and media, and its digestion recovery for every element ordered (`safety/README.md`, "Questions", 2026-12-01, "For vendors" 4); clinics near the building.

### 5. Intake
1-2 workers at round 11 (5-6 at ten a day), aluminium, copper-nickel and nickel-aluminium bronze powders, IPA, a lathe and an atomizer for noise.

### 6. Draft email
> **To:** BYU Risk Management and Safety's Industrial Hygiene Office (801-422-4897, `risk_mgmt@byu.edu`; unverified), or a CIH from AIHA's directory **[to choose]**
> **Subject:** Baseline exposure and noise assessment for a metal-powder lab: design review, commissioning and a follow-up
>
> Hello, we would like a baseline assessment (respirable and inhalable dust, ten metals, wipes, IPA, a noise map and a dosimeter) at design review, at commissioning and 3-6 months later. Please quote your time and the analyses. [name, email **[to confirm]**]

### 7. Sources (2026-12-01)
`safety/exposure-monitoring.md` §3, §5 and §7 ([GSA CALC](https://api.gsa.gov/acquisition/calc/v3/api/ceilingrates/?keyword=industrial%20hygienist), [WOHL fee schedule](https://www.slh.wisc.edu/wp-content/uploads/2026/11/2026-Fee-Schedule.pdf), [RespiratorTest](https://respiratortest.com/online-respirator-medical-evaluation), [BlueHive](https://www.bluehive.com/provider/intermountain-health-murray-workmed), [FindLabTest](https://www.findlabtest.com/lab-test/heavy-metal-testing/nickel-random-urine-quest-5215)); `respiratory-protection.md` §6 ([BlueHive fit testing](https://bluehive.com/states/utah/services/respirator-fit-testing/)); `fire-blanket-burn-kit.md` §7 ([Red Cross](https://www.redcross.org/take-a-class/classes/adult-first-aid%2Fcpr%2Faed-bl/LP-00016200.html)); `electrical-safety.md` §9 ([OSHAcampus](https://www.360training.com/osha-campus/NFPA-70E), [Brainfiller](https://brainfiller.com/classes/2024-nfpa-70e-changes-refresher-training-qualified-worker/)); `lockout-tagout.md` §8 ([Lion OSH 270](https://lion.com/OSH270)).

---

## Superseded or discontinued (model check, 2026-11-07; the safety sections 22-41, 2026-12-01)

Every planned product was checked against the maker's pages, or distributors and search results where the maker's site blocked the runner. Everything not listed here is **current**; each section's "Model check" line has the detail. The powder jars and cans (section 20) have no part numbers yet, so there was nothing to check.

| Item | Modelled | Status | Successor | Source |
|---|---|---|---|---|
| Arm (§4) | UR10e | renamed UR12e | UR12e: 12.5 kg, 1300 mm, 33.5 kg arm; since September 2026 on Gen 7 (CB7 controller, PolyScope X); new g-Series arms (UR17g-1300) beside it | [Automation World, 2025-06-05](https://www.automationworld.com/factory/robotics/article/55293382/universal-robots-unveils-latest-cobot-tech-in-collaboration-with-nvidia); [UR12e](https://www.universal-robots.com/products/ur12e/) |
| Ducted hood (§12) | Protector XStream 4 ft (9840400-03) | superseded | catalog 110410000, same name; same 1219 × 958 mm footprint per distributors; other changes not stated | [Labconco](https://labconco.com/product/4-protector-xstream-laboratory-hood/791) |
| Wrist camera (§6) | RealSense D405 | maker changed | none: RealSense, Inc. (spun out of Intel, July 2025) still sells the D405 | [realsenseai.com](https://realsenseai.com/products/stereo-depth-camera-d405/) |
| Lithium UPS (§8) | APC Smart-UPS Ultra, 1.5 kVA 2U | unconfirmed | none found at 1.5 kVA 2U; an Ultra at 2,200 VA 1U, or the 3U SMTL1500RM3UC | [Schneider](https://shop.se.com/pro/us/en/product/apc-smart-ups-ultra-on-line-2200va-lithium-ion-rack-tower-1u-120v-5x-5-20r-1x-l5-20r-nema-outlets-smartconnect-extended-runtime-w-rail-kit/) |
| Ductless hood (§13) | Sentry Air SS-224-DCH | unconfirmed | Sentry's page shows no model numbers; ask | [sentryair.com](https://www.sentryair.com/ductless-fume-hood.htm) |
| ICP-MS (§21, service) | Agilent 8900 | current (service) | Agilent 9500 ICP-QQQ launched 2026-05-22; Agilent material calls it an addition, not an 8900 replacement | [Agilent](https://www.investor.agilent.com/news-and-events/news/news-details/2026/Agilent-Unveils-the-9500-ICP-MS-Redefining-Trace-Element-Analysis/default.aspx) |
| Shower mixing valve (§22; safety batch, 2026-12-01) | Guardian G3800LF | discontinued | Guardian G6040 | `notes/safety.md` ([spec sheet](https://res.cloudinary.com/consolidated-supply/resource/raw/guardian_g3800_specification_sheet.pdf)) |
| Fire-alarm relay module (§37; safety batch) | Fire-Lite CRF-300 | discontinued (Honeywell lists it so) | none named; the contractor picks the equivalent | [FireAlarm.com](https://firealarm.com/product/fire-lite-crf-300/) |
| Aspirating hydrogen detection (§25; safety batch) | Honeywell VESDA ECO | discontinued | VESDA Sensepoint XCL with an H₂ cartridge (XCL-LB-H2) | [Honeywell](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor) (snippet) |
| Stainless powder container (§32; safety batch) | GW Kent ST-1513 | out of stock; $206.99 on its page (2026-12-01) | none named | [GW Kent](https://www.gwkent.com/pharmaceutical-container-1513.html) |
| Self-contained eyewash (§22; contacts pass, 2026-12-01) | Honeywell Pure Flow 1000 | maker changed | PIP's Fendall Pure Flow 1000 | [PIP](https://campaign.pipglobal.com/fendall-pure-flow-1000) |
| Leak detection (§25; contacts pass) | RLE Technologies LD310, SC-50 | maker changed | RLE merged with Cellwatch and trades as Parameter; the products weren't re-checked | [Parameter](https://parameter-tech.com/rle/) |
| Calibration gas (§25; contacts pass) | Portagas | maker changed | Linde Direct's Portagreen line | [Linde Direct](https://www.lindedirect.com/specialty-gas-electronic-solutions/portagreen-cylinders) |
| Gas-detection controller, horns, H₂ detector (§25; contacts pass) | Macurco DVP-120M, HS-A, HD-11 | maker changed | Macurco is now a DwyerOmega brand; the products weren't re-checked | [Macurco](https://macurco.com/contact/) |
| PAPR (§29; contacts pass) | 3M Versaflo TR-800 | advisory (search snippet) | some blowers made September 2024 to April 2025 may not meet their intrinsic-safety rating: ask 3M which units are affected | [3M advisory](https://www.3m.com/3M/en_US/worker-health-safety-us/safety-resources-training-news/safety-news/ppe-notifications-and-advisories/versaflotr800-replace/) (403 to the runner) |
| Cylinder manifolds (§34; contacts pass) | Matheson SwitchPro | maker renamed | Nippon Sanso Matheson; the products weren't re-checked | [Nippon Sanso Matheson](https://us.nipponsanso.com/contact-us/) |
| Burn dressings (§38; contacts pass) | Water-Jel | maker changed | Safeguard Medical (waterjel.com redirects there) | [Safeguard Medical](https://safeguardmedical.com/pages/contact) |
| Glasses, goggles, earplugs (§39; contacts pass) | Uvex, Howard Leight (Honeywell) | maker changed | PIP Global Safety | [Honeywell](https://automation.honeywell.com/us/en/pip-hsp) |
| Aspirating hydrogen detection (§25; model check, 2026-12-01) | VESDA Sensepoint XCL, XCL-LB-H2 cartridge | discontinued (Honeywell's own pages) | none named: the aspirating option needs another product | [Honeywell](https://buildings.honeywell.com/gb/en/products/by-category/sensors/air-quality-sensors/vesda-sensepoint-xcl-xrl-replacement-h2-gas-sensor) |
| Hydrogen detector at the forming-gas cylinder (§25; model check) | Macurco HD-11 | superseded | GD-6, or the hydrogen-specific HD-6 | [Macurco](https://macurco.com/) |
| Voltage tester (§28; model check) | Fluke T6-1000 | superseded (Fluke's own page) | T6-1000 PRO, $391.99 | [Fluke](https://www.fluke.com/en-us/product/electrical-testing/basic-testers/fluke-t6-1000) |
| Wet dust collector (§31; model check) | Diversitech Typhoon WX-1200 | discontinued (inferred: gone from Diversitech's range, sold out at resellers) | none at 1,200 cfm; the smallest Typhoon is the WX-3000. Ruwac USA's MX200 / MX360EX are the other route | [Diversitech](https://www.diversitech-air.com/products/wet-dust-collectors) |
| Balance ionizer (§32; model check) | A&D AD-1683 | superseded, softly (still sold) | AD-1683A | [A&D](https://aandd.jp/products/peripheral/ad1683a.html) |
| Conductive shoe covers (§32; model check) | Transforming Technologies SC1207C | renamed | SC1207C-CA300 (150 pairs) or SC1207C-PK | [Transforming Technologies](https://transforming-technologies.com/) |
| Hand sink, smaller option (§35; model check) | Regency 600HS17KO | renamed | 600HS17KOC, $286.99 | [WebstaurantStore](https://www.webstaurantstore.com/) |
| Sink mixing valve (§35; model check) | Watts LFUSG-B M2 | superseded (Watts) | LFUSG-B M3 (0204152) | [Watts](https://www.watts.com/products/plumbing-flow-control-solutions/mixing-valves/lavatory-mixing-valves/lfusg-b) |
| Emergency LED driver (§37; model check) | Bodine BSL20 | superseded (snippet of Signify's page) | BSL20B | [Signify](https://www.signify.com/en-us/brands/bodine) |
| Manual pull station (§37; model check) | Fire-Lite BG-12 / BG-12LX | discontinued (Honeywell's own pages; distributors still stock it) | none named; the fire-alarm contractor picks one | [Honeywell](https://buildings.honeywell.com/us/en/products/by-category/fire-life-safety/manual-call-points-pull-stations-and-panic-buttons) |
| Gel fire blanket (§38; model check) | Water-Jel Fire Blanket Plus | renamed | Waterjel First Responder Fire Blankets (Safeguard Medical) | [Safeguard Medical](https://safeguardmedical.com/collections/burn-management) |
| Sand bin can (§39; model check) | Behrens 1211 | renamed | 1211K | [Behrens](https://www.behrens.com/product/20-gallon-galvanized-steel-trash-can/) |

---

## Gaps (contacts, second pass, 2026-11-07)

**Confirmed from the vendor's own page:** Kardex (Westbrook ME address and the form; no Utah dealer), Hoj Innovations (Salt Lake City), Pacific Integrated and Associated (Modula dealers), Universal Robots USA, MiR global email, Hartfiel (MiR in Utah), Robotiq phone, RealSense contact form and store, Airgas (Salt Lake City, corrected), Linde national lines, Labconco (Utah rep), Sentry Air, Plas-Labs, PiShop.us, PiKVM buy and support pages, Primera, Zebra forms, Uline (phone; no Utah site), Qorpak, Berlin Packaging, BYU Spectroscopic Facility.

**Still open (unverified), most important first:**
1. **Modula** Utah dealer: the email and phones are now **verified** (third pass, headed Chromium on the stream-cam Pi, past the Cloudflare challenge), but the dealer is assigned from a ZIP code; the dealer map has no Mountain West pin (nearest: Storage Equipment Systems, Inc., Arizona). Ask Modula, or use Pacific Integrated (Arizona and California offices).
2. **Kardex phone** (800-639-5805 is from 2013-2018 press releases) and whether **Hoj** is a Kardex dealer for the Shuttle VLM: ask both; Kardex names no Utah dealer.
3. **Stäubli**: the Windsor, CA address and number are now **verified** on Stäubli's own page (third pass, headed Chromium on the Pi); still no Mountain West distributor and no sales email.
4. **Vertiv** (section 8, added 2026-12-01): no sales email is published; its sales search and partner locator need JavaScript, so no Utah partner is named. **Eaton** presales address and phone: eaton.com pages list none (the 5PX1500RTNG2 page, read in headed Chromium on the Pi in the third pass, has only "Contact me" and "How to buy" buttons); the figures are from a search result of the Eaton-hosted product page.
5. **Parker Balston** (403 everywhere, and Akamai "Access Denied" even to headed Chromium on the Pi in the third pass): the 800-343-4048 and `balstontechsupport@parker.com` come from a search report of Parker's own PDF; no Utah distributor.
6. **Norco** and **Linde** Utah branch phones; Utah-based **UR** and **MiR** integrators (partner locators are script-driven); Cross Company and Hartfiel Colorado addresses.
7. **MBraun**, **Terra Universal**, **Inert Technology**, **Vigor Tech USA**: no contact page was readable.
8. **Robotiq Utah distributor** and **Raspberry Pi** reseller page (403); Adafruit sales route; **VWR**; an **ESD rack supplier** is not yet named.
9. BYU's tax-exempt status for these purchases: BYU Financial Services describes a Utah charitable exemption certificate and a TC-73 seller contract (<https://finserve.byu.edu/sales-tax-faqs>); BYU Purchasing is to confirm.

**Added this pass:** Hoj Innovations (Utah Kardex-line integrator), Pacific Integrated and Associated (Modula), Plas-Labs and Qorpak/Berlin (named contacts), PiKVM's official resellers, Airgas dry-ice site correction, Uline's nearest warehouses.

**Safety batch (2026-12-01, sections 22-41):** the hand-off left every maker **to find**; the contacts were then looked up on the makers' own pages and locators the same day. Of the 267 rows, **169 are verified, 49 partial and 49 unverified** (9 of the unverified are contractors **to choose**). Most items are catalogue goods ordered online; the ones that need a person and a quote are the Guardian showers and valves (with a plumbing contractor for the tempered water), PureAire, the hydrogen-detection distributor, the wet collector (Diversitech or Ruwac) and the Fike valve, the arc-flash engineer and the electrical fit-out, a fire-alarm contractor, the lift rental, the extinguisher service (Associated Fire Protection, whose Utah office is in Murray, named by the College's industrial hygienist) and a CIH.

- **Utah or nearby, from the makers' own locators:** Associated Fire Protection, Murray (an Amerex distributor); ACI's distributors in Salt Lake City; Linde's Provo store (calibration gas, and Tillman's nearest dealer); ESAB/Victor dealers in Orem, Spanish Fork, American Fork and Pleasant Grove; Sunbelt Rentals Provo, and Wheeler Machinery in Lindon through DOZR; Fall Protect in Heber City; RAECO Rents in South Salt Lake; Graybar Orem (Viking); Stevens Sales (Bodine) and RKR (American Standard) in Salt Lake City; Heitek in Sandy (Banner); Mechanical Products NSW in Midvale (Bosch); Intermountain WorkMed in Orem; the Mountain West OSHA Education Center in Salt Lake City.
- **Still unverified, because the site answered 403 or a bot check (2026-12-01):** Desco, SCS and Statguard (all Desco Industries), 3M, Brady, Littelfuse, Altech, ARO, Accuform, New Pig, Dwyer, Auburn, Extech, Georgia-Pacific, Saniflo, Lithonia, HD Supply, American Biotech Supply and Corepoint, Global Industrial, BYU Risk Management and Safety, and PIP's US site. Their numbers come from snippets or directories: recheck from a normal browser before sending.
- **Locators not read:** Justrite's (behind Cloudflare), Amerex's (it wants a name and email first), and those that build their lists by script (Leviton, Schneider, Fluke, STI, Watts, Sloan, Honeywell gas detection, Master Lock, Bilco, Conductix). Guardian, PureAire and CTI sell factory-direct; AirGradient publishes no sales email or phone.
- **To choose, not looked up:** the plumbing and fire-alarm contractors, the arc-flash engineer and the electrical fit-out, a hood certifier, an ESD-floor installer and a CIH.

**No price was found** for: the Ruwac NA 35, the Fike/RICO Ventex ESI DN100 valve (a float valve, not a flap valve), the A&D AD-1683 ionizer, the VESDA Sensepoint XCL (quote only), the restrictive flow orifice, a Meltric plug for 32 A, a metal scoop for the Super D pails, and the transformers and panelboards.

**The 9.15 m Shuttles (2026-12-01).** Sections 1-3 now quote the model's height, 9,150 mm in a 36 ft high bay, as the
safety sections already did. 3,950 mm is kept only where a line is about the earlier rounds or the April 2026 quotes.
What neither maker publishes for that height:
- **A price,** beyond Kardex's "$6,000 - $8,000 per vertical foot, as a starting point".
- **The floor and installation:** a slab specification, the unit's weight at that height, and how the units are
  shipped and erected under a roof.
- **Changing the height later:** the procedure, cost and downtime of raising or lowering a unit.
- **Speed:** the delivery time from the top of a 30 ft column.

Kardex's question 17 and Modula's question 10 ask for them.
