# Sources for the vertical lab project page's media

Every still and clip in `images/` and `videos/` comes from a file at a pinned commit of a public
vertical-cloud-lab repo, mostly the head of an open pull request when the page was built.
[`make_media.py`](make_media.py) fetches them and rebuilds every output (`pip install pillow imageio-ffmpeg`,
then `python docs/vertical-lab/static/make_media.py`). Tags match the page: **Real** (footage, photos, measurements),
**Render** (3-D models and animations), **Simulation** (the digital twin).

| Output | Tag | What it shows | Source |
| --- | --- | --- | --- |
| `videos/teaser.mp4`, `images/teaser.jpg` | Render | The vertical-lab design study: set-up, safety, the alloy route station by station, the lab at speed. 2× speed, 1280 px; poster at 9 s | [`vertical_lab_overview_2026-12-02.mp4`](https://github.com/vertical-cloud-lab/byu-vcl/blob/7c8ceb0/vertical-lab/out/highlight/2026-12-02-overview/vertical_lab_overview_2026-12-02.mp4), [#390](https://github.com/vertical-cloud-lab/byu-vcl/pull/390) at `7c8ceb0` |
| `images/vl_route.jpg` | Render | Four stills of the route: charge, atomize, print, characterize, in a 2 × 2 grid | [`stills/03_charge.png`, `04_atomize.png`, `06_print.png`, `10_characterize.png`](https://github.com/vertical-cloud-lab/byu-vcl/tree/7c8ceb0/vertical-lab/out/highlight/2026-12-02-overview/stills), #390 at `7c8ceb0` |
| `videos/floorspace.mp4`, `images/floorspace.jpg` | Render | Three labs on floor space, text-free silent cut, 2.5× speed, 960 px; poster at 53 s (the vertical lab) | [`floorspace_textfree_silent.mp4`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1807420/vertical-lab/out/floorspace/floorspace_textfree_silent.mp4), [#406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406) at `1807420` |
| `images/floorspace_compare.jpg` | Render | The same video's closing frame (2:09): the plans compared, same equipment and same capacity, with a floor-area bar under each | [`floorspace_textfree_silent.mp4`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1807420/vertical-lab/out/floorspace/floorspace_textfree_silent.mp4) at 129 s, #406 at `1807420` |
| `images/twin5.jpg` | Simulation | Round 5: days to each target, like with like, aluminum and copper, automated against conventional | [`twin5_four_ways.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4bb91b1/vertical-lab/out/twin5/fig/twin5_four_ways.png), [#405](https://github.com/vertical-cloud-lab/byu-vcl/pull/405) at `4bb91b1` |
| `images/worth_it.jpg` | Simulation | Outside users added to the twin's year: turnaround and share served for three layouts | [`worth_it.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/54f49f8/vertical-lab/out/worth_it/worth_it.png), [#410](https://github.com/vertical-cloud-lab/byu-vcl/pull/410) at `54f49f8` |
| `images/cb154_model.jpg` | Render | CB 154 on 30 Nov 2026, all 310 objects placed, three-quarter view, cropped to the room | [`populate/full.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/full.png), [#441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441) at `97a1dc3` |
| `videos/cb154_populate.mp4`, `images/cb154_populate.jpg` | Render | The empty room filled again area by area, with the walk's photos inset. 2× speed, 960 px; poster is the last frame | [`populate/populate.mp4`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/populate.mp4), #441 at `97a1dc3` |
| `images/cb154_plan.jpg` | Render | The same room from above, labelled, 1 m grid; cropped to the drawing | [`populate/plan.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/plan.png), #441 at `97a1dc3` |
| `images/cb154_compare.jpg` | Real and Render | Walk frames beside the model rendered from each frame's solved pose: rows 1, 2, 4 and 5 of six (the island, the sink counter, the whiteboard, the PiPER corner). Row 3, a close-up of the strip door, and row 6, a blurred phone-A frame, are left out | [`populate/compare.jpg`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/compare.jpg), #441 at `97a1dc3` |
| `images/air_enclosure.jpg` | Real | Five-minute PM2.5 inside the atomizer enclosure, 11 Sep to 29 Nov 2026 | [`docs/airgradient/fig5_enclosure_runs.png`](../../airgradient/fig5_enclosure_runs.png) on main ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)) |
| `images/talk_title.jpg`, `images/talk_vertical_lab.jpg` | Render (second one) | Frames of the MRS 2026 talk ([`eUNQRj4TdqA`](https://youtu.be/eUNQRj4TdqA)): its title slide, and 29:13, "In a vertical lab, equipment is brought to the operator" | robot-arms [`docs/static/images/`](https://github.com/vertical-cloud-lab/robot-arms/tree/ad19ae3/docs/static/images), [robot-arms PR 97](https://github.com/vertical-cloud-lab/robot-arms/pull/97) at `ad19ae3` |

The screenshots in `screenshots/` are of this page in headless Chrome, for the pull request; the Pages build
does not publish them.

## Numbers on the page, and where they come from

- **CB 154's size** (25.78 × 31.38 ft, about 700 ft²): Facilities' Revit plan ([`cb154-annotated.pdf`](../../../cb154-annotated.pdf))
  and a tape-measured sketch, [#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31), as the lab-tour README
  in #441 cites them.
- **The model** (310 objects, 13 from existing CAD, 320 posed frames, about ±0.1 m within 2 m of a posed camera):
  [`docs/lab-tour/populate/README.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/README.md) at `97a1dc3`.
- **Floor space** (today's 43 instruments: 4,280 ft² conventional, 4,290 laid out for robots, 3,145 vertical, 27 % less;
  the 45 trays: 6,368 ft² flat against 3,145 stacked, 51 % less; the floor machines' block 2,600 ft²): the tables in
  [`vertical-lab/notes/twin_floorspace.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/1807420/vertical-lab/notes/twin_floorspace.md)
  at `1807420` ([#406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406)), which include the safety batch's floor rules.
  The two-year replay ([#428](https://github.com/vertical-cloud-lab/byu-vcl/pull/428)) and digital-alloy-lab
  [PR 316](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316)'s page quote the figures from before those
  rules, 3,029 against 6,192 ft².
- **Twin round 5** (the aluminum and copper factors; money spent by day 312 to 434; $1.8 to 3.5M against $49k to 180k
  per target with equipment; where the automated lab doesn't win): the description of
  [#405](https://github.com/vertical-cloud-lab/byu-vcl/pull/405) at `4bb91b1`.
- **The clocked benchmark** (2.5 to 2.9× sooner, 2.2 to 2.5× the money):
  [digital-alloy-lab PR 297](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/297).
- **Is it worth it** ("For the lab the twin simulates, no. The VLM is worth it only under conditions we don't have now";
  arms 1 to 2 % busy, openings about 1 %; about 250 results a run waiting a median 77 h for a person; floor worth about
  $46k a year; at 60 % outside load 2.1 h for two arms at benches against 7.6 h and 6 % turned away for the lift modules
  with two; about $0.5M for two Shuttles with couplings and UPSs): the answer on
  [#407](https://github.com/vertical-cloud-lab/byu-vcl/issues/407#issuecomment-7212034341) and
  [#410](https://github.com/vertical-cloud-lab/byu-vcl/pull/410). One day of science in 63:
  [#493](https://github.com/vertical-cloud-lab/byu-vcl/issues/493), as robot-arms PR 97's page reports it.
- **The design** (two 30 ft Kardex Shuttles, two UR12e on MiR250s and a third MiR250 for the floor, the UR12e being the
  UR10e's 2025 name; the safety batch at about $615k up front): [#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)
  and [#318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318). Clear height for the Shuttles (about 31.5 ft) against
  28 ft for small spaces near Provo: [#343](https://github.com/vertical-cloud-lab/byu-vcl/issues/343#issuecomment-7236703765).
- **The colour-matching demo** (1000+ experiments by dozens of users as of Aug 2025): the organization's
  [profile README](https://github.com/vertical-cloud-lab/.github/blob/main/profile/README.md).
