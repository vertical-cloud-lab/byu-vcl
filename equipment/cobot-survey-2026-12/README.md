# Used UR12e (UR10e) arms and UR12e equivalents, December 2026

Issue [#55](https://github.com/vertical-cloud-lab/byu-vcl/issues/55). The vertical lab (PR 318, `vertical-lab/`,
and issue 444) puts a UR12e on each MiR250. A used UR12e is usually listed as a **UR10e**, so this folder covers
what a used UR10e is (section 1), what is for sale (section 2, [`used_listings.csv`](used_listings.csv)), how
to buy one safely (section 3), and the arms that could replace it (section 4, [`equivalents.csv`](equivalents.csv)).
Seen on 17 December 2026. All prices are in USD unless marked.

This file is being written in stages. Sections not yet filled in say so.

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

[`used_listings.csv`](used_listings.csv): 104 rows, 83 kept (the rest are duplicates of a unit listed twice, parts
or services, each with its `dup_of` or `reason`), 29 with a price that counts. First draft; the summary and the
short list below are written from it.

* **Columns.** The first 33 are the twin's used-market columns (`vertical-lab/out/twin6/market/listings.csv` on
  `claude/twin-round6`), filled as `twin/market6.py` fills them: station `units`, component `arm`, shipping
  class `machine_light`, freight and rigging and `lead_w_est` by its rules, and `in_price_stats` by its plausibility
  band. `match` is `exact` for a UR12e or a 12.5 kg UR10e and `family` for the rest of UR's line (a 10 kg or
  unknown UR10e, the CB3 or CB2 UR10, UR15, UR16e). The columns after `in_price_stats` are this survey's: model,
  payload rating and its evidence, status, auction or fixed, the price rounded to $100, shipping, what's
  included, hours, PolyScope, returns, listing date and notes.
* **Rebuild** with `python3 tools/build_listings.py`, from the curated rows in [`tools/listings_raw.csv`](tools/listings_raw.csv).
* **Currency:** ECB reference rates for 16 December 2026 (EUR 1 = $1.0704, GBP 1 = $1.276, CAD 1 = $0.692).


## 3. Buying checklist for a used UR10e

Not yet filled in.

## 4. Equivalents to the UR12e

Not yet filled in.

## 5. Fit to the vertical lab

Not yet filled in.

## 6. Short list

Not yet filled in.
