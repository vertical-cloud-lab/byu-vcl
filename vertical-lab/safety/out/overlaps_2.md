# Overlaps seen in topics 10-18 (`bill_rows_2.json`, `questions_2.json`)

The nine topics: hand-wash-sinks, hydrogen-detection, sharps-broken-glass, egress-and-emergency-info, visitors,
exposure-monitoring, electrical-safety, fire-blanket-burn-kit, exhausted-enclosures-combitac-exhaust. Coordinates are
#318's scene frame (mm). "PoU" is point-of-use (#452, PR #483).

**How the bill file reads.** Where a doc gives a range, `unit_usd`, `one_time_usd` and `yearly_usd` hold the midpoint,
and `*_lo` / `*_hi` hold the doc's range. `one_time_usd` is `count_318` × unit unless the doc gives a lump sum.
`yearly_usd` is annualised from the doc's own frequency, and the row's note says "derived" when that was done here.
`point_of_use_bom.py` came in with PR #483, one of the 18 batch PRs, so its rows count as `also_in`. They don't count as
`in_pr318_before_batch`. Only 2 rows are `in_pr318_before_batch`: the 23 AirGradient ONEs and the Shuttle disconnects.

1. **The aisle's west end is claimed by six topics.**
   - **egress:** the main exit door W at (-12,900, -4,300). It takes out rack W's 2nd bay from the south (y -6,381 to
     -3,714). Its keep-clear zone is x -12,900 to -11,400, y -5,207 to -3,714. Beside the door, at x -12,880: a pull
     station (y -5,050), the phone (-5,500), a horn/strobe (-5,800) and the map (-6,000). Outside: the key box, the 704
     placard and the door card.
   - **visitors:** gallery glazing in the same wall, x -13,000, y -6,900 to -900. Rack W's shelves come out across
     x -12,800 to -11,800, y -5,400 to -2,400.
   - **hand-wash:** S1 at (-11,500, -6,300), on a 1.2 m wet-wall panel in rack W's bay between y -9,200 and -6,457.
   - **PoU:** the west G1902 at (-11,683, -1,700), a sink at (-11,783, -3,000) inside the visitors' cleared bay, an
     e-stop at (-11,733, -2,300) and the clean-side board at (-11,733, 900).
   - **electrical:** EPO-W at (-11,300, -2,200), about 0.45 m from PoU's west e-stop.
   - **hydrogen:** an amber horn/strobe on rack W's upright at (-11,833, -3,714).

   So two hand-wash sinks 3.3 m apart serve the one powder boundary. hand-wash leaves the doors to #467 and the coat
   racks to #452.
2. **The south wall: PoU's door sits in the visitors' viewing bay.**
   - **PoU's "people's door"** is at x 2,000-3,000 on the south wall. Its board is at (1,300, -12,800), an e-stop at
     (3,300, -12,800) and a sink at (4,300, -12,800).
   - **The viewing bay** is x 1,900-6,400, y -12,800 to -9,800. It is a MiR forbidden zone, its visitor door is at
     x 4,150, and its PPE station is at y -13,300 to -12,950.
   - **egress** puts exits only at the aisle's ends.
   - **The 1.1 m gap between the hood and the DED** (x 2,110-3,238) is PoU's walkway and the visitors' floor-walk
     route. sharps puts three things in it: a floor Broken Glass box (2,400, -6,750), a tip box (2,750, -6,750) and a
     blade bank (2,400, -6,400).
3. **Hand-wash sinks.**
   - **hand-wash:** S1 only in #318 (S2 at the powder room from 6,000 ft²; S3 at receiving 0-1). Each sink has its own
     4 gal heater, an ASSE 1070 valve at 105 °F, soap, towels, a bin and a GFCI. A sink installed with a slab trench is
     $4,800-11,100.
   - **PoU:** 2 sinks with G5022 drench hoses and G6020 valves on the emergency tempered loop (a 120 gal heater).
   - hand-wash says not to tee a hand sink off the emergency water by default (its question 4). The deck eyewash on S2
     is #452's call.
   - Two more sinks elsewhere: respiratory-protection has a respirator wash sink, and cold-storage has a break-room sink.
4. **Fire blankets, burn kits, first aid.**
   - **fire-blanket:** 4 blankets ($110) and 4 hydrogel kits ($116.49) on the Class D posts (6 with the EOS and
     Meltio). At the hood's G1902 (450, -7,300): a burn station, a G5025 hand spray and a Class B cabinet ($186.99).
   - **PoU** says **"No fire blankets"**. It has 1 burn kit ($56) and 2 Class B cabinets ($365.95).
   - **sharps:** a Class B kit ($88), "combined with #452 and #463".
   - fire-blanket lists its cabinet only because it saw no other issue covering first aid.
5. **The B570 posts hold too much.**
   - **Three posts carry two topics' kits:** (-5,150, -1,400), (1,750, -1,150) and (5,380, -1,250). sharps hangs a
     dropped-vial kit on each, at z 1,150-1,700. fire-blanket hangs a blanket and a burn kit on two faces of each.
   - **The DED and EOS posts** also take a blanket and a kit.
   - **Spill kits** overlap too: PoU has 2 metal-powder kits, at (-6,250, 2,750) and (-12,400, -11,300), each with a
     lidded steel can, like sharps'. floor_cleaning's scoop and brush per family (StaticTec STS1345, already ordered)
     are inside sharps' kit.
6. **Three kinds of stop button at each end.**
   - **electrical:** EPO-W and EPO-E at (±11,300, -2,200). That is $89.99 a station plus $2,000-6,000 of shunt trips.
   - **PoU:** 5 e-stops on one network ($2,750), at the door, west (-11,733, -2,300), east (11,700, -3,000), north and
     the hood.
   - **egress:** 2 pull stations at (±12,880, -5,050).
   - electrical's "know which button does what" covers all four kinds, lockout included. lockout-tagout found the
     GXT5LI REPO and PSI5 EPO inputs that electrical's question 7 asks Vertiv about.
7. **Four alarm signals and a beacon.**
   - egress's fire-alarm horn/strobes: 4 in the scene and 3 in rooms, priced inside its fire-alarm work.
   - hydrogen's amber horn/strobes: 4-6 at $223.
   - #318's 8 PureAire O₂ horn/strobes.
   - PoU's 3 shower flow alarms.
   - visitors' red/green tour beacon.

   Hydrogen needs a colour and tone distinct from the fire alarm's (§916.8) and from the O₂ monitors'.
8. **AirGradients.**
   - **exposure** keeps #318's 23 ONEs ($5,290) and adds a yearly replacement budget of $2,000. It adds 2-3 ONEs (the
     machining cell; outside the powder-room door; the clean side), 1 Open Air and a rented DustTrak.
   - **powder-grounding-bonding** puts its own ONE, an RH monitor, inside the powder room. That makes two ONEs at the
     powder room's door.
9. **Signs and floor tape, repeated.**
   - **NFPA 704:** egress has 2 (2/4/5 by building size); PoU has 3.
   - **Evacuation maps:** egress has 2 in holders; PoU has 2 framed; visitors draws its tour route on the same map.
   - **Glasses-required signs:** PoU's 3, and the visitors' sign at the bay.
   - **No-water and burn signs:** PoU's 4 no-water signs, and fire-blanket's 8 signs.
   - **Tape:** egress's keep-clear zones (1 roll), visitors' 2 rolls, electrical's 7 working spaces and 3 charging
     areas, PoU's 5 rolls of dock boxes, and #318's own roll.
10. **Visitor PPE.**
    - **visitors:** 24 visitor specs, 12 reusable coats ($420), an H-2515 rack ($335), 150 pairs of conductive shoe
      covers ($113), a bench and bins.
    - **PoU:** 6 over-the-glasses specs and 25 disposable polypropylene coats ($39). visitors rejects polypropylene,
      which charges up and melts.
    - **powder-grounding-bonding:** 10 heel grounders for visitors. visitors' question 5 asks which footwear to use.
11. **Gloves, earplugs, extinguishers, the battery pail.**
    - **Cut-resistant gloves:** sharps has 24 pairs of A4; PoU has 6 pairs at the machining board.
    - **Earplugs:** exposure has an H-5103 dispenser at the rePowder, plus 0-1 at the plant; PoU has an LS-500 and
      earmuffs at the machining board.
    - **Extinguisher:** electrical adds a 4th B456 at (-2,300, -12,150) under IFC 309.5. PoU re-ran NFPA 10 and says
      "No new extinguisher". They apply different rules, and the answer hangs on electrical's question 1.
    - **Battery pail:** electrical replaces waste.md's unpriced pail with a CellSafe ($225) at (-2,300, -7,750).
12. **GFCI, exhaust, calibration, programs.**
    - **GFCI:** hand-wash wants one per sink ($300-800), but electrical's 10 receptacles leave out every sink.
    - **Fans:** hydrogen's 1-2 roof fans ($5,000-30,000) and 2 Shuttle top vents are separate from exhaust's
      powder fan ($3,000-8,000, $1,350 a year) and fume fan.
    - **Wet collector:** hydrogen and exposure both ask about an indoor wet collector (their questions 6 and 7).
      exhaust puts it outdoors.
    - **Calibration:** hydrogen's lift rental and remote-calibration adapters overlap working-at-height's tubes
      ($100-300 a head).
    - **Forming gas:** gas-cylinders and hydrogen both put a detector at the forming gas only with an argon blend, and
      both recommend N₂-balance forming gas.
    - **Respirator medical:** exposure's evaluation and fit test ($200-350 a year) duplicate respiratory-protection's
      rows.
    - **Lockout:** electrical's lockout kit and 70E training overlap lockout-tagout.
    - **Fire department pre-plan:** egress, hydrogen and electrical all add to the same pre-plan and key box.
