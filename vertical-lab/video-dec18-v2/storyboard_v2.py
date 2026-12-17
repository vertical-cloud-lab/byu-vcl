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
frame, "Real" on real photos and footage, "Render" on renders of reference parts; on-screen text at 28 pt equivalent
or more (37 px body, 80 px titles, about 56 px cap height); one number or one curve at a time; narration never reads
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
    "nasa_pogo": dict(what="NASA: the RS-25 pogo accumulator assembly, printed; 127 welds in the old design, 4 in the "
                           "printed one", url="(filled from the research notes, see storyboard_v2.md)"),
    "aero_refs": dict(what="vertical-cloud-lab/aerospace-am-reference-parts: renders of printed aerospace reference "
                           "parts", url="https://github.com/vertical-cloud-lab/aerospace-am-reference-parts"),
    "usgs_mcs": dict(what="USGS Mineral Commodity Summaries 2025, net import reliance (2024)",
                     url="https://pubs.usgs.gov/publication/mcs2025"),
    "al_elements": dict(what="elements in registered aluminum alloys (wrought and cast designations, plus the "
                             "printable Al-Sc-Zr, Al-Ce and Al-Fe-Ni families)",
                        url="see network_v2.py AL_ELEMENTS"),
    "gas_atom": dict(what="gas atomization: at least 50 kg of melt and about $25k per composition (Sterling's talks)",
                     url="(talk slides, MS&T 2026 and MRS Fall 2026)"),
    "space": dict(what="composition space: 16 elements on a 0.1 wt % grid, about 1e14 compositions; about 1e38 with "
                       "20+ print parameters (Sterling's talks)", url="(talk slides)"),
    "us_vs_gas": dict(what="ultrasonic versus gas atomization: batch and cost per run (Sterling's talks); vibration "
                           "frequency", url="(talk slides; see storyboard_v2.md for the published numbers)"),
    "lab_footage": dict(what="the lab's own ultrasonic atomizer, 630 bronze run k7m2q9, 2026-10-27 (DAL #219): the "
                             "melt jet landing on the plate and atomizing",
                        url="https://youtu.be/2brsz-90seg (vertical-lab/out/footage/nab_pour1.mp4)"),
    "lab_sem": dict(what="the lab's own Al 4047 powder, ultrasonically atomized (run c3k0n5, 2026-10-22, DAL #159), "
                         "SEM at 5 kV (DAL #157)", url="vertical-lab/out/footage/sem_c3k0n5_1.png"),
    "lab_jars": dict(what="the lab's own sieved 630 bronze powder, three size cuts (DAL #219)",
                     url="vertical-lab/out/footage/nab_k7m2q9_sieved_three_jars.jpg"),
    "network": dict(what="the function network and its step prices: DAL benchmarks/partial_kgfn and the twin's own "
                         "step costs (PR 427); planning estimates", url="network_v2.py"),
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
    """An on-screen text item: role title (80 px), number (120-160 px), caption (44 px), label (37 px)."""
    return dict(t=[float(t0), float(t1)], text=text, role=role)


PARTS = [
    dict(id="P1", title="Why", start=0.0, end=33.0),
    dict(id="P2", title="How: ultrasonic atomization and a priced network", start=33.0, end=79.0),
    dict(id="P3", title="The lab doing it", start=79.0, end=124.0),
    dict(id="P4", title="Years of it", start=124.0, end=151.0),
    dict(id="P5", title="Close", start=151.0, end=166.0),
]

SHOTS = [
    # ------------------------------------------------------------------------------------------------ P1 why
    S("W1", "P1", 0.0, 11.0, "graphic", "Real (photo), Render (reference parts)",
      "Printed flight hardware. 0-6.5 s: NASA's photo of the printed RS-25 pogo accumulator, a slow push-in (Ken Burns). "
      "6.5-11 s: cross-fade to renders of printed aerospace reference parts (aerospace-am-reference-parts), a slow pan.",
      "2D: continuous 6 % push-in on the photo, then a slow lateral pan across the renders; no hold over 6 s",
      on_screen=[T(0.4, 4.4, "A vertical lab for alloy discovery", "title"), T(4.6, 10.6, "127 welds  →  4", "number"),
                 T(0.0, 6.5, "NASA (public domain)", "credit"), T(6.5, 11.0, "Reference parts, rendered", "credit")],
      narration=[(1.0, "Metal printing already pays off in flight hardware."),
                 (4.8, "Printing this rocket engine part removed almost all of its welds.")],
      sources=["nasa_pogo", "aero_refs"]),
    S("W2", "P1", 11.0, 22.0, "graphic", "none (chart)",
      "A periodic table. 11-14 s: the table fades in gray, then the elements found in aluminum alloys (about 30) light "
      "up blue. 14-19 s: the ones the US imports 80 % or more of get a red ring. 19-22 s: push in on scandium.",
      "2D: slow push-in on the table (4 %), then a 2.5 s ease into Sc",
      on_screen=[T(11.3, 21.7, "Elements in aluminum alloys", "caption"),
                 T(14.2, 21.7, "80 % or more imported (US, 2024)", "legend")],
      narration=[(11.5, "But the aluminum alloys that print well depend on elements the country mostly imports, "
                        "such as scandium.")],
      sources=["al_elements", "usgs_mcs"]),
    S("W3", "P1", 22.0, 33.0, "graphic", "none (diagram)",
      "The cost of one try, then the size of the space. 22-27.5 s: a gas atomization tower drawn to scale beside a "
      "person, a 50 kg melt; one number at a time. 27.5-33 s: a grid of dots zooming out until it becomes a haze, with "
      "one number at a time.",
      "2D: the tower drawing pans up; the dot field zooms out continuously",
      on_screen=[T(22.4, 24.9, "≥ 50 kg per composition", "number"), T(25.0, 27.5, "≈ $25,000 per composition", "number"),
                 T(27.7, 30.4, "10¹⁴ compositions", "number"), T(27.7, 30.4, "16 elements, 0.1 wt % steps", "caption"),
                 T(30.5, 32.8, "10³⁸ with print settings", "number"), T(30.5, 32.8, "20+ process parameters", "caption")],
      narration=[(22.5, "And each new composition is costly to make the usual way, so few are tried, in a space far "
                        "too large to test one by one.")],
      sources=["gas_atom", "space"]),
    # ------------------------------------------------------------------------------------------------ P2 how
    S("H1", "P2", 33.0, 48.0, "graphic+footage", "Real (left, lab footage), none (diagrams)",
      "Ultrasonic versus gas, side by side. Left: the lab's own ultrasonic atomizer, the melt jet landing on the "
      "vibrating plate and spraying (real footage, 7.5 s, slowed to fill), over a drawn schematic of a crucible "
      "dripping onto a plate vibrating at about 40 kHz. Right: a gas atomization tower schematic, a gas jet breaking "
      "a falling stream into a plume. Then one comparison at a time under each: batch, then cost per run.",
      "2D: the footage plays at 0.6x with a slow push-in; the schematics animate continuously",
      on_screen=[T(33.3, 47.7, "Ultrasonic", "header"), T(33.3, 47.7, "Gas", "header"),
                 T(35.0, 39.0, "~40 kHz", "label"),
                 T(39.2, 43.4, "100-1,000 g per run", "number"), T(39.2, 43.4, "≥ 50 kg per run", "number"),
                 T(43.5, 47.7, "$300-1,500 per run", "number"), T(43.5, 47.7, "$8,000-25,000 per run", "number")],
      narration=[(33.5, "Ultrasonic atomization makes powder in small batches, in house. Melt drips onto a vibrating "
                        "plate and leaves as fine droplets."),
                 (41.6, "Gas atomization needs a large melt for every composition.")],
      sources=["lab_footage", "us_vs_gas", "gas_atom"]),
    S("H2", "P2", 48.0, 79.0, "graphic", "Simulated (twin's prices, planning estimates)",
      "The function network, the hero graphic (network_v2.py). 48-54 s: the eight-stage spine draws left to right "
      "(inputs, CALPHAD, atomize, powder QC, print, test structures, measure, qualify). 54-62 s: it opens into the "
      "full network, 19 priced nodes, the prices arriving as a cost ladder. 62-70 s: a small model (mean and band) "
      "appears on each node, and the uncertainty flows downstream along the edges. 70-79 s: partial evaluation: the "
      "$1 Scheil node lights up while the $1k tensile-bar build stays gray; a picker steps through nodes one at a "
      "time by expected gain per dollar.",
      "2D: one continuous slow zoom (spine close, then the whole network, then a drift toward CALPHAD)",
      on_screen=[T(48.2, 78.7, "(node names and prices, 37 px; see network_v2.py)", "network")],
      narration=[(48.4, "Making and testing an alloy is a network of steps, each with its own price."),
                 (55.0, "Simulations cost almost nothing, but builds and tests can cost a thousand times more."),
                 (62.6, "We give every step its own model, and its uncertainty flows on to the steps after it."),
                 (70.0, "The loop pays for whichever step promises the most gain per dollar. We pick which step to "
                        "pay for next, as well as which alloy.")],
      sources=["network", "twin"]),
    # ------------------------------------------------------------------------------------------------ P3 lab
    S("L1", "P3", 79.0, 85.4, "lab", "Simulated",
      "The doser. Unit 0 (MiR250 + UR10e) arrives with the sample carrier; powder pours from the doser's outlet into "
      "a cup (a particle stream). Network inset (top right): Dose lit.",
      "dolly in toward the doser from the aisle, about 2.5 m to 1.6 m, eye height 1.6 m",
      on_screen=[], inset="dose", stations=["doser", "mir250_ur10e"], unreal=True,
      narration=[(79.4, "In the lab, a mobile robot carries the samples, and first the doser weighs out the powders.")],
      sources=["scene"]),
    S("L2", "P3", 85.4, 90.0, "lab", "Simulated",
      "The press. The ram comes down on the die and the charge comes out as a solid puck. Inset: Charge lit.",
      "slow arc around the press, 15 degrees",
      inset="press", stations=["press"], unreal=True,
      narration=[(85.7, "Next, a press turns them into a solid charge.")], sources=["scene"]),
    S("L3", "P3", 90.0, 97.0, "closeup", "Simulated",
      "The ultrasonic atomizer in cutaway: the charge melts in the crucible, melt drips onto the sonotrode's plate, "
      "and a spray of droplets flies off and falls as powder. Inset: Atomize (ultrasonic) lit.",
      "close orbit of the cutaway, 25 degrees, slight rise",
      inset="atomize_us", stations=["atomizer"], unreal=True,
      narration=[(90.3, "Then the charge melts and drips onto the vibrating plate, which throws it off as fine powder.")],
      sources=["scene", "lab_footage"]),
    S("L4", "P3", 97.0, 102.0, "lab", "Simulated",
      "The sieve stack shaking; powder falls through. Inset: Powder QC lit.",
      "push in and down on the sieve stack",
      inset="powder_qc", stations=["sieve"], unreal=True,
      narration=[(97.3, "Sieves keep the sizes a printer can spread.")], sources=["scene"]),
    S("L5", "P3", 102.0, 112.0, "closeup", "Simulated",
      "One build plate with every print type: single tracks, thin walls, 5 mm cubes, the ISO 52902 artifact and E8 "
      "tensile bars. The laser spot traces a layer (102-107 s), then a label appears by each part type, one at a "
      "time, naming the test it feeds (107-112 s). Inset: Print lit, then each test-structure node in turn.",
      "orbit 30 degrees around the plate, descending from 55 to 35 degrees elevation",
      on_screen=[T(107.0, 108.0, "Single tracks → melt pool", "label"), T(108.0, 109.0, "Thin walls → cracking", "label"),
                 T(109.0, 110.0, "Cubes → density", "label"), T(110.0, 111.0, "Artifact → geometry", "label"),
                 T(111.0, 111.9, "E8 bars → tensile", "label")],
      inset="print", stations=["lpbf"], unreal=True,
      narration=[(102.3, "One build plate holds every kind of test part, and each shape feeds its own measurement.")],
      sources=["scene", "network"]),
    S("L6", "P3", 112.0, 124.0, "closeup", "Simulated (112-120.5 s), Real (SEM, 120.5-124 s)",
      "112-115.5 s: wire EDM cuts the parts free of the plate (the wire runs along the plate's base). 115.5-120.5 s: "
      "an E8 bar in the tensile grips necks and breaks. 120.5-124 s: a real SEM image of the lab's own ultrasonically "
      "atomized Al 4047 powder, a slow push-in. A mobile robot crosses behind in the first beat. Inset: EDM, then "
      "Tensile, then Microstructure lit.",
      "three continuous moves: a slide along the wire, a slow push-in on the bar, a push-in on the SEM image",
      on_screen=[T(120.6, 123.8, "Real SEM: the lab's own powder", "credit")],
      inset="edm>tensile>microstructure", stations=["edm", "tensile", "sem"], unreal=True,
      narration=[(112.3, "Wire EDM cuts the parts free. Bars are pulled until they neck and break, and a microscope "
                         "shows the structure behind each result.")],
      sources=["scene", "lab_sem"]),
    # ------------------------------------------------------------------------------------------------ P4 years
    S("Y1", "P4", 124.0, 132.0, "lab", "Simulated",
      "The room is built out: day 0 shows the empty room; the Shuttles, then the stations, then the robots appear "
      "group by group as a day counter runs to day 100 (the replay seed's room is ready on day 84).",
      "high wide, a slow 12-degree orbit",
      on_screen=[T(124.3, 131.8, "Day {day}", "counter")], inset=None, unreal=True,
      narration=[(124.4, "Now, three simulated years. Over the first few months, the room is built out.")],
      sources=["twin", "scene"]),
    S("Y2", "P4", 132.0, 151.0, "lab", "Simulated",
      "Months as a time-lapse: day and night, trays cycling at the openings, robot paths as fading trails, the sample "
      "archive filling. 132-139 s: the network inset grows (top right) and counts evaluations per node, cheap "
      "nodes often and costly ones rarely. 139-151 s: one big chart on the right 45 %: the best copper alloy found "
      "over time, the automated lab's typical run over its band of 16 runs, then the conventional lab's.",
      "high wide, continuing the orbit, 10 degrees more, with a slight push-in",
      on_screen=[T(132.3, 150.8, "Day {day}", "counter"), T(139.0, 150.8, "Best copper alloy found", "chart_title")],
      inset="counts", unreal=True,
      narration=[(132.5, "Cheap steps run thousands of times, and costly ones run only when the model expects them to "
                         "pay off."),
                 (139.0, "In sixteen simulated runs, both labs reach the aluminum targets at about the same time. "
                         "For copper, only the automated lab reaches the hardest target every time.")],
      sources=["twin"]),
    # ------------------------------------------------------------------------------------------------ P5 close
    S("C1", "P5", 151.0, 162.0, "lab", "Simulated",
      "A slow pull-back and rise over the whole lab (a path clear of every column; checked per frame), with three "
      "numbers, one at a time, each pair labeled by lab and seed count.",
      "pull-back and rise from the Shuttles to a high wide, over the open aisle",
      on_screen=[T(151.3, 154.8, "Alloys tested in 3 years", "caption"), T(151.3, 154.8, "{alloys}", "number"),
                 T(154.9, 158.4, "Cost per alloy, build-out included", "caption"),
                 T(154.9, 158.4, "{cost_per_alloy}", "number"),
                 T(158.5, 161.8, "Days to the hardest copper target", "caption"),
                 T(158.5, 161.8, "{days_to_target}", "number")],
      unreal=True,
      narration=[(151.4, "After three simulated years, the automated lab has tested about eight times as many alloys, "
                         "and counting what it took to build, each one cost about the same.")],
      sources=["twin"]),
    S("C2", "P5", 162.0, 166.0, "lab", "Simulated",
      "End card over the held high wide: the repo link and \"All results simulated\".",
      "the high wide, still drifting (2 % push-in)",
      on_screen=[T(162.2, 166.0, "github.com/vertical-cloud-lab/byu-vcl", "end"),
                 T(162.2, 166.0, "All results simulated", "end")],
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
                text_rules={"title_px": 80, "number_px": 120, "caption_px": 44, "label_px": 37,
                            "note": "28 pt at 1080p is about 37 px; titles about 56 px cap height"},
                layout={"chart_right_45": {"x": 1056, "y": 0, "w": 864, "h": 1080},
                        "inset_small": {"x": 1392, "y": 96, "w": 504, "h": 284},
                        "inset_large": {"x": 1152, "y": 96, "w": 744, "h": 420},
                        "tag": {"x": 1700, "y": 28, "w": 192, "h": 44}},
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
         "reference-part renders. On-screen text is 37 px or larger (28 pt at 1080p), titles 80 px. One number or one "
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
