# Sources for the lab page's images and clips

Every file in `docs/static/images/` and `docs/static/videos/`, with where it came from.
[`make_media.py`](make_media.py) rebuilds all of them from these pinned sources:
`python3 docs/static/make_media.py` (needs ffmpeg or `pip install imageio-ffmpeg`, and Pillow).

Rules the files keep: no photos of students, and the page makes no request to YouTube until
someone presses play (thumbnails are stored here).

## Logo

| File | Source |
| --- | --- |
| `images/vcl-lockup.png` | `profile/vcl-lockup-one-line-outcrop-white-bg.png` in [vertical-cloud-lab/.github@1826b95](https://github.com/vertical-cloud-lab/.github/tree/1826b95415d8db04891df899a9292ba22bf456da/profile), resized to 1200 px and reduced to 64 colors |

## What we do and research thrusts

The org profile's GIFs (27 to 73 MB each), converted to 640 px H.264 loops of 0.04 to 0.8 MB, each
with a poster frame (`images/<name>.jpg`, the time given below).

| File | Source at [.github@1826b95](https://github.com/vertical-cloud-lab/.github/tree/1826b95415d8db04891df899a9292ba22bf456da) | Notes |
| --- | --- | --- |
| `videos/vertical-lab.mp4`, `images/vertical-lab.jpg` | `profile/vertical-lab.gif` | poster at 9 s |
| `videos/cloud-lab.mp4`, `images/cloud-lab.jpg` | `profile/cloud-lab.gif` | the [OT-2 color-matching demo](https://huggingface.co/spaces/AccelerationConsortium/OT-2-LCM); poster at 0 s |
| `videos/frugal-twin.mp4`, `images/frugal-twin.jpg` | `frugal-twin-480p-3.gif` | AMPERE-2 ([doi:10.1039/D5DD00180C](https://doi.org/10.1039/D5DD00180C)). **Cropped** to the deck (`crop=542:374:310:105`): the full frame has a student's headshot, contributor names and a caption. Poster at 22 s |
| `videos/am-alloy.mp4`, `images/am-alloy.jpg` | `am-alloy-2.gif` | opens with NASA's RS-25 example, then atomization, desktop LPBF and a printed part; poster at 0 s |
| `videos/honegumi.mp4`, `images/honegumi.jpg` | `profile/honegumi.gif` | screen recording of [Honegumi](https://honegumi.readthedocs.io/); poster at 12 s |
| `images/echem-cell.jpg` | `profile/3d-printed-cell.png` | resized to 960 px |

## Project cards

Each project's own teaser, resized to 640 px (one also cropped, as noted).

| File | Source |
| --- | --- |
| `images/proj-dal.jpg` | `docs/static/images/teaser.jpg` in [digital-alloy-lab@32d39ed](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/32d39ed0e0b2ef3ac2d0daba801babd60303c008/docs/static/images/teaser.jpg) (the branch of digital-alloy-lab PR 316) |
| `images/proj-powder-doser.jpg` | `docs/static/images/teaser_al4047_dose.jpg` in [powder-doser@8fc099f](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099fbc022d20e6287d086accbc2bfd41757ea/docs/static/images/teaser_al4047_dose.jpg) |
| `images/proj-tensegrity.jpg` | `docs/static/images/teaser.jpg` in [tensegrity-optimization@ece1bd8](https://github.com/vertical-cloud-lab/tensegrity-optimization/blob/ece1bd89db40a254153af4af9cf7b4029bce57f8/docs/static/images/teaser.jpg) |
| `images/proj-vertical-lab.jpg` | `docs/vertical-lab/static/images/teaser.jpg` in [byu-vcl@9dfe373](https://github.com/vertical-cloud-lab/byu-vcl/blob/9dfe373f786c780e27e9c6b5e12e561da7e40727/docs/vertical-lab/static/images/teaser.jpg) (the branch of byu-vcl PR 501, whose page uses it as its link preview): the poster of its teaser clip, a render of the vertical lab design study. **Cropped** to the render (`CROPS` in `make_media.py`), without the clip's title, slide counter and caption bar |
| `images/proj-caliber.jpg` | `docs/static/images/nab_spectrum.png` in [caliber@760a992](https://github.com/vertical-cloud-lab/caliber/blob/760a992ad19b358d0b74b29dccfb4878920829c5/docs/static/images/nab_spectrum.png), the CALIBER page's link preview (og:image): a measured EDS spectrum of the lab's first atomized bronze powder against two simulations |
| `images/proj-robot-arms.jpg` | `docs/static/images/teaser.jpg` in [robot-arms@83e343a](https://github.com/vertical-cloud-lab/robot-arms/blob/83e343a4435ebeea49f5f21d9b5e41ad2fa2db43/docs/static/images/teaser.jpg), the robot arm page's link preview (og:image). **Cropped** to the cell camera's frame (`CROPS` in `make_media.py`), without its caption and without the inset of the leader arm, which shows a person's hands and arm |

## Talk and video thumbnails

YouTube's own thumbnail (`i.ytimg.com/vi/<id>/maxresdefault.jpg`), resized to 640 by 360. All six
videos are public: the talks on [Sterling Baird's channel](https://www.youtube.com/@sterling-baird),
the rest on [the lab's channel](https://www.youtube.com/channel/UCKC7WzMu6QEh7O55zZlT2lw)
(checked 3 Dec 2026 against each channel's public video list and YouTube's oEmbed endpoint;
`ka0Jadq1s9I` checked the same way on 7 Dec 2026).

| File | Video | Notes |
| --- | --- | --- |
| `images/yt-eUNQRj4TdqA.jpg` | [eUNQRj4TdqA](https://youtu.be/eUNQRj4TdqA), MRS Fall 2026 talk | |
| `images/yt-YmvaeqOQAU4.jpg` | [YmvaeqOQAU4](https://youtu.be/YmvaeqOQAU4), MS&T 2026 talk | |
| `images/yt-6uJP2CKMbEM.jpg` | [6uJP2CKMbEM](https://youtu.be/6uJP2CKMbEM), MRS Fall 2025 talk | **not** YouTube's thumbnail, which shows a student by name: a generated title card |
| `images/yt-EhCbsQ58AGo.jpg` | [EhCbsQ58AGo](https://youtu.be/EhCbsQ58AGo), IDETC-CIE 2026 talk | the corner inset (the student speaker's webcam) is painted over with the slide's background |
| `images/yt-ka0Jadq1s9I.jpg` | [ka0Jadq1s9I](https://youtu.be/ka0Jadq1s9I), the vertical cloud lab, Dec 2026 | render |
| `images/yt-b3kamYpyCpo.jpg` | [b3kamYpyCpo](https://youtu.be/b3kamYpyCpo), the vertical cloud lab, Nov 2026 | render |
| `images/yt-s2SrsYvCxkE.jpg` | [s2SrsYvCxkE](https://youtu.be/s2SrsYvCxkE), LPBF build planning study | render |
