# Scripts

| File | Where it came from | Ran? |
| --- | --- | --- |
| [`scene.py`](scene.py) | Copied unchanged from [`atomizer-training/viz3d/scene.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/c530765/atomizer-training/viz3d/scene.py) at `c530765` (2026-10-07), the last commit that touched it on #255's branch. sha256 `a424794739ff07ffb993ff644f4353d71866a5bcaac8c613abe4aeb5caa37787`. | Rendered the ten atomizer step animations, the summary clip and the 1080p slide clips on #255. Re-run here on 2026-12-02 with `demo_box.py` (below). |
| [`demo_box.py`](demo_box.py) | **Written for this skill**, not part of the record. A box, a hinged lid, a part lowered in, and a cutaway that opens only while the part is inside. It uses `tess()` and `halve()` from the atomizer's `model.py`, cut down. | Ran once here, 2026-12-02: Python 3.12, cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, VTK 9.6.2, Pillow 13.0.0, apt ffmpeg and gifsicle, under `xvfb-run`, no GPU. 174 frames in 11 s; with `VIZ3D_HD=1 VIZ3D_SIZE=1920x1080 VIZ3D_FPS=30`, 348 frames in 38 s. Output: [`../img/demo_box.gif`](../img/demo_box.gif), [`../img/demo_box_preview.png`](../img/demo_box_preview.png). |

```bash
cd scripts
PREVIEW=1 xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py   # contact sheet -> /tmp/preview_demo_box.png
xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py             # out/demo_box.gif, out/mp4/demo_box.mp4, out/demo_box.json
```

What in `scene.py` is specific to the atomizer:

- `load_machine()` imports the atomizer's `model.py`, which isn't copied here. It's the worked
  example of deferred cutaways: each part added whole and halved, then blended with `set_cut()`.
  `demo_box.py` does the same by hand for one part.
- `FLATTISH`, `temp_color()` and the `MELT` colour name atomizer parts and effects. They're harmless
  elsewhere.
- Fonts are read from `/usr/share/fonts/truetype/dejavu` (`fonts-dejavu-core` on Debian and Ubuntu).
  Change `FONT_DIR` on other systems.

Not copied, because they import the model they were written for. Read them at their commits:

- `collide.py`, the interference replay ([#255 at `5212d8e`](https://github.com/vertical-cloud-lab/byu-vcl/blob/5212d8e/atomizer-training/viz3d/collide.py))
- the lid mount's `template.py` (1:1 drill template), `animate.py` and `assembly_video.py` ([#234 at `f910ed5`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5/ot2-overhead-camera/lid-mount/cad))
- the PiPER mount's `render.py` and `animate.py` ([#245 at `f22311a`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f22311a/piper-camera-mount/cad))
- the charge's `render.py`, build123d sections with matplotlib callouts ([#232 at `2a608d6`](https://github.com/vertical-cloud-lab/byu-vcl/blob/2a608d6/atomizer-charge/cad/render.py))
- the vertical lab's later `scene.py`, with the atomizer loaders taken out and the render-style fixes ([#318 at `0b3a493`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0b3a493/vertical-lab/scene.py))
