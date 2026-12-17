# Narration: the vertical lab and its digital twin (Dec 18 cut, issue 577)

US English, spoken by Kokoro v1.0 (`af_heart`, speed 0.96), the voice and settings the long-form uses
(`vertical-lab/notes/narration.md`, `longform.py`). `narrate.py` reads the lines below, speaks each one, places it at
its anchor time (or right after the line before, if that runs long), and writes `narration.wav`, `narration.srt` and
each line's spoken start and end into `shots.json`. Every shot's last line must end at least 0.5 s before the shot
does; `narrate.py` stops with an error if one doesn't.

Every number is from the digital twin and is simulated: round 6c's `arms` rows (tier 1b, five-year runs, twin tree
`619127a`, branch `claude/twin-round6`), the heuristic policy for aluminum and the funnel for copper, generous stock,
16 seeds per lab, replay seed 11. Read at day 1,096 (three years). Details and sources are in `twin_track.json`.

The aluminum heuristic keeps no model of its own, so the prediction and uncertainty in S3's panel are a display
model: a Gaussian process fitted to this run's own aluminum results up to that day (`twin_track.py`).

Format: `- **<shot> @ <anchor seconds> s:** <line>`. The line is what the subtitles show; `narrate.py` respells a few
words for the voice (`SAY`), as `longform.py` does.

## S1, 0-10 s: establishing

- **S1 @ 0.8 s:** A vertical lab for alloy discovery, shown here in simulation. Two Shuttles hold the trays, and a mobile robot carries them.

## S2, 10-45 s: one composition through the lab

- **S2a @ 10.4 s:** Follow one composition through the lab. First, the doser weighs out the powders.
- **S2b @ 16.3 s:** They are pressed into a charge.
- **S2c @ 21.8 s:** The atomizer melts the charge into fine metal powder.
- **S2d @ 27.8 s:** Sieving keeps the sizes the printer needs.
- **S2e @ 32.8 s:** A laser melts that powder, layer by layer, into test parts.
- **S2f @ 38.8 s:** The parts are cut free, prepared, pulled to failure, and imaged in the SEM.

## S3, 45-70 s: the twin decides what to make next

- **S3 @ 45.6 s:** Meanwhile, the digital twin chooses what to make next. On simulated day 196, it proposes two aluminum alloys, which join the queues.
- **S3 @ 56.4 s:** Day 213: the first simulated result arrives. Day 219: the second scores 0.748, a new best, and a model fitted to the results updates.

## S4, 70-115 s: three simulated years

- **S4 @ 70.6 s:** Now the whole run: three simulated years, from day zero. The panel replays one typical seed, over a band of sixteen.
- **S4 @ 82.0 s:** In this simulated run, the room is ready on day 84. On day 194 the robot cell starts, and the automated lab speeds up.
- **S4 @ 93.0 s:** In all sixteen simulated seeds, it reaches the copper three-quarter target. The conventional lab gets there in five.
- **S4 @ 105.0 s:** For aluminum, the two labs end up close.

## S5, 115-135 s: what the simulation found

- **S5 @ 115.6 s:** After three simulated years, the automated lab has tested about 1,580 alloys, the conventional lab about 200. It spent about 11.8 million dollars, with its build-out, against 1.5 million.
- **S5 @ 130.6 s:** All results shown are simulated.
