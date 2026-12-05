# Integration plan, 2026-12-05: bringing everything into the parent threads

Asked for on [PR 318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441712880) (plan only: no code,
render or video was changed in the run that wrote this). Audited 2026-12-05, 17:00-17:20 UTC, by reading every thread
named in the request, the branches behind them, and the channel's uploads through the YouTube API. "First-hand" below
means I ran the check myself in this run; everything else was read by one of six read-only audit passes and spot-checked.

**Repos.** `byu-vcl` = vertical-cloud-lab/byu-vcl (PR and issue numbers without a prefix). `DAL` =
vertical-cloud-lab/digital-alloy-lab.

**How to use this.** Section 0 is the short version. Section 1 is the order of work and what can run side by side.
Section 2 is what is already running. Sections 3-6 are the four areas: a status table, then work items, each with a
ping to paste. Section 7 is what needs you. Section 8 is YouTube (what is up, what replaces it, and the list to set
private). Section 9 is what I couldn't check.

**Every ping below** starts with one model tag, names no gated workflow by its handle, and ends with the same
closing: budget the six hours up front, push after each finished piece, keep the checklist current, end with done and
not done. Paste the block as it is. Where a ping says "post only after", the reason is the rule that two runs never
push to one branch at once.

---

## 0. The five things that matter most

1. **Round 6's tier-1 rows have been sitting unread since 2026-11-29, and they need a look before any more compute
   is spent.** All 192 runs have rows ([`2f9ba85`](https://github.com/vertical-cloud-lab/byu-vcl/commit/2f9ba85)); no
   fold, no analysis module, no write-up. I tabulated them (first-hand): with the money gates removed, the automated
   lab's copper campaign spends a median **$2.3M-4.5M** in two years under BOFN and pKGFN (reference: $120k), makes
   2,200-2,700 copper alloys and demonstrates 43-98 new ones; one run (pKGFN, reorder stock, seed 5) spends **$60.6M** on
   copper. The conventional lab spends $88k-150k. Whether that is what "money unlimited, only tracked" should mean, or
   a blend screen with no physical bound, has to be settled before tiers 2-5 (about 1,200 runs) are dispatched.
2. **Today's two twin pings are in flight and cover the Dec 4 meeting's engine changes and the re-cut, but not** the
   tier-1 fold, the analysis module (`like6.py`), the sensitivity tiers 2-5, the replay seed that is near the median
   for both labs, the used-equipment rule, or the final video's public-with-notify upload. Items T1-T6 below are
   those. The round-5 preview contradicts round 6 or the standards in 18 places (section 3.3).
3. **The final twin video's upload status is written the opposite way in the threads.** Issue 425's body says "public
   without notifying subscribers", and the uploader on PR 428's branch hard-codes `notifySubscribers=False`
   (`twin/video/meta5.py`). Your standard today is public **and** notify. T6's ping says so explicitly.
4. **The 2026-12-03 review of PR 488 changed video 4 only as flat-shaded drafts** (two contact sheets, 640x360; no
   MP4 anywhere). Points 9, 10, 11 and 14 are not addressed, video 4b still has 213 colliding frames, videos 2 and 3
   still show the doser outside the enclosure, and the brush and widened trough exist only in byu-vcl: nothing was
   carried to DAL PR 266.
5. **Nothing has been folded into DAL PR 266 since 2026-11-30.** Monitoring (DAL 281), used parts (DAL 270) and the
   fast track (DAL 294) are all unmerged; the BOM on 266 lacks the monitoring lines ($76k-161k there, $86k-174k with
   them); there are no shop drawings; animation v4 has no monitoring parts and no brush.

Two smaller ones: the newest **public** vertical-lab long-form is still round 15's (rounds 16-19 are unlisted), and
round 20's three hand-off blocks (344-U6, 344-Z10, 410-10) were never applied on PRs 344, 489 or 410, because no ping
followed them.

---

## 1. Order of work

Each lane is one branch, so the items in a lane run one after another. Lanes run side by side.
"h" is hours of one six-hour run; the model column is my pick, with the reason in each item.

| Lane (branch) | Item | Thread to ping | Model | h | Starts after | Uploads |
|---|---|---|---|---|---|---|
| **A** `claude/twin-round6` | (in flight) Dec 4 engine changes | PR 427, run [47545621248](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545621248) | Opus | | | none |
| A | **T1** fold tier 1, `like6.py`, the write-up, the spend question | PR 427 | Opus | 6 | the in-flight run ends | none |
| A | **T2** engine close-out, new GP reference, plans for the rest of the grid | PR 427 | Opus | 4-6 | T1, and your answers to 7.1 | none |
| A | **waves** of `twin-slices.yml` (you dispatch; days) | Actions tab | | | T2 | none |
| A | **T3** final fold: all tiers, sensitivities, replay seed | PR 427 | Opus | 6 | the last wave | none |
| **B** the twin video's branch | (in flight) re-cut, told to wait | issue 425, run [47545630996](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545630996) | Opus | | | none expected |
| B | **T4** the cut's code brought to round 6 (no upload) | issue 425 | Opus | 6 | T1 (side by side with T2 and the waves) | none |
| B | **T5** the round-6 preview | issue 425 | Opus | 6 | T3 and T4 | unlisted |
| B | **T6** the final video | issue 425 | Opus | 2-3 | your OK on T5 | **public, subscribers notified** |
| **C** `claude/issue-303-20261103-1736` | **V1** fold the clean children, port the leftovers, docs to today | PR 318 | Fable | 5-6 | now | none |
| C children (own branches) | **V2, V3, V4** renders still on old frames; new animation | three new issues, or PR 318 one after another | Opus | 6 each | V1 | unlisted clips |
| C | **V5** round 21's long-form | PR 318 | Opus | 6 | V2-V4 merged | public, not notified |
| C | **V8** the highlight and the overview from round 21 | PR 318 | Opus | 4-6 | V5 | public, not notified |
| **D** PR 344 / 489 / 410 / 406 (own branches) | **V0a-d** round 20's hand-offs and the open offers | each PR | Opus | 1-2 each | now (489 after 344) | 406: unlisted |
| **E** `claude/org-readme-gif-20261106` | **V6** the org page's GIF | PR 329 | Opus | 6 | V1 | none |
| **F** `claude/vertical-lab-prompt-log` | **V7** the prompt log to today | PR 385 | Opus | 1-2 | now | none |
| **G** `claude/issue-444-20261201-0539` | **L1** finish the review in stage 1 (no GPU) | PR 488 | Opus | 6 | now | unlisted previews |
| G | **L2** the GPU render | PR 488 | Opus | 4-6 | L1, D2, and a GPU box from you | public, not notified |
| **H** DAL `claude/issue-260-20261113-2332` | **D1** fold DAL 281 and 270 into 266 | DAL PR 266 | Fable | 6 | now | none |
| H | **D2** brush-based powder recovery and the overflow | DAL PR 266 | Fable | 6 | D1 | none |
| H | **D3** drawings and build animation v5 | DAL PR 266 | Opus | 6 | D2 | public, not notified |
| **I** DAL `claude/desktop-lpbf-fast-track` | **D4** the fast track's leftovers (only if you still want it) | DAL PR 294 | Opus | 6 | your answer to 7.4 | unlisted |
| **J** (no branch) | **Y1** the privacy pass | the YouTube-admin workflow | | 0.5 | now, and again after each public upload | |

**Can start today, side by side:** V1, V0a-d, V7, L1, D1 (five branches, none shared with the twin). **Must wait:**
T1 for the in-flight run on PR 427; T2 for T1 and your answers; nothing may be pinged on PR 427 while a wave is
running, because the workflow's last job pushes to `claude/twin-round6`; L2 for D2, so the printer is rendered once
with the trough DAL settles on.

**How many at once.** About fifteen runs on these threads ended early on a spent allowance between 11-20 and 11-27
(five on DAL 266, four on DAL 281, two on PR 318, one each on DAL 249, PR 405, issue 407 and issue 425). My
suggestion is three or four lanes at a time, twin first.

**Why Opus almost everywhere.** A Fable run that is stopped by a safeguard flag restarts on Opus inside the same job,
so the flag costs whatever time had passed. On the twin threads that happened six times: five within about two
minutes (one of those retries was refused), and once at minute 49, after which the Opus retry ran out of time
([PR 405](https://github.com/vertical-cloud-lab/byu-vcl/pull/405#issuecomment-7225679421)). So I've put Opus on the
long compute and render runs and kept Fable for the three that are mostly judgment and reading (V1, D1, D2). This run
is on Fable; a safeguard stopped its first reply and it carried on.

---

## 2. In flight right now (don't duplicate)

| Ping | Run | Branch | What it will and won't do |
|---|---|---|---|
| [PR 427, 17:03 UTC](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441825191): failures, seeding, EBSD at 70°, noise, why each lab stops | [47545621248](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545621248), in progress at 17:26 UTC | `claude/twin-round6` | Its [checklist](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441834470): the five items, added **as switches** so that with all of them off the engine reproduces tier 1's rows ("That makes tier 1 the 'before' baseline"); tests, the GP check, push. It changes `vertical-lab/twin/`, so the engine tree stops being `e3d828c`. It does not fold, plan new waves or make a video. |
| [Issue 425, 17:03 UTC](https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7441826821): re-cut from round 6 once it has the Dec 4 changes | [47545630996](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545630996), in progress | none yet | Its [checklist](https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7441835200): wait for the other run, then "decide whether round 6 is ready to cut from, or stop here and list what's left". Round 6 has no fold, no `like6.py` and no rows with the switches on, so I expect it to stop and list. T4 picks up from whatever it leaves. |

Both pings were bare, so both runs are on Opus.

---

## 3. The digital twin's multi-year campaign

### 3.1 Status

| Thread | Branch @ head | What it holds | State |
|---|---|---|---|
| [393](https://github.com/vertical-cloud-lab/byu-vcl/pull/393) | `claude/digital-twin-round2` @ `581821c`, base: PR 318's branch | Rounds 1-2. Videos Pz7hxqfODmE (public), s854ahFNihU, tX8Ik8oKnhk, xoRI1OaA81k, FR3Fl1onJU0 (unlisted) | open; done; one comment never answered (3.4) |
| [394](https://github.com/vertical-cloud-lab/byu-vcl/pull/394) | `claude/twin-round3-20261126` @ `9388d8a`, base: round 2 | Round 3. Video 7DjfEBGe4Jw (public) | open; done |
| [397](https://github.com/vertical-cloud-lab/byu-vcl/pull/397) | `claude/twin-round4-20261126` @ `fdcaaa4`, base: round 3 | Round 4 (build-out, routes, plans). No video | open; already inside round 5's branch |
| [400](https://github.com/vertical-cloud-lab/byu-vcl/pull/400) | `claude/twin-round3b-20261126` @ `a2dec04`, base: round 3 | Round 3b. Video 97BZNOI5V1w (public): **the newest public twin video**; it changes seed at day 119, and issue 425 says it "shouldn't be used" | open; done |
| [403](https://github.com/vertical-cloud-lab/byu-vcl/pull/403) | `claude/twin-video-experiments-20261127` @ `93e8fd1`, base: 3b | The experiment chapter's modules. Video 4bAAygzrX10 (unlisted) | open; PIP and DED have no part; three questions unanswered (3.4) |
| [405](https://github.com/vertical-cloud-lab/byu-vcl/pull/405) | `claude/twin-round5-20261127` @ `4bb91b1`, base: 3b | Round 5: 488 rows, six slices folded | open; done |
| [426](https://github.com/vertical-cloud-lab/byu-vcl/pull/426) | `claude/twin-video4` @ `ad7de98` (draft), base: round 5 | First attempt at issue 425; the round switch | open; already inside PR 428's branch |
| [427](https://github.com/vertical-cloud-lab/byu-vcl/pull/427) | `claude/twin-round6` @ `2f9ba85`, base: round 5 | Round 6: the engine (money tracked, used market, crucible pools, HPC at 64x, checkpoints), the 1,392-run grid, **tier 1's 192 rows** | open; **rows on the branch, in nothing else**; PR body stale ("no grid row has been made") |
| [428](https://github.com/vertical-cloud-lab/byu-vcl/pull/428) | `claude/retry-issue-425-20261127-1833` @ `9d0e75e`, base: round 5 | The two-year cut. Video Ty6njW-GF74 (unlisted, 19:54): **the newest twin video** | open; not on round 6 |
| [429](https://github.com/vertical-cloud-lab/byu-vcl/pull/429) | `claude/twin-used-market` @ `38daa3b`, base: round 5 | Used-market survey (issue 424): 1,072 fitting listings from 14 sites | open; already inside round 6's branch |
| [424](https://github.com/vertical-cloud-lab/byu-vcl/issues/424) | issue | Used listings | partly: eBay refused the runner (HTTP 403), three more sites challenged it, no sold prices |
| [425](https://github.com/vertical-cloud-lab/byu-vcl/issues/425) | issue | The video | preview done; round-6 re-cut in flight |

**Round 6 in detail** (first-hand unless marked):

- **On the branch:** 192 of 192 tier-1 rows (12 arms x 16 seeds, all 730 days, engine tree `e3d828c`, 7 CPU
  models), 192 event logs, the checks, the notes' sections 1-11. Tier 1 cost 762 CPU-hours against 484 planned
  (audit pass).
- **Not folded into anything:** `bench6 fold` hasn't run; `out/twin6/left.md` still says 1,392 runs left;
  `notes/twin_round6.md` still says "It made no row of the grid" and has an empty `<!-- SUMMARY -->`; no
  `twin/like6.py`, `like6.json`, tables or figures; no median seed named; no round-6 targets defined.
- **Not started:** 1,200 runs. Tier 2: `plans` (96), `hpc` at 1x, 4x, 16x (288). Tier 3: `noused` (48),
  `crucibles_late` (96). Tier 4: `dec_none` and `dec_slow` (384), `atom` at 3 h and slow (192). Tier 5: `hpc256` (96).
  Only `tier1.json` exists as a plan. Also: a purchasing look-back, the used-rule change proposed on
  [11-28](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7244380497) (no decision recorded),
  any video.
- **How compute runs:** `twin-slices.yml` on main, started by hand (all 12 dispatches so far were yours, 11-28 04:12
  to 11-29 13:14 UTC). Each wave refuses to run unless `git rev-parse HEAD:vertical-lab/twin` equals the plan's
  `twin_tree` (first-hand: `ci/twin_slices.py`, `cmd_check_tree`), and its last job pushes the rows to the branch.
  Two consequences for ordering: **any commit under `vertical-lab/twin/`, the analysis and video modules included,
  makes the next wave refuse until a new plan is cut**, and **no Claude run may push to `claude/twin-round6` while a
  wave is running.**

**Tier 1's spend, per arm** (first-hand, from the 192 rows; campaign money only, two years, medians over 16 seeds):

| Lab | Policy | Stock | Aluminium, median (max) | Copper, median (max) | Copper alloys made / new ones demonstrated (medians) |
|---|---|---|---|---|---|
| conventional | BOFN | lean | $78k ($91k) | $92k | 21 / 4 |
| conventional | BOFN | reorder | $133k ($162k) | $117k | 21 / 4.5 |
| conventional | heuristic | lean | $217k ($232k) | $125k | 35 / 6 |
| conventional | heuristic | reorder | $316k ($352k) | $150k | 37 / 7 |
| conventional | pKGFN | lean | $84k ($110k) | $88k | 21 / 4 |
| conventional | pKGFN | reorder | $132k ($169k) | $118k | 21 / 5 |
| automated | BOFN | lean | $341k ($475k) | $2.45M ($2.9M) | 2,181 / 98 |
| automated | BOFN | reorder | $477k ($717k) | $4.49M ($5.7M) | 2,742 / 43 |
| automated | heuristic | lean | $799k ($971k) | $1.10M ($1.3M) | 355 / 216 |
| automated | heuristic | reorder | $945k ($1.06M) | $1.69M ($2.0M) | 495 / 313 |
| automated | pKGFN | lean | $369k ($501k) | $2.29M ($3.3M) | 2,308 / 49.5 |
| automated | pKGFN | reorder | $507k ($683k) | $4.37M (**$60.6M**, seed 5) | 2,508 / 46.5 |

The reference figures are $240k (aluminium) and $120k (copper) for the two years. The rows' own list of gates kept is
"WIP limit, capacity, decision windows, stock"; "optimizers: blend-screen cap" is among the gates removed. This is my
tabulation of raw fields (`campaigns.<k>.spent`, `n_alloys_made`, `n_new_demonstrated`), not a reviewed analysis.

### 3.2 The standards, against round 6

| Standard | Round 6 today | What closes it |
|---|---|---|
| At least 12 seeds an arm, ideally 16 | Tier 1: 16. The rest planned at 16, not run | waves |
| A replay never switches seeds; one seed near the median for both labs | No round-6 seed is chosen. Round 5's preview stays on seed 1, but picks it as the automated arm's median only: the conventional lab's seed 1 reaches aluminium's halfway target on day 378 against its arm's median of 228 | T1 (rule), T3 (final seed) |
| Two years, t = 0 when all the money is available | Yes (`days_run` 730) | |
| Money unlimited and only tracked, both labs | In the engine and in every row (`r6.money.limited: false`); reported nowhere; and see the copper spend above | T1 |
| Used equipment from real listings (issue 424) | Listings wired in, without eBay. Only the EDM and the Instron frame go used, because the rule buys used only to save 14 days or more and never looks at price. `noused` not run | your answer (7.1), T2, waves |
| Facility ready between day 60 and day 100 | Yes (seeds draw 61-100) | |
| Stock by a reorder-point heuristic, with a look back | The `reorder` arms ran; **no look-back computed**. Seed 1: 681 stockouts in 1,583 aluminium charges with $154,781 of stock left (audit pass) | T1 |
| Shared equipment broader than atomizer and SEM | The engine shares 26 station roles (EDM, PIP, tensile, furnace, prep, shop, doser, sieve...); nothing reports them | T1, T4 |
| Human decisions get a window, with a sensitivity | Nominal windows in tier 1; the sensitivity (`dec_none`, `dec_slow`) is tier 4, not run | waves, T3 |
| Conventional lab at most 8 atomizations a week | Yes (rows average 3.8-5.5 a week; the weekly maximum wasn't read) | T1 states the maximum |
| Automated atomizer 24/7, cycle from the empirical record | The derived cycle (2.2 h Al, 3.4 h Cu) is a design target, gated by the crucible pool; the 3 h, slow and late-crucible cases are tiers 3-4, not run | waves, T3 |
| Round 6's final video public, subscribers notified | No round-6 video code. The threads say "not notified" (0, point 3) | T6 |

### 3.3 The round-5 preview (Ty6njW-GF74) against round 6 and the standards

Read from the committed script, captions and code on PR 428's branch at `9d0e75e`
(`vertical-lab/out/twin5/video/twoyears_script.md`, `twoyears.srt`, `twin/video/`); the video itself was not watched.

| # | Where | The video shows or says | What it contradicts |
|---|---|---|---|
| 1 | 0:59, 8:11-13:41, 15:37, 19:12 | "Each campaign has all of its money on day zero"; a limit line at "$360k"; "Then it idles."; "Its two-year money is spent in about 12 to 13 months" | Money unlimited, only tracked. Your comment at 11:54 |
| 2 | 11:33-13:17 | "from here it mostly waits"; strips reading "too little money left to start new alloys", later "the money is spent" | The same. Round 6 has no money cause: its idle causes are sign-off, capacity or no crucible, the WIP limit, decision time, the policy waiting |
| 3 | 8:11-13:41 | A "why" strip for the automated lab only; the conventional lab gets "is still spending" | Say plainly, for each lab, why it stops, waits or keeps spending. Both labs' rows carry `r6.idle`; no video code reads the conventional lab's |
| 4 | 4:35-5:12 | "one electron beam... four detectors each catch a different signal"; the 70° tilt only as small print | EBSD is a separate setup. Your comment at 5:11. In the engine one booking covers prep, SEM, EBSD and hardness (`campaign.py:825`) |
| 5 | 1:00, 19:26 | "some of it used, chosen by a rule"; used prices "are assumptions and stand-ins"; the replay buys four stations used at 45 % | Used equipment from real listings |
| 6 | 7:52 | "It needs 6 to 8 pre-coated crucibles..., and the lab has one", yet the replay runs the derived cycle from day 161 | Round 6's crucible pools (8 Al, 6 Cu bought at t = 0) |
| 7 | 7:37 | 2.2 h per aluminium composition, "a design target, not a demonstrated rate" | Cycle from the empirical record: the 3 h and slow cases have no rows yet |
| 8 | 6:36 | "The policy sees 64 new ones a day." | Round 6's main arms run the HPC stream at 64x (4,096 a day) |
| 9 | 8:21 | "the median seed for both campaigns together" | One seed near the median for both **labs** (3.2) |
| 10 | 0:13, 6:26 | "Both campaigns share the lab, the atomizer and the calendar." | Shared equipment is broader: 26 roles |
| 11 | 1:18 | "Decisions made by people take time"; no sensitivity shown | Decision window with a sensitivity |
| 12 | 8:21, 11:54 | "stocked automated lab", with 566 stockouts in 620 aluminium charges; no look-back | Reorder point with a look back |
| 13 | 4:01 | "Here, one of three runs failed..." and nothing on what happens next | Dec 4: a failed or over-threshold run needs a different routine |
| 14 | 8:49 | "the first alloys are made on the existing atomizer"; nothing on initial experiments or a literature search | Dec 4: seeding a new alloy family costs time and money |
| 15 | 19:26 | "modelled noise not yet calibrated on the lab's instruments"; "a synthetic truth, calibrated on reference alloys" | Dec 4: add noise where it is missing (the print, DED deposit, heat treatment, strength and corrosion truths draw nothing at random) and say where the function isn't validated |
| 16 | 10:57, 14:17, 18:44 | "this seed's copper reaches neither within two years"; copper "at least 2.0 to 2.5 times" sooner | Tier 1's rows (audit pass, round 5's targets, plain medians): the conventional lab reaches copper's first target in 13-15 of 16 seeds; stocked medians 361 vs 310 days with BOFN |
| 17 | 16:04 | "about 25 thousand dollars... against 10 thousand" per alloy | Fixed costs charged in full from day 0; round 6 books them from the day each item is online |
| 18 | metadata | `privacy: unlisted`, `notifySubscribers: false`; "Any later round is public, with subscribers not notified" | Round 6's final video is public and notifies |

It agrees with the standards on the two-year horizon, t = 0 at the money, the facility day (67 in the replay), 16 seeds
on the main arms, one seed for the whole replay, and the conventional atomizer's 8 a week.

**What a re-cut needs that doesn't exist yet** (so T4 is real work, not a switch): the video modules are only on PR
428's branch, which is based on round 5; `twin/like6.py` and `out/twin6/like6.json`; two reads that would fail on
round 6's rows (`data5.py:351` reads `budget_left`; `figs5_intro.py:162` reads `ATOM_MANUAL` from `twin.round6`), both
found by reading, not by running; a round-6 "what changed" card; both labs' reasons; the 3-D track and speech rebuilt.

### 3.4 Your comments that no later run answered

| Where | Asked | What happened | Goes to |
|---|---|---|---|
| [PR 393, 11-26 02:49](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181151870) | Reword copper's result as a finding under the model's scheduling assumptions; re-voice; upload | The run failed; never delivered | T1 (wording rule), T5 |
| [PR 400, 11-27 05:37](https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210790439) | Round 5's standards | Still open from it: sensitivities with all three policies, fixed costs from the day online, the purchasing look-back | waves, T1, T3 |
| [PR 400, 11-27 05:41](https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210847455) | Atomizer sensitivity: derived, 3 h, slower | The current-hardware case (about one run a day) has no rows | waves (`atom`) |
| [PR 400, 11-27 06:11](https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7211302355) | Say whether more compute changes anything | `hpc` and `hpc256` not run | waves, T3 |
| [PR 400, 11-27 05:13](https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210453299) | The function-network chapter | PIP and DED blocks have no part; its questions on length, EDS maps and example settings got no reply | T4 |
| [PR 427, 11-27 22:46](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7229605203) | Cut the GP cost | Copper's network not sped up; options handed back, no decision | 7.1 |
| [PR 427, 11-28 19:12](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7244371613) | Why only two stations go used | Answered with a proposal (a "value" rule); no decision, not implemented | 7.1, T2 |
| [Issue 424](https://github.com/vertical-cloud-lab/byu-vcl/issues/424) | eBay active and sold listings | Blocked from the runner | 7.1 (a Pi's home connection could fetch them; your call) |

### 3.5 The Dec 4 meeting, point by point

From the redacted transcript you staged (`sgbaird/agent-staging@0f131df`, sha256 checked against its manifest; the
student is "Student" there and here).

| Point from the meeting | Where it stands | Goes to |
|---|---|---|
| A failed or over-threshold run needs a different robot routine: redo it, or start another experiment (DAL issue 274's failed against abandoned) | In flight (PR 427, item 1). Today the engine drops failed atomizer runs from the lot and redoes failed jobs automatically; no threshold routine, no failed or abandoned count | in-flight run; T3 reports what it costs; T4 shows it |
| Seeding or a literature search when a campaign starts a new alloy family costs time and money (DAL 275, 265) | In flight (item 2). `twin/seeding.py` exists and nothing calls it | the same |
| EBSD at a 70° tilt is its own setup (YouTube comment at 5:11) | In flight (item 3) for the engine; issue 425's run for the picture | the same |
| "Total cost shouldn't have been limited" (YouTube comment at 11:54) | Round 6's engine already has no limit; the video still draws one | T1, T4, T5 |
| Add measurement noise where it's missing; say where the synthetic function isn't validated | In flight (item 4) | the same |
| Say plainly, for each lab, why it stops, waits or keeps spending (about 11:32) | In flight (item 5, from tier 1's rows); the video reads only the automated lab's reasons | T1, T4 |
| Decision time is modelled about right | Keep; the sensitivity is tier 4 | waves |
| "Two versions": the lab as you would build it, and the one buildable with what is at hand | Unclear in the transcript; **not planned**. Round 6's `noused`, `crucibles_late` and `atom` arms are the nearest thing | 7.1 |
| Seed data and lab results that differ from published ones | Partly item 2 and item 4; a validation section is new | T1 writes the section |

### 3.6 Work items

#### T1. Round 6: fold tier 1, write the analysis module, answer the spend question

- **Thread and branch:** PR 427, `claude/twin-round6`. **Model:** Opus. **Hours:** 6.
- **Post only after** run 47545621248 has ended, and while no `twin-slices.yml` wave is running.
- **Folds in:** nothing new (PR 429 and 397 are already inside the branch). **Uploads:** none.

```text
@claude+opus Round 6: fold tier 1 and write it up. No new grid rows and no video in this run.

Start by reading the final comment of the run that added the Dec 4 changes as switches (run 47545621248) and build on what it left. If that run is still going, or a twin-slices wave is running on this branch, stop and say so.

1. Fold tier 1's 192 rows (they are still 16 slice files; `out/twin6/left.md` says 1,392 left). Label them as the baseline: engine tree e3d828c, every Dec 4 switch off.
2. Before any spend figure goes in a table, explain the copper spend. From the rows, campaign money over two years, medians of 16 seeds: the automated lab's copper is $2.3M-4.5M with BOFN and pKGFN (2,200-2,700 alloys made, 43-98 new ones demonstrated), $1.1M-1.7M with the heuristic, and one run (vertical, parallel, pkgfn3, reorder, seed 5) is $60.6M. The conventional lab's is $88k-150k. Say what bounds spending now that the money gates are gone (the rows list WIP limit, capacity, decision windows and stock as kept, and the blend-screen cap as removed), whether the DED blend screen has a physical capacity in the model, and whether seed 5 is a bug. If something needs fixing, add the fix as a switch that defaults to today's behaviour so tier 1 stays the baseline, and say so; don't change a default.
3. Write `twin/like6.py` for round 6's rows (`r6`, money by category instead of a budget) with the names the video's round switch imports (`load_all`, `gk`, `median_seed`, `arm_stats`, `to_target`, `counters`, `HORIZON`), and `out/twin6/like6.json` with `targets`, `four_way`, `arms`, `policy_effect`, `economics`, `used`. Round 6 has no targets of its own yet: define them and say why.
4. Report, for both labs: spend by category and over time; spend to each target; cost per alloy with fixed costs booked from the day each item is online (round 5 charged them from day 0); the 26 shared station roles and which ones bind; idle time by cause; decisions; crucible dates; HPC use; the conventional atomizer's busiest week against the limit of 8.
5. For each lab, in plain words: why it stops, waits or keeps spending, and when.
6. A purchasing look-back from the stock logs: what should have been bought, and when, to avoid the stockouts.
7. The replay seed: a rule that picks one seed near the median for both labs and both campaigns together, with every seed's distance in a table. Round 5 picked the automated arm's median only. A replay never changes seed.
8. A table of my standards (PR 400's and PR 405's pings, plus: money unlimited and only tracked for both labs; used equipment from real listings; shared equipment broader than atomizer and SEM) with where round 6 shows each, and what is still missing.
9. Word copper's result as a finding under the model's scheduling assumptions (my comment on PR 393 of 2026-11-26 was never answered).
10. A short section on where the synthetic function is not validated.
11. Fill the notes' empty summary, correct "It made no row of the grid", and rewrite this PR's body.

Every commit under `vertical-lab/twin/` changes the tree the slices workflow checks, so finish everything you need there in this run. End your comment with the decisions I owe you before the rest of the grid is planned: the used-equipment rule from your 11-28 answer, which Dec 4 switches are on for the final grid, and anything from item 2.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### T2. Round 6: close the engine, then plan the rest of the grid

- **Thread and branch:** PR 427, `claude/twin-round6`. **Model:** Opus. **Hours:** 4-6.
- **Post only after** T1 has ended and you have answered 7.1. Edit the first paragraph to carry your answers.
- **Uploads:** none.

```text
@claude+opus Round 6: last engine changes, then the plans for the rest of the grid. No analysis and no video in this run.

My decisions (edit before posting): used-equipment rule: [add the "value" rule from your 11-28 answer as the default for the final grid / leave the rule as it is]. Dec 4 switches for the final grid: [all on]. The copper spend from the last run: [your answer].

1. Make those engine changes. Tier 1's 192 rows stay as the baseline; don't touch them.
2. Run the tests, make a new GP reference on the final engine tree, and run the GP check.
3. Cut the plans with `python -m twin.bench6 plan`: tier 1 again on the final engine (12 arms, 16 seeds), then tiers 2 to 5 (plans, hpc at 1x, 4x and 16x, noused, crucibles_late, dec_none, dec_slow, atom at 3 h and slow, hpc256), 16 seeds each. Re-estimate the hours from tier 1's measured seconds (762 CPU-hours against 484 planned). If the grid is more than about 15 waves, say which arms you would run on 12 seeds first.
4. If it is cheap, add arms that turn on one Dec 4 switch at a time with the heuristic and funnel policies, so each change's cost can be read separately.
5. Put a dispatch table in your comment: for each plan, the file to give the workflow, the number of jobs and the waves you expect.
6. The waves don't chain: I start each one by hand. Write a version of the workflow whose last job starts the next wave when runs are left, test its steps as before, and commit it as `vertical-lab/ci/twin-slices.yml` for me to copy to `.github/workflows/` (the App can't write there).

After this run nothing under `vertical-lab/twin/` may change until the waves are in, and nobody pings this PR while a wave is running. Say so at the top of your comment.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### The waves (yours)

Actions, "twin round 6 slices", Run workflow: branch `claude/twin-round6`, plan as T2's table says; then again with
`resume_run_id` set to the last run's id until its status lists nothing. Tier 1 took 12 dispatches over 33 hours. The
whole grid was estimated at 716-1,013 runner-hours before tier 1 came in 1.6 times over its estimate; expect one to
two weeks of waves unless T2's chaining workflow goes in. **While a wave runs, nothing is pinged on PR 427.**

#### T3. Round 6: the final fold

- **Thread and branch:** PR 427, `claude/twin-round6`. **Model:** Opus. **Hours:** 6.
- **Post only after** the last wave's status lists nothing left. **Uploads:** none.

```text
@claude+opus Round 6: the final fold. Every wave is in; check that the status of each plan lists nothing left, and stop if one does.

1. Fold every tier's rows and rerun the analysis (`like6`) over all of them.
2. The sensitivities, each with all three policies and 16 seeds: decision windows (none, nominal, slow); the atomizer's cycle (derived, 3 h, slow) and late crucibles; no used equipment; the three plans; the HPC stream from 1x to 256x, with where outcomes stop changing.
3. Before and after the Dec 4 changes: tier 1's baseline against tier 1 on the final engine, and what each change costs if the one-at-a-time arms were run.
4. The final replay seed by the rule in the notes, near the median for both labs and both campaigns, with the table.
5. The standards table, final; for each lab, why it stops, waits or keeps spending; the purchasing look-back with all three policies.
6. The list of claims the video may make, each with its number and the rows behind it, and the list of things it may not say.
7. The notes' summary, the README section and this PR's body.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### T4. The video's code brought to round 6 (no upload)

- **Thread and branch:** issue 425; the branch its in-flight run opened, or a new one stacked on `claude/twin-round6`.
  **Model:** Opus. **Hours:** 6.
- **Post only after** run 47545630996 has ended and T1 is in. It can run beside T2 and the waves: it never pushes to
  `claude/twin-round6`.
- **Folds in:** PR 428 (the cut), PR 426 (already inside 428), PR 403 (experiment modules), PR 406's current
  floor-space cut. **Uploads:** none.

```text
@claude+opus Twin video: bring the cut's code to round 6. No upload in this run, and no numbers from the baseline rows go on screen as results.

Start from your last comment here. Work on your own branch stacked on `claude/twin-round6` (open a PR with that base); never push to `claude/twin-round6` itself.

1. Merge the round-5 cut (PR 428's branch) onto round 6 and make it build with the round switch at 6. Two reads fail on round 6's rows, found by reading and not yet run: `data5.py` reads `budget_left` from the daily log, and `figs5_intro.py` reads `ATOM_MANUAL` from `twin.round6`.
2. A round-6 "what changed" card and lines: money tracked and not limited, used equipment from real listings, crucible pools, the HPC stream at 64x, and the Dec 4 changes (the failure routine, seeding a new alloy family, EBSD's own setup, noise).
3. Take out every money limit: the "$360k" line, "90 % spent by day 337", "Then it idles", "spent in about 12 to 13 months". Put a reason strip under each lab's plots, the conventional lab included, from round 6's idle causes.
4. The SEM part at 4:35: EBSD drawn as its own setup, tilted 70 degrees, with its own time (my YouTube comment at 5:11).
5. A beat for what the robots do after a failed or over-threshold run, and one for the seeding before a new alloy family.
6. Say on screen that the labs share more than the atomizer (the engine shares 26 station roles); show the decision-window sensitivity and the purchasing look-back as placeholders that read from `like6.json`.
7. The floor-space chapter from PR 406's current numbers (292 m² against 399 m², four labs).
8. The function-network chapter still has no part for PIP or DED (PR 403): add them or say why not.
9. The replay seed comes from `like6.json`'s rule; never hard-code it.
10. The uploader: a preview is unlisted; the final video is public and notifies subscribers (`notifySubscribers=True`). `meta5.py` hard-codes the opposite.
11. Build a test cut from tier 1's baseline rows to prove the pipeline, commit its contact sheet and script, and mark every frame "baseline, not results".

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to your own branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### T5. The round-6 preview

- **Thread and branch:** the video's PR from T4 (or issue 425). **Model:** Opus. **Hours:** 6.
- **Post only after** T3 and T4. **Uploads:** one, **unlisted**. **Supersedes:** Ty6njW-GF74 (round 5's preview).

```text
@claude+opus Twin video: cut the round-6 preview from the final fold on PR 427. If that fold isn't finished, stop and say what is missing.

Merge `claude/twin-round6` into this branch. Use the replay seed the fold chose, for both labs and the whole two years. Every worded claim must be on the fold's list of claims; word copper's result as a finding under the model's assumptions. Check the cut against the 18 contradictions listed in `vertical-lab/notes/integration-plan-2026-12-05.md` section 3.3 (on PR 318's branch) and say, one by one, how each is fixed. Run the audit, make the contact sheet, and upload it unlisted with chapters. Post the link, the contact sheet, where the script is, and what changed since round 5's preview.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this thread's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### T6. The final video

- **Thread and branch:** the same. **Model:** Opus. **Hours:** 2-3 (more if you ask for changes).
- **Post only after** you have watched T5's preview. **Uploads:** one, **public, subscribers notified**: the one
  exception to "not notified". **Supersedes:** T5's preview, Ty6njW-GF74, 4bAAygzrX10, 97BZNOI5V1w, 7DjfEBGe4Jw,
  Pz7hxqfODmE, s854ahFNihU, tX8Ik8oKnhk, xoRI1OaA81k, FR3Fl1onJU0 (Y1 sets them private).

```text
@claude+opus Twin video, final: [the preview is approved as it is / make these changes first: ...]. Then upload it public, and notify subscribers: call `videos().insert` with `notifySubscribers=True` and check the response says public. This is the one twin upload that notifies. Use the final title (no "preview"), chapters, and a description that links PR 427's notes. In your comment, list every earlier twin video this one replaces with its current privacy, for the YouTube-admin workflow to set private (don't try to change them yourself: the upload token can't).

Budget the time up front, keep a checklist current in your tracking comment, push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). Push only to this thread's branch. End with two lists, done and not done.
```

---

## 4. The vertical lab (issue 303, PR 318)

Parent: `claude/issue-303-20261103-1736` @ [`cf85d25`](https://github.com/vertical-cloud-lab/byu-vcl/commit/cf85d25)
(round 20, 2026-12-02). Newest long-form: round 19's IGm5YZ55c0I, unlisted. Round 20 changed documents and audits
only, so round 19's video stands. "Merge test" is `git merge-tree` against the parent, not a real merge.

### 4.1 Status of each child

| PR | Branch @ head | In round 19's long-form? | In the parent's documents? | To finish |
|---|---|---|---|---|
| [320](https://github.com/vertical-cloud-lab/byu-vcl/pull/320) cutaways (draft) | `claude/issue-303-r5-cutaways` @ `23e6c90`; 1,121 behind, conflicts in 14 files | No. Its scenes were replaced (round 7's two Shuttles, tray A's corrosion station); tray D's array is on the parent | Named as superseded | **Close.** The H2D, A1 mini and multi-doser cutaways would be new work if still wanted |
| [321](https://github.com/vertical-cloud-lab/byu-vcl/pull/321) round-4 fixes (draft) | `claude/issue-303-r5-fixes` @ `a34367a`; 1,110 behind, conflicts in 35 files | Its MiR ramps drive chapters 2-7 | Ramps brought over. **Not brought over:** `audit_mir.py`, `audit_baycam.py`, the scannable QR on the packaging label | Port those three, then close (V1) |
| [328](https://github.com/vertical-cloud-lab/byu-vcl/pull/328) EDM orientations (draft) | `claude/issue-303-edm-orientations` @ `193778b`; merges cleanly | A 14 s figure at 1:03:23, from the pinned commit. **The 45° bars are not animated** | Cited; code and notes not merged | Merge (V1); animate (V4) |
| [329](https://github.com/vertical-cloud-lab/byu-vcl/pull/329) org-page GIF | `claude/org-readme-gif-20261106` @ `d47ba3d`; conflicts in README and `repowder/model.py` | No (a separate deliverable) | One mention | Two requests half-done (4.3); the org page still shows the 2025 GIF (V6) |
| [331](https://github.com/vertical-cloud-lab/byu-vcl/pull/331) procurement pack | `claude/issue-303-vendors-rfq` @ `1be1fdd`; merges cleanly (9 new files) | No (documents) | Cited 11 times in the README, but the files aren't on the parent; rounds 17 and 19's hand-offs are applied there | Merge; carry its UPS prices to the parent (V1) |
| [332](https://github.com/vertical-cloud-lab/byu-vcl/pull/332) bottlenecks | `claude/bottlenecks-10-a-day-20261108` @ `cc31ddc`; one conflict (README) | A 16 s figure at 1:30:58, from the pinned commit | Cited; code not merged. **A counting bug its own reply found is unfixed**: the sieve-wash module is counted twice from R7 (R11 is 40 pieces of equipment and 207.7 h a week, not 41 and 208.2) | Fix, merge, re-make the figure (V1) |
| [344](https://github.com/vertical-cloud-lab/byu-vcl/pull/344) facility (base: main) | `claude/issue-343-20261112-1951` @ `6d5bfd7` | No | The safety documents use its 3,000 / 6,000 / 10,000 ft² layouts. Rounds 17-19's hand-offs applied; **round 20's two blocks (344-U6, 344-Z10) not applied** | V0a |
| [489](https://github.com/vertical-cloud-lab/byu-vcl/pull/489) small high bay (base: 344) | `claude/issue-343-20261128-0837` @ `2a30dab` | No | Its §6 (co-location) is in 0 files of the parent. `handoffs.md` still calls it "stacked branch (no PR)" (lines 299, 4173) | V0b, V1 |
| [385](https://github.com/vertical-cloud-lab/byu-vcl/pull/385) prompt log (base: main) | `claude/vertical-lab-prompt-log` @ `cf90013` | No | Not mentioned anywhere on the parent. Stops at 24 Nov, so rounds 16-20, the safety batch and the twin are missing | V7 |
| [390](https://github.com/vertical-cloud-lab/byu-vcl/pull/390) highlight | `claude/vertical-lab-highlight-r15` @ `7c8ceb0`; merges cleanly | Derived from it. **The 3:46 highlight (q08kX-WFmWQ) is still cut from round 18**; only the 1:21 overview (RR4JHfYZnk0) is from round 19 | The parent has the shot recipe only; no highlight ID appears in the README, ledger or PR body | Merge (V1); recut after round 21 (V8) |
| [406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406) floor space (base: round 3b) | `claude/twin-floorspace-20261127b` @ `1807420` | **No floor-space segment** | 0 files; its 292 m² only as a hand-off basis. Title still says three labs (the note says four) | V0d, V5 |
| [410](https://github.com/vertical-cloud-lab/byu-vcl/pull/410) "is it worth it?" (base: round 3b) | `claude/retry-issue-407-20261127-0659` @ `54f49f8` | No | **The verdict ("for the lab the twin simulates, no") is nowhere on the parent**; round 20's block 410-10 not applied | V0c, V1 |
| Safety batch, issues 452-469 (PRs 470-487) | all 18 merged into the parent on 12-01 | Yes: the 67.6 s walk at 9:43, three stills, and props in chapters 1-7 and most clips. **Not** in the ICP-MS or scale-up clips. Four topics are close to documents only: working at height (0 props, one still), chemical hygiene (1), respiratory protection (2), exposure monitoring (3) | Yes (rounds 17-20). Open by its own account: 75 questions for EHS, the fire marshal and vendors; 18 off-floor rows not drawn; the ICP-MS station and BN hood "not on the floor plan yet" | V2, V3 |

Not children, but loose: issues [363-368](https://github.com/vertical-cloud-lab/byu-vcl/issues/363) are still open
though their PRs (369-374) merged on 11-23; [493](https://github.com/vertical-cloud-lab/byu-vcl/issues/493)
(equipment utilization: science used 1.7 % of business hours), [504](https://github.com/vertical-cloud-lab/byu-vcl/issues/504)
(ME 372 deck) and [505](https://github.com/vertical-cloud-lab/byu-vcl/issues/505) (a student's fixed-shelf
alternative; public video -dwLhk5w7_0) each have a branch and no PR; the project page on main
([501](https://github.com/vertical-cloud-lab/byu-vcl/pull/501)) links no unlisted video and neither public upload made
since.

### 4.2 The PR body's "Open" list, checked against the branch

| Item | Today |
|---|---|
| PR 327's rePowder lid in chapter 2 | **Stale: done.** 327 merged on 11-19 and chapter 2 turns the lid about the left hinge (read from code; no frame viewed). The body also still lists 327 as open |
| Which long-form is public | **Stale.** Newest: round 19, unlisted. Newest public: round 15 (79FL6mTFSsI) |
| PR 328's 45° bars animated | Open |
| The doser on v5, not v10 | Open (`carousel.py` loads v5; v10 appears only as powder-doser's own 8.5 s clip) |
| The cups' funnel | Open (`alloy_charge.py`: "there is no funnel") |
| PR 377's neutral for "ours" | Open (blue and teal still in four files) |
| PR 376's names | Open, waiting for your decision (7.2) |
| A floor place for the ICP-MS station | Open (`ICPMS_ON_FLOOR = False`) |
| The machining cell's route | Swept in plan in round 19; still not animated |
| Three each and a third Shuttle | Arithmetic only (7.2) |
| The 50 ft array | Only on the side branch `claude/issue-303-20261103-1726` (7.2) |
| Clips on studio floors | Open: ICP-MS and the scale-up keep round 16's frames |
| Recovered frames | **Wider than the body says.** Round 19 is 13 fresh parts (23.2 min) and 42 parts (61.3 min) cut from round 18's YouTube copy, and round 18 was mostly cut from round 16's. The two corrosion clips and the five station tours haven't been redrawn since round 15. No render survives its runner (`out/r15/`-`out/r19/` are git-ignored) |
| Prices for the GXT5LI-3000 and PSI5-800 | **Found on PR 331, not carried over** (`notes/ups.md` still says "weren't found"; `ups.py` has `price_usd=None`) |

Also from round 20's [reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7361419827): two
questions to you have no answer (7.2), chapter 5's `sb_steel` check wasn't run, and the re-run
`alloy_workflow_mir.json` wasn't committed. `out/youtube.json` has `superseded_by: null` on all 15 long-forms, and the
ledger has no rows for round 20, PR 385 or the highlights.

### 4.3 Your comments that no later run finished

| Where | Asked | Left |
|---|---|---|
| [PR 329, 11-13](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6867737999) | Pull in the rePowder's latest changes | Notes merged only; "Redraw the latch and re-render" never done |
| [PR 329, 11-18](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6987879226) | A more photorealistic version | 506 of 1,707 frames path-traced; the GIF is 71.7 MB against the 50 MB allowed |
| [PR 390, 11-30](https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7281981767) | Set -TYKu-9WcVo to private | Not done (the upload token can't); still unlisted (first-hand, API) |
| PR 344, 489, 406, 410 | (all your requests were answered) | Offers the runs made that nobody took up: an Inert caveat in `needs.md`; the electrical fit-out ($60,244) as a `utilities.md` row; drafts 2 and 11's questions; the powder totals after the jar store doubled; PR 406's preview XFzvSJ7Flh8 not rebuilt; PR 410's P2 lockout board (292 or 297 m²) |

### 4.4 Work items

#### V0a-d. Round 20's hand-offs and the open offers (four small pings, four branches)

All four can go today; **489 after 344**, because it merges 344's branch. Opus, 1-2 hours each. These four are
comments on existing threads, so they can also go out together through the hand-off workflow.

```text
@claude+opus Apply round 20's two hand-off blocks for this PR from `vertical-lab/safety/handoffs.md` on PR 318's branch (at cf85d25): 344-U6 in `utilities.md` ($615,000 with its range, replacing $621,000) and 344-Z10 in `zoning-and-safety.md` (the gallery glazing at one rack bay). Then the offers your earlier comments here left open: the Inert caveat as a clause in `needs.md`; the six `hydrogen-detection.md` links re-pinned to PR 318's current head; the electrical fit-out ($60,244) as a row in `utilities.md` §4 and the 13 fire-alarm inputs marked unpriced; the on-call rota line in `zoning-and-safety.md`; drafts 2 and 11 asking about ESFR over 9.15 m units and doors at both ends; the powder totals recomputed for the doubled jar store. Nothing is sent to anyone. Keep a checklist current, push after each piece (re-mint the token before minute 55: `python scripts/refresh_github_app_token.py`), push only to this PR's branch, and end with done and not done.
```

```text
@claude+opus PR 344 has round 20's hand-offs now: merge its branch into this one, as you did for round 19, and check `small-high-bay.md` against the new figures. Then update drafts 1, 3, 13 and 14 as your 12-02 comment offered. Nothing is sent to anyone. Keep a checklist current, push after each piece, push only to this PR's branch, and end with done and not done.
```

```text
@claude+opus Apply round 20's hand-off block 410-10 from `vertical-lab/safety/handoffs.md` on PR 318's branch (at cf85d25): line 305 still has $621,000 ($450,000-795,000), and "the rest, about $515,000" needs recomputing from $615,044. Rerun `worth_it.py` and its tests if any figure feeds them. Fix the stale line "PR 406 hasn't applied its own hand-off yet", settle the P2 lockout board's place (292 or 297 m²) with PR 406's layout, and add the side-panel floor to the note. Keep a checklist current, push after each piece, push only to this PR's branch, and end with done and not done.
```

```text
@claude+opus Three leftovers from your 12-01 comment here: rebuild the preview XFzvSJ7Flh8 with the current f7 (upload unlisted) or say it is retired; fix the PR title (the note says four labs); list, with current links, which uploads are current and which are superseded (the silent cut's description still links _3i0YrG4JXQ, and the upload token can't edit it). Keep a checklist current, push only to this PR's branch, and end with done and not done.
```

#### V1. Round 21, documents: fold the clean children, port the leftovers, bring the top-level docs to today

- **Thread and branch:** PR 318, `claude/issue-303-20261103-1736`. **Model:** Fable (reading and judgment, no heavy
  render). **Hours:** 5-6. **Can start now.**
- **Folds in:** PRs 328, 331, 332, 390 (merged into the parent's branch, which marks them merged), 321's three
  leftovers. **Closes:** 320, 321, issues 363-368. Delete those lines if you'd rather click merge and close yourself.
- **Uploads:** none.

```text
@claude+fable Round 21, part 1: documents and merges only. No clip is re-rendered and no video is uploaded in this run.

The audit behind this is `vertical-lab/notes/integration-plan-2026-12-05.md`, section 4, on this branch. Read it first.

1. Merge PR 328 (EDM orientations), PR 331 (the procurement pack) and PR 390 (the highlight's scripts) into this branch; all three merge cleanly. Merge PR 332 (bottlenecks) too, resolving the README conflict and fixing the counting bug its own reply found (the sieve-wash module counted twice from R7: R11 is 40 pieces of equipment and 207.7 h a week), and re-make its figures.
2. From PR 321, port `audit_mir.py`, `audit_baycam.py` and the scannable QR on the packaging label onto today's code, and run the two audits. Then close PR 320 and PR 321, each with a comment that says where every piece of it went and what was dropped.
3. Carry PR 331's UPS prices into `notes/ups.md` and `ups.py` (it found the GXT5LI-3000 and the PSI5-800; the GXT5LI-1500 is still an estimate), and re-point the README's and ledger's PR 331 links at the merged files.
4. `safety/handoffs.md` still calls PR 489 a "stacked branch (no PR)" in two places.
5. A README section, "What the side studies found", with one paragraph and a link each: PR 410's verdict on whether the vertical lab is worth it; PR 406's floor-space comparison; PR 489's co-location findings; issue 493's equipment utilization; issue 505's fixed-shelf alternative; the twin (PR 427), saying round 6 is not finished.
6. `out/youtube.json`: fill `superseded_by` for every long-form, add the highlights and overviews, and regenerate `out/youtube.md`. The newest public long-form is round 15's; say so wherever the docs say otherwise.
7. The ledger: rows for round 20, PR 385 and the highlights.
8. Round 20's leftovers: run chapter 5's `sb_steel` check and commit the re-run `alloy_workflow_mir.json`.
9. Rewrite this PR's "Open" list from section 4.2 of the plan (PR 327's lid is done; the public long-form line is stale), and link PR 385's prompt log.
10. Close issues 363 to 368 with one line each naming the PR that answered it (369 to 374).
11. End with the list of clips that are still not on today's scene, each with the command that renders it and a measured or estimated time, split into three groups of about equal render time. Part 2 uses that list.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### V2, V3, V4. Round 21, renders: the clips still on old frames, and the new animation

- **Threads and branches:** three new issues (titles below; the text is the issue's body), each on its own branch
  stacked on PR 318's branch, as the safety batch was, so they can run at once. The hand-off workflow can open all
  three from one comment on PR 318. Or post them on PR 318 one after another, without the "Work on your own branch"
  paragraph. **Model:** Opus. **Hours:** 6 each. **After V1**, whose last item sizes the three groups; adjust the
  lists below to it.
- **Uploads:** each clip unlisted. **Supersedes:** the matching clips of rounds 15-16.

**V2.** Issue title: `Vertical lab round 21: ICP-MS on the floor, the scale-up, corrosion`

```text
@claude+opus Vertical lab, round 21 renders, group A.

1. Give the ICP-MS station and the BN coating hood a place on the lab floor (`ICPMS_ON_FLOOR` is False, and the safety README says neither is on the floor plan). Re-render the ICP-MS clip and the scale-up there with the safety props; both still have round 16's frames on a studio floor. Re-render the two corrosion clips, which are still round 15's frames.

Work on your own branch, started from `origin/claude/issue-303-20261103-1736` (reset to it before your first commit), and open a pull request with that branch as its base. Never push to PR 318's branch.

2. Run the collision and prop audits for every clip you render and report the counts.
3. No render survives a runner, and round 19's long-form was 42 parts cut from a YouTube copy. Upload each finished clip unlisted, and also keep the encoded file somewhere the long-form build can fetch it without going through YouTube (a dataset under the lab's Hugging Face account, with `HF_TOKEN`, is what the LPBF videos use); record each file's path and sha256 in the clip's JSON.
4. Update the README's render table and `out/youtube.json` for what you rendered.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each clip from the last round's measured times, and keep it current. Render the clips in order of how stale they are, so that what is finished when time runs out is the most useful part. Push after each finished clip, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy renders at once. End with two lists, done and not done, and for each clip not done the command that renders it.
```

**V3.** Issue title: `Vertical lab round 21: the station tours, and the safety topics with nothing on screen`

```text
@claude+opus Vertical lab, round 21 renders, group B.

1. Re-render the five station tours (tensile tester, gloveboxes, fume hoods, stores, packaging), still round 15's frames, and chapter 5's GIF. Then draw what four safety topics lack on the floor: working at height (the lift bay, gear cabinet and drop zone; it has no prop today), respiratory protection, the chemical hygiene plan's SDS station, and exposure monitoring. Add them to the safety walk, with captions that name each topic.

Work on your own branch, started from `origin/claude/issue-303-20261103-1736` (reset to it before your first commit), and open a pull request with that branch as its base. Never push to PR 318's branch.

2. Run the collision and prop audits for every clip you render and report the counts.
3. No render survives a runner, and round 19's long-form was 42 parts cut from a YouTube copy. Upload each finished clip unlisted, and also keep the encoded file somewhere the long-form build can fetch it without going through YouTube (a dataset under the lab's Hugging Face account, with `HF_TOKEN`, is what the LPBF videos use); record each file's path and sha256 in the clip's JSON.
4. Update the README's render table and `out/youtube.json` for what you rendered.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each clip from the last round's measured times, and keep it current. Render the clips in order of how stale they are, so that what is finished when time runs out is the most useful part. Push after each finished clip, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy renders at once. End with two lists, done and not done, and for each clip not done the command that renders it.
```

**V4.** Issue title: `Vertical lab round 21: 45° bars, the machining cell's route, the funnel, the doser`

```text
@claude+opus Vertical lab, round 21 renders, group C: new animation.

1. PR 328's 45° bars through the wire EDM, in chapter 5. The machining cell's route driven by the MiR, not only swept in plan. The cups' funnel in the charge clip. PR 377's neutral for "ours" everywhere it is still blue or teal. The multi-doser on powder-doser's current version instead of v5; say which commit you took.

Work on your own branch, started from `origin/claude/issue-303-20261103-1736` (reset to it before your first commit), and open a pull request with that branch as its base. Never push to PR 318's branch.

2. Run the collision and prop audits for every clip you render and report the counts.
3. No render survives a runner, and round 19's long-form was 42 parts cut from a YouTube copy. Upload each finished clip unlisted, and also keep the encoded file somewhere the long-form build can fetch it without going through YouTube (a dataset under the lab's Hugging Face account, with `HF_TOKEN`, is what the LPBF videos use); record each file's path and sha256 in the clip's JSON.
4. Update the README's render table and `out/youtube.json` for what you rendered.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each clip from the last round's measured times, and keep it current. Render the clips in order of how stale they are, so that what is finished when time runs out is the most useful part. Push after each finished clip, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy renders at once. End with two lists, done and not done, and for each clip not done the command that renders it.
```

#### V5. Round 21's long-form

- **Thread and branch:** PR 318. **Model:** Opus. **Hours:** 6. **After** V2-V4 are merged into the parent.
- **Uploads:** one, **public, subscribers not notified**. **Supersedes:** IGm5YZ55c0I (round 19) and every earlier
  long-form, of which two are public today: 79FL6mTFSsI (round 15) and G6_1FtXHmKI (round 12).

```text
@claude+opus Round 21, part 3: the long-form. Merge the three render pull requests of this round into this branch (say which are missing and go on without them). Build the long-form from this round's files wherever they exist and say, part by part, which frames are from which round; nothing new should be cut from a YouTube copy if its file was kept. Add a floor-space chapter from PR 406's current cut and a card with PR 410's verdict. Check that every safety topic of the batch is named in a caption. Run the audits, make the contact sheet, and upload it public without notifying subscribers (call `videos().insert` with `notifySubscribers=False`; `upload_video` has no such option) with chapters. Update the README, `out/youtube.json` with what it supersedes, the ledger and this PR's body. List every superseded long-form with its current privacy for the YouTube-admin workflow.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### V6. The org page's GIF (PR 329)

- **Thread and branch:** PR 329, `claude/org-readme-gif-20261106`. **Model:** Opus. **Hours:** 6. **After V1.**
- **Then you:** copy the GIF to `vertical-cloud-lab/.github` as `profile/vertical-lab.gif` (last changed 2025-08-27).

```text
@claude+opus Bring this branch up to PR 318's branch (merge it; take its `repowder/model.py`, with the left hinge and the working latch), re-plan the moves at the rePowder, and re-render the GIF: my 11-13 comment here asked for that and only the notes were merged. Then finish or drop the photorealistic version from my 11-18 comment: 506 of 1,707 frames were path-traced and the GIF was 71.7 MB against the 50 MB the org page allows. Say which of the two GIFs you'd put on the org page, and give me the exact file to copy to the `.github` repo. Budget the full 6 hours up front, keep a checklist current, push after each finished piece (re-mint the token before minute 55 of every hour: `python scripts/refresh_github_app_token.py`), at most two heavy renders at once, push only to this PR's branch, and end with done and not done.
```

#### V7. The prompt log to today (PR 385)

- **Thread and branch:** PR 385, `claude/vertical-lab-prompt-log` (base: main). **Model:** Opus. **Hours:** 1-2.
  **Can start now.** Then you merge it to main.

```text
@claude+opus Re-run `fetch.py` and `build.py` so the log runs to today: it stops at 24 Nov, so rounds 16 to 20, the safety batch, the highlight, the twin's threads and the Dec 5 planning pings are missing, and the cover names round 15 as the latest long-form. Merge main in first. Keep a checklist current, push after each piece, push only to this PR's branch, and end with done and not done.
```

#### V8. The highlight and the overview from round 21

- **Thread and branch:** PR 318 (V1 merges PR 390's scripts into it), after V5. **Model:** Opus. **Hours:** 4-6.
- **Uploads:** two, **public, not notified**. **Supersedes:** b3kamYpyCpo (public), q08kX-WFmWQ, RR4JHfYZnk0,
  lnpVq8JvnJM, Br2IlDjcysY, Wv_pjhXhscs, -TYKu-9WcVo.

```text
@claude+opus Recut the highlight and the one-minute overview from round 21's long-form (the 3:46 highlight is still cut from round 18's). Use the shot map in `safety/handoffs.md`, check every shot's time against the new video, and upload both public without notifying subscribers (`notifySubscribers=False`). Put both IDs in the README and `out/youtube.json`, and list what they supersede with current privacy for the YouTube-admin workflow. Budget the time up front, keep a checklist current, push after each finished piece (re-mint the token before minute 55 of every hour: `python scripts/refresh_github_app_token.py`), push only to this PR's branch, and end with done and not done.
```

---

## 5. The LPBF videos in byu-vcl (issue 444)

Stack: main ← 448 ← {449, 450 ← 451 ← 488}. PR 488's head
([`2b75357`](https://github.com/vertical-cloud-lab/byu-vcl/commit/2b75357), 2026-12-03) contains every other head.
Two corrections to the request's wording: "4a" and "4b" are the two halves of video 4 (they have existed since PR
448), and the 12-03 drafts are flat-shaded stage-1 renders, not Blender. The 11-30 uploads are stage-1 renders too.
No video has been rendered in Blender.

### 5.1 Status

| Thread | What it delivered | State |
|---|---|---|
| [444](https://github.com/vertical-cloud-lab/byu-vcl/issues/444) | The request and every report up to the Unreal pass | open; nothing on it points to the 12-03 rework |
| [448](https://github.com/vertical-cloud-lab/byu-vcl/pull/448) | Stage-1 scripts, printer on the island. QySOu-Z70ek (1), OL2TOwaDejM (2), ULbN35bGddI (3), 4GhzTzKucJ8 (4) | open; 2-4 superseded by 451's |
| [449](https://github.com/vertical-cloud-lab/byu-vcl/pull/449) | Video 1's labels. UOckkXVEs0Q | open; inside 488 |
| [450](https://github.com/vertical-cloud-lab/byu-vcl/pull/450) | The Unreal tooling and the enclosure layout | open; inside 488 |
| [451](https://github.com/vertical-cloud-lab/byu-vcl/pull/451) | Videos 2-4 inside the enclosure. l5EZh3lH9eE (2), 5DeY5Aw2YLs (3), tAYo-XzkM8I (4) | open; inside 488 |
| [488](https://github.com/vertical-cloud-lab/byu-vcl/pull/488) | 12-01: the Unreal render of all eleven scenes: wp_GlFkqbk0 (1), BnfyI0YvbG4 (1, labelled), L1aFSqDeqPw (2), khfDIKXM-Ro (3), 1sH-XdKgwCQ (4); us9LYOtRNdk and tdc-mV19k20 are dark first renders. 12-03: video 4 reworked, **stage 1 only** | open; title and body describe only the Unreal pass |

All of these are unlisted (first-hand, API). The sources they pin are stale: PR 318 at `0425020` (142 commits
behind), PR 441 at `afa65c6` (64 behind; 441 has since redrawn the enclosure), DAL PR 266 at `7a92220` (3 behind, no
CAD change missing; none of DAL 281, 294 or 270 is in it).

### 5.2 Your 2026-12-03 review, point by point

[The review](https://github.com/vertical-cloud-lab/byu-vcl/pull/488#issuecomment-7373873181);
[the reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/488#issuecomment-7373895780) (seven commits, `9f6126d`
to `2b75357`). "Draft" = in the stage-1 scripts and two 640x360 contact sheets
(`lpbf-videos/previews/video4a_v2_contact.jpg`, `video4b_v2_contact.jpg`): not at 1080p, not in Unreal, not uploaded.

| # | You said | What changed | Status |
|---|---|---|---|
| 1 | Interferences; a physics engine or collision checks | Every arm move in 4a and 4b checked mesh against mesh with PR 318's audit. 4a: 1 colliding frame of 11,573. **4b: 213 of 6,441 (7.1 s) still collide.** No physics engine. Videos 1-3 not audited | Partly; draft |
| 2 | The cups are aluminium cups, dosed, then plugged | Four Al cups dosed, topped up, plugged, pressed, weighed (`chargeflow.py`) | Draft |
| 3 | The multi-doser inside the enclosure | Moved inside, on assumed positions. **Videos 2 and 3 still show it outside** | Draft, video 4 only |
| 4-5 | The atomizer's automation; the lid moving on its own | The arm unlatches and lifts the lid, pulls the pin, tong-loads four cups (`furnace.py`); 0 of 4,370 frames collide | Draft |
| 6 | Removing the collection cup | A lift under the container (invented hardware) takes the weight; the arm opens the clamp. The valve isn't shown shut and no clean container goes back on | Draft, on assumed hardware |
| 7 | The powder dosing didn't render | The stream is now a mesh column; not cooked or rendered in Unreal since | Fixed in source, unverified |
| 8 | The atomizer model with cameras and screens | PR 318's `atom_cams` on the rePowder | Draft, video 4 only |
| 9 | "the automation of loading the plate" | The reply shows the printer's build plate, which the first cut already had. The sentence is in your atomizer paragraph, and PR 318 has `atom_plate.py` (the atomizing plate swapped by the arm), never imported | **Probably missed** (7.3) |
| 10 | Cleaning the atomizer chamber | Not shown: the chamber door faces the heat exchanger with about 144 mm between them, so no arm reaches in | **Not addressed** |
| 11 | "etc." | None of PR 318's other atomizer steps (brush, vacuum, BN coat, sleeve, reel) is imported | **Not addressed** |
| 12 | The vacuuming was unclear | The vacuum wand is gone from 4b | Draft |
| 13 | A brush, to cut cross-contamination | A blank build plate with a carbon-fibre bristle pad sweeps the floor into the overflow trough; one pad per alloy, a new jar every run (`brush.py`). It can't reach the last 8-15 mm beside the parked blade; "that strip is drawn swept too" | Draft |
| 14 | "That might warrant a modification of the LPBF system itself." | Drawn in byu-vcl only: the overflow slot widened from 114 mm to the floor's full 180 mm. **Nothing in DAL** | **Not carried to DAL** (D2) |

Also unanswered: "Video models. Use them as a polishing pass" ([issue 444, 11-30](https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7278630864)),
never done and not planned here, since Higgsfield is cancelled; and three questions the runs put to you (7.3).

**What a GPU render needs** (from `lpbf-videos/unreal/README.md` and the thread): the bundles for 4a and 4b re-cooked
and `look.json`'s fill-light keys remade; Unreal 5.8.4 (a 37 GiB download, 72 GB unpacked), which Epic only lets a
person sign in for (a pre-signed link from your own computer, good for under an hour); a Linux box with an NVIDIA card
and Vulkan (`box/*.sh` is plain bash; only `unreal/runner/` and `box/AGENT.md` are tied to Higgsfield). The first
render took 75 minutes of rendering inside about 4.2 GPU-hours of rental on an RTX PRO 6000; the new video 4 is about
twice as long, so it is roughly that again. There is also a Blender Cycles route in code
(`lpbf-videos/blender/render_record.py`) that needs no Epic account; it has only ever rendered test frames on a CPU.

### 5.3 Work items

#### L1. Finish the review in stage 1 (no GPU)

- **Thread and branch:** PR 488, `claude/issue-444-20261201-0539`. **Model:** Opus. **Hours:** 6. **Can start now.**
- **Uploads:** stage-1 previews, **unlisted**. **Supersedes:** nothing yet (the Unreal cuts stay until L2).

```text
@claude+opus Finish my 12-03 review in stage 1. No GPU is rented in this run.

1. Video 4b still has 213 colliding frames (7.1 s) and 4a has one: get both to zero, or list each frame that is left and why. Audit videos 1 to 3 the same way; they were never audited.
2. "The automation of loading the plate" was about the atomizer: add the atomizing plate's swap by the arm from PR 318 (`atom_plate.py`), and keep the printer's build plate.
3. The cleaning of the atomizer's chamber, and the "etc.": bring in PR 318's steps (brush, vacuum, BN coat, sleeve, reel) in the order a run really needs them. You said no arm reaches the chamber door, 144 mm from the heat exchanger: move what has to move in the enclosure so it does, following PR 318's turnaround layout, and say what you moved.
4. The collection cup: show the valve shut before the container comes off and a clean container going back on. The lift under it is invented: say so in the notes, and draw digital-alloy-lab PR 331's cup if it fits.
5. Videos 2 and 3 with the doser inside the enclosure, so all four match.
6. Bump the pins: PR 318 (142 commits behind), PR 441 (64 behind, and it has redrawn the enclosure), digital-alloy-lab PR 266 (video 1's pacing is keyed to line numbers there, so check it).
7. Fix 4a's weak shot near 250 s.
8. Render all four at 1080p30 in stage 1, run `check_text.py`, and upload them unlisted as previews. Commit the contact sheets.
9. Cook, check and pack every scene's bundle to the dataset so that the GPU step is render-only, and write the exact commands and the expected GPU time in the README.
10. Update this PR's title and body, and post one summary on issue 444.

The brush and the widened trough stay as you drew them for now; digital-alloy-lab PR 266 will settle the printer's side, and the GPU render waits for that.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### L2. The GPU render

- **Thread and branch:** PR 488. **Model:** Opus. **Hours:** 4-6. **After** L1, D2 (so the trough is DAL's), and
  7.3: a box, a go-ahead, and for Unreal a fresh engine link.
- **Uploads:** the four videos (and video 1 labelled), **public, not notified**. **Supersedes:** wp_GlFkqbk0,
  BnfyI0YvbG4, L1aFSqDeqPw, us9LYOtRNdk, khfDIKXM-Ro, 1sH-XdKgwCQ, tdc-mV19k20, and the eight stage-1 uploads of
  11-30.

```text
@claude+opus The GPU render of the four LPBF videos. The box: [how to reach it]. Renderer: [Unreal, engine link: ... / Blender Cycles]. Spend limit: [hours].

First re-pin digital-alloy-lab PR 266 to its current head and draw the brush and the overflow from its model, not from `brush.py`'s own trough; re-cook the scenes that changed. Then render with `box/chain.sh` (remake the fill-light keys for 4a and 4b from a first render), check every video against its stage-1 preview frame by frame for missing parts (the powder stream did not render last time), and upload them public without notifying subscribers (`notifySubscribers=False`). Stop the box when you finish and say how long it ran. List every upload these replace, with current privacy, for the YouTube-admin workflow.

Budget the time up front against the spend limit, keep a checklist current, push after each finished video (re-mint the token before minute 55 of every hour: `python scripts/refresh_github_app_token.py`), push only to this PR's branch, and end with done and not done.
```

---

## 6. The desktop LPBF system in DAL (issue 260, PR 266)

Parent: DAL `claude/issue-260-20261113-2332` @ `61c286c` (2026-11-30), base main, 650 commits, no commit or comment
since. **In DAL a bot's comment starts nothing, so a person posts every ping there**, and DAL has no hand-off
workflow.

### 6.1 Status

| Thread | Branch @ head | What it changes on the printer | In 266's design / BOM / animation? |
|---|---|---|---|
| [DAL 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) | as above | The machine: CadQuery model (`cad/lpbf_low.py`), 64-line BOM ($76,339-161,155), analyses, build animation v1-v4 (v4 = X_4BOucR8GU, public), robot-build studies | It is the parent. Its PR body is still the 11-13 first pass ("39-line BOM"); the README's status stops at round 6 and prints an older BOM total; **there are no shop drawings** (no PDF or DXF in the tree); the committed `build.mp4` is still v3.1 |
| [DAL 281](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281) monitoring (draft) | `claude/issue-260-monitoring-20261125` @ `6d1a786`; 140 ahead, 312 behind | Ports and windows cut in the chamber and lid, guard vents and fans, a bulkhead, an acoustic sensor in the rod end, a beam trap. BOM: line T4 added ($9,881-13,365), T5 as an option; total **$85,843-174,142** | **No** to all three. It edits 32 shared files; `lpbf_low.py` and `README.md` changed on both sides |
| [DAL 270](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/270) used parts | `claude/issue-260-used-resale-20261119` @ `7a33b5f`; not mergeable (README) | No geometry: used sources for the laser, scan head, scan card and lens | By reference only: 266's `cost-scenarios.md` cites files that aren't on 266; the used scenario predates the 11-22 BOM audit; listings are 16 days old; **no new-or-used decision is recorded** |
| [DAL 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294) fast track | `claude/desktop-lpbf-fast-track` @ `555a01d`; mergeable | A **second machine** (purge box, three steps, $30.6k-49.8k), which says 266's design can't reach six weeks | No, and it isn't meant to be. Its video (kdaj7jzdJyI, public) is on its round-1 model; four parts aren't drawn. **No choice between the two machines is recorded** |
| [DAL 249](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249) keyhole models | `claude/issue-235-keyhole-open-alternatives` @ `cc25b6f`, a different stack | Nothing physical: process-window models | Nothing to fold. Neither 266 nor 281 cites it; a pointer from 266's process notes is enough |
| [DAL 302](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/302), [331](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331) collection cup | 331 @ `9455fd0` (12-05) contains 302 | The **atomizer's** cup, redesigned to a student's 12-04 measurements | Nothing on the printer. One gap: 266 says the reservoirs are "filled in the glovebox, or by the automated powder line", and no transfer from the cup's pot to a reservoir is defined. 302 is superseded by 331 |
| Brush-based recovery ([your review](https://github.com/vertical-cloud-lab/byu-vcl/pull/488#issuecomment-7373873181)) | none | See 6.2 | **No DAL thread covers it** |

Also open on 266 by its own account: round 6's "Decisions for Sterling" (7.4), the README's four questions (7.4),
23 hand operations that fail on the M50 module, three robot steps (F35, F39, F18's first screw), and the narration
asked for on [DAL 260, 11-19](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025709787),
whose run was cancelled. One constraint to carry into the fold:
[DAL 305](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/305#issuecomment-7286374112) notes that the
design "already has a co-axial photodiode. Adding closed-loop control would make it 2B910 hardware", so monitoring
stays open-loop unless you decide otherwise.

### 6.2 What a brush touches in 266's design

- **The overflow.** A 104 mm slot, a funnel block whose pocket slopes 13°, and a KF-40 cup of about 104 cm³ on a
  toggle clamp the robot can't open yet. `hot-swap.md` already says "**Not solved: the funnel can't drain the slot's
  back end by gravity**", lists a "slot-length overflow bin instead of a round jar" among its options, and ends
  "Decide before the funnel block is machined." The brush and the unsolved drain are one decision.
- **The recoater.** BOM line M5 already lists a carbon-fibre brush blade cartridge (for spreading); cartridges are
  robot-swappable on two dowels.
- **The chamber.** A flat blade path, 5 mm coves, six lift-out liners kept per alloy family.
- **The vacuum it replaces or follows.** The robot's chamber-vacuum job "misses one strip" under the dose chute.
- **byu-vcl's draft** (`lpbf-videos/lpbfvid/brush.py`): a blank build plate carrying a 12 mm bristle pad, one pad per
  alloy, the slot widened to the floor's full 180 mm; it can't reach the last 8-15 mm beside the parked blade.

### 6.3 Work items

#### D1. Fold monitoring and used parts into 266; bring its documents to today

- **Thread and branch:** DAL PR 266, `claude/issue-260-20261113-2332`. **Model:** Fable (two branches that both
  changed the model and the BOM; judgment). **Hours:** 6. **Can start now. You post it.**
- **Folds in:** DAL 281, DAL 270. **Uploads:** none.

```text
@claude+fable Fold the satellites into this PR. No new design and no video in this run.

1. Merge PR 281 (in-situ monitoring) into this branch. `cad/lpbf_low.py` and `README.md` changed on both sides; 30 more shared files changed on 281 only. Rebuild the model, re-run the interference checks and every audit, and say what moved.
2. One BOM: 281's lines T4 and T5 in `bom.csv`, the side lists agreeing with it, one total, and the README's §6 and `completeness-audit.md` saying the same number.
3. Issue 305: this design has a co-axial photodiode, and closed-loop control would make it controlled hardware. Say in the README that monitoring is open-loop and why.
4. Bring PR 270's `sourcing/` in (this branch's `cost-scenarios.md` cites files that are only there), re-read the listings (they are 16 days old), and recompute the used and cheaper-parts scenarios on today's BOM.
5. PR 249's keyhole models: a pointer from the process-window notes. PR 294 (the fast track) is a second machine: don't merge it; add one paragraph on how the two relate.
6. The collection cup (PR 331) is the atomizer's, but nothing here says how powder gets from its pot into a reservoir: write that step down as a gap for the next run.
7. Bring the README's status block to today (it stops at round 6), rewrite this PR's body (it is still the first pass of 11-13), and collect every open decision for me in one list: round 6's seven, the README's four, new or used laser, and which machine is built first.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### D2. Brush-based powder recovery and the overflow

- **Thread and branch:** DAL PR 266, same branch. **Model:** Fable. **Hours:** 6. **After D1** (both edit the model).
  **You post it.** **Uploads:** none.

```text
@claude+fable Powder recovery by brush, and the overflow it sweeps into. From my review of the LPBF videos in byu-vcl (PR 488, 2026-12-03): "There's probably a better way to collect the leftover powder that reduces cross-contamination. In particular, using a brush of some kind. That might warrant a modification of the LPBF system itself."

byu-vcl drew one answer for its video (`lpbf-videos/lpbfvid/brush.py` on that PR's branch): a blank build plate carrying a 12 mm carbon-fibre bristle pad, one pad per alloy, sweeping into an overflow slot widened from 114 mm to the floor's full 180 mm. It can't reach the last 8 to 15 mm beside the parked blade. Treat it as one candidate.

1. Compare at least three ways to do it (that one; a brush cartridge on the recoater, since line M5 already has a brush blade; a separate wiper), by powder left behind, carry-over between alloys, what the robot has to do, and what has to be machined. Estimate carry-over in milligrams with the method stated.
2. Decide the overflow with it: `hot-swap.md` says the funnel can't drain the slot's back end by gravity and lists a slot-length bin as an option, "before the funnel block is machined". Include the jar's clamp, which the robot can't open.
3. Draw the choice in `cad/lpbf_low.py`, re-run the interference checks, the spreading and robot-reach checks it touches, and the mass balance.
4. Update the BOM, `modules.md`, `operations.md`, `robot-ops.md` and `requirements-later.md`: say what the vacuum is still for, and close the strip under the dose chute that it misses.
5. Define the step from the atomizer's collection cup (PR 331) to this printer's reservoirs.
6. End with the commit byu-vcl's videos should pin, and what changed in the model's part names.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### D3. Drawings and build animation v5

- **Thread and branch:** DAL PR 266, same branch. **Model:** Opus. **Hours:** 6. **After D2. You post it.**
- **Uploads:** one, **public, not notified** (DAL's standing rule for a major change). **Supersedes:** X_4BOucR8GU
  (v4), and v1-v3.1, of which three are still public.

```text
@claude+opus Two things the design still lacks after the fold and the brush work: drawings and an animation that match it.

1. Shop drawings for every machined part (there is no PDF or DXF in the tree): dimensioned views, tolerances where the analyses need them, material and finish, one sheet per part, plus an assembly sheet with the BOM balloons. Start with the parts the brush work changed and the chamber.
2. Build animation v5 with `render_build.py` at 4K: the monitoring ports and parts, the brush and the new overflow, and the collection-cup-to-reservoir step. Keep v4's nine chapters and add what is new. Replace the committed `build.mp4` and GIFs, which are still v3.1.
3. Upload it public without notifying subscribers, and list the earlier versions with their current privacy for the YouTube-admin workflow.
4. Update `build-sequence.md` and the project page's desktop-LPBF section.

Budget the full 6 hours up front: write the plan as a checklist in your tracking comment before you start, with a time for each piece, and keep it current. Push after each finished piece, and re-mint the GitHub token before minute 55 of every hour (`python scripts/refresh_github_app_token.py`). At most two heavy jobs at once. Push only to this PR's branch. End with two lists, done and not done, and for each thing not done the command or step that resumes it.
```

#### D4. The fast track's leftovers (only if you still want that machine)

- **Thread and branch:** DAL PR 294, `claude/desktop-lpbf-fast-track`. **Model:** Opus. **Hours:** 6. **Any time; its
  own branch. You post it.** **Uploads:** one, unlisted. **Supersedes:** kdaj7jzdJyI once you make the new one public.

```text
@claude+opus Finish what your 11-28 comment here left: the video is still on the round-1 model, the foot plates, the FT-1V brace, the door clamps and the vent aren't drawn, and nothing was timed. Merge this PR's base in first (it has moved), re-render the video on the current model, upload it unlisted, and say what in FT-1 would carry over to PR 266's machine. Budget the full 6 hours up front, keep a checklist current, push after each finished piece (re-mint the token before minute 55 of every hour: `python scripts/refresh_github_app_token.py`), at most two heavy jobs at once, push only to this PR's branch, and end with done and not done.
```

---

## 7. What needs you

### 7.1 The twin

1. **Dispatch the waves** after T2 (Actions, "twin round 6 slices"), or commit T2's chaining version of the workflow
   to `.github/workflows/` so they dispatch themselves. Only a person can do either: a Claude run has `actions: read`
   and the App can't write under `.github/workflows/`.
2. **Before T2, three decisions** (T1 ends by asking for them):
   - The used-equipment rule. Today the twin buys used only to save 14 days or more and never looks at price, so two
     stations go used. The [11-28 answer](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7244380497)
     proposed a "value" rule. I'd take it as the final grid's default: the standard is used equipment from real
     listings, and it changes the engine, so it has to land before the plans are cut.
   - Which Dec 4 switches are on for the final grid. I'd turn all of them on and keep tier 1's rows as "before".
   - The copper spend (section 3.1's table), once T1 has said what bounds it. If nothing physical does, "unlimited"
     needs a physical bound (DED hours, people, stock), not a money one.
3. **How much of the grid.** On the final engine it is all 1,392 runs again: at tier 1's measured cost, one to two
   weeks of waves. T2 will say which arms it would run on 12 seeds first.
4. **eBay.** Issue 424's eBay listings (active and sold) were refused from the runner. A lab Pi's home connection is
   the documented route for sites that block datacenters; whether to use it for this is yours to say.
5. **"Two versions"** from the meeting (the lab as you would build it, and the one buildable with what is at hand):
   the transcript doesn't say enough to plan from. Tell T2 if it should be an arm.
6. **T6's go.** Watch T5's preview; T6 is the upload that notifies subscribers.
7. **97BZNOI5V1w** (round 3b, public) changes seed at day 119 and issue 425 says it shouldn't be used. Hide it now,
   or with the other two public twin videos when T6's is up? I'd wait for T6 unless the seed change bothers you.

### 7.2 The vertical lab

1. **PR 376's names**: still waiting for your decision.
2. **Three of each instrument and a third Shuttle; the 50 ft array** (side branch `claude/issue-303-20261103-1726`):
   in round 21, or parked? Neither is in a work item above.
3. **Round 20's two questions**: the gallery's staff door priced at the glass rate, and whether $45-80/ft² is too
   high ([the reply](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7361419827)).
4. **PR 320's cutaways** (H2D, A1 mini, multi-doser): still wanted? V1 closes 320 and 321 as written.
5. **Issues 493, 504 and 505** each have a finished branch and no PR. Open them (each reply offered the link) or
   leave them.
6. **The org page**: copy V6's GIF into `vertical-cloud-lab/.github`.
7. **Merges to main**: PR 385 after V7; PR 344 then 489 when the facility search is where you want it; PR 441; PR
   491; PR 498. PR 498 deletes `.claude/skills/higgsfield/SKILL.md` and `scripts/hf.sh`, which the LPBF stack edits,
   so whichever of the two lands second conflicts. PR 318 itself, and with it the twin chain, is section 7.6.

### 7.3 The LPBF videos

1. **A GPU, and how a run reaches it.** Three ways: (a) you rent a Linux box with an NVIDIA card and add its SSH key
   as a secret (that also needs a line in `claude.yml`'s `env:`, which is your commit); (b) you run the four commands
   in `lpbf-videos/unreal/README.md` on the box yourself and a run does everything before and after; (c) Blender
   Cycles on the same box, which needs no Epic account but has never rendered more than test frames.
2. **For Unreal: the engine link**, made from your own computer in the hour the run needs it. Epic's sign-in fails
   from a datacenter even with a person solving the puzzle.
3. **Higgsfield.** You said not to plan on it, and I haven't. For the record: the thread put the balance at 738
   credits on 12-01 and a full re-render at about 160 (about twice that now that video 4 is twice as long). I didn't
   check whether those credits or the rented disk still exist.
4. **Point 9 of your review**: L1 adds the atomizing plate's swap and keeps the build plate. Say if you meant only
   one.
5. **The dataset's `unreal/island-layout/` folder**: a run asked whether to delete it; no answer yet.
6. **"Video models as a polishing pass"** (11-30): dropped with Higgsfield unless you say otherwise.
7. **Merging**: PR 488's head contains 448-451, so merging it into main closes all five.

### 7.4 The desktop LPBF system (DAL)

1. **Post every DAL ping yourself.** A bot's comment starts nothing there.
2. **Which machine is built first**: PR 266's, or the fast track (DAL 294)? D4 only makes sense if the fast track is
   still wanted.
3. **New or used** laser and scan head (DAL 270).
4. **Round 6's seven decisions** (`desktop-lpbf/followup-checks.md`): the LED bar outside the chamber; the upper inlet
   slot's feed and a larger blower; how the funnel drains the slot's back end (D2 answers this one with the brush);
   the jar's toggle clamp; door hinge or latches; the gland plate; S25's handle.
5. **The README's four**: is a PRC laser acceptable; which plate size the coupons need (the kickoff transcript on
   [DAL 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962) says a small
   plate rules out tensile tests in an accepted form); the LSO and EHS contacts; the go/no-go week.
6. **Monitoring stays open-loop** (the export-control note on DAL 305): confirm.
7. **Merge DAL 331 and close DAL 302**, which it supersedes.
8. **Narration** for the build animation (asked on DAL 260 on 11-19; that run was cancelled): still wanted for v5?

### 7.5 YouTube

1. **Y1, the privacy pass** (section 8.2): only the YouTube-admin workflow can change a video's privacy, and each of
   its runs waits for your approval. No run of it has succeeded since 2026-10-15.
2. **Round 15's long-form** (79FL6mTFSsI) is the newest public one and went out with a notification. I'd leave it up
   until round 21's is public.
3. **The public highlight** is still the 11-28 edition (b3kamYpyCpo); its two successors are unlisted. V8 replaces
   it; if you'd rather not wait, Y1 can make q08kX-WFmWQ public and b3kamYpyCpo private today.
4. **`youtube/yt_service.py` has no way to say "don't notify"**, and YouTube's default is to notify. Every ping above
   therefore spells out the API call. A two-line PR to main adding a `notify` argument would make that the default
   path; say if you want it and which thread to put it on.

### 7.6 Merging the chains, at the end

- **The twin** is one line of stacked PRs: 393 (base: PR 318's branch) ← 394 ← 400 ← 405 ← 427, with 397, 426 and 429
  already inside a later branch, and 403, 406, 410 and 428 hanging off 3b and round 5. Once T3 is in, re-pointing PR
  427's base at PR 318's branch and merging it marks 393, 394, 397, 400, 405 and 429 merged in one step. The video's
  PR (T4) then merges into the same branch, which takes 426 and 428 with it; 403, 406 and 410 merge after V0c-d.
- **PR 318 into main** is the last step, after V5, and it carries all of the above.
- **The LPBF stack** merges into main on its own (7.3.7); **DAL 266** on its own after D3.

---

## 8. YouTube

Status read from the channel through the API at 17:05 UTC on 2026-12-05 (first-hand). 597 uploads on the channel: 129
public, 353 unlisted, 115 private.

### 8.1 What is up, and what replaces it

**Vertical lab, long-form (PR 318)**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 12-01 | [IGm5YZ55c0I](https://www.youtube.com/watch?v=IGm5YZ55c0I) | unlisted | 1:32:56 | round 19: **current** | V5 |
| 12-01 | ivSOQAFFWHM, NZ3JGQmEdEU | unlisted | 1:32:53 | round 18 (two uploads) | round 19 |
| 12-01 | 9H5qam-p6tA, cZq1quLN-gE | unlisted | 1:32:42 | round 17 (two uploads) | round 19 |
| 11-26 | YWbplBXPC84 | unlisted | 1:31:06 | round 16 | round 19 |
| 11-24 | [79FL6mTFSsI](https://www.youtube.com/watch?v=79FL6mTFSsI) | **public** | 1:28:56 | round 15: **the newest public long-form** | V5 |
| 11-20 | ySiuvP9C190 | unlisted | 1:17:18 | round 13 | round 15 |
| 11-20 | G6_1FtXHmKI | **public** | 1:19:16 | round 12 | round 15 |
| 11-04 to 11-14 | Dvtc3h4ZSkw, aW5YoxPi0pM, Y1cB7xoOZ_4, gBCTmjrows8, myUrMHN7VBA, c-xBEmRLq5k | unlisted | 35 min to 1:01 | rounds 11, 10, 9, 8, 7 and the first long-form | round 12 |
| 11-19 | 60cEq9odW8s | unlisted | 16:32 | PR 353's atomizer reel; its clips are in the long-form | (keep) |
| 11-24 | jTdoFmL5oy8 | unlisted | 2:00 | the large-facility draft render; not on PR 318's branch | (your call) |

Plus 109 short clips from 10-25 to 11-19 (108 unlisted, 1 private): the per-clip uploads the README's render tables
link. I'd leave them as they are.

**Vertical lab, highlights and overviews**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 12-01 | [q08kX-WFmWQ](https://www.youtube.com/watch?v=q08kX-WFmWQ) | unlisted | 3:46 | PR 390's highlight, cut from round 18: current | V8 |
| 12-02 | [RR4JHfYZnk0](https://www.youtube.com/watch?v=RR4JHfYZnk0) | unlisted | 1:21 | the overview, cut from round 19: current | V8 |
| 11-28 | [b3kamYpyCpo](https://www.youtube.com/watch?v=b3kamYpyCpo) | **public** | 3:38 | November's highlight: **still the public one** | q08kX-WFmWQ |
| 11-25 | lnpVq8JvnJM, Br2IlDjcysY | unlisted | 2:42, 2:49 | the first highlight (round 15), two cuts | b3kamYpyCpo |
| 11-30 | Wv_pjhXhscs, -TYKu-9WcVo | unlisted | 1:14 | the first overview, two uploads | RR4JHfYZnk0 |
| 12-05 | [-dwLhk5w7_0](https://www.youtube.com/watch?v=-dwLhk5w7_0) | **public** | 3:24 | "Fixed Shelves, Moving Robots" (issue 505): current | |
| 12-03 | [d2KUxwjWkuE](https://www.youtube.com/watch?v=d2KUxwjWkuE) | **public** | 8:32 | "From grams to production" (made on DAL PR 321): current | |

**Digital twin**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 11-27 | [Ty6njW-GF74](https://www.youtube.com/watch?v=Ty6njW-GF74) | unlisted | 19:55 | round 5's preview: **the newest twin video** | T5, then T6 |
| 11-27 | 4bAAygzrX10 | unlisted | 4:49 | the function-network preview (PR 403) | T6 |
| 11-27 | [97BZNOI5V1w](https://www.youtube.com/watch?v=97BZNOI5V1w) | **public** | 15:43 | round 3b: **the newest public twin video** (one year, money capped, changes seed at day 119) | T6 |
| 11-26 | 7DjfEBGe4Jw | **public** | 14:19 | round 3 | 97BZNOI5V1w |
| 11-26 | Pz7hxqfODmE | **public** | 11:41 | round 2 | 7DjfEBGe4Jw |
| 11-26 | s854ahFNihU, tX8Ik8oKnhk, xoRI1OaA81k, FR3Fl1onJU0 | unlisted | 1:00 to 12:51 | round 2's narrated and animated cuts and two 60 s previews | round 3 |

**Floor space (PR 406)**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 12-01 | [s4WpdMcxdis](https://www.youtube.com/watch?v=s4WpdMcxdis) | unlisted | 2:10 | four labs, narrated: current | (a chapter of V5) |
| 12-01 | q-FbOyCOH5g | unlisted | 2:10 | the silent cut: current | |
| 12-01 | _3i0YrG4JXQ, XFzvSJ7Flh8 | unlisted | 2:10, 2:19 | an earlier upload; the preview with the old narration | s4WpdMcxdis |
| 11-27 to 11-30 | 48jN5vFpz6w, GzBlGIG0HOI, RCcNL1mthBE, RUXoZQPodyU | unlisted | about 2 min | earlier cuts and previews | s4WpdMcxdis |

**LPBF videos (issue 444)**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 12-01 | wp_GlFkqbk0, BnfyI0YvbG4 | unlisted | 2:02 | video 1, Unreal: plain and labelled: current | L2 |
| 12-01 | L1aFSqDeqPw | unlisted | 1:59 | video 2, Unreal: current, **doser still outside the enclosure** | L2 |
| 12-01 | khfDIKXM-Ro | unlisted | 1:39 | video 3, Unreal: current, **doser still outside** | L2 |
| 12-01 | 1sH-XdKgwCQ | unlisted | 5:11 | video 4, Unreal: current, **predates the 12-03 review** | L2 |
| 12-01 | us9LYOtRNdk, tdc-mV19k20 | unlisted | 1:59, 5:11 | videos 2 and 4, dark first renders | the two above |
| 11-30 | QySOu-Z70ek, UOckkXVEs0Q | unlisted | 2:02 | video 1, stage 1: plain and labelled | L1's previews |
| 11-30 | l5EZh3lH9eE, 5DeY5Aw2YLs, tAYo-XzkM8I | unlisted | 1:59, 1:39, 5:11 | videos 2-4, stage 1, in the enclosure | L1's previews |
| 11-30 | OL2TOwaDejM, ULbN35bGddI, 4GhzTzKucJ8 | unlisted | 1:48, 1:22, 5:09 | videos 2-4, stage 1, on the island | the row above |

Nothing was uploaded for this project after 12-01: the 12-03 drafts of video 4 are not on YouTube.

**Desktop LPBF (DAL PR 266 and 294)**

| Uploaded | Video | Status | Length | What it is | Replaced by |
|---|---|---|---|---|---|
| 11-30 | [X_4BOucR8GU](https://www.youtube.com/watch?v=X_4BOucR8GU) | **public** | 2:54 | build animation v4: current | D3 |
| 11-27 | lZLwp2oRw0w | unlisted | 3:25 | v3.1 | v4 |
| 11-19 to 11-25 | 54KqThbeVOg, 13vLrdFv0to, ZGwjNoBWEmw | **public** | 2:32 to 3:25 | v3, v2, v1 | v4 |
| 11-27 | [s2SrsYvCxkE](https://www.youtube.com/watch?v=s2SrsYvCxkE) | **public** | 40:09 | the two-arm build study, round 10: current | |
| 11-27 | B9k2RO6CxCM | **public** | 40:57 | the same study, round 9 | s2SrsYvCxkE |
| 11-27 | [kdaj7jzdJyI](https://www.youtube.com/watch?v=kdaj7jzdJyI) | **public** | 5:52 | the fast track, on its round-1 model | D4 |

### 8.2 Y1. The privacy pass

The upload token every run has can't change a video's privacy, so nothing above has been hidden. Post the text below
with the YouTube-admin workflow's handle in front of it. It sets 37 videos private and deletes nothing. Run it again
with the lists that V5, V8, T6, L2 and D3 end with.

```text
Set these videos to private. Don't delete anything, and don't touch any video not listed. Before each change, read the video's title and current privacy and skip it with a note if it is already private or its title doesn't match the group; afterwards list every ID with its old and new privacy.

Vertical-lab long-forms replaced by a later round: ivSOQAFFWHM, NZ3JGQmEdEU, 9H5qam-p6tA, cZq1quLN-gE, YWbplBXPC84, ySiuvP9C190, G6_1FtXHmKI, Dvtc3h4ZSkw, aW5YoxPi0pM, Y1cB7xoOZ_4, gBCTmjrows8, myUrMHN7VBA, c-xBEmRLq5k.
Vertical-lab highlights and overviews replaced: -TYKu-9WcVo, Wv_pjhXhscs, lnpVq8JvnJM, Br2IlDjcysY.
Twin, round 2's extra cuts and previews: s854ahFNihU, tX8Ik8oKnhk, xoRI1OaA81k, FR3Fl1onJU0.
Floor space, earlier cuts: _3i0YrG4JXQ, XFzvSJ7Flh8, 48jN5vFpz6w, GzBlGIG0HOI, RCcNL1mthBE, RUXoZQPodyU.
LPBF videos, dark first renders and the island layout: us9LYOtRNdk, tdc-mV19k20, OL2TOwaDejM, ULbN35bGddI, 4GhzTzKucJ8.
Desktop LPBF, earlier versions: lZLwp2oRw0w, 54KqThbeVOg, 13vLrdFv0to, ZGwjNoBWEmw, B9k2RO6CxCM.
```

Left public on purpose until its replacement is public: 79FL6mTFSsI (round 15's long-form), b3kamYpyCpo (the
highlight), 97BZNOI5V1w, 7DjfEBGe4Jw and Pz7hxqfODmE (the twin), X_4BOucR8GU (build animation v4). G6_1FtXHmKI and
the four DAL videos in the list are public today, so hiding them will break any outside link to them.

---

## 9. What I couldn't check, and why

- **No video was watched.** A runner can't play YouTube (the player refuses datacenter addresses), and this run was
  told not to change renders. Every statement about what a video shows comes from its committed script, captions,
  renderer code or contact sheet. Your two YouTube comments were read from the staged transcript, not from YouTube.
- **Round 6's numbers are raw.** The spend table in 3.1 is my own tabulation of 192 rows; row 16 of 3.3 uses round
  5's targets and plain medians. Neither has been through an analysis module, because there isn't one yet.
- **Whether a Claude run can dispatch `twin-slices.yml`.** Read from the workflow's permissions, not tried: this run
  was plan-only.
- **What the two in-flight runs will end with.** Both were in progress at 17:26 UTC, and `claude/twin-round6` was
  still at `2f9ba85`. T1 and T4 start by reading their final comments for that reason.
- **Whether subscribers are notified when an unlisted video is made public later.** The API takes
  `notifySubscribers` only at upload, so T6 uploads the final video fresh instead of flipping the preview.
- **Collision counts, draft lengths and credit figures for the LPBF videos** come from the thread and commit
  messages; no script was run, and the draft MP4s were never committed.
- **Higgsfield's balance and rented disk**, and any dollar price for GPU time: not in the threads, and not looked up.
- **No trial merge in DAL.** Conflicts between DAL 281, 270, 294 and 266 are judged from GitHub's mergeable flag and
  file comparison. In byu-vcl the merge tests are `git merge-tree`, not real merges.
- **Anything you decided outside GitHub**: round 6's DAL decisions, which machine comes first, PR 376's names.
- **"Two versions" in the Dec 4 transcript** is too unclear to turn into work; the student's coursework is left out
  of the transcript and out of this plan.
- **Not read in full:** PR 318's thread before 11-26, the ledger row by row, DAL 133's 52 comments, DAL 319, PR
  441's and issue 505's comments, and the 115 private uploads (not listed here on purpose).
- **The six audit passes' working notes** stay on this runner and vanish with it: the only push allowed was this
  file. What they found is condensed into the tables above.
