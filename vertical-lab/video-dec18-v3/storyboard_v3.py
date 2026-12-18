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
        what="the lab's own model of its ultrasonic atomizer (byu-vcl vertical-lab/repowder/model.py), cut at the "
             "furnace axis. Measured on the machine: the stack's plate (4.71 x 0.82 in) and upper sonotrode "
             "(0.785 x 2.23 in, W-Ni-Fe), and the plate square to the stack at 45 degrees (DAL #159, formerly "
             "byu-vcl #261, 8 Oct 2026). Copied from DAL #152 (formerly #222): the crucible (Indutherm's GU500 section scaled to AMAZEMET's 225 cm3), sealing "
             "rod, holder arm and coil. Proportioned from training-video frames to the maker's envelope (1000 x 800 "
             "x 1600 mm): the chamber, its 45-degree floor, the furnace body (about +-15 %); see README 'Sources of "
             "the geometry'",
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
    "footage_h1a_sound": dict(
        what="the lab's own atomizer, 13 Nov 2026, a phone video by Gage Erickson attached to DAL #269, one handheld "
             "take with its own sound: the view port (the stream on the plate and its spray), a pan down to the "
             "collection cup glowing as powder falls in, and back. 1.6-10.6 s of its 18.5 s, with its sound "
             "(footage_v3_sound.json). This is the run whose collection cup failed (DAL #269)",
        url="https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269"),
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
        "The lab's own atomizer at work, full frame, continuous at 30 fps in real time (DAL's teaser footage of the "
        "Nov 10, 2026 run, footage_v3.json): through the view port, the melt stream lands on the plate and throws a "
        "spray of droplets. The clip is portrait, so it stands in the middle at full height over a blurred, darkened "
        "copy of itself. It plays on its own for 8 s, then the narration comes in over it. This clip has no sound "
        "track and YouTube refused this run's downloads of the original, so it plays silent. The second version "
        "(footage_v3_sound.json, fallback_v3_r2_sound.mp4) plays the Nov 13 run's clip from DAL #269 instead, with "
        "its own sound: the machine alone for 8 s, then ducked 14 dB under the voice and faded out over H1b's first "
        "1.5 s; its caption reads 'The lab's atomizer, Nov 13, 2026, real time'.",
        "the footage's own (a phone held at the view port)",
        on_screen=[T(at("H1a", 0.0), at("H1a", 9.0), "The lab's atomizer, Nov 10, 2026, real time", "caption")],
        narration=[],
        sources=["footage_h1a", "footage_h1a_sound", "lab_footage"])

H1B = S("H1b", "P2", "closeup+graphic", "Simulated (left, the lab's model), none (right, a schematic)",
        "Ultrasonic against gas. Left 55 %: the lab's model of its ultrasonic atomizer, cut away at its mid-plane "
        "(repowder/model.py, with DAL's measured outlet cone and collection cup): the crucible in its coil, the "
        "sealing rod up, a thin stream falling to the plate at 45 degrees, droplets leaving its face (along its "
        "normal: up and to the right, as in the footage) and running down the 45-degree floor to the cone and the "
        "cup. Right 45 %: a gas atomizer as a schematic (v2's: a melt stream broken up by a ring of gas jets into a "
        "plume). One comparison at a time, while the narration names it: 'Plate, ~40 kHz' by the plate, then the "
        "melt per run, then the cost per run.",
        "left: one slow push-in from the whole machine to the furnace and the chamber (3.5 to 2.5 m, 8 degrees of "
        "arc); right: 2D",
        on_screen=[T(at("H1b", 0.2), at("H1b", 12.6), "Ultrasonic", "title"),
                   T(at("H1b", 0.2), at("H1b", 12.6), "Gas", "title")],
        narration=[],
        sources=["repowder_model", "dal_cone", "us_vs_gas", "gas_atom"], stations=["atomizer"], unreal=True)

L3 = S("L3", "P3", "closeup", "Simulated",
       "The lab's model of its ultrasonic atomizer, cut away at its mid-plane (repowder/model.py), at 1:1: the charge "
       "molten in the crucible inside the induction coil, the sealing rod lifted, a thin stream falling from the "
       "nozzle onto the plate at the end of the ultrasonic stack, at 45 degrees, the stack shaking (exaggerated), "
       "droplets thrown off the plate's face, freezing in the argon, running down the 45-degree floor and falling "
       "through the measured outlet cone (DAL's STEP) into the collection cup (DAL's stock cup), where a heap grows. "
       "The spray is slowed to about a fifth. Labels: Melt, Plate ~40 kHz, Powder to the cup. Inset: Ultrasonic lit.",
       "one continuous move: from the crucible and coil, down the stream to the plate (from above and to the left: "
       "from straight in front the plate is edge-on), then back to show the floor, the cone and the cup",
       narration=[],
       sources=["repowder_model", "dal_cone", "footage_h1a"], stations=["atomizer"], inset="ultrasonic", unreal=True)

L6A = S("L6a", "P3", "closeup", "Simulated",
        "The build plate stands on edge against an angle plate, its face to the camera. The wire EDM's vertical brass "
        "wire slices across the face, sparks at the cut, and cuts the three E8 bars off it. Each bar drops into its "
        "slot in the catch under the plate (PR 328's comb with ejector pins) and leans in it. The wire parks; an "
        "ejector pin lifts the outer bar 65 mm; the UR10e on the MiR250 comes in level, closes on the bar's upper grip "
        "end, lifts it 75 mm and draws it out. The other parts stay on the plate (no catch is designed for them). "
        "Labels: Catch, Grip end. Inset: E8 bars lit; it steps aside from 112.4 s while the arm reaches in under it.",
        "one continuous move: from the front left along the cut, then out and up as the arm comes in",
        narration=[],
        sources=["edm_catch", "scene"], stations=["edm"], inset="e8_bars", unreal=True)

NEW = {"H1a": H1A, "H1b": H1B, "L3": L3, "L6a": L6A}

# The narration for the new shots and the changed lines (anchors in v3 seconds; narrate_v3.py places and checks them).
# Every line must pass cringe-filter score -c any below zero with no lint findings.
NEW_LINES = {
    # "drips" in v2 becomes "pours" (the rePOWDER's melt leaves the nozzle as a thin stream, not drops); "A thin stream
    # of melt lands on ..." scored +1.03 on cringe-filter, so the stream is named in L3's close-up instead
    "H1b": [(at("H1a", 8.0), "Ultrasonic atomization makes powder in small batches, in house. Melt pours onto a "
                             "vibrating plate and leaves as fine droplets."),
            (at("H1b", 7.8), "Gas atomization needs a large melt for every composition.")],
    "L3": [(at("L3", 0.3), "Then the charge melts and falls in a thin stream onto the vibrating plate, which throws it "
                           "off as fine powder.")],
    "L6a": [(at("L6a", 0.25), "Wire EDM cuts the bars free into a catch, and the robot picks each one up.")],
    # v2's L6 line, its second half: narrate_v3.py places it so that the pause after "break" starts as the bar breaks
    # (L6b + 2.3 s); it may run on into L6c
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
                for k in ("start", "end", "cringe_score", "cringe_lint", "from_v2", "bound_by"):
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
                narration=(json.loads(out.read_text()).get("narration") if out.exists() else None),
                cues=(json.loads(out.read_text()).get("cues", {}) if out.exists() else {}))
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
