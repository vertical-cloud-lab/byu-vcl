"""Shared style and MP4 writer for the ME 372 simulation clips.

Every clip is 1920x1080, H.264, 24 fps. The deck overlays the slide title on the
top band of the frame, so keep everything below TOP (figure fraction).
Minimum font size is 36 pt (= 50 px at dpi 100), so text stays >= 48 px at 1080p.
"""
import subprocess

import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

W, H, DPI, FPS = 1920, 1080, 100, 24
TOP = 0.84  # keep axes and text below this figure fraction (title band above)
FS = 36  # minimum font size in points (50 px)
FS_BIG = 44

INK = "#222222"
MUTED = "#6b6b6b"
BLUE, ORANGE, GREEN, RED, PURPLE, TEAL = (
    "#1f6fb4", "#e8780c", "#2a9a3c", "#cc2f2f", "#7a4fb0", "#159a9c")

plt.rcParams.update({
    "font.size": FS, "axes.titlesize": FS, "axes.labelsize": FS,
    "xtick.labelsize": FS, "ytick.labelsize": FS, "legend.fontsize": FS,
    "font.family": "DejaVu Sans", "axes.edgecolor": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 2.5, "lines.linewidth": 5, "xtick.major.width": 2.5,
    "ytick.major.width": 2.5, "xtick.major.size": 10, "ytick.major.size": 10,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


def new_fig():
    return plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)


class Clip:
    """with Clip('clips/x.mp4') as c: ... c.frame(fig) per frame."""

    def __init__(self, path, fps=FPS):
        self.path, self.fps = path, fps

    def __enter__(self):
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        self.p = subprocess.Popen(
            [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
             "-s", f"{W}x{H}", "-r", str(self.fps), "-i", "-", "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "veryfast",
             "-movflags", "+faststart", self.path], stdin=subprocess.PIPE)
        return self

    def frame(self, fig, repeat=1):
        fig.canvas.draw()
        buf = bytes(fig.canvas.buffer_rgba())
        assert len(buf) == W * H * 4, "figure must be exactly 1920x1080"
        for _ in range(repeat):
            self.p.stdin.write(buf)

    def __exit__(self, *exc):
        self.p.stdin.close()
        self.p.wait()
        if self.p.returncode:
            raise RuntimeError(f"ffmpeg failed for {self.path}")
