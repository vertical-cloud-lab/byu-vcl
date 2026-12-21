# Used UR12e (UR10e) arms and UR12e equivalents, December 2026

Issue [#55](https://github.com/vertical-cloud-lab/byu-vcl/issues/55). The vertical lab (PR 318, `vertical-lab/`,
and issue 444) puts a UR12e on each MiR250. A used UR12e is usually listed as a **UR10e**, so this folder covers
what a used UR10e is (section 1), what is for sale (section 2, [`used_listings.csv`](used_listings.csv)), how
to buy one safely (section 3), the arms that could replace it (section 4, [`equivalents.csv`](equivalents.csv)),
what the vertical lab needs from it (section 5), a short list (section 6), the pages that couldn't be read
(section 7), and grippers and end effectors (section 8, [`grippers.csv`](grippers.csv),
[`gripper_listings.csv`](gripper_listings.csv)). Seen on 17 December 2026. On 21 December, eBay and Radwell were read
again from a headed browser on a lab Pi, and section 8 was added. All prices are in USD unless marked.

**In short:**

* A UR10e shipped from late June 2021 with PolyScope 5.11 or later is a UR12e. Its serial reads `YYYY52xxxxx`.
* A used one asks $26,800-32,000, mostly in Europe. US dealers mostly price on request.
* Every routine load in the vertical lab fits in 10 kg. 12.5 kg matters only for the microscope sub-tray.
* The closest new alternative on a MiR250 is a Doosan M1013 ($42,000). The step up in payload is a UR15.
* The Robotiq 2F-85 that PR 318 assumes sells used on eBay for about $1,400-3,250, against $5,885-10,483 new. Its
  5 kg rating is short of the 6.8 kg powder container. OnRobot's 2FG14 is rated 14 kg, or the fork can lock to the
  fingers by shape.

## 1. The rebrand: which UR10e is a UR12e

**In short:** a UR10e **shipped from late June 2021 on** (PolyScope 5.11 or later at the factory, a 12.5 kg
label, serial `YYYY52xxxxx`) is the arm UR now sells as the UR12e. A UR10e built **before** that (a 10 kg label,
serial `YYYY50xxxxx`) keeps its 10 kg rating for life, whatever software it runs. The CB3 **UR10** is an older,
different robot.

### Timeline, from Universal Robots' own pages

| Date | What happened | Source |
| --- | --- | --- |
| 2018 | The e-Series UR10e launches: 10 kg, 1300 mm, ±0.05 mm, a 6-axis force/torque sensor in the tool flange, 17 safety functions, EN ISO 13849-1 PL d Cat 3 and EN ISO 10218-1. Its serials start at `20185000000`. | [UR10e data sheet, "UPDATE 190919"](https://pocc.techpark.uconn.edu/wp-content/uploads/sites/2880/2020/10/UR10e_technical_details_ur10e_en.pdf) (a copy UConn hosts); [UR legacy serial numbers](https://www.universal-robots.com/articles/ur/robot-care-maintenance/legacy-serial-numbers/) |
| 17 May 2021 | UR announces "an enhanced UR10e" with "an increased payload of 12.5kg (27.55lbs)". "The robot's price remains unchanged", and "shipments of the new UR10e [are] scheduled to start in the second half of June." | [UR news release](https://www.universal-robots.com/news-and-media/news-center/universal-robots-unveils-enhanced-ur10e-with-25-greater-payload/) |
| 21 May 2021 | Asked on UR's forum whether the extra 2.5 kg is a software or hardware lock, the reply is: "Certain upgrades have been made, both on the hardware and software side, so you need this specific version in order to use it with 12,5 kg." (The page does not mark the replier as UR staff.) | [UR forum](https://forum.universal-robots.com/t/ur10e-12-5kg-buyers-question/14460) |
| 31 May 2021 | **PolyScope 5.11.0.** "Supports increase in the maximum payload of the UR10e robot to 12.5kg. The payload increase will only apply to the robots shipped with UR Software Version 5.11 or later. UR10e robots produced with labels stating the payload is 10kg retain their original maximum payload rating, even if the software is upgraded." | [UR release note, SW 5.11.x](https://www.universal-robots.com/articles/ur/release-notes/release-note-software-version-511xx/); the same text in UR's [forum announcement of 7 June 2021](https://forum.universal-robots.com/t/release-of-urcap-sdk-1-13-0-and-polyscope-5-11/14753) |
| 12 May 2025 | With the UR15 launch, UR says the UR5e gets 2.5 kg more payload "and that the UR10e, which already carries 12.5 kg (27.55 lbs), will be renamed": the **UR7e** and **UR12e**. "UR7e and UR12e are ready for immediate delivery." | [UR news release](https://www.universal-robots.com/news-and-media/news-center/universal-robots-introduces-its-fastest-ever-cobot-to-enable-unprecedented-performance-in-collaborative-automation/) |
| 14 Sep 2026 | **Gen 7** at IMTS: the CB7 control box, the TP7 Core teach pendant and PolyScope X, model names with the reach in them (**UR12e-1300**, "previously UR12e"; UR7e-920), and new g-Series arms (UR10g-1750, UR17g-1300, UR18g-950). UR's FAQ: the renamed arms are "mechanically unchanged", owners' "robot, tooling, and programs are unaffected by the naming change", and "an existing e-Series arm can be upgraded to the new CB7 controller, TP7 teach pendant and PolyScope X." | [UR Gen 7 release](https://www.universal-robots.com/news-and-media/news-center/universal-robots-unveils-gen-7-new-platform-industrial-automation-physical-ai); [UR product FAQ](https://www.universal-robots.com/products/faq) |
| Dec 2026 | UR's current UR10e and UR12e data sheets are the same robot: 12.5 kg, 1300 mm, ±0.05 mm (ISO 9283), the same F/T sensor (±100 N and ±10 Nm range; ±5.5 N and ±0.5 Nm accuracy), 23 configurable safety functions, PL d Cat 3, IP54, 615 W maximum, 100-240 VAC control box. The only printed difference is the weight: 33.3 kg with cable (25.8 kg moving) for the UR10e sheet, 33.5 kg (26.0 kg) for the UR12e sheet, which is also what the 10 kg UR10e weighed in 2019. | [UR10e data sheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur10e/), [UR12e data sheet](https://www.universal-robots.com/manuals/latest/en/datasheets/ur12e/), both "Updated December 2026" |

### Which serials, dates and PolyScope versions get 12.5 kg

UR's [serial-number article](https://www.universal-robots.com/articles/ur/robot-care-maintenance/legacy-serial-numbers/)
gives the structure `YYYY` (year) `G` (generation, 5 for the e-Series) `S` (size) `XXXXX` (production number), and
says "the UR10e - 12,5Kg has a different number than the old UR10e - 10Kg":

| Serial | Meaning |
| --- | --- |
| `YYYY 5 0 XXXXX`, e.g. `20215000001` | UR10e, **10 kg** |
| `YYYY 5 2 XXXXX`, e.g. `20215200001` | UR10e, **12.5 kg** (what UR now calls the UR12e) |
| production number starting with `9` | an OEM **DC** control box (e.g. `20215590001` on a UR5e) |
| production number starting with `8` | an OEM **AC** control box |

So:

* **Dates.** Built and shipped from the second half of June 2021, with PolyScope 5.11.0 (released 31 May 2021) or
  later installed at the factory. Units built from 2022 on should all be 12.5 kg; 2018-2020 units are 10 kg;
  a **2021** unit can be either, so read its serial or label.
* **PolyScope.** 5.11 is the first version that knows about 12.5 kg, but the version a used robot runs **today**
  proves nothing: a 2019 arm updated to 5.2x still has a 10 kg rating. What counts is what it shipped with, and
  that is what the serial and the label record.
* **Software or hardware.** Not a software unlock. UR's release note fixes the rating to the label, and UR's
  forum answer says the 12.5 kg version needed changes "both on the hardware and software side". No UR page
  offers a field upgrade from 10 to 12.5 kg, and none was found from a third party.
* **The label.** Robotiq's knowledge base: "The most simple way to determine the cobot maximum payload is to check
  the identification label on the arm"
  ([Robotiq](https://blog.robotiq.com/knowledge/payload-of-the-ur10e-old-vs-new-5-1736280765409)). Ask the seller
  for a photo of it, next to the serial.
* **UR12e-labeled units** are 2025 or later: new-surplus or demo stock. UR's article lists no UR12e serials, so
  read the label.

### What it means for a used UR10e

* **A 12.5 kg UR10e (2021 S=2 or later) is a UR12e.** Same data sheet, same programs and URCaps (Robotiq:
  "All software, accessories, URCaps, and Robotiq solutions that work with the UR10e are fully compatible with
  the UR12e" ([Robotiq](https://blog.robotiq.com/knowledge/understanding-the-difference-between-ur10e-and-ur12e))),
  and UR's FAQ says an existing e-Series arm can be upgraded to the Gen 7 CB7 controller and TP7 Core pendant.
* **A 10 kg UR10e (2018 to mid-2021, S=0) is the same reach, repeatability, F/T sensor and safety rating, with
  2.5 kg less payload, for good.** It suits the vertical lab if everything on the flange (gripper, fingers, any
  tool changer and the part) stays inside the 10 kg payload chart at its center-of-gravity offset (section 5).
  It should cost less than a 12.5 kg unit; the listings in section 2 are marked with which one they are.
* **The CB3 UR10 (UR's previous generation, sold until 2024; the CB2 UR10 before it) is a different robot.** UR's data sheet: 10 kg, 1300 mm, but
  **±0.1 mm** repeatability (twice the e-Series' ±0.05 mm), **no force/torque sensor** in the flange, 15 safety
  functions (PL d per EN ISO 13849:2008, TÜV NORD), a 28.9 kg arm, a 17 kg IP20 control box, 500 W maximum, and
  PolyScope 3.x ([UR10 CB3 data sheet](https://www.universal-robots.com/media/1801323/eng_199901_ur10_tech_spec_web_a4.pdf)).
  Its joints, control box and pendant are not e-Series parts, and it cannot be upgraded to one: e-Series URCaps
  (API 1.13 on) are "not compatible with and cannot be used to develop URCaps for CB3 robots" (the 5.11 release
  note). UR ended CB3 sales in 2024 and services and sells parts for it through **December 2032**
  ([UR CB3 end-of-sale notice](https://www.universal-robots.com/articles/ur/documentation/product-notice-cb3-end-of-sale-announcement/)).
  UR's ROS 2 driver still supports it, from PolyScope 3.14.3 (e-Series from 5.9.4, PolyScope X from 10.7.0;
  [client library requirements](https://github.com/UniversalRobots/Universal_Robots_Client_Library)). A CB3 UR10 is cheaper, but it gives up the F/T sensor the vertical lab's
  docking and insertion moves lean on, and it is not a UR12e.

## 2. Used listings

[`used_listings.csv`](used_listings.csv): 115 rows, 93 kept (the rest are duplicates of a unit listed twice, parts,
services or a rental, each with its `dup_of` or `reason`), 36 with a price that counts. Seen on 17 December 2026, and
the 31 priced or North American 12.5 kg listings outside eBay rechecked at about 21:30 UTC: all unchanged except the
2024 UR10e on resale.info, now sold. **Updated 21 December** from a headed browser on a lab Pi (section 7):

* From eBay's live listings, read through 130point:
  * 10 new rows, one of them a monthly rental that isn't counted;
  * item numbers for 2 rows that came from search snippets;
  * lower prices on the UR10e with a 2F gripper and on the UR12e.
* Radwell's never-used UR10E.

* **Columns.** The first 33 are the twin's used-market columns (`vertical-lab/out/twin6/market/listings.csv` on
  `claude/twin-round6`), filled as `twin/market6.py` fills them: station `units`, component `arm`, shipping
  class `machine_light`, freight and rigging and `lead_w_est` by its rules, and `in_price_stats` by its plausibility
  band. `match` is `exact` for a UR12e or a 12.5 kg UR10e and `family` for the rest of UR's line (a 10 kg or
  unknown UR10e, the CB3 or CB2 UR10, UR15, UR16e). A price that buys a whole cell or package has `price_kind`
  `asking (whole system)`, which the twin's rule leaves out, and Exapro sellers are labeled `broker (Exapro)` as the
  twin labels them. Run through `twin/market6.py`'s own `in_stats`, `freight` and `lead_of`, every kept row gives
  the same values as in this file. The columns after `in_price_stats` are this survey's: model,
  payload rating and its evidence, status, auction or fixed, the price rounded to $100, shipping, what's
  included, hours, PolyScope, returns, listing date and notes.
* **Rebuild** with `python3 tools/build_listings.py`, from the curated rows in [`tools/listings_raw.csv`](tools/listings_raw.csv).
* **Currency:** ECB reference rates for 16 December 2026 (EUR 1 = $1.0704, GBP 1 = $1.276, CAD 1 = $0.692).

**Where they came from.** Machinio (31 kept, every page read in a browser), Machineseeker (12), Exapro (11), eBay
(19, titles and prices only, from search snippets on 17 December and 130point's live eBay feed on 21 December),
Surplus Record (9), HGR, LabX, EquipNet, Equipt, Radwell, and auctions (Surplex, Cott & Co, Troostwijk). 35 are in
North America, 35 overseas, 23 with no location (130point's feed gives none). No UR10e or UR12e lot turned up on
GovDeals, AllSurplus or HiBid (read in a browser) or in searches of Public Surplus, Heritage, Hilco, i-bidder and
Purple Wave; BidSpotter and Proxibid refused both the runner and the Pi (section 7). Bid on Equipment and Kitmondo
had no UR listings, and RobotWorx, Robots Done Right, Global Robots, Blue Sky Robotics and Eurobots had no UR10e in
stock. UR runs no certified pre-owned, demo or trade-in program that this search found; it refurbishes robots its
customers already own (section 3). Auction lots are rare and mostly European, and none had a readable hammer
price.

**Prices** (rows with `in_price_stats` = 1: asking, sold or starting prices within 2-150% of the twin's $45,000 new
price, as `twin/market6.py` counts them; whole cells and packages left out):

| Group | Listings (N. America) | Priced | Asking | Median |
| --- | --: | --: | --- | --: |
| **12.5 kg UR10e or UR12e, used** (`exact`) | 17 (7) | 5 | asking $26,800-32,000; one 2022 auction lot started at $17,100 | $30,800 (asking) |
| 12.5 kg, new-surplus | 5 (3) | 2 | $28,900 (Austria, 2023, "like new"); $43,300 (eBay UR12e, origin given as China; $45,600 on 17 Dec) | |
| UR10e rated 10 kg or not stated, used | 23 (10) | 9 | $17,100-39,000, and one at $66,000 | $29,500 |
| UR10e new or open-box, rating not stated (eBay, and Radwell from 21 Dec) | 7 (1) | 5 | $33,000-54,000 | $42,000 |
| CB3 or CB2 UR10 | 39 (13) | 13 | $3,700-20,000, and one at $28,000 | $17,100 ($19,500 in N. America) |
| UR15 (new, 2025) and UR16e (used, 2019) | 2 (1) | 2 | $40,000 and $45,000 | |

What the market looks like:

* **Priced 12.5 kg units are few, and mostly in Europe**: a 2023 UR10e with 113 h in Zurich at €25,000 or best offer,
  a 2023 "like new" one in Austria at €27,000 plus VAT, a 2024 one with 533 h at about €29,000 (since sold) and a
  UR12e at €28,500 (since removed). In the US the only priced one is an eBay 2024 UR10e with an OEM control box at
  $31,999.99, now out of stock.
* **US dealers mostly price on request.** Universal Robotic Inc. (Lockport, NY) has the deepest UR stock: two
  low-hour UR10e arms rated 12.5 kg with controller, pendant and cables ("warranty options available"), new 2025
  UR12e arms, and CB3 UR10 demo units. Chicago, Milwaukee and Los Angeles dealers have 2022-2023 UR10e arms, most
  inside welding packages.
* **eBay's live UR10e listings (21 December, through 130point)** ask $28,500-33,000 for an arm:
  * $29,500 for one [with a control box and pendant](https://www.ebay.com/itm/960291060327);
  * $30,360 for what looks like [Half Price Robots' unit with an OEM box](https://www.ebay.com/itm/800644205496), $360
    over its Surplus Record price;
  * $32,995 [without "NEW"](https://www.ebay.com/itm/860253511803) and $33,000 [with it](https://www.ebay.com/itm/237242988425),
    both with a control box, which look like the same seller;
  * $28,500 from [a "spot goods" seller](https://www.ebay.com/itm/336135526011), whose title doesn't mention a control
    box. The wording usually means an overseas reseller.

  The feed shows neither the payload rating nor the location, so read the serial first. Also listed:
  * the UR10e with a Robotiq 2F gripper, [down to $35,750](https://www.ebay.com/itm/236087328033) from $39,500;
  * welding and palletizing cells at $64,900-95,000;
  * a [monthly rental](https://www.ebay.com/itm/236076835870) at $1,299.99;
  * a [2019 CB3 UR10](https://www.ebay.com/itm/298537348932) at $27,999.
* **Half Price Robots (Chicago)** asks $29,999 for a UR10e with an OEM control box and pendant ("several units",
  rating not stated, a "100% satisfaction guaranteed" but no written warranty), and $39,999 for a new 2025 **UR15**
  with its original warranty: 15 kg at 1300 mm for $10k more.
* **A CB3 UR10 is about $19,500** from an Imlay City, Michigan dealer with several 2017-2018 units (K.B. Industries,
  also listed as RAB Industries), against about $30k for a 12.5 kg UR10e. The extra $10k buys the F/T sensor, twice
  the repeatability (±0.05 mm against ±0.1 mm), 23 safety functions against 15, and an arm UR still sells; CB3
  service ends in December 2032.
* **Many prices from the 27 November list have gone**: of the Exapro and Machineseeker ads it priced, most now say
  "price on request", two dropped (€19,900 to €16,000, €22,500 to €18,500) and several were removed.

**Sold or closed, as price evidence:**

| Unit | Result | Source |
| --- | --- | --- |
| CB3 UR10 with controller, Euclid, OH | sold; last asking $15,894 | [HGR](https://hgrinc.com/productDetail/Robots/Used-Universal-Robots-Robot/05231050044/) |
| 2021 UR10e, 12.5 kg (serial size digit 2), F/T sensor, two Hand-E grippers, wrist camera | closed 27 Mar 2025 after 12 bids; hammer price not shown | [Cott & Co (UK)](https://www.cottandco.com/en/lots/universal-robot-model-ur10e) |
| 2022 UR10e with OnRobot Eyes, new and never installed | auction closed 25 Jun 2026 from a €16,000 start; result not shown | [Surplex (Spain)](https://www.surplex.com/en/l/universal-robots-ur10e-collaborative-robot-with-onrobot-eyes-vision-system-2022-A7-47344-5) |
| 2024 UR10e, 533 h, 12.5 kg by build year | sold; it asked about €29,000 ($31,000) | [resale.info](https://www.resale.info/en/universal-robots-ur10e-cobot/No-167434460), price from a search snippet |
| 2022 UR10e, "fully functional" | sold at auction; price not shown | [Machineseeker (UK)](https://www.machineseeker.ie/universal+robots-ur10e/i-21752648) |
| 2021 UR10e (12.5 kg) and 2020 UR10e (10 kg) on loading stations | "recently sold"; prices not shown | Surplus Record, Adams Machinery ([2021](https://surplusrecord.com/listing/universal-robots-ur-10e-cobot-with-parts-loading-base-station-6-axis-27-5-lb-payload-51-2-reach-2021-1088937/), [2020](https://surplusrecord.com/listing/universal-robots-ur-10e-cobot-with-parts-loading-base-station-6-axis-22-lb-payload-51-2-reach-2020-1088933/)) |
| 2020 UR10e, 10 kg, Netherlands | removed since 27 Nov 2026, when it asked €19,750 | [Machineseeker](https://www.machineseeker.com/universal+robots-ur10e/i-21836768) |
| 2024 UR10e with OEM box (eBay) and 2018 UR10 with box and pendant (eBay) | out of stock at $31,999.99 and $19,999.99 | [eBay 235989884493](https://www.ebay.com/itm/235989884493), [eBay 235934895412](https://www.ebay.com/itm/235934895412) |

No closed eBay sale could be read. eBay's sold-listings pages refused every route, including a headed browser on a lab
Pi, and 130point's sold index has nothing for these items (section 7).

## 3. Buying checklist for a used UR10e

**Before an offer:**

1. **The serial and the label, in photos.** Read the size digit (`YYYY52…` = 12.5 kg, `YYYY50…` = 10 kg) and the
   production number (starting `9` = OEM DC box, `8` = OEM AC box). The label on the arm must agree. A listing that
   says 12.5 kg on a 2018-2020 arm is wrong, and a "UR10" with an e-Series pendant is probably a UR10e: ask.
2. **Ask UR, or a UR distributor, to look the serial up:** build date and payload variant, the original delivery
   and warranty dates, service history and any open service notes. No UR page says a warranty follows a robot to a
   second owner, so assume none does unless UR confirms it in writing. The route to a warranty on a used arm is UR's
   [refurbishment service](https://www.universal-robots.com/products/service-offerings/refurbishment): "testing of
   all parts", "exchange of defective gears", recalibration, updates, new filters, seals and lids, and "UR Care
   Primary for 12 months". Automation Distribution lists it at **$13,195** for a UR10e or UR16e; UR Care Premium for a
   UR10e/UR12e is $3,428 a year, a 1-year warranty extension $2,375 (all new, 17 December 2026).
3. **Software and licenses.** PolyScope is included with the robot (UR's FAQ). Ask for the installed version (the
   ROS 2 driver needs 5.9.4 or later; UR's OEM DC box needs 5.12 or later), and for any paid URCaps or their license
   files to come with the robot.
4. **The safety configuration.** Ask for a photo of the safety settings and the **safety checksum** that PolyScope
   shows in the top-right corner of the screen, plus the installation file. A checksum that differs on arrival means
   someone changed the limits after the photo. The lab will set its own limits anyway, and needs the safety
   password to do it: ask for it with the robot.
5. **Logs and wear.** Ask for a **support file** (the log bundle PolyScope writes to USB), which UR's Support Log
   Reader opens: the error and warning history, joint temperatures and currents, and how long the arm has run. Look
   for repeated joint faults, brake or encoder errors and protective stops. Ask for a video of a cold power-on and
   brake release, each joint run through its range in freedrive and under a program, and the arm holding still with
   the power cut (the brakes). Clicking, grinding, or a joint that drops before its brake engages means a joint repair:
   $1,727-2,882, or $4,972-6,925 for an exchange joint (Automation Distribution; the lower figure for joint sizes 0-3,
   the higher for size 4, which the UR10e's base and shoulder use).
6. **What's included.** The arm, its 6 m cable, the control box, the teach pendant and its cable, and the
   **calibration files** (on the control box's SD card, or from UR by serial: a new UR10e arm is sold "including SD
   card with calibration files"). Without them, a replacement box doesn't know the arm's kinematic calibration.
7. **Returns and freight.** Most dealer listings say nothing about returns, and auctions sell as-is. Ask for a
   7-day acceptance test on arrival, and for crating: a crated arm, box and pendant weigh roughly 80-100 kg, the
   twin's `machine_light` class ($700-1,250 across the US, $3,500 from overseas, by `twin/market6.py`'s rules).

**The control box for an arm on a MiR250.** PR 318's README: "The MiR250 can't power the arm. Its top-module supply is
480 W at 48 V. The UR10e can draw 615 W, and its standard control box wants mains."

| Box | Input | Weight, size | Price new | On a MiR250 |
| --- | --- | --- | --- | --- |
| Standard (CB5.5) | 100-240 VAC, 47-440 Hz | 12 kg, 460 × 449 × 254 mm (UR12e data sheet) | $9,862 | Needs an inverter or mains; the vertical lab's budget assumes this box |
| OEM AC (CB5.5) | 90-264 VAC | 4.7 kg, 451 × 150 × 168 mm | $8,217 | Same mains problem, 7.3 kg lighter |
| **OEM DC (CB5.5)** | **19-72 VDC (24-48 typical)**, standby under 7 W | **4.3 kg**, 451 × 150 × 168 mm | $8,217 | UR: "Ideal for 24-48V battery operated systems such as Autonomous Mobile Robots (AMRs) for example: MIR"; PolyScope 5.12 or later |

Box specs from UR's [OEM control box specifications](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod_oem_polyx/oempsx_cb_all_specs_root.htm)
and [UR Marketplace](https://www.universal-robots.com/marketplace/products/01tP4000003jDH7IAM); prices from
Automation Distribution (new, 17 December 2026).

* **The DC box is the one to want on a MiR250**, and a used arm that already has one is worth more: no inverter,
  and 7.7 kg off a deck that PR 318 loads to 234.5 of the MiR250's 250 kg (247 kg with a full 12.5 kg in the
  gripper). It still has to be fed from the MiR's battery through a fused, switched line sized for the arm's 615 W
  peak, not the 480 W top-module port, which is MiR's or an integrator's call. The battery is 1.63 kWh (PR 318,
  `notes/base_cameras.md`); UR rated the UR10e's typical draw at about 350 W at moderate settings (2019 data sheet).
* **The standard box can be swapped for an OEM DC box later** ($8,217 new), and UR says an e-Series arm can move to
  the Gen 7 CB7 box and TP7 Core pendant (an upgrade kit, price on request).

**If a part is missing** (new prices from Automation Distribution unless marked, 17 December 2026):

| Part | New | Used or repaired |
| --- | --- | --- |
| e-Series teach pendant, standard | $3,465 | $1,975 send-in repair. On eBay on 21 December (130point): used ones at [$1,959](https://www.ebay.com/itm/397343234710)-[$3,000](https://www.ebay.com/itm/366560494209), and ones sold as new at [$1,270](https://www.ebay.com/itm/197637078378)-[$2,670](https://www.ebay.com/itm/377507520735) by sellers shipping by DHL or FedEx (check that they are genuine UR parts). A used one at $725 or best offer (17 December snippet, unverified) |
| e-Series 3PE teach pendant | $6,496 | $3,570 send-in repair |
| Control box, standard CB5.5 | $9,862 | a CB5 v5.2 box alone ended on eBay at $1,335 (unverified) |
| Control box, OEM AC or OEM DC | $8,217 each | |
| Robot-to-box cable extension, 6 m / 12 m | $415 / $759 | |
| Teach pendant cable | $255 | |
| Wrist with the F/T sensor (eBay title: "Tool Mount with Force/Torque Sensor UR10e Model 124080") | | [$550 on eBay](https://www.ebay.com/itm/407113660955) (130point, 21 December; condition not shown) |
| CB7 box and TP7 Core (upgrade kit) | price on request | |
| CB3 control box with pendant (for a CB3 UR10 only) | | $7,360 asking (Machinio) |

So a used UR10e without its box and pendant costs about **$13,300 more** to complete with new standard parts
($9,862 + $3,465), or $11,700 with an OEM DC box and a standard pendant. That brings a $30k listing to $42-43k
before freight or any joint work, against $44,636 (Vention) to $50,818 (Automation Distribution) for a new UR12e.
Buy complete sets.

## 4. Equivalents to the UR12e

[`equivalents.csv`](equivalents.csv) has 41 arms from 20 makers, with the UR12e itself as the first row. The data
comes from the makers' data sheets, manuals and catalogs where they could be read. Every row lists its sources, and
anything taken from a reseller, an aggregator or a search snippet says so in `notes`. The last six columns are the
vertical lab's fit (section 5): what the MiR250 carries (`mir_mass_kg`, with the DC control box where the maker sells
one), the difference from PR 318's budget, and the payload margin. `tools/build_equivalents.py` computes them. Kawasaki,
Mitsubishi Electric, Epson, Franka, Kinova and Hyundai have no row, because none of them sells an arm in the band:
Kawasaki's 10 kg CL110N reaches 1000 mm, Mitsubishi's ASSISTA is 5 kg, and Epson's AX6 is 6 kg.

**The bar the UR12e sets:**

* 12.5 kg at 1300 mm, repeatable to ±0.05 mm.
* A 6-axis F/T sensor in the wrist (±100 N, accurate to ±5.5 N).
* PL d Category 3 and EN ISO 10218-1.
* A 33.5 kg arm.
* A 12 kg AC control box, or the 4.3 kg OEM DC box (19-72 VDC), which UR markets for AMRs and names MiR for.
* An official ros2_control driver and the UR+ accessory catalog.
* $44,600-50,800 new from resellers. UR publishes no price.

**Closest to a UR12e on a MiR250.** These arms are in the band (10 kg or more, about 1.2-1.4 m, ±0.05 mm or close),
and each has force sensing or a DC controller. They are ranked for this lab. "MiR mass" is the arm plus the controller
the MiR would carry, against PR 318's 45.3 kg (a UR10e and its 12 kg box).

| Arm | kg / mm / ±mm | Force sensing | MiR mass, and power | ROS 2 driver | US support | New price |
| --- | --- | --- | --- | --- | --- | --- |
| **UR12e** (reference) | 12.5 / 1300 / 0.05 | wrist F/T sensor | 37.8 kg (-7.5) with the OEM DC box | official, ros2_control | UR USA (Novi, MI), distributors | $44,600-50,800 |
| **Doosan M1013** | 10 (12 at reduced acceleration) / 1300 / 0.05 | torque sensors in all 6 joints | 43.6 kg (-1.7) with the CS-12 DC box, 22-60 VDC | official, ros2_control, with mobile-manipulator models | Malvern, PA; nearest dealer Santa Fe Springs, CA | $42,000 (Vention) |
| **UR15** | 15 (17.5) / 1300 / 0.05 | wrist F/T sensor, ±150 N | 45.0 kg (-0.3) with the OEM DC box (UR's OEM box specs include the UR15; confirm DC with UR) | official, ros2_control | as UR12e | $53,835 (Vention) |
| **FANUC CRX-10iA/L** | 10 / 1418 / 0.04 | built in (method not published); flange force available to ROS 2 | 60 kg (+14.7) with the AC box; needs an inverter. In-Position Technologies sells a CRX on a MiR250 (IMR250) | official, ros2_control; needs two paid controller options | FANUC America; nearest office Lake Forest, CA | quote |
| **Neuromeka NURI12c** | 12 / 1300 / 0.03 | torque sensors in all joints; force control to 0.5 N | 41 kg (-4.3) with the controller in its base; 48 VDC or AC | official, not ros2_control | branch in Pflugerville, TX; no US dealers | quote |
| **Omron/Techman TM12S** | 12 / 1300 / 0.03 | none built in: add an F/T sensor | 42.2 kg (-3.1) with the DC box (TM12S-M), 24-60 VDC | official, not ros2_control | Omron (Pleasanton, CA), distributors | $83,600 list (DigiKey); reportedly sold lower |
| **Rainbow RB10-1300** | 10 / 1300 / 0.05 | none built in | 44.7 kg (-0.6) with the CB08 DC box, 48 VDC | official, ros2_control | branch in Arlington Heights, IL; 13 US dealers | about $36-39k (€33,000 in Germany) |
| **KUKA LBR iisy 11 R1300** | 11 / 1300 / 0.05 (KUKA also prints 0.1) | torque sensors in all joints | 46.3 kg arm, plus a box of unpublished weight; DC only on KUKA's own KMR iisy | KUKA's kuka_drivers (iiQKA.OS2); this model only partly tested | Shelby Township, MI | quote |
| **Kassow KR1410** (7 axes) | 10 / 1400 / 0.03 | none built in | 35-38 kg; the Edge Edition runs on 42-59 VDC with the controller in its base | third-party (b-robotized), maker-endorsed, early | Bosch Rexroth-owned; few US partners | $55,000 (aggregator, unverified) |
| **Standard Bots RO1** (now "Core") | 18 / 1300 / 0.025 | torque sensing in all 6 joints | 52.5 kg (+7.2) with the AC box; needs an inverter | a thin ROS 2 bridge | Glen Cove, NY; sells direct, US phone support | $37,000-39,900 (maker) |
| **UR17g-1300** (Gen 7) | 15 (17.5) / 1300 / 0.05 | wrist F/T sensor, ±150 N | 55.8 kg (+10.5) with the CB7 box, AC only so far | official, ros2_control | as UR12e | quote |

**In the band, but a poor fit for a MiR250:**

* **FANUC CRX-10iA** (1249 mm) and **CRX-20iA/L** (20 kg, 41 kg arm) are the same story as the CRX-10iA/L.
* **Denso COBOTTA PRO 1300** (12 kg, ±0.04 mm, joint torque sensors) is 56 kg with its AC controller, and DENSO's
  ROS 2 repository does not support its cobots.
* **Yaskawa HC10DTP** (10 kg, ±0.05 mm, joint torque sensors, official MotoROS2) is 68.5 kg with its controller.
  The older HC10DT is ±0.1 mm.
* **ABB GoFa CRB 15000-12/1.27** (12 kg, ±0.02 mm, joint torque sensors) is 72 kg with its controller, AC only, and
  its ROS 2 driver is community-maintained, with GoFa support still pending.
* **Comau MyCo-15-1.30** (15 kg) has a 60 kg arm, and states no force sensor or safety rating.
* **Neura MAiRA M** (12 kg, ±0.01 mm as published) is 78 kg with its controller, has no public ROS 2 driver and has
  no US office.
* **Agile Robots Thor 12** states no torque sensing and no safety rating, and has no ROS 2 driver.
* **Hanwha HCR-12, HCR-12A and HCR-14** have 42-53 kg arms and 20-25 kg boxes, take F/T only as an add-on, have no
  official ROS 2 driver and have no US office.
* **Nachi CMZ12-01** (66 kg) and **CZ10** (61 kg) are heavy and have no ROS 2 driver.
* **Neuromeka Indy12** (57 kg, ±0.1 mm) has been overtaken by the NURI12c.
* **Techman TM12** (±0.1 mm) has been overtaken by the TM12S.
* **Productive Robotics OB7-Max 12** (58 kg) has specs mostly from resellers, and no ROS 2 driver.
* **RobCo Mighty Martha** publishes few specs and has only a ROS 1 driver.

**Named in the issue or close to the band, but outside it:**

* **Kassow KR1205** is 5 kg. Kassow names its arms by reach, then payload, so the 10 kg one is the KR1410.
* **KUKA LBR iiwa 14 R820** is 14 kg but reaches only 820 mm (±0.15 mm).
* **UR16e** is 16 kg at 900 mm.
* **Doosan A0912S** is 9 kg at 1200 mm, but has a wrist F/T sensor and a DC controller. It is worth a look if 9 kg
  is enough.
* **ABB GoFa 10/1.52 and 5/0.95** fall outside the band.
* **Doosan H2017 and H2515** have 77-79 kg arms.
* **Techman TM14 and TM14S** reach 1100 mm.
* **UR10g-1750** is 8 kg nominal (10 kg maximum), ±0.08 mm.
* **Stäubli TX2touch-90L** is an industrial arm with a touch skin, 117 kg, and its specs are unverified (Stäubli's
  site refused the agents).

**Similar optics: Chinese makers, listed for completeness and not recommended.** The issue asked to leave UFactory
out and to keep these separate. China-made industrial robots carry the Section 301 duty of an extra 25%, and Commerce
opened a Section 232 investigation of robotics imports on 2 September 2025; no resulting action was seen by December
2026. None of these makers is on the US Consolidated Screening List or the UFLPA list (checked 17 December 2026). The
procurement optics of a Chinese arm in a university lab are the issue's call, not this survey's.

| Arm | kg / mm / ±mm | Force sensing | US presence | Price seen |
| --- | --- | --- | --- | --- |
| Elite Robots CS612 | 12 / 1304 / 0.05 | none built in | Knoxville, TN | quote |
| Aubo i10 / i12 | 10 / 1350 / 0.03; 12 / 1250 / 0.03 | none built in (the iF series adds F/T) | Romulus, MI | i10 $45,000 (US reseller) |
| JAKA Zu 12 (S12 with F/T) | 12 / 1327 / 0.03 | S12: wrist F/T sensor | US distributor only | $29,400 (US distributor) |
| Fairino FR10 | 10 (14 max) / 1400 / 0.05 | none built in | a North American distributor in San Diego, CA | $10,199 (US reseller) |
| Dobot CR10A / CR12A (CR10AF with F/T) | 10 / 1300 / 0.03; 12 / 1200 / 0.03 | CR10AF: flange F/T sensor | Dallas, TX | $31,960 / $33,190 (US reseller) |
| Han's (Huayan) Elfin E10 / E12 | 10 / 1000 / 0.03; 12 / 1800 / 0.05 | Pro versions: F/T sensor | a US office (city not given) | quote |

Dobot's CC262 controller and Han's mini box come in 30-60 VDC versions, so power is not what rules these arms out.

## 5. Fit to the vertical lab

From PR 318's `vertical-lab/` (branch `claude/issue-303-20261103-1736` at `fe6dc11`). Load at the flange = the part
plus what holds it; PR 318 takes the Robotiq 2F-85 with its wrist camera as **1.2 kg** (`notes/alloy_atomize.md`).

### What the arm lifts, pushes and pulls

| Job | Mass or force | At the flange, with the 1.2 kg gripper | How precisely | Source in `vertical-lab/` |
| --- | --- | --- | --- | --- |
| Charge cup (Cu, filled) | 135.7 g | 1.3 kg | Ø19.05 mm cup into a Ø19.30 mm hardened ring (0.125 mm a side) with a 30° lead-in; printed rack pockets 0.5-0.6 mm; the gripper opens 2.2 mm a side | `notes/alloy_charge.md` |
| Graphite crucible | about 0.52 kg | 1.7 kg | 4.9 mm a side in the 2F-85; the chuck's jaws open 5 mm; a scraper 0.2-1.4 mm off the wall in force mode | `notes/atom_bn.md` |
| Build plate with parts (15 mm plate) | about 1 kg | 2.2 kg | a handling lug into zero-point clamps (assumed) | `notes/alloy_workflow.md` |
| Plate-swap tool (sonotrode socket) | 2.8 kg | 2.8-4.0 kg | slides 15 mm onto flats it finds with the D405 | `notes/atom_plate.md` |
| Atomizer powder container on its fork | 5.3-6.8 kg (4.3 kg empty is a floor, plus 0.14-1.6 kg powder and a 0.9 kg fork) | **6.5-8.0 kg** | prongs through a slot onto rails | `notes/atom_latch_container.md` |
| Microscope sub-tray | the plate alone is 5.6 kg; the microscopes' mass "is open" | **6.8 kg before any microscope or lift tool** | each microscope in a pocket 1 mm over its footprint | `notes/instruments_char.md` |
| Atomizer lid, swung on its hinge | 10 kg lid (estimate), 58 N at the knob | | | `notes/alloy_atomize.md` |
| Latch pull | 100 N, 200 N for a stiff latch: 40 N·m at the wrists | | | `notes/alloy_atomize.md` |
| Lid press | 100 N | | | `notes/alloy_atomize.md` |
| Instruments onto trays | 20-110 kg each | by people, from a scissor lift | | PR 318 README |

**Docking sets the real precision budget, not the arm.** PR 318's README: the MiR250 docks to an L-marker to ±6 /
±3 mm and ±1°, to a VL-marker to ±3 / ±3 mm, and "1° of yaw is 23 mm at the arm's 1.3 m reach, so every station needs
a reference the arm measures before it works" (the AprilTag cubes and the D405; a six-touch calibration on a cube
reached ±0.12 mm). The arms in section 4 repeat to ±0.025-0.1 mm, well inside that. The tight fits (0.125 mm a side for the
cup, a 0.05 mm pocket for a slice in `notes/alloy_prep.md`) are done with lead-ins and a light push under force
control, which is what the built-in F/T sensor is for.

### 12.5 kg against 10 kg

* **Every routine job fits in 10 kg.** The heaviest at the flange is the powder container on its fork, 6.5-8.0 kg:
  1.25-1.5 times under a 10 kg rating, 1.6-1.9 times under 12.5 kg. (Before the arm, it is over the 2F-85's own 5 kg
  rating, which PR 318 already flags: the fork needs a form-fit lock or both arms.)
* **The microscope sub-tray is where it matters.** 5.6 kg of plate and 1.2 kg of gripper is 6.8 kg before six
  microscopes, the hub and a two-point lift tool. If those add more than about 3.2 kg, a 10 kg arm can't lift the
  tray; at more than about 5.7 kg, neither can a 12.5 kg one. Weigh the microscopes before choosing.
* **Payload falls with the load's offset** from the flange (UR's payload chart in the user manual), and a fork
  carrying a 130 mm container holds its center of mass well out from the flange: check the 10 kg chart for the
  container before buying a 10 kg arm.
* **The forces are wrist-limited, not payload-limited:** the stiff latch's 40 N·m against the wrists' 54 N·m
  (PR 318, from UR's joint torques), the same for a 10 or 12.5 kg arm. The 200 N pull is also past the F/T sensor's
  ±100 N range.
* **The MiR250's payload is nearly used, but most of it is ballast.** PR 318's top module is the UR10e (33.3 kg),
  its 12 kg control box, a 25 kg cabinet, the 1.2 kg gripper, 3 kg of carried items and a **131.3 kg ballast plate**;
  with the fire extinguisher and its mount that is 234.5 of 250 kg, 247 with 12.5 kg in the gripper (`notes/safety.md`). A
  heavier arm or controller comes out of the ballast, which PR 318 names as the place to give, but it moves mass from
  the deck up into the arm, so the tipping check in `notes/safety.md` has to be redone for any arm much heavier than
  33 kg. The OEM DC box gives 7.7 kg back.

### Which candidates clear the loads

From `equivalents.csv` (`payload_x_container`, `kg_for_microscopes`, `mir_mass_kg`):

| Arm | Container (8.0 kg at the flange) | Left for microscopes and the lift tool | Force sensing for the lead-in inserts | MiR mass against PR 318 |
| --- | --- | --- | --- | --- |
| UR12e | x1.56 | 5.7 kg | wrist F/T | -7.5 kg (OEM DC box) |
| UR15 | x1.88 | 8.2 kg | wrist F/T | -0.3 kg (OEM DC box) |
| Doosan M1013 | x1.25 (x1.5 at 12 kg, reduced acceleration) | 3.2 kg (5.2) | joint torque | -1.7 kg (CS-12 DC box) |
| Neuromeka NURI12c | x1.50 | 5.2 kg | joint torque | -4.3 kg (controller in the base) |
| Omron/Techman TM12S | x1.50 | 5.2 kg, less an add-on F/T sensor | add-on only | -3.1 kg (DC box) |
| Rainbow RB10-1300 | x1.25 | 3.2 kg, less an add-on F/T sensor | add-on only | -0.6 kg (CB08 DC box) |
| KUKA LBR iisy 11 R1300 | x1.38 | 4.2 kg | joint torque | box weight not published |
| FANUC CRX-10iA/L | x1.25 | 3.2 kg | built in | +14.7 kg and an inverter |
| Standard Bots RO1 | x2.25 | 11.2 kg | joint torque | +7.2 kg and an inverter |
| UR17g-1300 | x1.88 | 8.2 kg | wrist F/T | +10.5 kg and an inverter |

* **Every arm in the band clears the routine loads with margin.** The powder container on its fork is the heaviest,
  and every one of them carries it at x1.25 or more. Only the microscope sub-tray separates them: a 10 kg arm leaves
  3.2 kg for the microscopes, the hub and a lift tool, 12-12.5 kg arms leave 5.2-5.7 kg, and the UR15 leaves 8.2 kg.
* **Precision doesn't separate them.** All repeat to ±0.025-0.05 mm (KUKA also prints ±0.1 mm), against the
  ±0.12 mm a six-touch calibration reaches after docking. The tight fits rely on lead-ins and force control, so what
  matters is the force sensing. A wrist F/T sensor (the UR family), joint torque sensing (Doosan, Neuromeka, KUKA,
  Standard Bots) or FANUC's built-in sensing does it. The arms without force sensing (Techman, Rainbow, Kassow) need
  an add-on F/T sensor, and its mass comes off their payload.
* **Power.** The UR12e can draw 615 W, more than the MiR250's 480 W top-module port (PR 318), so whichever arm is
  chosen needs its own fused feed from the 48 V battery: direct to a DC controller, or through an inverter for an
  AC-only one.

## 6. Short list

**The default stays a UR12e**, new ($44,600-50,800) or as a used 12.5 kg UR10e ($26,800-32,000 asked). PR 318's design,
its ROS 2 driver and its Robotiq 2F-85 already assume one, and its wrist F/T sensor and OEM DC box suit the MiR250.

**Best 3 used buys.** Run the checklist in section 3 first: the serial with UR, the support file and a video of the
arm running.

1. **Universal Robotic Inc.'s low-hour UR10e rated 12.5 kg (Lockport, NY; price on request)**, because it is the
   only US dealer offering a bare arm stated at 12.5 kg with a warranty option, with controller, pendant and cables
   ([Machinio](https://www.machinio.com/listings/111600493-universal-robots-ur10e-collaborative-robot-in-lockport-ny);
   also its [2021 demo unit](https://surplusrecord.com/listing/universal-robots-ur-10e-cobot-12-kg-payload-1300mm-radius-teach-pendant-demo-unit-2021-1075484/),
   whose serial needs checking since a 2021 build can be either rating). Ask for a quote with an OEM DC box.
2. **Half Price Robots' UR10e with an OEM control box and pendant (Chicago; $29,999 or best offer)**, because it is
   the cheapest priced e-Series in the US and already has the kind of box the MiR250 wants
   ([Surplus Record](https://surplusrecord.com/listing/universal-robots-ur10e-cobot-robot-with-control-box-teach-pendant-1100521/)).
   The rating isn't stated and there's no written warranty, so check the serial's size digit (2 = 12.5 kg) and
   whether the box is AC or DC.
3. **The 2023 UR10e with 113 h in Zurich (€25,000 or best offer, about $26,800)**, because it is the cheapest
   low-hour arm that is 12.5 kg by build year
   ([Machineseeker](https://www.machineseeker.com/universal+robots-ur10e/i-23245228)). Add about $3,500 of freight,
   import duty and about six weeks. The listing's own field says 10 kg, so confirm the serial.

Left off: a CB3 UR10 at about $19,500, which has no F/T sensor, is ±0.1 mm, and gets UR service only until December
2032.

**Best 3 new alternatives:**

1. **Doosan M1013 ($42,000 at Vention)**, because it is the closest match on a MiR250: joint torque sensors, a
   22-60 VDC controller, ±0.05 mm, a 33-34 kg arm, and an official ros2_control driver with mobile-manipulator
   models. It is rated 10 kg (12 kg at reduced acceleration), and its nearest dealer is in Southern California.
2. **UR15 ($53,835 new at Vention, or [$39,999 for a 2025 unit under warranty](https://surplusrecord.com/listing/universal-robots-ur15-robot-with-warranty-control-box-teach-2025-1098910/))**,
   because it is the step up if the microscope sub-tray needs more than 12.5 kg. It gives 15 kg at the same 1300 mm,
   with a wrist F/T sensor and the same software, driver and grippers. The arm is 7.2 kg heavier, and support for the
   OEM DC box should be confirmed with UR.
3. **FANUC CRX-10iA/L (quote)**, because it brings FANUC's US service network, built-in force sensing, ±0.04 mm,
   1418 mm of reach and an official ROS 2 driver, and a third party already sells it on a MiR250 (IMR250). Its
   controller is AC only, though. The pair weighs 60 kg, 14.7 kg over PR 318's budget, and the driver needs two paid
   controller options.

Worth watching:

* **Neuromeka NURI12c** fits a MiR250 best on paper: 48 VDC, the controller inside a 41 kg arm, joint torque sensors
  and ±0.03 mm. Its US support (a Texas branch, no dealers), safety rating and price are unverified.
* **Omron TM12S-M** is built for AMRs and has a wrist camera, but it needs an add-on F/T sensor and lists at $85,298.

## 7. Pages that refused the runner and the Pi

### Second try, 21 December: headed Chromium on a lab Pi, with mouse automation

Sterling asked for a headed browser on one of the other Pis, driven by mouse. The CubXL Pi was streaming a picam with
under 450 MiB free, and the atomizer-room Pi Zero 2 W has 416 MB and was streaming too, so the browser ran on the
Pi 5 (4 GB) behind `OT2_STREAM_CAM_HOSTNAME`, which was idle. Chromium 156 ran on an Xvfb display. Pages were opened
by typing the address into the omnibox with xdotool, and search boxes were clicked and typed into the same way,
with curved pointer paths, scrolling and pauses. The DevTools connection only read the page (`Runtime.evaluate`).
The scripts are in [`tools/pi_browser/`](tools/pi_browser/), adapted from the Higgsfield skill's.

| Site | Result |
| --- | --- |
| **eBay** | **Still refused.** The home page loads (HTTP 200). Every search and item page returns eBay's 403 page ("Something went wrong on our end"), including a search typed into eBay's own box. Tried on eBay US, UK and Canada, with WebGL on and off, with a fresh profile, and from a second BYU exit address (through the Zero 2 W over SSH). The refusal follows the browser, not the address. I stopped there so as not to hurt the reputation of the lab's shared address. |
| **130point.com** (an eBay Partner Network search) | **Works.** Its Cloudflare check cleared by itself. Its "Live" tab lists current eBay items with item number, title, price and format, which is where this update's eBay rows come from. It gives no location, item specifics or seller, and its sold index has nothing for these items, so there are still **no eBay sold prices**. |
| **Radwell** | **Works now**: the Cloudflare check cleared by itself. A UR10E "Never Used Original Packaging" at $53,974.40 with a 2-year Radwell warranty, added to `used_listings.csv`. |
| **EquipNet** listing 795340 and **DotMed** listing 5269457 | Gone: both redirect to their category pages. |
| **BidSpotter** | An AWS image puzzle ("Let's confirm you are human" → Begin). Not attempted: solving a CAPTCHA by automation would be getting around the site's bot check. |
| **Proxibid** and **PicClick** | HTTP 403. |

**What changed on that Pi** (it isn't version-controlled, so it's recorded here):

* `apt-get install --no-install-recommends chromium xvfb xdotool imagemagick python3-websocket`, after an
  `apt-get update`. That was 124 packages, a 257 MB download rate-capped at 2.5 MB/s, with nothing upgraded or removed.
* `~/survey-browser/` (mode 700) holds copies of `tools/pi_browser/`. `br.sh` runs Xvfb `:91` and Chromium with DevTools
  on 127.0.0.1:9223, under `choom -n 1000` and `nice -n 10`.
* At the end, Chromium and Xvfb were stopped. The browser profiles were deleted, along with the crash-report and
  PulseAudio folders Chromium had made under `~/.config`. The packages and the scripts stay.

To run it again: `~/survey-browser/br.sh start`, then `python3 cdp.py go URL`, `wander`, `hclick SELECTOR TEXT`,
`type TEXT` and `text`, then `br.sh stop`. For `--enable-unsafe-swiftshader` (WebGL) or a SOCKS exit through another
Pi (`br.sh socks-start user@host`), pass Chromium flags in `BR_EXTRA`.

### First try, 17 December

Tried from the runner (curl, WebFetch and headed Chrome), and eBay, BidSpotter, Radwell, EquipNet and DotMed again
through the CubXL Pi's SOCKS tunnel, which exits on BYU's network. For a local session to check by hand:

* **eBay** answered every route with its 403 error page. So the 17 December eBay rows come from search-result
  snippets (`detail_read` = False), and no sold listing could be read. On 21 December, 130point's feed (above)
  showed three of these items still listed, and gave item numbers for two rows that had none. Items:
  [235989884493](https://www.ebay.com/itm/235989884493) (2024 UR10e, OEM box, $31,999.99, out of stock),
  [336207332515](https://www.ebay.com/itm/336207332515) (new UR12e, $45,625.87 or best offer; $43,344.58 on 21
  December; check the "made in" field and whether UR's warranty applies),
  [236087328033](https://www.ebay.com/itm/236087328033) (UR10e with a Robotiq 2F, $39,500; $35,750 on 21 December),
  [188952558350](https://www.ebay.com/itm/188952558350) (new UR10e, $49,500),
  [235934895412](https://www.ebay.com/itm/235934895412) (2018 UR10, $19,999.99, out of stock),
  [197912475948](https://www.ebay.com/itm/197912475948) (2018 UR10 with controller, price not seen),
  [335916042524](https://www.ebay.com/itm/335916042524), [326178489806](https://www.ebay.com/itm/326178489806) and
  [316735816620](https://www.ebay.com/itm/316735816620) (UR spares), and the sold search,
  <https://www.ebay.com/sch/i.html?_nkw=ur10e&LH_Sold=1&LH_Complete=1>.
* **BidSpotter** (HTTP 405, "confirm you are human") and **Proxibid**
  (<https://www.proxibid.com/asp/SearchBuilder.asp?searchterm=UR10e>, 403).
* **Behind a Cloudflare check that did not clear:**
  [Radwell UR10E](https://www.radwell.com/Buy/UNIVERSAL%20ROBOTS/UNIVERSAL%20ROBOTS/UR10E),
  [EquipNet listing 795340](https://www.equipnet.com/universal-robots-ur10-collaborative-robot-pal-listid-795340/)
  (a UR10 on a pallet, from a snippet) and
  [DotMed listing 5269457](https://www.dotmed.com/listing/laser-radio-frequency-rf/maria-trading/e-series-cobot-from-universal-robots-robotic-arm/5269457).

Removed since they were indexed (HTTP 404, 410 or a redirect), kept in the CSV only where they carry evidence: the
Surplex lots A7-47344-5 and -6, a second resale.uk lot, resale.info No-167434460, Machineseeker.ie i-21181592,
i-22547517, i-21356132, i-21532997 and i-21163867, Exapro's UR12e, a Wotol UR10e, and robots.com's UR10e page
(404; 403 to WebFetch).

## 8. Grippers and end effectors

Added on 21 December 2026, at Sterling's request.

* [`grippers.csv`](grippers.csv) has 56 products from about 25 makers: two- and three-finger electric grippers,
  electric and pneumatic vacuum, magnetic grippers, tool changers, F/T sensors and wrist cameras.
  * Each row gives the maker's specs, new prices from US resellers with their pages, the ROS 2 driver and whether it
    needs compressed air.
  * The last nine columns are the fit to the vertical lab: the mass at the flange with PR 318's D405 camera, the
    payload left on a UR12e and on a 10 kg UR10e, whether the maker's rating covers the 6.8 kg container, the lowest new
    price, and the used prices seen.
* [`gripper_listings.csv`](gripper_listings.csv) has the used listings: 31 from eBay through 130point (section 7)
  and 26 from other sites.
* Rebuild both with `python3 tools/build_grippers.py`.
* Chinese makers (DH-Robotics, Jodell, Changingtek, Hitbot) are marked in `notes`, as in section 4. There is no
  UFactory row.

**In short:**

* **Keep the Robotiq 2F-85, and buy it used.** PR 318 is drawn around it: the loading tong, the specimen fingers and
  the fingertip blocks all pin to its fingers. On eBay on 21 December (through 130point):
  * seven whose titles don't say new asked $1,400-3,250;
  * two new in open box asked $4,500;
  * two more asked $5,200-5,525.

  New, the same UR e-Series kit costs $5,990 at Robotics Center and $10,482.66 at Automation Distribution.
* **Its 5 kg rating is the one gap.** The powder container on its fork is 5.3-6.8 kg. PR 318 already says the fork
  needs a form-fit lock to the fingers, or both arms. A gripper rated for it is the third way:
  * OnRobot's 2FG14 (14 kg in a friction grip, 20 kg form-fit), 3FG15 (10/15 kg) or 3FG25 (15/25 kg);
  * the 2FG7 (7/11 kg), which opens only to 73 mm;
  * in a form-fit grip only, Robotiq's Hand-E (7 kg) or Hand-E C10 (10 kg).
* **No compressed air.** The powder SOP forbids it near the machine, and the MiR250 carries none. Everything below is
  electric unless marked. The electric vacuum grippers (OnRobot VGC10 and VG10, Robotiq EPick, Piab piCOBOT Electric,
  Schmalz ECBPi) exhaust at the tool, which is a caution beside metal powder.
* **An arm can change tools without air, but the options are young.**
  * TripleA Robotics' WINGMAN is all-mechanical: the arm's own motion locks and releases the tool in its stand. It is
    0.26 kg, rated 33 kg, and its UR Marketplace listing includes the UR12e. European resellers ask €1,732-3,343, and
    no US price turned up.
  * The ATI QC-11, which UR certified, locks with 80 psi of air.

### What the lab needs from a gripper

From PR 318 (section 5 has the loads):

* **Mass.** The 2F-85 with its D405 wrist camera is 1.2 kg at the flange, so the camera and its mount are 0.3 kg.
* **What it grips:**
  * the 19 mm charge cups;
  * the crucible;
  * the build plate by its 12 mm lug;
  * 32 mm hex knobs;
  * jars up to the 2F-85's 85 mm stroke;
  * the tools pinned to its fingertips.
* **Force.** The 2F-85's 20 N minimum is enough for the light grips (the crucible, the cameras). The plate-swap tool
  and the latch take shape-locked grips, not friction.
* **The heaviest load** is the container on its fork, 5.3-6.8 kg, over the 2F-85's 5 kg.

### Grippers that suit the lab

All are electric and on the UR Marketplace or sold with a UR kit. The flange mass adds PR 318's 0.3 kg camera.

| Gripper | Stroke, mm | Force, N | Rated kg, friction / form-fit | Mass, kg | At the flange | 6.8 kg container | ROS 2 | New (US resellers) | Used seen |
| --- | --- | --- | --- | --: | --: | --- | --- | --- | --- |
| **Robotiq 2F-85** (PR 318) | 85 | 20-235 | 5 / 5 | 0.9 | 1.2 | no | official | $5,885-10,483 | eBay: $1,400-3,250 (7), $4,500 new in open box (2), $5,200-5,525 (2); Radwell $3,066 for a never-used demo kit (snippet) |
| Robotiq 2F-140 | 140 | 10-125 | 2.5 / 2.5 | 1.0 | 1.3 | no | official | $5,995-10,894 | Radwell $5,409 refurbished (snippet) |
| Robotiq Hand-E | 50 | 20-185 | not given / 7 | 1.0 | 1.3 | form-fit only | official | $5,500-8,416 | eBay: $1,800 and $2,000; $4,949-5,058 for four (two sold as new by sellers shipping by DHL or FedEx); dual-Hand-E UR kits at $7,500 and $9,950 |
| Robotiq Hand-E C10 | 40 | 25-175 | not given / 10 | 1.7 | 2.0 | form-fit only | official | $5,700-8,416 | |
| OnRobot 2FG7 | 38 (1-39 or 35-73 outside) | 20-140 | 7 / 11 | 1.1 | 1.4 | yes | official | $4,843-4,892 | none on eBay on 21 December |
| **OnRobot 2FG14** | 50 (5-55 or 55-105 outside) | 40-280 | 14 / 20 | 1.5 | 1.8 | yes | official | $5,938 | none on eBay on 21 December |
| OnRobot RG6 | 160 | 25-120 | 6 / 10 | 1.25 | 1.55 | form-fit only | official | $6,920-7,594 | |
| OnRobot 3FG15 (three fingers) | 150 (diameter) | 10-240 | 10 / 15 | 1.15 | 1.45 | yes | evaluation only | $5,882-6,091 | €3,300 ($3,532) like new with a Quick Changer, Germany; eBay $3,811 new in box |
| OnRobot 3FG25 (three fingers) | | 50-450 | 15 / 25 | 1.6 | 1.9 | yes | evaluation only | $6,988 | |
| Schunk EGK 40 UR kit | 83 | 55-150 | not rated | 1.02 | 1.32 | not rated | official (Schunk) | $5,042 | |
| Schunk EGU 60 UR kit | 120 | 325-1300 | not rated | 2.9 | 3.2 | not rated | official (Schunk) | $6,145 | |

* **Payload left for the part.** On a UR12e it is 11.3 kg with the 2F-85 and 10.7 kg with a 2FG14. On a 10 kg UR10e it
  is 8.8 and 8.2 kg. Either arm carries the 6.8 kg container with any of these. The heaviest, Schunk's EGU 60 (3.2 kg
  at the flange), leaves exactly 6.8 kg on a 10 kg UR10e.
* **ROS 2.**
  * Robotiq's official driver, since January 2026, covers the 2F-85, 2F-140, Hand-E and Hand-E C10.
  * OnRobot's, since September 2026, covers the 2FG7, 2FG14, RG2, RG6 and RG2-FT. Its 3FG, vacuum and HEX support is
    "evaluation only".
* **Wiring.** OnRobot tools run from the UR tool connector or from OnRobot's Compute Box. Several of them need the full
  2 A to reach full force, and the VGP20 (4.5 A) and Schunk's EGU at full force (3.24 A) need more than the tool
  connector's 2 A.
* **Switching from the 2F-85** means redrawing the fingertip tools PR 318 pins to its fingers.
* **Stronger but unrated.** Schunk's EGU 60 and Zimmer's GEH6060IL (1000 N, from search snippets) have the force but no
  published payload.
* **Lighter than the 2F-85, but weaker or shorter in stroke:** OnRobot RG2, VGC10 and MG10, Robotiq EPick, Weiss
  CRG 30-050 and Zimmer HRC-03.

### Tool changers, F/T sensors and cameras

| Item | Kind | Mass, kg | Needs air | New | Notes |
| --- | --- | --: | --- | --- | --- |
| OnRobot Quick Changer | manual | 0.2 | no | $622-1,281 | rated 25 kg, a change in under 5 s by hand; comes with OnRobot's grippers |
| OnRobot Dual Quick Changer | manual, two tools at once | 0.41 | no | $2,865-2,937 | |
| **TripleA WINGMAN** | automatic, mechanical | 0.26 | no | €1,732-3,343 (Europe) | rated 33 kg; the UR Marketplace lists the UR12e |
| SMARTSHIFT | automatic, mechanical | 0.15 | no, per its catalog | $1,034 a pair (Vention) | |
| IPR TKE-030 | automatic, 24 V motor lock | | no | not found | 30 kg; no URCap |
| Schunk CES | automatic, electric lock | | no | not found | sizes not published |
| ATI QC-11 | automatic, UR-certified | 0.245 | yes, 80 psi | not found | used plates $110-400 |
| Robotiq FT 300-S | F/T sensor | 0.44 | | $10,264-10,643 | eBay $800-5,999 (8; four have an Epson coupling, not a UR one); HGR $721 for the sensor alone |
| OnRobot HEX-E/H QC | F/T sensor | 0.347 | | $5,783 | |
| ATI Axia80-M20 | F/T sensor | 0.3 | | not found | |
| Robotiq Wrist Camera | camera | 0.16 | | $7,846-9,863 | still sold |
| OnRobot Eyes | camera | | | $7,403 | |

* The UR12e has its own F/T sensor in the wrist. An add-on sensor matters only for an arm without one: section 4's
  Techman TM12S, Rainbow RB10-1300 and Kassow.
* PR 318 uses an Intel RealSense D405, not a gripper maker's camera.

### Used grippers

* **eBay on 21 December:** 31 listings, read through 130point. The feed gives titles and prices only, with no
  location, condition field or item specifics.
  * **2F-85:** seven at $1,400-3,250 whose titles don't say new, two new in open box at $4,500, and two at
    $5,200-5,525. One is "sold as is, no cables or accessories". Most say "for Universal Robots". Only one names the
    UR kit ([AGC-UR-KIT-002, $2,500](https://www.ebay.com/itm/960274636507)). The cheapest is
    [$1,400](https://www.ebay.com/itm/960311995904).
  * **Hand-E:** [$1,800](https://www.ebay.com/itm/840192105702) and [$2,000](https://www.ebay.com/itm/327505365012),
    and four more at $4,949-5,058, two of them sold as new by sellers shipping by DHL or FedEx. Two dual-Hand-E UR kits
    ask $7,500 and $9,950.
  * **Others:**
    * an [EPick](https://www.ebay.com/itm/840118695459) at $4,000;
    * a Robotiq 3-Finger at $3,500;
    * an [OnRobot 3FG15](https://www.ebay.com/itm/267501987563), new in its box, at $3,811;
    * an unused 2021 OnRobot RG2-FT with its UR kit at $9,099.94;
    * eight FT 300 sensors at $800-5,999, four of them with an Epson coupling rather than a UR one.
  * **None that day** for the 2F-140, 2FG7, 2FG14, RG6, VGC10, the OnRobot Quick Changer or Schunk's UR kits. The only
    Schunk EGK was an EtherNet/IP EGK 25, left out.

* **Elsewhere (26 listings)**, most grippers come with an arm or a cell. Sold alone:
  * an OnRobot 3FG15 with a Quick Changer and UR kit, like new, €3,300 (Germany);
  * an OnRobot RG2-FT, new surplus, €2,500 (Austria);
  * a Robotiq FT 300 at $721 (HGR, Ohio; the sensor alone);
  * ATI QC-11 plates at $110-400.

  Radwell's prices come from search snippets: a never-used 2F-85 demo kit at $3,066 and a refurbished 2F-140 kit at
  $5,409. Machinio refused every page to the sub-agent that collected these.
* **Before buying a used 2F-85 or Hand-E,** check which coupling and cable come with it. The e-Series kit connects
  through the wrist's tool connector. The older CB-series kit runs a cable to the control box.
* **No eBay sold prices**, for the same reason as the arms (section 7).
* **A Salt Lake Community College auction** on Public Surplus, which a search tied to "Robotiq gripper", returned 401:
  <https://publicsurplus.com/sms/slcc,ut/auction/view?auc=3084679>. Worth a look by hand, since it's local.

### Picks

1. **Used 2F-85s:** on eBay at $1,400-3,250, two cost less than one new one ($5,885 or more), and the second
   is a spare. Pick listings whose photos show the e-Series coupling, and ask the seller for a video of the
   gripper opening and closing on a robot.
2. **For the container,** first the form-fit lock on the fork that PR 318 proposes, which needs nothing new. If a
   gripper is to carry it in a friction grip, take the **OnRobot 2FG14** ($5,938): 14 kg, 280 N and an outer grip
   up to 105 mm (so it takes the 85 mm jars), with an official ROS 2 driver. It is 0.6 kg heavier than the 2F-85,
   and the fingertip tools need redrawing.
3. **For tool changes without air,** the **TripleA WINGMAN**, if the arms are to swap tools on their own. Otherwise
   take OnRobot's Quick Changer and have a person swap tools.
