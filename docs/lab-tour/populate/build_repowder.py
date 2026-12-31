"""The refined rePowder made light for the lab tour: populate/assets/repowder_refined.glb and its sidecar .json.

    python populate/build_repowder.py repowder.glb repowder_dims.json out.glb out.json <commit>

build_assets.py runs this on byu-vcl's vertical-lab/repowder/export at the commit it pins (REPOWDER_COMMIT, the one
place to change to move to a newer version). From the export's GLB it keeps the machine as it stands now and:
- leaves out the cup (off, Dec 30) and the export's room and zones nodes: the tour draws its own room, and draws the
  mat, the walkway line and Mark A from the sidecar (world.js, kinds repowderMat and repowderWalkway). The keep-out
  zones, with Audrey's stay-out right of the couplings added, are in the sidecar but not drawn;
- leaves out the utilities the export assumes (argon cylinder and regulator, vacuum pump, heat exchanger, air FRL) and
  the pipe runs to them: the walk puts the tour's own heat exchanger, cylinders and pump elsewhere (inventory.py);
- leaves out the parts sealed inside the furnace, under its lid and inside the chamber (crucible, coil, insulation,
  slugs, the stack's plate, the catch bowl): nobody sees them, and the coil alone is 48k of the 174k triangles;
- moves the hose loop's far leg 9 mm further out. Audrey's 166 mm is to the hose's near side (her answers of Dec 30,
  DAL robot/readings.md), so the leg spans 166-184 mm and is centered at 175, where the export has 166;
- thins the big curved parts (hoses, cables, coil leads) with fast_simplification.
The GLB is in glTF axes (m, +Y up, +Z toward the operator) with Mark A, the floor under the cone's axis, at the origin;
the sidecar has the commit, what was kept and left out, the box, and the readings the scene draws from.
"""
import json
import sys

import numpy as np
import trimesh

UTILITIES = ['argon_cylinder', 'argon_regulator', 'argon_gauges', 'vacuum_pump', 'pump_sight_glass', 'heat_exchanger',
             'hx_grille', 'hx_display', 'air_frl', 'pipe_water_supply', 'pipe_water_return', 'pipe_argon', 'pipe_air',
             'pipe_vacuum']
SEALED = ['crucible', 'nozzle_holder', 'nozzle', 'nozzle_white', 'graphite_seal', 'nut', 'bottom_insulation',
          'side_insulation', 'top_insulation', 'coil', 'oring', 'sealing_rod', 'rod_adapter', 'holder_arm', 'lever_clevis',
          'lever_pin', 'lift_post', 'thermocouple', 'tc_plug', 'slug0', 'slug1', 'slug2', 'slug3', 'plate', 'connector',
          'upper_sonotrode', 'catch_bowl']
THIN = 2000            # parts with more triangles than this (the hoses, the tower cable) are thinned to about a quarter, never under THIN
LOOP_SHIFT = 9.0       # mm: the far leg's center from 166 to 175


def mark_a_to_gltf(v):
    """Mark A mm (x right, y back, z up) to glTF m (X right, Y up, Z toward the operator)."""
    return np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]) / 1000.0


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def fix_hose_loop(mesh):
    """The first hose (the one that comes down to the floor) runs out along the floor to its far leg and up into the
    cabinet: shift its vertices +x, fully from x 157 (the old leg's near side) out, blending in from x 140."""
    mesh = mesh.copy()
    mesh.merge_vertices()
    parts = mesh.split(only_watertight=False, repair=False)
    out = []
    for p in parts:
        v = p.vertices.copy()
        if v[:, 2].min() < 20.0:
            s = np.clip((v[:, 0] - 140.0) / (157.0 - 140.0), 0.0, 1.0)
            v[:, 0] += LOOP_SHIFT * s
        out.append(trimesh.Trimesh(v, p.faces, process=False))
    return trimesh.util.concatenate(out), [round(float(p.vertices[:, 0].max()), 1) for p in parts]


def simplify(mesh, n):
    import fast_simplification
    m = mesh.copy()
    m.merge_vertices()
    keep = max(THIN, len(m.faces) // 4)
    if len(m.faces) <= keep:
        return m
    v, f = fast_simplification.simplify(m.vertices.astype(np.float64), m.faces, target_reduction=1 - keep / len(m.faces))
    return trimesh.Trimesh(v, f, process=True)


def main(src, dims_path, out_glb, out_json, commit):
    dims = json.load(open(dims_path))
    parts = dims['parts']
    machine = [n for n in dims['groups']['machine'] if n not in UTILITIES and n not in SEALED]
    sc = trimesh.load(src, file_type='glb', force='scene', process=False)
    out = trimesh.Scene()
    report = {}
    tris0 = tris1 = 0
    for name in machine:
        g = sc.geometry[name]
        m = trimesh.Trimesh(g.vertices.copy(), g.faces.copy(), process=False)   # mm, Mark A
        n0 = len(m.faces)
        if name == 'cone_hoses':
            m, legs = fix_hose_loop(m)
            report['hose_loop'] = {'shift_mm': LOOP_SHIFT, 'far_leg_center_mm': 166 + LOOP_SHIFT, 'hoses_max_x_mm_before': legs,
                                   'max_x_mm_after': round(float(m.vertices[:, 0].max()), 1)}
        if n0 > THIN:
            m = simplify(m, n0)
        m.vertices = mark_a_to_gltf(m.vertices)                                  # (x, z, -y) is a rotation: winding kept
        m.merge_vertices()
        m = trimesh.graph.smooth_shade(m, angle=np.radians(35))                  # smooth curves, crisp edges (the export has no normals)
        c = [srgb_to_linear(v) for v in parts[name]['color']]   # the dims' colors are sRGB; glTF's baseColorFactor is linear
        op = parts[name].get('opacity', 1.0)
        mat = trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=[*c, op], metallicFactor=0.1, roughnessFactor=0.6,
                                                  alphaMode='BLEND' if op < 1 else 'OPAQUE')
        m.visual = trimesh.visual.TextureVisuals(material=mat)
        out.add_geometry(m, node_name=name, geom_name=name)
        tris0 += n0
        tris1 += len(m.faces)
    data = out.export(file_type='glb', include_normals=True)
    open(out_glb, 'wb').write(data)
    b = np.array([parts[n]['box_mark_a'] for n in machine])
    box = [float(b[:, 0].min()), float(b[:, 1].max()), float(b[:, 2].min()), float(b[:, 3].max()), float(b[:, 4].min()), float(b[:, 5].max())]
    d = dims['dims']
    pick = ['room.mat', 'room.mat_t', 'room.walkway_y', 'room.wall_left_x', 'room.wall_right_x', 'room.wall_back_y',
            'room.ceiling_z', 'room.outlet', 'room.red_switch', 'machine.height', 'cabinet.top_z', 'cabinet.front_y', 'cabinet.back_y',
            'cabinet.x', 'chamber.front_y', 'couplings.edge_r', 'couplings.loop_far_r', 'cone.swing_clear_r', 'handles.clear_beyond',
            'handles.drop', 'chamber.underside_z', 'cone.kf_face_z']
    side = {
        '_about': 'The refined rePowder as the lab tour loads it (populate/build_repowder.py). Mark A frame, mm, except glb_box_m.',
        'source': f'https://github.com/vertical-cloud-lab/byu-vcl/tree/{commit}/vertical-lab/repowder/export',
        'commit': commit,
        'built_from_commit': dims.get('built_from_commit'),
        'kept': machine,
        'left_out': {'cup': dims['groups']['cup'], 'room': dims['groups']['room'], 'zones': dims['groups']['zones'],
                     'utilities': UTILITIES, 'sealed': SEALED},
        'triangles': {'kept_parts_before': tris0, 'after': tris1, 'export_total': int(sum(len(g.faces) for g in sc.geometry.values()))},
        'box_mark_a': box,
        'status': {n: parts[n]['status'] for n in machine},
        'dims': {k: d[k] for k in pick if k in d},
        'room_parts_box': {n: parts[n]['box_mark_a'] for n in dims['groups']['room']},
        'zones': {
            'handles': {'box': parts['zone_handles']['box_mark_a'], 'what': "the handles' sweep in use (x +-300), above the KF face"},
            'cone_swing': {'r': d['cone.swing_clear_r']['value'], 'z': [0, d['cone.kf_face_z']['value']], 'what': "the cone's swing-out circle"},
            'right_of_couplings': {'box': [d['couplings.edge_r']['value'], parts['base_frame']['box_mark_a'][1],
                                           d['chamber.front_y']['value'], d['cabinet.front_y']['value'], 0.0,
                                           parts['cone_couplings']['box_mark_a'][5]],
                                   'what': "Audrey, Dec 30: stay out of everything right of the couplings, from their "
                                           "closest edge (65.97 mm) down to the floor; drawn out to the right rail, between the "
                                           "chamber's front and the cabinet's front, up to the couplings' top"}},
        'fixes': report,
    }
    json.dump(side, open(out_json, 'w'), indent=1)
    print(f'{out_glb}: {len(machine)} parts, {tris0} -> {tris1} triangles, {len(data) / 1e6:.2f} MB')


if __name__ == '__main__':
    main(*sys.argv[1:6])
