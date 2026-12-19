# Fuse per-frame metric depth (Depth Anything V2) into one coloured cloud in the COLMAP frame, scale each
# frame's depth to the COLMAP points it sees, then level the cloud, put the floor at y=0, square it to the
# walls and write a PLY plus the two phones' smoothed paths for the renderer.
import sys, os, json, time, numpy as np, cv2, pycolmap
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.ndimage import gaussian_filter1d
sp, ddir, out = sys.argv[1], sys.argv[2], sys.argv[3]
WORK = os.environ.get('WORK', '/tmp/work')
VOX = float(os.environ.get('VOX', 0.02)); MAXD = float(os.environ.get('MAXD', 4.5)); STRIDE = int(os.environ.get('STRIDE', 2))
os.makedirs(out, exist_ok=True)
t0 = time.time()
rec = pycolmap.Reconstruction(sp)
print(rec.summary())
cam = next(iter(rec.cameras.values()))
print('camera', cam.model_name if hasattr(cam,'model_name') else cam.model, cam.params)
DW, DH = 640, 360
gx, gy = np.meshgrid(np.arange(0, DW, STRIDE), np.arange(0, DH, STRIDE)); gx = gx.ravel(); gy = gy.ravel()
pix = np.stack([(gx + 0.5) * 2.0, (gy + 0.5) * 2.0], 1).astype(np.float64)
rays = {cid: np.asarray(c.cam_from_img(pix)) for cid, c in rec.cameras.items()}
name2id = {im.name: iid for iid, im in rec.images.items()}
# Drop misplaced stretches: phones stay at chest height, so a camera far above or below the rest, or far
# outside the bulk of the path, was put in the wrong place by the global mapper.
_regs = [(im.name, np.asarray(im.cam_from_world().rotation.matrix()), np.asarray(im.cam_from_world().translation)) for im in rec.images.values() if im.has_pose]
_X = np.array([r[1][0] for r in _regs]); _w, _V = np.linalg.eigh(_X.T @ _X); up0 = _V[:, 0]
_Y = np.array([r[1][1] for r in _regs]); _sg = np.array([1.0 if r[0].endswith('_R.jpg') else -1.0 for r in _regs])
if np.mean(_sg * (-(_Y @ up0))) < 0: up0 = -up0
_C = np.array([-(r[1].T @ r[2]) for r in _regs]); _h = _C @ up0; _med = np.median(_C, 0)
_hmad = np.median(np.abs(_h - np.median(_h))) + 1e-6
_e1 = np.cross(up0, [1, 0, 0]); _e1 /= np.linalg.norm(_e1); _e2 = np.cross(up0, _e1)
_H = np.stack([_C @ _e1, _C @ _e2], 1); _Hm = np.median(_H, 0); _hd = np.linalg.norm(_H - _Hm, axis=1)
_ok = (np.abs(_h - np.median(_h)) < max(6 * _hmad, 0.4)) & (_hd < np.percentile(_hd, 50) * 3.5)
GOOD = {r[0] for r, k in zip(_regs, _ok) if k}
for _tag in ('R', 'L'):
    _ix = sorted([i for i, r in enumerate(_regs) if r[0].endswith(f'_{_tag}.jpg') and r[0] in GOOD], key=lambda i: _regs[i][0])
    for j, i in enumerate(_ix):
        nb = [_C[_ix[k]] for k in range(max(0, j - 4), min(len(_ix), j + 5)) if k != j]
        if len(nb) >= 3 and np.linalg.norm(_C[i] - np.median(nb, 0)) > 1.2: GOOD.discard(_regs[i][0])
print('trusted cameras', len(GOOD), 'of', len(_regs), ' height MAD', _hmad)
P_all, C_all, F_all, frames = [], [], [], []
for fn in sorted(os.listdir(ddir)):
    name = fn[:-4] + '.jpg'
    iid = name2id.get(name)
    if iid is None: continue
    im = rec.images[iid]
    if not im.has_pose or name not in GOOD: continue
    D = np.load(f'{ddir}/{fn}').astype(np.float32)
    cfw = im.cam_from_world(); R = np.asarray(cfw.rotation.matrix()); t = np.asarray(cfw.translation)
    obs = [(p.xy, p.point3D_id) for p in im.points2D if p.has_point3D()]
    if len(obs) < 25: continue
    uv = np.array([o[0] for o in obs], np.float32); X = np.array([rec.points3D[o[1]].xyz for o in obs])
    z = (X @ R.T + t)[:, 2]
    d = cv2.remap(D, (uv[:, 0] / 2 - 0.5).reshape(-1, 1), (uv[:, 1] / 2 - 0.5).reshape(-1, 1), cv2.INTER_LINEAR).ravel()
    ok = (z > 0) & (d > 0.2) & (d < 8)
    if ok.sum() < 20: continue
    r = z[ok] / d[ok]; s = float(np.median(r)); spread = float(np.median(np.abs(np.log(r / s))))
    L = np.log(np.maximum(D, 1e-3))
    g = np.hypot(cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8)
    g = cv2.dilate(g, np.ones((3, 3), np.uint8))
    dd = D[gy, gx]; keep = (dd > 0.3) & (dd < MAXD) & (g[gy, gx] < 0.025)
    xy = rays[im.camera_id][keep]; zz = s * dd[keep]
    Pc = np.stack([xy[:, 0] * zz, xy[:, 1] * zz, zz], 1)
    Pw = (Pc - t) @ R
    img = cv2.resize(cv2.imread(f"{WORK}/images/{name}"), (DW, DH), interpolation=cv2.INTER_AREA)
    col = img[gy[keep], gx[keep]][:, ::-1]
    fi = len(frames)
    frames.append({'name': name, 's': s, 'spread': spread, 'n_sparse': int(ok.sum()), 'n_dense': int(keep.sum())})
    P_all.append(Pw.astype(np.float32)); C_all.append(col); F_all.append(np.full(len(Pw), fi, np.int32))
print('frames fused', len(frames), f'{time.time()-t0:.0f}s')
sp_ = np.array([f['spread'] for f in frames]); ss = np.array([f['s'] for f in frames])
good = sp_ < 0.25
print('scale spread median', np.median(sp_), 'bad frames', int((~good).sum()))
s_glob = float(np.median(ss[good]))
P = np.concatenate([P_all[i] for i in range(len(frames)) if good[i]]) / s_glob
C = np.concatenate([C_all[i] for i in range(len(frames)) if good[i]])
F = np.concatenate([F_all[i] for i in range(len(frames)) if good[i]])
print('raw points', len(P))
# ---- level: phones are held with little roll, so each camera's x axis is ~horizontal (R: upright, L: upside down)
regs = [r for r in _regs if r[0] in GOOD]
Xax = np.array([Rm[0] for _, Rm, _ in regs]); Yax = np.array([Rm[1] for _, Rm, _ in regs])
w, V = np.linalg.eigh(Xax.T @ Xax); up = V[:, 0]
sgn = np.array([1.0 if n.endswith('_R.jpg') else -1.0 for n, _, _ in regs])
if np.mean(sgn * (-(Yax @ up))) < 0: up = -up
Ccent = np.array([-(Rm.T @ tt) for _, Rm, tt in regs]) / s_glob
h = P @ up; hc = Ccent @ up
# floor: RANSAC for the best-supported near-horizontal plane well below the phones
rng = np.random.default_rng(0)
low = P[h < np.median(hc) - 0.6]; low = low[rng.choice(len(low), min(len(low), 300000), replace=False)]
best = None
for it in range(1500):
    a_, b_, c_ = low[rng.choice(len(low), 3, replace=False)]
    n = np.cross(b_ - a_, c_ - a_); nn = np.linalg.norm(n)
    if nn < 1e-9: continue
    n /= nn
    if abs(n @ up) < np.cos(np.radians(20)): continue
    cnt = int((np.abs(low @ n - a_ @ n) < 0.03).sum())
    if best is None or cnt > best[0]: best = (cnt, n if n @ up > 0 else -n, float(a_ @ (n if n @ up > 0 else -n)))
cnt, n, off = best
for _ in range(2):
    m = np.abs(low @ n - off) < 0.03; Q = low[m]; cen = Q.mean(0); _, _, vt = np.linalg.svd(Q - cen, full_matrices=False)
    n = vt[2] if vt[2] @ up > 0 else -vt[2]; off = float(cen @ n)
print('floor plane inliers', int(m.sum()), 'of', len(low), 'tilt vs camera up (deg)', float(np.degrees(np.arccos(np.clip(n @ up, -1, 1)))))
up = n; h = P @ up; fb = off
# that plane is often the bench tops (~0.9 m); the floor is the strongest layer well below it, if there is one
rel = h - off; hb, eb = np.histogram(rel[rel < -0.4], np.arange(-2.5, -0.4, 0.02))
if hb.max() > 0.05 * (np.abs(rel) < 0.01).sum():
    pk = eb[np.argmax(hb)] + 0.01; sel = np.abs(rel - pk) < 0.05; fb = off + float(np.median(rel[sel]))
    print('floor is', round(off - fb, 3), 'below the RANSAC plane (that one is the bench tops)')
print('floor at', fb, 'phone height median', float(np.median(Ccent @ up) - fb))
# ---- yaw: smallest-area box around the walls
e1 = np.cross(up, [1, 0, 0]); e1 = e1 if np.linalg.norm(e1) > 0.1 else np.cross(up, [0, 0, 1]); e1 /= np.linalg.norm(e1); e2 = np.cross(up, e1)
hh = h - fb; wall = (hh > 0.2) & (hh < 2.2)
Hq = np.stack([P[wall] @ e1, P[wall] @ e2], 1)[::5]
best = None
for a in np.radians(np.arange(0, 90, 0.5)):
    c, s_ = np.cos(a), np.sin(a); x = Hq[:, 0] * c + Hq[:, 1] * s_; z = -Hq[:, 0] * s_ + Hq[:, 1] * c
    area = (np.percentile(x, 98) - np.percentile(x, 2)) * (np.percentile(z, 98) - np.percentile(z, 2))
    if best is None or area < best[0]: best = (area, a)
a = best[1]; ex = np.cos(a) * e1 + np.sin(a) * e2; ez = np.cross(ex, up)
M = np.stack([ex, up, ez])          # world_new = M @ p ; Y up (three.js)
Pn = P @ M.T; Pn[:, 1] -= fb
ctr = np.array([np.percentile(Pn[wall][:, 0], 50), 0, np.percentile(Pn[wall][:, 2], 50)])
Pn[:, 0] -= ctr[0]; Pn[:, 2] -= ctr[2]
print('room box (2-98%)', [(round(float(np.percentile(Pn[wall][:, i], 2)), 2), round(float(np.percentile(Pn[wall][:, i], 98)), 2)) for i in (0, 2)], f'{time.time()-t0:.0f}s')
# ---- voxel fusion: mean position and colour, kept if seen from >= 2 frames
k = np.floor(Pn / VOX).astype(np.int64); k -= k.min(0); dims = k.max(0) + 1
lin = (k[:, 0] * dims[1] + k[:, 1]) * dims[2] + k[:, 2]
u, inv = np.unique(lin, return_inverse=True)
nfr = np.bincount(np.unique(inv.astype(np.int64) * 4096 + F) // 4096, minlength=len(u))
cnt = np.bincount(inv, minlength=len(u)).astype(np.float64)
mean = lambda v: np.bincount(inv, weights=v, minlength=len(u)) / cnt
V = np.stack([mean(Pn[:, i]) for i in range(3)], 1).astype(np.float32)
Cv = np.stack([mean(C[:, i].astype(np.float64)) for i in range(3)], 1).clip(0, 255).astype(np.uint8)
keepv = nfr >= int(os.environ.get('MINFR', 3))
# and drop specks: points in 8 cm cells holding few others
kc = np.floor(V / 0.08).astype(np.int64); kc -= kc.min(0); dc = kc.max(0) + 1
lc = (kc[:, 0] * dc[1] + kc[:, 1]) * dc[2] + kc[:, 2]
_, ic, cc = np.unique(lc[keepv], return_inverse=True, return_counts=True)
kk = np.zeros(len(V), bool); kk[np.flatnonzero(keepv)] = cc[ic] >= 6; keepv = kk
V, Cv = V[keepv], Cv[keepv]
print('voxels', len(u), 'kept', len(V), f'{time.time()-t0:.0f}s')
def write_ply(path, V, Cv):
    with open(path, 'wb') as f:
        f.write(f'ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n'.encode())
        a = np.zeros(len(V), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('r', 'u1'), ('g', 'u1'), ('b', 'u1')])
        a['x'], a['y'], a['z'] = V[:, 0], V[:, 1], V[:, 2]; a['r'], a['g'], a['b'] = Cv[:, 0], Cv[:, 1], Cv[:, 2]
        f.write(a.tobytes())
write_ply(f'{out}/cloud_full.ply', V, Cv)
np.save(f'{out}/cloud_full.npy', np.concatenate([V, Cv.astype(np.float32)], 1))
# sparse COLMAP points in the same frame
S = np.array([p.xyz for p in rec.points3D.values()]) / s_glob @ M.T; S[:, 1] -= fb; S[:, 0] -= ctr[0]; S[:, 2] -= ctr[2]
Sc = np.array([p.color for p in rec.points3D.values()]).astype(np.uint8)
write_ply(f'{out}/sparse.ply', S.astype(np.float32), Sc)
# ---- phone paths in the new frame: centre, view direction and image-up, smoothed, every 0.25 s
paths = {}
for tag in ('R', 'L'):
    rows = sorted((int(n[1:7]) / 1000.0, Rm, tt) for n, Rm, tt in regs if n.endswith(f'_{tag}.jpg'))
    if len(rows) < 5: continue
    T = np.array([r[0] for r in rows]); Cs = np.array([-(r[1].T @ r[2]) for r in rows]) / s_glob @ M.T
    Cs[:, 1] -= fb; Cs[:, 0] -= ctr[0]; Cs[:, 2] -= ctr[2]
    Rcw = Rot.from_matrix(np.array([M @ r[1].T for r in rows]))   # camera (COLMAP axes) -> new world
    tg = np.arange(0, 263.0, 0.25); tg = tg[(tg >= T[0]) & (tg <= T[-1])]
    Cg = np.stack([np.interp(tg, T, Cs[:, i]) for i in range(3)], 1)
    Cg = gaussian_filter1d(Cg, 3, axis=0, mode='nearest')
    Rg = Slerp(T, Rcw)(tg)
    fw = gaussian_filter1d(Rg.apply([0, 0, 1]), 4, axis=0, mode='nearest'); fw /= np.linalg.norm(fw, axis=1, keepdims=True)
    iu = gaussian_filter1d(Rg.apply([0, -1, 0]), 4, axis=0, mode='nearest'); iu /= np.linalg.norm(iu, axis=1, keepdims=True)
    # registered-frame gaps (s) so the renderer can say when a stretch is interpolated
    paths[tag] = {'t': np.round(tg, 3).tolist(), 'c': np.round(Cg, 4).tolist(), 'f': np.round(fw, 4).tolist(), 'u': np.round(iu, 4).tolist(),
                  'near': (np.min(np.abs(tg[:, None] - T[None, :]), 1) <= 1.6).astype(int).tolist()}
wq = Pn[(Pn[:, 1] > 0.2) & (Pn[:, 1] < 2.2)]
room = {'x': [float(np.percentile(wq[:, 0], 1)), float(np.percentile(wq[:, 0], 99))], 'z': [float(np.percentile(wq[:, 2], 1)), float(np.percentile(wq[:, 2], 99))]}
hy = np.histogram(Pn[:, 1], np.arange(0, 4.5, 0.05))
pip = {}
for tag in ('R', 'L'):
    pip[tag] = [[int(n[1:7]) / 1000.0, n] for n in sorted(os.listdir(f'{WORK}/images')) if n.endswith(f'_{tag}.jpg')]
meta = {'room': room, 'clip_y': float(os.environ.get('CLIP_Y', 2.3)), 'plan_clip_y': float(os.environ.get('PLAN_CLIP_Y', 2.0)),
        'height_hist': {'edges_m': np.round(hy[1], 2).tolist(), 'counts': hy[0].tolist()},
        'n_trusted': len(GOOD), 'n_total_frames': len(os.listdir(f'{WORK}/images')), 'n_images': len(rec.images), 'n_registered': sum(1 for im in rec.images.values() if im.has_pose), 'n_points3D': rec.num_points3D(),
        'frames_fused': int(good.sum()), 'sfm_units_per_m': s_glob, 'scale_spread_median': float(np.median(sp_)), 'voxel_m': VOX,
        'n_points': int(len(V)), 'camera': {'model': str(cam.model), 'params': [float(x) for x in cam.params], 'size': [cam.width, cam.height]},
        'phone_height_median_m': float(np.median(Ccent @ up) - fb)}
json.dump({'meta': meta, 'paths': paths, 'pip': pip, 'frames': frames}, open(f'{out}/path.json', 'w'))
print(json.dumps(meta, indent=1)); print(f'total {time.time()-t0:.0f}s')
