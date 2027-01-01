#!/usr/bin/env python3
"""Per-filament, per-nozzle-type temperatures from a job's config files.

    python3 -I bambu/cloud_history/config_temps.py DIR [DIR ...]

DIR holds project_settings.config and slice_info.config, as `bambu_cloud.py configs` saves
them (or as unzipped from a .gcode.3mf's Metadata/). Studio 2.x keeps one value per filament
*and nozzle type* (Standard, High Flow, TPU High Flow, ...): filament_self_index says which
filament each entry belongs to and filament_extruder_variant which nozzle type. slice_info
names the nozzle type each filament was sliced for, so "temps_for_that_nozzle" is the pair
the G-code was generated with. Reads only; prints JSON.
"""
import json, sys, os, re, hashlib
import xml.etree.ElementTree as ET

def vol_name(v):
    return {"0": "Standard", "1": "High Flow", "2": "Hybrid", "3": "TPU High Flow"}.get(str(v), str(v))

def summarize(d, plate_index=None):
    cfg = json.load(open(os.path.join(d, "project_settings.config")))
    out = {"dir": os.path.basename(d),
           "sha256_project_settings": hashlib.sha256(open(os.path.join(d, "project_settings.config"), "rb").read()).hexdigest(),
           "studio_version": cfg.get("version"), "printer": cfg.get("printer_settings_id"), "process": cfg.get("print_settings_id"),
           "nozzle_diameter": cfg.get("nozzle_diameter"), "nozzle_volume_type": cfg.get("nozzle_volume_type")}
    self_idx = cfg.get("filament_self_index") or []
    variants = cfg.get("filament_extruder_variant") or []
    fil = []
    n = len(cfg.get("filament_type") or [])
    for f in range(n):
        rows = [i for i, s in enumerate(self_idx) if s == str(f + 1)]
        var = {}
        for i in rows:
            var[variants[i] if i < len(variants) else str(i)] = {
                "first_layer": cfg["nozzle_temperature_initial_layer"][i],
                "other_layers": cfg["nozzle_temperature"][i],
                "max_volumetric_speed": cfg["filament_max_volumetric_speed"][i],
                "flow_ratio": (cfg.get("filament_flow_ratio") or [None] * len(self_idx))[i]}
        fil.append({"slot": f + 1, "type": cfg["filament_type"][f], "preset": cfg["filament_settings_id"][f],
                    "color": cfg["filament_colour"][f], "inherits": (cfg.get("inherits_group") or [""] * 10)[f + 1] if len(cfg.get("inherits_group") or []) > f + 1 else None,
                    "changed_vs_system": (cfg.get("different_settings_to_system") or [""] * 10)[f + 1] if len(cfg.get("different_settings_to_system") or []) > f + 1 else None,
                    "range": [cfg["nozzle_temperature_range_low"][f], cfg["nozzle_temperature_range_high"][f]],
                    "variants": var})
    out["filaments"] = fil
    si = os.path.join(d, "slice_info.config")
    if os.path.exists(si):
        root = ET.parse(si).getroot()
        plates = []
        for p in root.iter("plate"):
            meta = {m.get("key"): m.get("value") for m in p.findall("metadata")}
            used = []
            for f in p.findall("filament"):
                a = f.attrib
                slot = int(a["id"])
                vt = a.get("volume_type")
                v = fil[slot - 1]["variants"].get("Direct Drive " + vt) if vt else None
                used.append({"slot": slot, "type": a.get("type"), "color": a.get("color"), "used_g": a.get("used_g"),
                             "extruder_group": a.get("group_id"), "nozzle_volume_type": vt, "nozzle_diameter": a.get("nozzle_diameter"),
                             "preset": fil[slot - 1]["preset"], "temps_for_that_nozzle": v})
            objs = [o.get("name") for o in p.findall("object")]
            lfl = [(x.get("filament_list"), x.get("layer_ranges")) for x in p.iter("layer_filament_list")]
            plates.append({"index": meta.get("index"), "prediction_s": meta.get("prediction"), "weight_g": meta.get("weight"),
                           "filament_maps": meta.get("filament_maps"), "objects": objs, "filaments_used": used, "layer_filament_lists": lfl})
        out["plates"] = plates
    return out

if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(json.dumps(summarize(d), indent=1))
