"""Pose the PiPER's link meshes (robot-arms, Digital Twin/assets/piper, from MuJoCo Menagerie, MIT) with the
twin's own modified-DH table and write one GLB.

    python populate/build_piper.py SRC_DIR OUT.glb [q1 ... q6 in degrees]

SRC_DIR holds base.stl, link1..6.stl, finger1/2.stl and robot_piper.yaml. The meshes sit in the DH frames of the
table's `dh_is_offset_0` variant (the one AgileX's URDF matches), so that is the table used here. The GLB is
Y-up with the arm's x (forward) along +Z, like every model in ../scene/models.js.
"""
import sys

import numpy as np
import trimesh
import yaml


def link_T(a, alpha, theta, d):
    ca, sa, ct, st = np.cos(alpha), np.sin(alpha), np.cos(theta), np.sin(theta)
    return np.array([[ct, -st, 0, a], [st * ca, ct * ca, -sa, -sa * d], [st * sa, ct * sa, ca, ca * d], [0, 0, 0, 1]])


def main():
    src, out = sys.argv[1], sys.argv[2]
    q = np.radians([float(v) for v in sys.argv[3:9]]) if len(sys.argv) > 8 else np.zeros(6)
    cfg = yaml.safe_load(open(f'{src}/robot_piper.yaml'))
    rows = cfg['kinematics']['dh_is_offset_0']
    T = np.eye(4)
    frames = []
    for (a, al, th, d), qi in zip(rows, q):
        T = T @ link_T(a / 1000, np.radians(al), np.radians(th) + qi, d / 1000)
        frames.append(T.copy())
    white = [236, 238, 240, 255]
    dark = [52, 56, 62, 255]
    parts = [('base', np.eye(4), dark)] + [(f'link{i + 1}', frames[i], white if i in (1, 2) else dark) for i in range(6)]
    parts += [('finger1', frames[5], dark), ('finger2', frames[5], dark)]
    # arm frame: x forward, y left, z up  ->  three.js: Z forward, X right... use (x, y, z) -> (-y, z, x)
    R = np.array([[0, -1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)
    scene = trimesh.Scene()
    for name, Tm, rgba in parts:
        m = trimesh.load(f'{src}/{name}.stl')
        m.apply_transform(R @ Tm)
        m.visual = trimesh.visual.ColorVisuals(m, face_colors=np.tile(rgba, (len(m.faces), 1)))
        scene.add_geometry(m, node_name=name, geom_name=name)
    scene.export(out)
    print(out, scene.bounds.round(3).tolist())


if __name__ == '__main__':
    main()
