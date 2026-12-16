# AirGradient archive

Every reading the AirGradient API still served on 29 Nov 2026, at every resolution it serves, kept here because
AirGradient deletes the finer resolutions as they age ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)).
The lab's AirGradient account ("Vertical Cloud Lab @ BYU", time zone America/Denver) has one monitor: **CB 154**, an
indoor AirGradient ONE (model `I-9PSL-DE`, firmware 3.7.1, location ID 184200). It was installed on 5 Feb 2026 and
has been inside the atomizer enclosure since 29 Sep. The API key sees no other monitor.

Made by [`scripts/airgradient/archive.py`](../../scripts/airgradient/archive.py), fetched 2026-11-29 04:40 UTC.
Figures and the analysis for the MRS talk are in [`docs/airgradient/`](../../docs/airgradient/).

## What is here

`data/airgradient/<monitor>/<resolution>/YYYY-MM.csv`, one file per UTC month. Times are UTC and are each bucket's start.

| Monitor | Resolution | Endpoint | From (UTC) | To (UTC) | Rows | Files |
| --- | --- | --- | --- | --- | ---: | ---: |
| CB 154 | `raw` (one reading a minute) | `/measures/raw` | 2026-11-18 04:43:29 | 2026-11-29 04:35:31 | 15,826 | 1 |
| CB 154 | `5min` | `/measures/past` | 2026-07-02 04:45 | 2026-11-29 04:30 | 32,782 | 5 |
| CB 154 | `15min` | `/measures/buckets/15` | 2026-11-27 04:45 | 2026-11-29 04:15 | 191 | 1 |
| CB 154 | `30min` | `/measures/buckets/30` | 2026-11-27 05:00 | 2026-11-29 04:00 | 95 | 1 |
| CB 154 | `hourly` | `/measures/past` | 2026-02-05 20:00 | 2026-07-02 04:00 | 3,512 | 6 |
| CB 154 | `daily` | `/measures/past/360d` | 2026-02-05 | 2026-11-28 | 263 | 10 |

7.6 MB in all. The largest file, the November raw readings, is 2.4 MB, so nothing needed gzip. A full month of raw
readings will be about 6.5 MB.

Two gaps run through every resolution that covers them: the monitor was offline from 2026-08-11 18:00 to
2026-09-11 17:20 UTC (cause unknown) and from 2026-09-24 17:55 to 2026-09-29 21:55 UTC (the lab's network failure).
Apart from those, the 5-minute record has no gap longer than two hours and the hourly record none longer than three.

**The hourly record stops at 2 Jul on purpose.** `/measures/past` serves 5-minute buckets for the last 150 days and
hourly buckets for anything older, mixed in one response. The archive keeps the two as `5min` and `hourly`, so together
they are that endpoint's whole series. Each day, another day of 5-minute data ages out and comes back from the API as
hourly buckets, and each re-run of the script appends it to `hourly`. Until then, the same hours are here at
5-minute resolution, and the last 11 days also as raw readings.

## How long the API keeps each resolution

Observed on 29 Nov 2026 at 04:40 UTC. AirGradient doesn't publish these.

| Resolution | Kept | How I measured it |
| --- | --- | --- |
| Raw readings | About 11 days | The earliest reading was 10 d 23 h 57 min old. Windows from 17 Nov and earlier return 404 |
| 5-minute buckets | 150 days, rolling | The first bucket started 150 days, to within 5 minutes, before the fetch. The [previous run](../../docs/airgradient/README.md), about 1½ hours earlier, saw it start at 03:05 |
| Hourly buckets | Everything since install, so far | `/measures/past` returns them for whatever is older than the 5-minute window |
| Daily buckets | Everything since install, so far | `/measures/past/360d` reaches back 360 days, so 5 Feb 2026 drops out of it around 31 Jan 2027 |
| 15- and 30-minute buckets | 48 hours | `/measures/buckets/15` and `/30` serve only the last 48 h |

So the Jul 4 fireworks night (5-minute buckets from 2026-07-05 05:20 UTC, i.e. 23:20 MDT on Jul 4) would have left the
API around 2 Dec 2026. It is in [`CB-154/5min/2026-07.csv`](CB-154/5min/2026-07.csv): 5.1 µg/m³ at 05:20 and 7.0 at
05:30 UTC, the same values as in [`docs/airgradient/`](../../docs/airgradient/README.md).

## Endpoints and parameters

Base URL `https://api.airgradient.com/public/api/v1`, with `token=<place API token>` on every request. Only GETs are
called; nothing on the AirGradient side changes. Paths below are under `/locations/{locationId}`.

| Endpoint | Parameters | Used for |
| --- | --- | --- |
| `GET /place` | | The place's name and time zone, for the log |
| `GET /locations/measures/current` | | The list of monitors the token can see |
| `GET .../measures/raw` | `from`, `to` (basic ISO 8601 UTC, e.g. `20261127T000000Z`); at most 2 days apart | `raw`. With `from`/`to` it returns every reading in the window, not just 200 |
| `GET .../measures/past` | `from`, `to`; at most 10 days apart | `5min` and `hourly` |
| `GET .../measures/buckets/15`, `/30` | | `15min`, `30min` |
| `GET .../measures/past/360d` | | `daily` |

A 404 means "no data in this window". The [API's own description](https://api.airgradient.com/public/docs/api/v1/)
lists the rest. Not archived, because their data is already here:

- `/measures/buckets/5` (24 h) and `/measures/buckets/60` (7 days). They return the same seven fields as the 15- and
  30-minute buckets, and their periods are in `5min` and `raw` with every field.
- `/measures/past/24h`, `/48h` and `/7d` (hourly) and `/30d` and `/180d` (daily). These are windows on the hourly and
  daily series, and the last 7 days of hourly data are here as raw and 5-minute data until they reach `hourly`.

## Columns

Each file keeps the API's own field names, in the API's order, with the time field first and **`fetched_at`** (UTC,
when the run that saved the row fetched it) last. Values are as the API sent them. Timestamps are its ISO 8601 UTC
strings, e.g. `2026-07-05T05:30:00.000Z`. Empty means the API sent `null`.

| Column | Meaning |
| --- | --- |
| `timestamp` (`date` in `15min` and `30min`) | Reading time, or bucket start |
| `locationId`, `locationName`, `locationType` | 184200, `CB 154`, `indoor` (`locationType` is in `raw` only) |
| `pm01`, `pm02`, `pm10` | Raw PM1, PM2.5 and PM10 from the particle sensor, µg/m³. They read 0 below a few µg/m³ |
| `pm01_corrected`, `pm02_corrected`, `pm10_corrected` | After AirGradient's correction, µg/m³. `pm02_corrected` is what the dashboard shows and what the alarm uses. At these levels it is 0.02 × `pm003Count` |
| `pm003Count` | Particles over 0.3 µm per 100 mL |
| `atmp`, `atmp_corrected` | Temperature, °C |
| `rhum`, `rhum_corrected` | Relative humidity, % |
| `rco2`, `rco2_corrected` | CO₂, ppm |
| `tvocIndex`, `noxIndex` | Sensirion SGP41 indices (100 and 1 are each sensor's own running baseline) |
| `tvoc` | The API's TVOC field, documented as ppb for sensors that give an absolute value. The SGP41 doesn't, and here `tvoc` follows `tvocIndex` (r = 0.86, median ratio 0.95). AirGradient doesn't say what it is for this model |
| `wifi` | Signal strength, dBm (−86 to −50 in the raw readings) |
| `model`, `firmwareVersion` | `I-9PSL-DE` and `3.7.1` in every row that has them |
| `batteryVoltage`, `panelVoltage` | Empty: the monitor runs on mains power |
| `anomalies` | `raw` only. AirGradient's anomaly flags for a reading, as JSON. Empty for every reading so far |
| `datapoints` | Readings in the bucket: 5 (sometimes 4 or 6) for 5-minute, up to 60 hourly, up to 1,440 daily |
| `pm02`, `heatIndex` in `15min` and `30min` | These buckets have seven fields only. `pm02` is the raw PM2.5 (it equals the mean of the raw readings' `pm02`), and `heatIndex` is °C, rounded |

**Left out:** `serialno`, the monitor's MAC address. AirGradient's upload endpoint accepts readings for any serial
number without a key, so publishing it would let anyone post fake readings to the lab's dashboard. `latitude` and
`longitude` are also dropped; the API sends them empty for this monitor.

**Not served by the API at all:** the SGP41's raw TVOC and NOx signals (`tvocRaw`, `noxRaw`), which only the monitor's
local API on the lab network gives, and the alarm settings. There is no status field beyond `wifi`, `model`,
`firmwareVersion`, `anomalies` and `datapoints`.

## Re-running

```bash
AIRGRADIENT_API_KEY=... python scripts/airgradient/archive.py            # appends to data/airgradient/
AIRGRADIENT_API_KEY=... python scripts/airgradient/archive.py --dry-run  # fetches and counts, writes nothing
```

The script needs only Python's standard library and takes about a minute. Re-running is safe:

- For each monitor and resolution it finds the newest archived row and keeps only newer rows, and only buckets that
  have closed (anything ending in the last 5 minutes waits for the next run). Re-running at once adds nothing but the
  readings taken in between.
- New rows go at the end of the newest month file, or start a new one. Older months are never opened for writing.
  The one exception is a field the API starts sending mid-month: then the newest month's file gets the wider header
  and its existing values are left as they were.
- A month file over 20 MB isn't split automatically. Run `gzip YYYY-MM.csv` and the script will append to the `.gz`.
- Any monitor added to the account later gets its own folder. A monitor is matched to its folder by the location ID
  in `location.json`, so renaming it in the dashboard doesn't start a new folder.

**How often it has to run.** Raw readings are lost if a gap between runs is longer than about 11 days, and the 15- and
30-minute buckets if it is longer than 2 days. Daily runs keep everything. A scheduled workflow for that is in
[`docs/airgradient/archive-workflow.yml.txt`](../../docs/airgradient/archive-workflow.yml.txt). The Claude app can't
add workflows, so a person has to install it.

## Reading the data

```python
import glob
import pandas as pd

files = sorted(glob.glob("data/airgradient/CB-154/5min/*.csv"))
df = pd.concat(pd.read_csv(f, parse_dates=["timestamp"]) for f in files)
df["local"] = df["timestamp"].dt.tz_convert("America/Denver")
```
