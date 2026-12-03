# Lab supplies: wishlist, orders and receipts

> **Moving to MongoDB ([#502](https://github.com/vertical-cloud-lab/byu-vcl/pull/502)). Until the
> move is done, this file is still the list.** Requests, orders and deliveries come in from many
> issues and PRs, and a file that each of them edits on its own branch keeps colliding: #323
> merged while requests were still being posted, and #502 had to pick them up. In the database,
> each item is one document that any thread can add or change without a branch or a merge. See
> [Where the list lives](#where-the-list-lives). The move is waiting on the `alloy` cluster, which
> was paused on 2026-12-03 and has to be resumed in Atlas first.

A running list of tools and supplies for the lab, started in
[PR #323](https://github.com/vertical-cloud-lab/byu-vcl/pull/323). Each item is for general
lab projects, fastening 3D-printed parts, or rePowder atomizer upkeep. Items are grouped into
one ME purchase request per online vendor, with the same fields as the form. Every Amazon price
was read off its product page, on 2026-11-04 for Order 1 and 2026-11-05 for Order 5 (Utah
time; the cutters on 2026-12-03), sold or shipped by Amazon unless noted. "~" prices are from
earlier listings or deal posts. All of them drift, so check at checkout. The reasoning behind
the drill and bits is in [lab-drill-and-bits.md](lab-drill-and-bits.md).

**Status (2026-12-03):** Orders 1–4 went in on 2026-11-04 as ME orders 13641, 13642 and 13643,
and Sterling approved them (gage-erickson on
[#309](https://github.com/vertical-cloud-lab/byu-vcl/issues/309#issuecomment-7050332591)). By
2026-12-01, 15 of the 24 items on jss265's count had arrived. The drill, both bit sets, the
multimeter and five smaller items are still on their way (see [Delivery status](#delivery-status)).
Order 5 hasn't been ordered yet, and now also has flush cutters for 3D-print supports. Until the
list moves to MongoDB, add an order to [Receipts](#receipts) when it's placed, and update Delivery
status when something arrives. Change [the seed file](../supplies/seed-2026-12-03.json) to match.

## Where the list lives

| | |
| --- | --- |
| Items | `digital-wetlab.lab-supplies` on the `alloy` cluster: one document per item, keyed by a short id such as `flush-cutters` |
| History | `digital-wetlab.lab-supplies-log`: one document per change, with the fields before and after, the time, the GitHub login of whoever asked for it and a link to where they asked |
| Tool | [`supplies/supplies.py`](../supplies/supplies.py). Needs `pip install pymongo` and `MONGODB_URI`, which `@claude` runs already have |
| First items | [`supplies/seed-2026-12-03.json`](../supplies/seed-2026-12-03.json): the tables below plus jss265's 2026-12-01 count, as 26 items. Once seeded, it only records where the list started |

To see or change the list, ask `@claude` in any issue or PR: "the multimeter came in, it's in the
top drawer", "add a second heat-shrink kit", or "what's still on its way?" Claude runs:

```bash
python supplies/supplies.py show                        # everything, as markdown tables
python supplies/supplies.py show --status requested     # the next ME order: one table per vendor, with totals
python supplies/supplies.py show multimeter             # every field and note of one item
python supplies/supplies.py set multimeter status=arrived received=1 received_on=2026-12-04 \
    "location=top drawer" --by jss265 --source <URL of the comment>
python supplies/supplies.py add heat-shrink-2 --item "Heat-shrink tubing" --vendor Amazon ... \
    --by jss265 --source <URL of the comment>
python supplies/supplies.py log multimeter              # who changed what, and where they asked
python supplies/supplies.py show --format csv > lab-supplies.csv   # for a spreadsheet
```

An item's status is `requested` (asked for, not ordered yet), `suggested` (nobody asked), `ordered`,
`arrived` or `cancelled`. Each change touches only the fields it names, so two threads updating
the same item at once both land. Every write needs `--by`, the login of the person who asked (not
the bot's), and `--source`, the URL of their comment, so the log always points back to the request.
Anyone whose Atlas login is invited to the `byu-vcl` project can also browse the collections in
Atlas, but changes made there skip the log.

**To finish the move** (once):

1. **Resume the `alloy` cluster:** Atlas, project `byu-vcl`, Clusters, then *Resume*. On
   2026-12-03 its `mongodb+srv` name didn't resolve from GitHub's runner, Google's resolver or
   Cloudflare's, which is what a paused free cluster looks like. Atlas pauses a free cluster after
   30 days with no connections, and the last use this repo records is from September. Only someone
   with access to the Atlas project can resume it.
2. **Turn on the keep-alive:** copy [`supplies/mongodb-keepalive.yml`](../supplies/mongodb-keepalive.yml)
   to `.github/workflows/`. It connects once a week, so the cluster doesn't pause again during a
   quiet month. The Claude app can't write workflow files, so a person has to commit it.
3. **Seed it:** comment `@claude seed the supplies list` on #502. That runs `supplies.py seed`,
   checks the result against this file, and replaces the tables below with a pointer to the
   database. If this file changes before then, the seed file has to be updated to match first.

## Fields shared by every order

| Field | Value |
| --- | --- |
| Project Name/Course Number | Vertical Cloud Lab (*confirm the name/account the lab uses on ME orders*) |
| Purpose | Per order, below |
| Physical Location(s) | *Lab room number: fill in* |
| Is this expense food? | No |

## Order 1: Amazon

Purpose: soldering, heat-set inserts, M2–M4 hardware and hobby knives for assembling and
trimming 3D-printed parts; cleaning and maintenance tools for the rePowder atomizer;
electrical testing, tape and bench power for general lab use.

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Amazon | Hakko FX-888DX digital soldering station (FX888DX-010), T18 tips. **Placeholder until we know which iron the PCS uses** | [B0D4DJW54S](https://www.amazon.com/dp/B0D4DJW54S) | $123.68 | 1 | jss265 |
| Amazon | MAIYUM solder, 63/37 Sn/Pb rosin core, 0.8 mm (0.031 in), 50 g spool. Three small spools in place of one 1 lb Kester spool | [B075WB98FJ](https://www.amazon.com/dp/B075WB98FJ) | $8.99 | 3 | jss265 |
| Amazon | ruthex heat-set insert bundle: M2 ×70, M3 ×100, M4 ×50, M5 ×50 brass inserts + 7 insert tips (fit T18/900M irons) | [B0FCXXW62N](https://www.amazon.com/dp/B0FCXXW62N) | $42.99 | 1 | jss265 |
| Amazon | K Kwokker 1080-pc M2/M3/M4 304 stainless socket-head cap screw kit: 6 lengths per size (4–30 mm), 120 nuts and 120 washers per size | [B07K141VFD](https://www.amazon.com/dp/B07K141VFD) | $23.97 | 1 | jss265 |
| Amazon | EFFICERE 19-pc metric combination wrench set, 6–24 mm with no skipped sizes (includes 17 and 18 mm) | [B0BK4NVBTD](https://www.amazon.com/dp/B0BK4NVBTD) | $29.99 | 1 | gage-erickson |
| Amazon | Warner 572 3-pc wire brush set (stainless, brass, nylon) for the atomizer interior | [B017Z70E9W](https://www.amazon.com/dp/B017Z70E9W) | $5.59 | 1 | gage-erickson |
| Amazon | Sharpie permanent markers, fine point, black, 12-pack (30001) | [B00006IFHD](https://www.amazon.com/dp/B00006IFHD) | $7.00 | 1 | gage-erickson |
| Amazon | Stainless steel scraper for the chamber and sealing pin. **Stand-in:** IVY Classic 23058 3 in flexible scraper, stainless blade. No stainless *card* scraper turned up, so swap in a link if a specific one was meant | [B0052IMTT0](https://www.amazon.com/dp/B0052IMTT0) | $8.02 | 1 | gage-erickson |
| Amazon | SE 744DF-R 10-pc diamond needle file set, 150 grit (cuts tungsten as well as aluminum) | [B0011565LG](https://www.amazon.com/dp/B0011565LG) | $10.95 | 1 | gage-erickson |
| Amazon | Amazon Basics 25 ft / 8 m tape measure, inch + metric, 2-pack | [B07TGX8PHP](https://www.amazon.com/dp/B07TGX8PHP) | $19.90 | 1 | gage-erickson |
| Amazon | TAILONZ PY-6 push-to-connect Y union for 6 mm OD tube, 10-pack, rated 145 psi (10 bar). Matches the photo. Sold by TAILONZ, shipped by Amazon | [B086MS2Y12](https://www.amazon.com/dp/B086MS2Y12) | $9.99 | 1 | gage-erickson |
| Amazon | Gorilla full-size dual-temp hot glue gun kit, includes 45 full-size 4 in sticks (covers both hot glue and the gun) | [B088HF5ZQ1](https://www.amazon.com/dp/B088HF5ZQ1) | $31.49 | 1 | jss265 |
| Amazon | IRWIN VISE-GRIP 6 in long-nose (needle-nose) pliers with wire cutter (2078216). None of the kits above include pliers | [B000A0OW2M](https://www.amazon.com/dp/B000A0OW2M) | $10.85 | 1 | jss265 |
| Amazon | Klein Tools MM420 auto-ranging TRMS digital multimeter: 600 V AC/DC, 10 A, resistance, continuity, capacitance, frequency, temperature, diode | [B0B57PFFYX](https://www.amazon.com/dp/B0B57PFFYX) | $64.98 | 1 | jss265 |
| Amazon | Scotch Contractor Grade masking tape, 0.94 in × 60.1 yd, 9 rolls (2020-24AP9) | [B00125V10U](https://www.amazon.com/dp/B00125V10U) | $21.94 | 1 | jss265 |
| Amazon | Duck Max Strength duct tape, black, 1.88 in × 35 yd, 1 roll | [B00LT1NAHY](https://www.amazon.com/dp/B00LT1NAHY) | $8.99 | 1 | jss265 |
| Amazon | Amazon Basics 20 ft indoor extension cord, 3-prong, 16 AWG, 13 A / 125 V, black | [B076KFTT5B](https://www.amazon.com/dp/B076KFTT5B) | $8.99 | 1 | jss265 |
| Amazon | X-ACTO Compression Basic Knife Set (X5285): #1, #2 and #5 knives, 13 assorted blades, soft carry case. The #1 is the one for trimming 3D prints | [B00JWFIKOC](https://www.amazon.com/dp/B00JWFIKOC) | ~$20–27 (shown only in cart) | 1 | jss265 |
| | | | **~$476–483** | | |

## Order 2: Lowe's

Purpose: cordless drill and drill bits for general lab fabrication and assembling 3D-printed
parts (decision in [#309](https://github.com/vertical-cloud-lab/byu-vcl/issues/309)).

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Lowe's | DeWalt DCD793D1 20V MAX brushless 1/2 in drill/driver kit: 2.0 Ah battery, charger, bag (Lowe's item 5014148635) | [Lowe's](https://www.lowes.com/pd/DEWALT-20-Volt-Max-1-2-in-Brushless-Cordless-Drill/5014148635) | ~$99 (sale; $179 list) | 1 | #309, jss265 |
| Lowe's | DeWalt DW1361 21-pc titanium pilot-point drill bit set, 1/16–1/2 in | [Lowe's](https://www.lowes.com/pd/DEWALT-21-Piece-Titanium-Twist-Drill-Bit-Set/1000502951) | ~$27–38 | 1 | #309, jss265 |
| | | | **~$126–137** | | |

## Order 3: Home Depot

Purpose: driver bits, including the 2.5/3/4/5 mm metric hex bits the lab's M3–M6 socket-head
screws need.

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Home Depot | Milwaukee SHOCKWAVE 48-32-5155 120-pc impact-duty drill & drive set (metric hex, Torx, SAE hex, Phillips, square) | [Home Depot](https://www.homedepot.com/p/Milwaukee-SHOCKWAVE-Impact-Duty-Alloy-Steel-Screw-Driver-Bit-Set-120-Piece-48-32-5155/325632525) | ~$30–60 | 1 | #309, jss265 |

## Order 4: Harbor Freight

Purpose: large tongue-and-groove pliers for fittings on the rePowder atomizer.

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Harbor Freight | ICON 9 in tongue-and-groove pliers, 1-1/2 in jaw opening, red dipped grips (SKU 58882). The ones pictured in the request | [Harbor Freight](https://www.harborfreight.com/9-in-adjustable-tongue-and-groove-channel-pliers-1-12-in-jaw-opening-machined-teeth-and-nonslip-cushion-grip-58882.html) | $21.99 | 1 | gage-erickson |

## Order 5: Amazon (not ordered yet)

Purpose: zip ties and heat-shrink tubing for general lab wiring, and flush cutters for trimming
supports off 3D-printed parts. All three were asked for after ME orders 13641–13643 went in.

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Amazon | ANOSON zip ties, 400-pack: 100 each of 4 in (18 lb), 6 in (25 lb), 8 in (40 lb) and 12 in (45 lb), black UV-resistant nylon. Sold by ANOSON-US, shipped by Amazon | [B0C2Z4L3S6](https://www.amazon.com/dp/B0C2Z4L3S6) | $6.69 | 1 | jss265 |
| Amazon | Eventronic heat-shrink tubing kit, 600 pcs: 2:1 polyolefin, 12 sizes from 1/24 to 1/2 in, 5 colors, in a storage box. Sold by Ayhh-official, shipped by Amazon | [B072PCQ2LW](https://www.amazon.com/dp/B072PCQ2LW) | $6.99 | 1 | jss265 |
| Amazon | Hakko CHP-170 micro cutter, flush cut, copper wire up to 1.3 mm (16 AWG). The cutter in the [request's photo](https://github.com/vertical-cloud-lab/byu-vcl/pull/323#issuecomment-6752531500) is the pink-handled CHP-170-PINK; this listing is the same cutter in red. Sold and shipped by Concorde Electronics, free delivery | [B00FZPDG1K](https://www.amazon.com/dp/B00FZPDG1K) | $14.99 | 1 | brandonmunk |
| | | | **$28.67** | | |

Optional, only if the lab has no heat gun (see the notes):

| Merchant Name | Item Description | Website link | Unit Cost | Qty | Asked for by |
| --- | --- | --- | ---: | ---: | --- |
| Amazon | Wagner HT400 dual-temperature heat gun kit: 450 °F and 680 °F, built-in stand, curved and flare nozzles for wiring. Sold and shipped by Amazon | [B096HYFWKS](https://www.amazon.com/dp/B096HYFWKS) | $34.99 | 1 | Suggested, not asked for |

## Notes on the picks

- **Fewer orders.** Orders 3 and 4 hold one item each. To drop Harbor Freight, buy any 10–12 in
  tongue-and-groove pliers on Amazon instead. (If 9 in is too small for the "big wrench",
  Harbor Freight's largest groove-joint pliers are the DOYLE 12 in, SKU 64466.) To drop Home Depot, the DeWalt TOUGHGRIP 120-pc set
  at Lowe's (rank 4 in [lab-drill-and-bits.md](lab-drill-and-bits.md)) is the fallback, but
  check that it has the 2.5–5 mm metric hex bits first.
- **Don't buy the Milwaukee bit set on Amazon.** The Amazon listings titled "48-32-5155" come from
  third-party sellers ("for Milwaukee", "compatible with", "replacement"), not Milwaukee.
- **Soldering iron.** The request was for the same iron the PCS uses, thought to be from Amazon.
  Its model isn't recorded anywhere here, so the Hakko is a stand-in. If the PCS iron is different,
  check that it takes T18 or 900M tips, or the ruthex insert tips won't fit.
- **Solder** is leaded 63/37, which is the easiest to work with. Wash hands after use. If the lab
  wants lead-free, swap it for SAC305. It was a 1 lb Kester 44 spool ($53.50) until jss265 asked
  for three small spools under $12 each instead. No Kester spool that small and that cheap turned
  up on Amazon, so it's MAIYUM, the same alloy and diameter (22,712 ratings, 4.6★). Three 50 g
  spools are 150 g, about a third of a pound. The listing also comes in 0.6 mm and 1.0 mm, and
  in 100 g, if one spool should be finer or thicker.
- **Multimeter.** The Klein MM400 was the first pick, but Amazon has no buy-box offer for it
  right now, only third-party sellers. The MM420 is the next Klein auto-ranging meter up and adds
  true RMS. If the lab only needs continuity and DC volts, the AstroAI DM130B
  ([B0842HTN8C](https://www.amazon.com/dp/B0842HTN8C), $20.99) does that for a third of the price.
- **Extension cord.** "20 ft extension cable" is read as a mains extension cord. If a USB, Ethernet
  or HDMI cable was meant, say which. This one has a single outlet and is rated 13 A, which is
  plenty for the soldering station, glue gun and chargers.
- **Tape.** The 9-roll masking tape pack is $2.44 a roll; no smaller Scotch pack turned up on
  Amazon. The silver Duck Max 2-pack ([B09WJWTW6J](https://www.amazon.com/dp/B09WJWTW6J),
  $13.58 for 2 × 45 yd) is better value if two rolls are wanted. Gorilla's 35 yd roll was
  $20.07 today, over twice its usual price, so it was skipped.
- **Brushes around aluminum powder.** Of the three, brass is the non-sparking one. Use it, or
  the nylon, inside the atomizer.
- **Y fitting.** The photo shows a Y (PY6-style) push-to-connect union for 6 mm OD tube, the
  same 6×4 mm PE tube the rePowder air and argon lines use. Those lines run at up to 8 bar, so
  pick a fitting rated 10 bar or more, not one of the 8 bar ones. If a true T was meant, the
  same fitting comes as a 6 mm union tee (often sold as PE-6).
- **Files.** Diamond, because the file will also touch the tungsten, which dulls ordinary steel
  files. Aluminum clogs the grit, so brush it out with the brass brush as you go.
- **Hobby knives.** Amazon shows X-ACTO prices only in the cart, so the set's price is an
  estimate. Its page shows other sellers from $19.97 and says they undercut Amazon, and
  WebstaurantStore lists the same set at $27.49. It is sold and shipped by Amazon (4.7★,
  5,285 ratings). It comes with one #11 blade, the one that dulls first on 3D prints.
- **Zip ties.** The ANOSON pack has 19,568 ratings (4.6★) and shows 10K+ bought in the past month. If
  10 in ties or a bigger pack are wanted, the ALBO 800-pack (4, 6, 8, 10 and 12 in,
  [B096MZWR8N](https://www.amazon.com/dp/B096MZWR8N)) is $15.99, but has only 620 ratings.
- **Heat shrink.** 2:1 means each tube shrinks to half its diameter, so pick a size just bigger
  than the splice. The kit has 23,098 ratings (4.6★). It is not adhesive-lined; for a joint that
  must be sealed against water, buy 3:1 adhesive-lined tubing instead.
- **Heat shrink needs a heat gun.** Nothing on Orders 1–4 is one: the Hakko is an iron only, and
  the glue gun only melts glue sticks. A lighter or the side of the iron will shrink tubing, but
  unevenly, and a flame scorches it. If the lab has no heat gun, add the Wagner HT400. It is
  ETL-listed, and its stand holds it for hands-free shrinking.
- **Shipping on Order 5.** The zip ties and heat shrink ship from Amazon and come to $13.68.
  Amazon's free shipping for accounts without Prime starts at $35, which they only reach with the
  heat gun. The cutters ship free from their own seller and don't count toward the $35.
- **Flush cutters.** The Hakko CHP-170 is the cutter in brandonmunk's photo and a common pick for
  3D-print supports, since the flat back of the jaw cuts flush with the part. On 2026-12-03
  Amazon had no offer of its own, only other sellers: Concorde Electronics at $14.99 or
  TEquipment at $14.98, both with free delivery, or Radwell at $6.41 plus $9.90 delivery. Amazon
  puts its typical price at $12.12 (the median over 90 days), so check at checkout whether Amazon
  sells it again. Cut plastic and copper wire only, up to the 1.3 mm marked on the handle. Steel
  wire nicks the blades.

## Delivery status

From jss265's count on 2026-12-01
([comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/323#issuecomment-7329020969)): an
item with a number next to it had arrived, and one without was still on its way. Ask jss265
where something was put. Items are matched to the orders above by name, and what was actually
ordered may differ.

| Item, as on the count | Received | Order above | Status |
| --- | ---: | :---: | --- |
| Soldering iron | 1 | 1 | Arrived |
| Solder | 3 | 1 | Arrived |
| Insert tips (kit) | 1 | 1 | Arrived |
| Threaded inserts M2–M5 | 1 | 1 | Arrived |
| Metric bolts M2–M4 | | 1 | On its way |
| Combination wrench set | 1 | 1 | Arrived |
| 3 brushes | | 1 | On its way |
| Sharpies | 12 | 1 | Arrived |
| Scraper | 1 | 1 | Arrived |
| Diamond needle file set | | 1 | On its way |
| Tape measures | 2 | 1 | Arrived |
| Pneumatic Y connectors | | 1 | On its way |
| Glue gun | 1 | 1 | Arrived |
| Glue gun sticks | full bag | 1 | Arrived |
| Long-nose pliers | 1 | 1 | Arrived |
| Multimeter | | 1 | On its way |
| Masking tape | 9 | 1 | Arrived |
| Duct tape | 1 | 1 | Arrived |
| Extension cord | | 1 | On its way |
| Box cutters | 4 | 1 | Arrived |
| Groove-joint pliers | 1 | 4 | Arrived |
| Drill | | 2 | On its way |
| Drill bit set (tools) | | 3 (driver bits) | On its way |
| Drill bit set (drill bits) | | 2 | On its way |

- **Box cutters.** The count has 4 box cutters and no X-ACTO set, so the razor-blade request
  seems to have been ordered as box cutters.
- **Insert tips.** The Hakko on Order 1 was a placeholder, and the ruthex insert tips fit T18 and
  900M irons. If the iron that arrived isn't one of those, check that the tips fit it before the
  first insert job, and record the iron's model here.

## Receipts

Orders 1–4 went in as these three ME orders on 2026-11-04, and Sterling approved them. jss265
confirmed that between them they cover every item asked for up to then. The ME order pages need
a BYU login, so which vendor and product is on which order isn't recorded here yet, and they may
differ from the picks above. For what has arrived, see [Delivery status](#delivery-status).

| Date ordered | Vendor | Order # | Items | Total | Receipt | Received |
| --- | --- | --- | --- | ---: | --- | --- |
| 2026-11-04 | | ME [13641](https://meorders.byu.edu/order/13641) | | | | |
| 2026-11-04 | | ME [13642](https://meorders.byu.edu/order/13642) | | | | |
| 2026-11-04 | | ME [13643](https://meorders.byu.edu/order/13643) | | | | |
