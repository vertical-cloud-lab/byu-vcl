"""Solve the shorts' frames against the walk frames held fixed at their plan poses.

    python electrical/anchor_sfm.py WORK [SECONDS]

WORK holds database.db (features and matches from run_sfm.py, plus match_pairs.py's shorts-against-walk pairs),
images/ and sparse/0 (run_sfm.py's joint model, used only for its rig and camera bookkeeping). Steps:
1. keep only the 320 walk frames, put each at its pose from ../populate/sfm_poses.json and its phone's calibrated
   lens, and triangulate the walk's own points from those fixed poses (WORK/anchor/walk);
2. continue that model with COLMAP's incremental mapper, walk poses fixed, registering whatever frames of the
   shorts it can (WORK/anchor/0). The result is in plan coordinates directly: X = x, Y = h, Z = y.
"""
import json
import os
import sys
import time

import numpy as np
import pycolmap

HERE = os.path.dirname(os.path.abspath(__file__))
WALK = json.load(open(os.path.join(HERE, '..', 'populate', 'sfm_poses.json')))
LENS = {'A': [1037.95, 640, 360, 0.021], 'B': [1055.92, 640, 360, 0.015]}


def main():
    work = sys.argv[1]
    secs = int(sys.argv[2]) if len(sys.argv) > 2 else 2400
    db, img = os.path.join(work, 'database.db'), os.path.join(work, 'images')
    out = os.path.join(work, 'anchor'); os.makedirs(out, exist_ok=True)
    rec = pycolmap.Reconstruction(os.path.join(work, 'sparse', '0'))
    t0 = time.time()
    name_of = {im.frame_id: im.name for im in rec.images.values()}
    for fid in list(rec.reg_frame_ids()):
        fr = rec.frame(fid)
        name = name_of.get(fid, '')
        key = name[5:-4] if name.startswith('walk_') else None
        if key not in WALK:
            rec.deregister_frame(fid); continue
        p = WALK[key]
        R = np.array(p['R']); C = np.array(p['pos'])
        fr.rig_from_world = pycolmap.Rigid3d(pycolmap.Rotation3d(R), -R @ C)
    for im in rec.images.values():
        if im.name.startswith('walk_'):
            rec.cameras[im.camera_id].params = LENS[im.name[-5]]
    for pid in list(rec.point3D_ids()):
        rec.delete_point3D(pid)
    walk_dir = os.path.join(out, 'walk'); os.makedirs(walk_dir, exist_ok=True)
    o = pycolmap.IncrementalPipelineOptions()
    tri = pycolmap.triangulate_points(rec, db, img, walk_dir, clear_points=True, options=o, refine_intrinsics=False)
    print('walk model:', tri.num_reg_images(), 'frames,', tri.num_points3D(), 'points, %.0f s' % (time.time() - t0), flush=True)
    o = pycolmap.IncrementalPipelineOptions()
    o.fix_existing_frames = True
    o.multiple_models = False
    o.max_runtime_seconds = secs
    o.num_threads = 4
    o.extract_colors = False
    o.mapper.abs_pose_min_num_inliers = 15
    o.mapper.abs_pose_min_inlier_ratio = 0.2
    recs = pycolmap.incremental_mapping(db, img, out, o, input_path=walk_dir)
    for k, r in recs.items():
        cnt = {}
        for im in r.images.values():
            if im.has_pose and not im.name.startswith('walk_'):
                g = im.name.split('_t')[0]; cnt[g] = cnt.get(g, 0) + 1
        print('model', k, r.num_reg_images(), 'frames', cnt, flush=True)
    print('done in %.0f s' % (time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
