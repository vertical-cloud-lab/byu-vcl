Adds the CubXL's magnetic stir module to CubOS as a **deck-mounted instrument** with a **`stir`** protocol command. This is approach 1 from [vertical-cloud-lab/byu-vcl#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133), shaped by @alexc2684's answers of [2026-11-23](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-7108487964) and [2026-12-01](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-7297530211). Alex plans to build the full deck-instrument design on top of it.

### How it looks in the YAML

```yaml
# gantry.yaml, under instruments:
  stirrer_1:
    type: stirrer        # registry.yaml: mount: deck, so no offsets, depth, envelope or calibration
    vendor: pawduino     # the PANDA Arduino, over the shared PawduinoLink
    port: /dev/ttyACM0   # exactly the same string as the capper's and the pipette's
    status_poll_s: 1.0   # optional: log firmware status this often while it stirs

# protocol.yaml
  - stir:
      instrument: stirrer_1
      rpm: 600           # 0 stops
      seconds: 120       # optional: the stirrer stops itself after this long
      wait: false        # optional: defaults to true when seconds is given
```

The deck file can give the module's body as a `wall`, as an obstacle. Nothing in this PR ties a vial to a stirrer.

### Alex's answers, and where they are

**2026-11-23**

| # | question | answer | in this PR |
|---|---|---|---|
| 1 | Is `mount: deck` on the registry type the right hook? | yes | `registry.yaml` `stirrer: mount: deck`. `registry.py` validates `mount` (`head`, the default, or `deck`) and adds `get_mount()` and `is_deck_mounted()`. `base_instrument.is_deck_mounted_instrument()` is the one check that head geometry uses. |
| 2 | Command name? | `stir` | `protocol_engine/commands/stir.py` |
| 3 | Refuse a tip in a vial that is being stirred, in this PR? | no | No interlock. The step names the stirrer, not the vial. |
| 4 | Where do firmware commands `30`/`31` go? | high-level `set_stirrer_params` and `get_stirrer_params`, which call 30 and 31 on the Arduino | `StirrerInstrument.set_stirrer_params(rpm, seconds=None)` and `get_stirrer_params()`. In the `pawduino` vendor they send `30,<rpm>[,<seconds>]` and `31`. `stop()` is `set_stirrer_params(0)`. |
| 5 | Upstream directly or through the fork? | through the fork | this PR |

**2026-12-01**

| # | question | answer | in this PR |
|---|---|---|---|
| 6 | Should a timed `stir` block by default? | yes, unless you do asynchronous workflows | It does: with `seconds`, the step returns once the stir has ended. We do run asynchronously: the CubXL's 45-step protocol stirs one vial while it uncaps, aspirates from and recaps another, using `wait: false`. So that form stays too. |
| 7 | Where should the firmware live? | in the driver layer, pointing to how to set up and build the stirrer module | `instruments/stirrer/vendors/pawduino_firmware/`, next to the `pawduino` driver. It has the stirrer's sources, a patch that wires them into PANDA_Arduino `228615b`, and a README with the wiring, the commands, how to build and flash, and links to byu-vcl's build guide for the module. The driver's docstring points there. |
| 8 | Rename `StirrerStatus` to `StirrerParams`? | rename | `get_stirrer_params()` returns a `StirrerParams`. |
| 9 | The Operator UI's calibration screens skip only `lighting` | skip instrument calibration for this module | The calibration wizard, the instrument-offset modal and labware calibration leave deck-mounted instruments out, as the core and the CLI already did. A stirrer is never listed, captured, given offsets or picked as a reference, and doesn't count towards single- or multi-instrument calibration. |

### What's in it

**Commit 1: the stirrer type and the `stir` command**
- `instruments/stirrer/`: the interface, the `StirrerParams` model, exceptions, and two vendors:
  - `pawduino`: the real module. `connect()` checks that the firmware answers `30`/`31`.
  - `mock`: models the firmware's ramp, for `--mock` runs and tests.
- `disconnect_instruments()` stops every stirrer first, as it already turns lights off. So an aborted run never leaves one spinning.
- The gantry loader refuses non-zero `offset_x`, `offset_y` or `depth` on a deck-mounted entry.
- These skip deck-mounted instruments: bounds, home poses, the setup summary, both calibration CLIs, and head moves. `_resolve_instrument` refuses a deck-mounted one, and `InstrumentedGantry.head_instruments` lists the others.

**Commit 2: three head-geometry paths that came after `496819c`**, the CubOS the CubXL runs:
- The motion planner's tool envelopes.
- Offset calibration.
- The loader now refuses a `motion_envelope` on a deck-mounted entry.

**Commit 3: `StirrerStatus` → `StirrerParams`** (answer 8).

**Commit 4: the firmware, and the docs** (answer 7)
- `stirrer/vendors/pawduino_firmware/`: `include/Stirrer.h` and `src/Stirrer.cpp` (fan PWM on D10, Hall-sensor speed loop on D2, kick from rest, stall recovery, timed runs), `panda_arduino_228615b.patch`, and the README.
- The patch also removes `mixInPlace()`'s second default argument in `Pipette.cpp`. Without that, `228615b` doesn't compile.
- `docs/gantry-setup.md` gets a stirrer entry, `docs/protocol-yaml.md` a `stir` section, and the instruments README a row. None of these existed yet.

**Commit 5: the Operator UI skips deck-mounted instruments in calibration** (answer 9)
- `gantry/instrumentMount.ts`: `DECK_MOUNTED_TYPES` (`stirrer`), mirroring `mount: deck` in `registry.yaml`. A unit test reads `registry.yaml`, so the two can't drift apart.
- `CalibrationWizard`: the instrument list is head instruments only. So a stirrer is never offered as the leftmost or lowest instrument, never recorded, and not counted: one pipette plus a stirrer takes the single-instrument path.
- `calibrationMath.buildCalibratedConfig` never writes offsets or depth onto a deck-mounted entry.
- `InstrumentOffsetCalibrationModal` doesn't list, capture or preview a stirrer. Before, it asked for a capture of the stirrer, which the API then refused with 422.
- `LabwareCalibrationModal`: a stirrer is no longer a reference-instrument choice. As the default, it would have calibrated labware with zero offsets.
- `docs/calibration.md` and `docs/operator-ui/calibrate-gantry.md` say so. Lighting is unchanged.

**Commit 6: tests for the diff-coverage gate**
- The first two commits covered 82% of their changed core lines (74 of 420 missed), under CI's 90%. 54 new tests bring it to 100%. No source changes.
- `test_pawduino_stirrer.py`: the `pawduino` vendor on a fake serial port. Connect and its failures (each one releases the shared port), disconnect, error mapping, `wait_until_stopped` on a fake clock, and the status poller, whose threads are always joined.
- `test_mock_sim_and_stir.py`: the mock vendor, the simulated ramp, and `stir`'s edge cases.
- `test_deck_mounted_paths.py`: the calibration paths and setup validation skip a stirrer and keep everything else. The bounds and home-pose checks flag a camera but not a stirrer with the same offsets.

### Checked

- `packages/core`: **3873 passed**, 34 skipped. That's upstream `6e5cffe`'s 3779 plus 94 new. **Diff coverage 100%** of the changed core lines (`diff-cover` against `6e5cffe`, as CI runs it).
- `services/api`: 371 passed. `services/sila`: 84 passed.
- `apps/operator-web`: lint clean, 575 unit tests pass (567 before commit 5), `npm run build` OK. Run with Node 24; CI uses 22.
- Docs: `mkdocs build --strict` passes.
- Firmware: from a fresh clone of PANDA_Arduino `228615b`, the README's steps build with PlatformIO for the Uno: flash 19,210 of 32,256 bytes, RAM 1,496 of 2,048 (16,308 and 1,415 without the stirrer). This exact image hasn't been flashed. The CubXL runs the same stirrer code on its own patched firmware.
- On this branch, the CubXL's stir-only protocol passes `validate_setup`, and `run_protocol --mock` runs all 5 steps. Its 45-step transfer protocol fails only on the tipped-pipette hover limit (gantry Z 150 > 122), which `main` has without this PR. None of the failures involves the stirrer.
- On the Pi's CubOS (`496819c` + 4 local patches), byu-vcl's version of commits 1 and 3 gives 2586 passed, and there the 45-step protocol passes `validate_setup` and `--mock` runs all 45 steps.
- On hardware, the same code with the old method names (`set_speed`/`status`) ran on the CubXL on 2026-11-17, -18, -19 and -24:
  - The 45-step protocol ran 45/45 twice. It stirs vial 1 while vial 2 is uncapped, aspirated from and recapped, and stops the stirrer before vial 1 is opened.
  - CubOS sent every start and stop, and the run teardown stopped the stirrer.
  - The module didn't always turn: it had wiring faults, since fixed, and a weak start from rest. The under-deck version, which the firmware README points to, holds speed once it turns. Its v2, with more room around the magnet carrier, is printed but not tested yet.
  - Records: byu-vcl `cubos/results/stir_*`.
- **CubOS's CI hasn't run here.** This fork has never run a workflow, so Actions are probably still disabled on it. The results above are from a GitHub runner, not from this PR's checks.

The logs are in byu-vcl `cubos/fork/stirrer-approach-1/checks/`.

### Not in it

- **The vial–stirrer binding and interlocks.** These belong to the deck-instrument design.
- **Several stirrers per Arduino.** The firmware drives one.
- **The Operator UI outside calibration.** The deck view still draws a stirrer as if it were on the head, and the gantry editor still shows offset and depth fields for it.

### Open points for review

1. `PawduinoLink.acquire()` keys on the exact port string. A `by-id` path for one instrument and `/dev/ttyACM0` for another would open the Uno twice, and the second open resets it. Normalising with `os.path.realpath` would remove that trap. It isn't in this PR.
2. The UI knows which types are deck-mounted from a constant that mirrors `registry.yaml`, the way it already mirrors the Pawduino light levels. A unit test keeps the two in step. A type added only through an external registry overlay wouldn't be recognised; exposing `mount` over the API would fix that.

Refs vertical-cloud-lab/byu-vcl#133

🤖 Generated with [Claude Code](https://claude.com/claude-code)
