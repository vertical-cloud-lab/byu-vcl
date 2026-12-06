"""Structure from motion of the walk's frames with pycolmap, each phone's lens held fixed: the models sfm_align.py
puts into plan coordinates.

    python populate/sfm_models.py FRAMES OUT phone B                   # one phone's whole walk, sequential matching
    python populate/sfm_models.py FRAMES OUT joint B:150-232,470-505   # chosen frames, every pair matched
    python populate/sfm_models.py FRAMES OUT joint A:125-232,475-505+B:160-232,478-502   # both phones, a lens each

FRAMES holds take 2's frames (t0489_B.jpg: moment 489, phone B; take2/frames.py writes them). OUT gets db.db and
sparse/<k>/, one COLMAP model per piece the mapper could tie together. The lens of each phone is fixed to the values
register.py uses (SIMPLE_RADIAL f, cx, cy, k1), so a model's only freedom is its similarity to the plan.

The poses in sfm_poses.json came from: `phone B` (sparse/0, sparse/10 and, for t0060-t0082, sparse/2),
`joint B:150-232,470-505` (JB: the island's two passes in one model, sparse/0), `joint A:125-232,475-505+B:160-232,
478-502` (J: phone A's frames tied to phone B's, sparse/0) and `joint B:165-178,187-191,400-476` (PJ: the PiPER corner,
whose own model, phone B's sparse/3, touches nothing already posed, joined to island frames that see it across the
room, sparse/0). J and PJ go onto the plan with sfm_align.py's ANCHOR mode. The mapper is not deterministic across
machines, so the model numbering can differ on a rerun.
"""
import glob
import os
import sys
import time

import pycolmap

LENS = {'A': '1037.95,640,360,0.021', 'B': '1055.92,640,360,0.015'}


def frames_of(imgdir, spec):
    """'B:150-232,470-505' -> {'B': the existing frames t0150_B ... t0232_B, t0470_B ... t0505_B}; 'A:...+B:...' -> both."""
    out = {}
    for part in spec.split('+'):
        phone, ranges = part.split(':')
        for r in ranges.split(','):
            a, b = (int(v) for v in r.split('-'))
            out.setdefault(phone, []).extend(f't{i:04d}_{phone}.jpg' for i in range(a, b + 1)
                                             if os.path.exists(os.path.join(imgdir, f't{i:04d}_{phone}.jpg')))
    return out


def main(imgdir, root, mode, arg):
    os.makedirs(root, exist_ok=True)
    db = os.path.join(root, 'db.db')
    if mode == 'phone':
        by_phone = {arg: sorted(os.path.basename(p) for p in glob.glob(os.path.join(imgdir, f't*_{arg}.jpg')))}
    else:
        by_phone = frames_of(imgdir, arg)
    print(sum(len(v) for v in by_phone.values()), 'images', flush=True)
    t = time.time()
    if not os.path.exists(db):
        for phone, names in by_phone.items():    # one camera per phone, its lens fixed
            ro = pycolmap.ImageReaderOptions()
            ro.camera_model, ro.camera_params = 'SIMPLE_RADIAL', LENS[phone]
            eo = pycolmap.FeatureExtractionOptions()
            eo.sift.max_num_features, eo.num_threads = 4096, 4
            pycolmap.extract_features(db, imgdir, image_names=names, camera_mode=pycolmap.CameraMode.SINGLE,
                                      reader_options=ro, extraction_options=eo, device=pycolmap.Device.cpu)
        mo = pycolmap.FeatureMatchingOptions()
        mo.num_threads = 4
        if mode == 'phone':
            po = pycolmap.SequentialPairingOptions()
            po.overlap, po.quadratic_overlap, po.num_threads = 8, True, 4
            pycolmap.match_sequential(db, matching_options=mo, pairing_options=po, device=pycolmap.Device.cpu)
        else:
            pycolmap.match_exhaustive(db, matching_options=mo, device=pycolmap.Device.cpu)
        print('features and matches', round(time.time() - t), 's', flush=True)
    op = pycolmap.IncrementalPipelineOptions()
    op.ba_refine_focal_length = op.ba_refine_extra_params = op.ba_refine_principal_point = False
    op.num_threads, op.min_model_size = 4, 6
    recs = pycolmap.incremental_mapping(db, imgdir, os.path.join(root, 'sparse'), options=op)
    print('mapping', round(time.time() - t), 's', flush=True)
    for k, r in recs.items():
        reg = sorted(im.name for im in r.images.values() if im.has_pose)
        print(k, len(reg), 'frames', len(r.points3D), 'points', reg[:2], '...', reg[-2:], flush=True)


if __name__ == '__main__':
    if len(sys.argv) != 5 or sys.argv[3] not in ('phone', 'joint'):
        sys.exit(__doc__)
    main(*sys.argv[1:])
