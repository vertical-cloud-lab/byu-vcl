# CB154 in 3-D from two phone videos: take 2

![The PiPER cell and the 3D printers, walked through and then orbited](tour.gif)

[`tour.mp4`](tour.mp4) (55 s, 1280 × 720) follows the real walk through five stretches of the lab as one smooth,
coloured surface, with every pixel filled. The GIF above is its PiPER-corner section. Every colour is the phones'
own, and nothing is modelled by hand.

| In the video | Stretch of the walk | Speed |
| --- | --- | --- |
| 0:00–0:20 | Along the benches and shelves, 0:23–1:24 | 3× |
| 0:20–0:29 | Inside the atomizer enclosure: the argon cylinders, a blue-framed rig and a table of boxes, 1:34–1:57 | 2.5× |
| 0:29–0:32 | Out of the enclosure: the white benches, 2:00–2:07 | 2× |
| 0:32–0:50 | The PiPER cell (the arm on the X-leg table), the 3D printers and the black bench, 2:16–2:36, then an orbit around them | 2× |
| 0:50–0:55 | Back to the door, 2:46–3:01 | 3× |

This is the second version of this take. It was rebuilt after Ronnie asked for it to be "much less grainy, with no
empty space", and to include the corner after the enclosure. The first version drew loose 1 cm points. Those break
into speckle up close and leave black wherever nothing was seen. It is in the history at
[`d61b013`](https://github.com/vertical-cloud-lab/byu-vcl/blob/d61b013/docs/lab-tour/take2/tour.mp4).

The input is the second pair of videos Ronnie Guymon filmed on 2026-11-30 with the lab's two Galaxy A12s in Open
Camera: right hand [`ThrgsDuzFO0`](https://youtu.be/ThrgsDuzFO0) and left hand
[`TAVhYo-cam0`](https://youtu.be/TAVhYo-cam0), 3 min 1 s each at 1080p30. Both are upright. The first pair, where the
left phone filmed upside down, is processed separately.

![Real frames beside the mesh rendered from the same solved pose](compare.jpg)

*Left of each pair: the right-hand phone's frame. Right of each pair: the mesh rendered from that phone's solved
position and direction, at 0:30, 1:40, 2:19 (a printer) and 2:26 (the PiPER arm). The mesh is built from about 100–340
depth maps per stretch, never from this frame alone.*

[`cloud.ply`](cloud.ply), from the first version, is the largest piece (0:00–1:24 of the walk) to explore yourself:
0.64 M coloured points in metres, on a 3 cm grid, z up, floor at z = 0. It opens in MeshLab, CloudCompare or Blender.

## What came out

| Step | Result |
| --- | --- |
| Line up the videos ([`sync.json`](sync.json), [`sync.png`](sync.png)) | Left starts 210 ms after right. The three start clicks and the end clicks give the same offset to 0.12 ms (drift −0.9 ppm). |
| Pick frames ([`frames.csv`](frames.csv)) | 544 moments, one per 10 video frames (it was 15), each the moment where *both* phones are sharpest: 1,088 images at 1280 × 720. |
| Camera path (COLMAP, CPU, 11 min) | The denser frames joined more of the walk. One model of 689 images covers 0:00–1:24, 2:16–2:36 and 2:44–3:01, so the PiPER corner is no longer a fragment. The other pieces are 1:28–1:57 (147 images), 2:00–2:08 (44), 2:11–2:15 (22), 2:40–2:44 (24) and 1:25–1:27 (12). |
| Depth | Every image, at 640 × 360 (it was every other moment at 320 × 180). |
| Mesh, per stretch ([`mesh.py`](mesh.py)) | 0:23–1:24: 335 depth maps fused into 2.1 M triangles. Enclosure: 92 maps, 1.1 M. White benches: 29 maps, 0.3 M. PiPER corner: 97 maps, 0.8 M. Door: 39 maps, 0.6 M. All on a 2 cm grid. |
| Tour ([`render_mesh.py`](render_mesh.py), [`plan.json`](plan.json)) | 1,317 frames in 82 s on 4 cores. Before the fill, 6.7% of pixels had no surface ([`tour.json`](tour.json)): 1.5% along the benches, 9% in the corner, 14% in the enclosure and 22% on the white benches. All of them are filled. |

**Why it is fused a stretch at a time.** The big model joins three parts of the walk, but its scale isn't constant
along it. Against the depth network, one COLMAP unit is 0.65 m at the start, 0.71 m in the corner and 0.14 m at the
door, so fused together the stretches would collide. Each stretch gets its own metres and its own floor, and the tour
cross-fades from one to the next. The first 20 s of the walk (the door, the desk and the whiteboard) don't solve
reliably: the two phones come out 1.6–2.5 m apart, where they were held about 0.5 m apart, so the tour starts at 0:23.

The notes below describe the first version, where these stretches were separate pieces.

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

Everything ran on the GitHub runner's 4 CPU cores, with no GPU, in about 35 minutes: 11 for the camera path, 19 for
depth (partly alongside), under 1 for the meshes and under 2 for the video.

1. **Sync:** [`../sync/sync_clicks.py`](../sync/sync_clicks.py), unchanged.
2. **Frames:** [`frames.py`](frames.py) `--every 10`. It keeps the moment where the blurrier of the two phones is
   sharpest (Laplacian variance against its neighbourhood). Images are named `t0001_A` / `t0001_B`, so that sorting
   them interleaves the phones in time.
3. **Camera path:** [`sfm.py`](sfm.py) `--overlap 24`. COLMAP 4.2 through pycolmap: SIFT (4096 features), sequential
   matching over ±12 moments (4 s) of both phones plus quadratic overlap, one shared SIMPLE_RADIAL camera
   (f = 1054 px at 1280 wide), and the global mapper.
4. **Depth:** [`depth.py`](depth.py) `infer --step 1`: Depth Anything V2 metric indoor (small), every image, kept at
   640 × 360.
5. **Mesh:** [`mesh.py`](mesh.py), once per stretch of the walk.
   - Each depth map is fitted to the COLMAP points its frame sees with a scale and a tilt in each direction, robustly.
     One scale per frame, as in the first version, leaves neighbouring maps tilted against each other, and those
     disagreements were much of the grain.
   - Up is the direction most nearly perpendicular to every phone's left-right axis, since the phones were held level.
   - The polished floor mirrors the room, and the network puts the reflections under the floor. So each frame's
     floor is found from its own points, checked against the frames around it, and anything under it is put back
     onto it. The floor then comes out solid instead of as a hole.
   - The maps are undistorted, then averaged into a truncated signed-distance grid (2 cm cells, a 12 cm band, near
     views weighted more, up to 5 m away). Marching cubes extracts the surface, and fragments under 3,000 triangles
     are dropped.
6. **Video:** [`render_mesh.py`](render_mesh.py) follows [`plan.json`](plan.json).
   - A walk shot puts the camera 0.45 m behind and 0.2 m above the phones' smoothed midpoint, looking where they
     looked. Moments whose two phones solve more than 1.2 m apart, or 0.6 m off their neighbours, are skipped.
   - The orbit is an arc of ±40° around the spot the phones looked at most, on their side of it, with the ceiling
     cut at 2.3 m.
   - Drawing is a numba rasterizer on all 4 cores. Mesa's software GPU, through Open3D, took about 1 s a frame.
     Pixels with no surface are filled from their surroundings (push-pull).

```bash
pip install -r take2/requirements.txt        # and ffmpeg; on a headless box also: apt install libegl1 libgl1
python sync/sync_clicks.py right.mp4 left.mp4 --out sync
python take2/frames.py right.mp4 left.mp4 sync.json OUT --every 10
python take2/sfm.py OUT --overlap 24          # sparse models in OUT/sparse/0, 1, ... (largest first)
python take2/depth.py infer OUT --step 1      # can run while sfm.py works
python take2/mesh.py OUT --piece 0 --name start --t0 0 --t1 86
python take2/mesh.py OUT --piece 1 --name enclosure
python take2/mesh.py OUT --piece 2 --name bench
python take2/mesh.py OUT --piece 0 --name corner --t0 134 --t1 158
python take2/mesh.py OUT --piece 0 --name end --t0 160 --t1 183
python take2/render_mesh.py OUT --plan take2/plan.json
python take2/render_mesh.py OUT --compare start:30,enclosure:100,corner:139,corner:147
```

The piece numbers come from this run's `sfm.py`; check its printout before reusing them. The first version's steps
(`depth.py fuse`, then `render_points.py`) still work and still make `cloud.ply`.

## Caveats

- **This is still a CPU stand-in for a Gaussian splat.** On a GPU, the same frames and camera path would go straight
  into a splat (for example nerfstudio's `splatfacto`), with sharp textures instead of colours averaged over 2 cm.
- **Up close it is soft, not exact.** Colour is averaged over every frame that saw a spot, and each depth map comes
  from a network, fitted to COLMAP but not exact. Thin things (chair legs, shelf uprights, the arm's links) come out
  thick or smeared. Where a stretch was seen only briefly, as at the bench by the stool around 0:59, the surface breaks
  into fragments.
- **The fills are smudges.** A filled pixel is blended from the surface around it, so a large fill (most often the
  floor right under the camera) reads as a smooth blur. 6.7% of the video's pixels are filled.
- **There is still no single plan of the room.** The stretches have different scales and floors and aren't joined.
- The extracted frames, COLMAP databases, depth maps and meshes stay off the repo (about 1 GB). Re-run the steps above
  to get them.
