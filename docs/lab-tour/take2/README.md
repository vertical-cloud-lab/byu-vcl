# CB154 in 3-D from two phone videos: take 2

![Fly-through, excerpt](tour.gif)

[`tour.mp4`](tour.mp4) (34 s, 1280 × 720) follows the real walk at 3× speed through the parts of the take that
reconstructed. These are 0:18–1:24, 2:16–2:36 and 2:44–3:00. It is a point cloud: every point's colour is the
phones' own, and nothing is modelled by hand.

The input is the second pair of videos Ronnie Guymon filmed on 2026-11-30 with the lab's two Galaxy A12s in Open
Camera: right hand [`ThrgsDuzFO0`](https://youtu.be/ThrgsDuzFO0) and left hand
[`TAVhYo-cam0`](https://youtu.be/TAVhYo-cam0), 3 min 1 s each at 1080p30. Both are upright. The first pair, where the
left phone filmed upside down, is processed separately.

![Real frames beside the cloud rendered from the same solved pose](compare.jpg)

*Left of each pair: the right-hand phone's frame. Right of each pair: the point cloud rendered from that phone's solved
position and direction. The cloud is built from both phones' depth maps, never from this frame alone.*

[`cloud.ply`](cloud.ply) is the largest piece (0:00–1:24 of the walk) to explore yourself: 0.64 M coloured points in
metres, on a 3 cm grid, z up, floor at z = 0. It opens in MeshLab, CloudCompare or Blender.

## What came out

| Step | Result |
| --- | --- |
| Line up the videos ([`sync.json`](sync.json), [`sync.png`](sync.png)) | Left starts 210 ms after right. The three start clicks and the end clicks give the same offset to 0.12 ms (drift −0.9 ppm). |
| Pick frames ([`frames.csv`](frames.csv)) | 362 moments, one per 15 video frames, each the moment where *both* phones are sharpest: 724 images at 1280 × 720. |
| Camera path (COLMAP, CPU) | Four usable pieces: 0:00–1:24 (303 images), 1:28–2:15 (92), 2:16–2:36 (76) and 2:44–3:00 (53). |
| Scale | Metres come from the depth network, and the phones check them. They solve to 0.51 m apart in the largest piece, and 0.49 and 0.43 m in the other two. That is about what was held. |
| Dense cloud | 4.0 M points in the largest piece at 1 cm, and 1.1 M and 0.6 M in the two short ones. |

**Why it split.** The walk takes 3 minutes. In a few stretches the frames are motion-blurred, or show only blank wall
or floor, and no frame there matches the frames around it. The pieces break at those stretches: around 1:25 (blank
wall), 1:58–2:10 (blurred, dark, close to the floor), 2:36 and 2:44. Each piece has its own origin and scale, so the
tour cuts from one to the next. The 1:28–2:15 piece came out with an unreliable scale and is left out. In the first
piece, 0:00–0:16 is solved but fuses badly, so the tour starts that piece at 0:18.

**Joining the pieces didn't help yet.** A second matching pass added pairs up to 12 s apart and matched the walk's
last 15 s against its first 15 s, since both show the door (`sfm.py --wide 48 --loop 15`, 18 min). The global mapper
then closed the loop: one model of 408 images, covering 0:00–1:27 and 2:38–3:00, with the phones 0.48 m apart. But
closing the loop bent the model. Frames near both ends no longer line up with their own depth, so the tour above uses
the separate pieces instead.

**What would make the next take join up:**
- Walk at half the speed, and turn more slowly still.
- Don't point both phones at a blank wall or at the floor. Keep something textured in view all the time.
- In the dark parts of the enclosure, slow down further. The A12 drops its shutter speed there, and the frames blur.

## How it was made

Everything ran on the GitHub runner's 4 CPU cores, with no GPU, in about 25 minutes.

1. **Sync:** [`../sync/sync_clicks.py`](../sync/sync_clicks.py), unchanged. This was its second real take.
2. **Frames:** [`frames.py`](frames.py). It keeps one moment per 15 frames, choosing the moment where the blurrier
   of the two phones is sharpest (Laplacian variance against its neighbourhood). Images are named
   `t0001_A` / `t0001_B`, so that sorting them interleaves the phones in time.
3. **Camera path:** [`sfm.py`](sfm.py). This is COLMAP 4.2 through pycolmap:
   - SIFT, 4096 features per image.
   - Sequential matching over ±10 moments of both phones, plus quadratic overlap.
   - One shared SIMPLE_RADIAL camera, since both phones are the same model with focus locked. It solved to
     f = 1051 px at 1280 wide, a 63° horizontal view.
   - The global mapper (GLOMAP): 1.5 min, where the incremental mapper was slower and gave smaller pieces.
4. **Depth:** [`depth.py`](depth.py) `infer`, Depth Anything V2 metric indoor (small), on every second moment, both
   phones (362 frames, about 1.3 s each).
5. **Fusion:** [`depth.py`](depth.py) `fuse`.
   - Each depth map gets one scale, fitted to the COLMAP points that frame sees. Frames whose shape disagrees with
     COLMAP are dropped (median |log ratio| > 0.15).
   - Pixels on depth edges, and those beyond 3.5 m, are dropped. The rest are merged on a 1 cm grid.
6. **Rendering:** [`render_points.py`](render_points.py), a numba z-buffer splatter with eye-dome lighting.
   - Up is the phones' average image-up, refined to the floor's normal. The floor is the densest level below the
     phones, not the lowest points, because the polished floor mirrors the room. The depth network puts those
     reflections below the floor.
   - The tour camera is the two phones' smoothed midpoint, pulled back 0.6 m and raised 0.25 m, looking where they
     looked.

```bash
pip install -r take2/requirements.txt        # and ffmpeg
python sync/sync_clicks.py right.mp4 left.mp4 --out sync
python take2/frames.py right.mp4 left.mp4 sync.json OUT --every 15
python take2/sfm.py OUT                       # sparse models in OUT/sparse/0, 1, ... (largest first)
python take2/depth.py infer OUT --step 2
python take2/depth.py fuse OUT                # uses OUT/sparse/0
python take2/render_points.py OUT --only tour,compare,overview,ply --t0 18
# optional, 18 min: more pairs (up to 12 s apart, and the end of the walk against its start), then map again
python take2/sfm.py OUT2 --wide 48 --loop 15     # OUT2: a copy of OUT's database.db, images and frames.csv
# another piece: make a folder whose sparse/0 is OUT/sparse/<k>, with OUT's images, depth and frames.csv
```

## Caveats

- **This is a CPU stand-in for a Gaussian splat.** On a GPU, the same frames and camera path would go straight into a
  splat (for example nerfstudio's `splatfacto`). That would look far better, with no holes and no blocky edges.
- **Each frame's depth comes from a network.** Its scale is fixed by COLMAP's points, but its shape can still be
  wrong. Thin things like chair legs and shelf uprights come out smeared.
- **The pieces aren't joined.** No single plan of the room comes out of this take, which is why there's no
  top-down view here.
- The extracted frames, COLMAP databases and full clouds stay off the repo (about 400 MB). Re-run the steps above to
  get them.
