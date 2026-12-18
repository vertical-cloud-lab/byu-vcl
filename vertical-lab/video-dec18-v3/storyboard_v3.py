#!/usr/bin/env python3
"""The v3 storyboard for the Dec 18 video (issue 577): shots_v3.json and storyboard_v3.md, from v2's shots_v2.json and
timemap_v3.py.

    python3 storyboard_v3.py       # writes shots_v3.json and storyboard_v3.md (keeps the narration timings that
                                   # narrate_v3.py has measured, matched on shot and line text)

What v3 changes (Sterling's notes on v2, issue 577, 2026-12-18):

1. The atomizer is the lab's real machine. H1's drawing and L3's close-up showed a generic chamber with a level plate
   under a dripping crucible. v3 draws the lab's own model of its ultrasonic atomizer (vertical-lab/repowder/model.py:
   the crucible in its coil, the sealing rod, the nozzle, the chamber with its 45-degree floor, the stack coming in
   through the door with the plate at 45 degrees, the outlet cone and the cup), cut away at its mid-plane, with the
   outlet cone from DAL's measured STEP. A thin stream lands on the plate and droplets fly off its face.
2. The wire EDM shows the catch. The bar comes free, lands in its catch, and the robot picks it up by a grip end.
3. The real footage plays as video, full frame, for 9 s, with its own sound (H1a), before the comparison (H1b).
4. The twin's numbers (Y2, Y3, C1) come from one file, numbers_v3.json, so new numbers drop in.

Everything else is v2's, played at v2's content and speed (timemap_v3.py), so v2's frames can be reused.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "video-dec18-v2"
sys.path.insert(0, str(HERE))
import timemap_v3 as TM  # noqa: E402

FPS = 30
V2SHOTS = json.loads((V2 / "shots_v2.json").read_text())
NUMBERS = json.loads((HERE / "numbers_v3.json").read_text()) if (HERE / "numbers_v3.json").exists() else {}

SOURCES_NEW = {
    "repowder_model": dict(
        what="the lab's own model of its ultrasonic atomizer (byu-vcl vertical-lab/repowder/model.py, issue 124's "
             "port): every part from video frames, measurements on the machine and the maker's figures, cut at "
             "the furnace axis. The plate at 45 degrees and the upper sonotrode are measured (DAL #159, #161); the "
             "crucible, coil and chamber are scaled; see README_v3 'Atomizer geometry'",
        url="vertical-lab/repowder/model.py"),
    "dal_cone": dict(
        what="the outlet cone, measured: KF-50 flange OD 75.89 mm, bore 48.88 mm, sealing face 240 mm above the floor "
             "(DAL atomizer-collection-cup, cad/out/machine_cone_section.step)",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/main/atomizer-collection-cup"),
    "footage_h1a": dict(
        what="the lab's own atomizer, 10 Nov 2026, 630 bronze, a phone video through the view port: the jet lands on "
             "the plate's tip and sprays (YouTube A9JGApq1X-A, 0:32-0:47; DAL #219). In this cut: DAL's excerpt of "
             "it, at its own frame rate (docs/static/videos/teaser.mp4, its middle panel)",
        url="https://youtu.be/A9JGApq1X-A"),
    "edm_catch": dict(
        what="the wire EDM's catches (byu-vcl PR 328: vertical-lab/edm_orientations.py, notes/edm_orientations.md) and "
             "the machining cell's route (round 21, PR 526)",
        url="vertical-lab/edm_orientations.py"),
}


def S(id, part, kind, tag, picture, camera, *, on_screen=(), narration=(), sources=(), stations=(), inset=None,
      unreal=False, notes=""):
    a, b = TM.SPAN3[id]
    return dict(id=id, part=part, start=a, end=b, frames=[round(a * FPS), round(b * FPS)], kind=kind, tag=tag,
                picture=picture, camera=camera, on_screen=list(on_screen),
                narration=[dict(anchor=float(t), text=x) for t, x in narration], sources=list(sources),
                stations=list(stations), inset=inset, unreal=unreal, notes=notes, source="new (v3)")


def T(t0, t1, text, role="caption"):
    return dict(t=[round(float(t0), 2), round(float(t1), 2)], text=text, role=role)


def at(shot, dt):
    return round(TM.SPAN3[shot][0] + dt, 2)


# ------------------------------------------------------------------------------------------------ the new shots
H1A = S("H1a", "P2", "footage", "Real (the lab's footage)",
        "The lab's own atomizer at work, full frame, at its own frame rate: through the view port, the melt jet lands "
        "on the tip of the tilted plate and throws a wide spray of droplets. The video is portrait, so it stands in "
        "the middle at full height over a blurred, darkened copy of itself. Its own sound plays; no narration until "
        "the last second, when the voice comes in over the footage's sound, which ducks under it.",
        "the footage's own (a phone held at the view port), a 3 % push-in",
        on_screen=[T(at("H1a", 0.4), at("H1a", 8.7), "Real footage: the lab's atomizer, Nov 10, 2026", "caption")],
        narration=[],
        sources=["footage_h1a", "lab_footage"])

H1B = S("H1b", "P2", "closeup+graphic", "Simulated (left, the lab's model), none (right, a schematic)",
        "Ultrasonic against gas. Left 55 %: the lab's model of its ultrasonic atomizer, cut away at its mid-plane "
        "(repowder/model.py): the crucible in its coil, the sealing rod up, a thin stream falling to the plate at 45 "
        "degrees, droplets flying off its face and running down the 45-degree floor to the outlet cone and the cup. "
        "Right: a gas atomization tower as a schematic (a melt stream broken up by a ring of gas jets, a plume), "
        "with a person for scale. One comparison at a time under each, while the narration names it: '~40 kHz' by "
        "the plate, then the batch per run, then the cost per run.",
        "left: a slow 8-degree arc around the cutaway, from the crucible down to the plate; right: 2D",
        on_screen=[T(at("H1b", 0.2), at("H1b", 12.6), "Ultrasonic", "title"),
                   T(at("H1b", 0.2), at("H1b", 12.6), "Gas", "title")],
        narration=[],
        sources=["repowder_model", "dal_cone", "us_vs_gas", "gas_atom"], stations=["atomizer"], unreal=True)

L3 = S("L3", "P3", "closeup", "Simulated",
       "The lab's model of its ultrasonic atomizer, cut away at its mid-plane (repowder/model.py), at 1:1: the charge "
       "molten in the crucible inside the induction coil, the sealing rod lifted, a thin stream falling from the "
       "nozzle onto the tungsten-coated plate at 45 degrees, the plate vibrating (exaggerated), droplets thrown off "
       "its face, freezing in the argon and running down the 45-degree floor into the measured outlet cone (DAL's "
       "STEP) and the cup. The spray is slowed to about a fifth. Inset: Ultrasonic lit.",
       "one continuous move: from the crucible and coil, down the stream to the plate, then back to show the floor "
       "and the cone (within 25 degrees of square to the cut, so the cut faces face the camera)",
       narration=[],
       sources=["repowder_model", "dal_cone", "footage_h1a"], stations=["atomizer"], inset="ultrasonic", unreal=True)

L6A = S("L6a", "P3", "closeup", "Simulated",
        "The wire EDM cuts the E8 bars free of the build plate, the brass wire running between its guides, sparks at "
        "the cut. Each bar comes free and drops into its catch below the plate; then the robot's gripper comes in and "
        "picks one bar up by its grip end and lifts it out. The catch follows byu-vcl PR 328's design (see README_v3).",
        "two continuous moves: along the wire as it cuts, then down to the catch as the bar lands and the gripper "
        "picks it",
        narration=[],
        sources=["edm_catch", "scene"], stations=["edm"], inset="e8_bars", unreal=True)

NEW = {"H1a": H1A, "H1b": H1B, "L3": L3, "L6a": L6A}

# The narration for the new shots and the changed lines (anchors in v3 seconds; narrate_v3.py places and checks them).
# Every line must pass cringe-filter score -c any below zero with no lint findings.
NEW_LINES = {
    "H1b": [(at("H1a", 8.0), "Ultrasonic atomization makes powder in small batches, in house. A thin stream of melt "
                             "lands on a vibrating plate and leaves as fine droplets."),
            (at("H1b", 8.6), "Gas atomization needs a large melt for every composition.")],
    "L3": [(at("L3", 0.3), "Then the charge melts and runs onto the vibrating plate in a thin stream, and the plate "
                           "throws it off as fine powder.")],
    "L6a": [(at("L6a", 0.3), "Wire EDM cuts the parts free. Each bar drops into a catch, and the robot picks it up.")],
    # v2's L6 line, its second half, placed so that "break" lands on the bar's break (L6b + 2.3 s)
    "L6b": [(at("L6b", -0.6), "Bars are pulled until they neck and break, and a microscope shows the structure behind "
                              "each result.")],
}


def mapped_v2_shot(s2, v3id):
    """A v2 shot's entry at its v3 times: on-screen text and narration anchors moved through the time map."""
    a3, b3 = TM.SPAN3[v3id]
    d = json.loads(json.dumps(s2))
    d.update(id=v3id, start=a3, end=b3, frames=[round(a3 * FPS), round(b3 * FPS)])
    pieces = [p for p in TM.PIECES if p[0] == v3id]
    d["source"] = "v2 " + s2["id"] + " " + ", ".join(
        f"{p[4]:.1f}-{p[5]:.1f} s ({p[1]})" for p in pieces)

    def m(t2):
        t3 = TM.from_v2(t2, v3id)
        if t3 is None:                    # in a warp piece: the nearest v3 instant
            best = min(pieces, key=lambda p: 0 if p[4] <= t2 <= p[5] else min(abs(t2 - p[4]), abs(t2 - p[5])))
            if best[1] == "warp":
                lo, hi = best[2], best[3]
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if TM.to_v2(mid) < t2:
                        lo = mid
                    else:
                        hi = mid
                t3 = (lo + hi) / 2
            else:
                t3 = best[2] + (t2 - best[4])
        return round(min(max(t3, a3), b3), 2)
    d["on_screen"] = [dict(o, t=[m(o["t"][0]), m(o["t"][1])]) for o in s2.get("on_screen", [])]
    d["narration"] = [dict(anchor=m(n["anchor"]), text=n["text"]) for n in s2.get("narration", [])]
    return d


def main():
    v2 = {s["id"]: s for s in V2SHOTS["shots"]}
    shots = []
    for sid, a3, b3 in TM.shots():
        if sid in NEW:
            d = json.loads(json.dumps(NEW[sid]))
        elif sid in ("L6b", "L6c"):
            d = mapped_v2_shot(v2["L6"], sid)
            d["narration"] = []
            if sid == "L6b":
                d.update(tag="Simulated", picture="An E8 bar in the tensile grips stretches, necks and breaks (on the "
                         "word 'break'), as v2's L6 111.8-115.3 s.", inset="tensile",
                         camera="a slow push-in on the bar")
                d["on_screen"] = []
            else:
                d.update(tag="Real (SEM)", picture="A real SEM image of the lab's own ultrasonically atomized Al 4047 "
                         "powder, a slow push-in, then down to dark (v2's L6 115.3-120.5 s, 1.11x).",
                         inset="microscopy", camera="a push-in on the SEM image")
                d["on_screen"] = [o for o in d["on_screen"] if "SEM" in o["text"]]
        else:
            d = mapped_v2_shot(v2[sid], sid)
        for t, x in NEW_LINES.get(sid, []):
            d["narration"].append(dict(anchor=t, text=x))
        if sid in ("Y2", "Y3", "C1") and NUMBERS.get("narration", {}).get(sid):
            d["narration"] = [dict(anchor=TM.from_v2(n["anchor_v2"], sid), text=n["text"])
                              for n in NUMBERS["narration"][sid]]
            d["numbers"] = "numbers_v3.json"
        d["v3_pieces"] = [dict(kind=p[1], t3=[p[2], p[3]], t2=[p[4], p[5]] if p[4] is not None else None)
                          for p in TM.PIECES if p[0] == sid]
        shots.append(d)
    # keep timings narrate_v3.py measured (same shot, same text)
    old = {}
    out = HERE / "shots_v3.json"
    if out.exists():
        for s in json.loads(out.read_text())["shots"]:
            for n in s.get("narration", []):
                old[(s["id"], n["text"])] = n
    for s in shots:
        for n in s["narration"]:
            o = old.get((s["id"], n["text"]))
            if o:
                for k in ("start", "end", "cringe_score", "cringe_lint"):
                    if k in o:
                        n[k] = o[k]
    parts = [dict(id="P1", title="Why", start=0.0, end=TM.SPAN3["W3"][1]),
             dict(id="P2", title="How: ultrasonic atomization and a priced network", start=TM.SPAN3["H1a"][0],
                  end=TM.SPAN3["H2"][1]),
             dict(id="P3", title="The lab doing it", start=TM.SPAN3["L1"][0], end=TM.SPAN3["L6c"][1]),
             dict(id="P4", title="Years of it", start=TM.SPAN3["Y1"][0], end=TM.SPAN3["Y3"][1]),
             dict(id="P5", title="Close", start=TM.SPAN3["C1"][0], end=TM.TOTAL)]
    sources = dict(V2SHOTS["sources"])
    sources.update(SOURCES_NEW)
    data = dict(title="v3: the real atomizer, the EDM catch, the real footage with its sound",
                issue=577, video=dict(width=1920, height=1080, fps=FPS, target_s=165.0, hard_cap_s=180.0,
                                      duration_s=TM.TOTAL, frames=int(round(TM.TOTAL * FPS))),
                frame_rule=V2SHOTS["frame_rule"], tags=V2SHOTS["tags"], text_rules=V2SHOTS["text_rules"],
                layout=V2SHOTS["layout"], parts=parts, shots=shots, sources=sources,
                time_map="timemap_v3.py: v3 time -> v2 time for every v2 piece (lin: 1:1, warp: C1, faster in the "
                         "middle, only where nothing is said); new: H1a, H1b, L3, L6a",
                narration=(json.loads(out.read_text()).get("narration") if out.exists() else None))
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    write_md(data)
    print(f"wrote {out.name} and storyboard_v3.md: {len(shots)} shots, {TM.TOTAL:.1f} s")


def write_md(d):
    L = ["# The Dec 18 video, v3: storyboard", "",
         "Issue 577. Written by `storyboard_v3.py` from v2's `shots_v2.json` and `timemap_v3.py`; it also writes "
         f"`shots_v3.json`. 1920 × 1080 at 30 fps, {d['video']['duration_s']:.1f} s "
         f"({int(d['video']['duration_s'] // 60)}:{d['video']['duration_s'] % 60:04.1f}); never over 3:00. "
         "**All lab and twin results are simulated.**", "",
         "v3 keeps v2's rules: tags (Simulated, Real, Render), on-screen text 56 px or more, one number or one curve "
         "at a time, no static hold over 6 s, no camera inside geometry, and every changed narration line through "
         "`cringe-filter`. The **Source** column says where each shot's picture comes from: v2's frames through the "
         "time map, or new.", ""]
    for p in d["parts"]:
        L += [f"## {p['id']}. {p['title']} ({p['start']:.1f}-{p['end']:.1f} s)", "",
              "| Shot | Time | Source | Picture | Camera | On screen | Narration (anchor) |", "|---|---|---|---|---|---|---|"]
        for s in d["shots"]:
            if not (p["start"] <= s["start"] < p["end"]):
                continue
            os_ = "<br>".join(f"{o['t'][0]:.1f}-{o['t'][1]:.1f}: {o['text']}" for o in s["on_screen"]) or "-"
            nar = "<br>".join(f"{n.get('start', n['anchor']):.1f} s: {n['text']}" for n in s["narration"]) or "-"
            L.append(f"| {s['id']} ({s['kind']}; tag: {s['tag']}) | {s['start']:.1f}-{s['end']:.1f} s | "
                     f"{s['source']} | {s['picture']} | {s['camera']} | {os_} | {nar} |")
        L.append("")
    L += ["## Sources", "", "| Key | What | Where |", "|---|---|---|"]
    for k, v in d["sources"].items():
        L.append(f"| {k} | {v['what']} | {v['url']} |")
    (HERE / "storyboard_v3.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
