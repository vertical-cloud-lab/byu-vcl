# Narrated readout of the survey

A 4 minute 36 second video of what the survey has found, as of 28 November 2026.

**Watch: <https://www.youtube.com/watch?v=n2AxISaio70>** (BYU Vertical Cloud Lab channel, uploaded 2 December 2026)

[![Title frame of the readout](poster.png)](https://www.youtube.com/watch?v=n2AxISaio70)

The video is **unlisted**: anyone with the link can watch it, but it is not on the channel page or in search.
The lab's uploads are public by default. This one was left unlisted because it is an interim readout of a survey
nobody has reviewed yet, and it names companies whose staff left. To publish it, set *Visibility* to *Public* in
YouTube Studio, or ask `@claude-youtube`. The token that uploaded it can't edit or delete a video.

## What it says

| Time | Chapter | In one or two sentences |
| --- | --- | --- |
| 0:00 | What was surveyed | 25 companies, from registry filings, archived team pages and 974 job postings. |
| 0:18 | Two funding eras | Companies first funded before 2024 raised in small steps: Citrine $66M over six rounds, Emerald Cloud Lab about $100M, no single round above $97M. Those funded since raise more than that at once: Periodic Labs' $300M seed, Lila Sciences' $550M in seven months, CuspAI's $450M Series B. |
| 0:54 | Team size after a round | A team builds over a year or more, it does not jump. Periodic had 28 people on LinkedIn a week after its seed, 36 three months later and 110 by late November 2026. Lila went from 147 to 567 in sixteen months. Without a large round, teams shrank: Citrine 84 to 68, Mitra Chem 67 to 46, Aionics 17 to 12. |
| 1:41 | Who gets hired | A handful of postings a quarter until 2025, then 86–144 a quarter, 48% of them Lila's. Of Periodic's first 13 roles, 8 were lab hardware and facilities. Since CuspAI's Series B, 13 of its 22 new roles are in partnerships, programs, product and talent. |
| 2:26 | What lab roles pay | Emerald Cloud Lab operator $20–26 an hour, shift manager $70–90K. Technicians at Radical AI and Lila $66–115K. Periodic: $45–67 an hour for a contract lab technician, $200–250K for an automation engineer, $250–350K for a research scientist. |
| 3:05 | Who leaves | Emerald Cloud Lab's team page stayed near 100 people for six years while its Laboratory Operations group went from 40 to 6. At Citrine, 5 of the 7 functional heads listed in 2019 were gone by the end of 2023. Mattiq and Aionics changed chief executives. Orbital and Tetsuwan changed direction. |
| 3:34 | What carries over to the Vertical Cloud Lab | The nearest staffing model is Emerald Cloud Lab's hiring in Pittsburgh for Carnegie Mellon's cloud lab. Hiring trails the money: Periodic grew by 8 people in the three months after its seed and by 74 in the next eleven. Industry money reaches academic labs through strategic stakes and consortia more than venture rounds. |
| 4:16 | Limits | LinkedIn counts include alumni. Posting counts are lower bounds. No per-person histories were collected. Three companies have no team-size series. |

Not in the video: the [open-science page](../open-science-people.md), which was added the day the video was made;
anything the survey marks as unconfirmed; and the names of people who left.

## Files

| File | What it is |
| --- | --- |
| [`youtube.json`](youtube.json) | The video's ID, title, description and privacy as uploaded. |
| [`startup_landscape_readout.srt`](startup_landscape_readout.srt) | Captions, one per narration line. Not on YouTube yet: the upload token can't add captions, so add this file in YouTube Studio (*Subtitles*) or through `@claude-youtube`. |
| [`startup_landscape_readout.json`](startup_landscape_readout.json) | Start and length of every scene and line, the chapters, the voice, and the loudness measured before normalising. |
| [`narration_lines.json`](narration_lines.json) | Each line as shown, as spoken (numbers in words), its phonemes and its length. |
| [`narration_check.json`](narration_check.json) | Each line as a speech recogniser heard it, and where that differs from the script. |
| [`contact_sheet.png`](contact_sheet.png) | One frame from each chapter. |
| [`poster.png`](poster.png) | The title frame. |

The MP4 itself (25 MB) is not in the repository. It can be rebuilt from the scripts, or downloaded from YouTube.

## How it was made

The scripts are [`scripts/startup_landscape/animate.py`](../../../scripts/startup_landscape/animate.py) (the drawings
and the four GIFs in [`../figures/anim/`](../figures/anim)) and
[`animate_video.py`](../../../scripts/startup_landscape/animate_video.py) (the narration, timing and encoding).
Every chart is drawn with matplotlib from the files in [`../data/`](../data). Each scene lasts as long as its
narration lines, and what moves on screen is timed to the line that describes it.

The voice is synthetic: Kokoro v1.0 (open weights, Apache-2.0), stock voice `af_heart` at 0.96 speed, the same as the
lab's other narrated videos. No one's voice was cloned.

```bash
python scripts/startup_landscape/animate.py facts         # every number the charts and narration quote, checked against the data
python scripts/startup_landscape/animate.py gifs          # the four GIFs
python scripts/startup_landscape/animate.py tts           # speak the narration
python scripts/startup_landscape/animate.py video         # render, mix and encode into $SL_VIDEO_DIR (default /tmp/sl_video)
python scripts/startup_landscape/animate.py check-lines   # hear each line back
```

On a GitHub runner this needed `apt-get install ffmpeg espeak-ng` and `pip install kokoro-onnx soundfile faster-whisper`
on top of matplotlib and numpy, plus the two Kokoro model files in `/tmp/kokoro` (their sha256 values are in
`animate_video.py`). The video takes about four minutes to render on four cores.

## Checks

- **Numbers.** `animate.py facts` computes each number the charts and the narration quote from the data files and
  compares it with the value written in the script (`EXPECT`). A mismatch stops the build.
- **Statements from the survey's prose.** A few things the video says are not in a data series, so the check above
  does not cover them. Each was re-read against its source on 2 December 2026:
  - Citrine's co-founder and chief science officer left in 2022, and 5 of the 7 functional heads of 2019 were gone
    by the end of 2023 ([survey README](../README.md), [Citrine profile](../companies/citrine-informatics.md)).
  - Mattiq and Aionics changed chief executives, and Orbital moved to data-centre hardware (survey README).
  - Tetsuwan now describes a biology cloud lab ([Tetsuwan profile](../companies/tetsuwan-scientific.md)).
  - Emerald Cloud Lab moved from South San Francisco to Austin in 2023
    ([Emerald Cloud Lab profile](../companies/emerald-cloud-lab.md)).
  - Bruker took a minority stake in Atinary ([`data/atinary.json`](../data/atinary.json)), and CuspAI's materials
    foundry has more than 45 founding partners (survey README).
  - Radical AI, Tetsuwan and Deep Principle have no team-size series (survey README).
- **Layout.** Every drawn frame is tested for text that runs off the canvas or overlaps other text.
- **Voice.** Each narration line was transcribed on its own with faster-whisper (`small.en`). 7% of words differ from
  the script, all of them name spellings (Lila as "Leela", CuspAI as "CUSP AI", Aionics, Mattiq, Tetsuwan, Atinary),
  number formats and word endings. No line has a wrong word.
- **Sound.** −16.0 LUFS integrated, peak −1.4 dBFS.

One thing the build turned up in the survey itself: Periodic Labs' Laboratory Technician posting was $100–130K a year
on 10 October 2026 and is a contract at $45–67 an hour on 28 November. The video uses the later figure, and the
[survey README](../README.md) now gives both.
