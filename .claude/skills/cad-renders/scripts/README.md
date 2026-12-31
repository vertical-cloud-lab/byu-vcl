# Scripts

| File | What it is |
| --- | --- |
| `scene.py` | The scene framework: groups with parent transforms, eased steps with holds and camera moves, PIL captions and leader labels, cutaways that open and close, MP4 and GIF writers, a `PREVIEW=1` contact sheet, and a JSON of each step's frame range. |
| `cadmesh.py` | `tess()` (CadQuery shape to PyVista mesh, normals split at hard edges, cut faces separated), `halve()` and `add_cuttable()`. |
| `demo_box.py` | A worked example and smoke test: a box, a hinged lid, a part lowered in, and a cutaway that opens only while the part is inside. |

```bash
PREVIEW=1 xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py   # contact sheet -> /tmp/preview_demo_box.png
xvfb-run -a -s "-screen 0 1920x1080x24" python demo_box.py             # out/demo_box.gif, out/mp4/demo_box.mp4, out/demo_box.json, out/demo_box_still.png
```

**Tested** from an empty folder holding only these three files, in a new Python 3.12 venv with
`pip install cadquery pyvista pillow numpy` (cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, pyvista 0.49.3, VTK 9.6.2,
Pillow 13.0.0, numpy 2.5.5), ffmpeg and gifsicle from apt, under `xvfb-run` with no GPU: the preview took 2.4 s
and the full render (174 frames, MP4 and GIF) 9.5 s. Fonts come from `/usr/share/fonts/truetype/dejavu`
(`fonts-dejavu-core`), then matplotlib's copy, then Pillow's built-in font; set `VIZ3D_FONT_DIR` to override.

**Provenance.** `scene.py` is the scene framework of one lab's machine-step animations (original sha256 starts
`a424794739ff07ff`), with its machine-specific loader, colors and part names removed and a font fallback added.
`cadmesh.py` collects the meshing helpers from that model file and the demo. The rest runs as it did there.

To build your own: write the model as functions that return CadQuery solids with dimensions in one parameter
block, add each part with `sc.add(name, tess(solid), color, group)` (or `add_cuttable()` for parts that will be
cut open), then describe the sequence as `sc.step(...)` calls whose `update(u)` sets `sc.gmat[group]`.
