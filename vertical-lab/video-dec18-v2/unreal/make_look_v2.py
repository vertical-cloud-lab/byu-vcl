#!/usr/bin/env python3
"""look_v2.json for v2's Unreal render (issue 577): PR 488's look (../../video-dec18/unreal/lpbf/look.json: Lumen, a pale
backdrop that lights the lab, one soft sun, manual exposure) with v1's second-pass exposure, plus what v2 needs, all
made from the record (record_v2.py's index.json and data.npz):

* Depth of field. Focus on the camera's own focal point every frame (the program aims each shot at its subject), with
  an f-number per beat: wide open enough on the close-up sets (L3, L5, L6) that the background falls away, and
  f/16 on the high wides (Y1-C2), where everything stays sharp.
* Motion blur: the post-process blur, a little (camera cuts reset it).
* The years' day and night (Y2, Y3), from the program's own factor on the light kit (light_k: 1 by day, down to 0.72 at
  night while a day lasts a second or more, then a steady 0.86 dusk) and its dusk tint (light_tint, 0 to 1). Night
  depth w = 0.92 (1 - k) / 0.28 dims the sun to 1 - w, the sky light to 1 - 0.9 w and the backdrop to 1 - 0.92 w, and
  brings up a cool, shadowless moon light to 0.6 lux w / 0.92, so the nights read as nights, and blue. (The first cut
  used 0.75, 0.8, 0.85 and 0.45 lux: the white floor stays near clipping, so its nights were only 11 % darker.) The dusk
  tint brings up a low, warm, shadowless light from the west, 1.4 lux at tint 1, so the dusk wash reads warm as well as
  dimmer.
* The close-up sets (L3 atomizer, L5 build plate, L6 EDM and tensile test) sit in dark domes 60 m east of the room,
  where neither the sun nor the backdrop reaches. Each gets a key spot light with shadows and a softer rim light,
  always on (the domes keep them out of every other shot), and the camera's fill light during those beats.
* Light from the processes: a warm point light between the atomizer's nozzle and its plate (0.55 cd; 0.9 in the
  first cut blew out the dome wall behind the nozzle), flickering at 7 Hz like
  the program's melt film; a point light riding on the laser spot while it scans (98.5-103.5 s); a blue-white point
  light riding on the EDM wire that follows the number of sparks each frame through a quick rise and a slower fall
  (about 0.07 s and 0.13 s), with a slight sparkle on top, at 0.04 cd with a 30 cm reach. Polish 2's light was 0.08 cd
  with a 45 cm reach, keyed straight from the count, so it flashed the plate for one frame when the first sparks
  struck (109.53 s) and lit the chamber wall.

    python3 make_look_v2.py /tmp/v2u/rec/v2 look_v2.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V1U = HERE.parent.parent / "video-dec18" / "unreal"
FPS = 30
EXPOSURE_BIAS = -0.3                    # v1's second pass (make_look.py version 2)
NIGHT = dict(sun=1.0, sky=0.9, backdrop=0.92)
NIGHT_DEPTH = 0.92
MOON_LUX = 0.6
DUSK = dict(label="Dusk", pitch=-10.0, yaw=250.0, color=[1.0, 0.56, 0.28], lux=1.4)
MELT_GLOW_CD = 0.55
EDM_WIRE = dict(candela=0.04, radius_cm=30.0, rise=0.45, fall=0.25, sparkle=0.15)  # rise/fall: share of the gap per frame
APERTURE = {"L1": 4.0, "L2": 4.0, "L3": 4.0, "L4": 4.0, "L5": 8.0, "L6a": 5.6, "L6b": 5.6, "L6c": 5.6}
WIDE_APERTURE = 16.0
MOTION_BLUR = 0.35


def expand(steps, n, default=None):
    out = [default] * n
    steps = sorted(steps, key=lambda s: s[0])
    for j, (f, v) in enumerate(steps):
        f1 = steps[j + 1][0] if j + 1 < len(steps) else n
        for i in range(int(f), min(n, int(f1))):
            out[i] = v
    return out


def compact(vals, tol=1e-4):
    """[[frame, value]] keeping the frames where the value turns (linear keys reproduce the rest)."""
    out = [[0, vals[0]]]
    for i in range(1, len(vals) - 1):
        a, b, c = vals[i - 1], vals[i], vals[i + 1]
        if abs((b - a) - (c - b)) > tol:
            out.append([i, b])
    out.append([len(vals) - 1, vals[-1]])
    return out


def steps_held(vals):
    """Linear keys that hold each value until the frame before it changes (a step, not a ramp)."""
    out = [[0, vals[0]]]
    for i in range(1, len(vals)):
        if vals[i] != vals[i - 1]:
            out.append([i - 1, vals[i - 1]])
            out.append([i, vals[i]])
    out.append([len(vals) - 1, vals[-1]])
    return out


def main(rec, out_path):
    rec = Path(rec)
    idx = json.loads((rec / "index.json").read_text())
    name, N = idx["name"], int(idx["n_frames"])
    lt = idx["lights"]
    D = np.load(rec / "data.npz")
    cam = D["cam"]                                   # [frame, eye(3), focal(3), up(3), view angle]
    look = json.loads((V1U / "lpbf" / "look.json").read_text())
    look["_about_v2"] = ("PR 488's look with v1's second-pass exposure and v2's depth of field, motion blur, the years' "
                         "day and night with a moon light, the close-up sets' lights and the processes' own light "
                         "(issue 577, video-dec18-v2/unreal/make_look_v2.py).")
    look["exposure_bias"] = float(look.get("exposure_bias", 0.0)) + EXPOSURE_BIAS
    look.setdefault("post", {})["motion_blur"] = MOTION_BLUR
    beats = expand(idx["beats"], N, "?")
    # depth of field
    dist_cm = np.linalg.norm(cam[:, 4:7] - cam[:, 1:4], axis=1) / 10.0
    focus = compact([round(float(d), 2) for d in dist_cm], tol=0.05)
    ap = [APERTURE.get(b, WIDE_APERTURE) for b in beats]
    look["dof"] = dict(focus_cm=focus, aperture=steps_held(ap),
                       _about="focus on the camera's focal point every frame; f-number per beat (make_look_v2.py)")
    # the years' day and night
    k = np.asarray(expand(lt["light_k"], N, 1.0), float)
    w = np.clip((1.0 - k) / 0.28, 0.0, 1.0) * NIGHT_DEPTH
    sun = [round(1.0 - NIGHT["sun"] * x, 4) for x in w]
    sky = [round(1.0 - NIGHT["sky"] * x, 4) for x in w]
    bd = [round(1.0 - NIGHT["backdrop"] * x, 4) for x in w]
    moon = [round(x / NIGHT_DEPTH, 4) for x in w]
    tint = np.clip(np.asarray(expand(lt["light_tint"], N, 0.0), float), 0.0, 1.0)
    dusk = [round(float(x), 4) for x in tint]
    keys = dict(sun=compact(sun), sky=compact(sky), backdrop=compact(bd),
                dirs=[dict(label="Moon", pitch=-40.0, yaw=120.0, color=[0.55, 0.68, 1.0], lux=MOON_LUX,
                           shadows=False, keys=compact(moon)),
                      dict(label=DUSK["label"], pitch=DUSK["pitch"], yaw=DUSK["yaw"], color=DUSK["color"],
                           lux=DUSK["lux"], shadows=False, keys=compact(dusk))])
    # the close-up sets
    S = {k_: np.array(v) for k_, v in lt["sets"].items()}
    ax = np.array(lt["atom_axis"])
    pt = np.array(lt["plate_top"])
    ec = np.array(lt["edm_c"])
    pc = np.array(lt["pull_c"])
    on = [[0, 1.0], [N - 1, 1.0]]

    def spot(pos, foc, cd, cone, shadows, color=(1.0, 0.97, 0.92), radius=600.0):
        return dict(pos_mm=[float(x) for x in pos], focal_mm=[float(x) for x in foc], color=list(color), cone_deg=cone,
                    radius_cm=radius, candela=cd, shadows=shadows, keys=on)
    a_foc = ax + np.array([0.0, 0.0, 480.0])
    spots = [
        spot(ax + np.array([-650.0, -1050.0, 1150.0]), a_foc, 7.0, 34.0, True),              # L3 key
        spot(ax + np.array([520.0, -620.0, 1350.0]), ax + np.array([0, 0, 430.0]), 2.6, 30.0, False,
             (0.85, 0.92, 1.0)),                                                                # L3 rim, cool
        spot(pt + np.array([-360.0, -300.0, 650.0]), pt, 2.2, 30.0, True),                    # L5 key
        spot(pt + np.array([320.0, 360.0, 260.0]), pt, 1.0, 34.0, False, (0.85, 0.92, 1.0)),  # L5 rim
        spot(ec + np.array([-420.0, -720.0, 520.0]), ec, 3.2, 30.0, True),                    # L6a key
        spot(ec + np.array([380.0, -260.0, 420.0]), ec, 1.2, 34.0, False, (0.85, 0.92, 1.0)),
        spot(pc + np.array([-460.0, -620.0, 520.0]), pc, 3.4, 30.0, True),                    # L6b key
        spot(pc + np.array([420.0, 320.0, 380.0]), pc, 1.6, 34.0, False, (0.85, 0.92, 1.0)),  # L6b rim
    ]
    keys["spots"] = spots
    # the processes' light
    tt = np.arange(N) / FPS + idx["frame0"] / FPS
    glow = [round(float(0.85 + 0.15 * math.sin(2 * math.pi * 7.0 * (t - 86.5))), 4) if b == "L3" else 0.0
            for t, b in zip(tt, beats)]
    laser = {int(r[0]): 1.0 for r in lt.get("laser_spot", [])}
    las = [round(0.8 + 0.2 * ((i * 7919) % 13) / 12.0, 3) if i in laser else 0.0 for i in range(N)]
    spk = {int(f): c for f, c in lt.get("sparks", [])}
    spark, v = [], 0.0                               # the spark count's envelope: quick rise, slower fall, then sparkle
    for i in range(N):
        x = min(1.0, spk.get(i, 0) / 18.0)
        v += (EDM_WIRE["rise"] if x > v else EDM_WIRE["fall"]) * (x - v)
        jit = 1.0 - EDM_WIRE["sparkle"] * ((i * 104729) % 7) / 6.0
        spark.append(round(v * jit, 3) if v > 2e-3 else 0.0)
    keys["points"] = [
        dict(pos_mm=[float(x) for x in ax + np.array([0.0, -45.0, 545.0])], color=[1.0, 0.45, 0.12], candela=MELT_GLOW_CD,
             radius_cm=140.0, source_radius_cm=2.0, shadows=False, keys=compact(glow, 1e-3)),
        dict(attach="v2_plate/spot", offset_mm=[0.0, 0.0, 3.0], color=[1.0, 0.82, 0.55], candela=0.035,
             radius_cm=25.0, source_radius_cm=0.15, shadows=False, keys=steps_held(las)),
        dict(attach="v2_edm/wire", offset_mm=[0.0, -6.0, 0.0], color=[0.72, 0.85, 1.0], candela=EDM_WIRE["candela"],
             radius_cm=EDM_WIRE["radius_cm"], source_radius_cm=0.3, shadows=False, keys=steps_held(spark)),
    ]
    look["light_keys"] = {name: keys}
    # the camera's fill light on the close-up sets only
    close = [1.0 if b in ("L3", "L5", "L6a", "L6b") else 0.0 for b in beats]
    fl = dict(look.get("fill") or {})
    fl.update(lux=0.7, tilt=[-12.0, 8.0], keys={name: steps_held(close)})
    look["fill"] = fl
    Path(out_path).write_text(json.dumps(look, indent=1) + "\n")
    print(f"{out_path}: {N} frames; focus keys {len(focus)}, day/night keys {len(keys['sun'])}, spots {len(spots)}, "
          f"points {len(keys['points'])}, fill keys {len(fl['keys'][name])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
