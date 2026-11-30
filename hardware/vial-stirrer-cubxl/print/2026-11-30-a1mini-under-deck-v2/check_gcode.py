#!/usr/bin/env python3
"""Check Studio's sliced plate G-code before Send: settings, objects, supports, heaters, tools.

    python check_gcode.py PLATE.gcode OUT.json

Objects are named by their height in the header's `object max height` (base 19.0, collar 20.0,
frame_v2 8.8, magnet carrier 3.2 mm). For each object it reports the layer-1 footprint, the
features it prints, and where any support is (z range and XY box). Per-object settings don't
appear in CONFIG_BLOCK, so they are checked from the toolpaths: support only under the collars,
and no sparse infill in the carriers (100 % infill prints as solid).
"""
import hashlib, json, re, sys
from collections import defaultdict

src, out = sys.argv[1], sys.argv[2]
raw = open(src, "rb").read()
text = raw.decode()
lines = text.splitlines()

hdr = {}
for l in lines[:40]:
    if l.startswith("; ") and ":" in l and "BLOCK" not in l:
        k, v = l[2:].split(":", 1)
        hdr[k.strip()] = v.strip()
cfg = {}
for l in lines:
    m = re.match(r"; (\w+) = (.*)$", l)
    if m:
        cfg[m.group(1)] = m.group(2)

ids = [int(i) for i in hdr["model label id"].split(",")]
heights = [float(h) for h in hdr["object max height"].split(",")]
NAMES = {19.0: "base_compact", 20.0: "collar", 8.8: "frame_v2", 3.2: "magnet_carrier"}
name = {}
seen = defaultdict(int)
for i, h in zip(ids, heights):
    seen[NAMES[h]] += 1
    name[i] = f"{NAMES[h]}#{seen[NAMES[h]]}"

num = re.compile(r"([XYZE])(-?\d*\.?\d+)")
x = y = 0.0
z = 0.0
obj = None
feat = None
feats = defaultdict(lambda: defaultdict(int))     # obj -> feature -> extrusion moves
sup = defaultdict(lambda: [1e9, -1e9, 1e9, -1e9, 1e9, -1e9])   # zmin zmax xmin xmax ymin ymax
l1 = defaultdict(lambda: [1e9, -1e9, 1e9, -1e9])
heat, tools, layer = [], [], 0
for l in lines:
    if l.startswith(";"):
        if l.startswith("; Z_HEIGHT:"):
            z = float(l.split(":")[1])
        elif l.startswith("; start printing object, unique label id:"):
            obj = int(l.split(":")[1])
        elif l.startswith("; stop printing object"):
            obj = None
        elif l.startswith("; FEATURE:"):
            feat = l.split(":", 1)[1].strip()
        elif l.startswith("; CHANGE_LAYER"):
            layer += 1
        continue
    c = l.split(";")[0].strip()
    if not c:
        continue
    w = c.split()
    if w[0] in ("M104", "M109", "M140", "M190"):
        heat.append(c)
    if re.fullmatch(r"T\d+", w[0]) or w[0] == "M620" and len(w) > 1 and w[1].startswith("S"):
        tools.append(c)
    if w[0] in ("G0", "G1", "G2", "G3"):
        d = dict((k, float(v)) for k, v in num.findall(c))
        nx, ny = d.get("X", x), d.get("Y", y)
        if "E" in d and d["E"] > 0 and obj is not None and feat:
            feats[obj][feat] += 1
            if "upport" in feat:
                s = sup[obj]
                s[0] = min(s[0], z); s[1] = max(s[1], z)
                s[2] = min(s[2], x, nx); s[3] = max(s[3], x, nx)
                s[4] = min(s[4], y, ny); s[5] = max(s[5], y, ny)
            if layer == 1:
                b = l1[obj]
                b[0] = min(b[0], x, nx); b[1] = max(b[1], x, nx)
                b[2] = min(b[2], y, ny); b[3] = max(b[3], y, ny)
        x, y = nx, ny

objects = {}
for i in ids:
    b = l1[i]
    o = {"label_id": i, "max_height_mm": heights[ids.index(i)],
         "layer1_box_xy": [round(v, 2) for v in b],
         "layer1_size_mm": [round(b[1] - b[0], 2), round(b[3] - b[2], 2)],
         "features": dict(sorted(feats[i].items()))}
    if i in sup:
        s = sup[i]
        o["support"] = {"z_mm": [round(s[0], 2), round(s[1], 2)],
                        "box_xy": [round(v, 2) for v in s[2:]]}
    objects[name[i]] = o

KEYS = ["printer_model", "printer_settings_id", "print_settings_id", "filament_settings_id",
        "nozzle_diameter", "curr_bed_type", "layer_height", "initial_layer_print_height",
        "wall_loops", "sparse_infill_density", "sparse_infill_pattern", "top_shell_layers",
        "bottom_shell_layers", "elefant_foot_compensation", "enable_support", "support_type",
        "support_on_build_plate_only", "support_threshold_angle", "brim_type", "filament_type",
        "filament_colour", "nozzle_temperature", "nozzle_temperature_initial_layer",
        "textured_plate_temp", "textured_plate_temp_initial_layer", "enable_prime_tower",
        "timelapse_type", "xy_hole_compensation", "xy_contour_compensation",
        "enable_arc_fitting", "seam_position", "fan_max_speed", "filament_max_volumetric_speed"]
rep = {
    "file": src.split("/")[-1],
    "md5": hashlib.md5(raw).hexdigest(),
    "header": {k: hdr[k] for k in hdr},
    "config": {k: cfg.get(k) for k in KEYS},
    "objects": objects,
    "objects_with_support": sorted(n for n, o in objects.items() if "support" in o),
    "objects_with_sparse_infill": sorted(n for n, o in objects.items() if "Sparse infill" in o["features"]),
    "heater_commands": sorted(set(heat)),
    "tool_commands": sorted(set(tools)),
    "layers_counted": layer,
}
json.dump(rep, open(out, "w"), indent=1)
print(json.dumps({k: rep[k] for k in ("md5", "config", "objects_with_support",
                                      "objects_with_sparse_infill", "heater_commands",
                                      "tool_commands", "layers_counted")}, indent=1))
for n, o in objects.items():
    print(n, o["layer1_size_mm"], o.get("support"))
