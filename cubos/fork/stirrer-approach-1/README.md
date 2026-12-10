# The stirrer PR for the lab's CubOS fork

The stir module's first CubOS PR, [vertical-cloud-lab/CubOS#1](https://github.com/vertical-cloud-lab/CubOS/pull/1),
opened (draft) by @sgbaird on 2026-12-05 from patches 0001–0002 here, head `12ece77`. Patches
0003–0005 follow @alexc2684's answers of 2026-12-01
([#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133#issuecomment-7297530211)), and
0006 adds the tests that CubOS's diff-coverage gate needs. **All six have been on the PR since
2026-12-05 16:08 UTC** (head `1588db4`): `open_pr.sh` fast-forwarded the branch from `12ece77`
in an `@claude` run with the fork's deploy key ([log](checks/push_2026-12-05.txt)). A deploy key
can't edit the PR, so the new `PR_BODY.md` was handed over to paste by hand.

| file | what it is |
|---|---|
| [`patches/`](patches/) | `git format-patch` series on upstream `main` `6e5cffe` (2026-11-22) |
| [`PR_BODY.md`](PR_BODY.md) | the PR description, including how each of Alex's answers is reflected |
| [`open_pr.sh`](open_pr.sh) | rebuilds the series, checks its tree, then opens the PR or, now that it exists, fast-forwards its branch and refreshes its description |
| [`checks/`](checks/) | test summaries and `validate_setup` / `run_protocol --mock` logs |

## The series

| patch | commit | what |
|---|---|---|
| 0001 | `2324d08` | the `stirrer` type (`mount: deck`), the `pawduino` and `mock` vendors, the `stir` command, and the head-geometry skips that exist on the Pi's `496819c` |
| 0002 | `12ece77` | the same skips for three paths newer than `496819c`: the motion planner's tool envelopes, offset calibration, and `motion_envelope` in the gantry YAML |
| 0003 | `02138a8` | `StirrerStatus` → `StirrerParams` (Alex, 12-01: "Rename") |
| 0004 | `0ead207` | the firmware in `stirrer/vendors/pawduino_firmware/`, next to the `pawduino` driver, with a README that points to [`hardware/vial-stirrer-cubxl/BUILD.md`](../../../hardware/vial-stirrer-cubxl/BUILD.md) (Alex: "Firmware can live at ... the driver layer ... points to documentation on how to setup and build the stirrer module"). Also the stirrer and `stir` in CubOS's docs, which didn't have them |
| 0005 | `26d5cf1` | the Operator UI's calibration skips deck-mounted instruments (Alex: "You can skip instrument calibration for this module") |
| 0006 | `1588db4` | 54 tests for CubOS's diff-coverage gate. The PR as opened covered 82% of its changed core lines, and CI needs 90%. Now 100% |

### Alex's 2026-12-01 answers

1. **Should a timed `stir` block by default?** "I'd say yes, unless you guys do asynchronous
   workflows?" It already does. We do run asynchronously: the 5× protocol starts the stirrer
   with `wait: false` and works on vial 2 while it stirs. So both forms stay, and nothing
   changed.
2. **Where should the firmware live?** In patch 0004, next to the driver that talks to it. It is
   [`../../firmware/panda-arduino-stirrer.patch`](../../firmware/panda-arduino-stirrer.patch)
   moved onto upstream [BU-KABlab/PANDA_Arduino](https://github.com/BU-KABlab/PANDA_Arduino)
   `228615b` instead of the CubXL's patched tree. `Stirrer.h`, `Stirrer.cpp` and the changes to
   `Interface.cpp` and the sketch are byte-for-byte the same. Only `Interface.h` differs:
   upstream has no command 29 (the CubXL's pipette-driver status), so 30 and 31 follow 28.
   Upstream `228615b` doesn't compile as it is (`mixInPlace()` has its default argument twice),
   so the patch also carries the CubXL's one-line fix for that.
3. **Return type:** renamed, in patch 0003.
4. **Calibration:** "You can skip instrument calibration for this module." The core and the
   calibration CLIs already did. Patch 0005 makes the Operator UI do the same: the calibration
   wizard, the instrument-offset modal and labware calibration leave deck-mounted instruments
   out. Before, the offset modal asked for a capture of the stirrer, which the API then refused
   (422), and labware calibration could pick the stirrer as its reference instrument.

### The firmware build

On a GitHub runner with PlatformIO 6 (`atmelavr`, `uno`), from a fresh clone of upstream
`228615b`, the README's own steps (copy `include/` and `src/`, `git apply` the patch):

| tree | flash (of 32,256) | RAM (of 2,048) |
|---|---:|---:|
| upstream `228615b` + the build fix | 16,308 | 1,415 |
| + the stirrer | **19,210** | **1,496** |

The stirrer adds 2,902 bytes of flash and 81 of RAM, about what it added to the CubXL's image
on 2026-10-19 (+2,872 and +81). Not flashed: nothing in this run touched the CubXL.

## How it was checked (2026-12-05, GitHub runner, Python 3.12)

[`checks/tests.txt`](checks/tests.txt):

| tree | suite | result |
|---|---|---|
| the PR as opened (`12ece77`) | `packages/core` | 3818 passed, 34 skipped. **Diff coverage 82%** (74 of 420 changed lines missed): fails CI's 90% gate |
| the series (`1588db4`, tree `dd6279f`) | `packages/core` | **3873 passed**, 34 skipped (54 new). **Diff coverage 100%** |
| the series | `services/api` / `services/sila` | 371 / 84 passed |
| the series | `apps/operator-web` | lint clean; **575 unit tests** pass (567 before patch 0005); `npm run build` OK. Node 24, CI uses 22 |
| the series | docs | `mkdocs build --strict` OK |
| Pi base + 11-17 patch + rename (tree `651016d`) | `packages/core` | 2586 passed, 17 skipped (2585 on 11-26, plus one new test) |

The machine's own stirrer configs, run offline with
[`cub_xl_ben_3_instrument_stirrer.yaml`](../../configs/gantry/cub_xl_ben_3_instrument_stirrer.yaml)
and [`stir_module_trial_stirrer.yaml`](../../configs/deck/stir_module_trial_stirrer.yaml),
give the same results as on 11-26:

| protocol | fork series (upstream base) | Pi base + rename |
|---|---|---|
| [`stir_only_check.yaml`](../../configs/protocol/vcl/stir_only_check.yaml) | validate PASS, mock 5 steps | validate PASS, mock 5 steps |
| [`stir_transfer_5x.yaml`](../../configs/protocol/vcl/stir_transfer_5x.yaml) | 22 violations, all the tipped-pipette hover at gantry Z 150 > `z_max` 122. Upstream still lacks the clamp in the first fork PR, and none of the violations involves the stirrer. | validate PASS, mock **45 steps** |

**CubOS's CI hasn't run on the fork PR.** The fork has never run a workflow. The 12-05 push of
`1588db4` started none either, and GitHub Actions didn't even create a check suite for it,
although `Tests`, `Application image` and `Windows Installer` all trigger on this PR. So Actions
are off on the fork, as GitHub sets them for a new fork. An admin can turn them on in the fork's
Actions tab. Then reopen the PR or push to it, because turning Actions on doesn't replay past
events. Turning Actions on also lets two workflows make releases on the fork: `Windows Installer`
on every push to the fork's `main`, a sync included, and `Weekly Release` on a weekly schedule.
Disable those two if the fork shouldn't make releases.

## The Pi

[`../../patches/stirrer-approach-1-rename.patch`](../../patches/stirrer-approach-1-rename.patch)
applies the renames (`set_stirrer_params`, `get_stirrer_params`, and now `StirrerParams`) on top
of the 11-17 patch. Commit 2 has no counterpart there, because its code doesn't exist on
`496819c`. With both patches applied, the tree is `651016d`. **It isn't applied on the Pi.** The
Pi's behaviour would be the same, since only names change, and the Pi keeps byu-vcl's own
firmware.

## To update the PR

Either:

1. **From an `@claude` run** in byu-vcl or digital-alloy-lab, once that repo's `claude.yml` passes
   `CUBOS_FORK_DEPLOY_KEY` (byu-vcl [PR 508](https://github.com/vertical-cloud-lab/byu-vcl/pull/508)):
   comment `@claude run cubos/fork/stirrer-approach-1/open_pr.sh`. The key is an SSH deploy key
   with write access to `vertical-cloud-lab/CubOS` and nothing else, so the run can push the
   branch but can't touch the PR itself. It doesn't refresh the description, and if no PR
   exists it prints a compare link that opens one under the name of whoever clicks it.
2. **Or run it yourself**, with your own `git` and `gh` logins, which also refreshes the
   description (on Windows, add `-c core.autocrlf=false` to the clone, or `git am` fails):
   ```bash
   git clone -q --depth 1 --filter=blob:none --sparse -b claude/issue-133-20261116-2143 https://github.com/vertical-cloud-lab/byu-vcl.git vcl-stirrer-pr
   cd vcl-stirrer-pr && git sparse-checkout set cubos/fork/stirrer-approach-1 && bash cubos/fork/stirrer-approach-1/open_pr.sh
   ```

The script rebuilds all the patches on `6e5cffe`, refuses any tree but the tested one, and then
pushes to `vcl/stirrer-approach-1` **only as a fast-forward** from `12ece77`. If the branch has
commits the series doesn't (a fixup pushed during review, say), it stops without pushing. With
your `gh` login it then replaces the PR description with `PR_BODY.md`, keeping the footer added
below its last line when the PR was opened. Nothing is force-pushed. `--dry-run` stops after the build check.

Once the PR has these commits, the fork branch is the source of truth, and this directory can go.
