import pycolmap, time, sys, os, shutil
from pathlib import Path
W = Path(os.environ.get('WORK', '/tmp/work')); img = W/'images'; db = W/'db.db'; out = W/'sparse'
step = sys.argv[1] if len(sys.argv) > 1 else 'all'
t0 = time.time()
if step in ('all', 'extract'):
    if db.exists(): db.unlink()
    ro = pycolmap.ImageReaderOptions(); ro.camera_model = 'SIMPLE_RADIAL'; ro.camera_params = '962,640,360,0'
    eo = pycolmap.FeatureExtractionOptions(); eo.max_image_size = 1280; eo.num_threads = 4; eo.sift.max_num_features = 5000
    pycolmap.extract_features(db, img, camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo, device=pycolmap.Device.cpu)
    print(f'extract done {time.time()-t0:.0f}s', flush=True)
if step in ('all', 'match'):
    mo = pycolmap.FeatureMatchingOptions(); mo.num_threads = 4
    po = pycolmap.SequentialPairingOptions(); po.overlap = 10; po.quadratic_overlap = True
    vt = os.environ.get('VOCAB')
    if vt:
        po.loop_detection = True; po.vocab_tree_path = vt; po.loop_detection_period = 5; po.loop_detection_num_images = 15
    pycolmap.match_sequential(db, matching_options=mo, pairing_options=po, device=pycolmap.Device.cpu)
    print(f'match done {time.time()-t0:.0f}s', flush=True)
if step in ('all', 'map'):
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    go = pycolmap.GlobalPipelineOptions(); go.num_threads = 4
    recs = pycolmap.global_mapping(db, img, out, options=go)
    for k, r in recs.items():
        print(k, r.summary(), flush=True)
    print(f'map done {time.time()-t0:.0f}s', flush=True)
