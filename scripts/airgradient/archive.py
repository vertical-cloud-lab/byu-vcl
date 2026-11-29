#!/usr/bin/env python3
"""Archive every AirGradient reading the API still serves, before AirGradient deletes it.

    AIRGRADIENT_API_KEY=... python scripts/airgradient/archive.py              # append to data/airgradient/
    AIRGRADIENT_API_KEY=... python scripts/airgradient/archive.py --dry-run    # fetch and count, write nothing

The token is the place's API token ("Vertical Cloud Lab @ BYU"). Only read-only GET endpoints are
called, so running this changes nothing on the AirGradient side.

Writes data/airgradient/<monitor>/<resolution>/YYYY-MM.csv, one file per UTC month:

    resolution  endpoint                                         rows
    raw         /locations/{id}/measures/raw?from=&to=           every reading (about one a minute)
    5min        /locations/{id}/measures/past?from=&to=          the 5-minute buckets
    hourly      /locations/{id}/measures/past?from=&to=          the 60-minute buckets
    15min       /locations/{id}/measures/buckets/15              15-minute buckets (7 fields only)
    30min       /locations/{id}/measures/buckets/30              30-minute buckets (7 fields only)
    daily       /locations/{id}/measures/past/360d               UTC days

`/measures/past` serves 5-minute buckets for the last 150 days and 60-minute buckets before that, mixed
in one response; this splits them. Columns are the API's own field names, in the API's order, with the
time field first and a `fetched_at` column (UTC, when this run fetched the row) last. Timestamps are the
API's strings, unchanged: ISO 8601 in UTC, each bucket's start. `serialno` (the monitor's MAC address)
is dropped because the AirGradient ingest endpoint accepts uploads for any serial number, so publishing
it would let anyone post fake readings for the monitor. `latitude` and `longitude` are dropped too
(they are empty for this monitor today).

Safe to re-run: for each monitor and resolution, only rows newer than the newest row already archived
are kept, and only buckets that have closed. New rows are appended to the newest month file or start a
new one, so an older month is never rewritten. The one exception is a column the API starts returning
mid-month: the newest month file is then rewritten with the wider header, its existing values unchanged.
A file over 20 MB is not split; gzip it by hand (`gzip YYYY-MM.csv`) and the script appends to the .gz.
"""
import argparse
import csv
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.airgradient.com/public/api/v1"
OUT = Path(__file__).resolve().parents[2] / "data" / "airgradient"
DROP = {"serialno", "latitude", "longitude"}
UTC = dt.timezone.utc
# resolution -> (time field, bucket length in minutes; None for single readings)
RESOLUTIONS = {
    "raw": ("timestamp", None),
    "5min": ("timestamp", 5),
    "15min": ("date", 15),
    "30min": ("date", 30),
    "hourly": ("timestamp", 60),
    "daily": ("timestamp", 1440),
}
RAW_LOOKBACK = dt.timedelta(days=30)  # the API kept about 11 days of raw readings on 2026-11-29
SETTLE = dt.timedelta(minutes=5)  # leave readings and buckets this recent for the next run


def get(path, **params):
    """GET an API path. Returns the parsed JSON, or [] for 404 (the API's 'no data in this window')."""
    query = urllib.parse.urlencode({"token": os.environ["AIRGRADIENT_API_KEY"], **params})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{API}{path}?{query}", timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(10 * 2**attempt)
                continue
            # The token is in the query string, so report the path only, never the URL.
            raise RuntimeError(f"AirGradient {path} returned HTTP {e.code}") from None
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(10 * 2**attempt)
                continue
            raise RuntimeError(f"AirGradient {path} failed: {type(e).__name__}") from None
        finally:
            time.sleep(0.3)  # be gentle; the API has no published rate limit


def stamp(t):
    """The API's query format: basic ISO 8601 in UTC."""
    return t.strftime("%Y%m%dT%H%M%SZ")


def parse(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def cell(v):
    if v is None:
        return ""
    if isinstance(v, (list, dict)):
        return json.dumps(v, separators=(",", ":"))
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def slug(name):
    return re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") or "monitor"


# ---- the archive on disk -------------------------------------------------------------------------

def month_files(folder):
    """{'YYYY-MM': path} for the month files in a resolution folder, .csv or .csv.gz."""
    files = {}
    for p in folder.glob("*.csv*"):
        m = re.fullmatch(r"(\d{4}-\d{2})\.csv(\.gz)?", p.name)
        if m:
            files[m.group(1)] = p
    return files


def open_text(path, mode):
    if path.suffix == ".gz":
        return gzip.open(path, mode + "t", newline="", encoding="utf-8")
    return open(path, mode, newline="", encoding="utf-8")


def read_rows(path):
    with open_text(path, "r") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], list(reader)


def newest_archived(folder, time_field):
    """Time of the newest archived row in a resolution folder, or None if it has none."""
    files = month_files(folder)
    for month in sorted(files, reverse=True):
        _, rows = read_rows(files[month])
        if rows:
            return max(parse(r[time_field]) for r in rows)
    return None


def append(folder, time_field, rows, fetched_at):
    """Append rows (all newer than anything archived) to their month files. Returns {month: rows added}."""
    folder.mkdir(parents=True, exist_ok=True)
    columns = [time_field]
    for r in rows:
        columns += [k for k in r if k not in DROP and k not in columns]
    columns.append("fetched_at")
    by_month = {}
    for r in rows:
        by_month.setdefault(r[time_field][:7], []).append(r)
    files = month_files(folder)
    newest = max(files) if files else None
    added = {}
    for month in sorted(by_month):
        new = sorted(by_month[month], key=lambda r: parse(r[time_field]))
        path = files.get(month)
        if path is None:
            if newest and month < newest:
                raise RuntimeError(f"{folder}/{month}: older than the newest month file; refusing to backfill")
            path = folder / f"{month}.csv"
            with open_text(path, "w") as f:
                csv.writer(f).writerow(columns)
            header = columns
        else:
            header, old = read_rows(path)
            missing = [c for c in columns if c not in header]
            if missing:
                if month != newest:
                    raise RuntimeError(f"{path}: new columns {missing} for an older month; refusing to rewrite")
                # The API added a field mid-month: widen the newest file's header, values unchanged.
                header = header[:-1] + missing + header[-1:] if header[-1] == "fetched_at" else header + missing
                with open_text(path, "w") as f:
                    w = csv.DictWriter(f, header)
                    w.writeheader()
                    w.writerows(old)
                print(f"    widened {path.name} with {missing}")
        with open_text(path, "a") as f:
            w = csv.writer(f)
            for r in new:
                w.writerow([fetched_at if c == "fetched_at" else cell(r.get(c)) for c in header])
        added[month] = len(new)
        newest = max(newest or month, month)
    return added


# ---- fetching ------------------------------------------------------------------------------------

def split_past(rows):
    """Split a /measures/past response into 5-minute and 60-minute buckets.

    The API returns 60-minute buckets up to the hour in which its 5-minute retention starts, then
    5-minute buckets, and the two can overlap within that hour (e.g. a 04:00 hourly bucket, then
    04:40, 04:45, ... 5-minute buckets). A bucket off the hour is 5-minute. One on the hour is
    60-minute if it holds more than 6 readings (the monitor sends one a minute), and otherwise
    5-minute only if a neighbour is 5 minutes away.
    """
    rows = sorted(rows, key=lambda r: parse(r["timestamp"]))
    times = [parse(r["timestamp"]) for r in rows]
    five, sixty = [], []
    for i, (r, t) in enumerate(zip(rows, times)):
        if t.minute % 60:
            five.append(r)
        elif float(r.get("datapoints") or 0) > 6:  # the API sends it as a string in some rows
            sixty.append(r)
        else:
            near = [times[j] for j in (i - 1, i + 1) if 0 <= j < len(times)]
            (five if any(abs(n - t) == dt.timedelta(minutes=5) for n in near) else sixty).append(r)
    return five, sixty


def closed(rows, time_field, minutes, now):
    """Drop buckets (or readings) that may still change: anything ending after now - SETTLE."""
    span = dt.timedelta(minutes=minutes or 0)
    return [r for r in rows if parse(r[time_field]) + span <= now - SETTLE]


def walk(path, start, end, step):
    """GET path?from=&to= over [start, end) in windows of `step` (the API's limit)."""
    rows, t = [], start
    while t < end:
        to = min(t + step, end)
        rows += get(path, **{"from": stamp(t), "to": stamp(to)})
        t = to
    return rows


def fetch_monitor(loc_id, folders, now):
    """Fetch every resolution for one monitor, newer than what is archived. Returns {resolution: rows}."""
    have = {res: newest_archived(folders[res], tf) for res, (tf, _) in RESOLUTIONS.items()}
    got = {}

    daily = get(f"/locations/{loc_id}/measures/past/360d")
    got["daily"] = daily
    first_day = min((parse(r["timestamp"]) for r in daily), default=now - dt.timedelta(days=360))

    # /measures/past: from the older of the two archived series' ends (or the first day) to now.
    starts = [have["hourly"], have["5min"]]
    start = min(t for t in starts if t) if all(starts) else first_day - dt.timedelta(days=1)
    past = walk(f"/locations/{loc_id}/measures/past", start, now, dt.timedelta(days=10))
    got["5min"], got["hourly"] = split_past(past)

    start = have["raw"] or now - RAW_LOOKBACK
    got["raw"] = walk(f"/locations/{loc_id}/measures/raw", start, now, dt.timedelta(days=2))

    for minutes in (15, 30):
        got[f"{minutes}min"] = get(f"/locations/{loc_id}/measures/buckets/{minutes}")

    new = {}
    for res, (tf, minutes) in RESOLUTIONS.items():
        rows = {r[tf]: r for r in closed(got[res], tf, minutes, now)}  # de-duplicate by time
        rows = [r for t, r in rows.items() if have[res] is None or parse(t) > have[res]]
        new[res] = sorted(rows, key=lambda r: parse(r[tf]))
    return new


def monitors(out):
    """Every location the token can see, plus any already in the archive (in case one goes quiet)."""
    found = {}
    for m in get("/locations/measures/current") or []:
        found[m["locationId"]] = {k: m.get(k) for k in ("locationId", "locationName", "locationType", "model")}
    for meta in out.glob("*/location.json"):
        info = json.loads(meta.read_text())
        found.setdefault(info["locationId"], info)
        found[info["locationId"]]["folder"] = meta.parent.name
    for info in found.values():
        info.setdefault("folder", slug(info["locationName"]))
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=OUT, help="archive root (default: data/airgradient)")
    ap.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    args = ap.parse_args()
    if not os.environ.get("AIRGRADIENT_API_KEY"):
        sys.exit("AIRGRADIENT_API_KEY is not set")

    now = dt.datetime.now(UTC).replace(microsecond=0)
    fetched_at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    place = get("/place") or {}
    print(f"place: {place.get('name')} ({place.get('timezoneId')}); run at {fetched_at}")
    for loc_id, info in sorted(monitors(args.out).items()):
        base = args.out / info["folder"]
        print(f"monitor {loc_id} {info['locationName']!r} -> {base}")
        folders = {res: base / res for res in RESOLUTIONS}
        new = fetch_monitor(loc_id, folders, now)
        for res, rows in new.items():
            span = f"{rows[0][RESOLUTIONS[res][0]]} .. {rows[-1][RESOLUTIONS[res][0]]}" if rows else ""
            print(f"  {res:6s} {len(rows):6d} new rows {span}")
            if rows and not args.dry_run:
                for month, n in append(folders[res], RESOLUTIONS[res][0], rows, fetched_at).items():
                    print(f"           {month}: +{n}")
        if not args.dry_run:
            meta = {k: info.get(k) for k in ("locationId", "locationName", "locationType", "model")}
            base.mkdir(parents=True, exist_ok=True)
            (base / "location.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
