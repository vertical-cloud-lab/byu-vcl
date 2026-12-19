# Specific sites, Lehi first, with maps and pictures

*If we were to build a facility like the [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
visualizations*, these are the specific buildings to look at first, with Lehi in front as Sterling asked on
[PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344). Requirements, the full site table and costs are in
[`README.md`](README.md); utilities in [`utilities.md`](utilities.md); zoning and safety in
[`zoning-and-safety.md`](zoning-and-safety.md). **Nobody was contacted.** Listings were read on 2026-11-12 and
2026-11-13 and change weekly. Newmark's shortlist of 2026-12-04, with Axia first, is
[below](#newmarks-shortlist-axia-first), with the [choice of Shuttle height](#the-decision-915-m-or-875-m-shuttles)
it turns on.

Rush-hour and off-peak drive and transit times from every site below to the BYU Engineering Building, the U of U
Warnock Engineering Building, Provo Airport and SLC International are in [`travel-times.md`](travel-times.md), with
the same site numbers as the maps.

## What #343 holds so far

- **The ask (Sterling, 2026-11-12).** If we built a facility like the #303 visualizations
  ([PR #318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318)), where could it go? Requirements, candidate
  sites near BYU (Lehi first), renovate or build, comparables, and a figure. Draft emails rather than contacting
  anyone. Gage adds sites, contacts and numbers on the issue.
- **First pass: PR #344.** [`README.md`](README.md) has the requirements, 23 leases, 2 sales and land, renovate or
  build ($124-440/ft² of fit-out and 6-20 months, against $370-854/ft² and 2-3 years to build), comparables (Radical
  AI's new lab is 45,000 ft², not 40,000), contacts, and the footprint figure. Seven draft emails are in
  [`drafts.md`](drafts.md).
- **Gage: which utilities can we hook into?** Answered on branch `claude/issue-343-20261112-2223`, now merged here as
  [`utilities.md`](utilities.md). Only power, natural gas, water, sewer and telecom come from outside. We would build
  argon, nitrogen, chilled water, compressed air, exhaust and standby power ourselves. **No R&D zone in Utah has argon
  on tap.** It comes as liquid by truck into a tank the supplier rents us. Drafts 8 and 9.
- **Gage: his contact at Newmark Mountain West says 36 ft clear is usually the most these buildings have.** That
  matches what the listings show.
- **Gage: zoning, safety rules, safety systems, and what else to look for.** Answered on branch
  `claude/issue-343-20261112-2241`, now merged here as [`zoning-and-safety.md`](zoning-and-safety.md). R&D is
  permitted outright in Lehi's LI, BP and T-M zones and Holbrook's flex zone, in Provo's R&BP, and in Lindon's LI and
  R&B. The city fire code does most of the work, with UOSH, DEQ and the pressure-vessel inspectors adding the rest.
  The doc has a ten-point checklist for a 20,000 ft², 36 ft building. Drafts 10 and 11.
- **Sterling: continue in PR #344.** Both branches were fast-forwarded into it on 2026-11-13, so this PR now holds
  everything above.
- **What the #318 lab needs from a building** (2026-11-17, with PR #318's safety rounds since): [`needs.md`](needs.md).
  Since #318's round 14 the Shuttles are 9.15 m, which needs 33 ft clear under ESFR: a 36 ft building.
- **Gage: Newmark's ten properties** (2026-12-04, posted 2026-12-05): Axia first, MOCA as the fallback, and a question
  for Sterling, 9.15 m or 8.75 m Shuttles. Folded in [below](#newmarks-shortlist-axia-first), with the drive times
  for the eight new buildings (16-23) in [`travel-times.md`](travel-times.md).

## Height is a variable, not a cut-off

Fifty feet is what the drawn array (eight 15.15 m Shuttles) would need, not a requirement for the building. The same
352 powered trays fit under any common clear height, in more, shorter units. The rows below come from the
[height table](README.md#height), which uses `scale.py`'s slot rule with 18 in kept under the sprinklers. The 18 ft
row is the Spring Heights entry in the [site table](README.md#lease-the-short-term-path-lehi-first).

| Clear height | Units for 352 trays | Lehi sites with that height |
|---|---|---|
| 18 ft | about 32 × 4.95 m | 4 (1657 N State St, 17-18 ft) |
| 24 ft | 21 × 6.85 m | 5 (Millplace Park) |
| 26-33 ft | 15-21 units | 3 (Thanksgiving Way) |
| 32 ft | 15 × 9.25 m | 1 and 2 (Holbrook, Lewis Landing) |
| 36 ft | 13 × 10.45 m at most; 15 × 9.15 m at the height of #318's own two units since round 14 | none in Lehi; Springville, Bluffdale, Herriman |
| about 51 ft | 8 × 15.15 m (as drawn) | none; a pit or a purpose-built high bay |

So height trades against the number of units: every step down adds units, extractors to maintain and rail length,
not a hard stop. A 32 ft Lehi building needs 15 units instead of 8. Whether that beats a pit or a high bay depends on
Kardex's price per unit and upkeep, which draft 2 asks for.

**The lab floor's own two Shuttles are 9.15 m (30 ft) since #318's round 14** (2026-11-20), drawn under roof steel at
10.97 m, a 36 ft building
([`kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/66ca58e/vertical-lab/notes/kardex_height.md)):
- **What a 9.15 m unit needs:** a room at least 9,170 mm tall (Kardex: the unit plus 20 mm), and the sprinkler
  deflectors at 31.5 ft or higher with NFPA 13's 18 in, or 33.0 ft with ESFR's 36 in.
- **Under 36 ft** that leaves about 1.8 m (6 ft) between a unit's top and the roof steel, for the sprinklers, the
  high-bay lights at 10.2 m and the hydrogen heads PR #318's safety docs put within about 12 in of the deck. The cable
  tray and the argon line go round the units' backs at 4.15-4.3 m, not over them.
- **Under 32 ft** a 9.15 m unit fits only without ESFR. Under ESFR the tallest is 8.75 m (23 trays), and Holbrook
  Bldg 5 lists ESFR.
- **Lower buildings** take the lab with shorter units and fewer trays; 3.95 m fits anywhere.
- **Kardex's grid** runs from 2,550 mm in whole 100 mm steps, so the tallest unit under 36 ft is 10.45 m (28 trays),
  not 10.5 m. It still takes 13 units, and the other rows' counts don't change.

## Newmark's shortlist: Axia first

On 2026-12-04 Newmark Mountain West recommended ten properties, and Gage checked them against this PR's numbers.
Sterling posted that analysis on [PR #344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344#issuecomment-7444132027)
on 2026-12-05. This section summarizes it and checks it against this folder.
- **The figures are the analysis's.** It drew on Newmark's brochures, a CoStar report licensed to Newmark, and
  Newmark's power survey of 2026-11-24. None of these is in this repo, and every figure needs the landlord's
  confirmation.
- **The rents are estimates, not quotes.** Only Pioneer Rd, MOCA and Hightech Park publish an asking rent.
- **Nobody was contacted.** Draft 11 holds the questions ([`drafts.md`](drafts.md)).

**Its ranking:**
1. **Axia Business Park, Herriman (15): recommended.** It is the only listing that clears every filter: 36 ft clear,
   a 28,177 ft² suite that holds ten a day, M-1 zoning, a new slab that may be cut, a 14 × 16 ft drive-in door, and
   2,400 A at 480 V listed as available to the suite.
2. **MOCA Mountain View, West Valley City (16): the best fallback.** It is FM Global compliant, zoned Manufacturing,
   and has 3,000 A, expandable to 6,000 A. Both buildings are vacant or nearly so, so we could pick an end bay. Against
   it: 32 ft clear and the highest asking rent.
3. **Central Commerce Center Bldg 1, Salt Lake City (17): workable.** A 21,200 ft² bay and 2,600 A remaining, at
   32 ft.
4. **West Jordan Logistics Center (18): workable.** 22,398 ft², but its 3,400 A is shared across 168,000 ft².
5. **1874 S Pioneer Rd, Salt Lake City (19): the cheapest,** at $0.89/ft²/month asking. But it is 14-28 ft clear,
   in a 1968 Class C building.
- **Not recommended:**
  - Airport Technology Park (20): 16 ft clear and one 10 × 10 ft door.
  - Hightech Park (21): 18 ft, Regional Commercial zoning, and a sublease.
  - Four with smallest suites of 32,500-113,400 ft²: 201 Commerce Center Bldg 3 (22), 9000 South Bldgs 1 and 2 (23),
    and Central Commerce Bldg 2 (17).
- **Not in the package:** a standalone building of about 18,000 ft² in West Salt Lake, formerly a Bitcoin miner.
  Newmark's broker mentioned it on 2026-11-19. A building of our own settles the powder room outright.

### The ten against the filters

Newmark's ten properties are eleven buildings, since 9000 South has two. Axia comes first, then the analysis's
order.
- **The numbers** continue the maps' 1-15; 16-23 aren't on the maps.
- **Power to the suite** is the figure a flyer ties to the space, where there is one. Otherwise it is an even share
  of the building's service by floor area, as in [`needs.md` §9](needs.md#power).
- **The Shuttle column** is ours, on Kardex's grid ([below](#the-decision-915-m-or-875-m-shuttles)).
- **The drive** is ours, at 1:00 PM from the site ([`travel-times.md`](travel-times.md)).

| # | Property | Smallest suite, ft² | Clear | Power to the suite, 480 V | Grade door | Outside wall for a powder room | Zoning | #318's 9.15 m Shuttles | Rent, estimate, a month | Midday drive to BYU · the U, min | Fit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 15 | **Axia Business Park**, 15897 S Axia Dr, Herriman | **28,177** | **36 ft** | **2,400 A listed for the suite**; 1,600 A and 4,000 A elsewhere, for the building | one 14 × 16 ft | front and rear walls; **an interior unit** | M-1 | **fit under ESFR** | **$31,000-37,500** | 30-50 · 35-55 | **best** |
| 16 | MOCA Mountain View Bldgs 1-2, 6845 W 5400 S, West Valley City | 17,360 / 18,480 | 32 ft | about 350-400 A by area; 3,000 A, expandable to 6,000 A | 14 × 16 ft | end bays likely open | M (Manufacturing) | only without ESFR; 8.75 m under it | $23,000-26,000 (one bay) | 45-75 · 24-45 | strong fallback |
| 17 | Central Commerce Center Bldg 1, 4209 W Central Ave, Salt Lake City | 21,200 | 32 ft | about 850 A by area, of 2,600 A remaining | 12 × 14, 14 × 16 ft | ask | not listed (M-1 in a LoopNet snippet) | only without ESFR; 8.75 m under it | $22,000-26,000 | 50-70 · 20-40 | workable |
| 18 | West Jordan Logistics Center, 5172 W Old Bingham Hwy | 22,398 (Unit 5) | 32 ft | about 450 A by area, of 3,400 A | 14 × 16 ft | Unit 5 is interior; Unit 1 (45,524) is an end | M-1 | only without ESFR; 8.75 m under it | $23,000-27,000 | 40-60 · 30-55 | workable |
| 19 | 1874 S Pioneer Rd, Salt Lake City | 20,770 (Unit C) | 14-28 ft | about 900 A by area, of 3,000 A ("to be verified") | 12 × 14 ft | end unit | M-1 | no: 7.55-8.05 m at most, where it's 28 ft | $19,000-21,000 | 45-65 · 20-35 | height fails |
| 20 | Airport Technology Park Bldg C, Ste 200, 420 N 2200 W, Salt Lake City | 28,893 | 16 ft | 1,600 A | 10 × 10 ft only | ask | M-1 | no: 3.95-4.35 m at most | $33,000-42,000 | 45-65 · 16-30 | height and door fail |
| 21 | Hightech Park (sublease), 7036 S High Tech Dr, Midvale | 10,000-60,000 | 18 ft | about 150 A per 10,000 ft² | 10 × 12 ft | ask | RC (needs the city's approval) | no: 4.55-4.95 m at most | $28,000-29,000 (20,000 ft²) | 35-50 · 20-35 | fails |
| 22 | 201 Commerce Center Bldg 3, 4387 W 2100 S, West Valley City | 32,500 | 32 ft | about 500 A by area, of 2,000 A | 12 × 14 ft | end bays open | not listed | only without ESFR; 8.75 m under it | $30,000-36,000 | 45-65 · 20-40 | too big, little power |
| 23 | 9000 South Bldg 1, 6081 W 9000 S, West Jordan | 34,444 | 32 ft | about 400 A by area, of 1,000 A | 14 × 16 ft | ask | not listed | only without ESFR; 8.75 m under it | $32,000-37,000 | 40-65 · 30-55 | too big, little power |
| 23 | 9000 South Bldg 2 | 46,118 | 36 ft | about 750 A by area, of 1,800 A | 14 × 16 ft | ask | not listed | fit under ESFR | $42,000-49,000 | 40-65 · 30-55 | too big |
| 17 | Central Commerce Bldg 2, 4105 W Central Ave | 113,400 | 36 ft | 4,000 A for the building | 12 × 14, 14 × 16 ft | | not listed | fit under ESFR | about $93,000-111,000 | 50-70 · 20-40 | far too big |

**What the filters leave:**
- **Only Axia passes all of them.**
- **MOCA, Central Commerce Bldg 1 and West Jordan pass with a height penalty:** #318's 9.15 m Shuttles fit their
  32 ft only without ESFR. Under ESFR the tallest is 8.75 m, 23 trays a unit instead of 24.
- **The rest fail on size, height or zoning.**

**Where the analysis and this folder differ on a building:**
- **Axia's power** is the one to settle (below).
- **9000 South Bldg 1:** a search snippet of a listing gives 2,000 A
  ([Crexi](https://www.crexi.com/lease/properties/633361/utah-9000-south-logistics-center---building-1)), against the
  analysis's 1,000 A. Not verified, since the page wasn't read.
- **Hightech Park:** public listings for 7036 S High Tech Dr show 18 ft, 1983, and a 10 × 12 ft door, as in the
  analysis, but mark it "Sublease: No" (snippets). Ask whether a sublease is what's offered.

### 15. Axia Business Park, 15897 S Axia Dr, Herriman

- **The building:** 232,708 ft², Class A, finished in 2025. Colliers offers it for sale or lease.
  - 56 × 50 ft columns, with 60 ft end bays.
  - A 6 in slab with welded wire mesh: conventionally reinforced, so it may be cut for the EDM's footing.
  - ESFR sprinklers, and a spec office under construction.
- **The suite: 28,177 ft²,** the two west bays (12,871 and 15,306 ft²), 112 ft wide and the building's full 260 ft
  deep. It has 5 dock doors (9 × 10 ft), one 14 × 16 ft drive-in door, and a 130 ft truck court.
- **Axia's end bay is leased.** That 21,765 ft² unit, at the building's west end, is the end bay this PR had in mind
  for a powder room ([`needs.md` §9](needs.md#what-decides-between-them)). Another tenant is to the east, so **the
  suite left is an interior unit, with a shared wall on each side.**
  - **What that leaves:** the suite still reaches the front and rear outside walls, so an H-2 powder room can sit on
    the rear wall. That needs the landlord's consent, rated walls to both neighbours, and explosion venting through
    the wall or the roof.
  - **The numbers agree:** about 49,900 ft² was listed in May 2026, which is this suite plus the end unit. This
    folder's [site table](README.md#lease-the-short-term-path-lehi-first) had 49,942 ft² until now.
- **Power: three figures.**
  - 2,400 A at 480 V, three-phase, as "Available Power" beside the suite (Newmark's brochure);
  - 4,000 A for the building (this folder's site table, from CommercialCafe);
  - 1,600 A for the building (a 2025 LoopNet listing).

  2,400 A is three times the 800 A this folder asks for, and twice the 1,000-1,200 A the analysis calls realistic
  with two more atomizers ([`needs.md` §2](needs.md#beyond-318-two-more-atomizers)). Get the suite's figure in writing, with a
  single-line diagram and who owns the transformer (draft 11).
- **What it has that the others don't:**
  - **36 ft clear,** which takes #318's 9.15 m Shuttles under ESFR with about 0.9 m to spare;
  - **a suite that holds ten a day** (20,000-25,000 ft²);
  - **the shortest drive to BYU in the package,** 30-50 min at midday and up to 80 at 5:00 PM. The U of U is 35-55
    min. There is no transit route.
- **Weak points, and the analysis's ask for each:**
  - **The three power figures:** the suite's amps in writing.
  - **An interior unit:** the H-2 room on the rear wall, approved in the lease.
  - **No room to expand next door:** 28,177 ft² already covers ten a day. Ask for a right of first offer on the
    neighbouring bays.
  - **No yard of its own:** the argon pad and the wet dust collector go in the truck court behind the suite, in
    writing.
  - **Rent not disclosed, and listed for over a year:** ask for base rent, the NNN budget, a TI allowance and free
    rent.
  - **Bigger than the first phase:** #318's lab takes about 13,000-15,000 ft², about half. Ask for a rent step-up, or
    sublease part of it for a while.
- **Rent, estimated:** $0.95-1.15/ft²/month base plus $0.14-0.18 NNN. That is about $31,000-37,500 a month,
  $370,000-450,000 in the first year, and $2.0-2.4 million over five years at 3.5 % a year. Utilities come on top.
- **Land nearby:** 1.6 acres of Axia Industrial Land at 2182 W Axia Dr, at $4,500 an acre a month, for outdoor
  storage. It's no place for the argon tank, which has to stand beside the building.
- **Watch:** Axia is a few kilometres west of Point of the Mountain, like Bluffdale (14). Check the UGS hazard map at
  the address ([`zoning-and-safety.md`](zoning-and-safety.md), item 7).

### The neighbour: a metal LPBF manufacturer in the same building

Gage knows B&T USA, a suppressor maker in the same building. What's public, and what it could mean for us:

- **The address.** B&T USA LLC's firearms licence and a dealer listing give 15897 S Axia Dr, **Suite 400**, the same
  building ([FFL directory](https://ffl-checkout-api.texastechnologygroup.com/ffl/98735108J8250),
  [Blue Book](https://bluebookofgunvalues.com/find-local-dealers/bt-usa-llc-1)). The analysis puts B&T at the east
  end, so it isn't one of our suite's two neighbours.
- **The plant.** B&T's release of 2026-07-27 describes an 88,000 ft² Herriman facility
  ([Soldier Systems](https://soldiersystems.net/2026/07/28/bt-usa-scales-utah-manufacturing-operation-to-increase-production-enhance-customer-service-and-build-a-foundation-for-the-future/),
  [Shooting Wire](https://shootingwire.com/releases/2026/07/bt-usa-scales-utah-manufacturing-operation-to-increase-production-enhance-customer-service-and)):
  - **Then:** the upgrade began in the fourth quarter of 2025, with three people, "two industrial 3-D printers and a
    single CNC machine".
  - **Now:** it "runs nine 3-D printers and seven CNC machines", with more than 55 staff, over 20 of them machinists.
  - **In house:** design, machining, printing, Cerakote, engraving, assembly and shipping.
- **What its printers make.** B&T's Print-X suppressors, launched in 2024, are made by laser powder bed fusion. They
  are weldless, in pure titanium or Inconel 718
  ([Gun Digest](https://gundigest.com/gear-ammo/suppressors/bt-printx-rotex-srbs-suppressor-review),
  [TFB](https://www.thefirearmblog.com/blog/b-t-usa-releases-advanced-rifle-suppressor-line-44815291)).
- **Not public:**
  - whether the nine Herriman printers are metal LPBF;
  - their make and size;
  - which parts are printed in Herriman.

  Gage's "nine full-size LPBF printers" matches the release's count. The rest is his knowledge of the company. The
  revenue figure is left out.

**For our H-2 room** (*ours*, from the code; the fire marshal decides):
- **Who reviews it:** Herriman sends commercial plans to Unified Fire Authority for fire review, and UFA asks for a
  third-party technical report on fire-protection changes
  ([Herriman](https://herriman.gov/commercial-construction), [UFA](https://unifiedfireut.gov/prevention/plan-reviews/)).
- **If B&T stores enough powder to need an H room, ours wouldn't be the building's first.**
  - Titanium powder is a combustible metal under NFPA 484, now consolidated into NFPA 660
    ([README](README.md#codes-that-decide-the-building)).
  - With an H room in place, the city, UFA and the landlord have each already approved one in this building.
- **If B&T stays under the limits, we share them.**
  - **Control areas are counted per floor of a building, not per tenant.** The ground floor gets four, each with its
    own quantity limits and 1-hour fire barriers (IFC Table 5003.8.3.2, in
    [`zoning-and-safety.md`](zoning-and-safety.md#metal-powder-fire-and-dust-explosion)). Powder that B&T and any
    other tenant keep in control areas uses some of the four.
  - **Our full store is past a control area's limit anyway** (163 kg; [`needs.md` §9](needs.md#what-decides-between-them)),
    so we'd want an H room, and an H room isn't a control area. A smaller store, kept under the limits instead,
    would need one of the four that are left.
- **Either way, the fire marshal looks at the whole building's hazardous materials.** So B&T's approved occupancy
  bears on ours. Ask the landlord, or look in Herriman's permit file for Suite 400.

**The landlord and its insurer** (*ours*):
- **The landlord already leases to a metal-powder printer.** So a powder lab isn't new to it, and its lease and its
  insurance may already allow for one.
- **A second could go either way with the building's insurer.** The analysis notes that landlords and insurers resist
  H occupancies next to other tenants. To an insurer, a second powder user is either a risk it already knows or more
  of the same risk in one building. Nothing public says which. Ask what the insurer required for the first, and
  whether the policy names combustible metal powder.
- **MOCA advertises FM Global compliance;** the analysis gives Axia none.

**Sourcing** (*ours*):
- **Argon:** titanium LPBF runs under argon, so a supplier already brings argon to this building, by cylinder,
  microbulk or bulk (not public). That supplier may make our tank in the truck court easier to place and to serve.
  Look on the tour.
- **Powder and waste:** titanium and Inconel powder already arrive at this building, and its metal-powder waste
  already leaves it.
- **Services:** B&T doesn't sell machining or printing as services (none found). Help with things like cutting build
  plates or sharing a vendor would be by arrangement, and Gage knows the company.

### The rest of the shortlist, in short

- **MOCA Mountain View (16)** is the safest building for a powder lab, and the dearest per foot.
  - **For:** FM Global compliant, which helps with insurers; zoned M; a 7 in slab; 14 × 16 ft doors; a fenced
    26.8-acre site with utilities around its edge; 3,000 A, expandable to 6,000 A. Building 2 is empty and Building 1
    mostly so, so we could choose an end bay, or two bays of about 35,000 ft².
  - **Against:** 32 ft (8.75 m Shuttles under ESFR). It asks $16.20/ft²/yr NNN ($1.35 a month), well above the
    market, after 2 years 4 months on the market, so that should move.
- **Central Commerce Center Bldg 1 (17)** is Class A in the Northwest Quadrant.
  - **For:** a 21,200 ft² bay with about 850 A by area; LEED; 4 more acres of paved, lit yard on offer; 7-10 min to
    SLC airport at midday.
  - **Against:** 32 ft; zoning not stated; 50-70 min from BYU at midday, about 20 more miles than Axia.
- **West Jordan Logistics Center (18)** works, but is crowded on power.
  - **For:** Unit 5 at 22,398 ft²; M-1; 14 × 16 ft doors; a polished floor; a spec office; also for sale.
  - **Against:** about 450 A by area. Unit 5 is interior, beside a leased unit, and the end unit is 45,524 ft². 32 ft.
- **1874 S Pioneer Rd (19)** is the cheapest, and the only one with a crane and a big yard.
  - **For:** a 3-ton bridge crane; 3,000 A at 277/480 V (to be verified); a 3.6-acre yard, 2.1 acres of it leased
    long-term; 8 drive-ins; Unit C is an end unit.
  - **Against:** 14-28 ft clear, so 30 ft Shuttles fit nowhere. It is Class C, from 1968, with 1,905 ft² of office,
    and 3.5 years on the market.
- **Not recommended:**
  - **Airport Technology Park (20):** redundant power, but 16 ft and a 10 × 10 ft door rule out the Shuttles, the EOS
    and the Meltio cell.
  - **Hightech Park (21):** 18 ft; a 1983 Class B building; Regional Commercial zoning, where manufacturing needs the
    city's approval; and a sublease term we wouldn't control.
  - **201 Commerce Center Bldg 3 (22):** a rear-load distribution box, 32,500 ft² at least, with about 500 A by area.
    CBRE lists it from October 2026, 32,500-130,733 ft²
    ([CBRE](https://www.cbre.com/properties/properties-for-lease/industrial/details/US-SMPL-191614/201-commerce-center-bldg-3-4387-west-2100-south-west-valley-city-ut-84120)).
  - **9000 South (23):** 34,444-46,118 ft² at least. Bldg 2 has 36 ft, but a 46,188 ft² unit there was reported
    leased in Q4 2025, so check what's left.
  - **Central Commerce Bldg 2 (17):** 113,400 ft² at least.
- **Brokerage:** Newmark is the listing broker for West Jordan Logistics Center and 9000 South. Ask how it handles
  representing us on its own listings.

### Rent, as estimated

- **Budget about $1.10-1.33/ft² a month all-in at Axia:** about $31,000-37,500 a month.
- **The three workable fallbacks** (16-18) run $22,000-27,000 a month. That is $8,000-10,000 less, mostly because
  their suites are 5,800-9,700 ft² smaller. Per foot, MOCA costs more than Axia, and the other two about $0.07 less.
- **Market (Q3 2026, Salt Lake industrial, NNN per ft² a month):**
  - Cushman & Wakefield: $0.85 on average, but $1.14 for 10,000-50,000 ft², the scarcest size.
  - CBRE: asking rents up from $0.82 to $0.87, with vacancy at 7.3 %. Landlords prefer concessions to cutting asking
    rents.
  - **Comparables:** Holbrook Bldg 2 in Lehi (site 1) at $11.40/ft²/yr ($0.95 a month), Riverton at $12.00, MOCA
    asking $16.20, Pioneer Rd asking $10.68.
- **How to read the estimates:**
  - **NNN** is an estimate for new tilt-ups; ask every landlord for its 2026 operating budget.
  - **The five-year totals** assume 3.5 % a year; at Newmark's common 4 % they rise about 1 %.
  - **Levers:** 1-2 months free per lease year on space marketed this long, and a TI allowance toward the office and
    electrical work.
- **Rent is the smaller cost:**
  - #318's safety equipment is about $615,000 one-time ([`utilities.md` §4](utilities.md#4-rough-costs-and-lead-times-for-what-wed-build)).
  - Newmark put the electrical work at $450,000-700,000 ([`needs.md` §2](needs.md#beyond-318-two-more-atomizers)
    compares it with this folder's rows).
  - Utilities are budgeted separately: a lab on 1,000 A draws far more than a warehouse.

## The decision: 9.15 m or 8.75 m Shuttles

**Sterling's call, and nothing below makes it.** It decides whether the 32 ft buildings are equal to Axia, the
analysis's last step.
- **Both heights are on Kardex's grid,** 2,550 mm plus whole 100 mm steps.
- **The trays:** #318 places 18 in its two Shuttles: round 11's 15, and S, P and Q from round 14. Every one sits
  under 3.75 m ([`vlm.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/aff6d8f/vertical-lab/vlm.py) `COLUMNS`).
  So the height only sets how much column is left free above them.

| | 9.15 m (30 ft 0.2 in), #318 since round 14 | 8.75 m (28 ft 8.5 in) |
|---|---|---|
| **Clear height it needs** | 31.5 ft under ordinary sprinklers (18 in), 33.0 ft under ESFR (36 in) | 30.2 ft, or 31.7 ft under ESFR |
| **Buildings that take it under ESFR** | 36 ft only. Newmark's package: Axia, plus 9000 South Bldg 2 and Central Commerce Bldg 2, both far too big. This folder: also Mountain Point Bldg 3 (14) and Center Street (12), which Newmark didn't send, and Global Logistics HQ's 36 ft buildings (13) | every 32 ft building as well. In Lehi: Holbrook Bldgs 2 and 5 and Lewis Landing. Newmark's: MOCA, Central Commerce Bldg 1, West Jordan, 201 Commerce Bldg 3, 9000 South Bldg 1 |
| **In a 32 ft building** | only with ordinary sprinklers over our suite instead of ESFR, about 6 in to spare. The landlord and the fire marshal decide (drafts 2, 11) | under ESFR, with 3.5 in to spare if the deflectors are at 32 ft. If they hang lower, 8.65 m or 8.55 m still hold 23 trays a unit |
| **#318's 18 trays** | every slot; the columns run to 8.89 m | every slot unchanged; the columns run to 8.49 m |
| **Free column in #318's two Shuttles** | 21.4 m ([`tray_plan.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/aff6d8f/vertical-lab/notes/tray_plan.md#round-14-30-ft-shuttles-a-stricter-check-and-a-plan-drawn-as-it-is)) | 19.8 m (*ours*: four columns, 400 mm shorter each). That is about ten 150 mm jar racks fewer. Round 10's three-each plan needs 3.5 m, and fits either |
| **Trays by this folder's slot rule** | 24 a unit, 48 in two | 23 a unit, 46 in two |
| **The 352-tray array** | 15 units | 16 units |
| **Unit price** | not quoted; #53's quotes were for 3.95 m units | not quoted; four 100 mm steps shorter. Draft 2 asks Kardex for a 9.15 m price |
| **Unit mass** (*ours*, scaled from Kardex's 2,936 kg at 6.75 m) | about 4.0 t | about 3.8 t |
| **Above the units** | under 36 ft, about 1.8 m to the roof steel, where #318 hangs its high-bay lights (10.2 m) and hydrogen heads | under 32 ft, about 1.0 m. #318 draws a 36 ft roof (steel at 10.97 m), which would come down 1.2 m, with the lights |
| **Rent at the best building that takes it** (estimates) | Axia, 28,177 ft²: $31,000-37,500 a month | MOCA, Central Commerce Bldg 1 or West Jordan, 18,480-22,398 ft²: $22,000-27,000 a month. Holbrook Bldg 2's sublease (Lehi, 29,724 ft²) asks $0.95/ft² a month |
| **Room for ten a day** (20,000-25,000 ft²) | Axia holds it | Central Commerce Bldg 1 and West Jordan only just; MOCA in two bays; Holbrook Bldg 5 from about 31,000 ft² |
| **Drive to BYU at midday** | Axia: 30-50 min | Lehi's Holbrook: 28-45 min. Newmark's 32 ft buildings: 40-75 min |
| **What changes in #318** | nothing | `vlm.UNIT_H` 9150 → 8750, which moves `Z_TOP_IN`; `tray_plan.md`'s free-column figures; `kardex_height.md`'s recommendation; every render that shows the units. If its building drops to 32 ft, the roof steel and lights too |
| **Raising later** | | Kardex's 2014 brochure says the height "can be modified quickly and easily", before or after installation. No procedure, cost or downtime has been found (#318's [`kardex_height.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/aff6d8f/vertical-lab/notes/kardex_height.md#raising-a-unit-later)). So buying 8.75 m now and raising the units in a taller building later is possible on paper |

**In short:**
- **9.15 m:** every 36 ft building, and in Newmark's package Axia is the only one near our size. It costs the most
  rent, since that suite is larger, but it holds ten a day and is the closest to BYU in the package.
- **8.75 m:** every 32 ft building as well, Lehi's Holbrook among them. It loses about 7.5 % of the free column in
  #318's two Shuttles, and no tray, and shifts nothing at the opening.

## Where the sites are

Salt Lake City to Provo. The red box is the Lehi map below; blue numbers are the other shortlisted sites.

![Candidate sites between Salt Lake City and Provo on a Google Maps capture, with Lehi boxed](out/sites/region_map.png)

Lehi:

![The five Lehi sites and TI's fabs on a Google Maps capture](out/sites/lehi_map.png)

Coordinates are in [`out/sites/sites.tsv`](out/sites/sites.tsv). Site 12's pin is approximate. Google's geocode for
its address landed south-east of Springville, so the pin was placed from the address grid (1750 W, about 168 N),
probably within half a kilometre.

## The Lehi sites

Every picture below was captured from Google Maps in headed Chrome, and each one has its source and date printed on
it.
- **Aerial views** are Google's satellite imagery. **The imagery predates some of these buildings**: Holbrook Bldg 5
  shows as a construction pad, and Lewis Landing's lot is still empty.
- **Street-level views** are Google Street View, or a contributor's 360° photo where Google had none.
- **Interiors:**
  - **No listing gallery was used,** because Crexi and LoopNet block the runner.
  - **The interiors come from Google Maps photos posted by the businesses that rent in these buildings.** They show
    what the shell is like inside: height, joists, columns and lighting.
  - **They are other people's photos, credited on each image.** Say if you'd rather link to them than host them in
    this public repo.

### 1. Holbrook Industrial Park, Bldgs 2 and 5 (Hudson Way, west Lehi)

![Aerial view of Holbrook Industrial Park, with Bldgs 1 and 2 built and Bldg 5's pad under construction](out/sites/aerial_1.jpg)

From Redwood Rd, looking west at the park behind Boyer's sign (a contributor's 360° photo, August 2023):

![Holbrook Industrial Park from Redwood Rd, behind a retaining wall with the Boyer sign](out/sites/street_1.jpg)

Inside: Paramount Pickleball Club at 5125 W Hudson Way Ste 100, a tenant in the park's western buildings (Google
Maps, March 2025). It shows the bare tilt-up shell: open joists and deck, a racking row along one wall, and big fans.

![Inside Paramount Pickleball Club in Holbrook Industrial Park: a tall open warehouse hall with courts](out/sites/int_1.jpg)

- **Bldg 5, 4866 S Hudson Way:** 247,078 ft², divisible to about 31,000-46,000 ft². 32 ft clear, **4,000 A at
  277/480 V**, ESFR, 40 dock-high doors and 8 grade-level doors (14 × 16 ft), 56 × 43 ft columns. Completed and ready
  to occupy; rate on request.
  [Crexi](https://www.crexi.com/lease/properties/942551/utah-holbrook-industrial-park-building-5),
  [CommercialSearch](https://www.commercialsearch.com/commercial-property/us/ut/lehi/boyer-holbrook-building-5-now-completed-for-lease/).
  Colliers: Tom Freeman, Travis Healey, Jeremy Jensen, Jeremy Terry.
- **Bldg 2, 5025 W Hudson Way:** a sublease of 29,724 ft² (bays 9-11) in a 109,572 ft² building from 2021-22. 32 ft
  clear, 277/480 V three-phase, 6 dock-high and 3 grade-level doors, 56 × 44 ft columns.
  [IndustrialSpaces](https://industrialspaces.net/lehi-ut/warehouse-for-rent/5025-west-hudson-way/33149), and a
  [C&W flyer](https://assets.cushmanwakefield.com/-/pmedia/221433/0/holbrookindustrial_bldg2718.pdf) that may be
  stale. Cushman & Wakefield: Tyson Fowler.
- **Why first:**
  - Zoned PC-FLEX, which permits labs and R&D.
  - Power already in, which saves 40-80 weeks of switchgear lead time.
  - Lehi runs its own power utility.
  - A new tilt-up with room to take 20,000 ft² now and the next bay later.
- **Height:** 15 units of 9.25 m for the array, or 16 of 8.75 m under the ESFR both buildings list. #318's own 9.15 m
  Shuttles fit at 32 ft only without ESFR, so ask about the sprinklers over our suite
  ([above](#height-is-a-variable-not-a-cut-off)).
- **Watch:** Point of the Mountain, where two segments of the Wasatch fault meet, is about 6 km north. Check the UGS
  hazard maps for fault and liquefaction zones before signing (zoning-and-safety.md, item 7).

### 2. Lewis Landing Bldg A, 4170 W 2100 N

![Aerial view at 4170 W 2100 N, where the imagery still shows an empty lot](out/sites/aerial_2.jpg)

The building as it stands, from W 2100 N (Google Street View, June 2026). The aerial imagery is older than the
building.

![The new two-storey-front industrial building at 4170 W 2100 N, seen from the road](out/sites/street_2.jpg)

Inside: Conquer Padel Lehi, a tenant about 150 m east of the address pin in the same development (Google Maps,
June 2026). The courts fill a clear-span bay under open joists.

![Inside Conquer Padel Lehi: rows of blue padel courts in a tall industrial bay](out/sites/int_2.jpg)

- **The building:** 86,916 ft² of flex and warehouse, 32 ft clear, 1,613 ft² of office, 18 dock-high doors and 4
  drive-in doors. Zoned "general industrial" according to a snippet.
- **Status:** no longer advertised on LoopNet (2026-11-12), so ask whether any of it is still open.
- **Listings:** [Zwick Construction](https://www.zwickconstruction.com/lewis-landing),
  [LoopNet](https://www.loopnet.com/Listing/4170-W-2100-N-Lehi-UT/25155322) (blocks both the runner and the Pi).
- **Height:** 15 units of 9.25 m. #318's own 9.15 m Shuttles fit at 32 ft only without ESFR, which the listing
  doesn't mention: ask.

### 3. 4425 N Thanksgiving Way (a sublease, north Lehi by I-15)

![Aerial view of the Thanksgiving Way buildings beside I-15](out/sites/aerial_3.jpg)

4425 is the green-roofed building, now Younique's warehouse (Google Maps photo, December 2023; Traverse Mountain is
behind it). Google Maps shows no interior photos of it.

![The green-roofed Younique warehouse at 4425 N Thanksgiving Way, from above, with Traverse Mountain behind](out/sites/ext_3.jpg)

- **The space:** 75,300-80,098 ft², 26-33 ft clear, 2,400 A at 480 V, 3 dock-high and 2 grade-level doors, racking
  included. Seen only in snippets, because CityFeet and LoopNet block the runner.
- **Why it's interesting:** a sublease is usually faster and cheaper than a direct lease, and it is close to
  Thanksgiving Point and TI.
- **Height:** 15-21 units, depending on which part of the building.

### 4. 1657 N State St (for sale, $7.1M)

![Aerial view around 1657 N State St in central Lehi](out/sites/aerial_4.jpg)

Inside: the gym in Gyvr Hub, which is at 1657 N State St (a contributor's 360° photo, April 2024). Painted steel
beams and joists under the roof deck; the listing gives 17-18 ft clear.

![Inside the gym at Gyvr Hub, 1657 N State St: steel beams over a training floor](out/sites/int_4.jpg)

- **The building:** 40,426 ft² (about 35,426 of warehouse plus 5,000 of office) on 2.0 acres, built in 1995 with a
  new roof in 2022. Sprinklered and radiant-heated, 17-18 ft clear, about 1,800 A three-phase, 3 dock-high doors.
- **Status:** leased to a tenant, so sold as an investment or to an owner-user.
  [Crexi](https://www.crexi.com/properties/2687872/utah-1657-north-state-street), McKay Winkel.
- **Why look:** owning lets us cut a pit or add a high bay later, which a landlord might refuse.
- **Height:** about 32 units of 5.0 m, unless we dig a pit.

### 5. Millplace Park, 305 S 850 E (east Lehi, by the I-15 Lehi Main St exit)

![Aerial view of Millplace Park's warehouse buildings by I-15](out/sites/aerial_5.jpg)

From the street: 299 Millpond Dr, which is 850 E (Google Street View, November 2023). Grade-level doors and box
trucks; this end of the park is small-bay light industrial.

![Millplace Park from Millpond Dr: a light-industrial building with grade-level doors and box trucks](out/sites/street_5.jpg)

Inside a building on the same street: Momentum Indoor Climbing at 401 S 850 E, a block south of the listing's
address. Whether it is part of Millplace Park wasn't checked. The photo was taken in February 2015, while the gym was
being fitted out, and shows long-span steel trusses over a bare slab.

![Inside Momentum Indoor Climbing at 401 S 850 E during fit-out: long steel trusses over a bare slab](out/sites/int_5.jpg)

- **The space:** 10,753 ft² available in a 98,000 ft² park, 24 ft clear, three-phase power, two 14 × 14 ft
  grade-level doors, HVAC in the warehouse. $1.05/ft²/month, with the first two months free. Other units at
  520 S 850 E ask about $1.35-1.59/ft²/month.
- **Listing:** [Crexi](https://www.crexi.com/lease/properties/836927/utah-millplace-park). Colliers: Jarrod Hunt,
  Lana Howell.
- **Why look:** too small for the whole lab, but cheap and available now. It could take a pilot cell while a bigger
  building is fitted out.
- **Height:** 21 units of 6.85 m. #318's two Shuttles would be 6.85 m here too, holding 34 trays instead of 48.

### 6. Texas Instruments LFAB1 and LFAB2 (not for lease)

300 mm wafer fabs on 283 acres at 4000 N Flash Dr. They're on the map because they show that bulk gases and hazardous
chemicals already run in Lehi, and the city has permitted them. Gage has asked BYU's recruiting office about a tour
([#319](https://github.com/vertical-cloud-lab/byu-vcl/issues/319)).

## Outside Lehi, in short

Details for each are in the [site table](README.md#2-candidate-sites).

- **36 ft clear with 2,000-4,000 A already in** (13 units of 10.45 m; #318's own 9.15 m Shuttles fit as drawn):
  - Center Street Industrial, Springville (12);
  - Mountain Point Bldg 3, Bluffdale (14);
  - Axia Business Park, Herriman (15): Newmark's first choice. Its end bay is now leased, so the suite left is an
    interior unit of 28,177 ft² ([above](#15-axia-business-park-15897-s-axia-dr-herriman)).
- **Global Logistics HQ, Spanish Fork (13):** 32-36 ft clear, 4,000 A.
- **For sale in American Fork (7):** a 47,733 ft² flex and lab building, $8.78M. American Fork Industrial Bldg 1 is
  about 150 m along the same street.
- **BlendTec, Orem (10):** 23 ft clear, but it already has clean rooms, compressed air and a generator.

## How these were made, and what's missing

- **The maps:**
  - Google Maps in headed Chrome on a virtual display on the runner, driven with `xdotool`: mouse drags, scroll
    zoom, right-clicks and keyboard input. Google Maps worked from the runner directly, so the Pi wasn't used.
  - Each map was calibrated by right-clicking known pixels and reading back Google's coordinates. A check point
    landed within 0.1 px.
  - The markers come from Web Mercator maths in `awk`, drawn with ImageMagick.
  - The Lehi pins and Catalyst, Global Logistics and Axia are Google's geocodes. The other regional pins are
    OpenStreetMap Nominatim's.
- **The aerial views** are Google Maps satellite captures at zoom 17, taken the same way. As noted above, the imagery
  is older than some of the buildings.
- **Street View** was opened at a viewpoint in front of each building. Where Google had no car imagery, it returned
  the nearest contributor 360° photo, which is how the Holbrook and Gyvr Hub views were found.
- **The interiors** were found through tenants that Google Maps shows in each building: the place page was opened,
  then a photo without identifiable people was picked from its gallery.
- **Attribution:** "Map data ©2026 Google" is printed on both maps, and each photo carries its source, contributor
  and date.
- **Not done:**
  - An interior for site 3, since Google Maps has none.
  - Any listing's own gallery. Crexi opens only through the Pi's tunnel, and LoopNet not at all.
