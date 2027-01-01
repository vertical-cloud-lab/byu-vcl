# Reading past prints from the Bambu account (read-only)

Tools for finding what settings a past print really ran with, written for
[issue 623](https://github.com/vertical-cloud-lab/byu-vcl/issues/623): the TPU and PLA
temperatures of the tensegrity batches on the H2D. They need the lab's Bambu login, so they run in an
`@claude-print` run. They only read: every request is a GET except the two login POSTs.

| File | What it does |
|---|---|
| `bambu_cloud.py` | Logs in (password, then the authenticator code from `bambu-totp`). Lists the account's tasks and print messages, and downloads a job's config files. |
| `config_temps.py` | Per-filament, per-nozzle-type temperatures, presets and volumetric speeds from `project_settings.config` + `slice_info.config`. |
| `extrusion_temps.py` | From a `.gcode.3mf`: how much each filament extruded at each target nozzle temperature, in layer 1 and after. |
| `../lan_files/gcode3mf_temps.py` | The settings and every `M104`/`M109` in a `.gcode.3mf` (from the earlier plain run). |

## What the account keeps, and for how long (checked 2027-01-01)

- **Task list**, `GET /v1/user-service/my/tasks?limit=20&offset=N`: about the last 90 days only
  (87 tasks, oldest 2026-10-05). `startTime`/`endTime` filters take epoch seconds and return
  nothing older. Each task carries signed links to its config files (`extention.modelInfo.configs`):
  `project_settings.config`, `slice_info.config`, `model_settings.config`, `plate_N.json`. It
  doesn't include the G-code.
- **Print messages**, `GET /v1/user-service/my/messages?type=4&limit=20&offset=N`: reaches much
  further back (419 messages, from 2026-05-06). Each one gives the task id, title, printer name,
  status and the HMS text ("Task Success", "The right nozzle is not matched with slicing file", and
  so on). Its thumbnail link's path is `/private/<model id>/<profile id>/3mf/Metadata/plate_N.png`.
- **A job's settings by id**: `GET /v1/user-service/my/task/<id>` or
  `GET /v1/iot-service/api/user/profile/<profile id>?model_id=<model id>`. Both return the config
  files while the job is younger than about 90 days. After that the task gives 404, and the profile
  gives 400, "Please check specified resource exist or not". The thumbnail link then returns 403.
  The profile's G-code link (`context.plates[].gcode.url`) was empty even for recent jobs.
- **The printer's own storage**: in Studio, Device → the printer → Storage → *Model* lists the
  `.gcode.3mf` files kept on the printer. *Select*, tick the files and click **Download**
  (not *Delete*, right next to it). Studio saves them to `$HOME`. On 2027-01-01 the H2D held only
  five, all from 12 to 21 August 2026. *Timelapse* holds camera recordings back to July 2026.

## Logging in without a browser

The password step is `POST https://api.bambulab.com/v1/user-service/user/login`, which answers
`loginType: "tfa"` with a `tfaKey`. The code goes to `POST https://bambulab.com/api/sign-in/tfa`
as `{"tfaKey", "tfaCode"}`, and the token comes back as the `token` cookie. That endpoint
refused plain `python-requests` with HTTP 403 `CSRF error: missing_cookie`. What works:

1. Use a browser TLS fingerprint: `curl_cffi` with `impersonate="chrome"`.
2. `GET https://bambulab.com/api/csrf` first. It sets the `bbl_csrf_token` cookie; send its value
   back as the `x-bbl-csrf-token` header.

If the answer is `loginType: "verifyCode"` (an e-mailed code), stop: CLAUDE.md forbids relaying
one. The token is a bearer token for the whole account. Keep it in a `0600` file under `/tmp`,
never print it, and delete it at the end.

## Reading the temperatures

Studio 2.x stores one value per filament **and nozzle type**. `filament_self_index` says which
filament an entry belongs to, and `filament_extruder_variant` which nozzle type (Standard, High
Flow, TPU High Flow, E3D High Flow). `slice_info.config` names the nozzle type each filament was
sliced for (`volume_type`), and that entry is the one the G-code uses. Example: the preset
`Bambu TPU 85A @BBL H2D - Audrey's Custom Presets` sets 235/240 °C for a Standard nozzle but
keeps Bambu's 235/235 °C for TPU High Flow. The October replicate plates were sliced for
TPU High Flow, so they ran at 235 °C.

In H2D G-code, a bare `T<n>` loads filament slot n+1. `M104 T0` is the physical right nozzle and
`M104 T1` the left one: Studio's left extruder is physical 1 (`physical_extruder_map`). Before
each switch to the other nozzle, Studio sets the outgoing nozzle to its "pre cooling in post
extrusion" target (195 °C for TPU) while it's still extruding. So a few percent of a filament
shows up at that target in `extrusion_temps.py`.

Results for issue 623 are in
[`../evidence/2027-01-01-issue-623/findings.json`](../evidence/2027-01-01-issue-623/findings.json).
