# The lab's answers to the questions every vendor asks

Every sales team asks the same questions before it will give a budgetary quote: who is buying, where it goes, what
it has to do, how many and how fast, what utilities are there, when and how it will be bought, and who services it.
This page answers them once for the whole vertical cloud lab, so each vendor file (`infrastructure.md`,
`characterization.md`, `production.md`) only has to answer what is specific to that product.

Facts come from the model on PR #318 (`vertical-lab/README.md`, `notes/`). **[to confirm]** marks anything only the lab can
answer (a room, a date, a budget, an account). Those need filling in before an email goes out. Nothing here is a
commitment to buy.

## Who

| Question | Answer |
|---|---|
| Organisation | Brigham Young University (BYU), Provo, Utah, USA: Department of Mechanical Engineering |
| Group | BYU Vertical Cloud Lab ([github.com/vertical-cloud-lab](https://github.com/vertical-cloud-lab)) |
| Principal investigator | Sterling G. Baird, BYU Mechanical Engineering (also Acceleration Consortium, University of Toronto) |
| Contact for the quote | **[to confirm: name, email, phone]** |
| End users | Graduate and undergraduate researchers. The robots load most instruments; people load the atomizer's crucible and do the maintenance |
| Purchasing | BYU Purchasing, by purchase order **[to confirm: buyer, quote address, W-9 / tax-exemption certificate on request]** |

## What it is for

A self-driving laboratory for metal alloy development: the "digital alloy lab". New compositions are melted and
atomized into powder, sieved, printed by laser powder bed fusion, cut, heat treated, tensile tested, sectioned,
mounted and polished, then characterized. The loop runs largely unattended.

- **Instruments sit on the trays of two vertical lift modules,** each 9,150 mm (30 ft) tall (Kardex Shuttle XP 500,
  sold now as the Shuttle 250/500; 2450 × 864 mm trays). There are 18 trays to start: 12 powered instrument trays and
  six passive stores. The columns have room for about 48. The model drew the units 3,950 mm tall until round 14
  (2026-11-20).
- **The VLM brings a tray to its opening.** A mobile manipulator (a UR10e on a MiR250, with a Robotiq 2F-85 gripper
  and a RealSense D405 wrist camera) then loads or unloads the instrument on it.
- **Large machines stand on the floor:** the atomizer, LPBF printer, wire EDM, tensile frame, depowdering, sieving
  cell and fume hood.
- **Materials:** Al alloys (Al-Si, AlSi10Mg, Al 4047, Al 6063), Cu alloys (Cu-Ni) and nickel-aluminium bronze.
  - **Powders:** atomized in the lab, 20-63 µm for LPBF and 45-105 µm for DED. Al fines are treated as combustible
    metal dust (NFPA 484).
  - **Solids:** printed coupons, E8 subsize and miniature tensile bars, 1.5 in metallographic mounts.
- **No HF anywhere** in the workflow. ICP-MS goes to the BYU Spectroscopic Facility.

## How many and how fast

The year-1 figures come from the lab's own schedule model (`out/timelapse_model.json`, round 8). They are planning
numbers, not commitments; the round-10 maintenance model (`out/upkeep_model.json`) revises them.

| Per year (model) | |
|---|---|
| Atomizer runs | about 700 (three a weekday, staffed) |
| Alloys atomized / printed and fully tested | about 378 / 324 |
| Tensile tests | about 1,420 (room temperature and up to 200 °C) |
| SEM images | about 7,000 |
| XRD, XRF and laser-diffraction measurements | about 380 each |
| Powder made | about 170 kg |

Most instruments are wanted as **one unit**. The VLMs, mobile manipulators and grippers are wanted as **two**. What
goes on every powered tray is wanted for the **12 powered trays**; the six passive stores carry none. That is 12 UPSs
in three sizes (`infrastructure.md` section 8); 12 tray couplings with 14 docks, one in each slot a powered tray uses
and one in each Shuttle's bay (section 7); and 28 stream cameras, 24 on the trays and 2 in each bay (section 15).
Quantities are in each vendor's section.

## Automation: what we need from an instrument

Ranked from must to nice. Each vendor section asks which apply.

1. **Remote start and stop, and a status read-back,** over Ethernet or RS-232 (an API, SDK, OPC UA, Modbus or a
   documented command set), or at least digital I/O. A workflow scheduler drives everything.
2. **A sample position a robot can reach:** from the front or top, with a gripper 85 mm wide and fingers
   127-138 mm across the knuckles.
3. **Doors and lids that open on command,** or that a robot can open. Otherwise we add our own actuators, and we need
   to know whether that voids the warranty.
4. **Data export** in an open format, with timestamps.
5. **Unattended operation:** interlocks that fail safe, error states the software can read, and no pop-up dialogs
   needing a click.

## Site and utilities

| Question | Answer |
|---|---|
| Building, room, floor | **[to confirm]**, BYU campus, Provo, UT 84602, or a leased high bay nearby. The 36 ft buildings PR #344 found for 9.15 m Shuttles are in Springville, Bluffdale and Herriman |
| Ceiling height | **A 36 ft (10.97 m) clear high bay,** 3,000-10,000 ft² of floor, as the safety plan (`vertical-lab/safety/`, 2026-12-01) assumes. The VLMs are 9,150 mm (30 ft) tall, so the room must be at least 9,170 mm (Kardex: the unit's height plus 20 mm). They need 31.5 ft to the sprinkler deflectors under NFPA 13's 18 in, or 33.0 ft under ESFR's 36 in (`notes/kardex_height.md`). Under 36 ft that leaves 1.82 m (6.0 ft) over a unit. Roof work is done from a rented 32 ft scissor lift. A 32 ft building takes the units only without ESFR: under ESFR the tallest is 8,750 mm. 10.5 m units are only PR #344's 13-unit array. Until round 14 (2026-11-20) the model drew 3,950 mm units, under the 13 ft (3,962 mm) in issue #53, and the April 2026 quotes were for units under 13 ft **[to confirm the building]** |
| Floor | Concrete slab **[to confirm load rating]**. The heaviest items are the VLMs. At 9,150 mm each is about 4.0 t empty. The fuller one is about 11 kN/m² (230 psf) with 10 strong trays each at their 490 kg rating, and 20 kN/m² (410 psf) with its column filled (24 trays). Kardex's 70 t unit capacity would be about 85 kN/m² (*ours*, from `notes/kardex_height.md`). The wire EDM is next |
| Access for delivery | **[to confirm door widths, loading dock, freight elevator]**. A 9.15 m VLM arrives in modules; each quote asks for the largest module and the door and lifts its installers need |
| Seismic | Utah, Wasatch Front: two 9.15 m (30 ft) VLMs to anchor, standing 800 mm apart. Kardex designs Shuttles up to 15 m for 0.5 g to Eurocode 8 **[to confirm the seismic design category with BYU Facilities]** |
| Electrical | 120 V single-phase and 208 V three-phase. The VLM, wire EDM and atomizer need three-phase; the atomizer's 400 V needs a transformer (`notes/services.md`) **[to confirm panel capacity]** |
| Compressed air | House air **[to confirm pressure and dew point]** |
| Nitrogen | An N₂ generator beside the VLM, piped to each tray's coupling |
| Argon | Cylinders or a bulk supply for the atomizer and LPBF printer **[to confirm]** |
| Chilled water | A recirculating chiller beside the VLM (Thermo ThermoFlex 900 class) |
| Exhaust | A ducted fume hood and a downdraft enclosure for sieving **[to confirm duct routing and capacity]** |
| Dust collection and tray exhaust | Powder trays exhausted at about 160 m³/h each through their own docks to a **wet collector for aluminium (about 640 m³/h) outside**, with a DN100 isolation valve; the fume trays on a separate fan and stack; about 1,280 m³/h (750 cfm) of heated make-up air added (`vertical-lab/safety/exhausted-enclosures-combitac-exhaust.md`) **[to confirm with the landlord and the fire marshal]** |
| Emergency water | Three plumbed shower and eyewash units (Guardian G1902: the fume hood and each end of the floor) and 1-3 hand-wash sinks at the exits and the powder boundary, on **tempered water** (ANSI Z358.1: 60-100 °F). One shower runs 20 gpm for 15 minutes, so a **dedicated heater of about 120 gal at 140 °F** (18 kW, 480 V three-phase about 25 A); a floor drain under each shower; no water line over a powder station or the Shuttles' powder trays (`vertical-lab/notes/point_of_use.md` §6) **[to confirm with BYU Facilities or the landlord]** |
| Gases and cylinders | A microbulk argon tank on our own pad feeding the house line; an 8-position cylinder bank (argon reserve on automatic switchover, a nitrogen buffer for the generator, forming gas as 5 % H₂ in N₂), every cylinder chained (IFC §5303.5.3); in a plant room by receiving at 6,000-10,000 ft² (`vertical-lab/safety/gas-cylinders.md`) |
| Gas detection | Eight O₂ monitors (PureAire 99028) where argon and nitrogen are used, and one inside a Shuttle if helium rides there; hydrogen detection at the roof deck and in each Shuttle's top is recommended, not found to be required (`vertical-lab/notes/safety.md`, `vertical-lab/safety/hydrogen-detection.md`) **[to confirm with the fire marshal]** |
| Electrical bay | A 480 V feeder of about 400 A to an electrical bay: 480-208Y/120 V and 480-400Y/230 V transformers (112.5 kVA each) and three panelboards, with NEC 110.26 working space kept clear of robots; GFCI near the showers and wet processes; two EPO stations at the exits (recommended); lockable isolation on every tray, board and floor machine (`vertical-lab/safety/electrical-safety.md`, `vertical-lab/safety/lockout-tagout.md`) **[to confirm with the landlord]** |
| Fire protection | Class D extinguishers at every powder station and on each MiR250, ABC units on the racking; a fire alarm with pull stations at the exits and relays to the robots and Shuttles; a key box and NFPA 704 placards (`vertical-lab/notes/safety.md`, `vertical-lab/safety/egress-and-emergency-info.md`) **[to confirm with the fire marshal]** |
| Floor (powder zones) | Static-dissipative, under 10⁸ Ω to ground: measure the bare slab first, else an ESD epoxy with a grounding grid (about 1,400 ft² on the powder side) (`vertical-lab/safety/powder-grounding-bonding.md` §6) **[to confirm]** |
| Heat | About 7 kW into the VLM with everything on, so it needs forced ventilation of roughly 700-4,200 m³/h (`notes/services.md`) |
| Network | Wired Ethernet to every tray through its coupling; the BYU network **[to confirm VLAN and remote-access policy]** |
| Safety review | BYU Engineering's lab safety plan and EHS sign-off before install; the lab's chemical hygiene plan, a dust hazard analysis, a baseline exposure survey by a CIH, and the fire marshal's answers to the questions in `vertical-lab/safety/*.md` (2026-12-01) |

## Money, timing, buying

| Question | Answer |
|---|---|
| Budgetary or firm? | **Budgetary**, for planning and proposals. List price and academic price, please, valid at least 90 days |
| Budget | **[to confirm]** |
| When | **[to confirm]**. Purchase depends on funding; the lab is planning now |
| Funding | Research proposals in preparation **[to confirm which to name]** |
| Academic or education pricing | Yes, please quote it |
| Shipping | Delivered to Provo, UT 84602. Rigging and installation itemised **[to confirm the receiving address]** |
| Trade-ins or used units | Welcome for VLMs and large machines |
| Tax-exempt status | BYU is a private university; sales-tax exemption and the exemption certificate to give a vendor **[to confirm with BYU Purchasing]**. Do not assume Utah's exemption applies |
| Who places the order | A BYU purchase order through BYU Purchasing; vendors invoice BYU, not a person **[to confirm with BYU Purchasing]** |
| W-9, vendor registration, payment terms | BYU Purchasing's vendor-setup forms and payment terms **[to confirm with BYU Purchasing]**. Ask the vendor for its W-9 and remit-to details |
| Incoterms and imports | For EU and Asian makers, ask for a delivered-duty-paid price to Provo, UT; customs broker and import duty on the vendor **[to confirm with BYU Purchasing]** |
| Export and end-use | Academic research use only, no re-export, no military end use. EU powder and laser equipment may ask for an end-user statement, which BYU's export-control office would sign **[to confirm]** |
| Dock, lift gate, crane | Whether the receiving dock takes a truck with a lift gate, pallet jack and forklift access, and the route to the lab room **[to confirm with BYU facilities]**. Erecting 9.15 m VLMs also needs lifts; each VLM quote asks whose |
| Hazardous materials | Reactive aluminium fines (NFPA 484-type), argon, IPA and fine metal powders are on site, with mL-scale nitric and hydrochloric acid, Weck's reagent (KMnO₄ and NaOH), nitrogen, helium and forming gas (5 % H₂ in N₂). Vendor service staff get an EHS briefing first, bring their own locks under the lab's lockout procedure (29 CFR 1910.147(f)(2)), and do hot work only on a permit **[to confirm]** |
| Insurance, references | A certificate of insurance for installers and two university references per large item are welcome |

## Service, training, upkeep

The lab is planning the instruments' upkeep over years (`notes/upkeep.md`), so every quote should include:

- **Warranty:** length and what it covers.
- **Installation and training:** on site or remote, and how many people.
- **Preventive maintenance:** the schedule, the tasks we can do ourselves, those that need a service engineer, and
  downtime per visit.
- **Consumables and wear parts:** a list with prices and expected life.
- **Calibration and verification:** intervals and standards, e.g. ASTM E4 or ISO 7500-1 for load frames.
- **Service contract:** the price per year, and response times in Utah.
- **Remote diagnostics:** if offered, and what network access they need.
- **The nearest service engineer.**
- **Sound level at 1 m** in dB(A), for the lab's noise survey (`vertical-lab/safety/exposure-monitoring.md` §4).
