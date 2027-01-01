#!/usr/bin/env python3
"""Summarize the temperatures and filaments inside a Bambu .gcode.3mf.

    python3 -I bambu/lan_files/gcode3mf_temps.py FILE.gcode.3mf [...]

Prints, per file: the slicer's per-filament settings from
Metadata/project_settings.config (type, preset, nozzle temperature for the
first layer and the rest, max volumetric speed), the filaments each plate uses
from Metadata/slice_info.config, the Studio version and creation date, and,
for each plate's G-code, every distinct M104/M109 command with the tool it
applied to, the phase it first appears in ("start" = the machine's start
sequence, before the first layer marker, which also heats for wiping and
probing; then "layer 1" and "layer 2+") and its first line number. T1000 and
T255 are Bambu's special tool codes in the start and end sequences, not
extruders. The G-code is what the printer ran, so when it disagrees with the
settings, trust the G-code.
"""
import json, re, sys, zipfile
import xml.etree.ElementTree as ET

KEYS = ["filament_type", "filament_settings_id", "filament_vendor", "filament_colour",
        "nozzle_temperature_initial_layer", "nozzle_temperature",
        "filament_max_volumetric_speed", "nozzle_temperature_range_low",
        "nozzle_temperature_range_high"]
TOP = ["printer_settings_id", "print_settings_id", "printer_model", "nozzle_diameter"]
CMD = re.compile(r"^\s*(M104|M109)\b([^;]*)", re.I)
TOOL = re.compile(r"^\s*T(\d+)\b")
LAYER = re.compile(r"^; layer num/total_layer_count: (\d+)/")


def params(s):
    return dict(re.findall(r"([A-Z])(-?[\d.]+)", s.upper()))


def summarize(path):
    out = {"file": path}
    z = zipfile.ZipFile(path)
    names = z.namelist()
    if "Metadata/project_settings.config" in names:
        cfg = json.loads(z.read("Metadata/project_settings.config"))
        out["settings"] = {k: cfg.get(k) for k in TOP + KEYS if k in cfg}
    if "Metadata/slice_info.config" in names:
        root = ET.fromstring(z.read("Metadata/slice_info.config"))
        plates = []
        for p in root.iter("plate"):
            meta = {m.get("key"): m.get("value") for m in p.findall("metadata")}
            fil = [dict(f.attrib) for f in p.findall("filament")]
            plates.append({"index": meta.get("index"), "prediction_s": meta.get("prediction"),
                           "nozzle_diameters": meta.get("nozzle_diameters"), "filaments": fil})
        out["plates"] = plates
    if "3D/3dmodel.model" in names:
        head = z.read("3D/3dmodel.model")[:20000].decode("utf-8", "replace")
        out["model_meta"] = dict(re.findall(
            r'<metadata name="(Application|CreationDate|ModificationDate|Title|Designer)"[^>]*>([^<]*)<', head))
    out["zip_dates"] = sorted({"%04d-%02d-%02d %02d:%02d" % i.date_time[:5] for i in z.infolist()})
    gcodes = {}
    for n in names:
        if not re.match(r"Metadata/plate_\d+\.gcode$", n):
            continue
        seen, tool, header, layer = {}, None, {}, None
        with z.open(n) as fh:
            for i, raw in enumerate(fh, 1):
                line = raw.decode("utf-8", "replace")
                lm = LAYER.match(line)
                if lm:
                    layer = int(lm.group(1))
                t = TOOL.match(line)
                if t:
                    tool = t.group(1)
                m = CMD.match(line)
                if m:
                    p = params(m.group(2))
                    phase = "start" if layer is None else ("layer 1" if layer == 1 else "layer 2+")
                    key = (m.group(1).upper(), p.get("S"), p.get("T", tool), phase)
                    if key not in seen:
                        seen[key] = i
                if line.startswith("; ") and " = " in line:
                    k, _, v = line[2:].partition(" = ")
                    if k in KEYS or k in TOP:
                        header[k] = v.strip()
        gcodes[n] = {"temperature_commands": [
            {"cmd": k[0], "S": k[1], "tool": k[2], "phase": k[3], "first_line": v}
            for k, v in sorted(seen.items(), key=lambda kv: kv[1])],
            "config_block": header}
    out["gcode"] = gcodes
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(summarize(p), indent=1))
