# Overlaps seen in topics 1-9 (`bill_rows_1.json`, `questions_1.json`)

Coordinates are #318's scene frame (mm). "Defers" means the doc itself says the item is the other issue's.

**Already in PR #318's bill, though point-of-use counts it as new.** `notes/safety.md` bills 2 Guardian G1902s
($967.75) and 2 mixing valves (~$994), for the fume hood and the ICP-MS spot. It also lists "plumbing, a floor drain"
×2, unpriced. `point_of_use.md`'s "$68,476 new" still counts all three G1902s and valves (about $4,100 at its prices).
`bill_rows_1` splits those rows, so 2 of each are `in_pr318_before_batch`.

The `in_pr318` one-time sum ($77,332) includes about $16,000 that #318 listed or drew but never priced:
- the 2 drains and 2 plumbing runs ($11,000 here);
- #371's two hood base cabinets ($4,993 in flammable-corrosive-storage).

1. **G1902 showers** (point-of-use: 3 units, each with a valve, drain and flow alarm):
   - Locations: the hood (450, -7300), kept; the east end (11015, -5750), now built whatever the ICP-MS does; the
     west end (-11683, -1700), new.
   - fire-blanket-burn-kit hangs a burn-cooling hand spray (Guardian G5025, $247) on the hood shower's column and
     defers the shower to #452.
   - electrical-safety: the hood shower's spray square is 33 mm from charger 1. It wants a GFCI plus either a splash
     shield or a moved charger, and "the combining step with #452 decides".
   - The south row west of the hood is crowded. flammable-corrosive-storage adds its 45 gal cabinet (x -2050), a spill
     kit (-1200, -6950) and a 12 gal base/oxidizer cabinet (x -550) beside the shower, and electrical-safety's battery
     pail goes at (-2300, -7750).
2. **Sinks:**
   - **point-of-use:** 2 hand-wash sinks with Guardian G5022 drench hoses on G6020 valves, at (-11783, -3000) and the
     door (4300, -12800). They are fed by one 120 gal, 140 F, 18 kW heater and 5 runs at $2,500.
   - **hand-wash-sinks:** 1 sink at 3,000 ft², 2 at 6,000-10,000 ft², plus one at receiving. Each has its own 4 gal
     heater at about 105 F and costs $4,000-11,000 installed. It keeps the emergency tempered water separate (its Q4).
     It defers racks, glove bins, straps, mats and eyewashes to #452, and calls an eyewash on its sink "#452's call".
   - **Other sinks:** respiratory's wash station is "separate from #462's sink", with its plumbing in #462's quote.
     cold-storage has an unpriced break-room sink.
3. **Burn kits and fire blankets:**
   - point-of-use has 1 burn kit ($56) on the clean-side board (-11733, 900) and says **"No fire blankets"**.
   - fire-blanket-burn-kit wants a blanket and a hydrogel kit on each hot station's Class D post: 4 posts in round
     11, 6 with the scale-up. Its Q5 asks whether #452's stop, drop and roll is preferred.
   - First aid: point-of-use has 2 Class B cabinets. sharps-broken-glass wants laceration supplies "combined with
     #452 and #463".
4. **Extinguishers:** point-of-use re-ran NFPA 10 and finds no new unit needed. electrical-safety proposes a 4th B456
   at (-2300, -12150) for the MiR chargers, left to "the combining step, with #452".
5. **Visitors:**
   - point-of-use: 6 over-the-glasses specs ($9.49) and a box of 25 disposable polypropylene coats ($39) at its door.
   - visitors: its own station outside the bay's door (x 2,600-5,500, y about -13,300), with 24 over-the-glasses
     pairs, a $182 dispenser, 12 reusable coats ("not disposable polypropylene, which charges up and melts") and 150
     pairs of conductive shoe covers.
   - visitors defers staff gowning to #452, and its visitors never cross #452's powder boundary.
6. **Respirators at the gowning station:**
   - respiratory puts 1 cabinet (2 at 6,000-10,000 ft²), a PAPR shelf, a wash station, a used-filter can and signs
     "at #452's gowning station".
   - Its guess, (-11833, -3714), sits on the edge of egress's west-exit keep-clear zone (x -12900..-11400,
     y -5207..-3714).
   - #452's No. 32 doffing order has no respirator step. respiratory wants it on first and off last.
   - Spare P100s go in #452's powder kits.
   - exposure-monitoring also prices the medical evaluation and fit test.
7. **ESD gear:**
   - point-of-use: 8 FR-antistatic coveralls, 6 wrist straps, 12 tacky-mat cartons a year and 1 footwear tester.
     Its 4 coat stands are at (-7000, 2750), (-12600, -9600), (6300, -200) and (4300, -7600).
   - powder-grounding-bonding defers the coats, straps and mats to #452. It adds 2 more testers, 8 pairs of shoes a
     year, 10 heel grounders (visitors proposes shoe covers instead, its Q5), 7 ground bars and an $8-21k floor.
   - Powder spill tools, three versions:
     - point-of-use: 2 powder kits with an Ampco scoop and pan each, and 1,000 antistatic bags;
     - powder-grounding-bonding: 2 scoops (`in_pr318` via `floor_cleaning.md`) and about $300 a year of liners;
     - sharps-broken-glass: 3 dropped-vial kits on the B570 posts.
8. **Chemical spill kits:**
   - point-of-use: 1 KIT311 plus Spill-X ($1,232) at (1700, -7450).
   - flammable-corrosive-storage: 2 Brady SKH-20 ($270 each, plus $50 a year), at (-1200, -6950) and the ICP-MS
     station.
   - chemical-hygiene-plan: 2, unpriced.
   - The working tree's `point_of_use.py` already settles one kit at (410, -9300). That is about 0.3 m from
     cold-storage's lab fridge at (200, -9100).
9. **Cabinets:**
   - flammable-corrosive-storage owns liquids: 1 new 45 gal cabinet, the hood's 2 base cabinets (#371's), 1 new
     12 gal cabinet, and the ICP-MS acid cabinet.
   - cold-storage defers cabinets to it; flammable storage leaves the fridge ($2,564) to cold-storage.
   - gas-cylinders needs no gas cabinet: 0 units, $2,695 if a flammable argon-H2 blend is chosen.
   - Others: the respirator cabinet ($180), the fall-protection gear cabinet ($400) and 2 lockout stations ($321).
10. **O2 monitors:**
    - safety.md's 8 ($21,760) are carried.
    - gas-cylinders moves one to the bank's room in larger buildings, and adds a $2,500 sensor inside Shuttle 2 if
      helium rides on tray M.
    - chemical-hygiene-plan adds their calibration, unpriced.
11. **E-stops, EPO and isolation:**
    - point-of-use: 5 e-stops ($108 each) on a $2,750 network, at (3300, -12800), (-11733, -2300), (11700, -3000),
      (1800, 2700) and (2110, -6350).
    - electrical-safety: 2 EPOs at the exits.
    - lockout-tagout: both are control devices, not isolation.
    - Dock breakers: lockout-tagout puts them on a board behind each Shuttle ($6-12k); electrical-safety puts them in
      LP-N on the north wall.
    - Lockout gear: lockout-tagout's 2 stations (about $4k) against electrical-safety's one $65-116 kit.
12. **Doors and signs:**
    - point-of-use's people's door is "ours", in the south wall (x 2,000-3,000), and visitors agrees.
    - egress puts the exits in the west (-12900, -4300) and east walls, with 2 exterior NFPA 704 placards and 2 maps.
    - NFPA 704: point-of-use 3; gas-cylinders 1 at the plant-room door; egress 2 plus the room doors.
    - Evacuation maps: point-of-use 2.
    - Exit signs, emergency lights, pull stations and sprinklers: point-of-use names them, egress counts them.
    - The no-food sign shares a panel with #452's PPE sign.
13. **Gas:**
    - point-of-use names cylinder restraints; gas-cylinders prices 12 brackets.
    - lockout-tagout's ~25 lockout valves and 4 cylinder-valve lockouts sit at gas-cylinders' 4 point-of-use panels.
    - chemical-hygiene-plan's gases SOP is the same as gas-cylinders' cylinder SOP row.
    - working-at-height adds $100-300 calibration tubes per roof head. Hydrogen-detection sets the count.
14. **Programs:**
    - chemical-hygiene-plan's 3 hood monitors and face-velocity tests vs exhausted-enclosures' 8 monitors.
    - Medical: chemical-hygiene-plan's clinic, respiratory's evaluations and exposure-monitoring.
    - Noise: point-of-use's earplugs "until a noise survey" vs exposure-monitoring's survey.
    - SDS: point-of-use has a QR code on 3 boards; chemical-hygiene-plan has about 50 QR codes, a $465 tablet and an
      $86 binder.
    - Shuttle confined space is asked in both lockout-tagout and working-at-height.
15. **Not safety:** gas-cylinders' microbulk argon tank ($6,240 a year) is already costed in `facility/utilities.md`.
