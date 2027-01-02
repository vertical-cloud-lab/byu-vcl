# Lockout/tagout: every energy source, the isolation points, and the procedures

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

*For [#455](https://github.com/vertical-cloud-lab/byu-vcl/issues/455), part of the vertical lab
([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303), [PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)).*
It is one of a set of safety write-ups opened together (#452 to #469), to be combined later. This one stays on
lockout/tagout, OSHA's control of hazardous energy (29 CFR 1910.147). Its neighbours cover the rest:
- [#466](https://github.com/vertical-cloud-lab/byu-vcl/issues/466): arc-flash labels, panel clearance and battery charging;
- [#458](https://github.com/vertical-cloud-lab/byu-vcl/issues/458): cylinder restraints and gas cabinets;
- [#456](https://github.com/vertical-cloud-lab/byu-vcl/issues/456): working at height on the Shuttles;
- [#464](https://github.com/vertical-cloud-lab/byu-vcl/issues/464): hydrogen;
- [#452](https://github.com/vertical-cloud-lab/byu-vcl/issues/452): PPE.

Everything was read from this repo and from public pages on 2026-12-01. **Nobody was contacted and nothing was
ordered.** "(snippet)" marks a fact seen only in a search result, and *ours* marks our own estimate or design. This is
planning research, not legal or engineering advice. A safety professional would write the real program, and the
machines' makers would supply their own lockout steps.

**The building assumed.**
- **Height:** about 36 ft clear (the Newmark feedback on
  [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343)), with the Shuttles at the model's 9.15 m, about
  30 ft ([`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m. The 10.5 m units in the height table in
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
  are PR #344's 13-unit array at its own height.
  *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* two units
  hold about 48 trays, not 58, and the lift travels about 8.6 m, not 10. No lockout point or count changes.
- **Floor:** 3,000 to 10,000 ft² (the 2026-11-28 request on #343,
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md#1-what-3000-10000-ft-holds-from-the-new-estimates)).
  - At 3,000-6,000 ft²: #318's two Shuttles. At 9.15 m they hold about 48 trays by PR #344's slot rule (its 9.2 m
    row; the model's own plan uses 18 slots and leaves 21.4 m of column free, `notes/tray_plan.md`), 12 of them
    powered in #318 today.
  - At 10,000 ft²: PR #344's array, at its own height: 13 Shuttles of 10.5 m holding 352 powered trays.
- Counts below are for **two Shuttles**, with the 13-Shuttle figure in brackets where it differs.

## Short answer

- **The rule is settled; the hardware isn't.** UOSH enforces 1910.147, adopted by reference (R614-1-4).
  [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#uosh-which-parts-of-29-cfr-1910-matter)
  already calls for "a written energy-control procedure for every robot, Shuttle, wire EDM, atomizer and printer", and
  for "a lockout point for each machine and tray". [§2](#2-every-energy-source-machine-by-machine) lists the energy
  sources behind that, and [§3](#3-where-the-design-has-no-lockable-isolation-point-and-what-to-add) the isolation
  points the design is missing.
- **New machines must take a lock.** Isolation devices on new or rebuilt machines "shall be designed to accept a
  lockout device" (1910.147(c)(2)(iii)). So each gap below is a requirement for this build. The cheapest place to
  close it is the purchase spec and our own designs (the docks, the tray boxes).
- **The biggest gap is the UPS on each powered tray.**
  - A tray that leaves its dock stays live on its UPS for **19 to 360 minutes**
    ([`notes/ups.md`](../notes/ups.md#tray-by-tray)).
  - Nothing on the tray can be locked off. The UPS's power key, its network card and its REPO input are all control
    devices, which the rule's definition of an energy-isolating device excludes.
  - **Add a padlockable two-pole switch between each UPS and its backed branch** (P1). Its auxiliary contacts open the
    UPS's REPO input and tell the scheduler.
- **The docks have no lockable isolation either.**
  - The dock's contactor and its solenoid valves are control devices.
  - Its 30 A breaker sits in a panel the design doesn't place.
  - The air, N₂, chilled-water and vacuum lines have no manual valves.
  - **Add one isolation board per Shuttle, at floor level** (P2): a breaker per dock with lock-offs, and padlockable
    valves with bleeds on each riser and on the bay dock.
- **The Shuttle stores energy in its lift.** A tray of up to 1,080 lb can sit on the extractor nearly 9 m up (the column
  ends at 8.89 m).
  - Kardex's main switch should take a padlock; ask Kardex to confirm.
  - The lift has to be lowered or blocked, to Kardex's procedure, before anyone works in the shaft.
  - The inert-gas suppression has to be locked off before anyone enters a unit.
- **Remote operation changes nothing in principle and a lot in practice.**
  - Only a lock on an energy-isolating device counts. No scheduler flag, UPS card or fleet manager is one, and OSHA
    hasn't changed that (its 2019 request for information; its 2024 letter).
  - So a remote command can't restart a locked-out tray, because the lock sits in the power path, not the control path.
  - On top of the locks: every lockable point reports its state. The scheduler, the MiR fleet, the UR's remote mode
    and the UPS cards refuse anything locked out. Remote operators get the before-and-after notices as affected
    employees, and the first start after a lockout is made locally.
- **The program:**
  - a written program and about 40 machine procedures, all from one template ([§7](#7-the-procedure-template));
  - two lockout stations: one by the Shuttles, one in the powder area;
  - a group lockout box for crew work, such as a Kardex service visit;
  - personal padlocks for each authorized person;
  - an annual inspection of every procedure, by an authorized person who doesn't use it.
- **Rough cost** (*ours*, from the vendor prices in [§8](#8-the-table)):
  - about **$19,000-32,000** of hardware for two Shuttles and the floor, a third of it the two isolation boards;
  - about **$150,000-270,000** for the 13-Shuttle array, mostly the 352 tray switches and the 13 boards;
  - and **20-40 hours a year** of inspection, plus training.

## 1. What 1910.147 asks, clause by clause

| Clause | What it says | What it means here |
|---|---|---|
| (a)(2)(ii) | Normal production is excluded. Servicing during production is covered if someone removes or bypasses a guard, or puts part of their body where the machine works or in its danger zone. Minor tool changes and adjustments that are "routine, repetitive, and integral" to production are exempt if other measures protect the worker | A robot taking a sample off a presented tray is production. A person reaching past the Shuttle's opening to clear a jammed jar, or into a printer to change its recoater blade, is servicing |
| (a)(2)(iii)(A) | Cord-and-plug equipment is exempt when unplugging it controls the hazard and the plug stays under the exclusive control of the person doing the work | Covers most single instruments, the ThermoFlex chiller, the N₂ generator, the glovebox and the MiR chargers. It does **not** cover a tray, whose UPS is a second source, or a plug behind a machine and out of sight; those take a plug lockout |
| (b) "energy isolating device" | A mechanical device that physically blocks energy: a manually operated breaker, a disconnect switch, a line valve, a block. "Push buttons, selector switches and other control circuit type devices are not energy isolating devices" | None of these counts: the dock contactor, its solenoid valves, the UPS's power key, REPO and network card, the Shuttle's console, the e-stop network, a MiR's or UR's software stop, or the lab's scheduler |
| (c)(2)(iii) | New, replaced or rebuilt machines must have isolation devices designed to accept a lock | Every purchase spec says "lockable in the off position", and our own designs (docks, tray boxes) include one |
| (c)(4) | A written procedure for each machine, giving its scope, steps, lock placement and removal, and how isolation is verified. The one exception to writing it down needs all eight listed conditions to hold: one source, no stored energy, one lock, and the rest | That exemption fits only a simple plug-in item. Trays, docks, Shuttles, robots and the big floor machines all need written procedures. OSHA's enforcement directive lets "similar machines and/or equipment (such as those using the same type and magnitude of energy), which have the same or similar types of controls, and which can be rendered safe using the same sequential procedural steps" share one procedure, supplemented by checklists or placards where they differ ([CPL 02-00-147](https://www.osha.gov/sites/default/files/enforcement/directives/CPL_02-00-147.pdf), ch. 3, p. 3-44). So the twelve trays can share one core procedure with a page each |
| (c)(5) | Locks and tags are supplied by the employer, used only for energy control, standardized by colour, shape or size, durable, substantial, and they identify who put them on. Tag ties are non-reusable, self-locking and hold at least 50 lb | [§5](#5-the-lockout-station-and-the-hardware) |
| (c)(6) | A periodic inspection of every procedure at least once a year, by an authorized employee other than the ones using it, and certified | [§6](#6-people-training-and-the-annual-inspection) |
| (c)(7) | Training for authorized employees (the sources, their magnitudes, the means of isolation); for affected employees (the purpose and use of the procedures); and for everyone else in the area (don't restart anything locked out). Retraining when jobs, machines or procedures change. Certified with names and dates | [§6](#6-people-training-and-the-annual-inspection) |
| (c)(9) | Affected employees are told before the locks go on and after they come off | Remote operators are affected employees; see [§4](#4-remote-operation-nobody-restarts-a-locked-out-tray-or-robot) |
| (d) | The sequence: prepare, shut down, isolate, lock and tag, release stored energy, verify. (d)(5) covers stored energy, and keeps verifying where energy can build up again | The UPS, the furnaces' heat, the lift's height, the hydraulic press, the vacuum vessels and the gas lines all fall under (d)(5) |
| (e) | Release: check the machine and the area, notify, and each person removes their own lock. Under (e)(3), the employer may remove an absent person's lock only by a written procedure | A lab that runs round the clock needs that (e)(3) procedure |
| (f)(1) | Testing or positioning with power on: clear the machine, remove the locks, test, and lock out again | Laser alignment, the Shuttle's commissioning moves, a robot's teach-in |
| (f)(2) | Outside contractors and the lab exchange their lockout procedures | Kardex, AMAZEMET, Aconity, EOS, FANUC, Haas, Instron, Vertiv, MiR and UR service visits, and the electricians |
| (f)(3) | Group lockout: one authorized person is responsible. Each worker puts a personal lock on the group box | A Kardex visit with two technicians; a dock-panel job |
| (f)(4) | Continuity across shift changes | Lights-out running and the hand-over between shifts |

**Electrical work** on the circuits themselves (panels, docks, the tray's distribution box) falls under
1910.333(b)(2) as well ([1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333)).
- **It says the same thing about control devices, in plainer words:** "Control circuit devices, such as push buttons,
  selector switches, and interlocks, may not be used as the sole means for deenergizing circuits or equipment.
  Interlocks for electric equipment may not be used as a substitute for lockout and tagging procedures"
  ((b)(2)(ii)(B)).
- **A 1910.147 program satisfies it** if it addresses the electrical hazards and adds two things (Note 2 to (b)(2)):
  - a tag used without a lock is backed by one more measure as good as a lock ((b)(2)(iii)(D));
  - a qualified person tests with test equipment that the parts are dead, including against backfeed and induced
    voltage ((b)(2)(iv)(B)). A tray's UPS, or the generator, is the kind of second source that test is there to
    catch.
- **Checking the tester on a known source before and after** ("live-dead-live") is NFPA 70E practice. Arc-flash labels
  and NFPA 70E belong to #466.

**Consensus standards around it** (none is law here unless the code adopts it):
- **ANSI/ASSP Z244.1-2024** gives "alternative methods" (safety-rated controls chosen by risk assessment) equal
  standing with lockout ([ANSI blog](https://blog.ansi.org/ansi-assp-z244-1-2024-hazardous-energy-lockout-tagout/),
  snippet). OSHA wrote in October 2024 that following the alternative methods of Z244.1-2016 and B11.0-2020 does not by
  itself comply with 1910.147
  ([letter](https://www.osha.gov/laws-regs/standardinterpretations/2024-10-21)).
- **OSHA asked about control-circuit devices and robots** in a 2019 request for information (84 FR 22756,
  [Federal Register](https://www.osha.gov/laws-regs/federalregister/2019-05-20)). A proposed update has been reported on
  its regulatory agenda for late 2026 ([Safety+Health](https://www.safetyandhealthmagazine.com/?p=56252), snippet), but
  none was found published. **Until one is, plan on locks.**
- **The machines' own standards** bear on it too:
  - NFPA 79 for industrial machinery, and EN 60204-1 for the CE-marked machines, each ask for a supply disconnect
    that can be locked off;
  - EN 15095 covers the Shuttles as storage lifts
    ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#robots-and-machines));
  - ANSI/A3 R15.06-2025 and R15.08 cover the robot cells and the mobile robots;
  - ANSI Z136.1 covers lasers. Servicing a printer with the beam exposed needs a laser safety officer
    ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what)).

## 2. Every energy source, machine by machine

Names and asset numbers are the registry's ([`out/naming/registry.md`](../out/naming/registry.md)). "Today" is
what the design in PR #318 provides; P1-P8 are the additions in [§3](#3-where-the-design-has-no-lockable-isolation-point-and-what-to-add).

### 2.1 The Shuttles (timp, nebo; 2, or 13 in the array)

| Energy | Size | Today | Missing |
|---|---|---|---|
| Electrical: the Shuttle's own supply | 208 V three-phase, about 35 A and up to 8.6 kVA a unit ([`notes/voltage.md`](../notes/voltage.md#what-this-means-for-the-dock), [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md)) | Kardex's own main switch; its place on the XP 500 isn't in our documents | Confirm it takes a padlock in OFF, and has an auxiliary contact for P7 (P5) |
| **Gravity:** the extractor platform with a tray | Trays up to 1,080 lb (strong), 794 lb (medium) or 502 lb (light); about 8.6 m of travel at 9.15 m (0.3 to 8.89 m, `vlm.Z_LOW` to `Z_TOP_IN`); 2.0 m/s vertical ([README](../README.md#the-kardex-shuttle-xp-500)) | The drive's brake (not a lockout device) | Kardex's procedure to park the lift at the bottom, or block it mechanically, before anyone enters the shaft; and whether it is counterweighted (P5) |
| Motion: the extractor in and out (0.7 m/s); the safety shutter at the back of the bay | | Kardex's safeguards at the opening, the shutter among them: for operation, not servicing | Covered by the main switch, once confirmed |
| Stored gas: the array's suppression | A nitrogen (Kardex ENGEL) or argon (IG-01) flood of the unit ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)) | "a pre-discharge alarm and a lockout for maintenance", called for and not designed | The suppression maker's lockout, used before anyone enters a protected unit (P5) |
| Everything on the trays inside | Each powered tray is live from its own UPS, slot or no slot | — | **Locking out the Shuttle and every dock leaves every tray inside it live.** Hands go into a tray only at the opening or on the cart, after P1 |

### 2.2 The docks (14: 12 slots and 2 bays; 365 in the array)

Each dock ([`notes/coupling.md`](../notes/coupling.md), [`notes/services.md`](../notes/services.md)) carries six media,
fed from the service risers in each Shuttle's right-hand side cavity, which the plant in the gap between the
Shuttles supplies:

| Energy | Size | Today | Missing |
|---|---|---|---|
| Mains on L1, L2, N and PE | 208Y/120 V from a two-pole 30 A breaker ([`notes/voltage.md`](../notes/voltage.md#the-dock-and-the-rules-it-works-under)) | The dock's contactor, closed only once the LMFB loop is made. So the dock's contacts are dead while unmated, but only by a control device. The breaker's panel isn't placed | A breaker for each dock in a panel at floor level, with lock-offs (P2) |
| The dock's own drive and valves | A 24 V worm gearmotor turning a slider-crank: a 75 mm stroke, 302 N of plugging force, and a pinch point at the crank. 24 V solenoid valves and a relay | Nothing: the 24 V source isn't drawn | A lockable 24 V supply breaker on the same panel (P2) |
| Compressed air and N₂ | Through 3/2 solenoid valves that vent the coupling side; the sensors must read 0 bar before parting | Solenoid valves (control devices) | Padlockable ball valves with bleeds on each riser's supply, and on the bay dock's own branch (P2) |
| Chilled water in and out | Stäubli's LCT06 pair passes 8.48 L/min at 5 m/s; coupling.md asks about 3 bar. Through 2/2 valves | Solenoid valves | Padlockable supply and return valves, with a drain (P2) |
| Vacuum (trays B, K, M and both bays) | A Pfeiffer HiScroll 12 per Shuttle behind a normally-closed KF16 valve, with an N₂ vent ([README](../README.md#round-14-a-the-lab-the-vlm-and-its-services-2026-11-20)) | The KF16 valve (a solenoid valve) | A manual, padlockable valve on the pump's manifold (P2) |
| Ethernet (and PoE to the bay camera) | Low voltage | — | Nothing needed |

### 2.3 The powered trays and their UPSs (12; 352 in the array)

**The two branches.** Every powered tray has a distribution box with a **backed** branch, fed by its own UPS, and an
**unbacked** one, fed straight from the dock ([`notes/ups.md`](../notes/ups.md#two-branches-on-every-tray)).
- **Docked,** both branches are live from the dock.
- **Undocked** (in transit, at a lift fault, on Kardex's extraction cart), the unbacked branch is dead. The backed
  branch runs on the UPS: at least 10 minutes by design, and 19-360 minutes as sized.
- **The UPSs are Vertiv's:** a PSI5-800 on B, C, F, G, H and I; a GXT5LI-1500 on A, E, K, L and M; a GXT5LI-3000
  on D. Each has an IntelliSlot RDU120 card, so the lab's software can see and command it.
- **What Vertiv's guides say:**
  - The GXT5LI's REPO input cuts the output and the battery charging. It "cannot disconnect the UPS mains input", and
    the guide describes no battery switch. The battery pack is hot-swappable, behind the front battery door
    ([GXT5 Li-ion user guide](https://www.vertiv.com/4a4960/globalassets/shared/liebert-gxt5-lithium-ion-ups-installeruser-guide-120v-input-120v-output-1000-3000va-sl-70908.pdf),
    §3.6.3, §6.1).
  - The PSI5 has an EPO input, and its battery comes off at a two-piece connector behind the front bezel
    ([PSI5 Li-ion user guide](https://www.vertiv.com/4acdbd/globalassets/shared/vertiv-liebert-psi5-lithium-ion-user-guide-en-sl-70806.pdf), §3.7).
  - Pulling the battery does isolate it. But each UPS stands with its battery door facing the middle of its tray, a
    few hundred millimetres from an instrument ([`notes/ups.md`](../notes/ups.md#the-pick-three-real-units-one-maker)),
    so that is a job for UPS service, not a routine lockout. Hence P1.

**What else is stored on each tray,** and has to be dealt with under (d)(5) before hands go in. The trays' contents
are in [`notes/ups.md`](../notes/ups.md#tray-by-tray) and the registry:

| Tray (slot) | UPS, runtime as sized | Machines (backed; unbacked) | Stored energy and other hazards to clear first |
|---|---|---|---|
| A (R2) | GXT5LI-1500, 28 min | OT-2 (aquamarine), CubXL gantry and EZstat Pro (halite), their PC and Pi | Gantry motion. A cell under potential: end the measurement before isolating |
| B (R3) | PSI5-800, 120 min | multi-doser on an HR-202i (talc); Atlas Autotouch 15T press (sandstone), RV3 pump | **The doser's chain carousel can creep when its NEMA 34 is off.** That is why the motor stays energized in transit ([`notes/ups.md`](../notes/ups.md#tray-by-tray)), so block the chain before cutting power. **The press is hydraulic, 15 t:** release to zero and lower the ram by Specac's steps. Vent the die's vacuum with N₂ |
| C (F1) | PSI5-800, 360 min | cameras only; H2D (shale) and A1 mini (mica) | Hot ends and heated beds; let them cool. The H2D's optional laser module isn't in the design; if it is ever fitted, it is a Class 4 laser and goes under 2.5 |
| D (R1) | GXT5LI-3000, 22 min | TM4000 SEM with EDS (pyrite), MiniFlex XRD (quartz), their PCs | High voltage in the SEM's gun and the X-ray generator. The X-rays must be off 5 min before any move ([`notes/ups.md`](../notes/ups.md#findings)). The SEM's vacuum: vent it by the instrument's own steps. Water in the MiniFlex's internal chiller. X-ray tube work is vendor work |
| E (R4) | GXT5LI-1500, 19 min | PLX-Benchtop (marble), iMicro (sapphire), Mastersizer 3000 (opal) and PC; the Aero S extractor | The Mastersizer's laser is a Class 1 product: don't open its optics. Dispersing air at 0-4 bar from the dock |
| F (F2) | PSI5-800, 360 min | cameras only; PX500 (emery), NAT 15/65 furnace and quench lift (obsidian), MX400 hot mounting press (fossil) | **Heat:** the furnace and the press stay hot for hours, so verify with a thermometer, not a clock. The PX500's pneumatic pistons: bleed them. The quench lift: lower it (gravity) |
| K (2R1) | GXT5LI-1500, 28 min | N₂ glovebox (agate) with its controller and capper; VHX-7000 with EA-300 LIBS (tigereye); PiKVM; antechamber pump | **The LIBS head fires a pulsed laser:** treat it as a laser under ANSI Z136.1, and keep to Keyence's limits on what users may open. The glovebox holds gas at slight over-pressure; the antechamber may be under vacuum |
| L (2R2) | GXT5LI-1500, 34 min | zwickiLine Z5.0 (rift) and HM-220 (topaz), their PCs | A specimen under load stores elastic energy: unload first. Crosshead motion |
| M (2R3) | GXT5LI-1500, 36 min | S2 PUMA XRF (fluorite), Sentry Air hood; the XRF's pump and the Carvera (garnet) | X-ray high voltage; helium or vacuum in the XRF; the Carvera's spindle and its tool changer |
| H (2R4) | PSI5-800, 103 min | LumenPnP and PC (galena); stencil printer, reflow oven | The reflow oven's heat; the pick-and-place head's motion and vacuum |
| G (2F1) | PSI5-800, 360 min | cameras only; two Form 4s, Form Wash, Form Cure (gypsum) | The Cure's heater and UV LEDs; IPA in the Wash, a flammable liquid but not an energy source |
| I (2F2) | PSI5-800, 360 min | cameras only; two SnowPod desktop LPBF printers and the NitroPod (cinder) | **Class 4 lasers** inside Class 1 enclosures; N₂; metal powder |

The three passive storage trays carry no energy beyond their weight on the shelf.

### 2.4 The mobile manipulators (elsie, freddy; and the cleaning unit)

Each is a MiR250 with a UR10e arm (sold as the UR12e since 2025), a Robotiq 2F-85 gripper and cameras. The cleaning
unit is a third MiR250 with its own vacuum.

| Energy | Today | Missing |
|---|---|---|
| **The MiR250's battery** (48 V lithium) | MiR provides a "battery lever" in the rear compartment that connects and disconnects the main battery connector. Its guide says the robot "must be disconnected from its battery power source before... performing maintenance or accessing any internal parts" ([MiR250 guide](https://mirsupport.netlify.app/manuals/mir250/manual/batteries_and_charging/power_connection), not MiR's own domain). The battery can also be swapped out | **No way to padlock the lever was found.** Ask MiR for a lockout, or make a lockable cover for it (P6) |
| Drive motors and wheels | E-stops, a control device | Covered by the battery lever |
| The arm: joint motors with brakes, and the arm and up to 12.5 kg of payload held up by them | The pendant's e-stop. The control box runs on 120 V or on 48 V DC from the MiR's battery ([`notes/voltage.md`](../notes/voltage.md)); the design leaves the choice open | If it runs on the battery (the DC box), the battery lever isolates it. If it runs through an inverter, the inverter's input needs a lockable breaker (P6). **Before a brake release, support the arm,** because releasing a brake lets the arm drop |
| The gripper | Electric | Covered by the arm's supply |
| The cleaning unit's vacuum, on its own pack and inverter ([`notes/floor_cleaning.md`](../notes/floor_cleaning.md)) | — | A lockable disconnect on that pack (P6) |
| The chargers (MiR Charge 48V, cord-and-plug) | Plug | Unplug it and keep the plug in hand, or fit a plug lockout |

### 2.5 The floor machines

| Machine (registry name, floor position) | Energy | Today | Missing |
|---|---|---|---|
| **AMAZEMET rePowder ultrasonic atomizer** (pearl, about -3.4, -1.9 m) | 400 V three-phase and 230 V, on two 32 A plugs; a 10 kW induction coil and its generator's capacitors; the ultrasonic generator and sonotrode; the chamber under vacuum, then backfilled with argon to as much as 8 bar ([`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md)); chilled water from its own chiller; a crucible and melt; the latch, the container and the plate swap worked by two arms ([`notes/atomizer_automation.md`](../notes/atomizer_automation.md)) | The two plugs, behind the machine | Switch-rated receptacles with padlock pawls, or a padlockable disconnect ahead of each (P4). Padlockable argon and water valves with bleeds at the machine (P3). The chamber back to atmosphere before it is opened, and the crucible verified cool. AMAZEMET's own lockout steps, under (f)(2) |
| **Aconity MIDI+ LPBF** (magma, +7.0, -0.9 m) | 400 V three-phase through a step-up transformer (32 A); a Class 4 fibre laser; argon; a chiller of about 15 kW; the build platform's axis (gravity); the filter, whose powder can ignite | Its main switch (to confirm) | P3 valves on argon and chilled water. Lower the platform onto a stop. The filter change by Aconity's steps |
| **InssTek MX-Lab DED** (olivine, +3.9, -6.6 m) | 208-220 V, 20 A; a Class 4 laser; argon; powder feeders; CNC axes | Its main switch (to confirm) | P3 on argon; a padlockable disconnect if its switch can't take one (P4) |
| **FANUC ROBOCUT wire EDM** (flint, +6.6, -7.5 m) | 13 kVA three-phase; the generator's pulse capacitors; dielectric water (pumps, tank, filters); servo axes, with the heads' weight; wire tension; the loading robot | FANUC's main breaker (to confirm it locks) | Discharge time for the generator from FANUC. Lower or block the Z axis. The robot that loads it is locked out with it |
| **Instron 68FM-100 with its 3119-608 chamber** (boulder), **68SC-2** (pebble) | The frames' supplies; the crosshead; a specimen under load; the chamber's heat | Instron's power switch | A padlockable disconnect on the 68FM-100's circuit (P4). Unload the specimen, and verify the chamber cool |
| **The machining cell** (south of the south row) | A Haas ST-10 lathe with a 4 ft bar feeder: its spindle, turret and hydraulic chuck, coolant and air; a pedestal UR10e; two ultrasonic baths holding IPA; a vacuum dryer (heater and pump) ([`notes/machining.md`](../notes/machining.md)) | Haas's main disconnect (to confirm it takes a padlock) | Lock out the cell as one: the lathe, the bar feeder and the arm. Relieve the chuck's hydraulic pressure. Padlockable air valve (P3) |
| **Inert PureLab HE glovebox** (geode) | Cord-and-plug, two plugs: the blower, the vacuum pump and the light; gas supply; a regeneration heater (and forming gas, if a purifier is ever added: #464) | Plugs | P3 on its gas supply; plug lockouts |
| **Sieving cell** (dune): Retsch AS 200 sieve shaker, tipper and wash module | Motors; the docked MiR | Plugs | Lock out the docked MiR with it |
| **ICP-MS** (ruby, planned) | RF plasma at high voltage; argon (with a dewar); a turbo pump; a chiller | — | P3 on argon and water; Agilent's procedure |
| **EOS M 400-4** (basalt) and **Meltio cell** (lava), when they come | 45 kW and 20 kW; four Class 4 lasers on the EOS, diode lasers and a robot arm in the Meltio cell; argon or N₂, air at 7 bar, chillers | Their main switches | P3 valves; the makers' procedures; the Meltio robot under R15.06 |
| **The BN coating station** (borax) | Compressed air for spraying (*ours*) | — | P3 |
| **The lift table** at a Shuttle's opening | A scissor lift: hydraulic or screw, and gravity | — | Lower it fully, or set its maintenance props, before anyone reaches under it |
| **Fume hood** (chimney), the ICP-MS hood, and the exhaust fans | Fan motors on the roof; make-up air | — | A padlockable disconnect at each fan (the electrical design; #466) |
| Packaging station (pumice), the Nilfisk 118EXP vacuum | Cord-and-plug; the sealer's heat | Plugs | — |

### 2.6 The utilities

| Utility | Energy | Today | Missing |
|---|---|---|---|
| **Argon** | A bulk tank or 230 L liquid cylinders outside, regulated to as much as 8 bar ([`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#3-argon-and-nitrogen-a-tank-on-our-own-pad)). An emergency shut-off where the line comes in ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#argon-and-nitrogen-running-out-of-oxygen)) | The emergency shut-off | A padlockable valve with a bleed at each user (P3), so one machine can be isolated without stopping the rest. **Never lock two valves on a liquid line without a relief valve between them:** trapped liquid boils and bursts the pipe. Ask the fire marshal whether the emergency shut-off may ever be locked (Q8) |
| **Nitrogen** | A Parker Balston UHPN2-1100 generator (120 V, plug) in the gap between the Shuttles, fed by the compressor; a dewar for a glovebox's first purge | Plug | Its outlet valve padlockable; the risers' valves (P2) |
| **Compressed air** | An oil-free compressor, dryer and receiver in the gap. The receiver needs the Labor Commission's inspection every 48 months ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#short-answer)). Air goes to the docks, the EOS at 7 bar, the PX500, the Mastersizer and the rePowder | — | The compressor's disconnect; a padlockable exhausting valve at the receiver's outlet; exhausting lockout valves at each user (P3) |
| **Chilled water** | A ThermoFlex 900 (120 V, plug) for the docks, plus the machines' own chillers (rePowder, Aconity, EOS), or one building loop | Plugs and the chillers' switches | Padlockable supply and return valves at each machine (P3) and at each riser (P2). Water near molten metal is a hazard of its own ([`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#lasers-heat-and-molten-metal)) |
| **Vacuum** | The HiScroll per Shuttle; the trays' and machines' own pumps | Solenoid valves | A manual valve on each manifold (P2) |
| **Helium** (the XRF) and any forming gas | Cylinders | — | Cylinder valve lockouts; restraints are #458 |
| **The dust collector** (outside, or a listed wet collector; [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md)) | The fan; pulse-jet air; a rotary valve; explosion isolation or suppression devices, which store energy of their own; a wet collector's sump can make hydrogen | Not designed yet | Put "lockable" in the spec for the fan, the pulse air and the discharge, and take the explosion-protection lockout from its maker. Opening it is probably confined-space entry too |
| **Power** | The switchboard, the 480-400 V transformer, the 208Y/120 V panels (one for the Kardex units, the EDM, the 68FM-100 and the Meltio cell), the dock panels, a 30-60 kW standby generator and its transfer switch ([`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md)), and the 12 tray UPSs | Not designed yet | **Lock out downstream of any transfer switch, or lock both sources:** locking only the utility side lets the generator start and feed the circuit. Label each panel with every source that feeds it (P8). Arc flash: #466 |

## 3. Where the design has no lockable isolation point, and what to add

All of these are *ours*: proposals for the combining step and for the makers to check.

**P1. A UPS cut-off on every powered tray.**
- **What:** a padlockable two-pole rotary switch, 25-32 A, UL 508 (UL 98 for a true disconnect), between the UPS's
  output and the backed branch.
  - The backed instruments then plug into receptacles fed through the switch, not into the UPS itself.
  - One UPS output feeds the switch, and the switch is rated for the UPS's full output. On tray D that is the
    GXT5LI-3000's largest outlet, or one switch pole pair per unit if
    [`notes/voltage.md`](../notes/voltage.md#what-this-means-for-the-dock)'s pair of smaller units replaces it.
- **Where:** on the tray's front rim at its right-hand end, so it can be reached at the opening and on the cart.
  The distribution box at the back right corner is out of reach from the opening, behind the instruments.
  - Recessed inside the tray's envelope, so its handle can't catch the Shuttle's frame.
  - Checked with `setup_lab.py fit`, as the UPSs were.
- **Auxiliary contacts:**
  - one opens the UPS's REPO or EPO input, so the UPS shuts its output and stops draining its battery while the tray
    is locked out;
  - one reports "tray X locked out" to the tray's controller, the scheduler and the dashboard (P7).
- **Count:** 12 (352).

**P2. An isolation board for each Shuttle, at floor level.**
Behind the Shuttle, beside the plant in the gap, where the dock supply line already enters its side cavity at 2.6 m.
It holds:
- **A dock panel:** a 208Y/120 V panel with a lockable main, a two-pole 30 A breaker per dock (6 slots and the bay in
  #318: 7, plus spares) and a breaker for the docks' 24 V supply.
  - The breakers are needed anyway: [`notes/voltage.md`](../notes/voltage.md#the-dock-and-the-rules-it-works-under) puts
    each dock on one, and nothing yet says where.
  - Lockout adds only the lock-offs and the floor-level spot.
  - Locking the panel's main isolates every dock in the Shuttle, for anyone entering the shaft.
- **The fluids:** on each riser (front column, rear column) and on the bay dock's own branch, a padlockable
  quarter-turn valve with a bleed downstream on each of air, N₂, chilled-water supply and chilled-water return, and on
  the vacuum line where there is one, each with a gauge.
  - That is about 14 valves a Shuttle: 12, plus vacuum on one riser and the bay.
- **Why the bay dock gets its own branch:** a tray at the opening is where most hands-on work happens. Isolating it
  shouldn't stop every tray in the column.
- **Its own lockout-point list and photo,** and auxiliary contacts on the main and on each valve (P7).
- **Count:** 2 (13).
- **NEC 110.26 working space** (36 in deep for 208 V) in front of the panel: the layout must leave floor behind the
  Shuttles for it. The 800 mm gap alone isn't enough.

**P3. Padlockable valves with bleeds at every gas and water user on the floor.**
- **Where:** argon, N₂, air and chilled water, at the rePowder, the Aconity, the DED, the EOS, the Meltio cell, the
  glovebox, the ICP-MS, the machining cell and the BN station.
- **What:** exhausting lockout valves on gases, so locking also vents the line downstream; lockable ball valves with
  drains on water.
- **Count:** about 25 (*ours*).
- Each machine's own isolation valve may already lock: check before buying.

**P4. Lockable disconnects for the plug-in heavy machines,** and anywhere a maker's main switch doesn't take a padlock.
- A switch-rated receptacle with a padlock pawl and auxiliary contacts (the Meltric DS type) lets the plug be pulled
  only when the switch is off, and lets the switch be locked.
- **Where:**
  - the rePowder's two 32 A plugs, which need the next size up from 30 A;
  - the 68FM-100;
  - the DED, if its switch doesn't lock;
  - the Aconity's transformer feed, which is the electrician's design.
- **Count:** about 4 (*ours*).

**P5. The Shuttles: questions for Kardex, then hardware.**
- Does the main switch lock in OFF, and does it have an auxiliary contact?
- How is the lift parked or blocked for entry? Is it counterweighted?
- Which lockout does the suppression offer?
- What is Kardex's own lockout procedure, which its technicians will use under (f)(2)?
- Ask this before the order, since (c)(2)(iii) makes a lockable design a condition of a new machine.

**P6. The mobile manipulators.**
- A lockable cover or clamp for each MiR250's battery lever (MiR's own if it offers one, otherwise ours).
- A lockable breaker on any inverter or separate pack.
- **Count:** 3.

**P7. Lockout status into the software.**
- Every P1 switch, every P2 main and valve, each Shuttle's main switch and each MiR's battery lever reports its state
  to the lab's controller.
- The scheduler then refuses work on anything locked out, and the dashboard shows who locked what (see
  [§4](#4-remote-operation-nobody-restarts-a-locked-out-tray-or-robot)).
- This is not a lock and doesn't replace one. It stops a run from waiting on a machine that is locked out, and makes
  a missing notice visible.

**P8. Sources labelled at every panel.**
- Every panel and disconnect says what feeds it, including the generator through the transfer switch.
- Every tray says "this tray has its own battery".
- Every Shuttle says "trays inside stay live".

## 4. Remote operation: nobody restarts a locked-out tray or robot

**The principle.** In a cloud lab, a person in the building is working on machines that people elsewhere can command.
1910.147 has one answer to that, and it is the right one: **the lock goes on the energy path, so no command can get
round it.** A remote user can press anything in the web interface. A tray whose P1 switch is locked has no power on
its backed branch, and a Shuttle whose main switch is locked can't move. The software layers below come second:
they carry the notices and keep runs from stalling on a locked machine, but they protect nobody on their own. The
local restart is already the lab's stated policy:
[`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#running-it-remotely)
says "A remote user can't override a stop, open an interlocked door, or restart after an alarm; that takes a local
reset."

| Who or what could restart it remotely | What stops them during a lockout |
|---|---|
| The scheduler, or a user's queued job | The lock. P7 also keeps the job queued and shows the lockout |
| Kardex's own software and console, or the lab's software calling for a tray | The Shuttle's main switch, locked (P5) |
| The dock's controller (contactor, valves, crank) | The dock panel's breakers and the P2 valves, locked |
| **The tray's UPS card** (SNMP or web: output on, off, reboot) | P1, locked. Its auxiliary contact also holds the UPS's REPO open, so the UPS stays off whatever the card is told |
| Instrument PCs (remote desktop, tray K's PiKVM), the instruments' own remote start | The backed branch is dead behind P1 |
| The MiR fleet manager or MiR's REST API | The battery lever, locked (P6) |
| The UR's remote control mode (its dashboard server) | The same. Also set the pendant to **local mode**, which ignores remote start commands |
| A floor machine's own remote (the Aconity's, the EOS's, FANUC's, Haas's) | Its main switch or P4, locked |
| The standby generator starting on a utility outage | Lock out downstream of the transfer switch (P8) |

**People.**
- **Remote operators are affected employees.** They operate the machines being serviced, so they get the training in
  (c)(7)(i)(B) and the notices in (c)(9).
- **The notice is a post** to the lab's dashboard and its on-call channel, made by the person applying the locks,
  before the first lock and after the last.
- **The on-call person acknowledges it.** A remote operator who sees a machine locked out doesn't ask the person on
  site to remove the lock early.
- **Before going in,** the person checks the stream cameras for anyone working inside.

**Testing with power on** under (f)(1), such as aligning a laser, a Shuttle commissioning move or a robot teach-in:
- done by the person on site, at the machine;
- the remote side may watch and advise, but sends no command;
- the locks go back on afterwards.

**The first start after a lockout is local,** by the person who removed the last lock, once (e)(1) and (e)(2) are
done. Remote work resumes only after the "locks off" notice.

## 5. The lockout station and the hardware

**Two stations** (counts *ours*):
- **By the Shuttles,** on P2's frame behind them or on the nearest column. It holds the group lockout box, the
  Shuttles', docks' and trays' procedures, and spare hardware.
- **In the powder area,** at the west end of the north row, between the glovebox and the rePowder. It serves the
  atomizer, the glovebox, the sieving cell and the Aconity.
- Each is a covered wall station holding ten personal padlocks, hasps, tags, breaker lock-offs, valve and plug
  lockouts, and a voltage tester with its proving unit.

**Locks and tags:**
- **Personal padlocks:** one colour (red) for the lab's authorized people, keyed differently, one key each, labelled
  with the holder's name and photo. About five each, for 6-10 authorized people: 50.
- **Contractors** bring their own locks under (f)(2). A second colour (blue) is kept for them if they don't.
- **Operations locks:** a keyed-alike set in a third colour (yellow), 10. These go on the isolation points in a group
  lockout, and their keys go in the group box.
- **Tags:** "DANGER, DO NOT OPERATE", with the holder's name, on every lock, tied with non-reusable 50 lb ties
  ((c)(5)(ii)(C)).

**Devices** (counts in [§8](#8-the-table)):
- hasps, for several people on one point;
- breaker lock-offs that fit the panels' breakers (check them when the panels are chosen);
- universal valve lockouts, for valves that can't take a padlock;
- plug lockouts, including one large enough for the rePowder's 32 A plugs;
- cylinder valve lockouts and pneumatic quick-disconnect lockouts.

**Group lockout, for a Kardex visit on Shuttle 1 (an example):**
1. Kardex parks or blocks the lift by its own steps. The lab's authorized person in charge then locks the P2 main,
   the riser and bay valves, the Shuttle's main switch and the suppression's lockout (if one is fitted), each with an
   operations lock.
2. The keys go into the group box, and the box is locked with that person's own lock.
3. Each Kardex technician and each lab person working adds their own lock to the box ((f)(3)(ii)(D)).
4. The trays inside stay live on their UPSs. Nobody touches a tray in the shaft.
5. The box opens only when the last personal lock is off.

## 6. People, training and the annual inspection

| Who | Here | Training ((c)(7)) |
|---|---|---|
| **Authorized** | Anyone who services a machine: the lab's engineers and technicians, and researchers trained on a given machine's procedure. The list is by machine, since few people service everything | The sources and magnitudes of each machine they service, and how to isolate and verify them; a practical check-off on that machine's procedure; electrical verification by a qualified person (1910.333) |
| **Affected** | Anyone who operates or uses the machines, **including the remote operators and the on-call person**, and anyone who works in the area | The purpose and use of the procedures; never to remove a lock or restart a locked-out machine; how a lockout shows on the dashboard |
| **Everyone else** | Visitors, cleaning staff, students passing through, delivery drivers | Locks and tags mean hands off |
| **Outside personnel** | The makers' service engineers, electricians, the gas supplier | Their procedure and ours, exchanged before work starts ((f)(2)); our people lock alongside theirs |

- **Retraining** when a person's job changes, a machine or tray is added or re-planned, a procedure changes, or the
  inspection finds a deviation ((c)(7)(iii)).
- **Records** of training and of inspections carry names and dates ((c)(7)(iv), (c)(6)(ii)). They are kept in the
  lab's private records, not in this repo.

**The annual periodic inspection** ((c)(6)):
- **Every procedure, at least once a year,** by an authorized person who doesn't use that procedure.
  - They watch it applied, or walk it through on the machine.
  - They review each authorized person's responsibilities with them.
  - They certify the machine, the date, the people and the inspector.
- **Spread it over the year** (*ours*): the Shuttles and docks one month, the trays the next, the floor machines and
  utilities after that.
- **Add two checks of our own:**
  - that every P7 signal shows on the dashboard when its point is locked;
  - that each P1 switch drops its UPS through REPO.
- **About 40 procedures at 30-60 minutes each** is 20-40 hours a year (*ours*).
- **Grouping keeps the array affordable.** OSHA counts a group of same or similar procedures as one for the
  inspection, and lets the inspector watch "a representative number" within each group, suggesting different
  members each year ([CPL 02-00-147](https://www.osha.gov/sites/default/files/enforcement/directives/CPL_02-00-147.pdf), ch. 3,
  p. 3-66). So 352 trays don't mean 352 inspections. A deviation found in one member is fixed in every member of
  the group.

## 7. The procedure template

One page per machine, or one core procedure for a group (the trays, the Shuttles) with a page for each member. It
lives at the machine (laminated, by the lockout point) and in the lab's document system. Each step is from 1910.147(d)
and (e).

```text
ENERGY CONTROL PROCEDURE        <call name>  <asset no.>  <what it is>          rev <n>, <date>
Scope:       servicing and maintenance on <machine>; not covered: normal operation, minor
             servicing done under <named alternative measure, if any>
Authorized:  <roles trained on this procedure>      Affected: <roles, incl. remote operators>

ENERGY SOURCES AND ISOLATION POINTS
  #  type             magnitude            isolation device (location)        lock type     verify by
  E1 electrical       208 V 1-ph, 30 A     dock panel <n>, breaker <k>        lock-off      tester at <point>
  E2 electrical (UPS) 120 V, <W>, <min>    P1 switch, tray front rim          padlock       tester at backed outlet
  E3 pneumatic        6 bar air            riser valve A<n> (board <n>)       padlock       gauge reads 0
  E4 gravity          <kg> at <m>          <block / lower to stop>            pin + tag     visual
  E5 thermal          <°C>                 (none: wait)                       -             thermometer < 50 °C
  ...

1  PREPARE   Read this sheet. Check the cameras and the floor for anyone at the machine.
2  NOTIFY    Post "locking out <name>, <reason>, <expected end>" to the dashboard and on-call channel.
3  SHUT DOWN End or park the run. Bring the machine to rest by its normal stop.
             <machine-specific: X-rays off; furnace program ended; chain blocked; press at zero>
4  ISOLATE   Operate each isolation device E1...En, in this order: <order>.
5  LOCK      Personal lock and tag on each point (group: operations locks, keys in the box).
6  RELEASE   Stored energy: bleed <lines>; vent <vessels>; lower or block <axes>;
             discharge <capacitors> (wait <n> min); cool to <T>.
7  VERIFY    Try to start at the local control; confirm nothing moves or powers. Test dead with
             the tester at <points>, incl. backfeed from the UPS or generator; prove the tester on
             the proving unit before and after. Check the dashboard shows the lockout (P7).
             Return controls to OFF.
8  WORK
9  RESTORE   Tools out, guards on, machine intact; everyone clear (e)(1)-(e)(2).
10 REMOVE    Each person removes their own lock and tag ((e)(3) procedure if absent).
11 NOTIFY    Post "locks off <name>" before the first start; first start is local.

Testing with power on: (f)(1). Contractors: (f)(2). Shift change: hand over locks in person.
Reviewed annually under (c)(6): <date, inspector>
```

**Filled in for the common case: a powered tray at the opening.** The core procedure for the twelve powered trays. Each tray's
page adds its row from [§2.3](#23-the-powered-trays-and-their-upss-12-352-in-the-array).
1. **Prepare.** Nothing on the unbacked branch is mid-cycle (the schedule already ensures this before any move:
   [`notes/ups.md`](../notes/ups.md#two-branches-on-every-tray)). Ask for the tray at the opening. Post the notice.
2. **Shut down.** End the tray's runs. Shut down the PCs and instruments by their own steps (the X-rays first on D).
3. **Isolate the Shuttle,** so the extractor can't take the tray back: Kardex's main switch.
4. **Isolate the dock.**
   - At P2: the bay dock's breaker, and its air, N₂, water and (on B, K, M) vacuum valves.
   - The tray is now on its UPS.
5. **Isolate the tray.** P1 OFF. The UPS drops its output through REPO; its amber light goes out.
6. **Lock and tag** points 3-5.
7. **Release** the tray's own stored energy, by its row in §2.3: block the doser's chain, lower the press, bleed the
   PX500, cool the furnace, unload the specimen, and so on.
8. **Verify:**
   - live-dead-live at a backed outlet and at an unbacked one;
   - the gauges at 0;
   - nothing starts from its own switch;
   - the dashboard shows "tray X locked out".
9. **Work.**
10. **Restore** in the reverse order, then post the notice. The first start is local.

**Longer work: take the tray off the Shuttle.** With Kardex's full tray extraction and transport cart
([`notes/maintenance.md`](../notes/maintenance.md#kardexs-way-out-full-tray-extraction-onto-a-cart)), the tray rolls
away from the opening.
- **Then the tray's only source is its UPS:** P1 locked, plus anything stored on the tray.
- **The Shuttle and the dock go back into service** for every other tray. That is how a whole day on one instrument
  doesn't stop the lab.
- Whether the CombiTac plug counts as "cord and plug" once the tray is away is a question for a safety professional
  (Q2).

**The procedures to write** (*ours*, about 40):

| Group | Procedures |
|---|---|
| Shuttles and docks | 1 for the Shuttles (lift, entry, suppression), with a page for each unit; 1 for a dock's mechanism and lines |
| Trays | 1 core procedure, with a page for each of the 12 powered trays |
| Robots | 1 for the mobile manipulators (MiR250, arm, gripper; the cleaning unit) |
| Floor machines | rePowder; Aconity MIDI+; MX-Lab DED; ROBOCUT; 68FM-100 and chamber; 68SC-2; the machining cell (lathe, bar feeder, arm, baths, dryer); glovebox; sieving cell; ICP-MS; BN station; lift tables; EOS and Meltio when they come |
| Utilities | argon supply and manifold; N₂ generator; compressor and receiver; each chiller; vacuum pumps; dust collector; exhaust fans; the dock panels and tray boxes (electrical, 1910.333) |

## 8. The table

Required means required by the rule cited, read as above. Prices are from the vendor's page or a distributor's
listing (snippet), for one unit. Counts and recurring effort are *ours*.

| Item | Required or recommended (rule) | Count: 2 Shuttles (13) | Location | Rough cost, with a vendor link | Recurring cost or effort |
|---|---|---|---|---|---|
| Written energy-control program | Required: 1910.147(c)(1), (c)(4) | 1 | the lab's documents; a copy at each station | no hardware; 40-80 h to write (*ours*), or a consultant | review once a year with the inspection |
| Machine procedures from the template (§7) | Required: (c)(4)(i)-(ii) | about 40 | at each machine, laminated, and online | label printing about $300 (*ours*) | update on every tray re-plan or new machine |
| **P1: padlockable UPS cut-off on each powered tray**, with auxiliary contacts | Required for new equipment: (c)(2)(iii), (d)(5)(i) | 12 (352) | each tray's front rim, right-hand end | a 25 A padlockable enclosed switch, [Altech KEM325UL](https://www.testequity.com/category/Electronic-Production-Supplies/Electromechanical/Switches/Disconnect-Switches/10106178-KEM325UL) $124 (snippet); about $250-400 a tray with contacts, receptacles and wiring (*ours*): $3,000-4,800 ($88,000-141,000) | tested at the annual inspection |
| **P2: isolation board per Shuttle**: dock panel with lockable main and lock-offs, about 14 padlockable valves with bleeds, gauges, labels | Required: (c)(2)(iii); (d)(3)-(d)(5); 1910.333(b)(2) | 2 (13) | behind each Shuttle, beside the plant | valves at about $75-95 each (a ball valve plus a [Master Lock S3068](https://www.masterlock.com/products/product/S3068), $55.55 list, or an [ARO 104390-2 lockout valve](https://zoro.com/aro-lockout-valve-14-in-61-cfm-250-psi-104390-2/i/G2843827), about $50, snippet); about $3,000-6,000 a board before the electrician (*ours*) | annual inspection; valve seats checked |
| **P3: padlockable valves with bleeds at the floor users** | Required: (c)(2)(iii), (d)(5) | about 25 | at the rePowder, Aconity, DED, EOS, Meltio, glovebox, ICP-MS, machining cell, BN station | as above: about $1,900-2,400 | — |
| **P4: switch-rated receptacles with padlock pawls**, or lockable disconnects | Required where the plug isn't under exclusive control: (a)(2)(iii)(A), (c)(2)(iii) | about 4 | rePowder (2), 68FM-100, DED | [Meltric DS series](https://www.mrosupply.com/products/96743361/as-markdown/), 30 A: $205-394 (snippets); the rePowder's 32 A plugs need the next size, price not found | — |
| **P5: Kardex main switch confirmed lockable; lift parking or block; suppression lockout** | Required: (c)(2)(iii), (d)(5)(i) | 2 (13) | each Shuttle | ask Kardex with the quote | Kardex service visits under (f)(2) |
| **P6: lockable cover for the MiR250's battery lever**; a lockable breaker on any inverter or pack | Required: (d)(3)-(d)(4) | 3 | each MiR250 | ask MiR; otherwise about $50-100 each (*ours*) | — |
| **P7: lockout status into the controller and dashboard** | Recommended: supports the notices in (c)(9) and keeps runs from waiting on a locked machine; not a substitute for a lock | about 50 points (about 550 in the array) | every P1, P2, P5 and P6 point | auxiliary contacts about $20-40 each, I/O about $1,000-3,000 (*ours*) | checked at the annual inspection |
| **P8: sources labelled at every panel, tray and Shuttle**; lockout downstream of the transfer switch | Required: (d)(3), all sources; 1910.333(b)(2) | every panel; 12 trays; 2 Shuttles | panels, trays, Shuttles | about $100-300 of labels (*ours*) | update with the electrical drawings |
| Lockout stations, covered, ten-lock | Recommended. (c)(5)(i) requires the devices; a station is the usual way to keep them at hand | 2 | by the Shuttles; the powder area | [Master Lock 1483BP410](https://www.zoro.com/master-lock-lockout-station-wall-mounted-10-lock-covered-station-with-410red-zenex-thermoplastic-padlocks-1483bp410/i/G1725577/), $321 (snippet), with ten padlocks | restock after use |
| Personal padlocks, keyed differently | Required: (c)(5)(i)-(ii) | 50, of which 20 come with the stations | issued to each authorized person | [Master Lock 410RED](https://www.masterlock.com/products/product/410RED), $19.64 list; about $590 for 30 | replace lost locks, about $100 a year (*ours*) |
| Operations locks, keyed alike (third colour) | Required for group work: (f)(3) | 10 | in the stations | the same Zenex padlock, keyed alike: about $200 | — |
| Group lockout boxes | Required for group work: (f)(3)(ii)(D) | 2 | in the stations | [Master Lock 498A](https://zoro.com/master-lock-lockout-tagout-portable-group-lock-box-steel-hinged-12-padlocks-6-in-x-925-in-x-375-in-red-498a/i/G1073861), $56.49 (snippet) | — |
| Hasps | Required where several people lock one point: (c)(5), (f)(3) | 12 | stations | [Master Lock 420](https://www.masterlock.com/products/product/420), $7.20 list | — |
| Breaker lock-offs | Required: (c)(5)(i) | 24 | stations; spares at P2 | [Master Lock 493B](https://www.zoro.com/master-lock-circuit-breaker-lockout-standard-single-and-double-toggles-493b/i/G1042212/), $8-11 (snippet); check the fit when the panels are chosen | — |
| Universal valve lockouts | Required where a valve can't take a padlock: (c)(5)(i) | 10 | stations | [Master Lock S3068](https://www.masterlock.com/products/product/S3068), $55.55 list | — |
| Plug lockouts | Recommended where a plug can't stay in hand: (a)(2)(iii)(A) | 10 | stations | [Master Lock 487](https://www.masterlock.com/products/product/487), $19.04 list | — |
| Cylinder valve lockouts | Recommended where the cylinder valve is the isolation point | 4 | powder-area station | [Master Lock S3910](https://www.zoro.com/master-lock-pressurized-gas-valve-lockout-use-for-up-to-3in-dia-valves-s3910/i/G208576397/), $23.39 (snippet) | — |
| Pneumatic quick-disconnect lockouts | Recommended | 6 | stations | [Brady 65645](https://mc-mc.com/Product/brady-65645), about $111 for six (snippet) | — |
| Tags with 50 lb ties | Required: (c)(5)(ii)(C)-(D), (c)(5)(iii) | 120 | stations | [Master Lock 497A](https://www.masterlock.com/products/product/497A), 12 for $15.15 (snippet) | about $50 a year (*ours*) |
| Voltage tester and proving unit | The tester is required for electrical verification: 1910.333(b)(2)(iv)(B). The proving unit is recommended (NFPA 70E's live-dead-live check) | 2 each | stations | [Fluke T6-1000](https://www.cdw.com/product/fluke-networks-t6-1000-electrical-tester/7213910), $349.99 (snippet); [Fluke PRV240FS](https://www.mouser.com/ProductDetail/676-PRV240FS), $236.88 (snippet) | calibration, about yearly |
| Training: authorized, affected, everyone else | Required: (c)(7)(i)-(iv) | all staff and remote operators | — | online courses $29-99 a seat (e.g. [Lion OSH 270](https://lion.com/OSH270)); OSHA's 7115 course $275-305 for the program lead (snippets); plus each machine's check-off | 2-4 h per authorized person per machine at the start; retraining on change (*ours*) |
| Annual periodic inspection | Required: (c)(6) | each procedure, yearly | at the machines | — | 20-40 h a year (*ours*) |
| Contractor procedure exchange | Required: (f)(2) | each service visit | — | — | about 15 min a visit (*ours*) |

**Totals, roughly** (*ours*):
- **Two Shuttles and the floor:** about $19,000-32,000. Of that:
  - the two P2 boards are $6,000-12,000;
  - the stations, locks, devices and testers about $4,000;
  - the rest is P1, P3, P4, P6 and P7.
- **The 13-Shuttle array:** about $150,000-270,000, almost all of it 352 tray switches, 13 boards and their status
  contacts. At that scale, ask whether the tray box can be bought with the switch in it.

## 9. Questions for a safety professional or the fire marshal

1. **A tray is one machine with two sources and many instruments.** Is P1, on the UPS's output with the battery still
   charged inside the unit, an acceptable energy-isolating device, given that the battery can't reach the backed
   branch? Or must the battery also be disconnected?
2. **Once a tray is on Kardex's cart and away from the Shuttle,** may its CombiTac plug count as "cord and plug" under
   (a)(2)(iii)(A), so that P1 is the tray's only lock?
3. **Is the inside of a Shuttle with inert-gas suppression a permit-required confined space** (1910.146)? Who may
   enter it: only Kardex's technicians, or our trained staff too?
4. **Which tasks at the opening are minor servicing** under (a)(2)(ii), done under alternative measures (the light
   curtain and safety-rated stops) rather than a lockout? Examples: clearing a tipped jar, swapping a sieve, wiping a
   window.
5. **Is a post to the dashboard and the on-call channel** enough notice to remote operators under (c)(9)? And who may
   authorize removing an absent person's lock under (e)(3), in a lab that runs round the clock?
6. **For the fire marshal: how is the array's suppression locked out for maintenance?** Is a supervised lockout valve,
   a trouble signal and a fire watch expected while a unit is out of service? Does that differ for nitrogen and for
   argon (IG-01)?
7. **With a standby generator,** what labelling does the city want at panels fed through the transfer switch, and is
   locking downstream of it acceptable?
8. **For the fire marshal: may the emergency shut-off** where the argon line comes in ever be padlocked for
   maintenance, or must it always stay free for the fire department, with lockout done at P3's valves instead?

## Sources

- **This repo,** PR #318's branch: [`notes/ups.md`](../notes/ups.md), [`notes/coupling.md`](../notes/coupling.md),
  [`notes/services.md`](../notes/services.md), [`notes/voltage.md`](../notes/voltage.md),
  [`notes/maintenance.md`](../notes/maintenance.md), [`notes/machining.md`](../notes/machining.md),
  [`notes/atomizer_automation.md`](../notes/atomizer_automation.md),
  [`out/naming/registry.md`](../out/naming/registry.md), and the [README](../README.md).
- **This repo,** PR #344 and the branches stacked on it, at
  [`a8c4d41`](https://github.com/vertical-cloud-lab/byu-vcl/tree/a8c4d41/facility):
  [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md),
  [`needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md),
  [`utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md),
  [`sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md),
  [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md).
- **OSHA:**
  - [29 CFR 1910.147](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) and
    [1910.333](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.333);
  - [CPL 02-00-147](https://www.osha.gov/sites/default/files/enforcement/directives/CPL_02-00-147.pdf), the
    enforcement directive (2008), chapter 3 on grouping procedures and on the periodic inspection;
  - the [2019 request for information](https://www.osha.gov/laws-regs/federalregister/2019-05-20) on control-circuit
    devices and robots;
  - the [2024-10-21 letter](https://www.osha.gov/laws-regs/standardinterpretations/2024-10-21) on alternative methods.
- **Utah:** [UOSH's state plan](https://www.osha.gov/stateplans/ut) and
  [R614-1-4](https://www.law.cornell.edu/regulations/utah/Utah-Admin-Code-R614-1-4).
- **The machines' makers:**
  - Vertiv's [GXT5 Li-ion](https://www.vertiv.com/4a4960/globalassets/shared/liebert-gxt5-lithium-ion-ups-installeruser-guide-120v-input-120v-output-1000-3000va-sl-70908.pdf)
    and [PSI5 Li-ion](https://www.vertiv.com/4acdbd/globalassets/shared/vertiv-liebert-psi5-lithium-ion-user-guide-en-sl-70806.pdf)
    user guides;
  - MiR250 [power connection](https://mirsupport.netlify.app/manuals/mir250/manual/batteries_and_charging/power_connection)
    and [battery swap](https://mirsupport.netlify.app/manuals/mir250/manual/batteries_and_charging/battery_fast_swap)
    pages (MiR-branded, not on MiR's own domain).
- **Standards news:** [ANSI on Z244.1-2024](https://blog.ansi.org/ansi-assp-z244-1-2024-hazardous-energy-lockout-tagout/);
  [Safety+Health on OSHA's regulatory agenda](https://www.safetyandhealthmagazine.com/?p=56252) (snippets).
- **Vendor pages** as linked in [§8](#8-the-table).
