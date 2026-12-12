# Shift the fused cloud so the floor (lowest layer of the triangulated COLMAP points) is y = 0, thin it, and
# write docs/lab-tour/recon/{cloud.ply, sparse.ply, path.json}.
import sys, json, numpy as np
src, dst, maxpts = sys.argv[1], sys.argv[2], int(sys.argv[3])
def read_ply(p):
    with open(p, 'rb') as f:
        hdr = b''
        while not hdr.endswith(b'end_header\n'): hdr += f.read(1)
        n = int([l for l in hdr.split(b'\n') if l.startswith(b'element vertex')][0].split()[-1])
        return np.frombuffer(f.read(), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('r', 'u1'), ('g', 'u1'), ('b', 'u1')], count=n).copy()
def write_ply(p, a):
    with open(p, 'wb') as f:
        f.write(f'ply\nformat binary_little_endian 1.0\nelement vertex {len(a)}\nproperty float x\nproperty float y\nproperty float z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n'.encode())
        f.write(a.tobytes())
P = json.load(open(f'{src}/path.json')); room = P['meta']['room']
S = read_ply(f'{src}/sparse.ply')
inb = (S['x'] > room['x'][0]) & (S['x'] < room['x'][1]) & (S['z'] > room['z'][0]) & (S['z'] < room['z'][1])
# the floor: lowest 5 cm layer holding at least 5% as many points as the busiest layer (misplaced points far below are ignored)
hb, eb = np.histogram(S['y'][inb], np.arange(-3.0, 3.0, 0.05))
dy = -float(eb[np.argmax(hb > 0.05 * hb.max())])
A = np.load(f'{src}/cloud_full.npy')
cl = np.zeros(len(A), dtype=S.dtype)
cl['x'], cl['y'], cl['z'] = A[:, 0], A[:, 1] + dy, A[:, 2]; cl['r'], cl['g'], cl['b'] = A[:, 3], A[:, 4], A[:, 5]
cl = cl[cl['y'] > -0.15]                       # below the floor is depth noise
if len(cl) > maxpts: cl = cl[np.random.default_rng(0).choice(len(cl), maxpts, replace=False)]
S['y'] += dy; S = S[inb & (S['y'] > -0.15) & (S['y'] < 3.2)]
for tag, p in P['paths'].items():
    for c in p['c']: c[1] = round(c[1] + dy, 4)
P['meta']['floor_shift_m'] = dy; P['meta']['n_points'] = int(len(cl)); P['meta']['n_sparse_in_room'] = int(len(S))
P['meta'].pop('height_hist', None)
ph = np.array([c[1] for c in P['paths']['R']['c']]); P['meta']['phone_height_median_m'] = float(np.median(ph))
write_ply(f'{dst}/cloud.ply', cl); write_ply(f'{dst}/sparse.ply', S)
json.dump(P, open(f'{dst}/path.json', 'w'), separators=(',', ':'))
print('floor shift', round(dy, 3), 'points', len(cl), 'sparse', len(S), 'phone height median', round(float(np.median(ph)), 2))
