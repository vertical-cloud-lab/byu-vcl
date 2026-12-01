# Grounding, bonding and static control at every powder transfer (#460, #303, PR #318)

**Folded in (2026-12-01):** this topic is one of 18 merged into PR #318 and settled into one layout
([`../point_of_use_batch.py`](../point_of_use_batch.py)), one bill and one question list ([`README.md`](README.md)).
Where an item here ended up in another spot, merged with another topic's or counted once, [README.md's "One count and
one spot"](README.md#one-count-and-one-spot) says so.

The request (#460): list every place powder moves in the vertical lab, decide whether a tray undocked from its
CombiTac is ungrounded in transit, and cover bonding cables and clamps, conductive or dissipative containers, scoops
and liners, ground checks (resistance targets and how often), dissipative flooring and footwear, and humidity. ESD
garments, wrist straps and tacky mats belong to #452 and are only cited here. Physical items are listed in
[`placements/powder-grounding-bonding.tsv`](placements/powder-grounding-bonding.tsv) for the step that will combine the
safety PRs; no shared scene file is edited.

Building assumptions, from #343: about 36 ft clear, with the Shuttles at the model's 9.15 m (30 ft;
[`vlm.py`](../vlm.py) `UNIT_H`), under roof steel at 10.97 m, and two of them hold about 48 trays by PR #344's slot rule
(its 9.2 m row in
[`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md);
the 10.5 m units in
[`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off)
are PR #344's 13-unit array at its own height); 3,000-10,000 ft² of floor. In a 3,000 ft² building there is no powder
room, and the jar store and the cabinets sit on the lab floor. The 6,000 ft² layout has a 440 ft² powder room on an
outside wall. *Heights rechecked 2026-12-01 against the model's 9.15 m Shuttles under a 36 ft (10.97 m) clear roof:* 58
trays and 34 ft became about 48 and 30 ft; no item or count below changes.

"Ours" marks a design choice or estimate made here and not taken from a standard or a vendor.
- **Quoted clauses** were read in the public preview of NFPA 484 (2015), or in NFPA's second-draft report for NFPA 77
  (2024).
- **NFPA 484 (2022) and NFPA 660 (2025) numbers** come from those documents' previews and committee reports, as read
  for this note and for [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md). The published NFPA 660 Chapter 22
  wasn't readable, so its numbers may have moved.
- **IEC TS 60079-32-1 values** are as Smallwood summarises them (IChemE, 2015). The standard itself wasn't open.

## Short answer

- **The rule is already set; what's missing is where it applies.** `facility/zoning-and-safety.md` §3 puts
  "every conductive part bonded and grounded, a static-dissipative floor and antistatic clothing ... non-sparking
  tools" in the build, citing IFC chapter 22, NFPA 70, the powder's SDS and the Aluminum Association's F-1. Utah
  enforces NFPA 484, which NFPA 660 replaced in 2024, and a dust hazard analysis (DHA) is due before start-up and
  every 5 years after. The vertical lab has worked out four places in detail: the atomizer (bonded floor plates,
  sprung shoes on the MiR250s, 1 ohm), the vacuums (0.1 ohm per joint), the arm's sleeve and the sieving
  enclosure's ground bar. #366 added 45 floor ground studs for floor cleaning. **This note covers the rest:**
  the doser, the bays, the printers, the glovebox, decanting, the containers and printed parts, and the trays.
- **Trays: yes, a tray can float, and what matters is the first touch at the opening.**
  - An active tray's only designed ground is the CombiTac's PE pin. It is the long pin, so it mates first and
    breaks last, but it is connected only in the slot and at the opening, never in transit.
  - The storage trays have no CombiTac plate at all, so no designed ground anywhere: J, N and O now, plus P, Q and
    S in taller Shuttles. They hold the jar store: about 80 kg of powder in its 753 jars when full
    (`facility/needs.md`).
  - Nothing pours in transit: the jars are shut and the doser is idle. The hazard is the first contact at the
    opening, by an arm or a person, next to open powder, with a tray that may have floated.
  - **Proposed (ours):** a bare stainless strip on each powder tray. Two sprung copper-graphite shoes on each
    Shuttle's lift ride the strip, with the same two-reading check `atom_ground.py` uses at the atomizer, and
    nothing on a tray is opened until that bond reads. The shoes are on the lift, which comes down to the opening,
    so nobody works at 30 ft to service them (#456).
- **Six more MiR250 spots need floor plates:** the sieving cell, both Shuttle openings, the Aconity MIDI, the
  glovebox and the DED. That uses the atomizer's design unchanged.
- **Containers: metal for every aluminium lot, not just the fines.** NFPA 484 (2015) 12.4.1.4: "Each container for
  aluminum powders shall be conductive and covered while in storage or in transit."
  - That is stricter than [`../notes/lab_r8.md`](../notes/lab_r8.md), which kept glass for coarse lots.
  - Bond the racks and seats too.
  - Liners and bags must be conductive or dissipative, never plain polyethylene.
  - Print the parts that touch powder (the doser's modules, the funnels, the risers) in ESD-grade filament, and bond
    them.
- **How tight, and how often:**
  - metal bonds 10 ohm or less (NFPA 77), and 1 ohm or less where a machine reads them (ours);
  - any conductor 1 megohm or less to ground (NFPA 77 7.3.1.6; NFPA 660 9.6.6.1.3);
  - people 10⁶-10⁸ ohm to ground through footwear and floor, and the floor under 10⁸ ohm (NFPA 77 8.2.2);
  - automatic bonds read every time a MiR or tray moves (NFPA 660 8.4.2.2.1.7: "after each movement" where the
    dust's MIE is under 30 mJ, as the finest aluminium's is);
  - clamps checked by eye daily and at each use (AA F-1), and fixed bonds measured at installation and then yearly;
  - footwear tested at every entry, and the floor at installation and then yearly, in the dry season;
  - all of it in a written "monitoring and testing schedule" (NFPA 484 (2015) 8.5.3), reviewed with the DHA.
- **Humidity is not a control here.** NFPA 77 says most surfaces conduct enough at 65 % RH and over, and "When the
  humidity falls below about 30 percent, these same materials could become good insulators". The powder is kept at
  about 25 % RH (`facility/needs.md` §5).
  - Don't humidify where aluminium powder is.
  - Rely on bonding, dissipative materials, the floor and footwear.
  - The AirGradient ONEs already log RH on every powered tray and floor station.
- **Cost:** about $15-29k of hardware and meters (§8). The dissipative floor adds about $8-21k for the powder side, or
  $22-56k for the whole open floor. It may cost nothing if the bare slab already measures under 10⁸ ohm.

## 1. What the design already settles (cited, not redone)

| Settled | Where | Source in the repo |
| --- | --- | --- |
| Every conductive part bonded and grounded; a static-dissipative floor; antistatic clothing; non-sparking tools; area classification under NFPA 70 | the building | [`facility/zoning-and-safety.md` §3](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#metal-powder-fire-and-dust-explosion) (IFC ch. 22, SDS, AA F-1 pp. 4, 6) |
| Utah's IFC Table 2205.1 names NFPA 484; NFPA 660 (2025) replaced it, Chapter 22 metals, §22.15 additive manufacturing | the building | [`facility/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md#codes-that-decide-the-building) |
| A dust hazard analysis during design and before commissioning, by a qualified person, revalidated every 5 years | the building | [`facility/zoning-and-safety.md` §2](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md#2-safety-regulations-who-regulates-what) |
| Powder kept at about 25 % RH in a dehumidified room; the atomizer's enclosure with its own dehumidifier | the powder room, the atomizer | [`facility/needs.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust); [`facility/utilities.md` §1](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md#1-each-utility-what-uses-it-how-much-and-hook-up-or-build) |
| Bonded stainless floor plates at the atomizer's 13 MiR spots; two sprung copper-graphite shoes per MiR250; two readings of 1 ohm or less; a bond lamp | the rePowder | [`../notes/atom_vacuum.md`](../notes/atom_vacuum.md) "Ground within reach", [`../atom_ground.py`](../atom_ground.py) |
| The vacuum's chain checked joint by joint before use: each joint 0.1 ohm or less, hose 10⁴ ohm or less, body under 1 ohm to the bar (UL 1213 via Nilfisk); liners sealed with ESD tape into a grounded steel pail | the vacuum stations | [`../notes/atom_vacuum.md`](../notes/atom_vacuum.md), [`../notes/atom_bn.md`](../notes/atom_bn.md) |
| The arm's sleeve dissipative (EN 1149-5) and bonded through the arm and MiR | arms working at the atomizer | [`../notes/atom_sleeve.md`](../notes/atom_sleeve.md) |
| A conductive-bristle brush; the waste can steel and strapped to MiR 1's frame | the rePowder | [`../notes/atom_latch_container.md`](../notes/atom_latch_container.md) |
| A ground bar on the downdraft enclosure, green-yellow straps to the shaker, tipper and stand; "clip the lead on every time" (DAL PR #175); the IPA wash vessel closed and grounded | the sieving cell | [`../notes/alloy_print.md`](../notes/alloy_print.md) |
| Glass for coarse bench lots, sealed metal cans for anything under about 63 µm and for Mg and Li; conductive racks; no dry pouring of fines | the jar store | [`../notes/lab_r8.md`](../notes/lab_r8.md) "Which containers for powder" |
| Stainless powder tools; a static-dissipative hand brush with a 3 ft grounding cord (McMaster 3328N17, $59.70); the extra funnel printed in static-dissipative filament | per alloy family | [`../notes/colour_bom.md`](../notes/colour_bom.md) |
| Floor cleaning: 45 ground studs, "park, bond, check", bond re-read after each move; spills into conductive bags | the powder zones and aisle | [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md) (#366) |
| The CombiTac's PE: a Ø3 mm contact, 12.5 mm proud against the power pins' 10 mm, so it mates first; two spare poles, blind-plugged | every active tray and dock | [`../notes/coupling.md`](../notes/coupling.md) |
| An AirGradient ONE (Sensirion SHT40: temperature and RH) on every powered tray and at every floor station | the trays, the floor | [`../notes/airgradient.md`](../notes/airgradient.md) |

## 2. Every place powder moves

The powder zones and their areas are #366's ([`../notes/floor_cleaning.md`](../notes/floor_cleaning.md)). The MiR250
docks' positions are from `out/safety.json` (mm, the lab's frame).

| # | Transfer | Where (MiR dock) | Open powder? | Bonded today | Gap, and what this adds |
| --- | --- | --- | --- | --- | --- |
| 1 | **Receiving and decanting:** supplier containers into 500 mL feedstock jars or metal cans; Mg, Li and fines into the glovebox | the powder room (6,000-10,000 ft²), or a hood on the lab floor (3,000 ft²); not drawn | yes, poured by a person | nothing drawn | a ground bar at the hood; two clamp leads, one for the supplier's container and one for the receiving can (NFPA 484 (2015) 12.4.1.6); a conductive, spark-resistant scoop; dissipative floor and footwear |
| 2 | **The jar store:** trays N and O (P, Q and S in taller Shuttles), passive, 753 jars (1,506 with P and Q) | in the Shuttles | no (closed) | **no designed ground: no CombiTac** | the tray strip and lift shoes (§3); metal cans for every aluminium lot (§4) |
| 3 | **The openings:** the arm takes and returns jars, cups and vials; trays B, D and E presented at opening 1, M at opening 2 | Shuttle 1 (0, -1932), Shuttle 2 (3630, -1932) | cups and vials after dosing | active trays through the CombiTac PE at the opening's dock; the MiR not at all | floor plates for the MiR at both openings; the tray's bond read before the arm or a person reaches in |
| 4 | **The multi-doser, tray B:** 13 modules on the chain carousel; the EC docks and tilts a module to 30°; the auger doses; a 154 mm fall into a vial or an Al or Cu charge cup on the HR-202i's pan; printed funnels optional | tray B (Shuttle 1, slot R3), in its slot or at opening 1 | yes | the tray's PE while docked | a ground bar on tray B; the balance's chassis and pan bonded to it; the module's auger bonded through the EC dock; powder-contact printed parts in ESD-grade filament; dosing interlocked to the tray's bond (§4) |
| 5 | **The vacuum press, tray B** (Specac Atlas Autotouch): a die filled from a cup | tray B | a few grams | the press frame's PE | the die set and its cup bonded to tray B's bar |
| 6 | **The rePowder:** charges into the crucible; atomizing in argon; brushing into the container; the container unlatched onto MiR 1; the waste can; the vacuum | (-3487, -2230); 13 plated spots | yes, once the door opens | **settled** (rows 5-8 of §1) | none new |
| 7 | **The sieving cell:** the container emptied into the AS 200 stack; the tipper over the Ø252 funnel into five 250 mL jars on a turntable; IPA wash | (-1700, -2232), backs in | yes | the enclosure's bar and straps; the wash vessel | a floor plate at its dock; straps to the funnel and the turntable; metal jars for every aluminium cut (§4) |
| 8 | **Printer loading:** the arm pours the < 63 µm cut into the Aconity MIDI's supply through the door (by hand in practice); the EOS M 400-4's 100 kg containers (people, no MiR dock); the MX-Lab DED's feeder hopper | MIDI (6520, -2082), DED (3900, -5868) | yes | the machines' own PE | floor plates at the MIDI and DED docks; a clamp lead at each machine for the container being poured, which NFPA 484 (2015) 12.4.1.5 requires ("bonded to the grounded machine"); metal cans; dissipative floor and footwear for the people who do it |
| 9 | **Depowdering:** the lance at the MIDI; the depowdering box's hopper into a closed bottle | beside the MIDI | yes | the box's PE | the bottle metal, held in a bonded seat |
| 10 | **Characterization prep:** XRD holders, SEM stubs and XRF cups (tray D), the Mastersizer (tray E), the XRF's loose powder (tray M) | opening 1 or 2 | milligrams to grams | the trays' PE | a ground bar on each tray; stainless spatulas (settled) |
| 11 | **The gloveboxes** (floor, and tray K): Mg, Li master alloys and fines under argon | floor (-7300, -1932) | yes, inside | not stated | the shell bonded to a bar; a plate at the floor box's dock. Inside, the argon is the control: no oxygen, no ignition (keep its O₂ monitor in range) |
| 12 | **Vacuums and floor cleaning (#366)** | the zones, 45 studs | residue | **settled** | none new; sprung shoes on unit 3 would need plates at its 45 spots, a DHA and cost question |
| 13 | **MiR250s carrying powder between stations:** the container to the sieving cell, jars to the printers, the waste can | the aisle | no (lids on) | floating on their tyres until on a plate | a rule: lids on in transit, and nothing opened until the bond lamp is green |
| 14 | **Waste:** liners, brush heads, sweepings, spill bags into grounded steel pails | the vacuum stations, the waste area | sealed | **settled** (SOP 4.4; the pail's bonding wire) | none new |

Not counted: the machining cell's chips (#373) and the wire EDM's wet fines, which are not powder transfers, and the
Meltio cell, which feeds wire.

## 3. Trays in transit: are they ungrounded?

**What the design gives a tray.**
- **The CombiTac's PE pin is an active tray's only designed ground.** It is a Ø3 mm contact standing 12.5 mm proud,
  against 10 mm for the power pins, so it makes first and breaks last ([`../notes/coupling.md`](../notes/coupling.md)).
- **It is connected in the slot and at the opening, never in transit.** "To let go, the valves shut and vent, the UPS
  takes the load, and then the dock pulls back" ([`../README.md`](../README.md), "Tray services"); "A tray is
  disconnected only while the extractor carries it" (the same README, "Quick disconnects, UPS, N₂, chilled water and
  heat").
- **The storage trays never connect.** J, N and O carry "no UPS, dock plate or tray lines"
  ([`../README.md`](../README.md), "The storage trays are passive"), and neither will P, Q and S.

**What happens in transit.** The tray rests on the extractor on the lift. The lift is probably earthed through its own
supply cable, since it carries the extractor's drive (ours, not checked). Whether the tray's steel touches bare metal
on the lift depends on Kardex's tray finish and the lift's guide and glide materials, which nothing in the repo gives.
So a tray may well be grounded in transit, but only by a contact nobody designed or checks. Paint, powder coat,
zinc-flake coatings or plastic glide strips would break it.

**How much ground static needs.** Very little. A conductor 1 megohm or less from ground counts as grounded for static
(NFPA 77), because charging currents are microamps: 1 µA through 1 megohm is 1 V. Incidental contact through bare
steel would be plenty, if it were there.

**Does transit itself matter?** Charge comes from separating surfaces: powder flowing, pouring or sliding, and
insulators rubbing. In transit the jars are shut and the doser is idle, so little charge is made. But a tray can
arrive charged: from its last contact, from a jar charged while it was filled, or by induction from a charged
insulator nearby. An isolated metal tray is the kind of conductor that sparks, at the first contact at the opening,
next to open cups.
- **The energy.** A 2.45 m steel tray close to the lift's steel is a few hundred pF or more (ours). At 300 pF, 5 kV
  stores ½CV² ≈ 4 mJ, and 10 kV about 15 mJ. For comparison, NFPA 77 puts a person's spark at 10-22.5 mJ.
- **What ignites at that.** Fine aluminium ignites at 3-25 mJ: GESTIS 3/5 mJ, and melt-atomised 5-25 mJ
  ([`../notes/atom_sleeve.md`](../notes/atom_sleeve.md)).
- **The lab's own powders need testing.** An AlSi10Mg cut with a 33 µm median tested at 80 mJ
  ([Sun et al., 2023](https://www.mdpi.com/2227-9717/11/10/2943)). The lab's own cuts and the filter fines need
  testing (§9).

**So: the tray doesn't need a ground in transit for its own sake. It needs one that is checked before the first touch
at the opening, and kept for as long as anything on it is open.** The cheapest way to get that also grounds it in
transit.

| Option | For | Against |
| --- | --- | --- |
| The CombiTac's PE alone | exists; mates first | none on storage trays; none in transit; it proves the mains earth, not the tray's body |
| **A ground strip on each powder tray, and two sprung copper-graphite shoes on each Shuttle's lift (chosen, ours)** | grounds every tray, storage trays too, in transit and at the opening; the same two-reading check as the atomizer's plates; nothing trails; the shoes come down to the opening for service | a wear part on each lift that Kardex must accept; the strip has to stay clean (it is inside the Shuttle, away from the powder) |
| A carbon-fibre or wire bonding brush instead of shoes | cheap, tolerant of misalignment | higher and more variable contact resistance than a solid shoe; can shed fibres where powder is open |
| Contacts at every slot | grounded in storage too | two per slot, up to about 48 slots and 30 ft up (#456); no need, since nothing is open in a slot except on a docked active tray |
| The CombiTac's two spare poles as a bond loop | proves the tray body's bond through the coupling | active trays only; Stäubli and the electrician must agree |

**The design (ours, for Kardex and EHS).**
- **The strip.** A bare 304 stainless flat bar on one side flange of each powder tray, running the tray's depth so it
  slides under the shoes as the extractor pulls the tray on. It is bolted to bare metal at both ends with serrated
  washers, and strapped to the tray's ground bar where the tray has one.
- **The shoes.** Two copper-graphite blocks on springs on the lift's tray guide, 140 mm apart, as on the MiR250s
  (`atom_ground.SHOE`).
- **Their leads.** A dedicated green-yellow conductor in the lift's energy chain runs to the opening's ground bar,
  not to the lift's PE (ours).
  - NFPA 484 (2015) 8.5.1 wants process equipment "grounded by permanent ground wires".
  - A dedicated conductor isn't disconnected with the PE during electrical work.
  - The 2022 edition was read as asking for grounding independent of the facility's electrical system (9.4.7.1.1.1;
    not checked here, §9).
- **Two readings each time a tray comes on, as at the atomizer.**
  1. The lift's 4-wire meter reads shoe A, through the strip, to shoe B. 1 ohm or less shows both shoes are on metal.
  2. Each shoe's lead to the opening's bar, through a second conductor in the lead, 1 ohm or less. This catches a
     broken lead.

  The strip's bond to the tray is a fixed joint: measured at installation and then yearly.
- **The rule at the opening.** The arm, or a person at the shutter, waits for that reading, as the atomizer's arm
  waits for its lamp. An active tray then also has its PE through the CombiTac.
- **Which trays.** Every tray that holds powder: B, D, E, J, K, M, N and O now, and P, Q and S. The strips cost
  little, so put them on every tray and the question never comes back.
- **The UPS in transit.** An active tray's electronics run from its UPS while unplugged, so their earth is floating
  too. That is an electrical-safety question and is left to #466.
- **Required?** Bonding every conductive part is the code's rule (row 1 of §1). NFPA 484 wants "Movable or mobile
  process equipment or tools of metal construction" to be "bonded and/or grounded prior to use" (2015 8.5.2,
  2022 9.4.7.1.2), and a tray that carries powder work is arguably that. The method is ours.

## 4. Bonding hardware, containers, liners, scoops and printed parts

- **A ground bar at every powder station.** Each is bonded to the building's grounding electrode system by its own
  conductor, not through an outlet's earth. NFPA 484 (2015) 8.5.1 asks for "permanent ground wires".
  - New bars go at the decanting hood, both openings (on the Shuttle frames beside each opening), the MIDI and its
    depowdering box, the EOS, the DED and the floor glovebox, and on trays B, D, E, K and M.
  - The rePowder, the sieving cell and the vacuum stations already have theirs.
  - The electrician connects the bars (#466).
- **Clamp leads where people transfer powder.** A heavy-duty clamp with hardened points that bite through paint and
  oxide, on a 3-5 m lead from the bar.
  - Where: two at the decanting hood, and one each at the MIDI, the EOS and the DED.
  - NFPA 484 (2015) asks for it: containers "bonded to the grounded machine" while charging or emptying it
    (12.4.1.5), and between containers, "bonded and at least one of the containers shall be grounded" (12.4.1.6).
  - Check it by eye at each use. AA F-1 also asks for "Ground connections should be checked visually on a daily
    basis".
  - Where the DHA wants proof, use a self-testing clamp whose lamp stays off until the circuit reads 10 ohm or less.
    NFPA 77 suggests these where connections move or corrode.
- **Containers.**
  - **Every aluminium container conductive and covered,** "while in storage or in transit" (NFPA 484 (2015) 12.4.1.4).
    In-plant transport too (12.4.2.1).
    - That means metal cans, stainless or aluminium with gasketed lids, for every aluminium lot, coarse ones
      included: the jar store's aluminium share, the sieving cell's jars, and the cans poured into the printers.
    - This is stricter than [`../notes/lab_r8.md`](../notes/lab_r8.md), which kept glass for coarse lots. That
      clause sits in NFPA 484's aluminium-powder production chapter, and the rePowder makes aluminium powder.
  - **Glass and plastic hold charge.** Keep glass for non-aluminium lots, and only where the DHA accepts it. NFPA 77
    explains why: powder poured "into a nonconductive container" can build enough charge for "an incendive spark
    from the charged mass" (15.4.4).
  - **A metal can on a plastic rack is still an isolated conductor,** so the racks, seats and turntables are metal or
    dissipative and bonded.
  - **Pouring from metal stays calm.** In NFPA 660's annex tests with tantalum powder, pouring from stainless steel
    gave 0 kV, from glass 0.4-0.7 kV and from plastic 0.5-0.6 kV, higher at 27 % RH than at 67 % (Annex J.2.5).
- **Liners and bags.** Only conductive or dissipative ones: the vacuum's liners (settled), spill bags (#366) and any
  over-bag. Close them with conductive tape or steel ties (settled).
  - No plain polyethylene bag goes into the powder zones. JNIOSH's guide says that, where the MIE is under 10 mJ, it
    is "better not to use insulating bags".
  - Where a nonconductive container can't be avoided, NFPA 77 grounds the powder itself: a grounded conductive rod
    that reaches the bottom "without puncturing any liner" (15.12.3).
  - Big bags (FIBCs) aren't planned. If they ever are, conductive dust rules out Types A, B and D (NFPA 660 9.6.6.4).
- **Scoops and hand tools.** NFPA 484 (2015) 12.4.1.3: scoops, shovels and scrapers for aluminium powder "shall be
  electrically conductive and shall be grounded", and "hand tools shall be made of spark-resistant materials".
  - So the spill scoop is aluminium bronze, FM approved, on a clip lead. AA F-1 adds that "plastic or other
    nonconductive scoops must not be used".
  - The stainless spatulas ([`../notes/colour_bom.md`](../notes/colour_bom.md)) conduct, but stainless isn't
    usually called spark-resistant. Ask whether they are acceptable for light weighing (§9).
  - The Vikan polypropylene brushes and pans charge. Keep them for the zones' edges. On spills, use the dissipative
    brush (McMaster 3328N17, settled) and natural bristles (NFPA 484-2022 11.5.1, via
    [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md)).
- **Printed parts that touch powder.** Most of the multi-doser is printed: its CAD says "Printed parts are the design
  itself", and the riser on the balance's pan is PETG. The charge funnels are printed too. PETG and PP are
  insulators, and NFPA 660 allows nonconductive components only where "Conductive particulate solids are not
  handled" (9.6.6.1.2(2)).
  - Print every part that powder touches in an ESD-grade filament (carbon-filled PETG, about 10⁷-10⁹ ohm on the
    surface). The filament we priced gives no resistance figure, so measure each print.
  - Give each part a metal insert that bonds through its seat.
  - The auger bonds through the EC dock, with a sprung contact on its shaft or coupling (ours).
- **The balance.** The HR-202i runs from an AC adapter, so nothing earths its chassis, but it has a grounding
  terminal. A&D's manual says to "Ground the balance chassis for discharging static electricity", and for weighing:
  "Ground the balance, and Eliminate the static electricity using the optional AD-1683. Try to keep the ambient
  humidity above 45%RH. Use a metal shield case" ([HR-i manual](https://www.aandd.jp/products/manual/balances/hr-i.pdf),
  pp. 8-12). So strap the terminal to tray B's bar. The pan bonds through the chassis.
  - The powder is kept at 25 % RH, not 45, so the AD-1683 ionizer is worth having for accurate doses.
  - It isn't a safety control, though. It is a powered device in a powder zone, so it needs the DHA's area
    classification first.
- **Dosing interlock (ours).** The doser runs only while tray B is docked (PE made) and its strip reading passes.
  The vacuum already works this way, through its switched outlet ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)).

## 5. Checks: targets and how often

| Path | Target | Rule or source | How it is read | How often |
| --- | --- | --- | --- | --- |
| A metal bond: strap, bar, strip to tray, can to seat | 10 ohm or less (25 for stainless); **1 ohm or less where a machine reads it** (ours) | NFPA 77 A.3.3.2 ("typically found in practice"), as Newson Gale quotes it ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)); IEC TS 60079-32-1: under 10 ohm | 4-wire milliohm meter | at installation, after any change, then yearly |
| Any conductor to ground: can, tray, funnel, MiR | 1 megohm or less | NFPA 77 7.3.1.6 ("generally is considered adequate for fixed equipment installations"); NFPA 660 9.6.6.1.3; NFPA 484-2022 9.4.7.3.3 for mobile equipment | meter, or a self-testing clamp | before each transfer where a machine reads it; otherwise daily by eye (AA F-1) |
| A MiR250 on its plate | two readings, 1 ohm or less | ours ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)) | the MiR's meter and the station's monitor | **every time it parks**: NFPA 660 8.4.2.2.1.7, "after each movement or new connection" where the MIE is under 30 mJ |
| A tray on its lift (§3) | 1 ohm or less, shoe to strip to shoe, and each lead to the bar | ours | the lift's meter | every time a tray is presented |
| The vacuum's chain | 0.1 ohm a joint; hose 10⁴ ohm; body under 1 ohm | UL 1213 via Nilfisk ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)); NFPA 484 (2015) 7.5.8: "Periodic tests for continuity" | the continuity fixture | every use (settled) |
| A dissipative item: printed part, scoop, liner, bin | a stated limit for each item. "Dissipative" has no single number: NFPA 77 defines it without one, and Smallwood lists 1 kilohm-1 megohm for hoses and up to 2.5 gigohm for clothing. For parts in contact with the powder, under 10⁸ ohm to the bar through their seat (ours) | NFPA 77 3.3; Smallwood (IChemE, 2015) | surface-resistance meter | on receipt, then yearly |
| A person, through footwear and floor | **10⁶-10⁸ ohm** to ground; under 10⁶ "for materials with very low ignition energies" | NFPA 77 8.2.2.2 (skin to ground "approximately 1 × 10⁸ ohms or less", at least 10⁶ against shock, 8.2.3.2); NFPA 652 A.9.4.7.3: grounding devices 10⁶-10⁸ ohm | footwear tester at the zones' entry | **every entry**, logged; JNIOSH TR-42 tests "before work" |
| The floor | under 10⁸ ohm to ground | NFPA 77 8.2.2.1 ("should be less than 1 × 10⁸ ohms", measured "regularly per ASTM F150"); IEC TS 60079-32-1 the same | meter with 5 lb electrodes | at installation and after refinishing, then yearly, "including during the dry season" (JNIOSH TR-42) |
| The whole programme | a written schedule | NFPA 484 (2015) 8.5.3: "A monitoring and testing schedule shall be established based on the hazard assessment"; NFPA 660 22.8.7.2 lists continuity checks and footwear and floor tests among its inspections; the DHA every 5 years (`facility/zoning-and-safety.md` §2) | review | yearly, every 5 years with the DHA, and after any change |

**Why 1 ohm where a machine reads it.** A reading that low only comes from clean metal on metal, so a dusty or lifted
shoe fails at once. The published figures, 10 ohm and 1 megohm, are what to accept on a manual check. NFPA 77
itself sets no test interval ("Periodic inspection and testing ... are equally important"), so the intervals above
are ours. They follow AA F-1, JNIOSH TR-42 and NFPA 660's after-each-movement rule.

## 6. People: the floor and footwear

- **Where the dissipative floor goes.** The powder zones and the aisle between them are 88 m² of the lab's 305 m² of
  open floor (#366's zones: atomizer 3.9, sieving 1.9, MIDI 5.8, opening 1 2.1, opening 2 2.1, glovebox 1.9, DED
  3.9, EOS 7.6 and the aisle 61.2 m²). Add the powder room where the building has one (440 ft² at 6,000 ft²).
  - **The powder side:** the zones, the aisle and the powder room, about 1,400 ft².
  - **The whole open floor** (305 m², about 3,300 ft², or 3,700 ft² with the powder room) has no boundary to manage.
    It costs nearly three times as much.
- **Measure the slab first.** NFPA 77: "Clean uncoated concrete floors typically have a resistance to ground of
  1 × 10⁶ to 1 × 10⁸ ohms", so a bare warehouse slab may already pass. An ordinary sealer or epoxy would not.
- **If it needs a coating:** seamless static-dissipative epoxy, because powder doesn't lodge in it and it vacuums
  clean.
  - It needs a copper grounding grid under the top coat, bonded to the area's bar.
  - The atomizer's flush plates and channels go in before the top coat.
  - Avoid tile seams and carpet.
  - Wax and debris raise the resistance (NFPA 77), so clean it with the vacuums and nothing that leaves a film.
- **Footwear.** The rules:
  - NFPA 484 wants primary and secondary PPE "made of static-dissipative materials" where the dust's MIE is under
    100 mJ (2015 5.3.3.7, 5.3.4.4).
  - It wants people grounded for manual filling and emptying and around open containers (2022 9.4.7.1.6; NFPA 660
    9.6.6.3).

  So:
  - **Static-dissipative safety shoes** for the people who work in the zones: ASTM F2413 SD 35 (10⁶-3.5 × 10⁷ ohm)
    or SD 100 (10⁶-10⁸ ohm). EN ISO 20345 "antistatic" shoes go up to 10⁹ ohm, over NFPA 77's 10⁸, so check
    imported pairs on the tester.
  - **Heel grounders** for visitors (#468) and occasional users.
  - **A tester at each entry to the zones,** used every time.
  - OSHA's own inspectors wear static-dissipative footwear where such floors are installed for low-MIE metal dust
    (CPL 03-00-008).
- **Not here:** ESD coats, wrist straps and tacky mats at the powder boundary are #452's.
- **The MiR250s on the floor.** MiR's spec sheet lists the drive wheels as "200 mm (conductive)" and offers ESD
  covers (RAL 9005) ([MiR250 product specification, 5 March 2020](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Roboty%20MIR/MiR250/Karty%20katalogowe/MiR-250-Product-Specifications.pdf)).
  On a dissipative floor, then, a driving MiR is grounded through its wheels at about the floor's own resistance.
  That is a useful background path in transit. But a dissipative floor is 10⁶ ohm or more by definition, which is
  over NFPA 484's 1 megohm for mobile equipment, so the plates stay, floor or no floor.

## 7. Humidity

- **Settled:** the powder at about 25 % RH, the atomizer's enclosure with its own dehumidifier, and humidity control
  in the powder room ([`facility/needs.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md)).
- **The doser's balance wants it wetter.** A&D asks for over 45 % RH for weighing, and grounding plus its AD-1683
  ionizer where it can't have that (§4).
- **At 25 % RH humidity does nothing for static.** NFPA 77 (7.4.1.1): "At humidities of 65 percent and higher, the
  surfaces of most materials adsorb enough moisture to ensure a surface conductivity that is sufficient to prevent
  accumulation of static electricity. When the humidity falls below about 30 percent, these same materials could
  become good insulators."
  - Even when it is humid, charge only leaves through a conductive path to ground.
  - Utah's winter air is dry, so the rest of the lab will often be under 30 % indoors too (ours).
- **Water is the bigger risk for the powder.** The AlSi10Mg SDS gives H228 and H261 (`facility/zoning-and-safety.md`
  §3). One maker's SDS says "Keep away from water or moist air"
  ([3D Systems](https://printer-docs-public.s3.amazonaws.com/sites/default/files/sds-files/production/dmp/AlSi10Mg_A/151810_S12_2_SDS%20GHS_KR-English_LaserForm%20AlSi10Mg%20(A).pdf)).
  Surface moisture is also the main source of hydrogen porosity in printed AlSi10Mg
  ([Yaokawa et al., 2023](https://www.jstage.jst.go.jp/article/matertrans/64/3/64_MT-M2022165/_html/-char/en)).
- **So:**
  - Don't humidify the powder room or the Shuttles holding aluminium powder. Water grows oxide and makes hydrogen
    (#464).
  - Outside the powder areas, 30-50 % RH is kinder to people and electronics (ours). It is an HVAC choice, not a dust
    control, and the sealed metal cans keep the powder dry either way.
  - Don't count on humidity anywhere: the controls are bonding, dissipative materials, the floor and the footwear.
  - Log RH. The AirGradient ONEs already do it on every powered tray and floor station. Add one in the powder room.
    The storage trays have no power, but they share each Shuttle's air with the powered trays, whose units read it.
  - Alarm high, for the powder's sake (ours: 10 points over the room's setpoint), not low. Nothing in the static
    controls changes with dry air.

## 8. The table

Prices were read on vendors' pages on 2026-12-01. "Ours" marks an estimate. Counts are from §2-§6. Nothing has been
ordered and nobody has been contacted.

| Item | Required or recommended (rule) | Count | Location | Rough cost (vendor) | Recurring cost or effort |
| --- | --- | --- | --- | --- | --- |
| Bonded floor plates and a bond monitor at six more MiR250 spots (`atom_ground.py`'s design) | **Required** in principle: mobile metal equipment "bonded and/or grounded prior to use" (NFPA 484 (2015) 8.5.2); verified "after each movement" where the MIE is under 30 mJ (NFPA 660 8.4.2.2.1.7). The plate is our method | 6 | sieving cell, both openings, MIDI, floor glovebox, DED | ours: $1,000-2,000 a spot (plate, terminal, channel cut and filled, monitor). For scale, a copper-graphite collector shoe is $58.20 ([Conductix 11157](https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/)) | the nightly floor pass keeps plates clean; leads measured yearly |
| Copper ground bars and straps | **Required**: every conductive part bonded and grounded (IFC ch. 22 via `zoning-and-safety.md` §3; NFPA 484 (2015) 8.5.1, "permanent ground wires") | 7 on the floor, 5 on trays | decanting hood, both openings, MIDI, EOS, DED, floor glovebox; trays B, D, E, K, M | $109.92 a 12 in bar ([McMaster 71375K18](https://www.mcmaster.com/products/ground-bars/)); braided strap $6.31/ft ([McMaster 69925K46](https://www.mcmaster.com/products/braided-grounding-straps/)); about $1,950 for 12 bars and 100 ft, plus the electrician (#466) | measured yearly |
| Clamp leads for people's transfers | **Required**: containers bonded to the machine they charge, and to each other with one grounded (NFPA 484 (2015) 12.4.1.5-12.4.1.6) | 5 | decanting hood (2), MIDI, EOS, DED | FM-approved clamps on a 10 ft retracting lead, $71 ([DENIOS M320075W](https://www.denios-us.com/retracting-grounding-bonding-cable-coil-10-foot-length-fm-approved-hand-clamps-M320075/Drum%20and%20IBC%20Tote%20Accessories)); or a Cen-Stat VESX45 clamp, $162.06 ([JME](https://www.jmesales.com/newson-gale-cen-stat-x45-medium-duty-static-grounding-clamp)), on a 16 ft ATEX spiral lead, $579 ([DENIOS M320115W](https://denios-us.com/heavy-duty-spiral-earthing-cable-with-steel-clamp-eyelet-16-ft-extension-atex-certified-M320115/Shop)). $355-3,705 | by eye daily and at each use (AA F-1); resistance yearly |
| Self-testing clamp | Recommended where the DHA wants proof that the clamp is on; NFPA 77 suggests self-testing clamps where connections move or corrode | 1-2 | decanting hood (and the EOS) | $1,518.84 ([Bond-Rite REMOTE](https://jmesales.com/newson-gale-bond-rite-remote-self-testing-static-grounding-clamps)) or $1,722.58 ([Bond-Rite EZ](https://www.jmesales.com/newson-gale-bond-rite-ez-self-testing-bond-clamp-assembly-w-16-ft-coiled-cable-x45-ip-medium-duty-clamp/)) | function test yearly |
| Tray ground strips | Recommended (ours); the principle is required (rows above) | 11 now, up to 58 | trays B, D, E, J, K, M, N, O, P, Q, S | ours: about $20-40 each in 304 flat bar and fasteners (not priced) | the strip-to-tray bond yearly; wiped when a tray is serviced |
| Lift shoes, bond meter and lamp | Recommended (ours); needs Kardex's consent | 2 sets | each Shuttle's lift; the lamp beside each opening | 2 shoes at $58.20 ([Conductix 11157](https://www.aceindustries.com/conductix-8-bar-collector-shoe-100a-copper-graphite-4-75-inch-l-11157/)), or sprung carbon brushes at $19.09 a pair ([McMaster 65705K28](https://www.mcmaster.com/products/carbon-brushes/)); meter, relay, lamp and the energy-chain conductor, ours, $500-1,000 a Shuttle | shoe wear at the Shuttle's service; a reading logged at every presentation |
| Conductive, covered containers for aluminium | **Required**: "Each container for aluminum powders shall be conductive and covered while in storage or in transit" (NFPA 484 (2015) 12.4.1.4) | every aluminium lot | the jar store, the sieving cell, printer loading | stainless containers are quote-only today ([GW Kent ST-1513](https://www.gwkent.com/pharmaceutical-container-1513.html), out of stock); a 304 funnel is $69.86 ([McMaster 4359T5](https://www.mcmaster.com/products/metal-funnels/)). Not totalled: the count follows the store's mix | gaskets and dents checked at use |
| Conductive liners and dissipative bags | **Required** in effect: no insulating container or bag for conductive powder (NFPA 77 15.4.4, 15.12.3) | consumable | vacuums, spills, over-bags | conductive drum liner, $19.19 (55 gal) or $12.73 (30 gal) ([McMaster 9772T25, 9772T53](https://www.mcmaster.com/products/bags/performance~conductive-1/)); antistatic bags, $12.57 per 25 ([McMaster 2053T26](https://www.mcmaster.com/static-control-bags/)) | ours: a few hundred dollars a year |
| Conductive, spark-resistant spill scoops | **Required**: conductive, grounded scoops, spark-resistant hand tools (NFPA 484 (2015) 12.4.1.3; 2022 11.5.1); "plastic or other nonconductive scoops must not be used" (AA F-1) | 2 (one per family) | the Al and Cu spill kits | $276.54, aluminium bronze, FM approved ([McMaster 6535A3](https://www.mcmaster.com/products/nonsparking-metal-scoops/)) | none |
| ESD-grade filament for printed parts that touch powder | Recommended: NFPA 660 9.6.6.1.2(2) allows nonconductive parts only where conductive solids aren't handled | about 3 kg | the doser's modules and riser, funnels | $37.99/kg ([MatterHackers PETG-ESD](https://www.matterhackers.com/store/l/black-mh-build-series-petg-esd-filament-175mm-1kg/sk/MN34V3Z2)); the page gives no resistance, so measure each print | reprint as parts wear |
| The balance's ground strap and an AD-1683 ionizer | Strap recommended by A&D (HR-i manual, pp. 9, 12); the ionizer is optional, after the DHA's area classification | 1 | tray B | strap from the bars' stock; AD-1683 not priced (the vendor's page was blocked) | none |
| Static-dissipative floor with a grounding grid | **Required** in principle: "a static-dissipative floor" (`zoning-and-safety.md` §3); under 10⁸ ohm to ground (NFPA 77 8.2.2.1). Measure the bare slab first | about 1,400 ft² (powder side) or 3,700 ft² (whole open floor and powder room) | §6 | $6-15/ft² installed for ESD epoxy ([DG Floors guide, 2026](https://dgfloors.com/esd-flooring-cost/)): $8-21k or $22-56k. Material alone about $2.76/ft² a coat ([Statguard 46057](https://www.hisco.com/Product/46057-15062)) | tested yearly in the dry season and after refinishing; recoat in 5-10 years (ours) |
| Static-dissipative safety shoes | **Required**: static-dissipative PPE where the MIE is under 100 mJ (NFPA 484 (2015) 5.3.3.7, 5.3.4.4); people grounded at manual transfers (NFPA 660 9.6.6.3) | one pair per person who works in the zones (ours: 6-10) | the zones | $159.99 a pair, ASTM F2413 SD 35 ([Red Wing 5497](https://www.redwingshoes.com/worx/antimatter-05497.html)) | about one pair a person a year (ours) |
| Heel grounders | Recommended for visitors and occasional users (#468) | 10 (ours) | a rack at the entry | $15.86 ([Desco 17250](https://www.digikey.com/en/products/result?keywords=desco%2017250); check each or pair) | replace when worn |
| Footwear tester at each entry | Recommended: footwear tested before work (JNIOSH TR-42); footwear testing is among NFPA 660's inspections (22.8.7.2) | 2 | the entries to the powder side | $510.86 ([Desco 19282](https://www.digikey.com/en/products/detail/desco/19282/5027979)); a turnstile that stays shut on a fail is $7,125 ([Botron B88015](https://www.testequity.com/product/205ST8015-B88015)) | daily log; calibration yearly |
| Test meters | **Required** to keep the schedule (NFPA 484 (2015) 8.5.3) | 1 each | the lab's safety cabinet | milliohm meter, from $619 ([Extech 380560](https://instrumart.com/products/22976)); surface-resistance meter, $428.35 ([SCS SRMETER2](https://www.digikey.com/en/products/detail/scs/SRMETER2/5347754)), or a kit with 5 lb electrodes, $825.15 ([Desco 19784](https://www.hisco.com/Product/19784-15062)) | calibration yearly |
| RH monitor in the powder room | Recommended: under 30 % RH most insulators "could become good insulators" (NFPA 77 7.4.1.1) | 1 | the powder room | $230 (AirGradient ONE, [`../notes/airgradient.md`](../notes/airgradient.md)) | none |
| A written monitoring and testing schedule, and its logs | **Required**: NFPA 484 (2015) 8.5.3; NFPA 660 22.8.7.2; the DHA every 5 years | 1 | the lab's safety binder | ours: about 2 days to write | ours: 2-4 h a month to run and log |
| **Total** | | | | **about $15-29k** without the floor and the containers; the floor adds $8-21k (powder side) or $22-56k (whole floor) | |

## 9. Questions for a safety professional or the fire marshal

1. **Trays.** Does the DHA treat a Shuttle tray, active or passive, as "movable or mobile process equipment" that must
   be bonded before use (NFPA 484 (2015) 8.5.2)? Is a lift-mounted shoe on a tray strip, read at 1 ohm, acceptable?
2. **Containers.** NFPA 484's aluminium-powder chapter wants "Each container for aluminum powders" conductive and
   covered (2015 12.4.1.4). Does that apply to a small lab that atomizes its own powder? If it does, it rules out
   the glass jars [`../notes/lab_r8.md`](../notes/lab_r8.md) kept for coarse lots.
3. **The powders' own MIE.** Should we test the lab's cuts and the atomizer's filter fines? Fine aluminium is
   3-25 mJ, and a 33 µm AlSi10Mg cut tested at 80 mJ. Which side of NFPA 660's 30 mJ line we sit on decides
   whether bonds must be re-checked "after each movement".
4. **Limits.** Are our 1 ohm limits on machine readings right, or should we use NFPA 77's 10 ohm and 1 megohm so
   that oxide on a contact doesn't stop the lab?
5. **Separate static ground.** May static grounds use the equipment grounding conductor (the CombiTac's PE, the
   lift's PE)? Or do you want dedicated conductors? NFPA 484 (2022) 9.4.7.1.1.1 was read as asking for grounding
   independent of the facility's electrical system; we couldn't check it.
6. **The floor.** Where must it be static-dissipative: the powder room only, the zones and aisle, or the whole lab?
   Will a bare slab that measures under 10⁸ ohm do?
7. **Tools.** Are stainless spatulas acceptable for weighing aluminium, or must every hand tool be spark-resistant
   (NFPA 484 (2015) 12.4.1.3)? May the doser's printed parts that touch powder be ESD-grade plastic?
8. **Humidity.** Is about 25 % RH acceptable in the powder room with these controls? Is an ionizer acceptable at the
   doser's balance, given the area classification?
9. **Records.** Who may do the yearly bond, footwear and floor tests, and what records do you want at inspection?
10. **For Kardex and MiR.**
    - May we fit shoes to a Shuttle's lift, and is the lift earthed through its supply cable?
    - Are a Shuttle tray's bearing surfaces bare metal or coated?
    - The MiR250's top plate is anodized aluminium (its spec sheet), which insulates. A bond from a top module to the
      chassis needs a bare-metal point that MiR approves.

## Sources

**This repo** (the facility docs are on PR #344's stacked branch, at `a8c4d41`):
- [`facility/zoning-and-safety.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/zoning-and-safety.md),
  [`facility/needs.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md),
  [`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md),
  [`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md),
  [`facility/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/README.md).
- [`../README.md`](../README.md) ("Quick disconnects, UPS, N₂, chilled water and heat"; "Tray services"; "The storage
  trays are passive"), [`../notes/atom_vacuum.md`](../notes/atom_vacuum.md), [`../atom_ground.py`](../atom_ground.py),
  [`../notes/atom_sleeve.md`](../notes/atom_sleeve.md),
  [`../notes/atom_latch_container.md`](../notes/atom_latch_container.md), [`../notes/atom_bn.md`](../notes/atom_bn.md), [`../notes/alloy_print.md`](../notes/alloy_print.md),
  [`../notes/lab_r8.md`](../notes/lab_r8.md), [`../notes/colour_bom.md`](../notes/colour_bom.md),
  [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md), [`../notes/coupling.md`](../notes/coupling.md),
  [`../notes/multidoser.md`](../notes/multidoser.md), [`../notes/tray_plan.md`](../notes/tray_plan.md),
  [`../notes/airgradient.md`](../notes/airgradient.md), and `out/safety.json` for the MiR docks.
- Sibling issues: #452 (garments, wrist straps, tacky mats), #456 (work at height), #461 (exhaust at the docks),
  #464 (hydrogen), #466 (electrical safety), #468 (visitors), #366 (floor cleaning).

**Standards and guides** (read 2026-12-01):
- NFPA 484 (2015), the public preview: 5.3.3.7, 5.3.4.4, 7.5.6-7.5.8, 8.5.1-8.5.3, 12.4.1.3-12.4.2.1
  ([preview](https://www.avadocuments.com/preview/nfpa-484-2015.pdf)).
- NFPA 77 (2024), the second-draft report: 7.3.1.6, 7.4.1.1, 8.2.2.1-8.2.2.2, 8.2.3.2, 15.4.4, 15.12.3, and "Periodic
  inspection and testing" ([report](https://docinfofiles.nfpa.org/files/AboutTheCodes/77/77_A2023_STA_AAA_SD_SRReport.pdf)).
- NFPA 660 (2025): 8.4.2.2.1.7, 9.6.6.1.2-9.6.6.1.3, 9.6.6.3, 9.6.6.4, 22.8.7.2, Annex J.2.5
  ([preview](https://www.avadocuments.com/preview/nfpa-660-2025.pdf);
  [second draft](https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_CMM_SD_SRReport.pdf)).
  NFPA 652 (2019) A.9.4.7.3 ([copy](https://www.awpa.org/wp-content/uploads/2020/06/NFPA-652-2019.pdf)).
- Newson Gale, [industry standards](https://newson-gale.com/wp-content/uploads/2024/09/WEB01-Industry-Standards.pdf)
  (NFPA 77 A.3.3.2; IEC TS 60079-32-1 13.3.4 and 13.4.1).
- J. Smallwood, "Standards for electrostatic hazards: IEC TS 60079-32-1", IChemE Hazards XXV (2015)
  ([paper 44](https://www.icheme.org/media/8515/xxv-paper-44.pdf)).
- JNIOSH, *Recommendations for Requirements for Avoiding Electrostatic Hazards in Industry*, TR-42 (2007)
  ([PDF](https://www.jniosh.johas.go.jp/en/publication/doc/tr-42e.pdf)).
- The Aluminum Association, *Guidelines for Handling Aluminum Fines* (F-1)
  ([PDF](https://www.aluminum.org/sites/default/files/2021-11/Safe_Handling-Aluminum_Fine_Particles.pdf)).
- ASTM F2413 SD classes, as [summarised here](https://www.workplacepub.com/?p=9491) (secondary).
- OSHA, [CPL 03-00-008](https://www.osha.gov/sites/default/files/enforcement/directives/CPL_03-00-008.pdf).
- MIE: [Gakhar et al. (IChemE Hazards 30)](https://www.icheme.org/media/25710/hazards-30-paper-47-gakhar.pdf);
  [Sun et al., *Processes* 11, 2943 (2023)](https://www.mdpi.com/2227-9717/11/10/2943).
- Equipment: A&D, [HR-i manual](https://www.aandd.jp/products/manual/balances/hr-i.pdf) pp. 8-12; MiR,
  [MiR250 product specification, 5 March 2020](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Roboty%20MIR/MiR250/Karty%20katalogowe/MiR-250-Product-Specifications.pdf).

Vendor links and prices are in the table in §8.
