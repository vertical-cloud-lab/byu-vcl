#!/usr/bin/env python3
"""The lab's tools and supplies list, kept in MongoDB instead of a file.

Requests, orders and deliveries come in from many issues and PRs, so the list
lives in a database rather than in a markdown file that every thread edits on
its own branch. Each item is one document in `<db>.lab-supplies`, so any thread
can add or change an item without a branch or a merge. Every change is also
written to `<db>.lab-supplies-log`, with the GitHub login of whoever asked for
it, the time, and a link to the comment that asked.

    pip install pymongo
    python supplies/supplies.py show                      # the whole list, as markdown tables
    python supplies/supplies.py show --status requested   # or ordered, arrived, ... (repeatable)
    python supplies/supplies.py show --vendor Amazon
    python supplies/supplies.py show flush-cutters        # every field of one item
    python supplies/supplies.py show --format csv > lab-supplies.csv
    python supplies/supplies.py add zip-ties --item "Zip ties" --vendor Amazon \\
        --description "ANOSON zip ties, 400-pack" --link https://www.amazon.com/dp/B0C2Z4L3S6 \\
        --unit-cost 6.69 --qty 1 --asked-by jss265 --asked-in <URL of the request> \\
        --purpose "General lab wiring" --by jss265 --source <URL of the request>
    python supplies/supplies.py set multimeter status=arrived received=1 received_on=2026-12-04 \\
        --by jss265 --source <URL of the comment>
    python supplies/supplies.py set solder "notes+=Down to one spool" --by ... --source ...
    python supplies/supplies.py log [ITEM]                # changes, newest first
    python supplies/supplies.py ping                      # connect and count; keeps Atlas awake

`set` takes field=value (an empty value clears the field) or, for the list
fields asked_by and notes, field+=value to add to the list. Every write needs
--by (the GitHub login of the person who asked for the change, not the bot's)
and --source (the URL of the comment or issue that asked).

The connection string is read from $MONGODB_URI and never printed. The
database is $SUPPLIES_DB, else $MONGODB_DATABASE, else digital-wetlab. Error
messages have the cluster's host names removed, since an Action's log is public.
"""

import argparse
import csv
import json
import os
import re
import sys
import traceback
from datetime import date, datetime, timezone

ITEMS = "lab-supplies"
LOG = "lab-supplies-log"
STATUSES = ("requested", "suggested", "ordered", "arrived", "cancelled")

# Field name -> kind. Kinds: text, money (USD, 2 dp), int, date (YYYY-MM-DD),
# status (one of STATUSES), list (of strings).
FIELDS = {
    "item": "text",            # short name, e.g. "Multimeter"
    "description": "text",     # what to buy, as it goes on the ME form
    "vendor": "text",          # merchant name on the ME form
    "link": "text",            # product page
    "unit_cost": "money",      # used for totals; leave empty if only a range is known
    "price_note": "text",      # shown instead of unit_cost, e.g. "~$27–38"
    "price_checked": "date",   # when the price was read
    "qty": "int",
    "asked_by": "list",        # GitHub logins
    "asked_in": "text",        # URL of the request
    "purpose": "text",         # for the ME form's Purpose field
    "status": "status",
    "me_order": "text",        # ME order number(s)
    "ordered_on": "date",
    "received": "text",        # what arrived, e.g. "3 spools"
    "received_on": "date",
    "location": "text",        # where it is kept in the lab
    "notes": "list",           # one entry per note
}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")


def die(msg):
    sys.exit(f"supplies.py: {msg}")


def scrub(text):
    text = re.sub(r"mongodb(\+srv)?://\S+", "<connection string>", text)
    return re.sub(r"[\w.-]+\.mongodb\.net", "<atlas host>", text)


def excepthook(kind, err, tb):
    text = scrub("".join(traceback.format_exception(kind, err, tb)))
    if "DNS query name does not exist" in text or "NXDOMAIN" in text:
        text += ("\nThe cluster's name doesn't resolve. Atlas pauses a free cluster after 30 days\n"
                 "with no connections, and a paused cluster looks exactly like this. Someone with\n"
                 "access to the Atlas project has to resume it (Clusters -> Resume).\n")
    sys.stderr.write(text)


sys.excepthook = excepthook


def parse_value(field, raw):
    """Text from the command line -> the stored value for that field."""
    kind = FIELDS[field]
    raw = raw.strip()
    if raw == "":
        return [] if kind == "list" else None
    try:
        if kind == "money":
            return round(float(raw.lstrip("$").replace(",", "")), 2)
        if kind == "int":
            return int(raw)
        if kind == "date":
            return date.fromisoformat(raw).isoformat()
    except ValueError:
        die(f"{field}: {raw!r} is not a valid {kind}" + (" (use YYYY-MM-DD)" if kind == "date" else ""))
    if kind == "status" and raw not in STATUSES:
        die(f"status must be one of {', '.join(STATUSES)}, not {raw!r}")
    if kind == "list":
        return [raw] if field == "notes" else [s.strip() for s in raw.split(",") if s.strip()]
    return raw


def check(doc):
    """Raise if a stored-to-be document has an unknown field or a value of the wrong kind."""
    if not SLUG.fullmatch(str(doc.get("_id", ""))):
        die(f"item id {doc.get('_id')!r} must be lowercase letters, digits and hyphens")
    if not doc.get("item"):
        die(f"{doc['_id']}: 'item' (a short name) is required")
    for k, v in doc.items():
        if k in ("_id", "updated_at", "updated_by", "source", "run"):
            continue
        if k not in FIELDS:
            die(f"{doc['_id']}: unknown field {k!r}")
        kind = FIELDS[k]
        ok = (v is None or
              (kind == "list" and isinstance(v, list) and all(isinstance(s, str) for s in v)) or
              (kind == "money" and isinstance(v, (int, float)) and not isinstance(v, bool)) or
              (kind == "int" and isinstance(v, int) and not isinstance(v, bool)) or
              (kind in ("text", "date", "status") and isinstance(v, str)))
        if kind == "date" and ok and v is not None:
            ok = date.fromisoformat(v).isoformat() == v
        if kind == "status" and v is not None:
            ok = v in STATUSES
        if not ok:
            die(f"{doc['_id']}: {k} = {v!r} is not a valid {kind}")


def stamp(args):
    """Who and where, stored on the item and on its log entry."""
    if not re.fullmatch(r"https?://\S+", args.source or ""):
        die("--source must be the URL of the comment or issue that asked for this change")
    if not re.fullmatch(r"[A-Za-z0-9-]+", args.by or ""):
        die("--by must be a GitHub login: the person who asked, not the bot")
    run = None
    if os.environ.get("GITHUB_RUN_ID"):
        run = "{}/{}/actions/runs/{}".format(os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
                                             os.environ.get("GITHUB_REPOSITORY", ""), os.environ["GITHUB_RUN_ID"])
    return {"updated_at": datetime.now(timezone.utc).replace(microsecond=0),
            "updated_by": args.by, "source": args.source, "run": run}


def connect():
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        die("MONGODB_URI is not set")
    try:
        from pymongo import MongoClient
    except ImportError:
        die("needs pymongo: pip install pymongo")
    client = MongoClient(uri, serverSelectionTimeoutMS=20000, appname="lab-supplies")
    return client[os.environ.get("SUPPLIES_DB") or os.environ.get("MONGODB_DATABASE") or "digital-wetlab"]


# ---- writes ---------------------------------------------------------------

def cmd_add(db, args):
    doc = {"_id": args.id}
    for f in FIELDS:
        raw = getattr(args, f)
        if raw is None:
            continue
        if f == "notes":
            doc[f] = [n.strip() for n in raw if n.strip()]
        else:
            doc[f] = parse_value(f, raw)
    doc.setdefault("status", "requested")
    check(doc)
    meta = stamp(args)
    from pymongo.errors import DuplicateKeyError
    try:
        db[ITEMS].insert_one({**doc, **meta})
    except DuplicateKeyError:
        die(f"{args.id!r} already exists; change it with `set`, or pick another id")
    db[LOG].insert_one({"at": meta["updated_at"], "item": args.id, "action": "add",
                        "after": {k: v for k, v in doc.items() if k != "_id"}, **_who(meta)})
    print(f"added {args.id}")


def cmd_set(db, args):
    sets, adds = {}, {}
    for change in args.changes:
        m = re.fullmatch(r"([a-z_]+)(\+?=)(.*)", change, re.S)
        if not m:
            die(f"expected field=value or field+=value, got {change!r}")
        field, op, raw = m.groups()
        if field not in FIELDS:
            die(f"unknown field {field!r}; the fields are: {', '.join(FIELDS)}")
        if field in sets or field in adds:
            die(f"{field} is given twice")
        if op == "+=":
            if FIELDS[field] != "list":
                die(f"+= only adds to the list fields ({', '.join(f for f, k in FIELDS.items() if k == 'list')})")
            adds[field] = parse_value(field, raw)
        else:
            sets[field] = parse_value(field, raw)
    if "item" in sets and not sets["item"]:
        die("an item can't have an empty name")
    if not sets and not adds:
        die("nothing to change")
    meta = stamp(args)
    update = {"$set": {**sets, **meta}}
    if "notes" in adds:
        update["$push"] = {"notes": {"$each": adds["notes"]}}
    if "asked_by" in adds:
        update["$addToSet"] = {"asked_by": {"$each": adds["asked_by"]}}
    from pymongo import ReturnDocument
    before = db[ITEMS].find_one_and_update({"_id": args.id}, update, return_document=ReturnDocument.BEFORE)
    if before is None:
        die(f"no item {args.id!r}; `show` lists the ids")
    db[LOG].insert_one({"at": meta["updated_at"], "item": args.id, "action": "set",
                        "before": {f: before.get(f) for f in [*sets, *adds]},
                        "set": sets, "added": adds, **_who(meta)})
    print(f"updated {args.id}: " + ", ".join([*sets, *(f + "+=" for f in adds)]))


def cmd_seed(db, args):
    with open(args.file, encoding="utf-8") as fh:
        docs = json.load(fh)["items"]
    ids = [d.get("_id") for d in docs]
    if len(set(ids)) != len(ids):
        die("the seed file repeats an id")
    for d in docs:
        check(d)
    if db[ITEMS].estimated_document_count():
        die(f"{ITEMS} already has items, so nothing was written. Seeding is for an empty collection")
    meta = stamp(args)
    db[ITEMS].insert_many([{**d, **meta} for d in docs])
    db[LOG].insert_many([{"at": meta["updated_at"], "item": d["_id"], "action": "seed",
                          "after": {k: v for k, v in d.items() if k != "_id"},
                          "seed_file": os.path.basename(args.file), **_who(meta)} for d in docs])
    db[LOG].create_index([("item", 1), ("at", -1)])
    print(f"seeded {len(docs)} items from {os.path.basename(args.file)}")


def _who(meta):
    return {"by": meta["updated_by"], "source": meta["source"], "run": meta["run"]}


# ---- reads ----------------------------------------------------------------

def cell(v):
    if v is None or v == []:
        return ""
    if isinstance(v, list):
        v = ", ".join(v)
    return str(v).replace("|", "\\|").replace("\n", " ")


def price(d):
    if d.get("price_note"):
        return cell(d["price_note"])
    return f"${d['unit_cost']:,.2f}" if d.get("unit_cost") is not None else "?"


def link(d):
    url = d.get("link")
    if not url:
        return ""
    m = re.search(r"amazon\.com/(?:[^/]+/)?dp/([A-Z0-9]{10})", url)
    return f"[{m.group(1) if m else cell(d.get('vendor')) or 'link'}]({url})"


def asked(d):
    who = cell(d.get("asked_by")) or "nobody yet"
    return f"[{who}]({d['asked_in']})" if d.get("asked_in") else who


def table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "| " + " | ".join("---:" if h in ("Unit Cost", "Qty") else "---" for h in header) + " |"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def to_buy(docs):
    """One table per vendor in the ME form's columns, with a total."""
    out = []
    for vendor in sorted({d.get("vendor") or "" for d in docs}):
        group = [d for d in docs if (d.get("vendor") or "") == vendor]
        rows = [[f"`{d['_id']}`", cell(vendor), cell(d.get("description") or d["item"]), link(d),
                 price(d), str(d.get("qty") or ""), asked(d)] for d in group]
        total = sum(d["unit_cost"] * (d.get("qty") or 1) for d in group if d.get("unit_cost") is not None)
        unpriced = sum(1 for d in group if d.get("unit_cost") is None)
        rows.append(["", "", "", "", f"**${total:,.2f}**" + (f" + {unpriced} unpriced" if unpriced else ""), "", ""])
        out.append(f"### {vendor or 'No vendor yet'}\n\n" + table(
            ["ID", "Merchant Name", "Item Description", "Website link", "Unit Cost", "Qty", "Asked for by"], rows))
    return "\n\n".join(out)


def show_markdown(docs, with_notes):
    by_status = {s: [d for d in docs if d.get("status") == s] for s in STATUSES}
    parts = []
    if by_status["requested"]:
        parts.append("## To order\n\n" + to_buy(by_status["requested"]))
    if by_status["suggested"]:
        parts.append("## Suggested, not asked for\n\n" + to_buy(by_status["suggested"]))
    if by_status["ordered"]:
        parts.append("## Ordered, on the way\n\n" + table(
            ["ID", "Item", "Vendor", "ME order", "Ordered", "Asked for by"],
            [[f"`{d['_id']}`", cell(d["item"]), cell(d.get("vendor")), cell(d.get("me_order")),
              cell(d.get("ordered_on")), asked(d)] for d in by_status["ordered"]]))
    if by_status["arrived"]:
        parts.append("## Arrived\n\n" + table(
            ["ID", "Item", "Vendor", "Received", "On", "Where it is"],
            [[f"`{d['_id']}`", cell(d["item"]), cell(d.get("vendor")), cell(d.get("received")),
              cell(d.get("received_on")), cell(d.get("location"))] for d in by_status["arrived"]]))
    if by_status["cancelled"]:
        parts.append("## Cancelled\n\n" + table(
            ["ID", "Item", "Vendor"], [[f"`{d['_id']}`", cell(d["item"]), cell(d.get("vendor"))]
                                       for d in by_status["cancelled"]]))
    if with_notes and any(d.get("notes") for d in docs):
        parts.append("## Notes\n\n" + "\n".join(f"- `{d['_id']}`: {n}" for d in docs for n in d.get("notes") or []))
    return "\n\n".join(parts) or "No items match."


def show_item(d):
    rows = [[f, cell(d.get(f))] for f in FIELDS if f != "notes" and d.get(f) not in (None, [])]
    text = f"### {cell(d['item'])} (`{d['_id']}`)\n\n" + table(["Field", "Value"], rows)
    if d.get("notes"):
        text += "\n\n" + "\n".join(f"- {n}" for n in d["notes"])
    if d.get("updated_at"):
        text += f"\n\nLast changed {d['updated_at']:%Y-%m-%d %H:%M} UTC for {d.get('updated_by')} ({d.get('source')})"
    return text


def cmd_show(db, args):
    q = {}
    if args.ids:
        q["_id"] = {"$in": args.ids}
    if args.status:
        q["status"] = {"$in": args.status}
    if args.vendor:
        q["vendor"] = {"$regex": f"^{re.escape(args.vendor)}$", "$options": "i"}
    docs = sorted(db[ITEMS].find(q), key=lambda d: ((d.get("vendor") or "").lower(), d["item"].lower()))
    if args.ids:
        missing = set(args.ids) - {d["_id"] for d in docs}
        if missing:
            die(f"no item {', '.join(sorted(missing))}")
    if args.format == "json":
        print(json.dumps(docs, indent=1, ensure_ascii=False, default=str))
    elif args.format == "csv":
        w = csv.writer(sys.stdout)
        w.writerow(["id", *FIELDS, "updated_at", "updated_by", "source"])
        for d in docs:
            w.writerow([d["_id"], *(("\n" if f == "notes" else ", ").join(d[f]) if isinstance(d.get(f), list)
                                    else d.get(f) for f in FIELDS),
                        d.get("updated_at"), d.get("updated_by"), d.get("source")])
    elif args.ids:
        print("\n\n".join(show_item(d) for d in docs))
    else:
        print(show_markdown(docs, args.notes))


def summary(e):
    if e["action"] in ("add", "seed"):
        return "added" if e["action"] == "add" else f"seeded from {e.get('seed_file')}"
    parts = [f"{f}: {cell(e['before'].get(f)) or '—'} → {cell(v) or '—'}" for f, v in e.get("set", {}).items()]
    parts += [f"{f} += {cell(v)}" for f, v in e.get("added", {}).items()]
    return "; ".join(parts)


def cmd_log(db, args):
    q = {"item": args.id} if args.id else {}
    rows = [[f"{e['at']:%Y-%m-%d %H:%M}", f"`{e['item']}`", summary(e), cell(e.get("by")),
             f"[link]({e['source']})" if e.get("source") else ""]
            for e in db[LOG].find(q).sort([("at", -1), ("_id", -1)]).limit(args.limit)]
    print(table(["UTC", "Item", "Change", "For", "Asked in"], rows) if rows else "No changes logged.")


def cmd_ping(db, args):
    db.command("ping")
    n = db[ITEMS].count_documents({})
    last = db[LOG].find_one(sort=[("at", -1)])
    print(f"ok: {n} items" + (f", last change {last['at']:%Y-%m-%d %H:%M} UTC" if last else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def writer(p):
        p.add_argument("--by", required=True, help="GitHub login of the person who asked for this change")
        p.add_argument("--source", required=True, help="URL of the comment or issue that asked")

    p = sub.add_parser("show", help="print items")
    p.add_argument("ids", nargs="*", help="item ids; print every field of these")
    p.add_argument("--status", action="append", choices=STATUSES)
    p.add_argument("--vendor")
    p.add_argument("--notes", action="store_true", help="also print every item's notes")
    p.add_argument("--format", choices=("md", "csv", "json"), default="md")

    p = sub.add_parser("add", help="add one item")
    p.add_argument("id", help="short id, e.g. flush-cutters")
    for f in FIELDS:
        p.add_argument("--" + f.replace("_", "-"), dest=f, action="append" if f == "notes" else "store",
                       help="repeat to add several notes" if f == "notes" else None)
    writer(p)

    p = sub.add_parser("set", help="change fields of one item")
    p.add_argument("id")
    p.add_argument("changes", nargs="+", metavar="field=value")
    writer(p)

    p = sub.add_parser("log", help="change history, newest first")
    p.add_argument("id", nargs="?")
    p.add_argument("--limit", type=int, default=50)

    p = sub.add_parser("seed", help="load the first items into an empty collection")
    p.add_argument("file")
    writer(p)

    sub.add_parser("ping", help="connect and count the items")

    args = ap.parse_args()
    if args.cmd == "add" and not SLUG.fullmatch(args.id):
        die(f"item id {args.id!r} must be lowercase letters, digits and hyphens")
    db = connect()
    {"show": cmd_show, "add": cmd_add, "set": cmd_set, "log": cmd_log,
     "seed": cmd_seed, "ping": cmd_ping}[args.cmd](db, args)


if __name__ == "__main__":
    main()
