#!/usr/bin/env python3
"""look_dec18.json for the Dec 18 video's Unreal render (issue 577): PR 488's look.json (lpbf/look.json, the LPBF
videos' look: Lumen with hardware ray tracing, a pale backdrop that lights the scene, one soft sun, manual exposure)
with this video's light keys, made from the record's "lights" (record_dec18.py):

- S4's day and night. The animatic dims VTK's light kit a little on every simulated day (shots_program's
  extras_at: a cycle per simulated day while a day lasts 6 frames or more, then a steady dusk wash). At S4's start a
  simulated day lasts 7.5 frames, so a literal cycle would flash 4 times a second, which a lit render shows as a
  strobe. Here the light cycles at most once every 3 s instead (an illustration of passing days, not a day each):
  the night's depth w(t) = a(t) 0.75 (1 - cos(2 pi t / 3 s)) / 2 + (1 - a(t)) 0.3, with a(t) = 1 for the first 18 s
  of S4 easing to 0 by 24 s (the steady dusk wash, w = 0.3), and back to day (w = 0) over S4's last 2 s. It dims the
  sun to 1 - NIGHT["sun"] w, the sky light to 1 - NIGHT["sky"] w and the backdrop to 1 - NIGHT["backdrop"] w. The
  record's own per-frame factor (lights.day) is kept in the record for reference.
- S2c's melt glow: the animatic's warm spot light on the atomizer's chamber (same place, aim and cone), its
  intensity keyed from the record (1.7 +/- 0.4, pulsing at 1.3 Hz) as candela, in GLOW_COLOR at GLOW_CANDELA.
- EXPOSURE_BIAS: the whole picture's exposure against PR 488's look (in stops).

Version 1 (the first renders, job 16493597's build): no exposure change, nights 0.8 / 0.55 / 0.6, the glow in the
animatic's colour (1, 0.52, 0.18) at 5 cd, which read as warm white on the chamber's white paint. Version 2 (these
values): a stop's third darker, nights about twice as deep, and a deeper orange at a third of the strength, so that
the paint stays orange instead of washing out.

    python3 make_look.py /tmp/vid/rec/dec18/index.json look_dec18.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPOSURE_BIAS = -0.3
NIGHT = dict(sun=1.0, sky=0.8, backdrop=0.85)
GLOW_COLOR = [1.0, 0.35, 0.07]
GLOW_CANDELA = 1.8


def main(index_path, out_path):
    idx = json.loads(Path(index_path).read_text())
    name, lights = idx["name"], idx["lights"]
    look = json.loads((HERE / "lpbf" / "look.json").read_text())
    look["_about_dec18"] = ("PR 488's look with the Dec 18 video's light keys (issue 577, make_look.py): S4's day and "
                            "night on the sun, the sky light and the backdrop, and S2c's melt glow as a keyed spot light.")
    look["fill"] = dict(look.get("fill") or {}, keys={})          # no camera fill light in this video
    look["exposure_bias"] = float(look.get("exposure_bias", 0.0)) + EXPOSURE_BIAS
    import math
    s4 = next(s for s in idx["shots"] if s[0] == "S4")
    f0, f1 = int(s4[1]), int(s4[2])
    dur = (f1 - f0) / 30.0

    def depth(t):
        a = 1.0 if t < 18.0 else max(0.0, 1.0 - (t - 18.0) / 6.0)
        a = a * a * (3 - 2 * a)
        w = a * 0.75 * 0.5 * (1 - math.cos(2 * math.pi * t / 3.0)) + (1 - a) * 0.3
        if t > dur - 2.0:
            w *= max(0.0, (dur - t) / 2.0)
        return w

    sun, sky, bd = [[0, 1.0]], [[0, 1.0]], [[0, 1.0]]
    for f in range(f0, f1 + 1):
        w = depth((f - f0) / 30.0) if f < f1 else 0.0
        sun.append([f, round(1.0 - NIGHT["sun"] * w, 4)])
        sky.append([f, round(1.0 - NIGHT["sky"] * w, 4)])
        bd.append([f, round(1.0 - NIGHT["backdrop"] * w, 4)])
    gl = lights["glow_light"]
    glow = [[int(f), round(float(v) / 1.7, 4)] for f, v in lights["glow"]]
    keys = dict(sun=sun, sky=sky, backdrop=bd,
                spots=[dict(pos_mm=gl["pos_mm"], focal_mm=gl["focal_mm"], color=GLOW_COLOR, cone_deg=gl["cone_deg"],
                            radius_cm=260.0, candela=GLOW_CANDELA, shadows=False, keys=glow)])
    look["light_keys"] = {name: keys}
    Path(out_path).write_text(json.dumps(look, indent=1) + "\n")
    print(f"{out_path}: {len(sun)} day/night keys, {len(glow)} glow keys")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
