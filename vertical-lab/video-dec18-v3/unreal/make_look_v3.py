#!/usr/bin/env python3
"""look_v3.json for the Unreal render of v3's new shots (issue 577): v2's look (../../video-dec18-v2/unreal/
make_look_v2.py: PR 488's look with v1's second-pass exposure, depth of field, motion blur, key and rim lights in each
close-up set's dome, the processes' own light), made from record_v3.py's record:

* Depth of field: focus on the camera's own focal point every frame (the program aims each shot at its subject), with
  an f-number per shot: f/8 on H1b (the whole machine), f/4 on L3's close-up, f/5.6 on L6a.
* Motion blur: v2's post-process blur (camera cuts reset it).
* No day and night: the three shots are close-ups in their domes, so the sun, sky and backdrop stay at v2's day.
* The rePOWDER's dome (H1b, L3): a wide key spot from the front left and above with shadows, and a cool rim from the
  front right, both aimed at the chamber, so the cut faces and the plate read; the camera's fill light.
* The EDM's dome (L6a): v2's key and rim on the plate, moved to v3's set.
* Light from the processes: a warm point light at the stream's impact on the plate (v2's melt glow, 0.55 cd,
  flickering at 7 Hz), a dimmer one at the crucible's pour hole, and v2's polish-3 wire light on the EDM wire
  (0.04 cd, 30 cm), following the spark count through a quick rise and a slower fall. The two melt lights follow the
  program's own stream (program_v3.py rp_state and L3's spray): both are on all through H1b, where the machine is
  already pouring; in L3 the pour-hole light comes up as the sealing rod lifts and the stream leaves the hole
  (L3_ROD + 0.1 s), and the plate's light when the stream lands (L3_ROD + L3_FALL, when the spray starts), each over
  0.2 s. Before that the melt sits sealed in the crucible and the plate is cold.

    python3 make_look_v3.py /tmp/v3u/rec/v3 look_v3.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
V2U = HERE.parent.parent / "video-dec18-v2" / "unreal"
V1U = HERE.parent.parent / "video-dec18" / "unreal"
sys.path.insert(0, str(V2U))
import make_look_v2 as L2  # noqa: E402  (expand, compact, steps_held, v2's constants)
sys.path.insert(0, str(HERE.parent))
import program_v3 as P3  # noqa: E402  (L3's stream timing: when the rod lifts, when the stream lands)

FPS = 30
APERTURE = {"H1b": 8.0, "L3": 4.0, "L6a": 5.6}
MELT_GLOW_CD = L2.MELT_GLOW_CD
POUR_GLOW_CD = 0.25
EDM_WIRE = L2.EDM_WIRE


def main(rec, out_path):
    rec = Path(rec)
    idx = json.loads((rec / "index.json").read_text())
    name, N = idx["name"], int(idx["n_frames"])
    lt = idx["lights"]
    D = np.load(rec / "data.npz")
    cam = D["cam"]
    look = json.loads((V1U / "lpbf" / "look.json").read_text())
    look["_about_v3"] = ("v2's look (PR 488's, v1's second-pass exposure, depth of field, motion blur, the close-up "
                         "sets' lights and the processes' own light) for v3's new shots H1b, L3 and L6a (issue 577, "
                         "video-dec18-v3/unreal/make_look_v3.py).")
    look["exposure_bias"] = float(look.get("exposure_bias", 0.0)) + L2.EXPOSURE_BIAS
    look.setdefault("post", {})["motion_blur"] = L2.MOTION_BLUR
    beats = L2.expand(idx["beats"], N, "?")
    dist_cm = np.linalg.norm(cam[:, 4:7] - cam[:, 1:4], axis=1) / 10.0
    focus = L2.compact([round(float(d), 2) for d in dist_cm], tol=0.05)
    ap = [APERTURE.get(b, 8.0) for b in beats]
    look["dof"] = dict(focus_cm=focus, aperture=L2.steps_held(ap),
                       _about="focus on the camera's focal point every frame; f-number per shot (make_look_v3.py)")
    day = [[0, 1.0], [N - 1, 1.0]]
    keys = dict(sun=day, sky=day, backdrop=day, dirs=[])
    on = [[0, 1.0], [N - 1, 1.0]]

    def spot(pos, foc, cd, cone, shadows, color=(1.0, 0.97, 0.92), radius=900.0):
        return dict(pos_mm=[float(x) for x in pos], focal_mm=[float(x) for x in foc], color=list(color), cone_deg=cone,
                    radius_cm=radius, candela=cd, shadows=shadows, keys=on)
    rp = np.array(lt["set_rp"])
    ec = np.array(lt["edm_c"])
    rp_foc = rp + np.array([120.0, 0.0, 800.0])          # the chamber's middle, in the model's frame
    keys["spots"] = [
        # the rePOWDER, cut away (the camera at -y): wide enough for H1b's whole machine, close enough for L3
        spot(rp + np.array([-1300.0, -2100.0, 2300.0]), rp_foc, 26.0, 46.0, True),
        spot(rp + np.array([1500.0, -1300.0, 1700.0]), rp_foc, 8.0, 40.0, False, (0.85, 0.92, 1.0)),
        # the EDM: v2's L6a key and rim
        spot(ec + np.array([-420.0, -720.0, 520.0]), ec, 3.2, 30.0, True),
        spot(ec + np.array([380.0, -260.0, 420.0]), ec, 1.2, 34.0, False, (0.85, 0.92, 1.0)),
    ]
    tt = np.arange(N) / FPS
    l3_0 = {s: a for s, a, _ in idx["shots"]}.get("L3")
    rod, fall = P3.ProgramV3.L3_ROD, P3.ProgramV3.L3_FALL

    def melt(i):
        """(pour hole, plate), 0..1, at record frame i: the stream runs all through H1b; in L3 it leaves the pour
        hole as the rod lifts and lands on the plate L3_FALL later (program_v3.rp_state, L3's spray)."""
        if beats[i] == "H1b":
            return 1.0, 1.0
        if beats[i] != "L3":
            return 0.0, 0.0
        tl = (i - l3_0) / FPS
        return (float(np.clip((tl - rod - 0.1) / 0.2, 0.0, 1.0)), float(np.clip((tl - rod - fall) / 0.2, 0.0, 1.0)))

    on_pour, on_plate = zip(*(melt(i) for i in range(N)))
    glow = [round(float((0.85 + 0.15 * math.sin(2 * math.pi * 7.0 * t)) * o), 4) for t, o in zip(tt, on_plate)]
    pour = [round(float((0.9 + 0.1 * math.sin(2 * math.pi * 5.0 * t + 1.0)) * o), 4) for t, o in zip(tt, on_pour)]
    spk = {int(f): c for f, c in lt.get("sparks", [])}
    spark, v = [], 0.0
    for i in range(N):
        x = min(1.0, spk.get(i, 0) / 18.0)
        v += (EDM_WIRE["rise"] if x > v else EDM_WIRE["fall"]) * (x - v)
        jit = 1.0 - EDM_WIRE["sparkle"] * ((i * 104729) % 7) / 6.0
        spark.append(round(v * jit, 3) if v > 2e-3 else 0.0)
    imp = np.array(lt["impact"])
    noz = np.array(lt["nozzle"])
    keys["points"] = [
        dict(pos_mm=[float(x) for x in imp + np.array([0.0, -40.0, 15.0])], color=[1.0, 0.45, 0.12],
             candela=MELT_GLOW_CD, radius_cm=140.0, source_radius_cm=2.0, shadows=False, keys=L2.compact(glow, 1e-3)),
        dict(pos_mm=[float(x) for x in noz + np.array([0.0, -40.0, -10.0])], color=[1.0, 0.5, 0.16],
             candela=POUR_GLOW_CD, radius_cm=90.0, source_radius_cm=1.5, shadows=False, keys=L2.compact(pour, 1e-3)),
        dict(attach="v3edm/wire", offset_mm=[0.0, -6.0, 0.0], color=[0.72, 0.85, 1.0], candela=EDM_WIRE["candela"],
             radius_cm=EDM_WIRE["radius_cm"], source_radius_cm=0.3, shadows=False, keys=L2.steps_held(spark)),
    ]
    look["light_keys"] = {name: keys}
    fl = dict(look.get("fill") or {})
    fl.update(lux=0.7, tilt=[-12.0, 8.0], keys={name: on})
    look["fill"] = fl
    Path(out_path).write_text(json.dumps(look, indent=1) + "\n")
    print(f"{out_path}: {N} frames; focus keys {len(focus)}, spots {len(keys['spots'])}, points "
          f"{len(keys['points'])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
