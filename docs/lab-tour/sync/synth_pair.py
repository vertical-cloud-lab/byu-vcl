#!/usr/bin/env python3
"""Make a synthetic two-phone take with a known sync, to test sync_clicks.py.

  python synth_pair.py OUTDIR [--minutes 3] [--b-late 1.734] [--drift-ppm 40] [--b-audio-start 0.043]

Writes OUTDIR/A.mp4 and OUTDIR/B.mp4 (a test pattern with AAC audio, as a phone records) and
OUTDIR/truth.json. The sound: a room rumble and hum both phones hear, each phone's own mic hiss, the
walker's footsteps, the strip doors, a tap on each phone's own screen to start and stop it (heard by
that phone only), and the walker's tongue clicks, three at the start and three at the end. A click is
a ~3 ms burst of decaying tones near 2.8, 3.6 and 10 kHz, after the model in Thaler et al. (2017),
doi:10.1371/journal.pcbi.1005670. Phone B starts recording --b-late s after A, its clock runs
--drift-ppm fast, and its audio track starts --b-audio-start s into its file.
"""
import argparse
import json
import os
import subprocess

import numpy as np
from scipy import signal
from scipy.io import wavfile

FS = 48000


def click(rng, amp):
    f = (2800 * rng.uniform(0.9, 1.1), 3600 * rng.uniform(0.9, 1.1), 10000 * rng.uniform(0.95, 1.05))
    w, ph = (1.0, 0.7, 0.25), rng.uniform(0, 2 * np.pi, 3)
    def wave(t):
        tp = np.clip(t, 0, None)
        env = (t >= 0) * (1 - np.exp(-tp / 1e-4)) * np.exp(-tp / 6e-4)
        return amp * env * sum(a * np.sin(2 * np.pi * fi * t + p) for a, fi, p in zip(w, f, ph))
    return wave, 0.006


def thump(rng, amp, hf):
    """A footstep or tap: a low thud, plus a sharp broadband edge of relative size hf."""
    f0, seed = rng.uniform(70, 110), rng.integers(1 << 30)
    def wave(t):
        tp = np.clip(t, 0, None)
        edge = np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-tp / 0.002)
        return amp * (t >= 0) * (np.exp(-tp / 0.025) * np.sin(2 * np.pi * f0 * tp) + hf * edge)
    return wave, 0.15


def slap(rng, amp):
    """A strip door falling back: a broadband rattle of 40 ms."""
    seed = rng.integers(1 << 30)
    def wave(t):
        tp = np.clip(t, 0, None)
        return amp * (t >= 0) * np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-tp / 0.04)
    return wave, 0.25


def main():
    ap = argparse.ArgumentParser(description='Synthetic two-phone take with a known sync.')
    ap.add_argument('outdir')
    ap.add_argument('--minutes', type=float, default=3.0)
    ap.add_argument('--b-late', type=float, default=1.734, help='B starts recording this long after A, s')
    ap.add_argument('--drift-ppm', type=float, default=40.0, help="how fast B's clock runs, ppm")
    ap.add_argument('--b-audio-start', type=float, default=0.043, help="where B's audio starts in its file, s")
    ap.add_argument('--click-amp', type=float, default=0.02, help='click peak at the phones (full scale 1)')
    ap.add_argument('--no-end-clicks', action='store_true')
    ap.add_argument('--seed', type=int, default=441)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    T = args.minutes * 60 + args.b_late + 4          # true seconds simulated
    eps = args.drift_ppm * 1e-6
    # phone -> (true time its file's 0 is at, clock error, audio start in the file, recording length in its file)
    phones = {'A': (0.0, 0.0, 0.0, args.minutes * 60 + args.b_late + 2.5),
              'B': (args.b_late, eps, args.b_audio_start, args.minutes * 60 + 1.0)}

    # events in true time: (time, wave, duration, {phone: (gain, delay s)})
    ev = []
    both = lambda: {'A': (rng.uniform(0.8, 1.2), rng.uniform(0, 1e-3)), 'B': (rng.uniform(0.8, 1.2), rng.uniform(0, 1e-3))}
    t_walk0, t_walk1 = args.b_late + 6.0, args.b_late + args.minutes * 60 - 7.0
    marks = [args.b_late + 2.0 + np.cumsum([0, rng.uniform(0.8, 1.1), rng.uniform(0.8, 1.1)])]
    if not args.no_end_clicks:
        marks.append(t_walk1 + 2.0 + np.cumsum([0, rng.uniform(0.8, 1.1), rng.uniform(0.8, 1.1)]))
    for grp in marks:
        for t in grp:
            w, d = click(rng, args.click_amp * rng.uniform(0.7, 1.2))
            g = rng.uniform(0.85, 1.15)   # the mouth is about equally far from both phones
            ev.append((t, w, d, {'A': (g, 1.2e-3), 'B': (g * rng.uniform(0.8, 1.2), 1.2e-3 + rng.uniform(-1e-4, 1e-4))}))
    t = t_walk0
    while t < t_walk1:                                 # footsteps at about half walking speed
        w, d = thump(rng, 0.05 * rng.uniform(0.6, 1.4), 0.25)
        ev.append((t, w, d, both()))
        t += rng.uniform(0.9, 1.3) if rng.uniform() > 0.08 else rng.uniform(2, 6)   # with pauses
    for t in rng.uniform(t_walk0, t_walk1, max(2, int(args.minutes))):        # strip doors
        w, d = slap(rng, 0.03)
        ev.append((t, w, d, both()))
    for name, (t0, e, a0, length) in phones.items():   # tapping each phone's own screen, start and stop
        for t in (t0 + 0.25, t0 + length / (1 + e) - 0.4):
            w, d = thump(rng, 0.25, 0.6)
            ev.append((t, w, d, {name: (1.0, 0.0)}))

    # a rumble and hum both phones hear: below 300 Hz, so nearly the same at both
    n_true = int(T * FS) + FS
    sos = signal.butter(2, 300, fs=FS, output='sos')
    rumble = signal.sosfilt(sos, rng.standard_normal(n_true))
    rumble *= 0.006 / rumble.std()
    tg = np.arange(n_true) / FS
    rumble += 0.002 * np.sin(2 * np.pi * 120 * tg)

    truth = {'offset_s': -args.b_late * (1 + eps), 'drift_ppm': args.drift_ppm,
             'convention': 'tB = tA + offset_s + drift_ppm * 1e-6 * tA', 'clicks': {}}
    for name, (t0, e, a0, length) in phones.items():
        n = int(length * FS)
        tt = t0 + (a0 + np.arange(n) / FS) / (1 + e)  # true time of each audio sample
        x = np.interp(tt, tg, rumble) + 0.002 * rng.standard_normal(n)
        for (te, w, d, who) in ev:
            if name not in who:
                continue
            g, dl = who[name]
            i0 = int(((te + dl - t0) * (1 + e) - a0) * FS) - 2
            i1 = i0 + int(d * FS) + 4
            if i1 <= 0 or i0 >= n:
                continue
            i0, i1 = max(i0, 0), min(i1, n)
            x[i0:i1] += g * w(tt[i0:i1] - te - dl)
        wavfile.write(os.path.join(args.outdir, f'{name}.wav'), FS, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        truth['clicks'][name] = [round(((t + 1.2e-3) - t0) * (1 + e), 4) for grp in marks for t in grp]
        cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30']
        cmd += ['-itsoffset', str(a0)] if a0 else []
        cmd += ['-i', os.path.join(args.outdir, f'{name}.wav'), '-map', '0:v', '-map', '1:a', '-t', f'{length:.3f}',
                '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                os.path.join(args.outdir, f'{name}.mp4')]
        subprocess.run(cmd, check=True)
        os.remove(os.path.join(args.outdir, f'{name}.wav'))
    with open(os.path.join(args.outdir, 'truth.json'), 'w') as fh:
        json.dump(truth, fh, indent=1)
    print(json.dumps(truth, indent=1))


if __name__ == '__main__':
    main()
