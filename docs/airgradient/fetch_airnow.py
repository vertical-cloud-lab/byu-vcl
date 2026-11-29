"""Hourly PM2.5 and PM10 from the regulatory monitors in Utah County, from AirNow's public files.

    python fetch_airnow.py hourly 2026-07-01T06Z 2026-07-09T06Z airnow_utah_county_hourly.csv
    python fetch_airnow.py daily 2026-02-05 2026-11-29 airnow_utah_county_daily.csv

AirNow publishes one file per hour for every monitor it carries, with no API key:
https://files.airnowtech.org/airnow/YYYY/YYYYMMDD/HourlyData_YYYYMMDDHH.dat
Per AirNow's Hourly Data File fact sheet, "the date and hour specification in the filename and
within the file is in GMT and marks the beginning of the measurement period". The daily files
(https://files.airnowtech.org/airnow/YYYY/YYYYMMDD/daily_data_v2.dat) hold each site's 24-hour
average for that local calendar day. The values are preliminary (not yet validated by Utah DAQ
or EPA).

Utah County's PM monitors in AirNow are Lindon (AQS 49-049-4001, about 13 km NNW of the Clyde
Building) and Spanish Fork (49-049-5010, about 16 km SE). There is no Provo site in AirNow.
"""
import datetime as dt
import io
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

URL = "https://files.airnowtech.org/airnow/{t:%Y}/{t:%Y%m%d}/HourlyData_{t:%Y%m%d%H}.dat"
DAILY_URL = "https://files.airnowtech.org/airnow/{t:%Y}/{t:%Y%m%d}/daily_data_v2.dat"
COLS = ["date", "time", "aqsid", "site", "gmt_offset", "parameter", "units", "value", "agency"]
DAILY_COLS = ["date", "aqsid", "site", "parameter", "units", "value", "hours", "agency", "aqi", "category",
              "lat", "lon", "full_aqsid"]
SITES = {"490494001": "Lindon", "490495010": "Spanish Fork"}
PARAMS = ["PM2.5", "PM10"]


def daily_one(day):
    r = requests.get(DAILY_URL.format(t=day), timeout=120)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), sep="|", names=DAILY_COLS, dtype={"aqsid": str}, encoding_errors="replace")
    df = df[df.aqsid.isin(SITES) & df.parameter.isin(["PM2.5-24hr", "PM10-24hr"])]
    return df.assign(local_date=day.date())


def daily(start, end, out):
    days = pd.date_range(start, end, freq="D", inclusive="left")
    with ThreadPoolExecutor(8) as pool:
        frames = [f for f in pool.map(daily_one, days) if f is not None]
    df = pd.concat(frames)
    df = df.pivot_table(index=["local_date", "aqsid", "site"], columns="parameter", values="value").reset_index()
    df.columns.name = None
    df = df.rename(columns={"PM2.5-24hr": "pm25_24h_ugm3", "PM10-24hr": "pm10_24h_ugm3"})
    df.to_csv(out, index=False)
    print(f"{len(df)} site-days, {df.local_date.min()} to {df.local_date.max()} -> {out}")


def hourly(start, end, out):
    t = dt.datetime.fromisoformat(start.replace("Z", "+00:00"))
    end = dt.datetime.fromisoformat(end.replace("Z", "+00:00"))
    frames = []
    while t < end:
        r = requests.get(URL.format(t=t), timeout=120)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text), sep="|", names=COLS, dtype={"aqsid": str}, encoding_errors="replace")
        df = df[df.aqsid.isin(SITES) & df.parameter.isin(PARAMS)]
        frames.append(df.assign(hour_start_utc=t))
        print(f"{t:%Y-%m-%d %H}Z: {len(df)} rows", flush=True)
        t += dt.timedelta(hours=1)
    df = pd.concat(frames)
    df = df.pivot_table(index=["hour_start_utc", "aqsid", "site"], columns="parameter", values="value").reset_index()
    df.columns.name = None
    df = df.rename(columns={"PM2.5": "pm25_ugm3", "PM10": "pm10_ugm3"})
    df.to_csv(out, index=False, date_format="%Y-%m-%dT%H:%M:%SZ")
    print(f"{len(df)} site-hours -> {out}")


if __name__ == "__main__":
    {"hourly": hourly, "daily": daily}[sys.argv[1]](*sys.argv[2:5])
