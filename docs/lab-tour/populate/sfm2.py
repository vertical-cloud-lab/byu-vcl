"""Take 2's camera path again, with one camera per phone, so each phone's intrinsics are solved on their own.

    python populate/sfm2.py OUT [--overlap 24] [--focal 1054] [--fix-focal]

Same SIFT + sequential matching + global mapper as ../take2/sfm.py, with two changes:
- Features are extracted in two passes (phone A's images, then phone B's), each with camera_mode SINGLE,
  so the database holds two cameras and the mapper refines a focal length and k1 for each phone.
- `--focal` seeds both cameras with a focal length (px at 1280 wide), e.g. the one that intrinsics.py
  measures from objects of known size; with `--fix-focal` the mapper keeps it.
Writes OUT/database.db and OUT/sparse/<k> for every model, largest first.
"""
import argparse
import os
import shutil
import time

import pycolmap


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--overlap', type=int, default=24)
    ap.add_argument('--features', type=int, default=4096)
    ap.add_argument('--focal', type=float, default=0)
    ap.add_argument('--fix-focal', action='store_true')
    ap.add_argument('--sparse', default='sparse', help='output folder name under OUT')
    args = ap.parse_args()

    img = os.path.join(args.out, 'images')
    db = os.path.join(args.out, 'database.db')
    sparse = os.path.join(args.out, args.sparse)
    shutil.rmtree(sparse, ignore_errors=True)
    os.makedirs(sparse, exist_ok=True)
    t0 = time.time()
    names = sorted(n for n in os.listdir(img) if n.endswith('.jpg'))

    if not os.path.exists(db):
        for tag in ('A', 'B'):
            reader = pycolmap.ImageReaderOptions()
            reader.camera_model = 'SIMPLE_RADIAL'
            if args.focal:
                reader.camera_params = f'{args.focal},640,360,0'
            ext = pycolmap.FeatureExtractionOptions()
            ext.use_gpu = False
            ext.max_image_size = 1280
            ext.sift.max_num_features = args.features
            pycolmap.extract_features(db, img, image_names=[n for n in names if n.endswith(f'_{tag}.jpg')],
                                      camera_mode=pycolmap.CameraMode.SINGLE, reader_options=reader,
                                      extraction_options=ext, device=pycolmap.Device.cpu)
        print(f'features: {time.time() - t0:.0f} s', flush=True)
        pair = pycolmap.SequentialPairingOptions()
        pair.overlap = args.overlap
        pair.quadratic_overlap = True
        pair.loop_detection = False
        mopt = pycolmap.FeatureMatchingOptions()
        mopt.use_gpu = False
        pycolmap.match_sequential(db, matching_options=mopt, pairing_options=pair, device=pycolmap.Device.cpu)
        print(f'matching: {time.time() - t0:.0f} s', flush=True)

    if args.focal:  # seed (and optionally hold) both cameras' focal length
        d = pycolmap.Database.open(db)
        for cam in d.read_all_cameras():
            cam.params = [args.focal, 640, 360, 0.0]
            cam.has_prior_focal_length = True
            d.update_camera(cam)
        d.close()

    opts = pycolmap.GlobalPipelineOptions()
    opts.mapper.global_positioning.use_gpu = False
    if args.fix_focal:
        opts.mapper.bundle_adjustment.refine_focal_length = False
    recs = pycolmap.global_mapping(db, img, sparse, opts)
    print(f'mapping: {time.time() - t0:.0f} s', flush=True)
    order = sorted(recs.values(), key=lambda r: -r.num_reg_images())
    for k, r in enumerate(order):
        d = os.path.join(sparse, str(k))
        os.makedirs(d, exist_ok=True)
        r.write(d)
        cams = '; '.join(f'cam {c}: {c_.model.name} {[round(p, 4) for p in c_.params]}' for c, c_ in r.cameras.items())
        print(f'model {k}: {r.num_reg_images()} images, {r.num_points3D()} points | {cams}', flush=True)


if __name__ == '__main__':
    main()
