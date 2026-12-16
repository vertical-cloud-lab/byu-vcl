"""Headless Blender on an ORC GPU node: one frame of Blender's default scene (cube, light, camera) in Cycles on the
GPU, with no display.

    blender -b --factory-startup -noaudio --python-exit-code 1 --python blender_smoke.py -- OUT_DIR

Tries OptiX, then CUDA, and raises if Cycles finds no GPU of either kind, so that a fall-back to the CPU can't pass
for a GPU render. Writes OUT_DIR/blender_frame.png and OUT_DIR/blender.json (version, device type, devices,
seconds).
"""
import json
import sys
import time
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else Path(".")
out.mkdir(parents=True, exist_ok=True)
rec = dict(blender=bpy.app.version_string, engine="CYCLES", device_type=None, devices=[])

prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = kind
    except TypeError:                       # not offered by this build
        continue
    prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type == kind]
    if gpus:
        for d in prefs.devices:
            d.use = d.type == kind
        rec["device_type"], rec["devices"] = kind, [d.name for d in gpus]
        break

if rec["device_type"] is None:
    rec["error"] = "Cycles found no OptiX or CUDA device"
    (out / "blender.json").write_text(json.dumps(rec, indent=1) + "\n")
    raise RuntimeError(rec["error"])

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = 64
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 640, 360, 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(out / "blender_frame.png")
scene.frame_set(1)
t = time.time()
bpy.ops.render.render(write_still=True)
rec.update(samples=64, resolution="640x360", seconds=round(time.time() - t, 2))
(out / "blender.json").write_text(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
