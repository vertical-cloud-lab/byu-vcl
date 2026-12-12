# Metric depth for a list of frames with Depth Anything V2 (metric indoor). Saves float16 depth at 1/2 res (640x360).
import sys, os, time, numpy as np, torch, cv2
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
model_id, listfile, outdir, nthreads, short = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
torch.set_num_threads(nthreads)
proc = AutoImageProcessor.from_pretrained(model_id, cache_dir='/tmp/hf')
model = AutoModelForDepthEstimation.from_pretrained(model_id, cache_dir='/tmp/hf').eval()
names = [l.strip() for l in open(listfile) if l.strip()]
os.makedirs(outdir, exist_ok=True)
t0 = time.time()
for i, n in enumerate(names):
    out = f'{outdir}/{n[:-4]}.npy'
    if os.path.exists(out): continue
    img = cv2.cvtColor(cv2.imread(f"{os.environ.get('WORK', '/tmp/work')}/images/{n}"), cv2.COLOR_BGR2RGB)
    flip = n.endswith('_L.jpg')  # the left-hand phone filmed upside down
    if flip: img = cv2.rotate(img, cv2.ROTATE_180)
    h, w = img.shape[:2]
    sh = short; sw = int(round(w * sh / h / 14)) * 14
    x = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = torch.from_numpy(x.transpose(2, 0, 1)).unsqueeze(0)
    with torch.inference_mode():
        d = model(pixel_values=x).predicted_depth[0].numpy()
    d = cv2.resize(d, (640, 360), interpolation=cv2.INTER_LINEAR)
    if flip: d = cv2.rotate(d, cv2.ROTATE_180)
    np.save(out, d.astype(np.float16))
    if i % 20 == 0: print(i, len(names), f'{time.time()-t0:.0f}s', flush=True)
print('done', len(names), f'{time.time()-t0:.0f}s', flush=True)
