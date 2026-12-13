"""Sample a video at N fps as small grayscale frames; save as .npy with timestamps."""
import subprocess, sys
import numpy as np
src, out, fps = sys.argv[1], sys.argv[2], float(sys.argv[3])
W, H = 160, 90
cmd = ["nice", "-n", "10", "ffmpeg", "-v", "error", "-threads", "2", "-i", src, "-an",
       "-vf", f"fps={fps},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"]
p = subprocess.run(cmd, capture_output=True, check=True)
a = np.frombuffer(p.stdout, dtype=np.uint8).reshape(-1, H, W)
t = (np.arange(len(a)) + 0.5) / fps
np.savez_compressed(out, frames=a, t=t)
print(src, a.shape)
