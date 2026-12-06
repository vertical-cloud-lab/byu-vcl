"""Round 21 (#303, PR #318): the render list. render_r19.py's job table (render_r16.py's, with rounds 17's and 19's
changes) with the folder changed to out/r21/ (git-ignored), and every job that feeds the long-form put into a group:
A, B and C, three groups of about equal render time for round 21's three render runs, and R19, the clips round 19
drew (on today's scene already, but no render outlives its runner).

Sterling, 2026-12-05 (PR #318): "End with the list of clips that are still not on today's scene, each with the command
that renders it and a measured or estimated time, split into three groups of about equal render time. Part 2 uses
that list."

    python3 render_r21.py list [A|B|C|R19]     # each job: the round its frames are from, its scene, frames, minutes
    python3 render_r21.py table [A|B|C|R19]    # the same as a Markdown table, with each job's command
    python3 render_r21.py cmd JOB ...          # a job's render as one shell line
    python3 render_r21.py queue A | JOB ...    # start a group (stalest first) or the jobs named, detached, through
                                               # runner_guard.py: logs /tmp/rl21/, clips out/r21/, each auditing itself
    python3 render_r21.py check [A | JOB ...]  # outputs: frames, fps, and the inline audit's frames in collision
    python3 render_r21.py fabjoin              # the nine fabrication clips -> out/r21/fabrication_tour.mp4
    python3 render_r21.py collect              # chapter 2's spliced MP4 -> out/r21/alloy_atomize.mp4
    python3 render_r21.py basecams             # the two base-camera halves -> out/r21/base_cameras.mp4
    python3 render_r21.py supersedes [Q1 Q2]   # round 21's merge: what each queued job's render supersedes

Two heavy renders at once: `echo 2 > /tmp/vlab_slots/nslots` before queueing (runner_guard.py's default is three).

CLIPS says, for each job, which round drew the frames the long-form has today (out/collisions/round<N>_summary.json's
this_pass and recovered_from), what its scene is built on, and what a render on today's code would draw differently.
For most that is nothing: the picture is the same and only the file is old, cut out of a YouTube copy once for each
long-form since (round 15's clips three times, rounds 16's and 17's twice, round 18's once).

TIMED is from round 21's timing runs of 2026-12-05 on a 4-core GitHub runner, two jobs at a time. Each ran the job's
whole render as `queue` starts it (1280 x 720, the inline audit on), but drew and audited only every tenth frame and
kept nothing; the build, the clip's own code for every frame and the held frames ran in full. The estimate is that
run's time with the drawing and the audit scaled back up to every frame (a one-time cost, such as the audit's first
call building its collision world, is counted once). Six clips were also drawn whole in the same session: the
estimate came out between 15 % under and 20 % over (form4 54 s drawn and 46 estimated, tensile_h 60 and 61, safety 99
and 113, packaging 130 and 156, storage 286 and 320, vlm_services 424 and 423).
Read a job's minutes as one slot's time with another job beside it, give or take a fifth; a group's wall-clock at two
jobs at a time is about half its sum. Two were not sampled: the 2-D route diagrams (`dag`) were timed whole (67.5 s),
and the finale (timelapse.py) draws every frame itself, so its run was a plain render, stopped at frame 510 of 1,313
(1.84 s a frame so far and rising, 2.9 min before the first: about 45 min). Chapter 2's splice of the lab's footage
after its render is not in its minutes.

The ICP-MS clip and the scale-up stood on studio floors of their own, so they too drew the same picture; the plan's
first render run gives the ICP-MS station a place on the lab's floor first. Round 21 V2 (#516, notes/round21_v2.md) did
that and drew group A's first four on today's code: the two corrosion clips, the ICP-MS clip on its patch of the floor
and the scale-up on the lab's south half (their round is 21 below). The whole-lab jobs whose picture that floor work
changes say so in their last field. The night pass (floor_pass.py, 2-D) is committed (out/mp4/floor_pass.mp4), so it is
not a job here.
"""
from __future__ import annotations

import sys

import render_r16 as R
import render_r19  # noqa: F401  (rounds 17's and 19's job-table changes, and every clip auditing itself)

R.R16 = R.OUT / "r21"
R.COMMON["VIZ3D_HD_DIR"] = "r21"
R.LOGS = R.Path("/tmp/rl21")
# round 21, group B (#517): the check render of the four topics' new props (#484, #472, #486, #487): the safety walk's
# five new stops and a close-up, in the walk's own whole-lab scene. Not a long-form clip (the walk is `safety_batch`)
R.JOBS["safety_props"] = (["point_of_use_batch.py", "props"], {"VLAB_ONLY_TRAYS": ""}, 4500, R.FPS_HEAVY,
                          ["safety_batch_r21_props.mp4"])

GAS = "the Aconity's gas panel 145 mm further back (round 17 moved it after these frames)"
AG = "the machining cell's AirGradient 300 mm lower on its fence (round 19)"
# job: (the long-form's clip, the round that drew the frames it has today, its scene, what today's code draws that
# those frames don't: "" for the same picture). Scenes: "lab" is setup_lab.build's whole lab with its floor props;
# "vlm" is services.build_vlm's Shuttle with its docks; "own floor" is a floor of the clip's own with lab_props.py's
# props on it (rounds 18 and 19); "studio" is a floor of the clip's own with none; "2-D" is drawn without a scene
CLIPS = {
    "setup": ("setup_lab", 17, "lab", f"{GAS}: the frames have the Aconity set down 12 mm into its old post; {AG}"),
    "svc_hookups": ("vlm_hookups", 17, "vlm", ""),
    "svc_services": ("vlm_services", 17, "vlm", ""),
    "svc_cabling": ("vlm_cabling", 18, "lab", AG),
    "svc_baycam": ("bay_camera", 18, "vlm", ""),
    "basecams_vlm": ("base_cameras (the VLM half)", 18, "vlm", ""),
    "coupling": ("vlm_coupling", 15, "studio", ""),
    "t_stream_cam": ("stream_cam", 15, "studio", ""),
    "safety": ("safety", 16, "studio", ""),
    "safety_batch": ("safety_batch", 17, "lab", f"{GAS}; {AG}"),
    "ot2": ("ot2_corrosion_prep", 21, "studio", ""),                 # round 21 V2 (#516): -Yu1D7RzNJc
    "t_cubxl_corrosion": ("cubxl_corrosion", 21, "studio", ""),       # round 21 V2: E7Ap22k2g0A
    "icpms": ("icpms", 21, "own floor", ""),                        # round 21 V2: on its patch of the floor
    "workflow": ("vlm_workflow", 18, "lab", AG),
    "dag": ("dag/route_dag_ch1 to ch7", 15, "2-D", ""),
    "ch1": ("alloy_charge", 18, "lab", AG),
    "ch2": ("alloy_atomize", 18, "own floor", ""),
    "ch3": ("alloy_print", 18, "own floor", ""),
    "ch4": ("alloy_powder", 18, "lab", AG),
    "ch5": ("alloy_workflow", 18, "lab", AG),
    "ch6": ("alloy_prep", 18, "lab", AG),
    "ch7": ("alloy_characterize", 18, "lab", AG),
    "t_tensile_h": ("tensile_h", 15, "studio", ""),
    "t_glovebox_tray": ("glovebox_tray", 15, "studio", ""),
    "t_glovebox": ("glovebox", 15, "studio", ""),
    "t_fumehood": ("fumehood", 15, "studio", ""),
    "t_fumehood_tray": ("fumehood_tray", 15, "studio", ""),
    "t_storage": ("storage", 15, "studio", ""),
    "t_powder_store_feed": ("powder_store_feed", 15, "studio", ""),
    "t_powder_store_lots": ("powder_store_lots", 15, "studio", ""),
    "t_packaging": ("packaging", 15, "studio", "the label's QR code scans (round 21)"),
    "f_metalone": ("fabrication_tour 1/9", 16, "studio", ""),
    "f_snowpod": ("fabrication_tour 2/9", 16, "studio", ""),
    "f_mprint": ("fabrication_tour 3/9", 16, "studio", ""),
    "f_meltio_m450": ("fabrication_tour 4/9", 16, "studio", ""),
    "f_form4": ("fabrication_tour 5/9", 16, "studio", ""),
    "f_form_wash": ("fabrication_tour 6/9", 16, "studio", ""),
    "f_form_cure": ("fabrication_tour 7/9", 16, "studio", ""),
    "f_stencil": ("fabrication_tour 8/9", 16, "studio", ""),
    "f_lumenpnp": ("fabrication_tour 9/9", 16, "studio", ""),
    "t_ded": ("ded", 15, "studio", ""),
    "t_hip": ("hip", 15, "studio", ""),
    "scaleup": ("scaleup", 21, "own floor", ""),                    # round 21 V2: the lab's south half
    "upkeep": ("upkeep_clip", 18, "lab", AG),
    "waste": ("waste_clip", 18, "lab", AG),
    "atom_cameras": ("atom_cameras", 19, "own floor", ""),
    "atom_latch": ("atom_latch", 19, "own floor", ""),
    "atom_container": ("atom_container", 19, "own floor", ""),
    "atom_vacuum": ("atom_vacuum", 19, "own floor", ""),
    "atom_plate": ("atom_plate", 19, "own floor", ""),
    "atom_crucible_out": ("atom_crucible_out", 19, "own floor", ""),
    "atom_bn": ("atom_bn", 19, "own floor", ""),
    "atom_crucible_in": ("atom_crucible_in", 19, "own floor", ""),
    "machining": ("machining_cell", 19, "own floor", ""),
    "floorclean": ("floor_clean_people", 19, "own floor", ""),
    "basecams_atom": ("base_cameras (the atomizer half)", 19, "own floor", ""),
    "finale": ("timelapse", 19, "lab", ""),
}

# Round 21 V2 (#516, notes/round21_v2.md): what the floor work changes in each whole-lab job's frames: the ICP-MS station
# against the east wall and the BN coating station against the wire EDM, the east e-stop and EPO on the wall by exit E,
# the EOS's landing table beside its door. Found without rendering the jobs:
#   - a camera survey: each job's scene built and its steps run with no frame drawn, every frame's camera tested
#     against the changed areas;
#   - where a station came into view, that frame drawn with the station and with it hidden;
#   - for the jobs where that was unclear, the frames with a changed area in view drawn on b9d49e4 and on this branch,
#     and compared pixel for pixel.
# The shares are of the frame above the caption bar, at the worst frame. upkeep (20 frames with the ICP-MS corner in
# view, all identical before and after), ch1 (62, identical) and ch4 (none in view) don't change. Scattered single
# pixels on tape and tags elsewhere don't count: they are VTK's float32 shift-and-scale rounding a merged mesh
# differently once it gains a part, and they go with it turned off (r21v2_abframes.py, R21V2_NO_SHIFT).
V2_CHANGES = {
    "setup": "the ICP-MS and BN coating stations on the floor (up to 2.2 % and 1.3 % of a frame), and the caption naming "
             "them (round 21 V2)",
    "safety_batch": "the ICP-MS and BN coating stations on the floor (1.3 %, 1.8 %), the EOS's landing table beside its "
                    "door (round 21 V2)",
    "svc_cabling": "the ICP-MS and BN coating stations on the floor (1.2 % each; round 21 V2)",
    "workflow": "the ICP-MS and BN coating stations on the floor (0.8 %, 0.1 %; round 21 V2)",
    "ch5": "the BN coating station beside the wire EDM, up to 45 % of a frame, and the camera's move into the wire EDM's "
           "door shot (3/7) dives onto its hood (out/r21v2_ch5_flyby.png: give it a via point first); the ICP-MS "
           "station (1.5 %; round 21 V2)",
    "ch6": "the BN coating station's hood across the frame's left third in the move from the cut to the mount (31 %; "
           "round 21 V2)",
    "ch7": "in the text-free copy only, the top of the BN coating station at the bottom edge of the Shuttle 2 view for 3 s "
           "(under the caption bar in the captioned copy; round 21 V2)",
    "waste": "the EOS's landing table at its new place, behind the MiR at the top of the opening shot (0.4 %; round 21 V2)",
    "finale": "the ICP-MS and BN coating stations on the floor all through its pan (1.0-1.5 %, 0.5-1.2 %; round 21 V2)",
}
for _k, _v in V2_CHANGES.items():
    _c = CLIPS[_k]
    CLIPS[_k] = (_c[0], _c[1], _c[2], f"{_c[3]}; {_v}" if _c[3] else _v)

# Round 21, V4 (#518): what V4's changes put in each job's picture, added to the last field above. V4 drew only short
# checks of the moments it changed (out/r21v4.json) and one new clip, machining_route (below); the jobs are left to
# the render after the merge. Every whole-lab scene (setup_lab.build) has the powder point with our station post
# (powder_point.py, atom_nilfisk's fittings) and the machining cell's parts at rest (machining_cell.lab_parts), and,
# where VLAB_ONLY_TRAYS keeps tray B, the multi-doser and the vacuum press; every atomizer clip on atom_base.build
# has the powder point too. Whether a shot frames them is the render's to say.
_PP = "our fittings at the powder point and the machining cell's printed parts in the neutral, not blue or teal (V4)"
_B = "the multi-doser on tray B is powder-doser's v12, not v5, our parts on it and the press's rest in the neutral (V4)"
_PPA = "our station post's fittings at the powder point in the neutral, not blue (V4)"
V4 = {
    "setup": f"{_PP}; {_B}",
    "svc_cabling": f"{_PP}; {_B}",
    "safety_batch": _PP,
    "workflow": f"{_PP}; {_B}: the 9:22 clip doses on v12, the vial gripped 4 mm higher and seen through v12's -y "
                "port (1,418 audited, was 1,425)",
    "ch1": f"{_PP}; {_B}: the cups are dosed on v12 through one funnel per powder, swapped from a stand by the arm, "
           "137 frames longer (3,572 audited, was 3,435); the crack's rims in the neutral; the punch lifted 80 mm off its "
           "rest before the die (frame 3820's fingertip in the bore wand, new on v12, fixed)",
    "ch4": f"{_PP}; the park after the XRF retraces the approach: the arm 63.8 mm from the nearest bay camera, was "
           "22.9 (2,634 frames, was 2,625)",
    "ch5": f"{_PP}; PR #328's bars printed at 45 deg cut on the wire EDM and lifted onto a stand: 504 frames in section "
           "5 (CH5_45=0 leaves them out), sections 6 and 7 52 frames shorter (5,701 audited, was 5,249)",
    "ch6": f"{_PP}; the MiR250 stops at the press 20 mm further east (X_PRESS -780): its skirt clears the dock "
           "target's foot plate",
    "ch7": _PP,
    "upkeep": f"{_PP}; {_B}: the weight check re-staged for v12, the weight carried with the gripper tilted 20 deg "
              "(0 arm frames of 1,513; 109 on v12 before); its captions for v12's shutter",
    "svc_baycam": "the vial set on v12's shuttle with the gripper tilted (reach.tilted), 0 arm frames of 358 (V4)",
    "basecams_vlm": "the vial set on v12's shuttle with the gripper tilted (reach.tilted), 0 arm frames of 289 (V4)",
    "waste": _PP + ", in its own shot of the powder point",
    "finale": f"{_PP}; {_B}",
    "ch2": f"the shoes' brackets and crossbar and the plate's landing stage in the neutral; {_PPA}",
    "ch3": _PPA,
    "atom_container": f"the brush's grip and collars and the head magazine's pusher and stripper bar in the neutral; "
                      f"{_PPA}",
    "atom_vacuum": "the shoes' brackets and crossbar, the wand collars and our station post's fittings in the neutral "
                   "(V4)",
    "floorclean": "the wand's collar in the neutral (V4)",
    "machining": "its printed parts in the neutral, not teal (V4)",
    **{n: _PPA for n in ("atom_cameras", "atom_latch", "atom_plate", "atom_crucible_out", "atom_bn", "atom_crucible_in",
                         "basecams_atom")},
}
for _n, _d in V4.items():
    CLIPS[_n] = (*CLIPS[_n][:3], "; ".join(x for x in (CLIPS[_n][3], _d) if x))

# round 21's timing runs: job -> (frames at the job's rate, seconds before its first frame, estimated minutes). icpms
# and scaleup are V2's whole renders on the floor (2026-12-06, the two side by side: 01:25-01:40 and 01:26-01:37 UTC);
# their seconds before the first frame are still the studio runs'.
TIMED = {
    "setup": (2066, 172, 31.4), "svc_hookups": (595, 98, 9.0), "svc_services": (567, 83, 7.0),
    "svc_cabling": (531, 180, 35.9), "svc_baycam": (499, 85, 5.7), "basecams_vlm": (372, 114, 7.0),
    "coupling": (2295, 38, 10.7), "t_stream_cam": (594, 3, 0.8), "safety": (829, 5, 1.9),
    "safety_batch": (1014, 64, 5.4), "ot2": (795, 22, 14.5), "t_cubxl_corrosion": (3072, 4, 27.2),
    "icpms": (1737, 10, 15.0), "workflow": (1628, 176, 40.9), "dag": (1646, 0, 1.1), "ch1": (4616, 81, 55.1),
    "ch2": (4184, 84, 27.0), "ch3": (4018, 39, 31.1), "ch4": (3210, 106, 28.2), "ch5": (5785, 83, 49.4),
    "ch6": (4224, 85, 38.2), "ch7": (3700, 113, 38.2), "t_tensile_h": (522, 2, 1.0), "t_glovebox_tray": (933, 2, 3.8),
    "t_glovebox": (294, 3, 0.8), "t_fumehood": (513, 3, 1.6), "t_fumehood_tray": (420, 3, 1.5),
    "t_storage": (924, 3, 5.3), "t_powder_store_feed": (657, 4, 5.5), "t_powder_store_lots": (651, 3, 5.4),
    "t_packaging": (873, 3, 2.6), "f_metalone": (657, 3, 1.4), "f_snowpod": (651, 3, 1.4), "f_mprint": (933, 4, 1.9),
    "f_meltio_m450": (570, 3, 1.2), "f_form4": (375, 2, 0.8), "f_form_wash": (360, 2, 0.6),
    "f_form_cure": (294, 3, 0.7), "f_stencil": (357, 2, 0.6), "f_lumenpnp": (1233, 3, 2.0), "t_ded": (732, 3, 2.2),
    "t_hip": (531, 2, 1.5), "scaleup": (1794, 4, 10.1), "upkeep": (1893, 107, 20.1), "waste": (1759, 90, 10.3),
    "atom_cameras": (1581, 170, 15.3), "atom_latch": (1400, 9, 4.8), "atom_container": (935, 11, 3.8),
    "atom_vacuum": (2240, 11, 11.8), "atom_plate": (2278, 11, 10.0), "atom_crucible_out": (1696, 19, 7.8),
    "atom_bn": (2324, 9, 7.5), "atom_crucible_in": (2214, 15, 7.6), "machining": (2334, 3, 6.9),
    "floorclean": (500, 220, 6.4), "basecams_atom": (318, 8, 1.4), "finale": (1313, 175, 45.0),
}

# Round 21, V4 (#518): the machining cell's route driven on the lab's floor (mcell_route.py), a new clip. V4 drew it
# whole (out/r21v4/machining_route.mp4, kept in byu-vcl/vertical-lab-renders: keep_r21.py get v4
# machining_route.mp4), so it is in no group; its minutes are that render's, in a slot beside another job
R.JOBS["machining_route"] = (["mcell_route.py"], {}, 6500, R.FPS_HEAVY, ["machining_route.mp4"])
CLIPS["machining_route"] = ("machining_route", 21, "lab", "")
TIMED["machining_route"] = (963, 87, 8.3)

# ------------------------------------------------------------------------------------------------ the merge (#318)
# Round 21's merge (2026-12-06): V2 (PR #520), V3 (PR #521) and V4 (PR #526) merged on PR #318's branch, in that order.
# V3 drew 24 jobs on today's code (out/r21v3.json), studio and 2-D scenes that neither other run changes: their frames
# are round 21's now. V2's four (ot2, t_cubxl_corrosion, icpms, scaleup) were already 21 above.
V3_DRAWN = ("t_tensile_h", "t_glovebox_tray", "t_glovebox", "t_fumehood", "t_fumehood_tray", "t_storage",
            "t_powder_store_feed", "t_powder_store_lots", "t_packaging", "safety", "coupling", "f_metalone",
            "f_snowpod", "f_mprint", "f_meltio_m450", "f_form4", "f_form_wash", "f_form_cure", "f_stencil",
            "f_lumenpnp", "t_ded", "t_hip", "t_stream_cam", "dag")
for _n in V3_DRAWN:
    CLIPS[_n] = (CLIPS[_n][0], 21, *CLIPS[_n][2:])
# what V3's props put in each job's picture (PR #521's "For the merged render"), and what the merge itself changed:
# the DustTrak off V2's ICP-MS lane onto rack N; the lift bay's east end 150 mm in (3.45 m wide, was 3.6) and its gear
# cabinet 2.4 m west, behind the bay's west end, out of the machining cell MiR's turn at its lane's corner
# (mcell_route_check.py, then that clip's MiR250 audit: the unit's corner over the bay's tape) and of the scale-up's
# plate-cart run (its audit); the scale-up's cart in from 700 mm out, not 1500, and parked 1200 mm back, not 1300, out
# of the bay; the v12 doser 8 mm further back on tray B (setup_lab.py fit: its rail ran into the tray's front lip);
# chapter 5's drive to the wire EDM seen from the aisle, where V2's BN coating station hid the MiR at the dock
_P3 = "the four safety topics' new props where they are in frame, and the hatching, cylinders, bond lamps, valves " \
      "and belts in their own colors (V3)"
_EAR = "the earplug case's new HEARING PROTECTION sign (V3)"
_DOSER = "the doser 8 mm further back on tray B (the merge)"
V3_CHANGES = {**{n: _P3 for n in ("setup", "ch1", "ch4", "ch5", "ch6", "ch7", "workflow", "svc_cabling", "upkeep",
                                   "waste", "finale", "machining_route")},
              "safety_batch": "five new stops, 13 in all (111.7 s, was 67.6 s), and " + _P3,
              **{n: _EAR for n in ("atom_cameras", "atom_latch", "atom_container", "atom_vacuum", "atom_plate",
                                   "atom_crucible_out", "atom_bn", "atom_crucible_in", "basecams_atom")},
              "floorclean": "the earplug case's new sign and Shuttle 1's bond lamp in its own color (V3)",
              "scaleup": "V3's lift bay, gear cabinet and SDS station on its half of the floor, and the machining "
                         "cell's printed parts in V4's neutral (the merge)",
              "icpms": "V3's DustTrak cabinet on rack N behind the packaging bench, inside its patch of the floor "
                       "(the merge)"}
MERGE_CHANGES = {
    "safety_batch": "the DustTrak on rack N behind the packaging bench, and its stop's camera aimed there; the lift "
                    "bay 3.45 m wide (its east end 150 mm in) and its gear cabinet behind the bay's west end, 2.4 m "
                    "west (the merge)",
    "machining_route": "V2's two stations and V3's lift bay beside its lane, the bay's east end 150 mm in and its gear "
                       "cabinet 2.4 m west, out of the unit's turn at the corner (the merge)",
    "scaleup": "the plate cart in from 700 mm out, not 1500, and parked 1200 mm back, not 1300, out of V3's lift bay; "
               "the EOS seen from its front's east side, 3.3 m up, not across the bay, where the scissor lift's "
               "guardrails crossed the shot and the move into the chamber went through them (the merge)",
    "ch5": "the drive to the wire EDM (3/7) seen from the aisle's east end, under the cable trays, panning with the "
           "MiR, not from 5.2 m up behind the south row, where V2's BN coating station hid the MiR at the dock; the "
           "camera pulls out to that eye (2.2 s) before the MiR sets off, and the move into the door shot is a "
           "straight dolly along the aisle, not a dive onto the station's hood (the merge)",
    **{n: _DOSER for n in ("setup", "svc_cabling", "finale", "ch1", "workflow", "upkeep", "svc_baycam",
                           "basecams_vlm")},
}
for _src in (V3_CHANGES, MERGE_CHANGES):
    for _n, _d in _src.items():
        CLIPS[_n] = (*CLIPS[_n][:3], "; ".join(x for x in (CLIPS[_n][3], _d) if x))

# frames on the merged code, where a run changed a job's length (TIMED's frames are b9d49e4's): V4's audits (ch1 137
# frames longer, 3,572 audited, was 3,435; ch4 9 longer; ch5 452 longer, 5,701 audited, was 5,249; the 9:22 clip 7
# shorter) and V3's walk (13 stops, 1,675 frames, was 1,014); the merge's pull-out before ch5's drive adds 33 (2.2 s).
# est() scales the part of TIMED's minutes after the first frame by the frames; upkeep's re-staging (V4) is not
# measured, so its minutes stand
MERGED_FRAMES = {"ch1": 4616 + 137, "ch4": 3210 + 9, "ch5": 5785 + 452 + 33, "workflow": 1628 - 7,
                 "safety_batch": 1675}


def est(n: str) -> float:
    fr, build, m = TIMED[n]
    if n not in MERGED_FRAMES:
        return m
    return (build + (m * 60.0 - build) * MERGED_FRAMES[n] / fr) / 60.0


# A, B, C: the 45 jobs whose frames are older than round 19's, in three groups of about equal estimated time. Each
# starts from one of the integration plan's three render runs (notes/integration-plan-2026-12-05.md, section 4.4):
# A from V2 (ICP-MS, the scale-up, the two corrosion clips), B from V3 (the station tours, the two safety clips), C
# from V4 (the clips its new animation touches); the rest is shared out to even the minutes. A also has
# basecams_atom, round 19's (1.4 min), so that the base-camera clip's two halves are drawn together.
# R19: round 19's other eleven, on today's scene; `queue R19` draws them again so that their files exist
GROUPS = {
    "A": ["icpms", "scaleup", "ot2", "t_cubxl_corrosion", "setup", "ch3", "ch4", "upkeep", "svc_baycam",
         "basecams_vlm", "basecams_atom"],
    "B": ["t_tensile_h", "t_glovebox_tray", "t_glovebox", "t_fumehood", "t_fumehood_tray", "t_storage",
         "t_powder_store_feed", "t_powder_store_lots", "t_packaging", "safety", "safety_batch", "ch6", "ch7",
         "svc_cabling", "svc_hookups", "svc_services", "coupling", "f_metalone", "f_snowpod", "f_mprint",
         "f_meltio_m450", "f_form4", "f_form_wash", "f_form_cure", "f_stencil", "f_lumenpnp", "t_ded", "t_hip",
         "t_stream_cam", "dag"],
    "C": ["ch5", "ch1", "ch2", "workflow", "waste"],
    "R19": ["atom_cameras", "atom_latch", "atom_container", "atom_vacuum", "atom_plate", "atom_crucible_out",
           "atom_bn", "atom_crucible_in", "machining", "floorclean", "finale"],
}
# Q1, Q2: round 21's merge (2026-12-06), the two render queues for two runs side by side on the merged scene (way 1
# of the integration plan): the 21 jobs of A, B and C that no run drew on it, and round 19's eleven, 610 min of one
# slot by est(), about 305 a queue and 2.6 h each at two at a time. The plan's 21 had `safety`, which V3 drew (studio,
# changed by no run), and not V4's new machining_route, which V4 drew on its own floor (V3's lift bay and V2's
# stations are beside its lane). Q1 is the alloy route's seven chapters with the waste clip, the safety walk, the
# machining cell's route and floor cleaning; Q2 the set-up, the VLM's clips, the 9:22 clip, maintenance, the base
# cameras' two halves, V2's two floor clips and round 19's turnaround, machining cell and finale. ch2 and its join
# (collect) are in Q1, and the base cameras' two halves and theirs (basecams) in Q2
GROUPS["Q1"] = ["ch1", "ch5", "ch6", "ch7", "ch3", "ch4", "ch2", "waste", "safety_batch", "machining_route",
                "floorclean"]
GROUPS["Q2"] = ["setup", "svc_hookups", "svc_services", "svc_cabling", "workflow", "upkeep", "svc_baycam",
                "basecams_vlm", "basecams_atom", "icpms", "scaleup", "atom_cameras", "atom_latch", "atom_container",
                "atom_vacuum", "atom_plate", "atom_crucible_out", "atom_bn", "atom_crucible_in", "machining", "finale"]
JOINS = {"fabjoin": [n for n in CLIPS if n.startswith("f_")], "collect": ["ch2"],
         "basecams": ["basecams_vlm", "basecams_atom"]}


def supersedes(n: str) -> tuple[list[str], list[str]]:
    """(the current uploads, the dataset files) a job's new render supersedes: out/youtube.json's newest upload of each
    file the job writes, under out/mp4/ (rounds 15-19), ../r21/ (V2, V3) or ../r21v4/ (V4), and their `hf` paths in
    byu-vcl/vertical-lab-renders. The base cameras' halves are joined into base_cameras.mp4, which they supersede."""
    import json
    rec = json.loads((R.OUT / "youtube.json").read_text())["videos"]
    outs = list(R.JOBS[n][4]) + (["base_cameras.mp4"] if n.startswith("basecams_") else [])
    ups, hf = [], []
    for o in outs:
        for k in (o, f"../r21/{o}", f"../r21v4/{o}"):
            for u in rec.get(k, []):
                if not u.get("superseded_by") and u["id"] not in ups:
                    ups.append(u["id"])
                    if u.get("hf") and u["hf"] not in hf:
                        hf.append(u["hf"])
    return ups, hf


def supersedes_table(groups) -> str:
    rows = ["| Queue | Job | Clip | Minutes | Supersedes on YouTube (unlisted unless marked) | Supersedes in the dataset |",
            "| --- | --- | --- | --- | --- | --- |"]
    for g in groups:
        for n in stalest_first(GROUPS[g]):
            ups, hf = supersedes(n)
            rows.append(f"| {g} | `{n}` | {CLIPS[n][0]} | {est(n):.1f} | "
                        + (", ".join(f"[{v}](https://www.youtube.com/watch?v={v})" for v in ups) or "none") + " | "
                        + (", ".join(f"`{h}`" for h in hf) or "none") + " |")
    return "\n".join(rows)


def minutes(names) -> float:
    return sum(est(n) for n in names)


def stalest_first(names) -> list[str]:
    """The oldest frames first, then the clips whose picture changes, then the longest."""
    return sorted(names, key=lambda n: (CLIPS[n][1], not CLIPS[n][3], -TIMED[n][2]))


def expand(args) -> list[str]:
    out: list[str] = []
    for a in args:
        out += stalest_first(GROUPS[a]) if a in GROUPS else [a]
    return out


def command(n: str) -> str:
    """The job's render as one shell line: what `queue` starts through runner_guard.py."""
    argv, env, _, _, _ = R.JOBS[n]
    e = dict(R.COMMON, **env, VIZ3D_FPS=str(R.fps_of(n)))
    return "env " + " ".join(f"{k}={v}" for k, v in e.items()) + " xvfb-run -a python3 " + " ".join(argv)


def after(names) -> list[str]:
    """The joins a set of jobs needs once they have rendered."""
    return [f"python3 render_r21.py {j}" for j, parts in JOINS.items() if any(n in parts for n in names)]


def listing(groups) -> str:
    rows = []
    for g in groups:
        names = stalest_first(GROUPS[g])
        rows.append(f"Group {g}: {len(names)} jobs, {minutes(names):.0f} min of one slot "
                    f"(about {minutes(names) / 120:.1f} h at two at a time)")
        for n in names:
            clip, rnd, scn, chg = CLIPS[n]
            fr, m = MERGED_FRAMES.get(n, TIMED[n][0]), est(n)
            done = "  (in out/r21/)" if all((R.R16 / o).exists() for o in R.JOBS[n][4]) else ""
            rows.append(f"  {n:20s} round {rnd}  {scn:9s} {fr:5d} frames @{R.fps_of(n):2d}  {R.JOBS[n][2]:5d} MB  "
                        f"{m:5.1f} min  {clip}{done}")
            if chg:
                rows.append(f"  {'':20s} today's code: {chg}")
        for j in after(names):
            rows.append(f"  then: {j}")
    return "\n".join(rows)


def table(groups) -> str:
    rows = []
    for g in groups:
        names = stalest_first(GROUPS[g])
        rows += [f"**Group {g}**: {len(names)} jobs, {minutes(names):.0f} min of one slot, about "
                 f"{minutes(names) / 120:.1f} h at two at a time. `python3 render_r21.py queue {g}`"
                 + "".join(f", then `{j}`" for j in after(names)), "",
                 "| Job | Clip | Frames from | Scene | Frames | Minutes | Today's code draws | Command (after `env "
                 + " ".join(f"{k}={v}" for k, v in R.COMMON.items()) + "`) |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for n in names:
            clip, rnd, scn, chg = CLIPS[n]
            fr, m = MERGED_FRAMES.get(n, TIMED[n][0]), est(n)
            argv, env, _, _, _ = R.JOBS[n]
            e = dict(env, VIZ3D_FPS=str(R.fps_of(n)))
            cmd = " ".join(f"{k}={v}" for k, v in e.items()) + " xvfb-run -a python3 " + " ".join(argv)
            rows.append(f"| `{n}` | {clip} | round {rnd} | {scn} | {fr:,} | {m:.1f} | {chg or 'the same picture'} | "
                        f"`{cmd}` |")
        rows.append("")
    return "\n".join(rows)


def basecams() -> None:
    """out/r21/base_cameras.mp4: this round's VLM half, then its atomizer half (both drawn at 15 fps, joined at 30, as
    render_r19.basecams joined round 18's VLM half and round 19's atomizer half)."""
    import subprocess
    src_v, src_a = R.R16 / "base_cameras_vlm.mp4", R.R16 / "base_cameras_atomizer.mp4"
    for p in (src_v, src_a):
        if not p.exists():
            sys.exit(f"{p} is missing: python3 render_r21.py queue basecams_vlm basecams_atom")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", str(src_v), "-i", str(src_a),
                    "-filter_complex", "[0:v]fps=30,setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p[b];"
                    "[a][b]concat=n=2:v=1:a=0[o]", "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-crf",
                    "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(R.R16 / "base_cameras.mp4")],
                   check=True)
    print("->", R.R16 / "base_cameras.mp4", f"({src_v.name}, then {src_a.name})")


if __name__ == "__main__":
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("list", [])
    if cmd == "queue":
        if not args:
            sys.exit("name a group (A, B, C, R19, Q1, Q2) or jobs")
        R.queue(expand(args))
    elif cmd == "check":
        R.check(expand(args) or [n for g in GROUPS.values() for n in g])
    elif cmd == "fabjoin":
        R.fabjoin()
    elif cmd == "collect":
        import shutil
        shutil.copy2(R.OUT / "mp4" / "alloy_atomize.mp4", R.R16 / "alloy_atomize.mp4")
        shutil.copy2(R.OUT / "alloy_atomize.json", R.OUT / "clean" / "alloy_atomize.json")
        print("alloy_atomize.mp4 and its spliced JSON ->", R.R16, "and out/clean/")
    elif cmd == "basecams":
        basecams()
    elif cmd == "cmd":
        for n in expand(args):
            print(command(n))
    elif cmd == "table":
        print(table(args or list(GROUPS)))
    elif cmd == "supersedes":
        print(supersedes_table(args or ["Q1", "Q2"]))
    else:
        print(listing(args or list(GROUPS)))
        if not args:
            abc = [n for g in "ABC" for n in GROUPS[g]]
            print(f"A + B + C: {len(abc)} jobs, {minutes(abc):.0f} min of one slot; with R19, "
                  f"{minutes(abc) + minutes(GROUPS['R19']):.0f} min")
            q = GROUPS["Q1"] + GROUPS["Q2"]
            print(f"Q1 + Q2 (the merged scene's two queues): {len(q)} jobs, {minutes(q):.0f} min of one slot "
                  f"(Q1 {minutes(GROUPS['Q1']):.0f}, Q2 {minutes(GROUPS['Q2']):.0f})")
