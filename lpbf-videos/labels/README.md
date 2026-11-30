# Labels for video 1 (issue #444)

A labelled cut of video 1 (machining and assembly of the desktop LPBF), next to the text-free one. The text-free video
stays as it is, for narration. The labels are a **separate layer** composited over the finished frames, never part of
the 3-D scene. So the same layer goes over any render that keeps video 1's cameras frame for frame: the stage-1 render
here, or the Unreal one.

| File | What it is |
| --- | --- |
| `v1_labels.json` | The label list: each label's text, when it shows, what it points at, and the style. Edit this. |
| `track_v1.py` | Records the camera and the world bounds of every part and mesh, shot by shot, plus the captions and kit zone labels DAL's renderer would have drawn (into `.cache/labels/`, git-ignored). |
| `overlay.py` | `resolve` places every label, frame by frame, into `v1_overlay.json`. `draw` composites that over a base video with ffmpeg; `alpha` writes the layer alone, with alpha; `sheet` makes a contact sheet. |
| `v1_overlay.json` | The resolved layer: for every label and every frame it is on screen, where its box sits, where its leader ends, and its opacity. These are pixels of a 1920 × 1080 frame, which `draw` scales to the base. |

## Making the labelled cut

```bash
cd lpbf-videos
# the text-free base, as in ../README.md
xvfb-run -a -s "-screen 0 1920x1080x24" python video1_build.py all          # out/clean/video1_build.mp4
# only when v1_labels.json changes: track every chapter, then place the labels
xvfb-run -a -s "-screen 0 1920x1080x24" python labels/track_v1.py all
python labels/overlay.py resolve --base out/clean/video1_build.mp4
# the labelled cut
python labels/overlay.py draw --base out/clean/video1_build.mp4 --out out/clean/video1_build_labeled.mp4
```

`draw` needs only `v1_overlay.json` and a base video with the same cameras, so it works over a render from another
tool without running anything else. The base can be any size: positions and type scale with its height.

**Over the Unreal render (or any other re-render):**

```bash
python labels/overlay.py draw --base <unreal video 1>.mp4 --out <unreal video 1>_labeled.mp4
```

The base has to be the joined video 1, at 30 frames/s and 3,640 frames long, with the same 0.4 s cross-fades between
chapters (`video1_build.join`). A render that keeps every camera move frame for frame lines up with the layer exactly.
`python labels/overlay.py alpha --out labels.mov` writes the layer alone (ProRes 4444 with alpha) for an editor.

## How a label is placed

- **Names** come from digital-alloy-lab PR 266 (`desktop-lpbf/` at `7a92220`): the kit categories in
  `cad/render_build.py` (`CATS`), the three modules in `cad/lpbf_low.py`, the part names in the model, the step captions
  of the version-4 build renderer, and the subsystems in `bom.csv`. They are shortened to plain noun phrases.
- **When:** a label's frames come from the step captions that DAL's renderer would have drawn (`video1_build` switches
  them off; `track_v1.py` keeps the text). For example, `"sub": "Recoater: 15 mm guide rail"` is the run of shots whose
  caption contains that text. `"at": "end"` starts a label as its step ends, once a part that flies in has landed.
  Each label stays on screen 1.4 to 2 s at least, and fades in and out over 8 frames.
- **Where:** the anchor's 3-D box (the parts it names, as they move) is projected with the recorded camera. The
  projection is VTK's own, checked against `vtkRenderer.WorldToDisplay` to 10⁻¹² px. The label goes beside that box,
  never over it, on whichever of eight sides is emptiest in the text-free frame for the label's whole time on screen.
  Background and floor count as empty. The leader may not run across other parts, and the label keeps clear of the
  other labels on screen. It keeps to one side for its whole time on screen, so it moves only as the part moves.
- **Motion:** a label fades out while its part sweeps across the frame faster than about 26 px a frame (the kit's
  whip pans between zones, a part flying in), and comes back once the part settles. At a camera cut (the part jumps
  more than 80 px in a frame or two) the label jumps with it rather than sliding across. A label whose part would
  be on screen only briefly before or after a cut leaves or arrives on the cut. Nothing shows during the 0.4 s
  cross-fades between chapters.
- **Leaders** point at small parts. The thin line with a dot at its end runs to a chosen point of the part
  (`"target"`), for example the visible ends of the cartridge heaters rather than the middle of their box, which is
  inside the heater block. Whole modules and kit zones have no leader: the label sits right next to them.
