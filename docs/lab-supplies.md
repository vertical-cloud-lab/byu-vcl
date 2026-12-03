# Lab supplies: wishlist, orders and receipts

**The list is in MongoDB, not in this file** (since 2026-12-03,
[#502](https://github.com/vertical-cloud-lab/byu-vcl/pull/502)). Requests, orders and deliveries
come in from many issues and PRs, and a file that each of them edits on its own branch kept
colliding: #323 merged while requests were still being posted, and #502 had to pick them up. In
the database, each item is one document that any thread can add or change without a branch or a
merge, and every change is logged with who asked for it and where.

**To see or change the list, ask `@claude` in any issue or PR**, for example "what's still on its
way?", "the multimeter came in, it's in the top drawer", "add a second heat-shrink kit" or "put
together the next ME order". Claude runs [`supplies/supplies.py`](../supplies/supplies.py) and
posts the result. Don't edit this file or open a PR to change an item.

## Where the list lives

| | |
| --- | --- |
| Items | `digital-wetlab.lab-supplies` on the `alloy` Atlas cluster: one document per item, keyed by a short id such as `flush-cutters` |
| History | `digital-wetlab.lab-supplies-log`: one document per change, with the fields before and after, the time, the GitHub login of whoever asked for it and a link to where they asked |
| Tool | [`supplies/supplies.py`](../supplies/supplies.py). Needs `pip install pymongo` and `MONGODB_URI`, which `@claude` runs already have |
| First items | [`supplies/seed-2026-12-03.json`](../supplies/seed-2026-12-03.json), loaded on 2026-12-03: the order tables from #323 and jss265's 2026-12-01 delivery count, as 26 items. It only records where the list started, so don't edit it to change the list |

Anyone whose Atlas login is invited to the `byu-vcl` project can also browse the collections in
Atlas, but changes made there skip the log.

## Using `supplies.py`

```bash
python supplies/supplies.py show                        # everything, as markdown tables
python supplies/supplies.py show --status requested     # the next ME order: one table per vendor, with totals
python supplies/supplies.py show multimeter             # every field and note of one item
python supplies/supplies.py show --notes                # everything, plus every item's notes
python supplies/supplies.py set multimeter status=arrived received=1 received_on=2026-12-04 \
    "location=top drawer" --by jss265 --source <URL of the comment>
python supplies/supplies.py add heat-shrink-2 --item "Heat-shrink tubing" --vendor Amazon ... \
    --by jss265 --source <URL of the comment>
python supplies/supplies.py log multimeter              # who changed what, and where they asked
python supplies/supplies.py show --format csv > lab-supplies.csv   # for a spreadsheet
```

An item's status is `requested` (asked for, not ordered yet), `suggested` (nobody asked),
`ordered`, `arrived` or `cancelled`. Each change touches only the fields it names, so two threads
updating the same item at once both land. Every write needs `--by`, the login of the person who
asked (not the bot's), and `--source`, the URL of their comment, so the log always points back to
the request.

Prices are what the product page showed on the item's `price_checked` date. Amazon items are sold
or shipped by Amazon unless the description says otherwise. An estimate or a range goes in
`price_note`, which is shown instead of `unit_cost`; totals add up `unit_cost` and list the items
without one as unpriced. All prices drift, so check at checkout.

## Making an ME order

`show --status requested` prints one table per vendor in the ME purchase form's columns, with a
total, so each table is one ME order. Each item's `purpose` is what goes in the form's Purpose.
Once the order is in, record it on each of its items with
`set <id> status=ordered me_order=<number> ordered_on=<YYYY-MM-DD>`. The order's page is
`https://meorders.byu.edu/order/<number>` (BYU login).

Fields that are the same on every order:

| Field | Value |
| --- | --- |
| Project Name/Course Number | Vertical Cloud Lab (*confirm the name/account the lab uses on ME orders*) |
| Purpose | From the items' `purpose` |
| Physical Location(s) | *Lab room number: fill in* |
| Is this expense food? | No |

## Keeping the cluster awake

`alloy` is a free Atlas cluster, and Atlas pauses a free cluster after 30 days without a
connection. A paused cluster refuses every connection, and even its `mongodb+srv` name stops
resolving, so `supplies.py` fails with `The DNS query name does not exist`. Only someone with
access to the Atlas project can resume it: project `byu-vcl`, Clusters, then *Resume*. It was
found paused on 2026-12-03 and resumed the same day.

[`supplies/mongodb-keepalive.yml`](../supplies/mongodb-keepalive.yml) connects once a week so that
a quiet month doesn't pause it again. The Claude app can't write workflow files, so a person has
to copy it to `.github/workflows/` and commit it. It runs `supplies.py` from `main`, so it only
works once #502 is merged.

## Where it started

The list began in [#323](https://github.com/vertical-cloud-lab/byu-vcl/pull/323) on 2026-11-04,
as order tables in this file, one ME purchase request per online vendor. Orders 1–4 went in on
2026-11-04 as ME orders [13641](https://meorders.byu.edu/order/13641),
[13642](https://meorders.byu.edu/order/13642) and [13643](https://meorders.byu.edu/order/13643),
and Sterling approved them (gage-erickson on
[#309](https://github.com/vertical-cloud-lab/byu-vcl/issues/309#issuecomment-7050332591)). jss265
confirmed that between them they cover every item asked for up to then. Which item is on which
order isn't recorded, so those items have `me_order` "one of 13641–13643". The reasoning behind
the drill and bits is in [lab-drill-and-bits.md](lab-drill-and-bits.md).

The last version of this file with the order tables, the notes on each pick and the 2026-12-01
delivery count is
[at 41ee317](https://github.com/vertical-cloud-lab/byu-vcl/blob/41ee317/docs/lab-supplies.md).
The notes that still matter are now on the items, as their `notes`.
