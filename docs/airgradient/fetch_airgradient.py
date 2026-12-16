"""Download every AirGradient monitor's full record from the AirGradient public API.

    AIRGRADIENT_API_KEY=... python fetch_airgradient.py airgradient_full_record.csv

The token is the place's API token ("Vertical Cloud Lab @ BYU"). The script asks the API which
monitors (locations) the place has, finds each one's first day from the daily averages, and then
walks `/measures/past` 10 days at a time (the API's limit) up to now.

What the API keeps, as of 2026-11-29:
- `/measures/past` returns 5-minute averages for roughly the last 150 days and hourly averages
  before that. On 2026-11-29 the 5-minute data began at 2026-07-02 03:05 UTC, so the Jul 4-5
  fireworks night is still at 5-minute resolution, but only for a few more days.
- `/measures/raw` (about one reading a minute) goes back only about a week, so it isn't used here.
- Each bucket's timestamp is its start, in UTC.

Only read-only GET endpoints are called. The monitor's serial number (its MAC address) and its
coordinates are dropped before saving. The token goes in the query string, so errors report the
path only, never the URL.
"""
import datetime as dt
import os
import sys

import pandas as pd
import requests

API = "https://api.airgradient.com/public/api/v1"
KEEP = ["locationName", "timestamp", "bucket_min", "datapoints", "pm01", "pm02", "pm02_corrected", "pm10",
        "pm003Count", "atmp", "rhum", "rco2", "tvocIndex", "noxIndex"]
# Left out: the *_corrected copies of pm10, atmp, rhum and rco2 (equal to the raw values in 99.99 % of
# rows), and model and firmwareVersion (the same value on every row, so they carry no history).


def get(path, **params):
    r = requests.get(f"{API}{path}", params={"token": os.environ["AIRGRADIENT_API_KEY"], **params}, timeout=300)
    if r.status_code == 404:  # a window with no uploads
        return []
    if not r.ok:
        raise RuntimeError(f"AirGradient {path} returned HTTP {r.status_code}")
    return r.json()


def stamp(t):
    return t.strftime("%Y%m%dT%H%M%SZ")


def fetch_location(loc_id, now):
    daily = get(f"/locations/{loc_id}/measures/past/360d")
    first = min(pd.Timestamp(d["timestamp"]) for d in daily) - pd.Timedelta(days=1)
    t, rows = first.to_pydatetime(), []
    while t < now:
        to = min(t + dt.timedelta(days=10), now)
        got = get(f"/locations/{loc_id}/measures/past", **{"from": stamp(t), "to": stamp(to)})
        print(f"  {loc_id} {t:%Y-%m-%d} to {to:%Y-%m-%d}: {len(got)} buckets", flush=True)
        rows += got
        t = to
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df = df.drop_duplicates("timestamp").sort_values("timestamp")
    # 5 or 60, from the spacing to the next bucket (the API mixes both in one series)
    step = df["timestamp"].diff().shift(-1).dt.total_seconds().div(60)
    df["bucket_min"] = step.where(step.isin([5, 60])).bfill().ffill().astype(int)
    return df


def main(out):
    now = dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0)
    locations = get("/locations/measures/current")
    print(f"{len(locations)} monitor(s):", [(l["locationId"], l["locationName"], l.get("model")) for l in locations])
    frames = [fetch_location(l["locationId"], now) for l in locations]
    df = pd.concat(frames)
    df = df[[c for c in KEEP if c in df.columns]]
    df.to_csv(out, index=False, date_format="%Y-%m-%dT%H:%M:%SZ")
    for loc, g in df.groupby("locationName"):
        print(f"{loc}: {len(g)} rows, {g.timestamp.min()} to {g.timestamp.max()} -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
