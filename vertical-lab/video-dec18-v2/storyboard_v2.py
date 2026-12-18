#!/usr/bin/env python3
"""The v2 storyboard for the Dec 18 video (issue 577): one source of truth for shots_v2.json and storyboard_v2.md.

    python3 storyboard_v2.py            # writes shots_v2.json and storyboard_v2.md (keeps narration timings already
                                        # measured by narrate_v2.py, matched on shot id and line text)

v2 follows Sterling's talk storyline (MS&T 2026, MRS Fall 2026): why (printed flight parts, import-reliant elements,
the cost of trying one composition), how (ultrasonic versus gas atomization, then the priced function network with a
model at each node), the lab doing it (each station's process visible, the network inset lighting the node), years of
it (the room built out, then months as a time-lapse, one chart at a time), and the close (alloys tested, cost per
alloy, days to the target). The picture carries the evidence, the voice carries the story, and there is little text.

Rules kept here: 1920 x 1080 at 30 fps everywhere; 2:45 target, never over 3:00; "Simulated" on every lab and twin
frame, "Real" on real photos and footage, "Render" on renders of reference parts; on-screen text 56 px or more (28 pt
is about 37 px at 1080p; chart titles 64 px, full-frame titles 80 px, numbers 120 px); one number or one curve at a
time; narration never reads
the on-screen text aloud; no funding, proposal or company names.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 30
W, H = 1920, 1080

VIDEO = dict(width=W, height=H, fps=FPS, target_s=165.0, hard_cap_s=180.0)

# Where each kind of source lives. Facts that need a citation carry one of these keys.
SOURCES = {
    "nasa_pogo": dict(what="NASA: the printed RS-25 pogo Z-baffle, 127 welds in the old design and 4 in the printed one "
                           "(Gradl, NASA MSFC, 'Additive Manufacturing for SLS and Beyond', 2021, slide 4); NASA's "
                           "2017 release on the printed pogo accumulator assembly: 'More than 100 welds were "
                           "eliminated'; hot-fire tested 2017-12-13 on development engine E0528",
                      url="https://ntrs.nasa.gov/citations/20210025775 ; https://www.nasa.gov/humans-in-space/"
                          "nasa-tests-3-d-printed-rocket-part-to-reduce-future-sls-engine-costs/"),
    "nasa_images": dict(what="NASA images, public domain: MSFC-1500693 (NASA/MSFC/Emmett Given, 2015, the printed "
                             "Z-baffle), the 2013 Z-baffle scan (NASA/MSFC), a printed copper chamber hot fire (NASA)",
                        url="assets/credits.json"),
    "aero_refs": dict(what="vertical-cloud-lab/aerospace-am-reference-parts: renders of printed aerospace reference "
                           "parts", url="https://github.com/vertical-cloud-lab/aerospace-am-reference-parts"),
    "usgs_mcs": dict(what="USGS Mineral Commodity Summaries 2026, Figure 2, '2025 U.S. Net Import Reliance', page 11 "
                          "(v1.3, May 2026). At 80 % or more, of the elements in aluminum alloys: Sc, Mn, Sr, Y, Ga "
                          "and Ti (100 %), Bi (92 %), Sb (91 %). Rare earths are 67 % (80 % in 2024)",
                     url="https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf"),
    "al_elements": dict(what="elements in registered aluminum alloys (wrought and cast designations, plus the "
                             "printable Al-Sc-Zr, Al-Ce and Al-Fe-Ni families)",
                        url="see network_v2.py AL_ELEMENTS"),
    "gas_atom": dict(what="gas atomization: at least 50 kg of melt and about $25k per composition (Sterling's talks)",
                     url="(talk slides, MS&T 2026 and MRS Fall 2026)"),
    "space": dict(what="composition space: aluminum plus 15 additions, at most 5 wt % in all, on a 0.1 wt % grid: "
                       "C(65, 15) = 2.1e14 compositions; about 1e38 with 20+ print parameters (Sterling's talks)",
                  url="(arithmetic in storyboard_v2.md; 1e38 from the talk slides)"),
    "us_vs_gas": dict(what="ultrasonic versus gas atomization: batch and cost per run (Sterling's talks); vibration "
                           "frequency", url="(talk slides; see storyboard_v2.md for the published numbers)"),
    "lab_footage": dict(what="the lab's own ultrasonic atomizer, 630 bronze run k7m2q9, 2026-10-27 (DAL #219): the "
                             "melt jet landing on the plate and atomizing",
                        url="https://youtu.be/2brsz-90seg (vertical-lab/out/footage/nab_pour1.mp4)"),
    "lab_sem": dict(what="the lab's own Al 4047 powder, ultrasonically atomized (run c3k0n5, 2026-10-22, DAL #159), "
                         "SEM at 5 kV (DAL #157)", url="vertical-lab/out/footage/sem_c3k0n5_1.png"),
    "lab_jars": dict(what="the lab's own sieved 630 bronze powder, three size cuts (DAL #219)",
                     url="vertical-lab/out/footage/nab_k7m2q9_sieved_three_jars.jpg"),
    "network": dict(what="the function network and its step prices: the twin's own step costs (PR 427, "
                         "vertical-lab/twin/ campaign.py, facility.py, round4.py) where it models the step, else the "
                         "talk's estimate; reconciled with DAL's benchmarks in the README; planning estimates",
                    url="network_v2.py"),
    "twin_policies": dict(what="twin round 6c, tier 1b, the conventional lab's arms rows plus its saas rows (network BO: "
                               "pKGFN and BOFN; standard GP-BO; the heuristic), tree 619127a, 16 seeds per arm, read "
                               "to day 1095", url="twin_v2.json (twin_v2.py)"),
    "twin": dict(what="twin round 6c, experiment arms (tier 1b, five-year runs read to day 1095), 16 seeds per lab, "
                      "replay seed 11; claude/twin-round6 (PR 427) at a9e1c1a", url="../video-dec18/twin_track.json"),
    "scene": dict(what="the vertical-lab scene of PR 318 (r21), animatic.py's scene server and shots_program.py",
                  url="../video-dec18/animatic.py"),
}


def S(id, part, start, end, kind, tag, picture, camera, *, on_screen=(), narration=(), sources=(), stations=(),
      inset=None, unreal=False, notes=""):
    return dict(id=id, part=part, start=float(start), end=float(end), frames=[round(start * FPS), round(end * FPS)],
                kind=kind, tag=tag, picture=picture, camera=camera, on_screen=list(on_screen),
                narration=[dict(anchor=float(a), text=t) for a, t in narration], sources=list(sources),
                stations=list(stations), inset=inset, unreal=unreal, notes=notes)


def T(t0, t1, text, role="caption"):
    """An on-screen text item: role title (80 px; 64 px on chart panels), number (120 px), caption and label (56 px)."""
    return dict(t=[float(t0), float(t1)], text=text, role=role)


PARTS = [
    dict(id="P1", title="Why", start=0.0, end=31.5),
    dict(id="P2", title="How: ultrasonic atomization and a priced network", start=31.5, end=75.5),
    dict(id="P3", title="The lab doing it", start=75.5, end=120.5),
    dict(id="P4", title="Years of it", start=120.5, end=155.5),
    dict(id="P5", title="Close", start=155.5, end=170.5),
]

SHOTS = [
    # ------------------------------------------------------------------------------------------------ P1 why
    S("W1", "P1", 0.0, 11.0, "graphic", "Real (NASA photos, 0-8.2 s), Render (8.2-11 s)",
      "Printed rocket-engine hardware. 0-5.6 s: NASA's photo of an engineer holding the printed RS-25 pogo Z-baffle "
      "(MSFC-1500693), a slow push-in. 5.6-8.2 s: the same part under a scanner (NASA, 2013), a slow pan. 8.2-11 s: "
      "the lab's render of the part with its half section (aerospace-am-reference-parts), a slow push-in.",
      "2D: one continuous push-in per image (6 %), cross-fades between them; no hold over 6 s",
      on_screen=[T(0.4, 4.4, "A vertical lab for alloy discovery", "title"),
                 T(4.6, 10.6, "127 welds  →  4", "number"), T(4.6, 10.6, "printed RS-25 pogo Z-baffle", "caption"),
                 T(0.0, 8.2, "NASA/MSFC", "credit"), T(8.2, 11.0, "Render", "credit")],
      narration=[(1.0, "Metal printing already pays off in rocket engines."),
                 (4.8, "Printing this rocket engine part removed almost all of its welds.")],
      sources=["nasa_pogo", "nasa_images", "aero_refs"]),
    S("W2", "P1", 11.0, 22.0, "graphic", "none (chart)",
      "A periodic table. 11-14 s: the table fades in gray, then the 30 elements found in aluminum alloys light up "
      "blue. 14.4-17.4 s: the ones the US imports 80 % or more of get a red ring, on 'the country mostly imports'. "
      "17.4-21.5 s: push in on scandium, from the word itself. 21.7-22.0 s: down to dark, as W3 comes up from it.",
      "2D: slow push-in on the table (4 %), then a 4.1 s ease into Sc",
      on_screen=[T(11.3, 17.7, "Elements in aluminum alloys", "caption"),
                 T(14.2, 17.7, "80 % or more imported (US, 2025)", "legend")],
      narration=[(11.5, "But the aluminum alloys that print well depend on elements the country mostly imports, "
                        "such as scandium.")],
      sources=["al_elements", "usgs_mcs"]),
    S("W3", "P1", 22.0, 31.5, "graphic", "none (diagram)",
      "The cost of one try, then the size of the space. 22-27.3 s: a gas atomization tower drawn to scale beside a "
      "person; one number at a time. 27.4-31.5 s: a field of dots zooming out until it becomes a haze, one number "
      "at a time.",
      "2D: the tower drawing pans up; the dot field zooms out continuously",
      on_screen=[T(22.4, 24.9, "≥ 50 kg per composition", "number"), T(25.0, 27.3, "≈ $25,000 per composition", "number"),
                 T(27.4, 29.4, "10¹⁴ compositions", "number"),
                 T(27.4, 29.4, "15 additions to Al, ≤ 5 wt % in all, 0.1 wt % steps", "caption"),
                 T(29.5, 31.4, "10³⁸ with print settings", "number"), T(29.5, 31.4, "20+ process parameters", "caption")],
      narration=[(22.5, "And each new composition is costly to make the usual way, so few are tried, in a space far "
                        "too large to test one by one.")],
      sources=["gas_atom", "space"]),
    # ------------------------------------------------------------------------------------------------ P2 how
    S("H1", "P2", 31.5, 46.5, "graphic+footage", "Real (left, lab footage), none (diagrams)",
      "Ultrasonic versus gas, side by side. Left: the lab's own ultrasonic atomizer, the melt jet landing on the "
      "vibrating plate and spraying (real footage, 7.5 s, slowed to fill), beside a drawn schematic of a crucible "
      "dripping onto a plate vibrating at about 40 kHz. Right: a gas atomization tower schematic, a gas jet breaking "
      "a falling stream into a plume. Then one comparison at a time under each, each while the narration names its "
      "idea: the plate's ~40 kHz during 'drips onto a vibrating plate', the batch during 'Gas atomization needs a "
      "large melt', then the cost per run during 'for every composition'.",
      "2D: the footage plays at 0.49x (its 7.5 s span the shot, no loop) with a slow push-in; the schematics animate "
      "continuously",
      on_screen=[T(31.8, 46.2, "Ultrasonic", "header"), T(31.8, 46.2, "Gas", "header"),
                 T(37.0, 39.95, "~40 kHz", "label"),
                 T(40.0, 43.6, "100-1,000 g per run", "number"), T(40.8, 43.6, "≥ 50 kg per run", "number"),
                 T(43.7, 46.2, "$300-1,500 per run", "number"), T(44.5, 46.2, "$8,000-25,000 per run", "number")],
      narration=[(32.0, "Ultrasonic atomization makes powder in small batches, in house. Melt drips onto a vibrating "
                        "plate and leaves as fine droplets."),
                 (40.9, "Gas atomization needs a large melt for every composition.")],
      sources=["lab_footage", "us_vs_gas", "gas_atom"]),
    S("H2", "P2", 46.5, 75.5, "graphic", "Simulated (the twin's step costs, planning estimates)",
      "The function network, the hero graphic (network_v2.py). 46.5-52.5 s: the eight-stage spine, two rows of four. "
      "52.5-54.5 s: it gives way to the network. 54.5-66.5 s: a pan across 20 nodes at 56 px, the prices (the twin's "
      "step costs) arriving as their columns enter; from 60.5 s a small model (mean and band) on every node, the "
      "uncertainty flowing downstream along the edges. 66.5-68.9 s: pull back to the whole network. 68.9-75.5 s: "
      "partial evaluation: the $10 Scheil node lights while the $1.8k E8-bar build stays gray; a picker steps through "
      "nodes one at a time by expected gain per dollar, one 56 px callout at a time.",
      "2D: one continuous move (a pan left to right, then a pull-back, then a slow drift in)",
      on_screen=[T(46.7, 75.3, "(stage and node names, prices, callouts: 56 px; see network_v2.py)", "network"),
                 T(54.5, 75.3, "Prices per run: planning estimates", "caption")],
      narration=[(46.9, "Making and testing an alloy is a network of steps, each with its own price."),
                 (53.5, "Simulations cost tens of dollars, but builds and tests can cost a hundred times more."),
                 (61.1, "We give every step its own model, and its uncertainty flows on to the steps after it."),
                 (67.6, "The loop pays for whichever step promises the most gain per dollar. We pick which step to "
                        "pay for next, as well as which alloy.")],
      sources=["network", "twin"]),
    # ------------------------------------------------------------------------------------------------ P3 lab
    S("L1", "P3", 75.5, 81.9, "lab", "Simulated",
      "The doser. Unit 0 (MiR250 + UR10e) sets the sample carrier down beside the doser (v1's S2a arm track, run in "
      "MuJoCo); powder pours from the doser's outlet into the cup. Inset: Composition lit.",
      "dolly in on the doser at the Shuttle 1 opening",
      inset="composition", stations=["doser", "mir250_ur10e"], unreal=True,
      narration=[(75.9, "In the lab, a mobile robot carries the samples, and first the doser weighs out the powders.")],
      sources=["scene"]),
    S("L2", "P3", 81.9, 86.5, "lab", "Simulated",
      "The press. Its ram comes down on the die and the charge comes out as a solid puck. Inset: Ultrasonic "
      "(the charge is the atomizer's input) lit.",
      "slow arc around the press, 12 degrees",
      inset="ultrasonic", stations=["press"], unreal=True,
      narration=[(82.2, "Next, a press turns them into a solid charge.")], sources=["scene"]),
    S("L3", "P3", 86.5, 93.5, "closeup", "Simulated",
      "The ultrasonic atomizer in cutaway (a close-up set, program_v2.py): the melt in the crucible, drips falling "
      "onto the vibrating plate, a spray of droplets flying off and cooling as they fall, powder collecting below. "
      "Inset: Ultrasonic lit.",
      "close orbit of the cutaway, 25 degrees, slight rise",
      inset="ultrasonic", stations=["atomizer"], unreal=True,
      narration=[(86.8, "Then the charge melts and drips onto the vibrating plate, which throws it off as fine "
                        "powder.")],
      sources=["scene", "lab_footage"]),
    S("L4", "P3", 93.5, 98.5, "lab", "Simulated",
      "The sieve stack shaking, powder falling through to the pan. Inset: Powder QC lit.",
      "push in and down on the sieve stack",
      inset="powder_qc", stations=["sieve"], unreal=True,
      narration=[(93.8, "Sieves keep the sizes a printer can spread.")], sources=["scene"]),
    S("L5", "P3", 98.5, 108.5, "closeup", "Simulated",
      "One build plate with every print type (a close-up set): single tracks, thin walls, 5 mm cubes, the ISO 52902 "
      "artifact and E8 tensile bars. 98.5-103.5 s: the parts grow layer by layer as the laser spot traces each "
      "layer. 102.0-108.4 s, from 'and each shape feeds its own measurement': a 56 px label by each part type, one at "
      "a time (1.28 s each), naming the test it feeds. Inset: "
      "LPBF (here) lit, then each test-part node in turn.",
      "orbit 30 degrees around the plate, descending from 50 to 32 degrees elevation",
      on_screen=[T(102.0, 103.26, "Single tracks → melt pool", "label"), T(103.28, 104.54, "Thin walls → cracking", "label"),
                 T(104.56, 105.82, "Cubes → density", "label"), T(105.84, 107.1, "Artifact → geometry", "label"),
                 T(107.12, 108.4, "E8 bars → tensile", "label")],
      inset="lpbf_here", stations=["lpbf"], unreal=True,
      narration=[(98.8, "One build plate holds every kind of test part, and each shape feeds its own measurement.")],
      sources=["scene", "network"]),
    S("L6", "P3", 108.5, 120.5, "closeup", "Simulated (108.5-115.3 s), Real (SEM, 115.3-120.5 s)",
      "108.5-111.8 s: wire EDM cuts the parts free of the plate, the wire running along the plate just under them, "
      "sparks at the cut. 111.8-115.3 s: an E8 bar in the tensile grips stretches, necks and breaks (at 114.1 s, on "
      "the word 'break'). 115.3-120.5 s, from the words 'a microscope': a real "
      "SEM image of the lab's own ultrasonically atomized Al 4047 powder, a slow push-in. Inset: E8 bars, then "
      "Tensile, then Microscopy lit.",
      "three continuous moves: a slide along the wire, a slow push-in on the bar, a push-in on the SEM image",
      on_screen=[T(115.4, 120.3, "Real SEM: the lab's own Al 4047 powder", "credit")],
      inset="e8_bars>tensile>microscopy", stations=["edm", "tensile", "sem"], unreal=True,
      narration=[(108.8, "Wire EDM cuts the parts free. Bars are pulled until they neck and break, and a microscope "
                         "shows the structure behind each result.")],
      sources=["scene", "lab_sem"]),
    # ------------------------------------------------------------------------------------------------ P4 years
    S("Y1", "P4", 120.5, 128.5, "lab", "Simulated",
      "The room is built out: the empty room on day 0; the Shuttles, then the floor stations, then the robots "
      "appear group by group as a day counter runs to day 100 (the replay seed's room is ready on day 84).",
      "high wide, a slow 12-degree orbit",
      on_screen=[T(120.8, 128.3, "Day {day}", "counter")], unreal=True,
      narration=[(120.9, "Now, three simulated years. Over the first few months, the room is built out.")],
      sources=["twin", "scene"]),
    S("Y2", "P4", 128.5, 147.5, "lab", "Simulated",
      "Months as a time-lapse: day and night (a day a second for days 100-103, so each night reads as one, then "
      "faster, fading by 135 s to a steady dusk wash; never faster than 2 Hz), trays cycling at the openings, robot "
      "paths as fading trails, the sample archive filling (not in the PyVista cut: the archive is the storage trays "
      "inside the Shuttles, out of the wide's view). 128.5-135 s: the network inset grows (top right) and its nodes "
      "brighten with the twin's evaluation counts in 3 years, cheap nodes often and costly ones rarely, one count "
      "called out at a time. 135-147.5 s: one "
      "big chart on the right 45 %, in two parts on the same axes: 135-141.5 s, the best aluminum alloy found over "
      "time, while the narration says both labs reach the aluminum targets at about the same time; 141.5-147.5 s, "
      "from 'For copper', the best copper alloy found. Each: the median of 16 runs over the middle 8 of 16 runs "
      "(25th-75th percentile, from the day most runs have a result on the axis), the automated lab first, then the "
      "conventional lab; both labs on the same heuristic policy; the hardest target dashed. The lines are medians, "
      "not the replay seed: seed 11 is the slowest of the 16 automated runs to the hardest copper target (857 days, "
      "against the median of 349 that C1 shows).",
      "high wide, continuing the orbit, 10 degrees more, with a slight push-in",
      on_screen=[T(128.8, 134.9, "Day {day}", "counter"), T(129.3, 132.1, "Scheil, in-house HPC / 135 million runs / in 3 years", "callout"),
                 T(132.2, 135.0, "Gas atomization, $8k / 12 runs / in 3 years", "callout"),
                 T(135.0, 141.5, "Best aluminum alloy found", "chart_title"),
                 T(141.5, 147.3, "Best copper alloy found", "chart_title")],
      inset="counts", unreal=True,
      narration=[(128.9, "Cheap steps run thousands of times, and costly ones run only when the model expects them to "
                         "pay off."),
                 (135.0, "In sixteen simulated runs, both labs reach the aluminum targets at about the same time. "
                         "For copper, only the automated lab reaches the hardest target every time.")],
      sources=["twin"]),
    S("Y3", "P4", 147.5, 155.5, "lab", "Simulated",
      "The lab picture keeps running (the time-lapse continues); one big chart on the right 45 %: days to the first "
      "aluminum target in the conventional lab, network BO (pKGFN) against a standard GP, 16 simulated runs each "
      "(round 6c), medians with interquartile bars; the heuristic policy's median as a dashed line, labeled 'Heuristic: 82 days'.",
      "high wide, the orbit continuing",
      on_screen=[T(147.7, 155.1, "Days to the first aluminum target", "chart_title")],
      unreal=True,
      narration=[(147.65, "In a simulated conventional lab, the network model finds the first aluminum target two "
                         "months before a standard one.")],
      sources=["twin_policies"]),
    # ------------------------------------------------------------------------------------------------ P5 close
    S("C1", "P5", 155.5, 166.5, "lab", "Simulated",
      "A slow pull-back and rise over the whole lab, starting high over the Shuttles and above every overhead "
      "utility (over 11 m the whole way; checked per frame), with three numbers, one at a time, each pair labeled by "
      "lab and seed count, each up while the narration names it: days to the hardest copper target 349 (16 of 16 "
      "runs reach it) against 5 of 16 runs reaching it, which the narration does not name, during 'After three "
      "simulated years' (its panel comes up under Y3's, from 154.7 s, so it has time to read); alloys tested "
      "in 3 years 1,579 against 197 (medians of 16 runs) during 'has tested about eight times as many alloys'; cost "
      "per alloy with the build-out included $7,490 against $7,680 (medians) during 'counting what it took to build, "
      "each one cost about the same'.",
      "pull back and rise from high over the Shuttles to a high wide, above everything",
      on_screen=[T(155.1, 158.25, "Days to the hardest copper target", "caption"),
                 T(155.1, 158.25, "349 days, 16 of 16 runs | 5 of 16 runs reach it", "number"),
                 T(158.3, 162.0, "Alloys tested in 3 years", "caption"), T(158.3, 162.0, "1,579 | 197", "number"),
                 T(162.1, 166.3, "Cost per alloy, build-out included", "caption"),
                 T(162.1, 166.3, "$7,490 | $7,680", "number")],
      unreal=True,
      narration=[(155.9, "After three simulated years, the automated lab has tested about eight times as many alloys, "
                         "and counting what it took to build, each one cost about the same.")],
      sources=["twin"]),
    S("C2", "P5", 166.5, 170.5, "lab", "Simulated",
      "End card over the held high wide: the repo link and \"All results simulated\".",
      "the high wide, still drifting (2 % push-in)",
      on_screen=[T(166.7, 170.5, "github.com/vertical-cloud-lab/byu-vcl", "end"),
                 T(166.7, 170.5, "All results simulated", "end")],
      unreal=True, narration=[], sources=[]),
]


def check():
    t = 0.0
    for s in SHOTS:
        assert abs(s["start"] - t) < 1e-9, (s["id"], s["start"], t)
        assert s["end"] > s["start"]
        t = s["end"]
    assert t <= VIDEO["hard_cap_s"]
    for p in PARTS:
        inside = [s for s in SHOTS if s["part"] == p["id"]]
        assert inside[0]["start"] == p["start"] and inside[-1]["end"] == p["end"], p["id"]
    return t


def main():
    dur = check()
    out = HERE / "shots_v2.json"
    old = json.loads(out.read_text()) if out.exists() else None
    if old:                         # keep measured narration timings for unchanged lines
        timed = {(s["id"], n["text"]): n for s in old["shots"] for n in s["narration"]}
        for s in SHOTS:
            for n in s["narration"]:
                o = timed.get((s["id"], n["text"]))
                if o and "start" in o:
                    n.update({k: o[k] for k in ("start", "end", "cringe_score", "cringe_lint") if k in o})
    data = dict(title="v2: why, how, the lab doing it, years of it", issue=577, video=dict(VIDEO, duration_s=dur,
                frames=round(dur * FPS)),
                frame_rule="frame n shows t = n / 30 s; a shot owns frames [start*30, end*30)",
                tags={"Simulated": "every lab and twin frame", "Real": "real photos and footage",
                      "Render": "renders of reference parts"},
                text_rules={"min_px": 56, "title_px": 80, "chart_title_px": 64, "number_px": 120,
                            "caption_px": 56, "label_px": 56,
                            "note": "28 pt at 1080p is about 37 px; the floor here is 56 px for a projector"},
                layout={"chart_right_45": {"x": 1056, "y": 0, "w": 864, "h": 1080},
                        "inset_small": {"x": 1336, "y": 116, "w": 560, "h": 290, "note": "200 px network, then its node label"},
                        "inset_large": {"x": 1152, "y": 116, "w": 744, "h": 266, "note": "counts, with callouts below"},
                        "tag": {"x": 1608, "y": 22, "w": 288, "h": 76}},
                parts=PARTS, shots=SHOTS, sources=SOURCES)
    if old and "narration" in old:       # narrate_v2.py's summary (file, voice, loudness); re-run it after edits
        data["narration"] = old["narration"]
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    write_md(data)
    print(f"{len(SHOTS)} shots, {dur:.1f} s, {sum(len(n['text'].split()) for s in SHOTS for n in s['narration'])} "
          "narration words")


def write_md(d):
    L = ["# The Dec 18 video, v2: storyboard", "",
         "Issue 577. Written by `storyboard_v2.py`, which also writes `shots_v2.json` (the contract with the ORC "
         "session). 1920 × 1080 at 30 fps, "
         f"{d['video']['duration_s']:.0f} s ({int(d['video']['duration_s'] // 60)}:{int(d['video']['duration_s'] % 60):02d}); "
         "never over 3:00. **All lab and twin results are simulated.**", "",
         "Tags: \"Simulated\" on every lab and twin frame, \"Real\" on real photos and footage, \"Render\" on the "
         "reference-part renders. On-screen text is 56 px or larger (28 pt is about 37 px at 1080p), titles 80 px. One number or one "
         "curve at a time. The narration never reads on-screen text aloud.", ""]
    for p in d["parts"]:
        L += [f"## {p['id']}. {p['title']} ({fmt(p['start'])}-{fmt(p['end'])})", "",
              "| Shot | Time | Picture | Camera | On screen | Narration (anchor) | Sources |", "|---|---|---|---|---|---|---|"]
        for s in d["shots"]:
            if s["part"] != p["id"]:
                continue
            os_ = "<br>".join(f"{x['t'][0]:.1f}-{x['t'][1]:.1f}: {x['text']}" for x in s["on_screen"]) or "-"
            nar = "<br>".join(f"{n['anchor']:.1f} s: {n['text']}" for n in s["narration"]) or "-"
            src = ", ".join(s["sources"]) or "-"
            L.append(f"| {s['id']} ({s['kind']}; tag: {s['tag']}) | {s['start']:.1f}-{s['end']:.1f} s | "
                     f"{s['picture']} | {s['camera']} | {os_} | {nar} | {src} |")
        L.append("")
    L += ["## Sources", "", "| Key | What | Where |", "|---|---|---|"]
    for k, v in d["sources"].items():
        L.append(f"| {k} | {v['what']} | {v['url']} |")
    L.append("")
    (HERE / "storyboard_v2.md").write_text("\n".join(L))


def fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


if __name__ == "__main__":
    main()
