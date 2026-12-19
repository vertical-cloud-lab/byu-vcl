# Fixed shelves: price and installation complexity

Sterling, on [issue 505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505) (2026-12-05): "Run benchmarks
comparing total prices, installation complexity, and the full benchmark comparison for the multi-year simulated
campaigns". This folder is the first two: what each fixed-shelf layout would cost to build and run for ten years, and
how hard it would be to install, against PR 318's vertical lab (two Kardex Shuttles) and PR 410's flat lab (benches and
mobile manipulators). The campaign simulation and the safety review are separate.

**Nothing here is a quote.** Each price is a line in [`items.tsv`](items.tsv) with the page it came from, or marked
"stand-in" with its reasoning. Figures from PR 318, PR 406 and PR 410 are reused as those PRs give them. The layouts
are the concept's ([`layouts.py`](../../layouts.py)), not a vendor's design.

## The short answer

- **At lab scale the fixed racks cost more than the VLM lab, mostly because of the gantries and their safety.**
  - Layout A (96 pallets, two gantries): about **$1.53M** capital ($0.97-2.35M), **$3.8M** over ten years.
  - Layout B (one portal for two facing systems): about **$1.34M** ($0.83-2.05M), **$3.5M** over ten years.
  - The VLM lab: about **$0.88M** ($0.75-1.02M), **$2.9M** over ten years. The flat lab as PR 410 has it (today's
    43 instruments): about **$0.35M**, **$2.4M** over ten years.
  - The racks themselves are cheap: frames, beams, decks, guards, installation, pallets and the roof ties with their
    engineering come to about $0.10M for 96 positions, against $0.42M for two Shuttles.
  - The robots that reach the shelves are not. With its share of the safety review's interlocks, brakes, scanners
    and risk assessment, a gantry is about $0.34M (A type) or $0.49M (a B portal), mid. Layout A's two ($0.68M) cost
    more than the two Shuttles they replace ($0.42M); B's one portal a little more. The truck, its guidance and the
    floor works add about $0.15M.
  - The safety review's controls and the permits come to about $0.28M for layout A ($0.25M for B), against $0.11M
    for the items only the VLM needs. The largest are in-rack sprinklers if the fire marshal asks for them ($0-60k a system), the
    gantry cells' risk assessment and validation, the truck-gantry interlocks and the rack's sealed seismic design.
  - **Staff time is not in these totals** (PR 410 kept it apart too), but the safety review adds a lot of it: about
    1,700 h a year for layout A, $100-130k, almost all for a second trained person on the floor whenever someone is
    raised. That is the review's estimate for 96 pallets; like for like with PR 318's 12 powered trays it is about
    200 h. Counted in full, it would add more over ten years than the whole capital difference.
  - The fixed racks also take more floor than the Shuttles: 389 m² (A) and 362 m² (B), against 292 m² for the VLM
    lab and 398 m² for today's flat lab. The truck's 3.7-4.1 m aisle is most of the difference.
- **At four labs' scale (384 pallets) the best fixed layout comes level with four Shuttle pairs, before staff time.**
  - B3 (two travelling portals): about **$4.1M** capital and **$11.6M** over ten years, against **$3.5M** and
    **$11.6M** for eight Shuttles. B2 is $12.3M, A3 $12.8M, A2 $14.1M.
  - The VLM's ten years here use Kardex service at 10 % a year. At the twin's 3 % the eight Shuttles come to about
    $10.4M, below every fixed layout. The fixed layouts' safety staff time, about $0.4-0.5M a year at this scale, is
    not in their totals.
  - Fewer, larger gantries are what make the fixed racks competitive: one travelling portal serves 192 pallets. Whether
    one arm per 192 positions keeps up is the campaign simulation's question, not this one.
- **Installation is much harder than either comparator.** Scores of 23-27 out of 27, against 13-15 for the VLM and
  4-7 for benches (rubric below). Every fixed layout needs:
  - a building with about 45 ft to the roof steel (geom.py's 13.7 m), and none is listed to lease near BYU
    ([PR 344](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/small-high-bay.md));
  - racks tied to the roof, which the one rack-seismic guide we found (New Zealand's EQC) advises against, and a
    structural review of the roof;
  - stamped seismic rack calcs with special inspection, a high-piled storage permit and a sprinkler review;
  - floor grinding to VNA flatness, guidewire and a profileograph survey;
  - three custom-engineered systems with no catalogue product: the gantries, the removable forks and the ties.
- **The biggest uncertainties** are the gantries (31-43 % of capital; no one sells one this size off the shelf),
  the safety staff time (how often someone goes up), the building (a 45 ft bay is not in any rent here), the truck
  (quote-only), whether in-rack sprinklers are needed, Kardex's service rate for the comparator, and the rate for
  floor, which dominates every ten-year total.

![Ten-year cost of each layout, capital, upkeep and floor](totals.png)

*`python3 price.py`. Mid values; whiskers are the low-high corners of the ten-year total. Every bar includes, per lab,
two mobile manipulators and the floor machines' 241.5 m², which are the same in every option.*

## The numbers

<!-- price.py:headline -->
| Layout | Positions (tray equiv.) | Floor (m²) | Capital | Yearly cash, without floor | Floor a year (mid) | Ten years | Ten years against the VLM (mid) | Capital per position | Ten years per position |
|---|---|---|---|---|---|---|---|---|---|
| **Lab scale** (96 pallets ≈ the twin's lab) | | | | | | | | | |
| A: 96 pallets, 2 gantries | 48 | 389 | $1.53M ($969k-$2.35M) | $47k ($26k-$88k) | $170k | $3.83M ($1.83M-$5.35M) | +$935k | $32k | $80k |
| B: 96 pallets, 1 portal | 48 | 362 | $1.34M ($831k-$2.05M) | $42k ($24k-$77k) | $158k | $3.47M ($1.63M-$4.82M) | +$577k | $28k | $72k |
| VLM lab: 2 Shuttles, 45 trays | 45 | 292 | $884k ($750k-$1.02M) | $61k ($29k-$105k) | $128k | $2.89M ($1.52M-$3.69M) | - | $20k | $64k |
| Flat: 45 bench positions | 45 | 592 | $464k ($370k-$584k) | $14k ($12k-$16k) | $259k | $3.31M ($1.34M-$3.90M) | +$422k | $10k | $74k |
| Flat: today's 43 instruments | - | 398 | $353k ($291k-$433k) | $14k ($12k-$16k) | $174k | $2.36M ($1.02M-$2.76M) | −$536k | - | - |
| **Four labs** (384 pallets) | | | | | | | | | |
| A2: 384 pallets, 8 gantries | 192 | 1,496 | $5.46M ($3.48M-$8.38M) | $162k ($91k-$307k) | $654k | $14.12M ($6.70M-$19.62M) | +$2.55M | $28k | $74k |
| A3: 384, 4 travelling frames | 192 | 1,496 | $4.46M ($2.81M-$6.84M) | $131k ($78k-$236k) | $654k | $12.80M ($5.90M-$17.37M) | +$1.23M | $23k | $67k |
| B2: 384, 4 portals | 192 | 1,329 | $4.59M ($2.87M-$7.05M) | $142k ($81k-$266k) | $581k | $12.32M ($5.79M-$17.03M) | +$751k | $24k | $64k |
| B3: 384, 2 travelling portals | 192 | 1,329 | $4.07M ($2.53M-$6.27M) | $124k ($74k-$225k) | $581k | $11.62M ($5.37M-$15.83M) | +$53k | $21k | $61k |
| VLM x4: 8 Shuttles, 180 trays | 180 | 1,168 | $3.54M ($3.00M-$4.07M) | $243k ($116k-$421k) | $510k | $11.57M ($6.07M-$14.77M) | - | $20k | $64k |
| Flat x4: 180 bench positions | 180 | 2,368 | $1.85M ($1.48M-$2.33M) | $56k ($48k-$64k) | $1.03M | $13.26M ($5.34M-$15.59M) | +$1.69M | $10k | $74k |
<!-- /price.py:headline -->

- **Positions** are tray equivalents: a 2,450 mm Kardex tray is about one bay level of two 48 in pallets (2,438 mm),
  so 96 pallets are 48 trays. The VLM lab has 45 trays, of which 18 are in use (PR 406's `layouts.json`).
- **Yearly cash** is upkeep: service, inspections, permits, training. **Ten years** = capital + ten years of upkeep
  and floor + replacements due within ten years (a MiR250 base, a truck battery). Undiscounted.
- **Low and high** add every line's low or every line's high. They are corners, not a confidence interval.

Capital by category and the yearly lines (mid):

<!-- price.py:categories -->
| Layout | Storage | Services to positions | Robots | Truck, guidance, floor works | Safety, permits, training | Upkeep a year | Floor a year | Replacements | Safety staff time a year (not in totals) |
|---|---|---|---|---|---|---|---|---|---|
| A: 96 pallets, 2 gantries | $98k | $134k | $871k | $152k | $276k | $47k | $170k | $128k | $115k |
| B: 96 pallets, 1 portal | $98k | $134k | $704k | $151k | $252k | $42k | $158k | $128k | $115k |
| VLM lab: 2 Shuttles, 45 trays | $420k | $78k | $280k | - | $106k | $61k | $128k | $124k | - |
| Flat: 45 bench positions | $127k | $54k | $280k | - | $3k | $14k | $259k | $124k | - |
| Flat: today's 43 instruments | $33k | $37k | $280k | - | $3k | $14k | $174k | $124k | - |
| A2: 384 pallets, 8 gantries | $346k | $538k | $3.48M | $173k | $922k | $162k | $654k | $500k | $452k |
| A3: 384, 4 travelling frames | $346k | $538k | $2.66M | $173k | $743k | $131k | $654k | $500k | $450k |
| B2: 384, 4 portals | $346k | $538k | $2.81M | $161k | $733k | $142k | $581k | $500k | $450k |
| B3: 384, 2 travelling portals | $346k | $538k | $2.40M | $161k | $631k | $124k | $581k | $500k | $449k |
| VLM x4: 8 Shuttles, 180 trays | $1.68M | $312k | $1.12M | - | $424k | $243k | $510k | $496k | - |
| Flat x4: 180 bench positions | $506k | $216k | $1.12M | - | $12k | $56k | $1.03M | $496k | - |
<!-- /price.py:categories -->

## What each option includes

Only what differs between the options, plus the mobile manipulators, which the request asked to keep in. The
instruments, the floor machines, the fit-out (gases, chillers, power distribution) and the part of PR 318's safety
batch that every option needs (about $515k once and $31k a year, PR 410 §5) are left out of all of them.

| | Fixed racks (A, A2, A3, B, B2, B3) | VLM lab (PR 318) | Flat lab (PR 410) |
|---|---|---|---|
| Storage | Pallet racking, 3 bays x 8 levels x 2 pallets a system, 38 ft frames with seismic footplates, wire decks, guards; a 48 x 48 in steel pallet at every position; ties to the roof and the engineering for them | Two 9.15 m Kardex Shuttle XP 500s | Painted-steel lab casework: 28.98 m for today's lab (PR 406), or 45 x 2.45 m for 45 positions |
| Services to positions | A 20 A circuit per bay level and a Cat6 drop at every position, a utility box on each pallet; exhaust risers to 8 positions and gas to one pallet in four (24 at lab scale, the VLM's 12 coupled trays) | CombiTac couplings on 12 trays and 2 bays, a UPS on each powered tray | A circuit and a Cat6 drop at each bench position |
| Robots | Gantry AMMs (UR12e, 2F-85, wrist camera, axes, integration; their safety controls are under safety), plus two MiR250 + UR12e units a lab for the floor machines | Two MiR250 + UR12e units a lab | Two MiR250 + UR12e units a lab |
| Truck and floor | A man-up order picker with wire guidance, battery, charger, removable forks; guidewire, line drivers, aisle grinding, an F-min survey | none | none |
| Safety and permits | The safety review's controls ([`../../safety/controls.tsv`](../../safety/controls.tsv)): operator training, rescue plan and kit, harnesses, fall-protection training, gas monitors, pedestrian exclusion at the aisle ends, truck detection, the truck's charging area, rack guards, sealed seismic design, heavy anchors, instrument restraints, in-rack sprinklers (conditional), gantry brakes, truck-gantry interlocks, scanners, a risk assessment, hydrogen heads at the gantry parks, lockouts and gas valves per pallet, O₂ monitors, a rented lift for ceiling work, airflow monitors, yearly rack inspection. Ours on top: the rack building permit and special inspection, the high-piled storage permits, a fire protection engineer, in-rack sprinkler ITM | The items only the VLM needs, $106k ($72-140k) once and $3.3k a year (PR 410 §5) | Two more bonded floor plates at powder docks (PR 410 §5) |
| Floor | The floor machines' block, 241.5 m² a lab (PR 406), + the storage zone from `layouts.py` (the lanes' length x the floor depth) + 20 m² for the truck's bay | 292 m² (PR 406, with the safety rules) | 398 m² (today's), 592 m² (45 positions) |

**The scale-up comparator.** The 384-pallet layouts hold 192 tray equivalents, so the VLM comparator is four of PR
318's Shuttle pairs (eight 9.15 m units, 180 trays) and the flat one four 45-position labs. The 50 ft array (eight 15.15
m Shuttles) and PR 344's 13-unit array hold 352 trays, nearly twice as many, and need 51-53 ft or a different
building, so they would not compare like with like. Four pairs keep PR 318's unit, its 31.5 ft room and its prices.
Everything scales by four, including the mobile manipulators and the VLM-only safety items.

**Gantries, priced bottom-up** (no complete gantry of this size has a published price). Driven axis per gantry, from
`world.py`: an A-type gantry has a 10.3 m X beam and two 13.1 m Z columns (36.5 m); a B portal adds a 1.7 m Y slide
and has four Z columns (64.4 m); an A3 travelling frame has a 22.9 m travel axis, two Z columns and a 3.3 m X (52.0 m);
a B3 travelling portal travels on both sides (103.2 m). Each metre is priced at Vention's list prices for long
rack-and-pinion and belt axes ($2.3-7.7k/m); then the arm, gripper and camera, and integration at 1-3 times the arm's
price (Robotiq's rule of thumb is at least 3x for a whole cell). Mid: $296k for an A-type gantry, $424k for a B portal,
$385k for an A3 frame and $639k for a B3 portal, each with its rails. The safety review's gantry controls (brakes on
each Z column, the truck interlock, a floor scanner, a hydrogen head at the park, a share of the risk assessment) add
$45-65k a gantry; they are counted under safety.

## Installation complexity

![Installation complexity scores](install.png)

<!-- price.py:install -->
| Layout | Trades | Permits | Lead time | On site | Floor works | Building | Custom parts | Robot builds | Positions | Total (of 27) |
|---|---|---|---|---|---|---|---|---|---|---|
| Flat: 45 bench positions | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | **4** |
| Flat: today's 43 instruments | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | **4** |
| Flat x4: 180 bench positions | 1 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 3 | **7** |
| VLM lab: 2 Shuttles, 45 trays | 2 | 2 | 2 | 1 | 1 | 2 | 2 | 0 | 1 | **13** |
| VLM x4: 8 Shuttles, 180 trays | 2 | 2 | 2 | 2 | 1 | 2 | 2 | 0 | 2 | **15** |
| A: 96 pallets, 2 gantries | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 1 | 2 | **23** |
| B: 96 pallets, 1 portal | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 1 | 2 | **23** |
| B3: 384, 2 travelling portals | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 1 | 3 | **25** |
| A3: 384, 4 travelling frames | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | **26** |
| B2: 384, 4 portals | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | **26** |
| A2: 384 pallets, 8 gantries | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | **27** |
<!-- /price.py:install -->

The rubric (each criterion 0-3):

<!-- price.py:rubric -->
- **Trades**: 0: 3 or fewer; 1: 4-6; 2: 7-9; 3: 10 or more.
- **Permits**: one point each, at most 3: stamped rack calcs with special inspection; high-piled storage or a sprinkler redesign; a structural review of attachments to the building; the truck maker's written approval of a modification; fire-marshal questions on a non-standard machine.
- **Lead time**: 0: under 8 weeks; 1: 8-16; 2: 16-26; 3: over 26, or a custom build with no lead time found.
- **On site**: 0: under 2 weeks; 1: 2-6; 2: 6-12; 3: over 12.
- **Floor works**: 0: none; 1: anchors or a slab check; 2: plus saw-cut guidewire and a survey; 3: plus grinding, embedded rails or slab reinforcement.
- **Building**: 0: 18 ft clear or less; 1: up to 28 ft; 2: up to 36 ft (a few buildings near Provo); 3: over 36 ft (none listed near BYU).
- **Custom parts**: custom-engineered systems with no catalogue product, one point each, at most 3.
- **Robot builds**: custom robot units to build and commission: 0: none; 1: 1-2; 2: 3-5; 3: 6 or more.
- **Positions**: positions to teach and verify: 0: 10 or fewer; 1: 11-50; 2: 51-150; 3: over 150.
<!-- /price.py:rubric -->

The scores are ordinal. They say which option is harder and roughly why, not how many weeks or dollars harder.

| | Fixed racks | VLM lab | Flat lab |
|---|---|---|---|
| **Trades** | About 13: rack installer; a Utah-licensed structural engineer for the racks and the building's engineer for the ties; steel erector (ties, roof bracing, gantry columns); special inspector; electrician; data cabling; mechanical (exhaust risers) and gas fitter; sprinkler contractor and fire protection engineer; floor contractor (grinding, survey, guidewire saw-cut); truck dealer (guidance, forks with the maker); gantry builder; robot integrator; a safety integrator for the cross-vendor interlocks | About 8: Kardex's installers and riggers; electrician (each Shuttle's disconnect with 36 in of working space); robot integrator; the coupling build; mechanical (exhaust docks, downcomers, forced air); fire-alarm contractor (inputs to each Shuttle); hydrogen detection; structural (slab) | About 4: casework installer, electrician, data cabling, robot integrator |
| **Permits and approvals** | A building permit for racks over 5 ft 9 in, with stamped calcs to ASCE 7-22 and special inspection of the anchors ([Salt Lake City's rule](https://www.slc.gov/buildingservices/2026/04/09/13537/), used as the Utah example); a high-piled storage permit (IFC 105.6.22; Chapter 32 applies above 12 ft, and above 40 ft of storage the building needs a specially engineered sprinkler system); a structural review of the roof for the ties; the truck maker's prior written approval of the removable forks (OSHA 1910.178(a)(4)); the fire marshal's ruling on whether instrument pallets are storage, and on in-rack sprinklers | The fire marshal's questions on sprinklers over closed units and ESFR clearance (PR 318's safety README); a slab check for up to 70 t a unit | A building and electrical permit |
| **Long-lead items** | The gantries: linear slides were 20-26 weeks and robots 14-20 weeks in 2019 ([Assembly](https://www.assemblymag.com/articles/94746-increasing-lead-times-for-automation-components-become-an-issue-for-systems-integrators)), before any design time; no current figure found. 38 ft frames are custom (standard racking 1-10 business days, custom 8-12 weeks, [mh-usa](https://mh-usa.com/?p=403860)). The truck: no 2025-26 lead time found; Hyster-Yale's backlog fell by a third in 2025, and Yale advertises near-term build slots for order pickers | A 9.15 m Shuttle is not a standard size (Kardex QuickShip, 4-6 weeks, covers standard sizes only; PR 331's [procurement note](https://github.com/vertical-cloud-lab/byu-vcl/blob/1be1fdd/vertical-lab/procurement/build_our_own_vlm.md)); the couplings and UPSs | Casework and the mobile manipulators |
| **On site** (stand-ins) | Lab scale about 8-12 weeks: racks 1-2 weeks, ties and roof bracing 1-2, floor works 1-2, electrical and risers 2-3, sprinklers 1-2, gantries 4-8 to erect and commission, overlapping. Four labs: over 12 weeks | The Acceleration Consortium's Kardex install was planned at "about a week instead of three days" (PR 410); two units, couplings and integration about 2-6 weeks | 2-6 weeks |
| **Floor works** | Eight anchors a frame; guidewire saw-cut and epoxied along the lanes and spurs; aisles ground to Fmin 65/75 for 36-40 ft racks ([Hyster](https://www.hyster.com/globalassets/coms/hyster/north-america/documents/trucks/vna/vna-floor-flatness-flyer.pdf)) and surveyed; embedded floor rails for A3 and B3 | A slab for up to 70 t a unit on about 8.5 m² (PR 410); reinforcement, if needed, is not priced | None |
| **Building** | 13.7 m (45 ft) to the roof steel: the truck's guard reaches 12.49 m at full lift and the gantry parks above it at 12.95 m. PR 344 found nothing listed above 36-40 ft near BYU | 31.5 ft clear, 33 ft under ESFR: one 36 ft suite in the size range (Mountain Point Bldg 3, Bluffdale) | Ordinary height |
| **Commissioning** | Each gantry taught at its 48-192 positions; the gantry cells' risk assessment and validation (ISO 10218-2 / R15.06, in the safety review); the truck-zone interlock, brakes and aisle-end exclusion validated across vendors; the guidance commissioned by the dealer; the racks' special inspection | The arm at two openings; 14 couplings aligned to 4 mm; Kardex's start-up; the fire-alarm inputs tested | The arm at each bench dock |
| **Vendor-supported** | Racks (with stamped calcs), pallets, the truck as a stock model, UR12e and Robotiq parts, scanners, MiR units | Shuttles, MiR units, UPSs, CombiTac parts | Everything |
| **Custom-engineered (risk)** | The gantries (13 m Z columns, X beam, carriage, controls, their safety validation), the removable forks (no maker lists them), the roof ties, the spurs off the guide line (wire guidance guides along aisles), and A3/B3's floor and ceiling rails. About 33-42 % of capital (mid) | The couplings and the UPS on each powered tray (PR 318's own designs), about 9 % of capital; the exhaust docks inside the VLM-only safety items | None |

## Caveats

- **Gantry prices are the weakest link.** Vention's floor-track prices are used for 13 m vertical columns that lift a
  10 m beam, which need brakes or counterweights and a structural column: probably low for Z. A Güdel-class gantry is
  quote-only. With the gantry lines at their low end and the rest at mid, layout A's capital is about $1.32M and
  B's $1.17M (the VLM lab's mid is $0.88M); at their high end, $1.89M and $1.61M.
- **The building is not in the rent.** The floor rate is the twin's ($437/m² a year), as PR 410 used, from $123
  (an industrial lease near Provo at 28 ft) to $511. A 45 ft building near BYU would be purpose-built or need a pit.
  Shorter racks would fit a 36 ft (11.0 m) building: with six levels instead of eight, the top deck is at 7.5 m, the
  truck's guard at about 9.6 m with the platform there (the SP 1510's guard is 2.12 m above its platform) and the
  parked gantry at about 10.2 m, under 11.0 m less 18 in for sprinklers. Seven levels don't fit. That is a quarter
  fewer pallets per system (our arithmetic from geom.py, not a layout).
- **Roof ties may not be allowed.** The only rack-seismic guidance we found on it (New Zealand's EQC, seen in a
  search snippet, not a US code) keeps racks separate from the building. If the engineer says no, the ties' lines go
  and the frames and anchors get heavier; reinforcing the roof, if asked for, is not priced.
- **The aisle is counted as the racks' own.** If the truck aisle could double as the floor's 3.0 m robot aisle when
  the truck is away, layout A's floor would drop by up to 96 m² ($42k a year). Sharing an aisle between a man-up
  truck, robots and people needs traffic rules the safety review would have to accept.
- **Every position is powered and wired**, as the concept draws a power and data box on each pallet. Wiring only the
  VLM's 12 powered trays' worth (about 24 pallets) would cut the circuits, drops and pallet boxes by about $65k at
  lab scale.
- **Spurs into each bay** (the guide lines turn into every bay) are not what wire guidance does: it guides a truck
  along an aisle, and an order picker places a pallet by squaring up to the face. They are priced like aisle wire.
- **The truck's low end is a 300 in Doosan**, the only list price found (a 2023 state-contract list); Crown, Raymond,
  Toyota and Yale quote only, and none lists removable forks.
- **In-rack sprinklers** are priced from $0 (roof ESFR accepted: ESFR covers ceilings to 45 ft and storage to 40 ft,
  and this roof is at the limit) to the safety review's $60k a system. The fire marshal decides.
- **Staff time is not in the totals** in any option (PR 410 kept it apart too). For the fixed racks the safety
  review's staff-hour rows (the truck's daily check, a second person whenever someone is raised, the yearly interlock
  and brake tests) are in `items.tsv` as `staff:` lines and reported in the category table, not added. The second
  person dominates; it scales here with the number of pallets, from the review's 1,620 h for 96.
- **No discounting, no escalation.** Mixed price years: the Doosan list is 2023, the RiskLogic sprinkler figure 2002
  (used as a bound only); most others 2024-2026.
- **The safety lines are the safety review's** ([`../../safety/controls.tsv`](../../safety/controls.tsv), 53 rows as
  read on 2026-12-05, not yet committed), copied into `items.tsv` with their sources and with quantities scaled from
  layout A to each layout. The review gives low and high only, so mid is their midpoint; its conditional rows (in-rack
  sprinklers, the truck's UL EE option, truck bonding) start at $0. Of its "both" rows, the rented lift and the
  airflow monitors are counted for the racks (PR 410 counts the VLM's as VLM-only); the harness inspection and
  arc-rated clothing are common and left out. The VLM rows are already in PR 410's $106k. `price.py` warns if the
  review's file changes. An earlier pass of this benchmark priced its own safety list; it was replaced.

## Files

| File | What it is |
|---|---|
| [`items.tsv`](items.tsv) | Every cost line: scope, item, quantity rule, low/mid/high unit price, once or yearly, source, note |
| [`price.py`](price.py) | Reads `items.tsv`, writes `results.json`, `tables.md`, the two figures and this README's tables. `python3 price.py check` recomputes the layout geometry from `layouts.py` (needs pyvista) |
| [`results.json`](results.json) | Per layout: capital, yearly, ten-year (low/mid/high), by category, every line with its quantity, the parameters, the complexity scores |
| [`tables.md`](tables.md) | The tables above, and every line for every layout |
| [`totals.png`](totals.png), [`install.png`](install.png) | The two figures |

```bash
python3 price.py          # standard library + matplotlib
python3 price.py check    # geometry against layouts.py: all six layouts ok
```

## Sources

Opened pages, unless marked "snippet" (seen only in a search result). Every line's own source is in `items.tsv`.

**This repo (commit-pinned)**
- PR 410: [`vertical_lab_worth_it.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/notes/vertical_lab_worth_it.md) §5 (Shuttles, couplings, UPSs, VLM-only safety items, Kardex service, mobile manipulators, MiR250 life, the AC's install time); the twin's prices, [`twin/econ.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/twin/econ.py) (units, couplings, UPSs, service rates, floor rates)
- PR 318: [`safety/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/cf85d25/vertical-lab/safety/README.md) (the bill; sprinklers come with the shell; fire-marshal questions)
- PR 406: [`twin_floorspace.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1807420/vertical-lab/notes/twin_floorspace.md) and [`layouts.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1807420/vertical-lab/out/floorspace/layouts.json) (292, 398 and 592 m²; the floor machines' 241.5 m²; bench length; trays in use)
- PR 344: [`small-high-bay.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a30dab/facility/small-high-bay.md) (rents near Provo, clear heights, nothing above 36-40 ft)
- PR 331: [`build_our_own_vlm.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1be1fdd/vertical-lab/procurement/build_our_own_vlm.md) (Kardex lead time)
- The concept: [`layouts.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1c29d5/fixed-shelf-lab/layouts.py), [`geom.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1c29d5/fixed-shelf-lab/geom.py), [`world.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/e1c29d5/fixed-shelf-lab/world.py); issue 505's thread (Crown SP 1500 spec, tether and harness standard, no removable forks listed)
- The safety review: [`../../safety/controls.tsv`](../../safety/controls.tsv) (not yet committed when read); its own sources (Crown's SP 1500 spec sheet, HSE HSG76, PR 318's `bill.json`, staff rates) are copied into each of its lines in `items.tsv`

**Racks, pallets, services**
- Uprights: [Steel King 42 x 288 in, $769](https://www.globalindustrial.com/p/sk2000-boltless-teardrop-upright-frame-42d-x-288h-41430-lb-cap-green); [Interlake 42 x 240 in, $575](https://www.globalindustrial.com/p/interlake-mecalux-pallet-rack-tear-drop-welded-upright-frame-42-d-x-240-h-green-new); [Uline 42 x 144 in, $270](https://www.uline.com/Product/Detail/H-6201/Pallet-Racks/Pallet-Rack-Additional-Uprights-42-x-144)
- [120 in beam pair, $199.95](https://www.globalindustrial.com/p/120-pallet-rack-beam-5575-lbs-cap); [wire deck, $41-45](https://www.uline.com/Product/Detail/H-5724/Pallet-Racks/Pallet-Rack-Wire-Decking-46-Wide-42-Deep); [Interlake decks](https://mh-usa.com/pallet-rack/cost-pricing/); [cost per position, $55-200](https://ecseco.com/blog/how-much-does-pallet-racking-cost/); racking lead times, [mh-usa](https://mh-usa.com/?p=403860)
- [Salt Lake City racking permit rules](https://www.slc.gov/buildingservices/2026/04/09/13537/); EQC drive-in rack guidance (snippet), [PDF](https://www.eqc.govt.nz/assets/Publications-Resources/211-Seismic-Design-Concepts-and-Standard-Details-for-Drive-In-Pallet-Rack-Structures-compressed.pdf)
- Pallets: [Uline steel 48 x 48, $275-295](https://www.uline.com/Product/Detail/H-7124/Pallets/Galvanized-Steel-Pallet-48-x-48); [Uline aluminium, $510](https://www.uline.com/Product/Detail/H-4063/Pallets/Aluminum-Pallet-48-x-48)
- Electrical and data: [Starline/Legrand installation cost sheet](https://starlinepower.com/sites/default/files/files/BUS-Installation-Cost-Comparison_R2.pdf); [Fixr Cat6](https://www.fixr.com/costs/upgrading-to-cat6-cabling); [Unió Digital](https://unio.digital/blog/structured-cabling-cost-per-drop); HomeAdvisor 20 A circuit (snippet)
- Lab casework: [OnePointe, 2026](https://www.onepointesolutions.com/blog/lab-casework-materials-guide/)

**Gantries**
- Vention: [UR 7th axis 6,685 mm](https://vention.com/designs/19476); [rack-and-pinion 7th axis 3.8 m](https://vention.com/designs/333739); [transfer unit 6,660 mm](https://vention.com/designs/356508); [UR12e, $44,636](https://vention.com/parts/universal-robots-ur12e-collaborative-robot-arm-3443)
- [Robotiq 2F-85, $5,990](https://www.roboticscenter.ai/store/product/robotiq-2f-85-gripper/); [Robotiq wrist camera, $9,863](https://www.roboticscenter.ai/es/store/product/robotiq-wrist-camera); [Robotiq on integration cost](https://blog.robotiq.com/what-is-the-price-of-collaborative-robots)
- [Mazzella, overhead crane costs](https://www.mazzellacompanies.com/learning-center/what-is-the-cost-of-an-overhead-crane/)
- Lead times: [Assembly, 2019](https://www.assemblymag.com/articles/94746-increasing-lead-times-for-automation-components-become-an-issue-for-systems-integrators)

**Truck, guidance, floor**
- [Doosan BOP15S-9 list, Iowa state contract, 2023](https://bidopportunities.iowa.gov/Home/ShowContractDocument/52620121-cafb-4ba2-b969-bc46641f3eb2) ($60,037 with a 240 in mast; masts to 300 in; freight $1,270); [Toyota, forklift pricing](https://www.toyotaforklift.com/resource-library/material-handling-solutions/finance/forklift-pricing-101-what-you-should-know); wire guidance kit, [forum, 2007](https://www.forkliftaction.com/forum/question-for-crown-gurus.aspx?q=4320) (snippet)
- [Battery prices, 2026](https://www.forkliftaction.com/news/forklift-battery-replacement-cost-2026-guide-what-youre-really-paying-for.aspx?n=34381)
- [AK Equipment, wire and rail guidance](https://www.akequipment.com/wire-guidance/); [Hyster VNA floor flatness](https://www.hyster.com/globalassets/coms/hyster/north-america/documents/trucks/vna/vna-floor-flatness-flyer.pdf); [Terrapin, grinding and survey costs, 2026](https://terrapincg.com/news/warehouse-slab-flatness-levelness-ff-fl-racking-2026)
- Lead times: [Hyster-Yale 10-K, 2025](https://www.sec.gov/Archives/edgar/data/1173514/000117351426000049/hy-20251231.htm)

**Fire protection and permits**
- [IFC Chapter 32 (as adopted by Seattle, 2021)](https://seattle.gov/documents/Departments/SDCI/Codes/SeattleFireCode/2021SFCChapter32.pdf); [Utah County Fire Marshal fees](https://www.UtahCounty.gov/apps/WebLink/Dept/FIREMARSHAL/newfeeschedcurrent_1.pdf); [Lehi operational permits](https://www.lehi-ut.gov/departments/fire-department/operational-permits/); [Provo fee ordinance 2023-7](https://provo.municipal.codes/enactments/Ord2023-07/media/original.pdf)
- [ESFR limits](https://www.phcppros.com/articles/10550-are-esfr-sprinklers-ok); [warehouse fire suppression costs, 2026](https://warehousingcosts.com/guides/warehouse-fire-suppression-costs)

**Consulted for our own safety list, then superseded by the safety review's figures** (they bracket its prices):
[stamped rack calcs, $1,200-2,000](https://rackandshelf.com/?p=17313); [end-of-rack protector, $165-175](https://www.uline.com/Product/Detail/H-4905/Safety-Guards-Barriers/End-of-Rack-Protector-Right-Side);
rack inspection, [DFW](https://dfw-pallet-racking.pages.dev/areas/mckinney-tx/rack-inspection-repair/) and
[Mazzella](https://www.mazzellacompanies.com/learning-center/how-much-does-a-pallet-rack-inspection-cost/) (snippet);
[RiskLogic, in-rack heads (2002)](https://risklogic.com/esfr-vs-conventional-sprinklers);
[Omron safety scanner, $6,918](https://www.digikey.com/en/products/detail/omron-automation-and-safety/OS32C-SP1-4M/4987788);
[operator training, 2026](https://www.safetyevolution.com/blog/forklift-training-cost);
[order-picker fall protection](https://www.forklifttrainingsystems.com/order-picker-fall-protection/);
[MMH on in-aisle detection](https://www.mmh.com/article/jumping_on_the_narrow_aisle_trend);
[aisle signal, $1,349](https://www.globalindustrial.com/p/360-aisle-signal-1-box-4-sensors-3-lights-15l-cord);
[truck planned maintenance](https://www.eliftruck.com/pricing-guides/forklift-maintenance-budget-breakdown.asp);
used order pickers, [eliftruck](https://www.eliftruck.com/details/919321-2622/year-2017-fuel-electric-make-crown-model-sp3500/type-electric-order-picker-capacity-3000-condition-used).
