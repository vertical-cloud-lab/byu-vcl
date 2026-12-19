"""Solve the camera path and a sparse point cloud from frames.py's images, on CPU.

    python take2/sfm.py OUT [--overlap 20] [--mapper global|incremental]

SIFT features, then sequential matching: images are named t0001_A / t0001_B, so
sorting by name interleaves the two phones in time and every image is matched
with both phones' frames from the few seconds around it (plus COLMAP's
quadratic-overlap pairs further out, which catch some returns to the same spot).
Both phones are the same model with focus locked, so they share one
SIMPLE_RADIAL camera. The mapper is COLMAP's global one (GLOMAP) by default,
which is several times faster than the incremental mapper on CPU.
Writes OUT/database.db, OUT/sparse/0 and OUT/sparse.ply.
"""
import argparse
import os
import time

import pycolmap


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('out')
    ap.add_argument('--overlap', type=int, default=20)
    ap.add_argument('--features', type=int, default=4096)
    ap.add_argument('--mapper', choices=['global', 'incremental'], default='global')
    ap.add_argument('--wide', type=int, default=0, help='extra sequential pass with this overlap (0: none)')
    ap.add_argument('--loop', type=float, default=0, help='match the last N s of the walk with the first N s')
    args = ap.parse_args()

    img = os.path.join(args.out, 'images')
    db = os.path.join(args.out, 'database.db')
    sparse = os.path.join(args.out, 'sparse')
    os.makedirs(sparse, exist_ok=True)
    t0 = time.time()

    if not os.path.exists(db):
        reader = pycolmap.ImageReaderOptions()
        reader.camera_model = 'SIMPLE_RADIAL'
        ext = pycolmap.FeatureExtractionOptions()
        ext.use_gpu = False
        ext.max_image_size = 1280
        ext.sift.max_num_features = args.features
        pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE,
                                  reader_options=reader, extraction_options=ext,
                                  device=pycolmap.Device.cpu)
        print(f'features: {time.time() - t0:.0f} s', flush=True)

        pair = pycolmap.SequentialPairingOptions()
        pair.overlap = args.overlap
        pair.quadratic_overlap = True
        pair.loop_detection = False
        mopt = pycolmap.FeatureMatchingOptions()
        mopt.use_gpu = False
        pycolmap.match_sequential(db, matching_options=mopt, pairing_options=pair,
                                  device=pycolmap.Device.cpu)
        print(f'matching: {time.time() - t0:.0f} s', flush=True)

    mopt = pycolmap.FeatureMatchingOptions()
    mopt.use_gpu = False
    if args.wide:
        # A second, wider sequential pass. Pairs already in the database are skipped,
        # so this only adds frames 10-`wide`/2 moments apart, which bridges blurry stretches.
        pair = pycolmap.SequentialPairingOptions()
        pair.overlap = args.wide
        pair.quadratic_overlap = False
        pycolmap.match_sequential(db, matching_options=mopt, pairing_options=pair, device=pycolmap.Device.cpu)
        print(f'wide matching: {time.time() - t0:.0f} s', flush=True)
    if args.loop:
        # The walk ends where it started: match the last `loop` seconds against the first.
        names = sorted(n for n in os.listdir(img) if n.endswith('.jpg'))
        per_s = 2 * 30 / 15  # images per second of video at the default --every 15
        k = int(args.loop * per_s)
        with open(os.path.join(args.out, 'loop_pairs.txt'), 'w') as fh:
            for a in names[-k:]:
                for b in names[:k]:
                    fh.write(f'{a} {b}\n')
        po = pycolmap.ImportedPairingOptions()
        po.match_list_path = os.path.join(args.out, 'loop_pairs.txt')
        pycolmap.match_image_pairs(db, matching_options=mopt, pairing_options=po, device=pycolmap.Device.cpu)
        print(f'loop matching: {time.time() - t0:.0f} s', flush=True)

    if args.mapper == 'global':
        opts = pycolmap.GlobalPipelineOptions()
        opts.mapper.global_positioning.use_gpu = False
        recs = pycolmap.global_mapping(db, img, sparse, opts)
    else:
        recs = pycolmap.incremental_mapping(db, img, sparse)
    print(f'mapping: {time.time() - t0:.0f} s', flush=True)

    best = max(recs.values(), key=lambda r: r.num_reg_images())
    for k, r in recs.items():
        print(f'model {k}: {r.num_reg_images()} images, {r.num_points3D()} points')
    out0 = os.path.join(sparse, '0')
    os.makedirs(out0, exist_ok=True)
    best.write(out0)
    best.export_PLY(os.path.join(args.out, 'sparse.ply'))
    print(best.summary())


if __name__ == '__main__':
    main()
