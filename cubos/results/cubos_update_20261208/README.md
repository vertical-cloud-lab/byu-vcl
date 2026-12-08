# CubOS update on the CubXL Pi, 2026-12-08

Requested in [#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-7532319403),
after Alex [pointed out](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-7503439678)
that the Pi was on a much older CubOS. **No hardware was moved or connected.** The serial ports were
checked to be free before and during the change. Only software, tests and offline (`--mock`) gates ran.

| | before | after |
|---|---|---|
| `~/CubOS` branch | detached `496819c` (v0.1.296, 2026-09) | `vcl/cubxl-pi-20261208`, tracking the fork's `claude/vcl-133-cubxl-pi-20261208` |
| commit | `496819c` plus uncommitted edits in 31 files | `148c0b7` = upstream `main` `0f58bbe` (2026-12-07) + 8 commits |
| local patches | 4 `cubos/patches` + stirrer (11-17 copy) | stirrer (fork's 12-05 version) + 2 patches |
| venv | `~/CubOS/.venv`, core only, Python 3.13.5 | same venv, `pip install -e packages/core` |

The 8 commits on top of upstream are on the lab fork, at
[`claude/vcl-133-cubxl-pi-20261208`](https://github.com/vertical-cloud-lab/CubOS/compare/main...claude/vcl-133-cubxl-pi-20261208):

- six stirrer commits, cherry-picked unchanged from [`vcl/stirrer-approach-1`](https://github.com/vertical-cloud-lab/CubOS/pull/1)
  (the fork PR; based on upstream `6e5cffe`, it rebases onto `0f58bbe` with no conflicts)
- `1d03c17` the tipped-pipette hover clamp, ported to `0f58bbe` ([`tipped-hover-clamp-0f58bbe.patch`](../../patches/tipped-hover-clamp-0f58bbe.patch))
- `148c0b7` the P20 GEN2 plunger constants ([`p20-gen2-plunger-constants.patch`](../../patches/p20-gen2-plunger-constants.patch), unchanged)

The fork's `main` was fast-forwarded to upstream `0f58bbe` first.

## What happened to each local patch

| patch | status on `0f58bbe` | decision |
|---|---|---|
| `grbl-prompt-status-polling` | fixed upstream: [#375](https://github.com/Ursa-Laboratories/CubOS/pull/375) "Fix delayed GRBL status polling" sends `?` before reading, polled at 5 Hz | **dropped** |
| `pipette-connect-tolerate-failed-home(-main)` | still applies, but it is an escape hatch, not a fix. It turns a failed plunger home at connect into a warning. Its warning (`UNREFERENCED plunger`) is in **no** run log on the Pi; homing has worked since the switch was fixed in September | **dropped**: upstream's refusal is the safe default |
| `p20-gen2-plunger-constants` | still needed: upstream `p20_single_gen2` still has the placeholders (prime 5, blowout 7, drop tip 10, `mm_to_ul` 0.025). Applies as is | **kept** |
| `tipped-hover-clamp-main` | still needed: `move_to_labware` still hovers at `safe_z` on decks without `motion_planning`, and a tipped P20 can't reach `safe_z` 115 under the 122 mm ceiling. The clamp fired in every pipette and stir-transfer run (`cannot reach safe_z` in 15 run folders). Three of its files changed upstream | **kept, ported** |
| stirrer approach 1 | not upstream yet ([fork PR 1](https://github.com/vertical-cloud-lab/CubOS/pull/1)). The Pi had the 11-17 copy; the fork has the 12-05 version (`set_stirrer_params`/`get_stirrer_params`, `StirrerParams`, firmware beside the driver, UI calibration skips deck-mounted instruments) | **kept**, fork version |

Our decks have no `motion_planning` block, so they use the legacy path the clamp patches. Decks that
enable planning keep upstream's carriage-ceiling targets; the port doesn't touch that path.

`tmc2209-softwareserial-read.patch` is Arduino firmware, not CubOS, and is unaffected. The older
`*-and-ceiling-travel` / non-`main` variants were for CubOS `cbc33dc` and were already superseded.

## Checks

On the runner (Python 3.13, the exact tree the Pi now has, tree `8afb924`):

- CubOS core tests: **3873 passed, 34 skipped, 0 failed**. API tests: **371 passed**.
- Old tree (the Pi's `496819c` + patches, rebuilt from its diff) against the new one, for the three
  protocols the Pi ran most recently plus `pipette_test_mix.yaml`: `validate_setup` and
  `run_protocol --mock` pass on both.
- **Every commanded gantry move is identical** for the 11-18 five-cycle stir transfer (85/85) and the
  10-20 pipette test (22/22), recorded with `passive_shadow.record_moves` ([`runner_old_vs_new/`](runner_old_vs_new/), equal sha256).
- Instrument calls (every public method on every instrument, traced in the mock run):
  - pipette test: identical (15/15)
  - stir protocols: only the stirrer renames (`set_speed` → `set_stirrer_params`, `stop` → `set_stirrer_params(0)`), plus one extra status read and stop at teardown. The firmware commands are still `30,<rpm>[,<s>]` and `31`.
  - **`mix` protocols: one real change, from upstream.** See below.

On the Pi, after the update ([`pi_offline_gates/`](pi_offline_gates/)), with a **copy** of the lab
database, so `~/.cubos/panda_data.db` was not touched:

- core tests: **3873 passed, 34 skipped** (35 s)
- `validate_setup`, `run_protocol --mock`, `passive_shadow` nominal and `--tip-stuck`: all pass for
  `stir_transfer_5x`, `stir_only_check` and `pipette_test`, with their committed run configs from
  `~/cubxl_runs/`. Validation now checks more targets (66 vs 26 for the stir transfer).
- The 9 mock result folders were moved out of `packages/core/src/cubos/data/results/` into
  `~/cubxl_runs/cubos_update_check_20261208/mock_results/`, so the lab's results folder only holds real runs.
- `device.service` and `deckcam.service` stayed up throughout. The 28.7 MB of new files went over
  SSH at 1 MB/s rather than at full speed over the Pi's Wi-Fi.

## Behavior that changed upstream and that a run can notice

- **`mix` now ends with a raised blowout** ([#383](https://github.com/Ursa-Laboratories/CubOS/pull/383)).
  After the cycles, the tip rises straight up at the same XY to the labware's top plus
  `blowout_height` (new step argument, default 0), blows out, then retracts. In `pipette_test_mix.yaml`
  that is one extra vertical move per mix (gantry Z 56 → 91) and one `blowout`. `passive_shadow` finds
  no interference. The stir-transfer protocols don't use `mix`.
- **Cumulative Opentrons overfill is refused** ([#387](https://github.com/Ursa-Laboratories/CubOS/pull/387)):
  an aspirate that would put more than 20 µL in the P20, counting what is already loaded, now raises
  before the command reaches the Arduino.
- **GRBL status polling** ([#375](https://github.com/Ursa-Laboratories/CubOS/pull/375)) replaces our
  patch: `?` is sent before each read, at up to 5 Hz, so moves still don't wait out the 2 s serial timeout.
- **Calibration and hard-limit recovery** ([#377](https://github.com/Ursa-Laboratories/CubOS/pull/377),
  [#396](https://github.com/Ursa-Laboratories/CubOS/pull/396)): this is what Alex meant by fixes to the
  calibration steps in Ben's 12-04 video. It matters wherever calibration runs. The Pi has no Operator
  UI, so for the UI that means Ben's own computer (see below).
- New, unused here so far: multi-dispense, repeat blocks, collision-aware routing for decks with
  `motion_planning`, local plate clearance, Picus pipettes, SiLA 2 server, CSV "Download Data".

Not checked, because each needs the machine: connect, homing, the GRBL `$$` comparison, and a real
stir or plunger move on this version. The first hardware run on it is the check. Run it the usual way
(`cubxl_run.py`, which runs the offline gates first) with someone at the machine.

## Rollback

The pre-update state is committed on the Pi, untouched, as branch `vcl/pi-496819c-20261208` (`41601ed`):

```bash
cd ~/CubOS
git switch vcl/pi-496819c-20261208
.venv/bin/pip install -e packages/core
```

Back to the new version: `git switch vcl/cubxl-pi-20261208` and the same `pip install`. The new
version's first real run will add columns to `~/.cubos/panda_data.db`; a copy from before is in
`~/cubos-backups/20261208-pre-0f58bbe/dot-cubos.tgz`, with the old diff, the untracked stirrer
files, the results folder and the pip freeze.

## Updating again

- **Don't use the Operator UI's in-app updater on this Pi.** It runs `deploy/pi/update.sh`, which
  does `git checkout --detach <release tag>`: that drops our commits from the working tree. It isn't
  set up on this Pi anyway, since no `cubos` service runs here.
- To move to a newer upstream: rebase the fork branch onto upstream `main`, re-run the core suite
  and the old-vs-new comparisons ([`runner_old_vs_new/`](runner_old_vs_new/) has both scripts),
  push it as a new dated branch, then on the Pi `git fetch vcl` and switch. The Pi's `vcl` remote
  is the fork, configured as a blob-less partial-clone remote like `origin`.
- The Operator UI Ben calibrates with runs on his own computer, not the Pi. Update it separately: the Windows
  installer [v0.1.513](https://github.com/Ursa-Laboratories/CubOS/releases/tag/v0.1.513) is built
  from the same `0f58bbe`, or `git pull` plus `npm run build` in a source checkout. Upstream builds
  have no stirrer: plain `0f58bbe` refuses `cub_xl_ben_3_instrument_stirrer.yaml` with
  `Unknown instrument type 'stirrer'` (checked). Use the fork branch there too, or a gantry file
  without the stirrer.
