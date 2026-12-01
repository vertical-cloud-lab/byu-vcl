# Grounding, bonding and static control at every powder transfer (#460, #303, PR #318)

The request (#460): list every place powder moves in the vertical lab, decide whether a tray undocked from its
CombiTac is ungrounded in transit, and cover bonding cables and clamps, conductive or dissipative containers, scoops
and liners, ground checks (resistance targets and how often), dissipative flooring and footwear, and humidity. ESD
garments, wrist straps and tacky mats belong to #452 and are only cited here. Physical items are listed in
[`placements/powder-grounding-bonding.tsv`](placements/powder-grounding-bonding.tsv) for the step that will combine the
safety PRs; no shared scene file is edited.

Building assumptions, from #343: about 36 ft clear, so the Shuttles are 10.5 m (34 ft) units, and two of them hold
58 trays ([`facility/sites.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/sites.md#height-is-a-variable-not-a-cut-off),
[`facility/small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/small-high-bay.md));
3,000-10,000 ft² of floor. In a 3,000 ft² building there is no powder room, and the jar store and the cabinets sit on
the lab floor. The 6,000 ft² layout has a 440 ft² powder room on an outside wall.

"Ours" marks a design choice or estimate made here and not taken from a standard or a vendor. Section numbers for
NFPA 484 and 660 are as the lab's earlier notes give them: the published NFPA 660 Chapter 22 wasn't readable, and
[`../notes/floor_cleaning.md`](../notes/floor_cleaning.md) inferred its numbers from the committee drafts.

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
    S in taller Shuttles. They hold the jar store, about 80 kg of powder when full.
  - Nothing pours in transit: the jars are shut and the doser is idle. The hazard is the first contact at the
    opening, by an arm or a person, next to open powder, with a tray that may have floated.
  - **Proposed (ours):** a bare stainless strip on each powder tray. Two sprung copper-graphite shoes on each
    Shuttle's lift ride the strip, with the same two-reading check `atom_ground.py` uses at the atomizer, and
    nothing on a tray is opened until that bond reads. The shoes are on the lift, which comes down to the opening,
    so nobody works at 34 ft to service them (#456).
- **Six more MiR250 spots need floor plates:** the sieving cell, both Shuttle openings, the Aconity MIDI, the
  glovebox and the DED. That uses the atomizer's design unchanged.
- **Containers, liners and tools:** metal cans for anything finer than 63 µm, as
  [`../notes/lab_r8.md`](../notes/lab_r8.md) already decided, with racks and seats bonded. Liners and bags must be
  conductive or dissipative, never plain polyethylene. Printed parts that touch powder (the doser's modules, the
  funnels, the risers) should be printed in ESD-grade filament and bonded.
- **How tight, and how often:**
  - automatic bonds at 1 ohm or less (ours; NFPA 77 treats 10 ohm or less as a sound metal path);
  - any conductor at 1 megohm or less to ground (NFPA 77; NFPA 484-2022 9.4.7.3.3 for mobile equipment);
  - people at 100 megohm or less to ground, through their footwear and the floor (IEC TS 60079-32-1);
  - automatic bonds read every time a MiR or tray moves (NFPA 660 8.4.2.2.1.7: after each movement where the
    dust's MIE is under 30 mJ, which fine aluminium is);
  - clamps inspected by eye at each use, and fixed bonds measured at installation and then yearly;
  - footwear tested at every entry, and the floor tested at installation and then yearly.
- **Humidity is not a control here.** The powder is kept at about 25 % RH (`facility/needs.md` §5), and surfaces
  only start to conduct at about 60-70 %. Don't humidify where aluminium powder is. Rely on bonding, dissipative
  materials, the floor and footwear. The AirGradient ONEs already log RH on every powered tray and floor station.
- **Cost:** about $10-20k of hardware and meters (ours, from the table below). The dissipative floor adds
  $10-20k for the powder side or $25-50k for the whole lab floor.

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
| Stainless powder tools; the static-dissipative scoop McMaster 3328N17 with a grounding cord; the extra funnel printed in static-dissipative filament | per alloy family | [`../notes/colour_bom.md`](../notes/colour_bom.md) |
| Floor cleaning: 45 ground studs, "park, bond, check", bond re-read after each move; spills into conductive bags | the powder zones and aisle | [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md) (#366) |
| The CombiTac's PE: a Ø3 mm contact, 12.5 mm proud against the power pins' 10 mm, so it mates first; two spare poles, blind-plugged | every active tray and dock | [`../notes/coupling.md`](../notes/coupling.md) |
| An AirGradient ONE (Sensirion SHT40: temperature and RH) on every powered tray and at every floor station | the trays, the floor | [`../notes/airgradient.md`](../notes/airgradient.md) |

## 2. Every place powder moves

The powder zones and their areas are #366's ([`../notes/floor_cleaning.md`](../notes/floor_cleaning.md)). The MiR250
docks' positions are from `out/safety.json` (mm, the lab's frame).

| # | Transfer | Where (MiR dock) | Open powder? | Bonded today | Gap, and what this adds |
| --- | --- | --- | --- | --- | --- |
| 1 | **Receiving and decanting:** supplier containers into 500 mL feedstock jars or metal cans; Mg, Li and fines into the glovebox | the powder room (6,000-10,000 ft²), or a hood on the lab floor (3,000 ft²); not drawn | yes, poured by a person | nothing drawn | a ground bar at the hood; two clamp leads, one for the supplier's container and one for the receiving can; conductive scoop; dissipative floor and footwear |
| 2 | **The jar store:** trays N and O (P, Q and S in taller Shuttles), passive, 753 jars (1,506 with P and Q) | in the Shuttles | no (closed) | **no designed ground: no CombiTac** | the tray strip and lift shoes (§3); metal cans for the < 63 µm lots |
| 3 | **The openings:** the arm takes and returns jars, cups and vials; trays B, D and E presented at opening 1, M at opening 2 | Shuttle 1 (0, -1932), Shuttle 2 (3630, -1932) | cups and vials after dosing | active trays through the CombiTac PE at the opening's dock; the MiR not at all | floor plates for the MiR at both openings; the tray's bond read before the arm or a person reaches in |
| 4 | **The multi-doser, tray B:** 13 modules on the chain carousel; the EC docks and tilts a module to 30°; the auger doses; a 154 mm fall into a vial or an Al or Cu charge cup on the HR-202i's pan; printed funnels optional | tray B (Shuttle 1, slot R3), in its slot or at opening 1 | yes | the tray's PE while docked | a ground bar on tray B; the balance's chassis and pan bonded to it; the module's auger bonded through the EC dock; powder-contact printed parts in ESD-grade filament; dosing interlocked to the tray's bond (§4) |
| 5 | **The vacuum press, tray B** (Specac Atlas Autotouch): a die filled from a cup | tray B | a few grams | the press frame's PE | the die set and its cup bonded to tray B's bar |
| 6 | **The rePowder:** charges into the crucible; atomizing in argon; brushing into the container; the container unlatched onto MiR 1; the waste can; the vacuum | (-3487, -2230); 13 plated spots | yes, once the door opens | **settled** (row 5 of §1) | none new |
| 7 | **The sieving cell:** the container emptied into the AS 200 stack; the tipper over the Ø252 funnel into five 250 mL jars on a turntable; IPA wash | (-1700, -2232), backs in | yes | the enclosure's bar and straps; the wash vessel | a floor plate at its dock; straps to the funnel and the turntable; metal jars for the < 63 µm and 63-106 µm cuts |
| 8 | **Printer loading:** the arm pours the < 63 µm cut into the Aconity MIDI's supply through the door (by hand in practice); the EOS M 400-4's 100 kg containers (people, no MiR dock); the MX-Lab DED's feeder hopper | MIDI (6520, -2082), DED (3900, -5868) | yes | the machines' own PE | floor plates at the MIDI and DED docks; a clamp lead at each machine for the container being poured; metal cans; dissipative floor and footwear for the people who do it |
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
next to open cups. A 2.45 m steel tray close to the lift's steel is a few hundred pF or more (ours). At 300 pF, 5 kV
stores ½CV² ≈ 4 mJ and 10 kV about 15 mJ. Fine aluminium ignites at 3-25 mJ
([`../notes/atom_sleeve.md`](../notes/atom_sleeve.md): GESTIS 3/5 mJ; melt-atomised 5-25 mJ).

**So: the tray doesn't need a ground in transit for its own sake. It needs one that is checked before the first touch
at the opening, and kept for as long as anything on it is open.** The cheapest way to get that also grounds it in
transit.

| Option | For | Against |
| --- | --- | --- |
| The CombiTac's PE alone | exists; mates first | none on storage trays; none in transit; it proves the mains earth, not the tray's body |
| **A ground strip on each powder tray, and two sprung copper-graphite shoes on each Shuttle's lift (chosen, ours)** | grounds every tray, storage trays too, in transit and at the opening; the same two-reading check as the atomizer's plates; nothing trails; the shoes come down to the opening for service | a wear part on each lift that Kardex must accept; the strip has to stay clean (it is inside the Shuttle, away from the powder) |
| A carbon-fibre or wire bonding brush instead of shoes | cheap, tolerant of misalignment | higher and more variable contact resistance than a solid shoe; can shed fibres where powder is open |
| Contacts at every slot | grounded in storage too | two per slot, up to 58 slots and 34 ft up (#456); no need, since nothing is open in a slot except on a docked active tray |
| The CombiTac's two spare poles as a bond loop | proves the tray body's bond through the coupling | active trays only; Stäubli and the electrician must agree |

**The design (ours, for Kardex and EHS).**
- **The strip.** A bare 304 stainless flat bar on one side flange of each powder tray, running the tray's depth so it
  slides under the shoes as the extractor pulls the tray on. It is bolted to bare metal at both ends with serrated
  washers, and strapped to the tray's ground bar where the tray has one.
- **The shoes.** Two copper-graphite blocks on springs on the lift's tray guide, 140 mm apart, as on the MiR250s
  (`atom_ground.SHOE`), with leads to the lift's PE.
- **Two readings, as at the atomizer.**
  1. The lift's 4-wire meter reads shoe A, through the strip, to shoe B: 1 ohm or less shows both shoes are on metal.
  2. The strip-to-tray bond is fixed: measured at installation and yearly.
- **The rule at the opening.** The arm, or a person at the shutter, waits for that reading, as the atomizer's arm
  waits for its lamp. An active tray then also has its PE through the CombiTac.
- **Which trays.** Every tray that holds powder: B, D, E, J, K, M, N and O now, and P, Q and S. The strips cost
  little, so put them on every tray and the question never comes back.
- **The UPS in transit.** An active tray's electronics run from its UPS while unplugged, so their earth is floating
  too. That is an electrical-safety question and is left to #466.
- **Required?** Bonding every conductive part is the code's rule (row 1 of §1). NFPA 484-2022 9.4.7.1.2 wants mobile
  metal equipment bonded before use, and a tray that moves powder is arguably that. The method is ours.

## 4. Bonding hardware, containers, liners, scoops and printed parts

- **A ground bar at every powder station,** bonded to the building's grounding system. New bars go at the decanting
  hood, both openings (on the Shuttle frames beside each opening), the MIDI and its depowdering box, the EOS, the DED,
  the floor glovebox, and on trays B, D, E, K and M. The rePowder, sieving cell and vacuum stations already have
  theirs. The electrician connects the bars (#466).
- **Clamp leads where people transfer powder.** A heavy-duty clamp with hardened points, which bite through paint and
  oxide, on a 3-5 m lead from the bar: two at the decanting hood, one each at the MIDI, the EOS and the DED.
  Inspect it by eye at each use. Where the DHA wants proof, use a monitored clamp whose lamp stays off until the
  circuit reads 10 ohm or less.
- **Containers.**
  - Metal cans, stainless or aluminium with gasketed lids, for every lot under about 63 µm and for Mg and Li, as
    `notes/lab_r8.md` decided. That includes the sieving cell's two LPBF jars and the cans poured into the printers.
  - Glass for coarse bench lots only. Glass can't be grounded, so never pour fines from it.
  - No plain HDPE or PP near aluminium fines.
  - A metal can on a plastic rack is still an isolated conductor, so the racks, seats and turntables are metal or
    dissipative and bonded.
- **Liners and bags.** Only conductive or dissipative ones: the vacuum's liners (settled), spill bags (#366) and any
  over-bag. No plain polyethylene bag goes into the powder zones. Close them with conductive tape or steel ties
  (settled).
- **Scoops and hand tools.** Stainless spatulas and the static-dissipative scoop are settled
  ([`../notes/colour_bom.md`](../notes/colour_bom.md)). The Vikan polypropylene brushes and pans charge, so keep them
  for the zones' edges and use the dissipative scoop and natural-bristle brushes on spills (NFPA 484-2022 11.5.1, via
  [`../notes/floor_cleaning.md`](../notes/floor_cleaning.md)).
- **Printed parts that touch powder.** Most of the multi-doser is printed: its CAD says "Printed parts are the design
  itself", and the riser on the balance's pan is PETG. The charge funnels are printed too. PETG and PP are
  insulators. Print every part that powder touches in an ESD-grade filament (carbon-filled PETG, about 10⁷-10⁹ ohm on
  the surface), and give each a metal insert that bonds through its seat. The auger bonds through the EC dock, with a
  sprung contact on its shaft or coupling (ours).
- **The balance.** Many analytical balances run from a two-wire adapter, so the chassis floats. Check the HR-202i's
  manual for a ground terminal, and strap the chassis and pan to tray B's bar. An ionizer at the balance helps weighing
  but isn't a safety control. It is a powered device in a powder zone, so it needs the DHA's area classification.
- **Dosing interlock (ours).** The doser runs only while tray B is docked (PE made) and its strip reading passes.
  The vacuum already works this way, through its switched outlet ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)).

## 5. Checks: targets and how often

| Path | Target | Rule or source | How it is read | How often |
| --- | --- | --- | --- | --- |
| A metal bond: strap, bar, strip to tray, can to seat | 10 ohm or less; **1 ohm or less where read automatically** (ours) | NFPA 77: 10 ohm or less for a continuous metal path (25 ohm for stainless), as summarised by Newson Gale ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)) | 4-wire milliohm meter | at installation, after any change, then yearly |
| Any conductor to ground: can, tray, funnel, MiR | 1 megohm or less | NFPA 77; NFPA 484-2022 9.4.7.3.3 for mobile metal equipment | meter, or a monitored clamp | before each transfer where automatic; otherwise as the DHA sets |
| A MiR250 on its plate | two readings, 1 ohm or less | ours ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)) | the MiR's meter and the station's monitor | **every time it parks**: NFPA 660 8.4.2.2.1.7, "after each movement" where the MIE is under 30 mJ |
| A tray on its lift (§3) | 1 ohm or less, shoe to strip to shoe | ours | the lift's meter | every time a tray is presented |
| The vacuum's chain | 0.1 ohm a joint; hose 10⁴ ohm; body under 1 ohm | UL 1213 via Nilfisk ([`../notes/atom_vacuum.md`](../notes/atom_vacuum.md)) | the continuity fixture | every use (settled) |
| A dissipative item: printed part, scoop, liner, bin | 10⁶-10⁹ ohm surface; under 10⁸ ohm to ground through its seat | IEC TS 60079-32-1 and NFPA 77 (to confirm in the DHA) | surface-resistance meter | on receipt, then yearly |
| A person, through footwear and floor | **100 megohm (10⁸ ohm) or less** to ground | IEC TS 60079-32-1; NFPA 484 wants static-dissipative PPE where the MIE is under 100 mJ ([`../notes/atom_sleeve.md`](../notes/atom_sleeve.md)) | footwear tester at the zone's entry | **every entry**, logged |
| The floor | under 10⁸ ohm to ground at each test point (to confirm) | IEC TS 60079-32-1 | meter with 5 lb electrodes | at installation, after refinishing, then yearly |
| The whole programme | the DHA's findings | NFPA 660 (`facility/zoning-and-safety.md` §2) | review | every 5 years, and after any change |

Why "1 ohm or less" where it is automatic: a reading that low only comes from clean metal on metal, so a dusty or
lifted shoe fails at once. The published figures (10 ohm, 1 megohm) are what to accept on a manual check.

## 6. People: the floor and footwear

- **Where the dissipative floor goes.** The powder zones and the aisle between them are 88 m² of the lab's 305 m² of
  open floor (#366's zones: atomizer 3.9, sieving 1.9, MIDI 5.8, opening 1 2.1, opening 2 2.1, glovebox 1.9, DED
  3.9, EOS 7.6 and the aisle 61.2 m²). Add the powder room where the building has one (440 ft² at 6,000 ft²).
  - **The powder side:** the zones, the aisle and the powder room, about 1,400 ft².
  - **The whole open floor** (305 m², about 3,300 ft²) has no boundary to manage. It costs about 2.5 times as much.
- **What kind.** Seamless static-dissipative epoxy, because powder doesn't lodge in it and it vacuums clean. It
  needs a copper grounding grid under the top coat, bonded to the area's bar. The atomizer's flush plates and
  channels go into it before the top coat. Avoid tile seams and carpet.
- **Footwear.** Static-dissipative (SD) safety shoes (ASTM F2413 "SD") for the people who work in the zones. Heel
  grounders for visitors (#468) and occasional users. A tester at each entry to the zones, used at every entry.
- **Not here:** ESD coats, wrist straps and tacky mats at the powder boundary are #452's.
- **The MiR250s on the floor.** A dissipative floor is 10⁶ ohm or more by definition, which misses NFPA 484's
  1 megohm for mobile equipment even with conductive wheels. So the plates stay, floor or no floor.

## 7. Humidity

- **Settled:** the powder at about 25 % RH, the atomizer's enclosure with its own dehumidifier, and humidity control
  in the powder room ([`facility/needs.md` §5](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/needs.md#5-heat-cooling-and-exhaust),
  [`facility/utilities.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/a8c4d41/facility/utilities.md)).
- **At 25 % RH humidity does nothing for static.** NFPA 77 notes that most insulators only adsorb enough water to
  conduct above about 60-70 % RH, and that humidity doesn't help bulk powder or an isolated conductor. Utah's winter
  air is dry too, so the rest of the lab will often be under 30 % indoors (ours).
- **So:**
  - Don't humidify the powder room or the Shuttles holding aluminium powder. Water grows oxide and makes hydrogen
    (#464).
  - Don't count on humidity anywhere: the controls are bonding, dissipative materials, the floor and the footwear.
  - Log RH. The AirGradient ONEs already do it on every powered tray and floor station. Add one in the powder room.
    The storage trays have no power, but they share each Shuttle's air with the powered trays, whose units read it.
  - Alarm high, for the powder's sake (ours: 10 points over the room's setpoint), not low. Nothing in the static
    controls changes with dry air.

## 8. The table

Prices were read on 2026-12-01 unless marked. "Ours" counts are from the layout in §2.

ITEM_TABLE_PLACEHOLDER

## 9. Questions for a safety professional or the fire marshal

1. Does the DHA treat a Shuttle tray, active or passive, as mobile metal equipment that needs a checked bond before
   use (NFPA 484-2022 9.4.7.1.2)? Is a lift-mounted shoe on a tray strip, read at 1 ohm, acceptable?
2. Are our 1 ohm limits on automatic readings right, or should we use NFPA 77's 10 ohm and 1 megohm so that oxide on
   a contact doesn't stop the lab?
3. Where must the floor be static-dissipative: the powder room only, the powder zones and aisle, or the whole lab?
   What person-to-ground limit do you want, and is a lower limit needed for shock?
4. Are glass jars acceptable for coarse (150-300 µm) aluminium lots, or should every aluminium lot be in metal?
5. May powder-contact printed parts on the doser be ESD-grade plastic, or must they be metal?
6. Is about 25 % RH acceptable in the powder room with these controls, or do you want a minimum?
7. Is an ionizer at the doser's balance acceptable in the powder zone, given the area classification?
8. Who may do the yearly bond, footwear and floor tests, and what records do you want at inspection?
9. For Kardex and MiR: may we fit shoes to a Shuttle's lift and a bracket to a MiR250's top module, and is the lift
   earthed through its supply cable?

## Sources

SOURCES_PLACEHOLDER
