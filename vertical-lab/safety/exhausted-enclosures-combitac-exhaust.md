# Exhausted weighing enclosures, and an exhaust line through the tray docks (#461)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

Sterling's request (#461, from the list of standard lab items the #303 design doesn't cover yet): exhausted enclosures
where powder is weighed, and "we probably want the option for exhaust in the combitac setups": any tray (doser,
weighing, etching, furnace) exhausted while docked, in its slot and in the picking bay.

This note stays on that topic. Eyewash, showers, extinguishers, PPE and gowning are #452's. Physical items to place are
in [`placements/exhausted-enclosures-combitac-exhaust.tsv`](placements/exhausted-enclosures-combitac-exhaust.tsv). The
code is `coupling.py`'s exhaust section (`EXH`, `EXH_TRAYS`, `EXH_SEQUENCE`, `exhaust_line()`, `exhaust_parts()`):

```bash
xvfb-run -a python3 coupling.py exhaust      # out/coupling_exhaust.json and the two stills below
python3 coupling.py exhaust --no-render      # the numbers only
```

**Building assumptions** (from #343 and PR #344): about 36 ft clear, with the Shuttles at the model's 9.15 m (30 ft;
[`vlm.py`](../vlm.py) `UNIT_H`) under roof steel at 10.97 m ([`setup_lab.py`](../setup_lab.py) `Z_CEIL`). PR #344's
[`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
puts 13 units of 10.5 m under 36 ft for its 352-tray array; that is the array's height, not the model's;
3,000-10,000 ft² of floor ([`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md)).
Round 11's two Shuttles are what is sized here. Altitude matters for fans: air at about 1,400 m (Lehi, Provo) is
1.02 kg/m³, not sea level's 1.20.

**Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:** the longest
branch drops 9 m, not 10, so it loses 2.5 kPa, not 2.7, and the powder fan needs 5.8 kPa and 1.7 kW, not 5.9 and 1.8.
Over a unit there is now 1.82 m to the roof steel, not 18 in; the header stays at the floor for its cleanouts and the
collector.

![Docked: the CombiTac head and the duct nose mated, the damper open, the tray's flap pulled open](../out/vlm_coupling_exhaust_still.png)

![Pulled back: both ends of the exhaust line shut](../out/vlm_coupling_exhaust_open.png)

## Short answer

- **Nothing in the design is exhausted where powder is weighed.** The doser's balance on tray B sits in a clear draft
  shield with no airflow; the glovebox's balance on tray K is in nitrogen. No tray enclosure is ducted, and no dock
  carries exhaust. The one tray hood (Sentry Air, tray M) is ductless and blows back into the VLM.
- **Weighing:** put tray B's doser, balance and press filling in a ventilated enclosure at **60-80 fpm (0.30-0.41 m/s)
  at the hatch the arm reaches through**, alarmed below 50 fpm (Labconco's balance-enclosure figures). The glovebox
  needs nothing more. A person who weighs powder by hand does it in a **ducted** 3 ft balance enclosure, never a
  recirculating one.
- **Stäubli has no CombiTac module that can carry exhaust.** Its largest bore is 8 mm. A tray's 160 m³/h through 8 mm
  would be about 880 m/s.
- **So the exhaust gets a dock of its own:** a 2 in stainless nose with a conductive face seal, beside the CombiTac
  dock on the far side of the column's service riser. Because the riser is in the way, it can't ride the CombiTac's
  carriage; it has its own 30 mm stroke, run in the same docking cycle.
- **Flow: 160 m³/h (94 cfm) a tray**, what a 2 ft balance enclosure draws at 80 fpm. In a 2 in tube (48.4 mm bore)
  that is **24 m/s**, above the 4,500 ft/min (23 m/s) the Aluminum Association asks for in aluminium dust ducts.
- **Two systems, never mixed:** *powder* trays (B, E, I, M) go to a dedicated aluminium-dust system; *fume* trays (C,
  F, G, H: printers, furnace, resin and IPA, flux) go to a separate fan. Each slot's branch has a normally closed damper
  that opens only once mated, and closes before the tray leaves. The bay's dock has one damper for each system.
- **Down, not up.** Each branch drops in its own 2 in downcomer inside the column to a header at the floor. Over a
  9.15 m unit under 36 ft clear there is 1.82 m to the roof steel, so a header would fit, but its cleanouts would be
  30 ft up, out of reach over the units, and the collector's sludge has to come out daily, so it belongs at grade.
- **The collector:** the facility docs already settle it: outside, or a wet-type collector listed for the dust indoors,
  interlocked to water and airflow, its sump vented for hydrogen. For 640 m³/h (377 cfm), a wet separator of the Ruwac
  NA class, isolated from the header by a DN100 passive flap valve, the smallest size found.

## 1. What already exists

| Where | What the design has | Exhausted? | Source |
|---|---|---|---|
| Tray B (R3): the multi-doser over the A&D HR-202i | our draft shield, a clear box round the dose zone; the balance's own glass doors | **no**: a draft shield, not an enclosure with airflow | [`notes/multidoser.md`](../notes/multidoser.md#round-14-a-dose-post-a-nest-that-holds-the-vessel-our-draft-shield-pr-318-2026-11-20), [`doser_shield.py`](../doser_shield.py) |
| Tray B: the vacuum press's die | pumped through the CombiTac's vacuum line | the die is evacuated; filling it is open powder | [`notes/coupling.md`](../notes/coupling.md#vacuum-2026-11-20) |
| Tray K (2R1): the balance in the glovebox | nitrogen glovebox, antechamber pumped through the vacuum line | not needed: an inerted enclosure | [`notes/voltage.md`](../notes/voltage.md), [`notes/coupling.md`](../notes/coupling.md#which-trays-carry-it) |
| Tray M (2R3): Sentry Air SS-224 ductless hood | HEPA/carbon, 100 fpm with HEPA | **no**: "a ductless hood returns its air to the room: on a tray, into the VLM" | [`notes/instruments_r7.md`](../notes/instruments_r7.md) |
| Tray E (R4): the Mastersizer's Aero S | Malvern's own vacuum extraction unit | into the VLM; its flow not checked | [README](../README.md) (tray needs) |
| Floor: Labconco Protector XStream 4 ft hood | ducted, 440 CFM (Weck's etch, BN spraying, the waste station) | yes | [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust) |
| Floor: the ICP-MS's HEMCO UniFlow 6 ft hood | ducted trace-metals hood | yes | [`notes/icpms.md`](../notes/icpms.md) |
| Floor: the sieving cell | downdraft enclosure, "extraction through the roof" | yes, but no flow or collector named | [`notes/alloy_print.md`](../notes/alloy_print.md) |
| Inside each Shuttle | forced ventilation for heat: #318 recommends 700-1,400 m³/h | heat only, not contaminants | [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust) |
| The CombiTac coupling | power, Ethernet, air, N₂, chilled water in and out, vacuum (UCT08 on B, K, M and the bay) | **no exhaust** | [`notes/coupling.md`](../notes/coupling.md) |

**What the facility docs already settle** (PR #344, cited, not redone):
- **Open powder only inside inerted enclosures or under local exhaust**
  ([`zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)).
- **Dust collectors outside the building, or a listed wet-type collector indoors.** Explosion venting or isolation on a
  dry collector. A wet collector is interlocked so the process can't run without exhaust and water, and its sump is
  vented for hydrogen when it stops (same table; IFC chapter 22; AA F-1).
- **Utah enforces NFPA 484** through its 2024 IFC (Table 2205.1), though NFPA 660 replaced it in 2024. A dust hazard
  analysis comes before start-up ([`facility/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building)).
- **Exhaust in total:** 2,000-4,000 CFM for round 11, with matching heated make-up air. #318 gives a flow only for the
  hood ([`needs.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust)).
  This note's 1,280 m³/h (750 cfm) fits inside that range, but it is new.
- **Standby power** for an H room's exhaust, and **alarms** for the dust collector to people on call
  (`zoning-and-safety.md` §3).

## 2. Where powder is weighed, and what each spot needs

| Spot | What happens | Needs | Target |
|---|---|---|---|
| **Tray B: the doser over the HR-202i (0.1 mg)** | powder falls 45 mm from the auger into a cup inside the draft shield; the cups are weighed again after the press fit; the arm's daily check with a 100 g weight | **a ventilated enclosure round the doser, balance and press filling**, exhausted through the dock | 60-80 fpm at the hatch, alarm below 50 fpm. The draft shield stays, so the pan sees little of the flow |
| **Tray K: the glovebox's balance** | weighing under nitrogen | nothing more: inerted is the control | the glovebox's own O₂ and dew point |
| **A person weighing by hand** (receiving, repacking, spills, a quick check) | not drawn in #318; the design has no manual balance | **a ducted 3 ft balance enclosure** in the powder room, on the powder system | 60-80 fpm |
| **Floor: the sieving cell** | fractions into jars (not weighed in the drawings) | its downdraft extraction ducted to the powder system | not set in #318 |

**Face velocity.** Labconco: balance enclosures "are most commonly operated at 60 to 80 fpm", "the minimum
recommended face velocity of 60 fpm provides an additional margin for safety", and an airflow monitor should alarm
"should velocities fall below 50 fpm" ([white paper](https://www.labconco.com/download/advances-in-ventilated-balance-enclosure-technol/206)).
It is lower than a fume hood's 80-100 fpm ([ANSI/ASSP Z9.5, as AIHA summarises it](https://synergist.aiha.org/201808-flexible-and-user-friendly),
snippet), because faster air disturbs the balance. ACGIH's capture velocities agree: 50-100 fpm for a release "into
quiescent air", 100-200 fpm for filling a vessel ([ACGIH via Penn State, Table 6.1](https://www.me.psu.edu/cimbala/me405/Links/Chapter_06_Tables_and_figures.pdf)).

**What the hatch can be.** At 160 m³/h a tray:

| Face velocity | m/s | Largest hatch opening |
|---|---|---|
| 60 fpm | 0.30 | 0.146 m² |
| 80 fpm | 0.41 | **0.109 m²**, for example 450 × 240 mm |
| 100 fpm | 0.51 | 0.087 m² |

With the hatch shut (dosing in the slot), a small HEPA-filtered bleed on the enclosure lets the same 160 m³/h in, so
the duct never drops below its conveying velocity, and the dose zone stays inside the draft shield (ours).

**Not recirculating, for this powder.** Labconco's Filtered Balance *System* recirculates HEPA-filtered air into the
room; its Filtered Balance *Station* is ducted out (same white paper). OSHA reads NFPA 484 (2015) as not permitting
"indoor dry-type dust collectors for aluminum" (§9.4.13.15.1), and as prohibiting "self-contained dry down draft
benches for the collection of combustible metals" (§9.4.13.15.3)
([OSHA interpretation, 2016-05-23](https://www.osha.gov/laws-regs/standardinterpretations/2016-05-23)). A HEPA
filter collecting aluminium fines indoors looks like the first; the tray M hood is the same question (§7).

## 3. Can a CombiTac module carry it? No

- **CombiTac's largest bore is 8 mm.** Stäubli's overview gives the uniq pneumatic coupling a "Nom. Ø contact 3 mm -
  8 mm" and the fluid coupling 3-6 mm ([CT-Overview 11014010-en](https://www.staubli.com/content/dam/spot/CT-Overview-11014010-en.pdf));
  the main catalogue has no LCT08 or UCT10 and nothing with a KF flange
  ([`notes/coupling.md`](../notes/coupling.md#the-module-an-open-flow-uct08-pair-which-staubli-rates-to-14-mbar)).
  The vacuum line already uses that 8 mm (UCT08).
- **Stäubli's large bores are single, hand-made couplings,** not plate modules: GPL DN25-50 and RVS DN33 for air; its
  RMI multi-coupling plates stop at 16 mm (search snippets only; staubli.com refused automated access).
- **Other straight-push docks looked at:**
  - ATI's V200A tool-changer module has "(1) 2" NPT axial pass-through port" for "pass-through vacuum service"
    ([ATI](https://www.ati-ia.com/products/toolchanger/QCModule.aspx?ID=V200A)). It mates on a straight push, but it
    is built into a locking tool changer, and a self-closing port isn't stated.
  - Split butterfly valves (ChargePoint PharmaSafe, DN50 and up) seal both halves apart: "Each unit is sealed and
    cannot be opened unless they are docked together"
    ([brochure](https://www.hpcimedia.com/images/PDF/PharmaSafe.pdf)). But they are made for contained powder
    transfer, with a rotating disc and a locked dock. Too much for an exhaust branch.

## 4. The duct dock (ours)

`coupling.exhaust_parts()`, slot frame (x towards the side wall, y along the tray, z up from the tray's underside, mm).

**Why it can't share the CombiTac's carriage.** The CombiTac dock fills y 170-442. Its +y end is 19 mm from the bay's
shutter. The column's service riser stands in the cavity behind the wall at y 65-145 (`context_parts()`). The exhaust
dock goes on the other side of the riser, at y −25, and any tie between the two carriages would cross the riser. So the
nose has its own drive, and the controller runs it inside the CombiTac's cycle (`EXH_SEQUENCE`).

| Part | What, where | Why |
|---|---|---|
| **On the tray: the port** | a flat face, Ø96 mm, 48.4 mm bore, at the mating plane (6 mm inside the tray's side, like the CombiTac faces), on a 14 mm block and a bracket on the tray floor; the rim cut round it | nothing stands proud of the tray's side; a face seal takes the tray's 2.9 mm stop error easily |
| **On the tray: the flap** | a Ø47 mm disc hinged at the top of the bore, 54 mm behind the face, held shut by a light spring; the dock's suction pulls it open | the tray's enclosure is closed whenever the dock's damper is, and in transit; it also stops backflow into the tray |
| **The nose** | a 57 mm stainless sleeve on a conductive silicone lip seal (Ø66/52 mm). The seal touches with 6 mm to go and is squeezed 6 mm. The nose slides over a fixed 2 in tube, with an overlap of 18 mm mated and 45 mm pulled back | no flexible hose: the IFC allows hose only "for connections and isolation", static-dissipative, grounded and at most 18 in |
| **Its drive** | two Ø16 mm pneumatic cylinders, 30 mm stroke, behind the side wall; their rods through the wall to the nose's collar; end sensors on both | 30 mm is enough: the seal is 18 mm clear of the tray's side pulled back, as the CombiTac's pins are (18.6 mm). Air is already at the dock |
| **The fixed tube, elbow and damper** | through a Ø64 mm window in the side wall; a 0.9 D elbow to −y; a **normally closed damper, spring return**, in the −y run | shut whenever not mated, and on loss of power or air |
| **The flow switch** | on the run before the damper | no flow, no process (§5) |
| **The downcomer** | its own 2 in tube down the column's cavity, in a lane further out in −y for each higher slot, so no branch crosses another | each branch is either off or at its full 160 m³/h, so it never runs below conveying velocity |
| **Bonding** | a green-yellow strap from the nose's collar to the wall flange; the tray is earthed through the CombiTac's PE pin, which mates first | everything conductive and bonded below 10⁶ Ω (NFPA 660 draft, 9.6.6.1.3) |

**Forces.** Suction pulls the nose onto the tray: 6.8 N at 2 kPa over the seal. The cylinders only squeeze the seal.

**On every powered tray, the same port.** The 12 powered trays all get the port, blanked on the 4 without exhaust
(A, D, K, L). Any tray can then stand in the bay, as with the vacuum carrier.

**In the bay,** the dock has two dampers after the elbow, one per system. The dock reads the tray's class over the
tray's network link and opens only the matching one. A tray of class "none" opens neither.

**The sequence** (`coupling.EXH_SEQUENCE`):
1. The CombiTac head mates (PE first, LMFB last). The nose runs its 30 mm in the same cycle.
2. The dock reads the tray's class.
3. The matching damper opens, and suction pulls the tray's flap open.
4. The flow switch must see the branch's flow, and the tray's own enclosure gauge its negative pressure, before the
   tray may open powder or heat anything.
5. Letting go: the process stops, then 60 s of purge (about 4 volumes of a 0.6 m³ enclosure). The damper shuts, and the
   flap falls shut. Then the nose pulls back, then the CombiTac head.
6. Power or air lost, or a fire or spark alarm at the collector: every damper shuts on its spring.

**Not changed:** the CombiTac frames, modules, plate and dock. The class and the flap need no new contacts: the class
comes over Ethernet, and the interlock is local to each tray (its own flow switch and gauge).

## 5. Flow per tray, and the duct

`coupling.exhaust_line()` ([`out/coupling_exhaust.json`](../out/coupling_exhaust.json)). Losses are taken in velocity
pressures for each fitting (ours, rules of thumb), with Swamee-Jain friction, 0.05 mm roughness, and air at 1.02 kg/m³.

| | Value | Basis |
|---|---|---|
| Flow per tray | **160 m³/h (94 cfm)** | a 2 ft balance enclosure at 80 fpm draws 95 cfm (Labconco, above) |
| Branch duct | **2 in OD stainless, 1.2 mm wall (48.4 mm bore)** | |
| Branch velocity | **24.2 m/s (4,760 ft/min)** | at least 4,500 ft/min for aluminium fines ([AA F-1](https://www.aluminum.org/sites/default/files/2021-11/Safe_Handling-Aluminum_Fine_Particles.pdf): "a minimum velocity of 4500 f.p.m. should be maintained in the conveying ductwork"); the 2024 IFC's Table 2203.3.1.2 lists 4,000 ft/min for "aluminum and magnesium powder" |
| Friction | 144 Pa/m | |
| One branch, tray to the header | 1.8 kPa with a 4 m drop; **2.5 kPa with a 9 m drop** (the top slots of a 9.15 m unit, under the drive bay at 8.89 m): 9.6 m of duct at 144 Pa/m (1,385 Pa) + 1,161 Pa of fittings = 2,546 Pa (ours, `exhaust_line()`'s formula; its default is still a 10 m riser, 2,690 Pa, in the JSON) | fittings 3.9 velocity pressures: outlet, flap, port, sliding joint, three elbows, damper, junction |
| Powder header | **DN100 (98 mm bore), 23.6 m/s at 640 m³/h**, 57 Pa/m | the smallest passive isolation flap valve is DN100 (§6) |
| Bleed at the header's far end | 640, 480, 320, 160, 0 m³/h with 0-4 trays open | holds 23 m/s in the header whatever is docked |
| Fume branches | 3 in downcomers (73 mm), 10.6 m/s; a 5 in header | no conveying velocity needed |

**Inside a tray**, the enclosure's own outlet is a short 2 in duct from its wall to the port, through the flap's
housing. A tray's enclosure is drawn in the stills only as a hint.

## 6. Down the VLM to the collector

**The route.** Each branch drops in its own 2 in downcomer inside the column's 108 mm cavity behind the side wall. They
leave the unit at its foot, beside the existing service riser and the vacuum line's DN25 riser, which also come from the
floor ([`notes/coupling.md`](../notes/coupling.md#the-pump-a-scroll-on-the-floor-one-per-shuttle)).

| Column | Powder downcomers | Fume downcomers |
|---|---|---|
| Shuttle 1, rear (R1-R4) | B (R3), E (R4) | |
| Shuttle 1, front (F1, F2) and its bay | the bay | C (F1), F (F2), the bay |
| Shuttle 2, rear (2R1-2R4) | M (2R3) | H (2R4) |
| Shuttle 2, front (2F1, 2F2) and its bay | I (2F2), the bay | G (2F1), the bay |

That makes 6 powder and 6 fume downcomers, at most about 9 m each (from under the drive bay at 8.89 m).

**Why down, not up:**
- **The reach, more than the sprinklers.** Under 36 ft clear, a 9.15 m unit leaves 1.82 m to the roof steel
  (10.97 − 9.15 m), more than NFPA 13's 18 in under the deflectors (`facility/README.md`) or ESFR's 36 in, so a header
  would fit over the units. But nobody can reach it there (`working-at-height.md` §3), and its cleanouts and dampers
  need reaching. (With PR #344's 10.5 m units only the 18 in was left, which is what this bullet first said.)
- **The collector belongs at grade.** AA F-1 has its sludge out daily, and a roof is the wrong place for daily wet
  work, or for water in a Utah winter.
- **Cleanouts at the floor.** The IFC asks for cleanouts (2203.3.3), and at the floor they can be reached.
- **The fume system** can go up to a roof fan instead, if the building suits it.

**The dampers.** Each branch's own damper is at its dock, normally closed, opened only once mated, and closed before the
tray leaves (§4). With every dock shut, the bleed at the header's far end carries the whole 640 m³/h. So the collector
sees a constant flow, which suits a wet collector's scrubbing, and the header never slows.

**The powder system, in order:**
1. **The DN100 floor header**, all metal, lap joints facing the flow, as few bends as possible, cleanouts (AA F-1; IFC
   2203.3.2-2203.3.3).
2. **A passive explosion-isolation flap valve, DN100,** where the header leaves the building. Fike's RICO Ventex ESI
   starts at DN100 and has a "Metallic dust (Aluminium)" row; "the pressure wave pushes the closing device (without
   externel energy supply) against the valve gasket"
   ([datasheet](https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf)).
   Rembe's Q-Flap starts at DN140 (snippet). Whether a wet collector needs it is a question for §8.
3. **A wet collector,** outside on the exterior wall by the powder room, or indoors if it is listed for this dust.
   - The 2024 IFC (§2203.3.1.1): "Dust collectors shall be located outside of buildings". One exception is "Wet-type
     dust collectors specifically listed for the type of dust conveyed", indoors per the maker's instructions
     ([the rewritten chapter, as Houston's code memo reproduces it](https://www.houstonpermittingcenter.org/media/9351/download);
     its numbers match the 2024 IFC; ICC's own text wasn't readable).
   - NFPA 660's metals chapter (second draft): "Dry-type collectors shall be located outside in a safe location". Its
     annex: with bag or media collectors on metal fines, "an eventual explosion can be expected"
     ([NFPA report](https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_CMM_SD_SRReport.pdf)).
   - **Size:** 640 m³/h, about 1.8 kPa (assumed). Ruwac's NA 35 wet separator is "especially suitable for ... aluminium
     dust", in a series spanning 130-350 m³/h
     ([DirectIndustry](https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html),
     snippet). So it is one per Shuttle, or one larger unit for both.
   - Diversitech's Typhoon WX-1200 is an "Explosion Proof Wet Dust Collector" for 1,200 cfm, at USD 23,331.60
     (snippet; the page is gone). It is too big for 377 cfm, but it gives the price class.
4. **The fan, on the clean side** (AA F-1): 640 m³/h at about **5.8 kPa (23 in w.c.)**: the 9 m branch's 2,546 Pa,
   the header's 1,000, the flap valve's 300, the collector's 1,800 and the stack's 150. That is 1.7 kW at the shaft
   (0.178 m³/s × 5,796 Pa / 0.6, ours), so a 3 kW
   spark-resistant pressure blower, unless the separator has its own. It runs 3-4 minutes before powder work and at
   least 2 hours after (AA F-1).
5. **The wet collector's own rules** (AA F-1; [`zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion)):
   - interlocks so no process runs without airflow and water;
   - the sump vented automatically when it stops, because water and aluminium make hydrogen. UL reports an explosion
     at a Shanghai AM plant where water "contacted aluminum alloy powder inside the collector"
     ([UL](https://www.ul.com/thecodeauthority/knowledgecenter/code-requirements-industrial-additive-manufacturing-and-3d-printing-equipment));
   - sludge out daily, as hazardous waste;
   - **dedicated to aluminium**: AA F-1, "Dust collection systems handling aluminum or aluminum alloy dusts should be
     dedicated for that use only". The lab's Cu-alloy powders would need their own system or a strip-down between
     families (AA F-1). The waste note already keeps Al from Cu ([`notes/waste.md`](../notes/waste.md)).

**The fume system:** 6 downcomers, a 5 in header, and a fan of 640 m³/h at about 0.9 kPa (0.3 kW at the shaft),
discharging above the roof. IPA, resin and flux never reach the powder system.

## 7. The other trays

| Tray | Class | What the branch serves |
|---|---|---|
| B | powder | the doser, its balance and the press's die filling |
| E | powder | the Aero S's extraction: through the dock, not into the VLM (Malvern's flow not checked) |
| I | powder | the two SnowPods: loading, unpacking and sieving their powder |
| M | powder | the Carvera milling aluminium; the ductless hood made ducted, or kept off powder |
| C | fume | the two Bambu printers |
| F | fume | the furnace's vent and the hot mounting press |
| G | fume | the Form 4s' resin and the Form Wash's IPA |
| H | fume | the reflow oven's flux |
| A, D, K, L | none | port blanked |

**Etching** stays in the ducted floor hood (Weck's reagent, an oxidiser). If an etch tray is ever made, it is a *fume*
tray, and its acid fumes need a third class, or the floor hood's exhaust: not the powder system, and not with IPA.

## 8. The bill

Prices are as seen on 2026-12-01; "ours" means a part we design, so it has no quote. Counts are for round 11's two
Shuttles.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
|---|---|---|---|---|---|
| Ventilated enclosure round the doser, balance and press filling, with a hatch and a HEPA bleed | **Required** for open powder on a tray: open powder only inerted or under local exhaust (`zoning-and-safety.md` §3; SDS; IFC ch. 22) | 1 | tray B | ours, about USD 3,000-5,000. For scale, Fisher lists Labconco's ducted 3 ft Filtered Balance Station from USD 8,040 (search snippet; [the XPert family at Fisher](https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962)) | face-velocity check each year, and after any change |
| Enclosure or hood with a hatch on the other powder trays | **Required**, same rule | 3 | trays E, I, M | ours, about USD 2,000-5,000 each | as above |
| Hood or canopy on the fume trays | Recommended (furnace, IPA, flux, FDM) | 4 | trays C, F, G, H | ours, about USD 1,000-3,000 each | as above |
| Airflow monitor on each exhausted enclosure, alarming below 50 fpm | Recommended (Labconco, above); the interlock in `EXH_SEQUENCE` | 8 | each exhausted tray | about USD 300-600 each (not quoted) | a test each month |
| Tray port, flap and bracket (blanked where unused) | Recommended: any tray can stand in the bay | 12 | every powered tray | ours, about USD 300-600 each | flap and spring checked at each tray service |
| Duct dock: nose, seal, cylinders, damper, flow switch | **Required** to exhaust a docked tray; dampers that close on undocking (#461) | 8 slots + 2 bays (the bays with 2 dampers) | right-hand side wall, y −25 mm of the slot frame | ours, about USD 2,000-3,500 each (not quoted); CombiTac has no module for it ([Stäubli](https://www.staubli.com/content/dam/spot/CT-Overview-11014010-en.pdf)) | seal replaced on wear; damper stroke-tested each month |
| 2 in stainless downcomers (powder) | **Required:** 4,500 ft/min (AA F-1); metal duct, bonded, cleanouts (IFC 2203.3.2-2203.3.3, 2203.4.2) | 6, up to 9 m each | the columns' cavities | about USD 1,000-2,000 each installed (estimate) | inspect and clean as the DHA sets |
| 3 in downcomers (fume) | Recommended | 6 | the columns' cavities | about USD 800-1,500 each (estimate) | |
| DN100 powder header with cleanouts, and a bleed damper at its far end | **Required** (same rules) | about 20 m, 1 bleed | at the floor, along the Shuttles to the exterior wall | about USD 5,000-10,000 (estimate) | cleanouts opened as the DHA sets |
| Passive isolation flap valve, DN100 | Probably required: NFPA 660's draft 9.8.2.1 protects equipment over 8 ft³ with an explosion hazard, and isolation keeps a collector's explosion out of the process (NFPA 69). Ask (§9) | 1 | where the header leaves the building | price not found ([Fike/RICO Ventex ESI](https://my.fike.com/_fike_docs/New_Docs_System/Explosion%20Protection/Explosion%20Isolation/Ventex%20Type%206/Ventex/Datasheets/ET0412GB_VENTEX_ESI_06112019.pdf)) | inspection each year per the maker |
| Wet collector for aluminium, about 640 m³/h | **Required:** outside, or listed wet-type indoors (IFC 2203.3.1.1); interlocks, sump vent (AA F-1; `zoning-and-safety.md` §3) | 1 (or 2 of the Ruwac NA 35 class) | outside, on the exterior wall by the powder room | about USD 20,000-30,000 ([Diversitech WX-1200](https://www.airpurifiersandcleaners.com/diversitech-wx-1200-wet-dust-collector) at USD 23,332, snippet; [Ruwac NA 35](https://directindustry.com/prod/ruwac-industriesauger-gmbh/product-196384-1979840.html), price not found) | **sludge out daily** (AA F-1), as hazardous waste; water topped up; fan runs 2 h after powder work |
| Spark-resistant fan on its clean side, 640 m³/h at about 5.8 kPa | Recommended (AA F-1), unless part of the separator | 1 | with the collector | about USD 3,000-8,000 (estimate). [Global Industrial HADP9](https://www.globalindustrial.com/p/hazardous-location-blower-hadp9-12-hp-1-ph-explosion-proof-ccw-top-horizontal) is AMCA Type B at USD 1,609, but only 1 in of static | about 1.7 kW running: about USD 1,350 a year at USD 0.09/kWh, continuous (1.72 kW × 8,760 h × USD 0.09) |
| Fume fan and stack, 640 m³/h at 0.9 kPa | Recommended | 1 | roof, or the wall with a stack above the roof | about USD 3,000-8,000 (estimate) | about 0.3 kW |
| Heated make-up air for the added 1,280 m³/h (750 cfm) | Required with the exhaust; already in `needs.md`'s total | | the make-up air units | inside `needs.md`'s figures | gas heat in winter |
| Ducted 3 ft balance enclosure for weighing by hand | Recommended: not recirculating, for aluminium (OSHA 2016 on NFPA 484 §9.4.13.15) | 1 | the powder room | from USD 8,040 at Fisher (search snippet; [the XPert family](https://www.fishersci.com/shop/products/labconco-xpert-filtered-balance-systems-without-airflow-monitors-230v-14/p-3640962)); the recirculating 3 ft System is about USD 10,320 there | face-velocity check each year |
| The sieving cell's downdraft, ducted to the powder system | **Required** if it collects aluminium fines: no self-contained dry downdraft benches (OSHA 2016 on NFPA 484 §9.4.13.15.3) | 1 drop | floor, sieving cell | part of the header | as above |
| Controls: the docks' sequence, interlocks, and alarms to people on call | Required for the interlocks; alarms per `zoning-and-safety.md` §3 | | the docks' PLCs | ours | tested each year with the DHA |

## 9. Questions for a safety professional or the fire marshal

1. Are the tray enclosures and their 2 in branches part of a "dust collection system" under IFC 2203 and NFPA 484,
   with the conveying-velocity and cleanout rules reaching into the downcomers inside the VLM?
2. Indoors or outside: will you accept a wet-type collector listed for aluminium indoors (the IFC 2203.3.1.1
   exception), and which listing do you want to see?
3. Isolation: does a wet collector still need the DN100 passive flap valve on its inlet, or a chemical barrier? Is one
   valve on the header enough for all the powder branches (six downcomers, the hand-weighing enclosure and the
   sieving cell)?
4. The dock's face seal (conductive silicone, under 10⁶ Ω) and its bonded sliding joint: do they count as
   "connections" within the 18 in flexible-hose rule (IFC 2203.3.2)?
5. With exhaust drawn from trays inside a Shuttle, is the Shuttle's interior a classified location? Does that change
   the dock's electrics (the CombiTac, the cylinders' sensors, the flow switch)?
6. Do a recirculating HEPA balance enclosure, or the Sentry Air ductless hood on tray M, count as indoor dry collectors
   for aluminium?
7. Should the dust hazard analysis treat each exhausted tray as its own process? Who sets the powder each tray may hold,
   against the 25 lb open-use limit per control area?
8. May the fume system carry the furnace's vent, resin, IPA and flux together, and how high must its stack be?
9. Does the powder system's fan need standby power if the lab is F-1 with control areas rather than an H room?

## What is ours, what is sourced, what is not done

- **Sourced:** CombiTac's 8 mm limit (Stäubli); the face velocities and the 2 ft enclosure's 95 cfm (Labconco); the
  4,500 ft/min, the wet collector's rules and the dedicated system (AA F-1); the IFC sections (through Houston's memo);
  the DN100 smallest isolation valve (Fike/RICO); the collectors and fans (search snippets, marked).
- **Ours:** the dock, its stroke, seal, flap and sequence; 160 m³/h a tray; the two classes and which tray is which;
  down rather than up; the duct sizes, the header, the bleed and the fan duties; every cost marked "ours" or
  "estimate".
- **Not done:**
  - The dock isn't in `services.py`'s scenes or `interference.py`'s MuJoCo check; only these two stills draw it.
  - The extractor's clearance to the exhaust dock (y −95 to 45) wasn't re-run with `services.py clearance`. Pulled
    back, the dock stands no further out than the CombiTac dock does.
  - Kardex hasn't been asked about a second window in each slot's side wall (Ø64 mm, and two rod holes). It is now in the questions: PR #331's Kardex question 7 and [`README.md`](README.md#for-kardex)'s question 4 (round 19).
  - The tray enclosures are hints, not designs. No hatch, bleed or HEPA is drawn.
  - Malvern's Aero S extraction flow, and the SnowPods' own exhaust, weren't checked.
  - NFPA 484's own wording for 4,500 ft/min, and its wet-collector clauses, weren't seen. The figure comes from the
    Aluminum Association guide, which follows NFPA 484.
