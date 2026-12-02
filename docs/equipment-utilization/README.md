# Equipment utilization since purchase

Requested in [#493](https://github.com/vertical-cloud-lab/byu-vcl/issues/493): how much of the time since each piece of
equipment was bought has it been used for scientifically relevant outcomes? Records run to 2 Dec 2026.

The tables are in [RESULTS.md](RESULTS.md), which `compute_utilization.py` generates. Every counted day, with its
source link, is in [daily_log.csv](daily_log.csv), and per-instrument totals are in [utilization.csv](utilization.csv).

![Documented days of use per instrument](fig_timeline.png)

![Utilization: documented days of use per day owned](fig_utilization.png)

## What the numbers say

- **Across the 18 pieces of lab equipment, 4.8% of owned days had a documented science use** (157 of 3,292
  instrument-days). Any documented use, science or not, covers 14.6%.
- **Three items account for 82% of the science days.**
  - The H2D printed tensegrity specimens that were later drop-tested (45 days).
  - The A&D balance weighed samples, then served as the doser's feedback scale (43 days).
  - The lab-built d1pr powder doser ran dosing trials with recorded masses (40 days).

  The balance and doser days overlap, because one weighs for the other.
- **The rePowder atomizer waited 109 days for its room.** It was crated in the lab on 11 Jun and commissioned on 28 Sep,
  after the CB 154 renovation. That gives 5.7% over the whole time owned, or 15.2% since commissioning (10 runs in 66
  days). It has been down since the 13 Nov collection-cup failure.
- **The OT-2 has 6 science days in 329** (1.8%), in two bursts:
  - the BaSO₄ plate on 5 Mar;
  - the paint colour-accuracy trials with the colour sensor, 8 Sep to 14 Oct.

  Most of its 21 other days went into getting it to pick up and carry the sensor. Its network link (the lid-camera Pi)
  left on 10 Nov, and it has been in an error state since a calibration attempt on 16 Nov.
- **Eight items have no science day yet.**
  - CubXL: 37 engineering days. CubOS's own database on its Pi logs 204 campaigns but only 1.45 h of protocol time,
    and every measurement table is empty.
  - EZstat Pro (on loan): resistor and open-lead checks only.
  - Vial stirrer: lab-built, a month old.
  - The two A1 minis: 79 days of fabrication between them, the most-used printers by days but with no specimens.
  - AutoTrickler: retired in June.
  - OT-2 Heater-Shaker ($2.9k) and Temperature Module ($1.5k with its blocks): neither has heated, cooled or shaken
    anything in the 8 and 11 months the lab has had them.
- **Shared instruments the lab doesn't own** carried a lot of its science: 28 drop-tower days (Lansmont, Jeff Hill's
  SMASH Lab) and 11 SEM/EDS sessions (BYU Electron Microscopy Facility).
- **Monitoring equipment is close to always on:**
  - the doser and OT-2 cameras streamed 95–97% of the time while assigned;
  - the PiPER cameras are lower, at 0–43%;
  - the atomizer-room camera is at 64%, because it was off the air from 9 Nov to 1 Dec;
  - the AirGradient ONE has data for 87.8% of the hours since its 5 Feb install.

For scale, an instrument used every weekday and never at weekends would score 71% on these calendar-day measures.

## Method

**Equipment list.** Anything the lab bought, built or borrowed that has a physical use of its own: 18 items, plus
monitoring and support equipment, which are reported separately. The list came from reading the records below, not
from an asset register. None was available: the finance repo and Slack are private.

**Sources, all read-only:**

| Source | What it gave |
| --- | --- |
| GitHub, all 23 `vertical-cloud-lab` repos via `gh api` | 16,056 records (every issue, PR, issue comment, review comment and default-branch commit), 28.8 M characters |
| YouTube, both lab channels via the Data API | 1,597 videos. Uploaded run videos (e.g. *Atomizer Runs*, *3D Print Timelapses*, *Tensegrity T3_01*) dated runs. The 777 livestream archives gave camera uptime only |
| CubXL Pi, CubOS `~/.cubos/panda_data.db` (opened `mode=ro`) and `~/cubxl_runs/` | 204 campaigns with start/finish times ([data/cubos_campaigns.csv](data/cubos_campaigns.csv)) |
| A1 mini #1 storage, listed over LAN FTPS from the CubXL Pi | 127 print-job files ([data/a1mini_storage_files.csv](data/a1mini_storage_files.csv)); its clock is UTC+8 for most of the year, which the printer evidence corrects for |
| Repo data folders and their git dates (cloned) | Run logs and data files, e.g. doser data folders and drop-tower recorder exports |
| AirGradient archive in `data/airgradient/` | Monitor uptime |

**Classification.** Each instrument-day of physical operation got one category, the highest that applied:

- **science**: the instrument produced recorded data, samples, specimens or material for a research question (an
  experiment, a measurement campaign, an atomization run, a dosing trial with recorded masses, a specimen that was
  then tested);
- **engineering**: installation, commissioning, calibration, debugging, firmware, maintenance, fit checks, or
  making fixtures and parts;
- **demo**: a tour, training or video with no research data.

Planning, purchasing, CAD, simulation and digital-twin work never count. A day had to show that the instrument was
physically run, in the lab's local time. Seven Claude subagents read the corpus in parallel under one brief
([scripts/AGENT_BRIEF.md](scripts/AGENT_BRIEF.md)), each writing one JSON per instrument to [evidence/](evidence/)
with a link for every day. The atomizer's run days match the *Atomizer Runs* playlist, and the CubXL and A1 mini
days were built from those devices' own records.

**Denominator.** From the earliest of order, arrival and first use, to 2 Dec 2026, or to the date it was retired.
Where no order record is public, which is most items, this is the arrival date, so the true time since purchase is
somewhat longer and the true utilization somewhat lower. *Science since first use* starts the clock at first
operation instead, which separates waiting for a room or a part from waiting for users.

## Caveats

- **These figures are a lower bound on use.** A day counts only if someone wrote it down, filmed it or a device
  logged it. Hands-on work nobody posted is invisible. Days driven by an agent session are recorded much more
  completely than manual ones, which favours the doser, the OT-2 and the printers over, say, the balance's early
  weighings.
- **A day is a day.** A 5-minute check and an 8-hour campaign count the same. Hours exist only where a device logs
  them: CubOS logs 1.45 h of protocol time in total.
- **Science versus engineering is a judgement call** at the edges, and each evidence file's `notes` names its
  borderline days. Examples:
  - the PiPER's one science day (15 Oct, the tape-grasp runs);
  - the atomizer's two vendor-training days, whose powder was used later;
  - two qualitative doser flow screens in July;
  - about 10 drop-tower days.

  None of these moves an instrument by more than a few percentage points.
- **Some records could not be read:**
  - MongoDB `digital-wetlab` (dose and sensor logs): the cluster's DNS records no longer exist.
  - The H2D's storage: it refused the stored LAN access code. The H2D's dates come from timelapse names, an
    October storage listing posted in a thread, cloud history in threads, and comments, so after 15 Oct its use is
    undercounted.
  - Private repos and Slack.
- **The livestreams were not used to detect activity.** About 6,100 h of video exist for the OT-2, doser, atomizer and
  PiPER. A frame-difference pass over them, run from a residential-IP Pi since YouTube blocks extraction from CI, could
  turn up undocumented use. That is the "heuristic utilization" the TMS 2027 abstract mentions.

## Reproduce

```bash
python docs/equipment-utilization/scripts/fetch_gh.py /tmp/util/gh   # all org GitHub records (forks: fetch_fork.py)
python docs/equipment-utilization/scripts/corpus.py                  # -> /tmp/util/corpus.pkl
python docs/equipment-utilization/scripts/fetch_yt.py                # -> /tmp/util/yt/youtube.json (YOUTUBE_UPLOAD_TOKEN_PICKLE_B64)
python docs/equipment-utilization/scripts/search.py REGEX            # search helper used to build evidence/
python docs/equipment-utilization/compute_utilization.py             # tables, CSVs and figures from evidence/
```

`scripts/pi_*.py` were piped to the CubXL Pi over SSH (`ssh … 'python3 -' < script`). The printer listing takes its
access codes on stdin, so they never reach argv.
