# Reading a printer's stored files over the lab LAN (read only)

Written for [issue 623](https://github.com/vertical-cloud-lab/byu-vcl/issues/623): find the nozzle
temperatures the H2D really used for the tensegrity prints, from the sliced jobs it keeps.

| File | Runs on | Does |
| --- | --- | --- |
| `read.sh` | the runner | sends `ftps_read.py` to a lab Pi over Tailscale SSH, with the printer's address, access code and serial on stdin |
| `ftps_read.py` | the Pi | implicit FTPS on port 990 as `bblp`; only `LIST`, `MDTM` and `RETR` |
| `gcode3mf_temps.py` | the runner | per-filament type, preset, first-layer and later nozzle temperatures and max volumetric speed, plus every distinct `M104`/`M109` in each plate's G-code, by phase (start sequence, layer 1, layer 2+) |

```bash
mkdir -p /tmp/h2d
bambu/lan_files/read.sh H2D list / 4 > /tmp/h2d/listing.txt
bambu/lan_files/read.sh H2D get '<path from the listing>' > /tmp/h2d/job.gcode.3mf
python3 -I bambu/lan_files/gcode3mf_temps.py /tmp/h2d/job.gcode.3mf
```

- Nothing is written on the Pi, and no secret reaches a command line. Output replaces the
  address, access code and serial with placeholders; still keep them out of comments.
- Downloads are capped at 3 MB/s (the Pi is on Wi-Fi). Keep them under `/tmp`, and don't commit
  sliced files from the printer.
- In the G-code, the start sequence also heats for wiping and probing, so read the filament's own
  temperatures from the `layer 1` and `layer 2+` rows. `T1000` and `T255` are Bambu's special tool
  codes, not extruders.

**Status, 2027-01-01.** The H2D rejects the stored `H2D_ACCESS_CODE` on both FTPS (`530 Login
incorrect`) and MQTT (`not authorized`), while the TLS certificate at `H2D_IP` carries
`H2D_SERIAL`. So the code has been changed on the printer. Read the current one from the H2D's
touchscreen (network settings; don't refresh it) and update the secret. Everything above is tested
up to the login; listing and downloading haven't run against the H2D yet. The parser was checked on
the committed A1 mini `.gcode.3mf` files under `hardware/vial-stirrer-cubxl/print/`.
