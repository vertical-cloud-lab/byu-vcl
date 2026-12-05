# Decode a video, score sharpness per frame, keep the sharpest frame in each window, write JPEGs.
import subprocess, sys, json, numpy as np, cv2
video, tag, outdir, win = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
W, H = 1280, 720
cmd = ['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W*H*3*4)
best = None; i = 0; kept = []; scores = []
while True:
    buf = p.stdout.read(W*H*3)
    if len(buf) < W*H*3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    g = cv2.cvtColor(cv2.resize(img, (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    s = float(cv2.Laplacian(g, cv2.CV_32F).var())
    scores.append(s)
    if best is None or s > best[0]: best = (s, i, img.copy())
    if (i + 1) % win == 0:
        s, j, im = best
        t_ms = round(j * 1000 / 30)
        name = f'f{t_ms:06d}_{tag}.jpg'
        cv2.imwrite(f'{outdir}/{name}', im, [cv2.IMWRITE_JPEG_QUALITY, 93])
        kept.append({'name': name, 'frame': j, 't_s': j / 30, 'sharp': s})
        best = None
    i += 1
json.dump({'video': video, 'tag': tag, 'n_frames': i, 'window': win, 'kept': kept, 'scores': scores}, open(f'{outdir}/../pick_{tag}.json', 'w'))
print(tag, 'frames', i, 'kept', len(kept))
