#!/usr/bin/env python3
"""Day and night grade for the years' time-lapse (Y2, Y3) on the Unreal lab frames (issue 577, polish 2).

The program puts day and night on its light kit as one factor, light_k, and a dusk tint, light_tint (program_v2.py
_lights_timelapse): k = 1 - amp * night - 0.14 * tint, so the night part is 1 - k - 0.14 * tint (0 to 0.28) and the dusk
part is the tint (0 to 1). The Unreal look keys its sun, sky light, backdrop, moon and a dusk light from the same
factors. But the lab is lit mostly by its pale backdrop through the sky light and Lumen, which lags a fast change, and
its white floor sits near clipping. So the nights come out only about 20 % darker and the dusk barely changes. This
grade finishes the job in linear light, under the overlays, as a colourist would:

* night n (0 to 1): gain 1 - NIGHT_GAIN * n and a shift to blue (R, G, B times 1 - 0.16 n, 1 - 0.06 n, 1 + 0.10 n);
* dusk d (0 to 1): gain 1 - DUSK_GAIN * d and a shift to warm (1 + 0.05 d, 1 - 0.02 d, 1 - 0.14 d).

It grades lab_NNNNN.png in place in compose_final_v2.py's work folder (each file replaced, so a hard-linked copy of the
folder is left alone), drops the composited f_NNNNN.jpg of each graded frame so it is composited again, and records
what it graded in graded.json, so it never grades a frame twice.

    python3 grade_v2.py /tmp/v2u/compose_p2
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
NIGHT_GAIN = 0.45
DUSK_GAIN = 0.15
NIGHT_RGB = np.array([-0.16, -0.06, 0.10])
DUSK_RGB = np.array([0.05, -0.02, -0.14])


def held(steps, r, default):
    v = default
    for f, x in steps:
        if f <= r:
            v = x
        else:
            break
    return v


def factors(dn, n):
    """Night (0-1) and dusk (0-1) at video frame n."""
    r = n - int(dn["frame0"])
    k = float(held(dn["light_k"], r, 1.0))
    tint = float(held(dn["light_tint"], r, 0.0))
    night = max(0.0, min(1.0, (1.0 - k - 0.14 * tint) / 0.28))
    return night, max(0.0, min(1.0, tint))


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def grade_one(args):
    path, night, dusk = args
    im = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
    lin = to_lin(im)
    gain = (1.0 - NIGHT_GAIN * night) * (1.0 - DUSK_GAIN * dusk)
    mult = gain * (1.0 + NIGHT_RGB * night) * (1.0 + DUSK_RGB * dusk)
    out = (to_srgb(lin * mult[None, None, :]) * 255.0 + 0.5).astype(np.uint8)
    tmp = str(path) + ".tmp.png"
    Image.fromarray(out).save(tmp, compress_level=1)
    os.replace(tmp, path)                        # a new file: a hard link elsewhere keeps the ungraded frame
    return str(path)


def main(work):
    work = Path(work)
    lab, frames = work / "lab", work / "frames"
    dn = json.loads((HERE / "daynight_v2.json").read_text())
    done_p = work / "graded.json"
    done = set(json.loads(done_p.read_text())) if done_p.exists() else set()
    f0, n_rec = int(dn["frame0"]), int(dn["n_frames"])
    todo = []
    for n in range(f0, f0 + n_rec):
        night, dusk = factors(dn, n)
        if night < 1e-4 and dusk < 1e-4:
            continue
        p = lab / f"lab_{n:05d}.png"
        if not p.exists() or str(n) in done:
            continue
        todo.append((p, night, dusk, n))
    with Pool(4) as pool:
        pool.map(grade_one, [(p, a, b) for p, a, b, _ in todo], chunksize=8)
    for _, _, _, n in todo:
        f = frames / f"f_{n:05d}.jpg"
        if f.exists():
            f.unlink()
        done.add(str(n))
    done_p.write_text(json.dumps(sorted(done, key=int)))
    ns = [n for *_, n in todo]
    print(f"graded {len(todo)} lab frames" + (f" ({min(ns)}-{max(ns)}, {min(ns) / 30:.2f}-{(max(ns) + 1) / 30:.2f} s)" if ns else ""))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/v2u/compose_p2")
