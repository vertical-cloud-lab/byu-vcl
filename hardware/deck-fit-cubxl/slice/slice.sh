#!/usr/bin/env bash
# Slice the two plates with Bambu Studio's CLI, as done on 2026-12-16 (issue #354, deck fit).
# Nothing here sends a print. Needs the Bambu Studio 02.09.02.65 AppImage extracted to $BBS
# (./Bambu_Studio_linux_*.AppImage --appimage-extract), plus libgstreamer-plugins-base1.0-0 and
# libwebkit2gtk-4.1-0 on Ubuntu. Run from hardware/deck-fit-cubxl/ after python cad/build_v3.py.
set -euo pipefail
BBS=${BBS:-/tmp/bambu/squashfs-root}
export BBL_PROFILES=$BBS/resources/profiles/BBL
W=$(mktemp -d)
COMMON='"wall_loops": "3", "sparse_infill_density": "20%", "sparse_infill_pattern": "grid", "brim_type": "no_brim", "enable_support": "0", "curr_bed_type": "Textured PEI Plate"'
python3 slice/flatten_preset.py machine "Bambu Lab A1 mini 0.4 nozzle" "$W/machine.json"
python3 slice/flatten_preset.py filament "Bambu PLA Basic @BBL A1M" "$W/filament.json"
python3 slice/flatten_preset.py process "0.12mm Fine @BBL A1M" "$W/process_keys.json" "{$COMMON}"
python3 slice/flatten_preset.py process "0.20mm Standard @BBL A1M" "$W/process_ears.json" "{$COMMON}"
S=stl/print
T=$S/deck_key_v3_T_tiprack.stl; V=$S/deck_key_v3_V_vialholder.stl
mkdir -p "$W/keys" "$W/ears"
"$BBS/AppRun" --slice 0 --arrange 1 --load-settings "$W/machine.json;$W/process_keys.json" \
  --load-filaments "$W/filament.json" --export-3mf v3_keys.3mf --outputdir "$W/keys" $T $T $T $V $V $V $V $V
"$BBS/AppRun" --slice 0 --arrange 1 --load-settings "$W/machine.json;$W/process_ears.json" \
  --load-filaments "$W/filament.json" --export-3mf stance_ears.3mf --outputdir "$W/ears" \
  $S/ear_tiprack_px.stl $S/ear_tiprack_nx.stl $S/ear_vialholder_px.stl $S/ear_vialholder_nx.stl
cp "$W/keys/v3_keys.3mf" slice/v3_keys_3T_5V_A1mini_PLA_0.12mm.3mf
cp "$W/ears/stance_ears.3mf" slice/stance_ears_A1mini_PLA_0.20mm.3mf
python3 slice/check_gcode.py "$W/keys/plate_1.gcode" "$W/ears/plate_1.gcode"
