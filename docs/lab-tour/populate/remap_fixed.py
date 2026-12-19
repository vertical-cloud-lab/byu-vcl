"""Re-run the global mapper with each phone's lens held at the values the largest model solved for.

    python populate/remap_fixed.py OUT [--from sparse/0] [--to sparse_fixed]

The big model (691 images) pins each phone's focal length and k1 far better than the short pieces do, where
the two phones' focal lengths came out 3-4% longer (1075 / 1092 px against 1038 / 1056 px) and the scale
inside those pieces drifts with them. Holding the lenses fixed makes every piece use the same intrinsics.
"""
import argparse
import os
import shutil
import time

import pycolmap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--src', default='sparse/0')
    ap.add_argument('--to', default='sparse_fixed')
    ap.add_argument('--focal-scale', type=float, default=1.0, help='multiply both focal lengths (to test which one keeps the walls square)')
    a = ap.parse_args()
    ref = pycolmap.Reconstruction(os.path.join(a.out, a.src))
    db = os.path.join(a.out, 'database.db')
    work = os.path.join(a.out, f'database_{a.to}.db')
    shutil.copy(db, work)
    d = pycolmap.Database.open(work)
    for cam in d.read_all_cameras():
        prm = list(ref.cameras[cam.camera_id].params)
        prm[0] *= a.focal_scale
        cam.params = prm
        cam.has_prior_focal_length = True
        d.update_camera(cam)
        print('camera', cam.camera_id, [round(p, 4) for p in cam.params])
    d.close()
    sparse = os.path.join(a.out, a.to)
    shutil.rmtree(sparse, ignore_errors=True)
    os.makedirs(sparse)
    opts = pycolmap.GlobalPipelineOptions()
    opts.mapper.global_positioning.use_gpu = False
    opts.mapper.bundle_adjustment.refine_focal_length = False
    opts.mapper.bundle_adjustment.refine_extra_params = False
    t0 = time.time()
    recs = pycolmap.global_mapping(work, os.path.join(a.out, 'images'), sparse, opts)
    for k, r in enumerate(sorted(recs.values(), key=lambda r: -r.num_reg_images())):
        dd = os.path.join(sparse, str(k))
        os.makedirs(dd, exist_ok=True)
        r.write(dd)
        names = sorted(im.name for im in r.images.values())
        print(f'model {k}: {r.num_reg_images()} images {names[0]}..{names[-1]}, {r.num_points3D()} points', flush=True)
    print(f'mapping {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
