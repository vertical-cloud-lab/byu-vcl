#!/usr/bin/env python3
"""How much each filament extruded at each target nozzle temperature, from a .gcode.3mf's G-code.

    python3 -I bambu/cloud_history/extrusion_temps.py FILE.gcode.3mf [...]

Walks each Metadata/plate_N.gcode, tracking the active filament (bare T<n> = filament slot
n+1) and each nozzle's target (M104/M109 S<temp> T<e>, where on the H2D T0 is the physical
right nozzle and T1 the left one; physical_extruder_map and slice_info's group_id give the
filament-to-nozzle mapping). Sums positive E per (slot, layer 1 or 2+, target). On the H2D
expect most of a filament at its print temperature and a little at the "pre cooling in post
extrusion" target (195 C for TPU), extruded just before a nozzle switch. Reads only.
"""
import json, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

def analyze(path):
    z = zipfile.ZipFile(path)
    cfg = json.loads(z.read("Metadata/project_settings.config"))
    pem = [int(x) for x in cfg.get("physical_extruder_map", ["0", "1"])]
    si = ET.fromstring(z.read("Metadata/slice_info.config"))
    res = {}
    for n in z.namelist():
        m = re.match(r"Metadata/plate_(\d+)\.gcode$", n)
        if not m:
            continue
        plate = [p for p in si.iter("plate") if any(md.get("key") == "index" and md.get("value") == m.group(1) for md in p.findall("metadata"))]
        fil2phys = {}
        if plate:
            for f in plate[0].findall("filament"):
                fil2phys[int(f.get("id")) - 1] = pem[int(f.get("group_id"))]
        target = {}
        cur_fil = None
        layer = 0
        acc = defaultdict(float)
        first_use = {}
        for raw in z.open(n):
            line = raw.decode("utf-8", "replace")
            if line.startswith("; layer num/total_layer_count:"):
                layer = int(line.split(":")[1].split("/")[0])
                continue
            s = line.split(";", 1)[0].strip()
            if not s:
                continue
            t = re.match(r"^T(\d+)$", s)
            if t:
                k = int(t.group(1))
                if k < 255:
                    cur_fil = k
                continue
            mm = re.match(r"^(M104|M109)\b(.*)", s)
            if mm:
                ps = dict(re.findall(r"([A-Z])(-?[\d.]+)", mm.group(2)))
                if "S" in ps:
                    ph = int(ps["T"]) if "T" in ps else fil2phys.get(cur_fil)
                    target[ph] = float(ps["S"])
                continue
            g = re.match(r"^G[0-3]\b(.*)", s)
            if g and cur_fil is not None and layer >= 1:
                e = re.search(r"\bE(-?[\d.]+)", g.group(1))
                if e and float(e.group(1)) > 0:
                    ph = fil2phys.get(cur_fil)
                    key = (cur_fil + 1, "layer 1" if layer == 1 else "layer 2+", target.get(ph))
                    acc[key] += float(e.group(1))
                    first_use.setdefault(cur_fil + 1, layer)
        res[n] = {"filament_to_physical_extruder": {k + 1: v for k, v in fil2phys.items()},
                  "first_layer_used": first_use,
                  "extruded_mm_by_slot_phase_target": [[k[0], k[1], k[2], round(v, 1)] for k, v in sorted(acc.items(), key=lambda kv: (kv[0][0], kv[0][1], -kv[1]))]}
    return res

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p.rsplit("/", 1)[-1])
        print(json.dumps(analyze(p), indent=1))
