"""Fetch the CAD the populated scene reuses and turn it into the GLBs under populate/assets/ (git-ignored).

    python populate/build_assets.py            # needs cascadio, trimesh, pyyaml, numpy (pip install cascadio trimesh pyyaml)

Every source is pinned to a commit. Nothing here is redistributed in this repo: Opentrons' OT-2 model is fetched from
Opentrons' own GitHub, as byu-vcl's lab-models does, and the lab's own CAD from its branches.

| GLB | from | how |
| --- | --- | --- |
| ot2.glb | Opentrons/ot2 reference model, "Detailed" STEP | cascadio, 1 mm tolerance (Y-up already) |
| cubxl, a1mini, h2d, repowder | byu-vcl lab-models (PR #240), exports/*.step | cascadio (Z-up, front -y) |
| lw_balance_hr100a, lw_media_bottle_gl45, lw_vial_20ml_powder | lab-models exports/labware | cascadio, 0.2 mm |
| piper_rest.glb | robot-arms Digital Twin assets/piper/*.stl (MuJoCo Menagerie, MIT) | build_piper.py, the twin's DH table |
| full_assembly_165.glb | powder-doser cad/full-assembly | copied (mm, Y-up) |
| tag_collar.glb | robot-arms AprilTags/Tag Cubes/print/A_collar_{white,black}.stl | trimesh, two colours, mm to m |
| repowder_refined.glb, .json | byu-vcl vertical-lab/repowder/export (the rePowder refined with Audrey's Dec 29 readings) | build_repowder.py (machine only, light; needs fast-simplification) |

The refined rePowder's commit is pinned in one place, REPOWDER_COMMIT below: to move to a newer version of the model,
change that line and run this again (then node render.mjs overview plan).
"""
import hashlib
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('ASSETS_OUT', os.path.join(HERE, 'assets'))
CACHE = os.path.join(OUT, 'src')
RAW = 'https://raw.githubusercontent.com'
LAB = f'{RAW}/vertical-cloud-lab/byu-vcl/7fc56b609dcdca21ca1e1fb01e0fad7bee82b6eb/lab-models/exports'
ARMS = f'{RAW}/vertical-cloud-lab/robot-arms/2600668dba8986f879d2a9ac199e927bc2dde8c9/PiPER%20Sandbox%20Scripts'
DOSER = f'{RAW}/vertical-cloud-lab/powder-doser/7f5b3b779e1d036f001c0cbf9f979721139b904d/cad/full-assembly/assembly'
# the refined rePowder (byu-vcl PR 318's model, refined 2026-12-31 with Audrey's readings at the machine): the ONE place
# its commit is pinned. inventory.py and the README read it from here; the scene reads it from the sidecar JSON.
REPOWDER_COMMIT = 'e80a9256e319b5fd753796754903086a032157b9'
REPOWDER = f'{RAW}/vertical-cloud-lab/byu-vcl/{REPOWDER_COMMIT}/vertical-lab/repowder/export'
OT2 = (f'{RAW}/Opentrons/ot2/ef9ede131ed1d64daf9a0df5b2140a0a8e56b632/reference-model/STEP/OT-2%20Reference%20Model%20Detailed.STEP',
       'f8bf145b878683337ec0f89b74668bd7e350d674777762fab9befbcd014b42d4')


def get(url, name, sha=None):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'byu-vcl-lab-tour'}), timeout=300) as r:
            open(path, 'wb').write(r.read())
    if sha and hashlib.sha256(open(path, 'rb').read()).hexdigest() != sha:
        sys.exit(f'{name}: sha256 mismatch')
    return path


def main():
    import cascadio
    import numpy as np
    import trimesh
    os.makedirs(OUT, exist_ok=True)
    step = [('ot2', get(*OT2[:1], 'ot2_detailed.step', OT2[1]), 1.0)]
    for n in ['cubxl', 'bambu_a1_mini', 'bambu_h2d', 'amazemet_repowder']:
        step.append(({'bambu_a1_mini': 'a1mini', 'bambu_h2d': 'h2d', 'amazemet_repowder': 'repowder'}.get(n, n), get(f'{LAB}/{n}.step', f'{n}.step'), 0.5))
    for n in ['balance_hr100a', 'media_bottle_gl45', 'vial_20ml_powder']:
        step.append((f'lw_{n}', get(f'{LAB}/labware/{n}.step', f'{n}.step'), 0.2))
    for name, src, tol in step:
        cascadio.step_to_glb(src, os.path.join(OUT, f'{name}.glb'), tol_linear=tol, tol_angular=0.5, include_materials=True)
        print(name)
    piper = os.path.join(CACHE, 'piper')
    os.makedirs(piper, exist_ok=True)
    for f in ['base', 'link1', 'link2', 'link3', 'link4', 'link5', 'link6', 'finger1', 'finger2']:
        get(f'{ARMS}/Digital%20Twin/assets/piper/{f}.stl', f'piper/{f}.stl')
    get(f'{ARMS}/Digital%20Twin/config/robot_piper.yaml', 'piper/robot_piper.yaml')
    subprocess.run([sys.executable, os.path.join(HERE, 'build_piper.py'), piper, os.path.join(OUT, 'piper_rest.glb')], check=True)
    d = get(f'{DOSER}/full_assembly.glb', 'full_assembly_165.glb')
    open(os.path.join(OUT, 'full_assembly_165.glb'), 'wb').write(open(d, 'rb').read())
    sc = trimesh.Scene()
    for part, rgba in [('white', [240, 240, 236, 255]), ('black', [30, 32, 36, 255])]:
        m = trimesh.load(get(f'{ARMS}/AprilTags/Tag%20Cubes/print/A_collar_{part}.stl', f'A_collar_{part}.stl'))
        m.apply_scale(0.001)
        m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(rgba, (len(m.faces), 1)))
        sc.add_geometry(m, node_name=part, geom_name=part)
    sc.export(os.path.join(OUT, 'tag_collar.glb'))
    print('piper_rest, full_assembly_165, tag_collar')
    rp = REPOWDER_COMMIT[:7]
    subprocess.run([sys.executable, os.path.join(HERE, 'build_repowder.py'), get(f'{REPOWDER}/repowder.glb', f'repowder_{rp}.glb'),
                    get(f'{REPOWDER}/repowder_dims.json', f'repowder_dims_{rp}.json'), os.path.join(OUT, 'repowder_refined.glb'),
                    os.path.join(OUT, 'repowder_refined.json'), REPOWDER_COMMIT], check=True)


if __name__ == '__main__':
    main()
