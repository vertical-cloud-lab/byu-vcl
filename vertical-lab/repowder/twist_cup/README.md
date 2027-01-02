# The twist-collar collection cup's parts (digital-alloy-lab PR 647)

These meshes are copied unchanged from
[digital-alloy-lab PR 647](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647), branch
`claude/issue-646-20261223-1913`, commit `d5fabf4` (`d5fabf45d74ae0ae26d36629a33466d8ee94df18`), folder
`atomizer-collection-cup/robot/out/cad/`. That PR designed the cup. It replaces the atomizer's stock glass cup and
its valve with a steel pot that hangs from an adapter on the cone's KF-50 flange and is locked by turning a bronze
collar 45°. The PR's later commits up to `e6bd00e` changed only its README and added a measuring sheet.

Checked again against PR 647 at `81ce48a` (2026-12-24, 01:41 UTC), by git blob id: the nine files here that PR 647
still has are byte-identical there. Those later commits are for CB 154's fixed arm. They removed
`rest_stand.stl` (its two-nest `pot_stand.stl` replaces it) and added `lid_station.stl`, a raised station at the
machine that `lid_fork.stl` is the fork of. The clip keeps the cart's layout, so `rest_stand.stl` stays here as it was
at `d5fabf4`.

`machine_cone.stl` is the exception. It is ours: solids 0–3 (the flange and neck, the side port, the shell, the water
jacket) of PR 647's `atomizer-collection-cup/cad/out/machine_cone_section.step` at `d5fabf4` (sha256
`39f50735d3ea20d024e511085f809e734a18e623163f3008ae3520c1d8cf1e56`), tessellated with CadQuery 2.8 at tolerance
0.08 mm and angular tolerance 0.15 rad by `python twist_cup.py cone <step>`. The STEP itself isn't copied.

[`../../twist_cup.py`](../../twist_cup.py) loads these files, maps them into the model's frame, and holds the cup's
numbers (the collar's helix, the twist, the grip and the cycle), each with its source in PR 647. The clip that uses
them is [`../../atom_container.py`](../../atom_container.py).

**Frame.** Every file except `fingertip.stl` and `rest_stand.stl` is in PR 647's frame, with the pot seated: the
origin is on the cone's axis at the KF-50 flange's face, z up, and the pot body runs from z −212 to −43. That frame
maps to the model's by a translation of (+288, 0, +238) mm (`twist_cup.OFF`). `collar.stl` is at its home angle (twist
0), and the locked collar is the same mesh turned +45° about z. `lid.stl` and `lid_fork.stl` are drawn where the
adapter is. The lid's pins aren't exported, so the clip reuses `adapter_pins.stl` in the lid's frame. `fingertip.stl`
is the +x fingertip at a 79 mm gap in PR 647's tool frame (approach +y, closing along x, z up). `rest_stand.stl` has
the pot's bottom at z = 0.

| File | Part | sha256 |
| --- | --- | --- |
| `adapter.stl` | adapter, 316L, on the cone's KF-50 flange: 80.0 H8 socket, O-ring groove | `e4b17947eebc23649859b2f9df8f6a37d35760b4011db7f13ff939235eb97b85` |
| `adapter_pins.stl` | its three Ø6 pins at 90°, 210° and 330° | `01f73c38f413a51186ee42a47f27aead4c75668131b47e1e3db4ca90b54c5027` |
| `collar.stl` | collar, C95400 bronze, OD 111, three helical slots, home angle | `fc49352a915e12309ac558254ad758e182ee3083c6476dcb33eaae3bac0dd436` |
| `fingertip.stl` | one of the 2F-85's two fingertips for the collar (+x tip) | `e5cf0757605c136bdd8133debc0eef81fa1b04811e52257418f0cdcbcb814bd4` |
| `lid.stl` | lid, 6061, the same socket, with a Ø125 flange for the fork | `00db7a5deb09ce25dbb32e5c3809565eccc3c45914e1973341f02bbde8530fc1` |
| `lid_fork.stl` | lid fork, holds a lid by its flange, keyed by a dowel | `72d9eeb54d003b8f9141e11ae696482a09ac48a7a2182e7a411907bb2578b8d4` |
| `machine_cone.stl` | the atomizer's cone (ours, from PR 647's STEP, see above) | `d289ecb4ffd553f86810f0f772d51c1dc5f7649df46963102d315803f63b9514` |
| `oring_AS568-235.stl` | the FKM O-ring, drawn uncompressed | `6d6cda7b58522a464453ab08a938fc6f1f39232f7c57932df9f36b05ff3526c6` |
| `pot_body.stl` | pot, 80.0 f7 spigot, 72.9 bore | `0b4fbda7a63286c23b00b73bdbdd398b3c944a810da9c4c83e39225d9bd4cf7f` |
| `rest_stand.stl` | rest stand for a pot | `6e62ba2575895455e2adf9cb3052586b4e559d19b471336dde6669946366bd00` |
| `retaining_ring.stl` | the ring that keeps the collar on the pot | `d3b14b593098634ecf10041c4ebfbb7ddd17e692a33c0a18f9fdfb9d7af756a9` |
