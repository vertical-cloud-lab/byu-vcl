"""Joint SfM: the shorts' frames (one camera per short) + the posed walk frames (their two phones' known lenses).
usage: run_sfm.py WORK   (WORK/images holds <VID>_t<ms>.jpg and walk_<stem>_<A|B>.jpg)"""
import os, sys, time, shutil
import pycolmap
work = sys.argv[1]; img = os.path.join(work, "images"); db = os.path.join(work, "database.db")
names = sorted(n for n in os.listdir(img) if n.endswith(".jpg"))
groups = {}
for n in names:
    g = ("walk_" + n.split("_")[-1][0]) if n.startswith("walk_") else n.split("_t")[0]
    groups.setdefault(g, []).append(n)
t0 = time.time()
if not os.path.exists(db):
    for g, ns in groups.items():
        reader = pycolmap.ImageReaderOptions(); reader.camera_model = "SIMPLE_RADIAL"
        if g == "walk_A": reader.camera_params = "1037.95,640,360,0.021"
        elif g == "walk_B": reader.camera_params = "1055.92,640,360,0.015"
        else: reader.camera_params = "1000,360,640,0"   # portrait 720 x 1280; refined by the mapper
        ext = pycolmap.FeatureExtractionOptions(); ext.use_gpu = False; ext.max_image_size = 1280
        ext.sift.max_num_features = 4096; ext.num_threads = 4
        pycolmap.extract_features(db, img, image_names=ns, camera_mode=pycolmap.CameraMode.SINGLE,
                                  reader_options=reader, extraction_options=ext, device=pycolmap.Device.cpu)
        print("features %s: %d images, %.0f s" % (g, len(ns), time.time() - t0), flush=True)
    d = pycolmap.Database.open(db)
    for cam in d.read_all_cameras():
        if abs(cam.params[0] - 1000) > 1:          # the walk phones' calibrated lenses; the shorts' camera is a guess
            cam.has_prior_focal_length = True; d.update_camera(cam)
    d.close()
    mopt = pycolmap.FeatureMatchingOptions(); mopt.use_gpu = False; mopt.num_threads = 4
    seq = pycolmap.SequentialPairingOptions(); seq.overlap = 10; seq.quadratic_overlap = True; seq.loop_detection = False
    pycolmap.match_sequential(db, matching_options=mopt, pairing_options=seq, device=pycolmap.Device.cpu)
    print("sequential matching: %.0f s" % (time.time() - t0), flush=True)
    # VOCAB: COLMAP 3.11.1 release asset vocab_tree_faiss_flickr100K_words32K.bin
    vt = pycolmap.VocabTreePairingOptions(); vt.vocab_tree_path = os.environ.get("VOCAB", "/tmp/elec/vocab32k.bin"); vt.num_images = 15
    pycolmap.match_vocabtree(db, matching_options=mopt, pairing_options=vt, device=pycolmap.Device.cpu)
    print("vocab-tree matching: %.0f s" % (time.time() - t0), flush=True)
sparse = os.path.join(work, "sparse"); shutil.rmtree(sparse, ignore_errors=True); os.makedirs(sparse)
opts = pycolmap.GlobalPipelineOptions(); opts.mapper.global_positioning.use_gpu = False
recs = pycolmap.global_mapping(db, img, sparse, opts)
print("mapping: %.0f s" % (time.time() - t0), flush=True)
for k, r in enumerate(sorted(recs.values(), key=lambda r: -r.num_reg_images())):
    o = os.path.join(sparse, str(k)); os.makedirs(o, exist_ok=True); r.write(o)
    cnt = {}
    for im in r.images.values():
        if not im.has_pose: continue
        g = ("walk_" + im.name.split("_")[-1][0]) if im.name.startswith("walk_") else im.name.split("_t")[0]
        cnt[g] = cnt.get(g, 0) + 1
    print("model %d: %d images, %d points | %s" % (k, r.num_reg_images(), r.num_points3D(), cnt), flush=True)
