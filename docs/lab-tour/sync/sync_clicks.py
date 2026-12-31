#!/usr/bin/env python3
"""Line up the two phones' videos of the CB154 walk from their sound.

  python sync_clicks.py phoneA.mp4 phoneB.mp4 [--out sync] [--pairs 15]

With a phone in each hand the walker can't clap, so each take is marked with tongue clicks: three at
the start and three at the end (PR 441). A tongue click lasts about 3 ms, with most of its energy at
2-4 kHz and more near 10 kHz (Thaler et al. 2017, doi:10.1371/journal.pcbi.1005670). It is quieter
than a clap but sharper, and the mouth is about equally far from both phones.

1. Reads each video's audio at 24 kHz on its file's own timeline: sample 0 is at time 0, as the video's
   timestamps count it, with any encoder delay trimmed and any gap filled. So the result applies to the
   video timestamps directly.
2. Coarse offset: GCC-PHAT of 30 s chunks of A against B, searched +-max-lag.
3. Offset across the take: GCC-PHAT in 20 s windows every 10 s, and a robust straight line through
   them, which gives the offset and the clock drift. This needs no clicks: the walker carries both
   phones, so they hear the same footsteps and room for the whole walk.
4. Clicks: sharp 1.5-6 kHz transients that stand well above the running noise floor on both phones,
   with no thud below 400 Hz (a footstep or a door has one; a tongue click does not). A tap on one
   phone's screen is heard loudly by that phone only, so it is not a common click. The
   first three of the first run of clicks 0.2-2 s apart, and the last three of the last run, are the
   sync marks (footsteps right after the start clicks or right before the end ones can join a run).
   Each mark is lined up on its own and checked against the line.
5. Writes <out>.json, <out>.png and, with --pairs N, <out>_pairs.csv: every Nth frame of A with the
   frame of B taken at the same moment.

Convention: a moment at time tA in A's file is at tB = tA + offset_s + drift_ppm * 1e-6 * tA in B's
file (each file's own timestamps, in seconds). Phones film at a variable frame rate, so pair frames
by timestamp, never by frame number.

Needs ffmpeg and ffprobe on PATH, and numpy, scipy and matplotlib (requirements.txt).
"""
import argparse
import json
import subprocess
import sys

import numpy as np
from scipy import fft as sfft
from scipy import ndimage, signal, stats

SR = 24000                      # Hz. A click has little energy above 12 kHz.
CLICK_BAND = (1500.0, 6000.0)   # Hz. Above footsteps and room rumble, and holds the click's 2-4 kHz peak.
ROOM_BAND = (150.0, 6000.0)     # Hz. What the windows across the take compare.
LOW_BAND = (40.0, 400.0)        # Hz. Where a footstep's thud is, and a tongue click has next to nothing.
LOW_MAX_DB = 6.0                # a click may raise the 40-400 Hz level by at most this much
Z_MIN = 8.0                     # a correlation peak this many robust SDs above the rest counts as found


def probe(path):
    """Where a video's audio and video start on its own timeline, and what they are."""
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path],
                                     check=True, capture_output=True, text=True).stdout)
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    v = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    if a is None:
        sys.exit(f'{path}: no audio track. Was "Record audio" on?')
    start = lambda s: float(s.get('start_time') or 0.0)
    return {'file': path, 'duration_s': float(info['format']['duration']), 'audio_start_s': start(a),
            'audio': f"{a.get('codec_name')} {a.get('sample_rate')} Hz, {a.get('channels')} ch",
            'video_start_s': start(v) if v else None, 'video_rate': v.get('avg_frame_rate') if v else None}


def load_audio(path):
    """Mono audio at SR, sample i at time i / SR on the file's own timeline (-copyts keeps the file's
    timestamps; first_pts=0 pads a late start with silence or trims encoder delay; async fills gaps)."""
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-copyts', '-i', path, '-map', '0:a:0',
                          '-af', f'aresample=async=1:first_pts=0,aresample={SR}', '-ac', '1', '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def phat(a, b, band, sr=SR):
    """GCC-PHAT of b against a, over `band` only. Index k is lag k - (len(a) - 1), and a lag L means
    sample i of a is sample i + L of b."""
    n = sfft.next_fast_len(len(a) + len(b) - 1, real=True)
    r = sfft.rfft(b, n) * np.conj(sfft.rfft(a, n))
    f = sfft.rfftfreq(n, 1 / sr)
    r *= ((f >= band[0]) & (f <= band[1])) / (np.abs(r) + 1e-30)
    cc = sfft.irfft(r, n)
    return np.concatenate([cc[n - len(a) + 1:], cc[:len(b)]])


def best_lag(cc, lo, hi, base):
    """Highest peak of cc between lags lo and hi (samples), refined to a fraction of a sample, and its
    height in robust standard deviations of the range searched."""
    i0, i1 = max(lo + base, 1), min(hi + base, len(cc) - 2)
    seg = cc[i0:i1 + 1]
    k = i0 + int(np.argmax(seg))
    y0, y1, y2 = cc[k - 1:k + 2]
    den = y0 - 2 * y1 + y2
    frac = 0.5 * (y0 - y2) / den if den < 0 else 0.0
    med = np.median(seg)
    sd = 1.4826 * np.median(np.abs(seg - med)) + 1e-30
    return k - base + frac, (y1 - med) / sd


def coarse(a, b, max_lag_s, chunk_s=30.0, n_chunks=12):
    """B's lag behind A (s, on the two audio tracks' own sample clocks): the median over chunks of A."""
    a8, b8, sr8 = signal.resample_poly(a, 1, 3), signal.resample_poly(b, 1, 3), SR / 3
    L = int(min(chunk_s, len(a8) / sr8 / 2) * sr8)
    M = int(max_lag_s * sr8)
    found = []
    for s0 in np.linspace(0, max(len(a8) - L, 0), n_chunks).astype(int):
        b0, b1 = max(0, s0 - M), min(len(b8), s0 + L + M)
        if b1 - b0 < L:
            continue
        cc = phat(a8[s0:s0 + L], b8[b0:b1], (150.0, 3800.0), sr8)
        lag, z = best_lag(cc, 0, b1 - b0 - L, L - 1)
        found.append(((b0 + lag - s0) / sr8, z))
    good = np.array([f[0] for f in found if f[1] >= Z_MIN])
    if not len(good):
        sys.exit('No stretch of A matches B. Are these the two phones from the same take? Try a larger --max-lag.')
    return float(np.median(good)), len(good), len(found)


def sweep(a, b, model, search_s, win_s=20.0, hop_s=10.0):
    """B's lag behind A in windows across the take, each searched +-search_s around model(t).
    Rows: (A's audio time at the window's centre, lag, peak height)."""
    L, S, H = int(win_s * SR), int(search_s * SR), int(hop_s * SR)
    rows = []
    for s0 in range(0, len(a) - L + 1, H):
        t = (s0 + L / 2) / SR
        b0 = s0 + int(round(model(t) * SR)) - S
        if b0 < 0 or b0 + L + 2 * S > len(b):
            continue
        cc = phat(a[s0:s0 + L], b[b0:b0 + L + 2 * S], ROOM_BAND)
        lag, z = best_lag(cc, 0, 2 * S, L - 1)
        rows.append((t, (b0 + lag - s0) / SR, z))
    return np.array(rows).reshape(-1, 3)


def line(rows):
    """Theil-Sen line through the windows whose peak was found: (intercept, slope, mask), or None."""
    ok = rows[:, 2] >= Z_MIN
    if ok.sum() < 4:
        return None
    slope, icpt, _, _ = stats.theilslopes(rows[ok, 1], rows[ok, 0])
    return float(icpt), float(slope), ok


def clicks(x, min_db):
    """Tongue-click candidates: transients in CLICK_BAND standing min_db above a 2 s running noise floor,
    without a thud in LOW_BAND. Times (s) and how far each stands out (dB)."""
    blk = int(0.004 * SR)
    n = len(x) // blk
    band = lambda b: signal.sosfiltfilt(signal.butter(4, b, btype='bandpass', fs=SR, output='sos'), x)[:n * blk]
    rel = lambda lv: 20 * np.log10(lv / (ndimage.median_filter(lv, size=501, mode='nearest') + 1e-12) + 1e-12)
    hi = band(CLICK_BAND)
    db = rel(np.abs(hi).reshape(n, blk).max(axis=1))                     # 4 ms peaks
    low = rel(np.sqrt(ndimage.uniform_filter1d((band(LOW_BAND) ** 2).reshape(n, blk).mean(axis=1), 12)))  # 48 ms RMS
    idx, _ = signal.find_peaks(db, height=min_db, distance=int(0.15 / 0.004))
    idx = np.array([i for i in idx if low[i:i + 13].max() <= LOW_MAX_DB], dtype=int)   # the next ~50 ms
    t = np.array([(i * blk + np.argmax(np.abs(hi[i * blk:(i + 1) * blk]))) / SR for i in idx])
    return t, db[idx] if len(idx) else np.array([])


def common(ta, tb, model, tol=0.02):
    """Clicks both phones heard: index pairs (i, j) where B's click j is within tol of A's click i."""
    out = []
    for i, t in enumerate(ta):
        if len(tb):
            j = int(np.argmin(np.abs(tb - t - model(t))))
            if abs(tb[j] - t - model(t)) <= tol:
                out.append((i, j))
    return out


def runs(times, gap=(0.2, 2.0)):
    """Runs of consecutive events spaced gap[0]-gap[1] s apart, as lists of indices into times."""
    out, cur = [], []
    for k, t in enumerate(times):
        if cur and not gap[0] <= t - times[cur[-1]] <= gap[1]:
            out.append(cur)
            cur = []
        cur.append(k)
    return out + [cur] if cur else out


def at_mark(a, b, t0, t1, model, search_s=0.01, pad=0.25):
    """B's lag behind A from the clicks between t0 and t1 alone, in CLICK_BAND, searched +-search_s."""
    s0, s1, S = int((t0 - pad) * SR), int((t1 + pad) * SR), int(search_s * SR)
    b0 = s0 + int(round(model(0.5 * (t0 + t1)) * SR)) - S
    if s0 < 0 or b0 < 0 or s1 > len(a) or b0 + (s1 - s0) + 2 * S > len(b):
        return None
    lag, z = best_lag(phat(a[s0:s1], b[b0:b0 + (s1 - s0) + 2 * S], CLICK_BAND), 0, 2 * S, s1 - s0 - 1)
    return (b0 + lag - s0) / SR, z


def frame_pts(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time',
                          '-of', 'csv=p=0', path], check=True, capture_output=True, text=True).stdout
    return np.sort([float(v.strip(',')) for v in out.split() if v.strip(',') not in ('', 'N/A')])


def plot(path, xa, xb, model, rows, fitd, marks, final=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ink, ink2, grid, ca, cb = '#191919', '#666666', '#e5e5e5', '#257de0', '#f47230'
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': ink2, 'xtick.color': ink2,
                         'ytick.color': ink2, 'axes.edgecolor': '#cccccc', 'axes.titleweight': 'bold',
                         'axes.titlesize': 11, 'axes.titlelocation': 'left'})
    fig = plt.figure(figsize=(12, 7.2), dpi=110)
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05], hspace=0.42, wspace=0.28)
    sos = signal.butter(4, CLICK_BAND, btype='bandpass', fs=SR, output='sos')
    start = next((m for m in marks if m['where'] == 'start'), None) or (marks[0] if marks else None)
    if start:
        ts = np.array(start['_ta'])
        t0, t1 = ts[0] - 0.35, ts[-1] + 0.35
        s0, s1 = int(t0 * SR), int(t1 * SR)
        sh = int(round(model(0.5 * (t0 + t1)) * SR))
        ya = signal.sosfiltfilt(sos, xa[max(s0 - SR, 0):s1 + SR])[s0 - max(s0 - SR, 0):][:s1 - s0]
        yb = signal.sosfiltfilt(sos, xb[max(s0 + sh - SR, 0):s1 + sh + SR])[s0 + sh - max(s0 + sh - SR, 0):][:s1 - s0]
        tt = np.arange(len(ya)) / SR + s0 / SR
        n = max(np.abs(ya).max(), 1e-12), max(np.abs(yb).max(), 1e-12)
        ax = fig.add_subplot(gs[0, :2])
        for t in ts:
            ax.axvline(t, color=ink2, lw=0.8, ls=(0, (3, 3)))
        ax.plot(tt, ya / n[0] + 1.1, color=ca, lw=0.7, label='Phone A')
        ax.plot(tt[:len(yb)], yb / n[1] - 1.1, color=cb, lw=0.7, label='Phone B, moved by the offset found')
        ax.text(tt[0], 2.25, 'Phone A', color=ink, fontweight='bold', va='bottom')
        ax.text(tt[0], -0.05, 'Phone B, moved by the offset found', color=ink, fontweight='bold', va='bottom')
        ax.set_yticks([])
        ax.set_ylim(-2.3, 2.75)
        ax.set_xlabel("time in phone A's video (s)")
        ax.set_title(f"The start clicks on both phones, {CLICK_BAND[0] / 1e3:g}-{CLICK_BAND[1] / 1e3:g} kHz")
        for h in ax.legend(loc='upper right', frameon=False, fontsize=9).legend_handles:
            h.set_linewidth(2.5)
        # one click, close up: the two phones' waveforms on top of each other
        tc = ts[len(ts) // 2]
        z0 = int((tc - 0.004) * SR) - s0
        z1 = z0 + int(0.010 * SR)
        az = fig.add_subplot(gs[0, 2])
        tz = (np.arange(z0, z1) / SR + s0 / SR - tc) * 1e3
        az.axhline(0, color=grid, lw=0.8)
        az.plot(tz, ya[z0:z1] / n[0], color=ca, lw=1.6, label='A')
        az.plot(tz, yb[z0:z1] / n[1], color=cb, lw=1.2, ls=(0, (4, 2)), label='B')
        az.set_yticks([])
        az.set_xlabel('ms from the middle click')
        az.set_title('The middle click, close up')
        az.legend(loc='upper right', frameon=False, fontsize=9)
    ax = fig.add_subplot(gs[1, :])
    if fitd is not None and len(rows):
        icpt, slope, ok = fitd
        if final is not None:  # draw the line the answer used, which may be the click marks'
            icpt, slope = final[0], final[1]
        t = rows[:, 0]
        y = (rows[:, 1] - icpt) * 1e3
        if (~ok).any():
            ax.plot(t[~ok] / 60, y[~ok], 'o', mfc='white', mec=ink2, ms=6, label='window, no clear match (left out)')
        ax.plot(t[ok] / 60, y[ok], 'o', color=ink2, mec='white', ms=7, label='20 s window of room sound')
        tl = np.array([0, len(xa) / SR])
        ax.plot(tl / 60, slope * tl * 1e3, color=ink, lw=2,
                label=f"{'line through the click marks' if final and 'click' in final[2] else 'straight line'}: "
                      f"drift {slope * 1e6:+.1f} ppm")
        for m in marks:
            ax.plot(m['_t'] / 60, (m['_lag'] - icpt) * 1e3, 'D', color=ink, mec='white', ms=10)
            ax.annotate(f"{m['where']} clicks", (m['_t'] / 60, (m['_lag'] - icpt) * 1e3), xytext=(8, 8),
                        textcoords='offset points', fontweight='bold')
        ax.plot([], [], 'D', color=ink, mec='white', ms=9, label='click marks, lined up on their own')
        ax.legend(loc='best', frameon=False, fontsize=9)
    ax.grid(color=grid, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("time in phone A's video (min)")
    ax.set_ylabel('change in offset since the start (ms)')
    ax.set_title("How far B's clock drifts from A's over the take")
    fig.savefig(path, bbox_inches='tight', facecolor='white')


def main():
    ap = argparse.ArgumentParser(description='Line up two phones\' videos from their sound (see the docstring).')
    ap.add_argument('a', help="phone A's video")
    ap.add_argument('b', help="phone B's video")
    ap.add_argument('--out', default='sync', help='output prefix (default: sync)')
    ap.add_argument('--max-lag', type=float, default=120.0, help='most the two recordings may have started apart, s')
    ap.add_argument('--click-db', type=float, default=10.0, help='how far a click must stand above the room, dB')
    ap.add_argument('--mark-window', type=float, default=120.0, help='look for click marks this far from each end, s')
    ap.add_argument('--pairs', type=int, default=0, help='write every Nth frame of A with its frame of B (0: none)')
    args = ap.parse_args()

    pa, pb = probe(args.a), probe(args.b)
    xa, xb = load_audio(args.a), load_audio(args.b)   # both on their own file's timeline, from 0
    warn = []

    # 1. coarse, then two sweeps of windows across the take (wide, then narrow around the first line)
    c0, n_good, n_chunks = coarse(xa, xb, args.max_lag)
    model = lambda t: c0
    rows = sweep(xa, xb, model, 0.15)
    fitd = line(rows)
    if fitd:
        model = lambda t, f=fitd: f[0] + f[1] * t
        rows2 = sweep(xa, xb, model, 0.02)
        fitd = line(rows2) or fitd
        rows = rows2 if line(rows2) else rows
        model = lambda t, f=fitd: f[0] + f[1] * t
    else:
        warn.append('Too few windows matched to fit a line; using the click marks instead.')

    # 2. the clicks both phones heard, and the first and last run of them
    ta, da = clicks(xa, args.click_db)
    tb, db = clicks(xb, args.click_db)
    both = common(ta, tb, model)
    tc = np.array([ta[i] for i, _ in both])
    spans = runs(tc)
    t_end = min(len(xa) / SR, (len(xb) / SR) - model(len(xa) / SR))
    near0 = [r for r in spans if tc[r[0]] <= args.mark_window]
    near1 = [r for r in spans if tc[r[-1]] >= t_end - args.mark_window]
    first = next((r[:3] for r in near0 if len(r) >= 3), near0[0][:3] if near0 and len(near0[0]) >= 2 else None)
    last = next((r[-3:] for r in reversed(near1) if len(r) >= 3), near1[-1][-3:] if near1 and len(near1[-1]) >= 2 else None)
    if first is not None and last is not None and set(first) & set(last):
        last = None
    marks = []
    for where, r in (('start', first), ('end', last)):
        if r is None:
            warn.append(f'No run of clicks heard by both phones within {args.mark_window:g} s of the {where}.')
            continue
        if len(r) != 3:
            warn.append(f'The {where} mark has {len(r)} clicks, not 3.')
        got = at_mark(xa, xb, tc[r[0]], tc[r[-1]], model)
        if got is None:
            continue
        per = [at_mark(xa, xb, tc[k], tc[k], model, 0.005, 0.03) for k in r]
        per = [p[0] for p in per if p is not None and p[1] >= 6]
        marks.append({'where': where, '_t': 0.5 * (tc[r[0]] + tc[r[-1]]), '_lag': got[0], '_ta': [tc[k] for k in r],
                      't_a_s': [round(tc[k], 4) for k in r],
                      't_b_s': [round(tb[both[k][1]], 4) for k in r],
                      'peak_sd': round(got[1], 1),
                      'click_spread_ms': round((max(per) - min(per)) * 1e3, 3) if len(per) > 1 else None})

    # 3. the answer: the line through the windows if there is one, else through the marks
    if fitd is not None and fitd[2].sum() >= 6:
        icpt, slope, method = fitd[0], fitd[1], 'line through the room-sound windows'
    elif len(marks) == 2:
        (m0, m1) = marks
        slope = (m1['_lag'] - m0['_lag']) / (m1['_t'] - m0['_t'])
        icpt, method = m0['_lag'] - slope * m0['_t'], 'line through the two click marks'
    elif marks:
        icpt, slope, method = marks[0]['_lag'], 0.0, 'one click mark, drift unknown'
    else:
        icpt, slope, method = c0, 0.0, 'coarse room-sound match only'
    for m in marks:
        m['offset_s'] = round(m['_lag'], 6)
        m['vs_line_ms'] = round((m['_lag'] - icpt - slope * m['_t']) * 1e3, 3)
        if abs(m['vs_line_ms']) > 2:
            warn.append(f"The {m['where']} clicks sit {m['vs_line_ms']:+.1f} ms off the line: check {args.out}.png.")
    offset = icpt
    res_ms = (rows[fitd[2], 1] - icpt - slope * rows[fitd[2], 0]) * 1e3 if fitd is not None else np.array([])
    out = {
        'convention': 'tB = tA + offset_s + drift_ppm * 1e-6 * tA, on each file\'s own timeline (s)',
        'offset_s': round(offset, 6), 'drift_ppm': round(slope * 1e6, 2), 'method': method,
        'windows': {'matched': int(fitd[2].sum()) if fitd is not None else 0, 'of': int(len(rows)),
                    'residual_rms_ms': round(float(np.sqrt(np.mean(res_ms ** 2))), 3) if len(res_ms) else None,
                    'residual_max_ms': round(float(np.abs(res_ms).max()), 3) if len(res_ms) else None},
        'coarse': {'offset_s': round(c0, 4), 'chunks_matched': n_good, 'of': n_chunks},
        'marks': [{k: v for k, v in m.items() if not k.startswith('_')} for m in marks],
        'clicks_heard': {'a': len(ta), 'b': len(tb), 'both': len(both)},
        'files': {'a': pa, 'b': pb}, 'warnings': warn,
    }
    if args.pairs > 0:
        fa, fb = frame_pts(args.a), frame_pts(args.b)
        half = 0.5 * float(np.median(np.diff(fb)))
        with open(f'{args.out}_pairs.csv', 'w') as fh:
            fh.write('frame_a,pts_a_s,frame_b,pts_b_s,miss_ms\n')
            kept = 0
            for i in range(0, len(fa), args.pairs):
                want = fa[i] + offset + slope * fa[i]
                j = int(np.clip(np.searchsorted(fb, want), 1, len(fb) - 1))
                j = j if abs(fb[j] - want) < abs(fb[j - 1] - want) else j - 1
                if abs(fb[j] - want) <= half:
                    fh.write(f'{i},{fa[i]:.6f},{j},{fb[j]:.6f},{(fb[j] - want) * 1e3:+.2f}\n')
                    kept += 1
        out['pairs'] = {'file': f'{args.out}_pairs.csv', 'rows': kept, 'every_nth_frame_of_a': args.pairs}
    with open(f'{args.out}.json', 'w') as fh:
        json.dump(out, fh, indent=1)
    plot(f'{args.out}.png', xa, xb, model, rows, fitd, marks, (icpt, slope, method))
    print(json.dumps({k: out[k] for k in ('offset_s', 'drift_ppm', 'method', 'windows', 'marks', 'warnings')}, indent=1))


if __name__ == '__main__':
    main()
