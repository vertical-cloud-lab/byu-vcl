# The lab's AirGradient record, Feb–Nov 2026

For Sterling's MRS talk ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)). The lab's AirGradient
account ("Vertical Cloud Lab @ BYU") has **one monitor**: an AirGradient ONE (I-9PSL-DE) named CB 154. It was
installed on 5 Feb 2026 (first reading about 13:45 MST) and has been inside the atomizer enclosure since
29 Sep. There is no outdoor or second AirGradient yet: the one planned in
[digital-alloy-lab#150](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/150) was never ordered. For outdoor
air, this uses the two regulatory monitors in Utah County that AirNow carries.

All slide figures are 1920×1080 (13.33 × 7.5 in at 144 dpi), so placed full-slide their text is the stated size:
24 pt minimum and a 32 pt title. Each comes as a PNG and an SVG.

## What the record shows

- **Most of the lab's PM2.5 peaks came from outside.** Of the 25 hours whose mean passed the 5 µg/m³ alert level, 23
  were during the two wildfire-smoke spells, 20–24 Jun and 2–9 Aug. Outdoor PM2.5 at Lindon reached 30.8 µg/m³
  (24-hour mean) on 23 Jun and 19.2 on 3 Aug. The other two hours were 27 Jul and 30 Jul.
- **The largest single spike came from inside the lab.** At 13:50 and 14:15 MDT on 27 Jul there were two puffs, up to
  70 µg/m³ (5-minute mean) and 58 µg/m³ on the raw sensor, on an ordinary day outdoors (Lindon 5.5 µg/m³). Raw PM2.5
  and PM10 were nearly equal, so the particles were fine, not coarse dust. CO₂ rose at the same time, so people were in
  the room. No thread says what made it.
- **Normally the lab's air is a twentieth of outdoors.** Over the smoke-free days, the median ratio of the lab's daily mean to
  Lindon's was 0.047. On smoke days it was 0.128, so smoke got through the building's filtration more readily
  than everyday outdoor particles did.
- **July 4: the lab's PM2.5 rose an hour after outdoors.** It crossed 5 µg/m³ in the 5-minute bucket that starts at
  **23:20 MDT** and peaked at **7.0 µg/m³ at 23:30**. It stayed above 5 until 00:25 (65 minutes) and then fell
  slowly, staying below 1 from 04:45. Outdoors, Spanish Fork peaked at 24.0 µg/m³ in the 22:00 hour, and Lindon reached 11.0 in the same hour. The
  hourly mean in the lab peaked at 4.5 µg/m³ (00:00–01:00), so the July 4 spike never shows above 5 on hourly data.
  Details are [below](#july-45-and-the-alert-e-mail).
- **Inside the enclosure, the bronze runs made the spikes.** On 10 Nov the 5-minute peak was 15.0 µg/m³ (15:25 MST).
  On 13 Nov it was 17.7 µg/m³ (17:15), when the collection cup's seal smoked. Both are bigger than the 27 Oct alert
  (5-minute 3.7; per-minute 9.0). The aluminium runs barely registered.
- **The move into the enclosure changed every channel but PM.** From 29 Sep, temperature went from about 22 °C to
  27 °C, and humidity fell from 40–60 % RH to about 24 %, with the enclosure's dehumidifier running. CO₂ became more
  variable. The NOx index never left its baseline of 1 except for brief blips.

## The figures

### Whole record, PM2.5

![Hourly PM2.5 from Feb 5 to Nov 29 with events marked: two wildfire-smoke spells, Jul 4 fireworks, the Jul 27 in-lab puff, the offline month and the move into the enclosure](fig1_lifetime_pm25.png)

`fig1_lifetime_pm25.png` / [`.svg`](fig1_lifetime_pm25.svg). Hourly means throughout, because the API only keeps
hourly averages before 2 Jul. Grey bands: no data. Ticks along the bottom: atomizer run days.

### Every other channel

![Six panels: PM10, TVOC index, NOx index, CO2, temperature and humidity, Feb to Nov](fig2_lifetime_all_channels.png)

`fig2_lifetime_all_channels.png` / [`.svg`](fig2_lifetime_all_channels.svg). The TVOC and NOx indices are
Sensirion's relative indices (100 and 1 are each sensor's own running average), not concentrations.

### July 4–5, hour by hour

![Two stacked panels from 19:00 Jul 4 to 07:00 Jul 5: outdoor PM2.5 at Spanish Fork and Lindon peaking in the 22:00 hour, then the lab rising at 23:20 to 7.0](fig3_jul4_fireworks.png)

`fig3_jul4_fireworks.png` / [`.svg`](fig3_jul4_fireworks.svg). Dots are hourly means, plotted mid-hour. The thin line
is the lab's 5-minute means.

### Indoors vs. outdoors, whole record

![Daily mean PM2.5 on a log scale: Lindon and Spanish Fork around 3 to 10, the lab around 0.1 to 0.5, with the lab rising toward outdoor levels during the June and August smoke](fig4_lab_vs_outdoor_daily.png)

`fig4_lab_vs_outdoor_daily.png` / [`.svg`](fig4_lab_vs_outdoor_daily.svg). The lab's daily means are on a log scale
so they show on the same axis as outdoors.

### Inside the enclosure

![5-minute PM2.5 from Sep 11 to Nov 29 with the 2nd-monitor plan, the network outage, the move into the enclosure, and spikes on the Nov 10 and Nov 13 bronze runs](fig5_enclosure_runs.png)

`fig5_enclosure_runs.png` / [`.svg`](fig5_enclosure_runs.svg).

## July 4–5 and the alert e-mail

**The rule.** Sterling set one alarm on 6 Feb, the day after install
([#35](https://github.com/vertical-cloud-lab/byu-vcl/issues/35#issuecomment-3861755799)). Read from his screenshot, it
is: *Fine particle concentration warning*, location CB 154, measure PM2.5 (µg/m³), operator "greater", threshold
**5**, "Duration met (minutes)" **15**, trigger "always". The description reads "Above 5 ug/(m^3), WHO air quality
guideline. May indicate improper handling of powders in the lab." The 27 Oct e-mail matches it word for word, and no
thread records the rule being changed in between. It almost certainly was the rule in force on 4 Jul, but no thread
from July confirms it. I read the alarm list through the API (`GET /alarms/triggered`, empty today) and changed
nothing. The settings themselves are only visible in the dashboard.

**What the monitor logged** (5-minute means, labelled by their start, MDT):

| Time | PM2.5, corrected (µg/m³) | 0.3 µm count | Note |
| --- | ---: | ---: | --- |
| 23:15 | 0.7 | 37 | |
| **23:20** | **5.1** | 253 | first bucket above 5 |
| 23:25 | 6.6 | 332 | |
| **23:30** | **7.0** | 352 | peak |
| 23:40 | 6.9 | 344 | |
| 00:20 | 5.2 | 260 | last bucket above 5 |
| 00:25 | 4.4 | 222 | |
| 05:30 | 0.9 | 44 | |

**When the e-mail went out: not confirmed.** The per-minute readings that would pin it down are gone (the API keeps
them for about a week). Two bounds from the data:

- On 27 Oct the e-mail's time (16:56:00) came about 2 minutes after the first per-minute reading at or above 5
  (16:53:45), even though the value stayed above 5 for only three readings. So in practice "15 minutes" did not
  mean 15 minutes above the threshold. If it worked the same way on 4 Jul, the e-mail went out between about
  **23:22 and 23:30 MDT**.
- If the 15 minutes were applied literally, it would have gone out around 23:35–23:40.

The e-mail's own "Time:" line would settle it. The June smoke passed 5 µg/m³ for many more hours than July 4 did,
yet no thread mentions an alert then. On 6 Feb the account's users were a shared Gmail, Sterling's BYU address, Gage
and Tim ([#35](https://github.com/vertical-cloud-lab/byu-vcl/issues/35#issuecomment-3861789375)). Which of them get
alarm e-mails isn't recorded, so other alerts may have gone to an inbox nobody reads.

**The fireworks.** Stadium of Fire began at 8:00 pm on Saturday 4 Jul at LaVell Edwards Stadium, 1.3 km NNW of the
Clyde Building, and closed with a "massive pyro, drone and laser spectacular"
([Freedom Festival](https://freedomfestival.org/event/stadium-of-fire/),
[Deseret News](https://www.deseret.com/utah/2026/07/05/photo-gallery-stadium-of-fire-2026-a-buffet-for-the-senses/)).
I found no published time for the finale, so the 20:00–22:30 shading is an estimate. That week Gov. Cox restricted
personal fireworks statewide (25 Jun order), and Provo enforced a citywide ban, so the stadium show was the city's
permitted display ([Provo](https://www.provo.gov/m/newsflash/home/detail/315),
[Governor's office](https://governor.utah.gov/press/gov-cox-announces-temporary-statewide-fireworks-restrictions-amid-historic-wildfire-conditions/)).
Illegal and out-of-town fireworks still add to what the monitors saw. The lab's TVOC index climbed from about 35 at
19:00 to about 300 by 01:00.

**Indoor vs. outdoor that night.** AirNow has no Provo site. Its nearest PM monitors are Lindon (about 12 km NNW)
and Spanish Fork (about 12 km S). Both rose in the 21:00 and 22:00 hours, and Spanish Fork reached 24.0 µg/m³. The
lab stayed flat until 23:20, then jumped from 0.7 to 5.1 µg/m³ from one 5-minute bucket to the next. That step suggests a smoke plume reaching the
building, or its air intake, rather than a slow drift from the regional haze. Lindon and Spanish Fork are too far
away to say which plume. The lab then decayed over about five hours while outdoors stayed near 10 µg/m³.
PurpleAir sensors near campus would make a much closer comparison, but their history needs an API key, which this
repo doesn't have.

## Events

From the threads, collected for this README. Times are local.

| Date | Event | Source |
| --- | --- | --- |
| 5 Feb, ~14:07 MST | Monitor installed on a benchtop in CB 154 ("Installed"). The factory report lists the PM2.5 calibration "via count: scaling factor 0.02" | [#35](https://github.com/vertical-cloud-lab/byu-vcl/issues/35#issuecomment-3856214587), [report](https://github.com/vertical-cloud-lab/byu-vcl/issues/35#issuecomment-3856065400) |
| 6 Feb, ~10:38 MST | PM2.5 > 5 alarm created | [#35](https://github.com/vertical-cloud-lab/byu-vcl/issues/35#issuecomment-3861755799) |
| 11 Mar | Dehumidifier (used Quest Dual 155) delivered to CB 154, the only dehumidifier in the threads | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353363771) |
| 27 Apr, 12:51 MDT | Dehumidifier first switched on | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353364204) |
| 15–18 May | Dehumidifier test 1 | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353365376) |
| 11 Jun | rePOWDER atomizer delivered | [DAL#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142) |
| 20–24 Jun | Wildfire smoke, outdoors and in | AirNow; [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353366804) |
| 4 Jul, evening | Stadium of Fire; lab PM2.5 above 5 from 23:20 to 00:25 | This analysis |
| 17 Jul, 12:32 MDT | Dehumidifier test 2: monitor moved to about 2.5 in from the dehumidifier's outlet. It's the first recorded move, and no thread says when it went back | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353366105) |
| 27 Jul, 13:50 and 14:15 MDT | Two in-lab puffs, up to 70 µg/m³ (5-minute mean); cause not in any thread | This analysis |
| 2–9 Aug | Wildfire smoke | AirNow |
| 11 Aug – 11 Sep | Monitor offline; cause unknown. It overlaps the enclosure's construction | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353367463) |
| 17 Sep | Enclosure, dehumidifier and exhaust ducting in. Second AirGradient planned ([DAL#150](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/150)), never ordered | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353366976) |
| 24–29 Sep | Monitor offline during a lab network failure (DNS) | [PR #202](https://github.com/vertical-cloud-lab/byu-vcl/pull/202#issuecomment-5839574418), [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353367818) |
| 28 Sep | rePOWDER commissioned with AMAZEMET | [DAL#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142#issuecomment-6353376509) |
| 29 Sep | Dehumidifier switched on for good (~13:30); monitor power-cycled (15:55) and moved inside the enclosure (~17:00); first training runs | [DAL#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353367268), [move](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131#issuecomment-6353367614) |
| 2, 6, 8, 21, 22 Oct | Aluminium runs | [DAL#152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152#issuecomment-6353390504), [DAL#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159) |
| 27 Oct, 16:56 MDT | First copper-alloy run, 630 nickel aluminium bronze (C63000), not the Cu70/Ni30 first logged. Alert e-mail and a fishy smell | [DAL#219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6460235121), [earlier write-up](https://github.com/vertical-cloud-lab/byu-vcl/blob/5e3a180/docs/air-quality/2026-10-27-cu-ni-run/README.md) |
| 28 Oct, 5 Nov, 10 Nov | Bronze runs | [DAL#219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6782720747) |
| 13 Nov, ~17:16 MST | Bronze run: the collection cup glowed, its seal smoked ("burning rubber") and it cracked | [DAL#219](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6869334131) |

## Data

| File | What |
| --- | --- |
| [`airgradient_full_record.csv`](airgradient_full_record.csv) | Every bucket the API returns for CB 154, 2026-02-05 to 2026-11-29: hourly to 2026-07-02 03:00 UTC, 5-minute after (`bucket_min`). UTC timestamps, each the start of its bucket |
| [`airnow_utah_county_hourly_20260701_20260708.csv`](airnow_utah_county_hourly_20260701_20260708.csv) | Hourly PM2.5 and PM10, Lindon and Spanish Fork. `hour_start_utc` is the start of the hour |
| [`airnow_utah_county_daily_20260205_20261128.csv`](airnow_utah_county_daily_20260205_20261128.csv) | Daily (24-hour) PM2.5 and PM10 for the same two sites, by local date |
| [`fetch_airgradient.py`](fetch_airgradient.py), [`fetch_airnow.py`](fetch_airnow.py) | Download scripts |
| [`plot_airgradient.py`](plot_airgradient.py) | Makes all five figures and prints the numbers quoted above |

Columns in the AirGradient file: `pm02_corrected` is what the dashboard shows and what the alarm uses. At these levels it equals
0.02 × `pm003Count`, the count of particles over 0.3 µm per 0.1 L, which matches the factory calibration. `pm01`,
`pm02` and `pm10` are the sensor's raw mass values. These read 0 below a few µg/m³, so they only register real puffs. `atmp` is
°C, `rhum` % RH, `rco2` ppm, and `tvocIndex` and `noxIndex` are Sensirion indices. `datapoints` is the number of
readings in the bucket.

**Archived in full.** The API keeps 5-minute averages for 150 days, so the 5-minute data for the night of 4 Jul
leaves AirGradient around 2 Dec. Every resolution the API still served on 29 Nov, with every field, is now in
[`data/airgradient/`](../../data/airgradient/README.md), which a daily workflow can keep up to date. The per-minute
readings for 4 Jul were already gone.

Reproduce (the token is the place's API token, which only reads):

```bash
AIRGRADIENT_API_KEY=... python fetch_airgradient.py airgradient_full_record.csv
python fetch_airnow.py hourly 2026-07-01T06Z 2026-07-09T06Z airnow_utah_county_hourly_20260701_20260708.csv
python fetch_airnow.py daily 2026-02-05 2026-11-29 airnow_utah_county_daily_20260205_20261128.csv
python plot_airgradient.py
```

## Caveats

- AirNow values are preliminary and from monitors about 12 km away. The lab's corrected PM2.5 is a particle-count
  estimate from a low-cost sensor, so compare shapes and timing more than absolute levels.
- No thread records where the monitor sat on 4 Jul. The 5 Feb benchtop spot is the last placement on record before
  the 17 Jul move, so it was most likely still there.
- The 20:00–22:30 fireworks window is an estimate; see above.
- The monitor's per-minute data for 4 Jul are gone, so the alert time is bounded rather than known.
- The Oct 27 write-up in [the earlier #305 branch](https://github.com/vertical-cloud-lab/byu-vcl/blob/5e3a180/docs/air-quality/2026-10-27-cu-ni-run/README.md)
  calls the alloy Cu70/Ni30. It was 630 bronze.
