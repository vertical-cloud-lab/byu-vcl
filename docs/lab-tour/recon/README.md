# CB154 rebuilt from the two-phone walk (30 November 2026)

A point cloud of the lab built from the two videos Ronnie filmed on 30 November 2026, one phone in each hand, for
[#434](https://github.com/vertical-cloud-lab/byu-vcl/issues/434) / PR 441. Both phones are Galaxy A12s on Open Camera,
1080p30. The videos are unlisted on YouTube: right hand `xxZIJr04z9g`, left hand `BFFoNeRNHXg`, 4 min 23 s each.

| File | What |
| --- | --- |
| [`../recon_tour.mp4`](../recon_tour.mp4) | 48.7 s fly-through at 1080p30. It orbits the room, then follows the walk at 8× with both phones' own frames in the corner |
| [`../recon_tour.gif`](../recon_tour.gif) | Its first 20 s (the orbit and the start of the walk), 560 px at 6 fps |
| [`../recon_overview.png`](../recon_overview.png), [`../recon_plan.png`](../recon_plan.png) | A three-quarter still and a top-down plan with a 1 m grid. The ceiling is cut away |
| [`cloud.ply`](cloud.ply) | The fused cloud: 0.45 M coloured points in metres, Y up, floor at y = 0, on a 2 cm grid. Opens in MeshLab, CloudCompare or Blender |
| [`sparse.ply`](sparse.ply) | COLMAP's own triangulated points in the same frame (24 k inside the room) |
| [`path.json`](path.json) | Both phones' smoothed paths every 0.25 s, the per-frame depth scales and the run's numbers |
| [`sync_real.json`](sync_real.json), [`sync_real.png`](sync_real.png) | `sync_clicks.py` on the real pair |
| `pick_frames.py`, `sfm.py`, `depth.py`, `fuse.py`, `finalize.py` | The pipeline, in order (below) |

To look around it yourself, run `npx http-server docs/lab-tour` (or any static server) and open
`scene/recon.html?mode=overview`, `?mode=plan`, or `?mode=walk&t=<seconds>`. The walk needs the thumbnails in
`recon/pip/`, which are not committed. `finalize.py`'s steps below make them.

## What came out

- **Sync.** `sync_clicks.py` lined the phones up from the room sound, its first real run. The left video starts
  26 ms after the right one, and the clocks drift 2.2 ppm. All three start clicks were found on both phones, and
  each agrees with the room-sound line to within 0.5 ms. The videos were uploaded already trimmed to the same length,
  so frame *n* of one phone and frame *n* + 1 of the other are within 8 ms.
- **Camera path.** Of 1,050 frames (the sharpest of every 15, so 2 per second per phone), 937 matched something.
  The global mapper put 605 into one model. I dropped 139 of those because they sat metres above or below the
  rest, or jumped more than 1.2 m from their neighbours in time. That leaves **466 trusted frames**, 44% of the
  walk's frames.
  - The main gaps are around 1:25–2:00, 2:10–2:40 and 3:20–3:50, mostly inside the enclosure, where the
    galvanized walls are bare and shiny.
  - An 86-frame second model (2:55–3:50) wasn't merged in.
- **Dense cloud.** COLMAP's dense stereo needs a GPU, and this runner has none. So each placed frame got a metric
  depth map from Depth Anything V2 (indoor, small). The map was scaled to the COLMAP points that frame sees: the
  median scale scatter is 6% per frame. All the maps were fused on a 2 cm grid, keeping points seen from at least
  3 frames, which gives 0.45 M points from 429 frames.
- **Scale is approximate.** It comes from the depth model, not from a measurement.
  - The phones' median height comes out at 1.84 m. Chest height would be about 1.4 m, so the cloud is probably
    15–25% too big.
  - The room comes out 10.5 × 6.5 m against the plan's 9.56 × 7.86 m (`scene/lab.js`). The short side is short
    because the enclosure's inside is mostly missing.
  - Aligning the cloud to the true-scale model would fix the scale. That's the next step.
- **Levelling.** The floor is from COLMAP's own points (the lowest well-populated layer), and the tilt from the
  bench tops (a RANSAC plane, 1.1° from the phones' own horizon).

## The pipeline

All on a 4-core CPU runner, 2026-11-30, in about 25 minutes end to end. `WORK` (default `/tmp/work`) holds
the frames and intermediate files.

```bash
# 1. Fetch. YouTube refuses player extraction from CI runners, so route yt-dlp through a lab Pi's
#    network over an SSH SOCKS tunnel (nothing is installed on the Pi), rate-capped.
ssh -D 127.0.0.1:1080 -N -f "$CUBXL_PI_USERNAME@$CUBXL_PI_HOSTNAME"
for id in xxZIJr04z9g BFFoNeRNHXg; do
  yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node --limit-rate 3M -f 137 -o "$id.v.mp4" "https://youtu.be/$id"
  yt-dlp --proxy socks5://127.0.0.1:1080 --js-runtimes node --limit-rate 3M -f 140 -o "$id.a.m4a" "https://youtu.be/$id"
done
ffmpeg -i xxZIJr04z9g.v.mp4 -i xxZIJr04z9g.a.m4a -c copy -map 0:v -map 1:a R.mp4   # right hand
ffmpeg -i BFFoNeRNHXg.v.mp4 -i BFFoNeRNHXg.a.m4a -c copy -map 0:v -map 1:a L.mp4   # left hand
# 2. Sync (checks the pair; the reconstruction itself treats frames as stills)
python ../sync/sync_clicks.py R.mp4 L.mp4 --out sync --pairs 15
# 3. Frames: sharpest of every 15, 1280 x 720, named f<ms>_<R|L>.jpg so the two phones interleave in time
python pick_frames.py R.mp4 R $WORK/images 15; python pick_frames.py L.mp4 L $WORK/images 15
# 4. Structure from motion (pycolmap 4.2.1): SIFT, one shared SIMPLE_RADIAL camera (prior f = 962 px), sequential
#    matching (overlap 10, quadratic) with vocab-tree loop detection, then the global mapper
VOCAB=vocab_tree_faiss_flickr100K_words32K.bin python sfm.py all
# 5. Metric depth per frame (the left phone filmed upside down; depth.py turns those frames upright first)
python depth.py depth-anything/Depth-Anything-V2-Metric-Indoor-Small-hf frames.txt $WORK/depth 4 392
# 6. Fuse, level and export, then 7. render
python fuse.py $WORK/sparse/0 $WORK/depth $WORK/fused
python finalize.py $WORK/fused . 900000
cd .. && node render.mjs recon
```

`render.mjs recon` also expects 448 × 252 thumbnails of every frame in `recon/pip/` for the picture-in-picture.

## Next

- **A Gaussian splat.** The COLMAP model plus the 1,050 frames is the input that Postshot, Nerfstudio or
  Brush expect, but it needs a GPU. A splat would look far better than this cloud.
- **More of the walk.** The incremental mapper, or SuperPoint + LightGlue features, would probably bridge the
  enclosure gaps and merge the second model. Both are slow on this CPU.
- **True scale.** Fit the cloud to `scene/lab.js` (walls, benches, enclosure). That fixes the scale, and the
  cloud can then settle the [open questions](../README.md#open-questions-a-quick-look-in-the-room-would-settle-them).
