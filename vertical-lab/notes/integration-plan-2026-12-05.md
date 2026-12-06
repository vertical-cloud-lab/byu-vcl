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
| B | **T5** the round-6 preview | the PR T4 opens | Opus | 6 | T3 and T4 | unlisted |
| B | **T6** the final video | the PR T4 opens | Opus | 2-3 | your OK on T5 | **public, subscribers notified** |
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
| [PR 427, 17:03 UTC](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441825191): failures, seeding, EBSD at 70°, noise, why each lab stops | [47545621248](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545621248), in progress at 17:36 UTC | `claude/twin-round6` | Its [checklist](https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441834470): the five items, added **as switches** so that with all of them off the engine reproduces tier 1's rows ("That makes tier 1 the 'before' baseline"); tests, the GP check, push. It does not fold, plan new waves or make a video. **Its first push landed at 17:28 UTC** ([`b2e5d5c`](https://github.com/vertical-cloud-lab/byu-vcl/commit/b2e5d5c)): a new `twin/round6b.py` behind `opts['dec4']`, with failures, seeding and EBSD at 70° in, and "noise, runner plumbing, tests and notes" to follow. The engine tree is now `0121f6a`, not tier 1's `e3d828c`, so the slices workflow refuses every existing plan from here on (section 3.1 has the check): no wave runs until T2 cuts new plans. |
| [Issue 425, 17:03 UTC](https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7441826821): re-cut from round 6 once it has the Dec 4 changes | [47545630996](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/47545630996), in progress at 17:36 UTC | none yet | Its [checklist](https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7441835200): wait for the other run, then "decide whether round 6 is ready to cut from, or stop here and list what's left". Round 6 has no fold, no `like6.py` and no rows with the switches on, so I expect it to stop and list. T4 picks up from whatever it leaves. |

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
| [427](https://github.com/vertical-cloud-lab/byu-vcl/pull/427) | `claude/twin-round6` @ `b2e5d5c` (the in-flight run's first push, 17:28 UTC today; `2f9ba85` until then, which is the head every count in this section was read at), base: round 5 | Round 6: the engine (money tracked, used market, crucible pools, HPC at 64x, checkpoints), the 1,392-run grid, **tier 1's 192 rows** | open; **rows on the branch, in nothing else**; PR body stale ("no grid row has been made") |
| [428](https://github.com/vertical-cloud-lab/byu-vcl/pull/428) | `claude/retry-issue-425-20261127-1833` @ `9d0e75e`, base: round 5 | The two-year cut. Video Ty6njW-GF74 (unlisted, 19:55): **the newest twin video** | open; not on round 6 |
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
| conventional | heuristic (Al), funnel (Cu) | lean | $217k ($232k) | $125k | 35 / 6 |
| conventional | heuristic (Al), funnel (Cu) | reorder | $316k ($352k) | $150k | 37 / 7 |
| conventional | pKGFN | lean | $84k ($110k) | $88k | 21 / 4 |
| conventional | pKGFN | reorder | $132k ($169k) | $118k | 21 / 5 |
| automated | BOFN | lean | $341k ($475k) | $2.45M ($2.9M) | 2,181 / 98 |
| automated | BOFN | reorder | $477k ($717k) | $4.49M ($5.7M) | 2,742 / 43 |
| automated | heuristic (Al), funnel (Cu) | lean | $799k ($971k) | $1.10M ($1.3M) | 355 / 216 |
| automated | heuristic (Al), funnel (Cu) | reorder | $945k ($1.06M) | $1.69M ($2.0M) | 495 / 313 |
| automated | pKGFN | lean | $369k ($501k) | $2.29M ($3.3M) | 2,308 / 49.5 |
| automated | pKGFN | reorder | $507k ($683k) | $4.37M (**$60.6M**, seed 5) | 2,508 / 46.5 |

The third policy is the rows' `fast`: the heuristic on aluminium and the funnel on copper. The reference figures are
$240k (aluminium) and $120k (copper) for the two years. The rows' own list of gates kept is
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
2. Before any spend figure goes in a table, explain the copper spend. From the rows, campaign money over two years, medians of 16 seeds: the automated lab's copper is $2.3M-4.5M with BOFN and pKGFN (2,200-2,700 alloys made, 43-98 new ones demonstrated), $1.1M-1.7M with the funnel, and one run (vertical, parallel, pkgfn3, reorder, seed 5) is $60.6M. The conventional lab's is $88k-150k. Say what bounds spending now that the money gates are gone (the rows list WIP limit, capacity, decision windows and stock as kept, and the blend-screen cap as removed), whether the DED blend screen has a physical capacity in the model, and whether seed 5 is a bug. If something needs fixing, add the fix as a switch that defaults to today's behaviour so tier 1 stays the baseline, and say so; don't change a default.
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

- **Thread and branch:** the PR that T4 opens, not issue 425: a run started on the issue gets a new branch and can't
  push to that PR's. **Model:** Opus. **Hours:** 6.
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

**V0a, on PR 344:**

```text
@claude+opus Apply round 20's two hand-off blocks for this PR from `vertical-lab/safety/handoffs.md` on PR 318's branch (at cf85d25): 344-U6 in `utilities.md` ($615,000 with its range, replacing $621,000) and 344-Z10 in `zoning-and-safety.md` (the gallery glazing at one rack bay). Then the offers your earlier comments here left open: the Inert caveat as a clause in `needs.md`; the six `hydrogen-detection.md` links re-pinned to PR 318's current head; the electrical fit-out ($60,244) as a row in `utilities.md` §4 and the 13 fire-alarm inputs marked unpriced; the on-call rota line in `zoning-and-safety.md`; drafts 2 and 11 asking about ESFR over 9.15 m units and doors at both ends; the powder totals recomputed for the doubled jar store. Nothing is sent to anyone. Keep a checklist current, push after each piece (re-mint the token before minute 55: `python scripts/refresh_github_app_token.py`), push only to this PR's branch, and end with done and not done.
```

**V0b, on PR 489, after V0a has ended:**

```text
@claude+opus PR 344 has round 20's hand-offs now: merge its branch into this one, as you did for round 19, and check `small-high-bay.md` against the new figures. Then update drafts 1, 3, 13 and 14 as your 12-02 comment offered. Nothing is sent to anyone. Keep a checklist current, push after each piece, push only to this PR's branch, and end with done and not done.
```

**V0c, on PR 410:**

```text
@claude+opus Apply round 20's hand-off block 410-10 from `vertical-lab/safety/handoffs.md` on PR 318's branch (at cf85d25): line 305 still has $621,000 ($450,000-795,000), and "the rest, about $515,000" needs recomputing from $615,044. Rerun `worth_it.py` and its tests if any figure feeds them. Fix the stale line "PR 406 hasn't applied its own hand-off yet", settle the P2 lockout board's place (292 or 297 m²) with PR 406's layout, and add the side-panel floor to the note. Keep a checklist current, push after each piece, push only to this PR's branch, and end with done and not done.
```

**V0d, on PR 406:**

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
10. Close issues 363 to 368 with one line each naming the PR that answered it (in order: 370, 374, 372, 369, 373, 371; check the first and the last by title, they were matched that way).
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

**Added by V1 (round 21, part 1, 2026-12-05): the lists, sized.** [`render_r21.py`](../render_r21.py) has every job
that feeds the long-form, with the round its frames are from, its command and a time from a sampled timing run
(`python3 render_r21.py list`; the README's "The render list for part 2"). Its groups follow the three prompts:

| Group | For | Jobs | One slot | Two at a time | Queue it | Then |
|---|---|---|---|---|---|---|
| A | V2: ICP-MS, the scale-up, the two corrosion clips, and 7 more | 11 | 186 min | 1.6 h | `python3 render_r21.py queue A` | `python3 render_r21.py basecams` |
| B | V3: the station tours, the two safety clips, and 19 more | 30 | 190 min | 1.6 h | `python3 render_r21.py queue B` | `python3 render_r21.py fabjoin` |
| C | V4: chapters 5, 1 and 2, the 9:22 clip, the waste clip | 5 | 183 min | 1.5 h | `python3 render_r21.py queue C` | `python3 render_r21.py collect` |
| R19 | round 19's own eleven, already on today's scene | 11 | 127 min | 1.1 h | `python3 render_r21.py queue R19` | |

So in each prompt, item 1's clips can be named as "group A (B, C) of `render_r21.py`", and "a time for each clip from
the last round's measured times" as "the times in `render_r21.py`". The ICP-MS clip's frames are round 15's, not
round 16's as V2's prompt has it; the scale-up's are round 16's. The minutes are one slot's time with another job
beside it, give or take a fifth.

**To settle before the three go out.** Each of them changes what a whole-lab clip draws: V2 puts two stations on the
floor, V3 adds the props of four topics, and V4's neutral recolours the fittings at the powder point, which every
whole-lab scene draws. Run at once on three branches, each run's whole-lab clips lack the other two's changes. Eleven
of the 46 jobs are whole-lab clips (`setup`, `ch4`, `upkeep`, `safety_batch`, `ch6`, `ch7`, `svc_cabling`, `ch5`,
`ch1`, `workflow`, `waste`): 353 of the 559 minutes. Two ways:

1. **Changes first, the lab's clips once (V1's suggestion).** V2 to V4 make their changes, check them with the audits
   and a render of the clips they add or re-stage, and render only the 25 studio and 2-D jobs that none of the changes
   touches (96 min): V2 the two corrosion clips (`python3 render_r21.py queue ot2 t_cubxl_corrosion`, 42 min), V3 the
   other 23 (54 min: the nine station tours, the coupling, the fabrication tour's nine, `t_ded`, `t_hip`,
   `t_stream_cam` and `dag`). Once the three are merged, the other 21 jobs of A, B and C (463 min) and round 19's
   eleven (127 min: the finale is a whole-lab clip, and V4's neutral and route work change most of the others) are
   rendered on the merged scene: 590 min, 4.9 h at two at a time, which is two runs side by side before V5.
2. **As written, and a second pass.** Each run renders its whole group. After the merge the eleven whole-lab jobs are
   rendered again, in V5 or in a run before it (353 min, about 3 h at two at a time), with any own-floor clip whose
   frame shows what another run changed:
   `python3 render_r21.py queue setup ch4 upkeep safety_batch ch6 ch7 svc_cabling ch5 ch1 workflow waste`.

**Added by the merge (round 21, 2026-12-06): way 1's last step, as two queues.** V2 to V4 were merged into PR 318's
branch, checked on the merged scene and their clashes fixed (the README's "Round 21's merge" section). The jobs left
are split into two queues, `Q1` and `Q2` in [`render_r21.py`](../render_r21.py), one for each of two runs side by
side:

- **The jobs:** the 21 jobs of A, B and C, plus round 19's eleven.
  - `safety`, which V3 drew already, is out.
  - V4's `machining_route` is in, since the merge changes its floor.
- **Q1:** 11 jobs, 306 min of one slot (`safety_batch`, chapters 1 to 7, `waste`, `floorclean`, `machining_route`).
- **Q2:** 21 jobs, 304 min (set-up, the 9:22 clip, upkeep, the VLM service and bay-camera clips, the finale, the
  base cameras, the atomizer clips, `machining`, `icpms`, `scaleup`).
- **Supersedes:** `python3 render_r21.py supersedes` lists what each job replaces on YouTube and in the dataset.

```bash
# run 1
cd vertical-lab && echo 2 > /tmp/vlab_slots/nslots && python3 render_r21.py queue Q1 && python3 render_r21.py collect && R21_RUN=m1 python3 r21_keep.py hf Q1 && R21_RUN=m1 python3 r21_keep.py youtube Q1
# run 2
cd vertical-lab && echo 2 > /tmp/vlab_slots/nslots && python3 render_r21.py queue Q2 && python3 render_r21.py basecams && R21_RUN=m2 python3 r21_keep.py hf Q2 && R21_RUN=m2 python3 r21_keep.py youtube Q2
```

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
  7.3: a box, a go-ahead, and for Unreal a fresh engine link. The three bracketed fields in the ping's first
  paragraph are yours to fill in; it is the only ping here that can't be pasted as it stands.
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
4. **eBay.** Issue 424's eBay listings (active and sold) were refused from the runner. A lab Pi's connection is the
   documented route for sites that refuse datacenter addresses; whether to use it for this is yours to say.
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
3. **The public highlight** is still the 11-28 edition (b3kamYpyCpo); its successor (q08kX-WFmWQ) is unlisted. V8
   replaces both; if you'd rather not wait, Y1 can make q08kX-WFmWQ public and b3kamYpyCpo private today. I couldn't
   check whether making an unlisted video public notifies subscribers (section 9), so if that matters, wait for V8,
   which uploads fresh with the notification off.
4. **`youtube/yt_service.py` has no way to say "don't notify"**, and YouTube's default is to notify. Every ping above
   therefore spells out the API call. A two-line PR to main adding a `notify` argument would make that the default
   path; say if you want it and which thread to put it on.

### 7.6 Merging the chains, at the end

- **The twin** is one line of stacked PRs: 393 (base: PR 318's branch) ← 394 ← 400 ← 405 ← 427, with 397, 426 and 429
  already inside a later branch, and 403, 406, 410 and 428 hanging off 3b and round 5. Once T3 is in, re-point PR 427's
  base at PR 318's branch and merge it: that brings rounds 2 to 6 into the parent in one step. GitHub will mark 393
  merged, since its base is the parent. 394, 397, 400, 405 and 429 are based on each other's branches, so they need
  closing by hand, or their bases re-pointed at the parent first (not tested). The video's PR (T4) then merges into
  the same branch, with 426 and 428 inside it; 403, 406 and 410 merge after V0c-d.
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
- **What the two in-flight runs will end with.** Both were in progress at 17:36 UTC. The run on PR 427 had pushed
  once (`b2e5d5c`, 17:28 UTC: three of its five items, behind a switch; its message says the rest follows), and I read
  that commit's message and file list, not its 492 new lines. T1 and T4 start by reading the two runs' final comments
  for that reason.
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
- **The six audit passes' working notes** would vanish with this runner, since the only push allowed was this file.
  Their tables are in the appendix, condensed; they were spot-checked, not re-derived.

---

## Appendix. The audit passes' notes, condensed

Kept here because nothing else from this run could be pushed and the runner's files vanish with it. Each part is one
read-only pass over the threads and branch heads it names, made 2026-12-05 between 17:00 and 17:15 UTC. `#N` is a PR
or issue of the repository the part is about. Statuses of YouTube videos in these notes are what the threads record;
section 8 has what the API reports. Where a figure here differs from the main text, the main text has the later
check. Student names and seat names are left out.

### A. The vertical lab

Parent read at `cf85d25`. "Behind" counts commits on the parent that the head lacks.


#### The stacked PRs

| PR | State | Head @ sha (last commit) | Behind / merge test | Produced | In round 19's long-form? | In the parent's docs? | Sterling comments left unanswered; errored runs | To finish |
|---|---|---|---|---|---|---|---|---|
| **#320** | open, draft | `claude/issue-303-r5-cutaways` @ `23e6c90` (2026-11-04) | 1121 behind, 38 ahead. Conflicts in 14 files (README, `line.py`, `setup_lab.py`, `tour.py`, `out/youtube.json`/`.md`, the line and set-up renders) | Cutaway clips of round 2's equipment (OT-2, H2D, A1 mini, CubXL liquid handling, multi-doser; `instruments_round2.py`), tray D's OpenFlexure array in the line scene, trays G-I in a one-Shuttle set-up, 8 unlisted uploads | No. `R2 = "5a39245"` is still defined (`longform.py:106`) but no part uses it; `out/longform.json` has no clip from a pinned commit | README:2372-2373 (nothing newer than the pin; its G-I set-up replaced by round 7's two Shuttles) and README:2701 (its cutaways replaced by tray A's corrosion station). Tray D's array is on the parent (`line.py:45`). `instruments_round2.py` and its five clips are absent. PR body lists it as open | None. Its one comment (https://github.com/vertical-cloud-lab/byu-vcl/pull/320#issuecomment-6624739003, 2026-11-04) was answered by https://github.com/vertical-cloud-lab/byu-vcl/pull/320#issuecomment-6624745856. That reply's own leftovers: `services.TRAY_ITEMS["D"]`, no cameras on G-I, 4 superseded uploads still up | Close as superseded: the parent replaced its scenes and the shared files diverged by 1,100 commits. The H2D, A1 mini and multi-doser cutaways would have to be redone on today's `tour.py` if still wanted |
| **#321** | open, draft | `claude/issue-303-r5-fixes` @ `a34367a` (2026-11-04) | 1110 behind, 12 ahead. Conflicts in 35 files | Round 4's review fixes: MiR250 ramps at 0.3 m/s², `audit_mir.py`, `audit_baycam.py`, the 68SC-2 bar at 3 x 1 mm, tour hooks, a scannable QR on the packaging label, three published figures | Not as clips (`FIXES = "a34367a"` unused, `longform.py:107`). Its ramps drive the MiRs in chapters 2-7 through `props.py` | Ramps brought over (`props.py:48-79`; README:2089, 2370). Not brought over: `audit_mir.py` and `audit_baycam.py` (README:2010, 2097, 2405 say so) and the scannable QR (the parent's is "Not a real, scannable code", `instruments_lab.py:1105`). Tour overlay hooks: not found on the parent (inferred from grep) | None (https://github.com/vertical-cloud-lab/byu-vcl/pull/321#issuecomment-6624711029 answered by https://github.com/vertical-cloud-lab/byu-vcl/pull/321#issuecomment-6624719055). Reply's leftovers: S2 PUMA lid height and MX-Lab base cabinet still to ask the makers | Close as superseded. Port `audit_mir.py` (the MiR-body audit the README still lists as a gap) and the QR to the parent as new commits |
| **#328** | open, draft | `claude/issue-303-edm-orientations` @ `193778b` (2026-11-06) | 836 behind, 1 ahead. Merges cleanly (8 new files) | `edm_orientations.py`, `notes/edm_orientations.md`, 6 figures: flat, vertical and 45° bars through the wire EDM, five set-ups | A 14 s figure at pinned `193778b` in chapter 5 (part 60, at 1:03:23; `longform.py:288-290`). The 45° bars are not animated: no 45° code in `alloy_workflow.py` or `alloy_print.py` | README:1113, 2022; ledger rows 33 and 228 (both 🟡); PR body's Open list. Code and notes not merged | No comments on the PR at all | Merge as is (clean, additive). Animating the 45° bars in chapter 5 is new work on the parent |
| **#329** | open | `claude/org-readme-gif-20261106` @ `d47ba3d` (2026-11-18) | 784 behind, 42 ahead (it merged the parent on 11-14). Conflicts in README and `repowder/model.py` | `org_gif.py` and `out/org_vertical_lab.gif` (round 9 of the GIF), an MP4, and a partly path-traced Blender version (`org_photo.py`) | No | One README mention; ledger row 236 (✅). The PR body's stacked list omits it. `org_gif.py` and `org_photo.py` are absent from the parent | (1) https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6867737999 (2026-11-13): "Once the following finishes, then pull in the latest changes [#327's comment]". Replies https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6867744901 and https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6868448966 merged notes only; "Redraw the latch and re-render: needs a run with Python" was never done. (2) https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6987879226 (2026-11-18): "attempt making a more photorealistic version of this". Reply https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6987888202: 506 of 1,707 frames path-traced, GIF 71.7 MB against the 50 MB allowed, white windows at the doser. (3) The org page's `profile/vertical-lab.gif` was last changed 2025-08-27 (`97a7611` in `vertical-cloud-lab/.github`), so the GIF never replaced it. One run stopped mid-way (https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6692339903, 2026-11-06); its retry finished | Rebase and re-render: take the parent's `repowder/model.py` (left hinge, working latch), re-plan the moves at the rePowder, render again; then a person copies the GIF into `.github` |
| **#331** | open | `claude/issue-303-vendors-rfq` @ `1be1fdd` (2026-12-02) | 776 behind, 42 ahead. Merges cleanly (adds only `vertical-lab/procurement/`, 9 files) | The procurement pack: contacts, specs, open questions and draft quote e-mails per vendor; the safety hand-offs of rounds 17 and 19 applied; one Shuttle height (9.15 m); 12 powered trays. Nothing sent to vendors | No (documents) | Cited often (README 11 times, PR body 9, ledger rows 25, 29, 36, 330, `safety/handoffs.md`), but the files are not on the parent and the ledger links point at #331's branch. #331 in turn cites `vertical-lab/safety/` docs that exist only on the parent | None: all five answered (last https://github.com/vertical-cloud-lab/byu-vcl/pull/331#issuecomment-7361399753 → https://github.com/vertical-cloud-lab/byu-vcl/pull/331#issuecomment-7361425627). Bot-listed leftovers: contacts behind 403s unverified, 25 models unconfirmed, no CombiTac price, no GXT5LI-1500 N price, no Haas section | Merge as is (clean; fixes the cross-links both ways), then bring the parent's `notes/ups.md` and `ups.py` prices up to it (the Open list below) |
| **#332** | open | `claude/bottlenecks-10-a-day-20261108` @ `cc31ddc` (2026-11-08) | 724 behind, 3 ahead. One conflict (README) | `bottleneck.py`, `notes/bottleneck.md`, `out/bottleneck.json`, 3 figures: the ladder from 0.9 to 10.3 alloys a day (R0-R11) and a DED route | A 16 s figure at pinned `cc31ddc`, its own chapter before the finale (part 103, at 1:30:58; `longform.py:391-398`) | README:1113; ledger row 251 (✅); cited by `waste.py`, `timelapse.py`, `machining.py` and notes. Code and notes not merged | None (https://github.com/vertical-cloud-lab/byu-vcl/pull/332#issuecomment-6751688849 → https://github.com/vertical-cloud-lab/byu-vcl/pull/332#issuecomment-6751696986). That reply found a counting bug and left it unfixed: the sieve-wash module is counted twice from R7 (R11 is 40 pieces of equipment and 207.7 h a week, not 41 and 208.2). Branch untouched since 11-08 | Rebase (README only), apply the counting fix, merge |
| **#385** | open; base is `main`, not #318 | `claude/vertical-lab-prompt-log` @ `cf90013` (2026-11-25) | 1 ahead of `main`, 50 behind it; merges cleanly into `main` (68 new files in `docs/vertical-lab-prompts/`). 1157 behind #318's branch, which is not its base | A 44-page PDF of Sterling's 83 comments and prompts, 27 Oct to 24 Nov, each with its reply, run, videos and PRs; `fetch.py`, `build.py` | No | Not mentioned in the README, notes, ledger or PR body (0 hits). Only https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7149175324 links it | No comments. It stops at 24 Nov, so rounds 16-20, the safety batch, #390 and #393 are missing, and its cover names round 15 as the latest long-form | Re-run `fetch.py` and `build.py` to bring it up to date, merge to `main`, link it from the parent's README |
| **#390** | open | `claude/vertical-lab-highlight-r15` @ `7c8ceb0` (2026-12-02) | 142 behind, 22 ahead. Merges cleanly | `highlight.py`, `highlight_overview.py`, `overview_speed.py`, `notes/highlight.md`, `out/highlight/`: the highlight q08kX-WFmWQ (3:46, 19 shots, cut from round 18, unlisted) and the overview RR4JHfYZnk0 (1:21, cut from round 19, unlisted) | Derived from it, not part of it. The highlight's shots are round 18's; only `plate`, `floor` and `lab` have newer frames in round 19 | The parent holds only the shot recipe (`safety/handoffs.md` § PR #390, `r18_highlight_map.py`, `r19_highlight_map.py`, README:16-20, 85). No highlight or overview video ID appears in the README, ledger or PR body | https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7281981767 (2026-11-30): "set `-TYKu-9WcVo` to private (don't delete it)". Not done: the upload token can't, and reply https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7282000744 leaves the box unchecked. YouTube's oEmbed still answers 200 for it today, so it is not private (inferred). Also left: the public highlight is still the 11-28 edition b3kamYpyCpo; both successors are unlisted | Merge as is (clean, additive). The privacy changes need the YouTube-admin workflow or YouTube Studio. Recut after the next long-form |

#### PR #318's thread since 2026-11-26

| Comment | Date (UTC) | Gist | Answered? |
|---|---|---|---|
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7184823286 | 11-26 06:49 | Address #371's check in full, re-render, put it on YouTube; take the full six hours | Partly, by https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7184832794 (round 16, YWbplBXPC84 unlisted). Left: clips still on round 15's frames, #377's neutral, the cell's route not animated, no floor spot for ICP-MS |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7304662075 | 12-01 07:55 | Fold the 18-PR safety batch into the renders and top-level docs (7 items) | Partly, by https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7304682809 (round 17). Its leftovers became rounds 18 and 19 |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7310817575 | 12-01 12:13 | Round 18: re-render the clips without safety props, price 102 bill lines, the Shuttle service panels, leave #390 alone | Partly, by https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7310836139. The turnaround, floor cleaning, ICP-MS, machining cell and scale-up kept round 16's frames; chapter 5's GIF stale |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7319480667 | 12-01 17:33 | Round 19: own-floor clips with props, #489's clashes, one hydrogen-head count, #331's four points, rebuild the long-form | Fully, by https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7319503607, except ICP-MS and the scale-up, which were not redrawn (studio floors; reason given). Three tidy-ups passed to round 20 |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7361400215 | 12-02 22:58 | Round 20: the prep shot's time, chapters 3 and 5's audits, the glazing's price, `PARK['left']` | Fully, by https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7361419827. Two questions it put to Sterling have no reply: the staff door priced at the glass rate, and the $45-80/ft² rate looking high. Not run: chapter 5's `sb_steel` check. Not committed: the re-run `alloy_workflow_mir.json` |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441693261 | 12-05 16:54 | A planning ping, struck through by Sterling as cancelled and superseded | Run 47544713051 cancelled after 69 s; only the stub https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441703786 exists |
| https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441712880 | 12-05 16:55 | Plan only: audit four areas and write an integration plan; no code, renders or videos | In progress (https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441721625, this run) |

The only errored run in the window is the cancelled one above. Just before it, on 11-25, two runs stopped on a usage limit (https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7175726936, https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7175739437); both retries finished (#393 and #390). Five older Sterling comments (2026-11-04 to 11-25) show an edit on 11-28 and were not re-read.

#### The PR body's "Open" list, checked against the branch

- **#327's rePowder lid in chapter 2: stale (inferred from code; no frame viewed).** #327 was merged on 2026-11-19. `alloy_atomize.py:89-91` loads `repowder/model.py` and turns the lid about `M.HINGE` (line 586); the model has hinged on the left since `e3b1428`, with the working latch from `f56dae4`. README:1138 says chapter 2 already opens about that hinge. Two more stale lines in the body: it lists #327 as open, and it says the long-form takes a figure from #327 at a pinned commit. `REPOWDER = "f9db700"` (`longform.py:110`) is unused, and README:1114 says the sheet was taken out.
- **#328's 45° bars animated: still open** (row #328).
- **The doser on v5, not v10: still open.** `carousel.py:46-50` loads `multidoser/chain-carousel-v5/` at `353dae7`; `multidoser/` holds no other version. v10 appears only as powder-doser's own 8.5 s render (`out/mp4/ext/doser_drop_v10.mp4`, part 37, at 26:15).
- **The cups' funnel: still open.** `alloy_charge.py:23` says "there is no funnel"; `charge.funnel()` (`charge.py:243`) is used only by round 10's figure.
- **#377's neutral for "ours": still open.** `OURS = (0.20, 0.42, 0.75)` in `atom_brush.py:53`, `atom_ground.py:44` and `atom_nilfisk.py:36`; teal in `carousel.py:69`. #377 itself merged on 11-23.
- **#376's names: still open, waiting for a decision.** The names are only in `naming.py` and one still's caption (`longform.py:317`; part 69). #376 merged on 11-23.
- **A floor place for the ICP-MS station: still open.** `safety_other.py:580` has `ICPMS_ON_FLOOR = False`; `notes/lab_r15.md:11, 32`.
- **The machining cell's route: half stale.** Round 19 swept it in plan against the props (`mcell_route_check.py`, nearest prop 590 mm; README:67-68), and `setup_lab.py fit` passes its dock (`notes/lab_r16.md:73`). It is still not animated.
- **Three each and a third Shuttle: still open.** `notes/three_each.md:3-7` is arithmetic only, "nothing here has been placed in a scene". The lab has two Shuttles.
- **The 50 ft array: not started here.** It exists only on the side branch `claude/issue-303-20261103-1726` (`notes/kardex_height.md:85`; ledger row 24).
- **Clips on studio floors: still open.** ICP-MS (part 27) and the scale-up (part 84) keep round 16's frames (README:65; `notes/round19.md:30`).
- **Recovered frames: still open, and wider than the body says.** Round 19's long-form is 13 fresh parts (23.2 min) and 42 parts (61.3 min) cut from round 18's YouTube copy (`notes/round19.md:198-203`). Round 18's was 13 fresh, 5 from round 17's video and 37 from round 16's (`notes/round18.md:166-168`). Not redrawn since round 15 (inferred from README:398-404 less the render tables of rounds 18 and 19): the two corrosion clips and the station tours (tensile tester, gloveboxes, fume hoods, stores, packaging), now three YouTube generations old. `out/r15/` to `out/r19/` hold no tracked files (`vertical-lab/.gitignore:21` ignores `out/r19/`), so no render survives its runner.
- **Which long-form is public: stale wording.** The newest is round 19's IGm5YZ55c0I, unlisted. The newest public one is still round 15's 79FL6mTFSsI (2026-11-24). Rounds 16 to 19 are all recorded unlisted.
- **Prices for the GXT5LI-3000 and PSI5-800: found on #331, not carried to the parent.** #331's `procurement/infrastructure.md:735-737` (`17816af`, 2026-12-01): PSI5-800SRT2ULIN $1,465-1,708 (search snippets), GXT5LI-3000LVRT2UXLN $5,673.99 (CDW, page read), GXT5LI-1500LVRT2UXLN no US price (about $3,000, an estimate). Its quote draft names all three (lines 779, 793). The parent still says "weren't found" (`notes/ups.md:238-241`) and has `price_usd=None` at `ups.py:1032` and `1062`.

#### The sibling PRs: offers left open, and the hand-off blocks by target

- **Unanswered sgbaird comments: none.** #344 6 of 6 requests answered, #489 3 of 3, #406 4 of 4 (plus "Nice video!", no request), #410 2 of 2. Every bot reply reads "finished".
- **One errored run:** #407's first run, "Claude encountered an error after 46m 24s" ([issues/407#issuecomment-7211317295](https://github.com/vertical-cloud-lab/byu-vcl/issues/407#issuecomment-7211317295)). #410's body says it ran out of credits. The retry produced #410. Its branch `claude/issue-407-20261127-0612` (`f575fcd`) is left with no PR.
- **Offers and loose ends the bot recorded, with no later reply:**

| Where | Date | What is still open |
|---|---|---|
| [pull/344#issuecomment-7361420209](https://github.com/vertical-cloud-lab/byu-vcl/pull/344#issuecomment-7361420209) | 12-02 | "The Inert caveat isn't in the files" (one head fewer if Inert confirms): offered a clause in `needs.md`. Six `hydrogen-detection.md` links still pinned at `66ca58e` |
| [pull/344#issuecomment-7319500486](https://github.com/vertical-cloud-lab/byu-vcl/pull/344#issuecomment-7319500486) | 12-01 | "Round 18 figures with no hand-off block (not applied; say if you want them)": the electrical fit-out, $60,244, as a `utilities.md` §4 row; the array's 13 fire-alarm inputs unpriced. `zoning-and-safety.md` still says #318 has no on-call rota |
| [pull/344#issuecomment-7310834868](https://github.com/vertical-cloud-lab/byu-vcl/pull/344#issuecomment-7310834868) | 12-01 | `drafts.md` unchanged (drafts 2 and 11 could ask about ESFR over 9.15 m units and doors at both ends). Jar store doubled (753 to 1,506), powder totals not recomputed |
| [pull/489#issuecomment-7361420087](https://github.com/vertical-cloud-lab/byu-vcl/pull/489#issuecomment-7361420087) | 12-02 | Asks #318 to fix `handoffs.md`'s "no PR" line (still unfixed). Drafts 1, 3, 13, 14 unchanged |
| [pull/406#issuecomment-7312322737](https://github.com/vertical-cloud-lab/byu-vcl/pull/406#issuecomment-7312322737) | 12-01 | Preview `XFzvSJ7Flh8` not rebuilt with the new f7. Silent cut's description still links superseded `_3i0YrG4JXQ`. Duplicate titles (upload token can't edit) |
| [pull/410#issuecomment-7319498893](https://github.com/vertical-cloud-lab/byu-vcl/pull/410#issuecomment-7319498893) | 12-01 | P2 lockout board's place unsettled (292 or 297 m²). Side-panel floor not in the note. PR body's "Not done" list: Reddit, round 5 rerun, Kardex questions, two measurements. Its line "PR 406 hasn't applied its own hand-off yet" is stale |

**Hand-off blocks, by target**

Method: each round block's Replace and With strings grepped on the target branch; body blocks rebuilt by script from the base SHA `handoffs.md` names and word-diffed against the branch. "−a/+b" is words of the hand-off's text not on the branch / words the branch has beyond it, link pins ignored. The "+" side includes everything the thread added later, and the "−" side includes round 20's unapplied figures.

| Block | Target file | Status | Evidence |
|---|---|---|---|
| r17 344-N1 to N17 | `facility/needs.md` (#344) | applied, with the thread's corrections | all anchors consumed; −111/+558. Links re-pinned `7887575` → `66ca58e`; nine O₂ monitors, not eight |
| r17 344-U1 to U7 | `facility/utilities.md` | applied, with corrections | −24/+203 |
| r17 344-Z1 to Z10 | `facility/zoning-and-safety.md` | applied, with corrections | −24/+72 |
| r17 344-S1, S2 | `facility/sites.md` | applied (S2 reworded to the 9.25 / 6.85 m grid) | −9/+85 |
| r17 344-R1 | `facility/README.md` | applied, reworded | −51/+198 |
| r17 344-H1, H2 | `facility/small-high-bay.md` (#489) | applied, then heavily rewritten there | −82/+2,796 |
| r18 344-U6 | `utilities.md` | applied (`d17b687`) | "$621,000 ($450,000-795,000) one-time and $35,000" ×1 |
| r19, 3 blocks | `needs.md`, `utilities.md`, `zoning-and-safety.md` | applied verbatim (`d782b57`) | "5, 7 or 9 by building size" ×3; "4-9 by building size" ×0 |
| **r20 344-U6** | `utilities.md` | **not applied** (#344 and #489's copy) | "$615,000 ($446,000-788,000)" ×0; old "$621,000 ($450,000-795,000)" ×1 |
| **r20 344-Z10** | `zoning-and-safety.md` | **not applied** (both) | "$3,700-6,600" ×0; old "$8,000-14,000, or $26,000-53,000 rated" ×1 |
| r19, 3 blocks for #489 | `small-high-bay.md` | applied | heads row "5 \| 7 \| 9", "30.9 to 37.3 ft", "leaf from 12.0 to 15.0 ft": ×1 each |
| r17 406-1 to 406-3 | `notes/twin_floorspace.md` (#406) | applied in substance, rewritten (the rules went into the layout code) | 292, 399, 592 and "27 %" present; −168/+1,580 |
| r17 410-1 to 410-12 | `notes/vertical_lab_worth_it.md` (#410) | applied (`f3f27fd`, `3679e51`), 3 verbatim, the rest reworded | −56/+409 |
| r18, 5 blocks for #410 | same | applied (`54f49f8`), two reworded | "$106,000 ($72,000-140,000)" at lines 67, 288, 292; "about $0.26M to $1.06M" |
| **r20 410-10** | same | **not applied** | line 305 still "$621,000 ($450,000-795,000) once". The thread's own "the rest, about $515,000" will need recomputing: about $509,000 (inferred, 615,044 − 106,092) |

Rounds 18 and 20 have no block for #406, #489, #331 or #390, as `handoffs.md` says. Because #489's branch carries #344's files, round 20 needs applying on #344 and then merging into #489, as round 19 was.

**What has not reached #318**

| From | On #318's branch | Not on #318 |
|---|---|---|
| #344 / #489 | The safety docs use the 3,000 / 6,000 / 10,000 ft² layouts (22 files cite `small-high-bay`; `safety/small_layout_check.py`; the bill's "Needs PR #344's building" row; README rounds 17 and 19) | The long-form (`longform.py`: no "#344", "ft²" or "3,000"). #489's §6 (BYU's CREATE Lab Concept Laser M2; the U's Merrill 1410 Aconity MIDI at $120/h): 0 files. Sites and travel times |
| #410 | README line 284 and PR body line 86, both as hand-off context ("#410's ten-year net becomes $0.26–1.06M") | The verdict (transport doesn't bind; worse with outside users): not in README, notes or long-form. `worth_it`: 0 files |
| #406 | "292 m" in 3 safety files (the hand-off's basis) | No floor-space segment in the long-form; `twin_floorspace`: 0 files; none of its video IDs on the branch or in the PR body |

#### PRs 331 and 390 (hand-off application only)

| Target | Block | Status | Evidence |
|---|---|---|---|
| #331 `procurement/infrastructure.md` | r17 331-md-1 to 40 | applied 12-01 (its reply: "all 83 blocks"), later revised by its own runs | sections 22 to 41 present; 8 of 40 texts still verbatim; −1,325/+14,587 |
| #331 `infrastructure.csv` | r17 331-csv-1 to 30 | applied, later revised | 7 of 30 verbatim; −3,038/+41,024 (CSV word-diff is coarse) |
| #331 `lab_answers.md`, `production.md`, `production.csv` | r17 331-lab, -prod, -pcsv | applied | 4/5, 5/5, 3/3 verbatim |
| #331 `.md` ×2, `.csv` ×2 | r19, 4 blocks | applied (`cc7efcc`), carried further (`fd75b96`, `1be1fdd`) | four "5 / 7 / 9" strings ×1 each; "4-5 / 6-7 / 8-9" ×0 |
| #331, UPS and cameras against #318 round 19 | (cross-check, no block) | consistent | `GXT5LI-1500LVRT2UXLN` ×8, `9PX3000RTN` ×9, "28 stream cameras" ×1, "12 powered trays" ×11. "15 trays" ×3 and "3,950 mm" ×7 remain (context not read) |
| #390 | no text block | **highlight not recut from round 19** | Head `7c8ceb0` (12-02 23:33), 142 commits behind #318. The 3:46 highlight (`q08kX-WFmWQ`) is cut from round 18's `ivSOQAFFWHM`, with `prep` at 4001.4. The 1:21 overview (`RR4JHfYZnk0`) is cut from round 19's `IGm5YZ55c0I`. `highlight.py` defines an `r19` source, unused for a highlight edition |

#### The safety batch

**Merged:** all 18. Merge commits on #318's branch, 2026-12-01 07:17 to 07:55 UTC: #470 `986b331`, #471 `9109172`, #472 `223ab55`, #473 `bee7c8b`, #474 `95ec728`, #475 `ca4b13b`, #476 `4603fdb`, #477 `3156ce5`, #478 `af36f8a`, #479 `0cbfe5d`, #480 `839d99c`, #481 `daff0fc`, #482 `ef63740`, #483 `7887575`, #484 `fffa04c`, #485 `a205047`, #486 `3a3b404`, #487 `fafd288`. The API shows each merged into `claude/issue-303-20261103-1736`.

**Where the batch is on screen in round 19's long-form** (`longform.py` lines 180-196, README rounds 17 to 19): the walk `safety_batch.mp4` (67.6 s, 9:43-10:50: exit W, the gas bank, the kits on a Class D post, the electrical bay, the chemical corner, the people's door and viewing bay, the floor from above); stills `safety_layout.png` (16 s), `safety_top.png` (12 s), `service_panels.png` (11 s). Props are also drawn in chapters 1 to 7, the 9:22 clip, cabling, maintenance, waste, the set-up movie, the finale, the turnaround's eight clips, floor cleaning and the machining cell. Not in the ICP-MS or scale-up clips.

Props are from `out/safety_batch.json` `counts` (shared items such as exit doors and kit boards count under several topics). "On screen" means drawn in a rendered scene; I did not view frames.

| Topic (PR) | Props drawn | Documents only, or off the floor |
|---|---|---|
| point-of-use (#483) | base layer (`point_of_use.py`): showers, sinks, kit boards, PPE | |
| gas-cylinders (#470) | 7: gas bank, hand truck, shut-off, gas panels | ICP-MS dewar, tray M's helium |
| hydrogen-detection (#471) | 12: six roof heads, vent fans, amber horn/strobes | heads inside the Shuttles, leak cables, valves |
| **respiratory-protection (#472)** | **2: respirator cabinet, used-filter can** | the program itself (evaluations, fit tests), wash station, fit-test kit |
| hand-wash-sinks (#473) | 0 of its own: #483's two sinks fitted out | S2, S3 (rooms in #344's buildings) |
| lockout-tagout (#474) | 3: two isolation boards, station B | procedures; P1, P3, P4, P6 devices |
| visitors (#475) | 4: gallery glazing, viewing bay, two floor signs | gallery room, PPE station, sign-in |
| sharps-broken-glass (#476) | 10 | items inside the glovebox and machining cell |
| egress (#477) | 10: exits, signs, horn/strobes, cameras | door cards, placards, key box, emergency drivers |
| fire-blanket-burn-kit (#478) | 11 | |
| cold-storage-and-food (#479) | 1 of its own: lab fridge | break room |
| exhausted-enclosures (#480) | 1: exhaust headers | wet collector, fan, stack; duct docks (`services.py`) |
| electrical-safety (#481) | 9: electrical bay, EPOs, GFCI box | arc-flash labels and study |
| flammable-corrosive (#482) | 3: two cabinets, IPA waste can | ICP-MS hood's trays |
| **working-at-height (#484)** | **0**; only the `service_panels.png` still | lift bay, gear cabinet, drop zone, roof hatch |
| powder-grounding-bonding (#485) | 14: bond plates and more | ESD floor, tray bars, lift shoes, testers |
| **chemical-hygiene-plan (#486)** | **1: the hood's airflow monitor** | the plan, SOPs, inventory, training; SDS stations at building doors |
| **exposure-monitoring (#487)** | 3 registry lines name it (an AirGradient, an earplug case, one not read), 8 with shared kit boards | CIH baseline, sampling, medical surveillance, DustTrak |

`longform.py`'s captions never use "respirator", "hygiene", "exposure", "lockout" or "hydrogen" (0 hits each). The walk's own burnt-in captions were not read.

**What `safety/README.md` itself calls open:**
- 75 questions, merged from 198: EHS 34, fire marshal and city 19, fire-protection engineer 6, Kardex 6, vendors 4, Stäubli 3, BYU Facilities and landlord 3. Two more were settled.
- "No line is left unpriced" in the totals. Outside them: 8 of 28 conditional lines unpriced (room cameras, the ICP-MS acid cabinet, dewar and helium, an operational permit, visitors' hearing protection, Cr(VI) surveillance); conditional $21,596 and options $15,050; the electrical fit-out, $60,244; the door sink's tempered feed, unpriced.
- The two floor-area placeholders are "not settled here".
- 18 `ROWS_OFF_FLOOR` rows are not drawn. The ICP-MS station and BN coating hood are "not on the floor plan yet".
- `handoffs.md`'s notes for Sterling: the P2 lockout board stands in DS-1's working space; the sink count is "reconciled, not settled"; `coupling.py` still defaults to a 10 m riser.

#### Loose ends

| Item | What it is | PR / branch | On #318's branch or PR body? |
|---|---|---|---|
| #363 to #368 | Six vcl-bot dispatch issues (11-20), all open | Answered by #370, #374, #372, #369, #373, #371 in that order (#363 and #368 matched by title, inferred). All six merged 11-23 into #318's branch, so nothing auto-closed them | Yes: README cites #369 ×9, #371 ×6, #372 ×4, #374 ×4, #370 ×1, #373 ×1. The issue numbers appear nowhere in #318's body. Safe to close (inferred) |
| #407 | "Is the vertical lab worth it?", open | #410 (open); leftover `claude/issue-407-20261127-0612` | Only through #410's hand-off |
| #493 | Equipment utilization of today's lab: science used 1.7 % of business hours, 0.8 % of all hours | No PR. `claude/issue-493-20261202-1444` (`6fd28a2`) and `-1543` (`f199f8d`), `docs/equipment-utilization/` | No |
| #504 | ME 372 deck: 16 animated slides | No PR (a Create PR link was offered). `claude/issue-504-20261204-1832` (`97bdaf4`) | No |
| #505 | A student's brainstorm: Crown SP picker; fixed shelves, moving robots. 16 comments, 7 bot runs, all finished | No PR. `claude/issue-505-20261205-0205` (`3224e7c`), `fixed-shelf-lab/` | No |
| #441 / #434 | True-scale render of CB154 for MRS | #441 open, base `main`, `7088cce` (12-05 07:52), 26 comments; last request (12-05 05:12, "render latest") answered | No. The project page links it ×6 |
| #501 / #499 | Project page, merged 12-04 (`9dfe373`), `docs/vertical-lab/` on `main` | merged | #318's branch has no `docs/vertical-lab/`. The page links only the public MRS talk `eUNQRj4TdqA`. #501's body: "Unlisted videos: none are linked"; it shows local clips cut from `RR4JHfYZnk0` and `s4WpdMcxdis`. It links neither `IGm5YZ55c0I`, `q08kX-WFmWQ`, nor the public `-dwLhk5w7_0` and `d2KUxwjWkuE` |
| #490 / #491 | Skills from the MRS talk (`cad-renders`, `visual-requests`, `vertical-lab-design`) | #491 open, base `main`, `f0f6ca2`, 0 comments | No |

| YouTube ID | Thread that made it | Status as the thread records it |
|---|---|---|
| `-dwLhk5w7_0` | [issues/505#issuecomment-7429898513](https://github.com/vertical-cloud-lab/byu-vcl/issues/505#issuecomment-7429898513) | public, 3:23, 1080p |
| `d2KUxwjWkuE` | Not byu-vcl: `vertical-cloud-lab/digital-alloy-lab` PR #321 (open). In byu-vcl only in [pull/318#issuecomment-7441712880](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7441712880) | public, 8:32, 12 chapters; "still processing" when checked |
| `RR4JHfYZnk0` | [pull/390#issuecomment-7361420288](https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7361420288) | unlisted; from round 19; supersedes `Wv_pjhXhscs` |
| `q08kX-WFmWQ` | [pull/390#issuecomment-7319502565](https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7319502565) | unlisted; from round 18; supersedes `b3kamYpyCpo` |
| `s4WpdMcxdis` | [pull/406#issuecomment-7312322737](https://github.com/vertical-cloud-lab/byu-vcl/pull/406#issuecomment-7312322737) | unlisted, processed, HD; the current narrated cut |
| `_3i0YrG4JXQ` | [pull/406#issuecomment-7310834642](https://github.com/vertical-cloud-lab/byu-vcl/pull/406#issuecomment-7310834642) | unlisted; superseded, still up |
| `q-FbOyCOH5g` | same comment | unlisted; the current silent cut |
| `b3kamYpyCpo` | [pull/390#issuecomment-7236457215](https://github.com/vertical-cloud-lab/byu-vcl/pull/390#issuecomment-7236457215) | public, subscribers notified; superseded in `highlight.json` but still the public highlight |

None of these IDs is on #318's branch or in its PR body; only `IGm5YZ55c0I` is.

### B. The digital twin


#### Every sgbaird comment, and whether it was answered

**#393**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-26 02:22 | https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7180747777 | Animate the 3-D lab from the event log in the timelapse; state the render budget; 60 s unlisted preview, full unlisted re-cut, notes | Fully (`ad24508`). Stated compromise: 1,049 of 2,625 tray requests are drawn as 119 presentations |
| 11-26 02:29 | https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7180846741 | Narrate eight named places with an open local TTS; follow the DAL audit's rewording and list what was used; preview and full cut unlisted | Fully (`581821c`; nine suggestions listed). Subtitles committed only. The audit's §5 experiments not taken |
| 11-26 02:48 | https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181130853 | Round 3 as a stacked PR: physical capacity, asynchronous acquisition, interim readings, pKGFN, time-aware acquisition, fairness; 12 seeds (24 Cu) | Partly then: #394 left BOFN's 12 extra seeds and BOFN/pKGFN in the conventional lab unrun (4 seeds in #400, 16 in #405) |
| 11-26 02:49 | https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181151870 | Reword copper's result in the narrated cut as a finding under current scheduling assumptions, say a rerun is under way, re-voice, upload a new unlisted video, list changes | **Not at all.** Run 45744969773 failed at 04:14 UTC; its comment stops at "waiting". The narration at `581821c` has no "slow/scarce" wording (grep), and round 3's video replaced the cut (inferred) |

**#394**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-26 04:50 | https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7182955123 | Round 4, first version | Not by its run (45757780655 failed after 12 s); replaced by the next ping |
| 11-26 08:14 | https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7186348062 | Round 4: build-out and ramp-up, experiments from day 0, routes, wait / parallel / external-only; then provenance visits and route shares | Fully (#397, `fdcaaa4`). Every lead time a stand-in; BOFN plans on 6 seeds (12 in #405) |
| 11-26 08:14, 12:04 | https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7186348459, https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7191524501 (re-post) | Round 3 video, public, subscribers not notified, with the audit's corrections: like-for-like takeaway, lower bounds with counts, one cost basis, halfway target, median replay seed | First: not at all (run 45781437965 failed; the Opus retry was refused, https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7186416556). Re-post: partly. 7DjfEBGe4Jw has no both-labs-lean comparison (not in round 3's rows) and replays seed 0. Both closed by #400 |
| 11-26 18:18 | https://github.com/vertical-cloud-lab/byu-vcl/pull/394#issuecomment-7200301076 | Round 3b: pin the non-reproducibility, add a rerun check; lean/stocked arms four ways; event logs for every seed; fix #394's +0.17 | Fully (#400). Left: 16 copper-test rows not rerun; conventional BOFN/pKGFN on 4 seeds (16 in #405); rows reproduce only on AVX-512 CPUs |

**#400**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-27 03:16 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7208857759 | Re-cut with 3b: like-for-like first, stocking separate, where it doesn't win, replay on median seeds 0 (Al) and 5 (Cu); public, not notified | Fully as asked (97BZNOI5V1w). The seed change at day 119 was flagged; #425 later says the video "shouldn't be used" |
| 11-27 05:10, 05:32, 05:33 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210408982, https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210714633, https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210741212 | Round 5, three successive versions | Not by their runs: 45944189321, 45946370760, 45946540338 cancelled by Sterling; carried into the 05:37 ping |
| 11-27 05:13 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210453299 | Rebuild the function-network chapter to show experiments beside their data; honesty labels; private preview; reusable modules | Fully (#403). Left: PIP and DED blocks have no part; decisions on length, EDS maps and example settings unanswered (direct age was chosen in #425) |
| 11-27 05:25 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210618191 | Floor-space segment (conventional, flat automated, vertical), computed areas, Emerald Cloud Lab, private preview | Fully (PR #406). Two commits landed on #400's branch by mistake, reverted in `a2dec04` |
| 11-27 05:37 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210790439 | Round 5: ≥12 seeds (16 where possible); all money at t = 0; two years; facility day 60-100; used by rule; reorder-point stock and look-back; copper's missing shared steps; decision windows with a sensitivity; four-way table, three plans, economics; median seed for both campaigns | Partly in its run (69 runs left, https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210831346); fully after #405's fold. Still open: sensitivities with cheap policies only; fixed costs charged from day 0; the thread doesn't say DAL 283 was searched |
| 11-27 05:37 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210796066 | Note: conventional lab at most 8 atomizations a week | Fully |
| 11-27 05:41 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210847455 | Note: automated atomizer 24/7; derive the cycle from the lab's record; sensitivity derived / 3 h / slower | Fully: 2.2 h Al, 3.4 h Cu, a design target. "Current hardware" (about 1 run a day) not run in round 5 |
| 11-27 05:51 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210999554 | Note: find and fix every idle cause; idle time by station and campaign with causes; unambiguous counters | Fully for the heuristic and funnel. Copper's stretches under BOFN/pKGFN were explained only in round 6's check (20 runs at 16×), not yet from grid rows |
| 11-27 06:11 | https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7211302355 | Note: "designed" at full HPC capacity, outside pKGFN's cost; say whether more compute changes anything | Partly: round 5 tried 4× with cheap policies only. Round 6: main arms at 64×; `hpc` and `hpc256` not run; full capacity (1,920× round 5's stream) "can't be simulated" |

**#405**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-27 13:26 | https://github.com/vertical-cloud-lab/byu-vcl/pull/405#issuecomment-7219480588 | Merge and fold the six slices; BOFN/pKGFN like for like; plans with BOFN; recheck claims; only arms with ≥12 seeds | Fully (`4bb91b1`) |
| 11-27 17:46 | https://github.com/vertical-cloud-lab/byu-vcl/pull/405#issuecomment-7224770252 | Round 6, engine and grid only: money tracked; used market; crucibles; HPC beyond 4×; rows reproducible on any CPU; copper without the cap; every sensitivity with all three policies | Its run failed with items 1, 3, 4, 5, 6 done; finished on #427 (`faff23c`). Item 4 partly: "where outcomes stop changing" is left to runs not made. Reporting spend needs the analysis |

**#427**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-27 20:40 | https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7227730070 | Merge and wire #429; list stations with no used market; two-year timing runs, scale pilot, code-path check, three-day run of 87 groups; status, seconds, runner-hours, pinned command | Fully, with gaps stated: no automated GP run reached day 730; lean and wait/external priced by assumption |
| 11-27 22:46 | https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7229605203 | Note: cut GP cost without changing a result (copper's network, atomize search); checkpoint and resume; report the numbers | Partly: checkpoints done; byte-identical saving 8-13 %; copper's network not sped up; options handed back, as the note allowed |
| 11-28 01:55 | https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7232006872 | 64-point GP predictions as default; redo checks; `tier1.json`; a slices workflow to install; test its steps | Fully (`938115f`). Deviations: pin `portable` not `avx2`; all committed GP runs rechecked, not one |
| 11-28 19:12 | https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7244371613 | Answer only: why only the EDM and Instron are bought used; a proposal for after tier 1 | Fully (https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7244380497). The proposal has no recorded decision and isn't implemented |
| 12-05 17:03 | https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7441825191 | Five Dec 4 items (the plan's section 2) | Not yet: run in progress |

**Issues**

| UTC | URL | Requests | Answered |
|---|---|---|---|
| 11-27 17:45 | https://github.com/vertical-cloud-lab/byu-vcl/issues/424 (body) | Real used listings (eBay active and sold, LabX, Machinio, EquipNet, BidSpotter, dealers) for every station; new price and vendor lead; CSVs, README, screenshots | Partly (#429): 1,072 fitting listings, 14 sites. eBay blocked (HTTP 403); BidSpotter, EquipNet and Surplus Record challenged; no sold prices; most vendor leads unpublished |
| 11-27 17:46 | https://github.com/vertical-cloud-lab/byu-vcl/issues/425 (body) | One continuous two-year replay on one near-median seed; experiment chapter with direct age; capacity-matched floor space; aluminium footage; counters; cumulative spend; round switch; unlisted preview | Fully for the preview (https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7225620833). The round-6 re-render not done |
| 12-05 17:03 | https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7441826821 | Re-cut from round 6 (the plan's section 2) | Not yet: run in progress |

#### Runs that errored, and "not done" lists

| Thread | Run | What happened |
|---|---|---|
| #393 | 45744969773 | Failure; copper wording fix never delivered (https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181158404) |
| #394 | 45757780655; 45781437965 | Failure after 12 s; failure after 2 m 6 s (Fable safeguard flag, retry refused) |
| #394, #400 | 45781434089, 45874854449, 45945688950, 45946885818 | Fable attempt flagged in the first 12 s to 1.5 min; Opus retry in the same job succeeded |
| #400 | 45944189321, 45946370760, 45946540338 | Cancelled by Sterling |
| #405 | 46044437319 | Failure: Fable flagged at 48 m 59 s; Opus retry ran out of its allowance window at 20:38 UTC, checkpoint `0ee4a2e` (https://github.com/vertical-cloud-lab/byu-vcl/pull/405#issuecomment-7225679421) |
| #425 | 46044439291 | First attempt out of usage credits at 44 m 43 s (https://github.com/vertical-cloud-lab/byu-vcl/issues/425#issuecomment-7224780856); Opus retry succeeded |

Not-done lists still relevant:
- https://github.com/vertical-cloud-lab/byu-vcl/pull/405#issuecomment-7219492153: "BOFN's and pKGFN's rows on one CPU model"; "Copper's optimizers without their cap"; "Decision windows, the atomizer's cycle, used equipment and the bigger HPC pool with BOFN or pKGFN".
- https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7227739937: "No grid rows"; "No automated GP run reached day 730"; "Lean stock and the wait and external plans are priced by assumption"; "The first attempt's pilot data was never committed"; "The checkpoint's identity on a full two-year grid run was not run".
- https://github.com/vertical-cloud-lab/byu-vcl/pull/427#issuecomment-7232015269: "No batched run reached day 730"; "The conventional lab's GP runs keep their pre-batching seconds"; "The workflow hasn't run on Actions yet".
- https://github.com/vertical-cloud-lab/byu-vcl/pull/400#issuecomment-7210831346 (round 5): "a bigger HPC pool for BOFN and pKGFN; the current-hardware atomizer case (about 1 run a day); fixed costs that start as each station arrives".
- https://github.com/vertical-cloud-lab/byu-vcl/issues/424#issuecomment-7224771593: asking prices only; fault rates, freight and refurbishment tables assumed; import costs not priced.

#### The round-5 preview: where it was built, its chapters, the three timestamps

**Branch: `claude/retry-issue-425-20261127-1833`.** `out/twin5/video/twoyears_record.json@9d0e75e` records `"commit": "4bbe0d9"`, `"built_utc": "2026-11-27 19:48 UTC"`, `"seconds": 1194.0` (19:54); head commit `9d0e75e`: "built from 4bbe0d9 and up as an unlisted preview, Ty6njW-GF74 (19:54)". `4bbe0d9` is an ancestor of that branch only. `twin-video4@ad7de98` is its ancestor (it added the round switch); `twin-round5` is the base of all; `twin-round6` contains round 5 and the used-market branch but **not** the video branches.

| Item | Path (retry@9d0e75e) |
|---|---|
| Assembler | `twin/video/cut5.py` (segments `ORDER`, lines 147-148); replay `replay5.py`; inputs `data5.py`, `data.py:35-43` |
| Chapters, description | `out/twin5/video/youtube_meta_twoyears.json` (written by `meta5.py`); committed title: "Two simulated years of alloy discovery, from the day the money arrives: round 5 (preview)"; `privacy: unlisted`, `notifySubscribers: false` |
| Narration as spoken, captions | `out/twin5/video/twoyears_script.md` (77 lines), `twoyears.srt`; templates `twin/video/narration5.json`, `narration5_intro.json`, `narration5_labs.json`, `narration_exp5.json`, `narration_floorspace.json` |
| Replay seed | `out/twin5/video/replay.json`: seed **1 of 16** in both labs, both campaigns, whole replay. Automated: `r5_vertical_parallel_bofn3_reorder_s1`; conventional: `r5_conventional_external_bofn3_reorder_s1` (`out/twin5/events/<id>.json.xz`). Picked as the *automated arm's* median seed (`data5.py:110`) |
| JSON read | `out/twin5/like5.json`, `out/twin5/runs/*.jsonl.xz`, the two event logs, `video/numbers.json`, `numbers_intro.json`, `experiments/facts.json`, `footage_used.json` |
| Figures | drawn frame by frame (`figs5_intro.py`, `figs5_labs.py`, `exp_*.py`, `floorspace_cut.py`); contact sheet `out/twin5/video/twoyears_sheet.png`; `out/twin5/fig/twin5_{decisions,four_ways,idle,money}.png` are the round's, not shown |

#### Chapters

| Start | Title | Shown / said | Source |
|---|---|---|---|
| 0:00 | Two simulated years of alloy discovery: round 5 | Title; "one seed, both campaigns, both labs"; "seed 1 of 16, for its whole length" | `cut5.title_frame`; replay.json |
| 0:13 | What is simulated: the lab and two search spaces | 3-D lab, FLAIME and ONR element boxes; "Both campaigns share the lab, the atomizer and the calendar." | `compose.py:196` |
| 0:59 | Round 5: what changed in the twin | Card: all money day 0 (Al $240k, Cu $120k), facility day 60-100, used by a rule, decisions, atomizer 8/week or 24/7, HPC | `figs5_intro.py:81-101`; numbers_intro.json |
| 1:43 | The function networks: each experiment beside its data | Al design 11042, Cu design 91: composition, Scheil, AM module, atomizing (real footage), print, SEM, tensile, corrosion | `experiments.py`, `exp_*.py`; instrument simulators at full fidelity |
| 6:35 | The counters, and how to read the replay's plots | Designed/made/tested; HPC 122,880 a day, policy sees 64; 104 Al and 6 Cu tested; "not as a budget bar" | numbers_intro.json |
| 7:36 | The atomizer: a design target, next to the lab's record | 2.2 h, 76 a week "design target"; needs 6-8 crucibles, has one; record 10 runs in 43 days; 8 a week assumed | numbers_intro.json; DAL runs.csv |
| 8:11 | Day 0: the money arrives (seed 1) | Ghost lab, all ordered; spend plot with "$360k" line; seed badge | replay.json + two event logs |
| 8:36 | Day 67: the space is ready, equipment comes in | Stations appear, run by people; partner panel; "why" strips | same |
| 9:14 | Day 161: the cell is integrated | Trays and mobile units move by the run's bookings | same; lab3d5 tracks |
| 9:28 | Day 176: aluminium passes its first target | Al day 176, halfway 182; conventional 196 and 378 | same |
| 10:56 | Day 291: copper passes its first target | Cu both targets day 291, conventional neither; 11:33 "90 percent ... by day 337 ... mostly waits"; ends 0.79/0.70 vs 0.77/0.53 | same |
| 13:41 | The lab comparison, like for like | 16 seeds: Al first target a tie; halfway 1.3-1.4x; Cu 1.5-2.1x, at least 2.0-2.5x; spending; $25k vs $10k per alloy | numbers.json from like5.json, runs/ |
| 16:17 | Floor space: three labs, capacity matched | 43 instruments: 4,280 / 4,128 / 3,029 ft²; 45 trays 6,192 vs 3,029 | `floorspace_cut.py` |
| 18:44 | The takeaway | Cu sooner; Al tie; "Its two-year money is spent in about 12 to 13 months" | numbers.json |
| 19:25 | Notes: real, assumed, simulated | Three columns; "modelled noise not yet calibrated on the lab's instruments" | `figs5_intro.py:956-975` |

#### The three timestamps

Replay times were computed by re-implementing `replay5.Timeline5` and `data5.Replay5.flat/reasons` over the committed replay.json and event logs (`/tmp/audit/scripts/timeline_pure.py`). It reproduces the four committed replay chapter times to 0.1 s and the contact sheet's "Day 408" frame at 11:58.

**5:11**: end frame of the SEM part (4:34.8-5:12.8, `exp_sem.py`, title "SEM: one beam, four signals"). No voice (sem4 ends 5:09.9, mec1 starts 5:13.9). Four panels: "Secondary electrons" (the powder lot), "Backscattered electrons" (the polished section), "X-rays (EDS)", "Diffraction (EBSD)" (`SAMPLE`: "the same section"), with badges of which node takes each. Narration over this part: "In the SEM, one electron beam scans the sample line by line, and four detectors each catch a different signal." (4:35) and "The network uses three of them: satellites on the powder, the section's pores and cracks, and the grain size. EDS only checks the composition." (5:00). The tilt is on screen only as small print: "Drawn as one scan. In the lab these are separate scans: the powder lot, then the polished section, tilted 70° for EBSD." (`exp_sem.py:277-278`) and the label "sample tilted 70°" (`:409`). In the engine one booking covers both: `steps = [("prep", 1.5), ("byu_sem", 1.0), ("hardness", 0.25)]` (`twin/campaign.py:825`), charged as "section (mount, polish, SEM, EBSD, HV)".

**11:32**: lab day about 343. Line rep7 starts 11:32.7: "Now both curves are flat. With all of its money there from the start, this lab has spent 90 percent of its two years of money by day 337, and from here it mostly waits: the line under each plot says why. The conventional lab is still spending." On screen: spend plot with the dashed line "two years' money, all at day 0: $360k" (`replay5.py:747`), marker "90 % spent by day 337" (`:763`, `PCT_SPENT = 0.9`, `:707`), legend about "automated $326k", "conventional $174k". Strips (automated lab only, `replay5.py:644`): Al "flat since day 264. Why: too little money left to start new alloys ($15k of $240k)"; Cu "flat since day 291. Why: too little money left to start new alloys ($19k of $120k)" (`data5.py:351-360`).

**11:54**: lab day about 397 ("Day 396 of 730 (year 2)"), no voice (next line 13:17.7). Same limit line and marker; legend about "automated $339k", "conventional $190k". Al strip: "flat since day 264. Why: stock: [aluminium rod, a Ce item] and more (due day 559)" (item wording inferred; keys `al_bar_hp`, `al_ce20`). Cu strip: "... too little money left to start new alloys ($13k of $120k)" then "and a 30-day immersion (day 10)". From day about 515 the strips read "the money is spent ($237k of $240k)". The video dates the same event three ways: day 337 (this seed, both campaigns pooled, 11:33), days 402 and 371 (arm medians per campaign, 15:37), and "about 12 to 13 months" (19:12).

What produces it: `BUDGET = {"flaime_al": 120_000.0, "onr_cu": 60_000.0}` a year (`twin/bench.py:27`) times two years (`twin/bench5.py:137`); refusals in `Campaign.submit3` (`campaign.py:466`), `Campaign5.wip_reserve` (`round5.py:699`), the reorder rule's three money rules (`round5.py:389`, `_reorder` `:612`); the idle cause "money" (`round5.py:1383-1391`). The run ends at $238,899 of $240,000 and $119,916 of $120,000; the conventional lab's at $188,237 and $93,818.

#### Points (a)-(f) in round 6, and the "one switch"

| Point | In `claude/twin-round6`? | Where |
|---|---|---|
| (a) failed vs abandoned, redo routine | Not at all (inherited behaviour only) | `round4.py:524-536` automatic redo; `campaign.py:652-667`; no failed/abandoned count per trial, no threshold routine |
| (b) seeding, literature search | Not at all | Policies start from reference alloys plus Sobol designs (`opt/policies2.py:381-398`, `N_INIT = 8`); `seeding.py` unused |
| (c) EBSD at 70° as its own setup | Not at all | `campaign.py:825`; `instruments/ebsd.py:57` "on the SEM station; one map per part (assumed)" |
| (d) money not limited | Yes | `round6.py:59-104`; spend by category `r6.spend`, `campaigns.<k>.spend_to_target`, `per_alloy` |
| (e) noise, validation | Not at all | All 18 instrument measurements carry modelled error (`instruments/__init__.py`). No random draw in: LPBF build truth (`truth_al.py:169`, `rng` unused), DED deposit (`truth_cu.py:147`), heat treatment and strength (`truth_al.py:193`), corrosion truth (`truth_cu.py:241`), open-CALPHAD node ("deterministic, biased", `truth_al.py:90`). No furnace simulator. No validation section in the notes |
| (f) why each lab stops, waits, spends | Partly | `idle_report6` with `could_start` and a flag, both labs; daily log `round6.daily` (`asked, held, pending, proposed, spent, st`). Nothing turns it into words for both labs |

**The switch** is the environment variable `TWIN_VIDEO_ROUND` (`twin/video/data.py:35-43`; `cut5.py:3`: "6 re-renders the same cut from round 6's results"): it sets `out/twin<R>`, `twin.like<R>`, `twin.bench<R>`.

| Input the cut reads | On `twin-round6`? |
|---|---|
| `twin/video/cut5.py` and 29 other modules and narration files | No. Only on the retry branch; PR 428 is based on round 5, not round 6 |
| `twin/like6.py` (`load_all`, `gk`, `median_seed`, `arm_stats`, `to_target`, `counters`, `HORIZON`) | No: "The analysis module for round 6's rows ... belongs with the grid's results" (`notes/twin_round6.md:542`) |
| `out/twin6/like6.json` (`targets`, `four_way`, `arms`, `policy_effect`, `economics`, `used`), tables.md | No |
| `twin/bench6.py` `run_id` | Yes (`:112`) |
| Rows `out/twin6/runs/` | Yes: 192, in 16 unfolded slice files; block `r6`, no `budget` |
| Event logs for the replayed seed | Yes (192 logs). Key `round6`; its daily entries have no `budget_left`, so `data5.py:351` (`dl["budget_left"]`) would raise (inferred, not run) |
| Round constants for the cards | `figs5_intro.py:162` reads `ATOM_MANUAL` from `twin.round6`, which does not define it (inferred, not run) |
| "What changed" card and line chg1 | `CHANGES` has round 5 only (`figs5_intro.py:81`, fallback `:536`): round 6 would show round 5's card |
| No-limit wording | Present as `alt` lines for mon1, mon2, take3 (`narration5_labs.json`); rep7 drops out (`when: money_story`); spend panel hides the limit line when a row has no budget |
| Worded claims | `numbers5.claims` fails on purpose where an outcome changed (copper lead, row 16) |

So a re-cut needs: the fold; `like6.py` and `like6.json`; the video branch merged onto round 6; the two code fixes above; a round-6 card and lines; a new replay seed chosen for both labs; the 3-D track and speech rebuilt; and new wording for (a)-(c), (e), (f), which no round has data for.

### C. The LPBF videos


#### Videos 4a and 4b, Blender, and what Unreal needs

**Where the drafts live**

- `lpbf-videos/previews/video4a_v2_contact.jpg` (`2b75357`) and `video4b_v2_contact.jpg` (`3db99e5`, unchanged since), twelve frames each. I viewed both: flat-shaded stage-1 frames, no text.
- 4a's draft is 640×360, 10 frames/s, 437 s (reply). 4b's audit covers 6,441 frames, about 215 s.

**What they change from the Unreal cut of video 4** (`1sH-XdKgwCQ`, 5:11, 9,327 frames)

- The charge station is inside the enclosure; the old cut dosed outside and carried a crucible in through the curtain.
- Four Al cups are dosed, plugged and pressed; the old cut dosed one crucible from three hoppers.
- The arm works the furnace and the container, which closed on their own before.
- Camera units on the rePowder; a brush and a widened trough in place of the vacuum; arms re-routed and audited.
- New video 4 runs 10 to 11 minutes, about twice the old one (inferred from the frame counts).

**What remains before a final render**

1. Sterling's answers: beat 10's jar swap (leave arm 2's storage block off, or redesign the jar seats), the listed assumptions, and the go-ahead to rent a GPU.
2. 4b's 213 colliding frames (beats 3, 6, 7, 9, 10; two joint moves with no clear path), 4a's one frame, and 4a's weak shot at about 250 s.
3. Points 9 to 11, if wanted.
4. A 1080p30 stage-1 render with `check_text.py`; none exists for the reworked cut.
5. Videos 2 and 3: the shared set now defaults to the doser inside (`LPBF_DOSER=inside`), but their scripts were not touched or re-run.
6. The Unreal route below.

**Is there a Blender route?** In code only.

- `lpbf-videos/blender/render_record.py` (Cycles, 48 samples with denoising, GPU or CPU, resumable) reads the same scene records, so it needs no cook, bundle or Epic account.
- It was tested on the runner's CPU ("a recorded scene path-traces correctly") and never run at scale. The one paid Blender start shut itself down at 0 credits.
- Time: only an unmeasured estimate, "roughly two to three GPU hours (140 to 215 credits)" on an L40S for the original four videos.
- Quality: only Sterling's brief, that without an Epic account Blender would be "higher quality, path-traced, with real materials", and "Ask here if Unreal would make a big difference." No comparison was made.
- It is unchanged since 2026-11-30, so it has none of the Unreal-side fixes such as the chamber fill light (inferred).

**What the Unreal pass needs to re-run** (`lpbf-videos/unreal/README.md` at `2b75357`)

- **Export, with no Blender step:** record each stage-1 script (`LPBF_RECORD=rec LPBF_RECORD_ONLY=1`); `cook.py` makes a bundle (`meshes.glb`, `scene.json`, `anim.bin`); `check.py` must print `all checks passed`; `pack_bundle.py --upload` puts it under `unreal/` in the public dataset `byu-vcl/lpbf-videos-stage2`. `blender/export_record.py` (USD, FBX) was the earlier hand-off.
- **On the GPU box:** `box/setup.sh` (needs a full commit hash), `engine.sh`, `fetch.sh`, then `chain.sh --matkeys --look look.json`: `ue/build_scene.py` builds each scene, Movie Render Queue renders it, ffmpeg encodes. `ue/project/` holds only `Lpbf.uproject` and two config files.
- **Stale for 4a and 4b:** the bundles, and `look.json`'s fill-light keys for `video4b_print`, made from the old cut's brightness; `fill_keys.py` remakes them from a first render.
- **Tied to Higgsfield:** `unreal/runner/` and `box/AGENT.md` (its chat agent, driven through the CubXL Pi's browser). `box/*.sh` is plain bash for a Linux box with an NVIDIA card and Vulkan.
- **The engine:** Unreal 5.8.4, a 37 GiB zip, 72 GB unpacked in 16 minutes, then 6 minutes of shader compiling. Epic's sign-in fails from a datacenter address even with a person solving the puzzle; what worked was a person signing in on their own computer and passing on the pre-signed download link, good for under an hour. The unpacked engine sat on the Higgsfield machine's disk, so a new service starts from the download (inferred).
- **GPU time:** an RTX PRO 6000 (16 vCPU, 64 GiB) at 112.32 credits an hour; no L40S would start. 2 h 43 min (305.08 credits: engine, fixes, all eleven scenes; the renders took 75 minutes) plus 45 min (83.57: fill-light re-renders, 5,748 frames), after 44 minutes on 2026-11-30 with no render. About 4.2 GPU-hours.
- **Rate:** 0.13 to 0.2 s a frame for one scene, 0.2 to 0.33 s each for two side by side (1080p, 8 samples).
- **Cost:** 457.11 of the 500 credits approved (471.79 with the first attempt); balance 738 on 2026-12-01; no dollar figure in the thread. Its figure for a full re-render: "about 85 minutes of machine time, roughly 160 credits". New 4a plus 4b is about as many frames as that whole render (inferred).
- **Known, not fixed:** every picture is one frame late (video 1's labels lead by a frame); the shader cache is not kept; a 30 s wait at each editor start.

#### Unanswered and unfinished

**sgbaird comments not acted on**

| Comment | Quote | What is missing |
| --- | --- | --- |
| 2026-11-30 12:34, <https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7278630864> | "Video models. Use them as a polishing pass, conditioned on your renders" | Never done; both later reports list it as not done. |
| 2026-12-03 09:34, the review | points 9 to 11 and 14 | See the plan's section 5.2, plus the Unreal re-render. |
| 2026-12-01 05:38, <https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7301986728> | "suggest a one-line fix for PR 441 (skip posts inside openings)" | Suggested, never applied. PR 441 has since redrawn the enclosure (`63b5398`, 2026-12-01), so the fix is moot there, but the videos pin PR 441 at `afa65c6`, now 64 commits behind. |

**Asked of Sterling, no reply**

- Delete `us9LYOtRNdk` and `tdc-mV19k20` (<https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7301999492>); both are still up.
- Delete the dataset's `unreal/island-layout/` folder (<https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7279625191>); still there.
- Everything the 2026-12-03 reply asks: beat 10, the assumptions, the go-ahead.

**Runs**

- No run ended in an error with work left behind. Of seven runs, six ended `success` and one (46419247379) was cancelled by Sterling after four minutes.
- Three "error" or warning comments are first attempts that the same job retried on another model, and each retry finished: <https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7278646600>, <https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7283299809>, <https://github.com/vertical-cloud-lab/byu-vcl/issues/444#issuecomment-7287469362>.
- The open work is the 2026-12-03 run's own list:
  - "Unreal re-render of 4a and 4b: it rents GPU time, so it waits for your approval."
  - "Videos 2 and 3 predate the doser moving into the enclosure and would need re-rendering to match."
  - "One weak shot in 4a".
  - Unchecked boxes: "Video 4b collisions: 7.1 s left" and "Cleaning the atomizer's chamber isn't shown."

#### Which DAL version the videos import

- **Pin:** `lpbf-videos/fetch_sources.sh` has `DAL_SHA=7a922200248bf3738292032c9b099b9b22bee821`: digital-alloy-lab PR 266's branch at `7a92220`, 2026-11-30 13:41, "build video version 4 renderer". The first commit pinned `f301ef1`; `cbd7830` moved it. Every branch of the stack has this pin, and #449's label names come from it.
- **What is imported:** `desktop-lpbf/cad/lpbf_low.py`, tessellated by `lpbfvid/build_printer.py` with the logo debosses off (video 1 also leaves out the Kardex tray), and the plate fingers from `analysis/robot/eoat.py`.
- **DAL PR 266 today:** open, unmerged, head `61c286c` (2026-11-30 14:49), with no commit or comment since.
- **The pin is three commits behind:** `70f8a62`, `4faec7b`, `61c286c`. They add documentation, the rendered version-4 files, and +8/−5 lines in `render_build.py` that move the person and camera in the closing turn. `lpbf_low.py` is unchanged, so **no CAD change is missing from the videos.**
- **DAL's `X_4BOucR8GU`** was rendered at `70f8a62`, one commit after the pin, so video 1's closing turn has the earlier person and camera placement (inferred).
- **Before bumping the pin:** `video1_build.py` keys its pacing to `(function, line)` in `7a92220`'s `render_build.py`, for example `("chapter_tray", 1550)`. The later edit shifts those lines (inferred).
- **Not in the pin, and never merged into PR 266's branch:** DAL PRs 281 (in-situ monitoring), 294 (fast track) and 270, and the `claude/issue-260-r10-*` and `r11-*` branches. All were last committed between 2026-11-19 and 2026-11-28, before the pin.
- **The other two pins are staler:** PR 318 at `0425020` (2026-11-26; 142 commits behind this checkout) and PR 441 at `afa65c6` (64 behind).

### D. The desktop LPBF system (DAL)

Numbers in this part are DAL's.


#### Other threads that bear on the printer

**Stacked on #266's head:** #270, #281, #294 only. All open, none merged into #266. Eight loose branches `claude/issue-260-r10-{ae,bwlight,cooling,fab,plume}` and `-r11-{bulkhead,cfd,fab}` are #281's worker backups: each is 0 commits ahead of #281's head; no PRs.

| # | Type, state (updated) | Title | Relevance |
|---|---|---|---|
| 269 | issue, open (12-05) | Atomizer Collection Cup Failure And Prevention | Parent of #302/#331. Atomizer side only. |
| 133 | issue, open (11-28) | Potential acquisition of a laser powder bed fusion printer | Buy-instead-of-build thread (52 comments, 1 since 11-15). Feeds #245, #166, #193. |
| 245 | PR, open (11-09) | Add desktop LPBF (Al) and DED (Cu) printer surveys | 14 commercial desktop systems; background to #260. |
| 243 | PR, open (11-28) | Add M2 single-track pilot and schedule (stainless steel, BYU Concept Laser M2) | The existing-machine route (49 comments). Only DAL thread matching "depowder". |
| 175 | PR, open (11-28) | Sieve order for atomized powder: No. 60 scalp + 20–63 µm LPBF cut (#152) | Defines the cut that feeds the printer; #266's DEM assumes "sieved 15–63 µm" (`powder-spreading.md`:76). |
| 305 | issue, open (11-30) | ITAR | Reply says #266 "already has a co-axial photodiode. Adding closed-loop control would make it 2B910 hardware": https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/305#issuecomment-7286374112 |
| 310 / 312 | issue / PR, open (12-02, 12-03) | Skills from the MRS talk… | `machine-design-visuals` skill "covers the desktop LPBF work in #260, #266, #281 and #294". |
| 313 / 316 / 322 | issue open / PR **merged 12-03** / PR open (12-05) | Project page for this repository | Public page has a desktop-LPBF section; needs updating if the design changes. |
| 324 | issue, open (12-04) | ME 372 today: animated simulation visuals… | Slides on "our custom desktop LPBF machine only", sources pinned to #294's 555a01d; branch `claude/issue-324-20261204-1832`, no PR. |
| 319 | issue, open (12-02) | Magnesium LPBF printing | Would add Mg powder safety and handling requirements (not read). |
| 277 | issue, open (11-28) | New Alloy Discovery Campaign | Kickoff transcript: a small plate rules out "tensile tests in an accepted form": https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277#issuecomment-7123432962 |
| 120 | issue, open (11-28) | Advanced Materials collection article | Figure plan counts on the printer; "The desktop LPBF hasn't been ordered.": https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/120#issuecomment-7226072350 |

Context only: #320 / #321 (advanced-manufacturing survey), #284 / #285 (Al LPBF workflow figure, benchmark alloys), #234 (cleaning sieves, 11-04). Searches for "powder recovery" return nothing. "brush" matches only atomizer and sieve threads (#309, #234, #231, #175; judged by title, not opened).

#### #266 in detail

- **PR body** is still the 2026-11-13 first-pass text ("First pass at a lab-built desktop LPBF machine…", "39-line BOM", "Not yet quoted or reviewed by BYU's Laser Safety Officer or EHS"). It names no version. On the head, README's status block stops at "Round 6 (2026-11-25)", `followup-checks.md` §0 runs to "Round 10 (2026-11-27)", and `build-sequence.md` has "Version 4, 2026-11-30".
- **Where things live** (under `desktop-lpbf/` on the head):
  - **Design:** `README.md` (index, concept), `low-profile.md`, `modules.md`, `hot-swap.md`, `operations.md`, `robot-ops.md`, `followup-checks.md` (round log). Model: `cad/lpbf_low.py` with `modules_low.py`, `automation.py`, `module_params.py` (276 parts at round 6; last changed 93adcd2, 11-27). STEP: `cad/out/desktop-lpbf-low.step`.
  - **BOM:** `bom.csv`, 64 lines, $76,339–161,155 (`completeness-audit.md`; README §6 still prints $70,478–154,119). Last changed ccb2d9d, 11-25. Side lists: `electrical-bom.csv`, `optics-bom.csv`, `fasteners.csv`, `tooling-bom.csv`, `robot-tooling.csv`.
  - **Drawings: no shop drawings exist on the head** (no PDF or DXF in the tree). There are two STEP exports, 21 tooling STEPs (`analysis/out/assembly/tooling/`), electrical diagrams (`analysis/out/electrical/single_line.png`, `interlock.png`, `panels.png`) and CAM output (`analysis/out/machining/`).
  - **Animation:** `build-sequence.md`; renderers `cad/render_build.py`, `render_machining.py`, `render_scale.py`, `render_low.py`; outputs in `cad/img/sequence/` (`build-v4-1080p.mp4`, `build-v4-sheet.jpg`). The committed `build.mp4` and GIFs are still v3.1 (880 × 540); the 4K file is only on YouTube. Robot build: `robot-build/video.md`, `cad/robotbuild/`, `cad/img/robotbuild/robot-build.mp4`.

| Date | Step |
|---|---|
| 11-13 | First pass from #260 (README, 39-line BOM) |
| 11-17 | PR opened; CadQuery model (120 parts); low-profile layout on a VLM tray (564 mm tall); heated plate, Ø25/50/75 modules, S/M/L reservoirs |
| 11-19 | Real fasteners, hot-swap study; build animation v1 (ZGwjNoBWEmw) |
| 11-20 | Follow-up checks; round 3: chamber becomes a through-frame plus bolted floor plate, nothing needs 5-axis |
| 11-22 | Round 4: electrical, optics, outsourcing quotes, BOM audit; animation v2 (13vLrdFv0to) |
| 11-23 | Round 5: overflow jar comes out by hand, six liners, logos, OEM parts |
| 11-25 | Round 6: zero-point clamps, jar moved with a robot grip fin; animation v3 (54KqThbeVOg, 3:24); round 7 robot-build video (23:12, not uploaded) |
| 11-26 | Round 8 robot-build (33:17, not uploaded) |
| 11-27 | Round 9 (B9k2RO6CxCM, 40:57); v3.1 (lZLwp2oRw0w, unlisted); round 10 (s2SrsYvCxkE, 40:09) |
| 11-30 | Animation v4 (X_4BOucR8GU, 4K, 2:54, nine chapters) |

- **Its own open items:**
  - **Round 6 "Decisions for Sterling"** (`followup-checks.md`; no later comment answers them): LED bar outside the chamber; the upper inlet slot's feed and a larger blower; "how the funnel drains the slot's back end"; the jar's toggle clamp for robot tending; door hinge or latches; gland plate; S25's handle. 23 hand operations still fail on M50.
  - **README §7:** is a PRC laser acceptable; which plate size the coupons need; LSO and EHS contacts; the go/no-go week.
  - **Every round:** nothing built, quoted by a shop, or reviewed by the LSO or EHS.
- **Last three claude comments:**
  1. v4, 11-30: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279641493. Done: all five asks (4K, MakeHuman person, fixed cameras, machining 46 s instead of 82 s, story kept). No not-done list.
  2. Round 10 result, 11-27: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7228246235. Done: 27,256 frames audited, 0 real clipping; F15, F26, F27, F57 by robots; F18 3 of 4 screws. Not done: F35, F39 and F18's first screw by the robots; one 1.8 m MiR reverse; the screw presenter's nest not in the frames; the YouTube description miscounts frames.
  3. Round 10 first attempt, 11-27: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7224780334. Progress checklist only; ended out of usage credits; the same job's retry produced item 2.

#### Sterling's requests since 2026-11-20

All 73 comments on #266 are sgbaird (37) or claude[bot] (36). No student commented on #260 or #266; machinist feedback is quoted by Sterling.

| Thread, date | Request (URL), gist | Answer |
|---|---|---|
| #260, 11-19 | https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025709787 Add narration, re-time, upload unlisted. | **Not at all.** Run 44642216392 cancelled 11-20 00:39; checklist stuck at step 1 (https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7025716780); no narration files on the branch. |
| #260, 11-20 | https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260#issuecomment-7050711391 "Reaffirming the move to #266". | Note, no request. |
| #266, 11-20 04:15 (retry 13:45) | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030220919 Follow-up simulations, machining-aware CAM, tooling BOM, DEM, Edison, seals, used and cheaper-part costs. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336 (first run's runner died at 86 min). Rest closed in rounds 3–6. |
| #266, 11-20 21:25 (retry 21:59) | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050992244 UR12e/MiR250 as in byu-vcl PR 318; machinist's worries (big first part, 5-axis, gasket collisions); robots assemble and machine; safety; re-run all. | **First run errored at 29 min, out of `opus` credits** (https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050999496). Retry partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464 |
| #266, 11-20 21:34 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051167176 Refine OEM part models from photos and video; deboss VCL logo and Y. | **Errored at 19 min, out of credits, pushed nothing** (https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051174281). Done late, partly, in round 5; video reconstruction "out of proportion by 26 %". |
| #266, 11-22 05:13 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074629386 Fix the install error; finish what was left; outsourcing quotes; electrical (PCBs?); optics. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074633142 |
| #266, 11-22 05:15 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074645507 Upload public, no notification. | Fully (v2): https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7074649695 |
| #266, 11-23 22:11 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115442509 Human looks weird; vacuum tightness without the solid block; pump type; effect on prints. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115451996 (dry scroll roughing pump, no turbo). |
| #266, 11-23 22:13 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115494383 Do round 4's not-done list. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115502251 |
| #266, 11-25 00:31 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148602067 Do all of round 5's not-done; re-upload; his views on LED bar, zero-point clamps, collimator, Y. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7148609990 (v3). Its "Decisions for Sterling" are unanswered. |
| #266, 11-25 05:10 (retries 20:55, 21:11) | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153522857 Video of two mobile manipulators doing all machining and assembly; running cost new vs used; lead times; labour for the 287 h. | **First run out of credits at 09:14** (https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153529041); a retry **errored after 2 s** (https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174385953). Round 7 partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174733745 |
| #266, 11-25 05:12 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153551935 Human still weird. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153557882 |
| #266, 11-25 05:15 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153592862 Is a chamber camera built in; high-speed video, pyrometer, metadata. | Fully as an answer: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153599208 ("none of this is in the CAD model or the BOM"). |
| #266, 11-25 06:20 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7154686793 New PR fleshing out monitoring. | Fully, in #281 (unmerged draft). |
| #266, 11-26 03:42, a Fable run (retry 06:47) | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181947370 Moonwalk, motion sickness, collisions, dummy tool paths; two-person lift; arms in tandem. | **Errored at 33 min (`fable` credits)**: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464. Round 8 partly; fixed by round 10. |
| #266, 11-26 03:43 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181972236 New PR on designs reaching a working machine in 3–6 weeks. | Fully, in #294 (unmerged). |
| #266, 11-27 07:36, 07:42 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212737569 Deal with the above; use the full 6 h. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212744409 (234 real-clipping pairs, five failing steps left). |
| #266, 11-27 07:39 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212680342 Standing rule: YouTube public without notifying for major changes, unlisted for small ones. | Fully; recorded in `robot-build/video.md`. |
| #266, 11-27 17:46 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7224771273 Round 10: no real clipping; robots do the five failing steps; new upload. | Partly (the last three comments above, items 2-3). |
| #266, 11-30 13:17 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279628182 v4 for the MRS talk. | Fully. |
| #249, 11-23, 11-26, 11-27 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249#issuecomment-7116525858, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249#issuecomment-7184315334, https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249#issuecomment-7212583321 Run the CFD and combine; write our own model; do its not-done items. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/249#issuecomment-7212591506 (one run out of credits at 07:04 on 11-27). |
| #281, 11-25 (three pings) | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7174723320 Continue the monitoring run. | Two starts errored at 0–2 s (out of credits); then fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7174732859 |
| #281, 11-26, 11-27 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7184966968 Do all "Not done". | Fully against that list, after two runs ran out of credits: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7215165024. The PR body keeps a new not-done list (guard floor cover, AE spring and quote, BW light rating). |
| #294, 11-26 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7183343482 Model FT-0, FT-1, FT-1V and the progression. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7183349181 |
| #294, 11-27 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941 "quite lazy"; use 6 h and the parent PR's latest results. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7215694931 |
| #294, 11-28 | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237099555 Do "What wasn't done" where possible. | Partly: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237788042. Video still on the round-1 model; foot plates, FT-1V brace, door clamps and vent not drawn; nothing timed. |
| #269, 12-04 (a student) | https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269#issuecomment-7422436070 a student: flange OD 75.89 mm, mouth ID 48.88 mm, height written "24mm". | Fully: B′ redesign reads 240 mm off his tape photo: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269#issuecomment-7432378942 |
| #269, 12-05 06:05 | https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269#issuecomment-7433094743 Animate making the cup and repairing the stock one; exact links and prices. | Fully: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269#issuecomment-7433101602 → #331. |
| #331, 12-05 15:52, medium effort | https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331#issuecomment-7440819709 Embed the GIF and steps; why so expensive. | Fully in 1 min: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/331#issuecomment-7440827900 ($507 had counted only priced lines; cup parts $392; about $530 is tooling). |

PRs #270 and #302 have no comments.

#### Brush-based powder recovery

Sterling's remark: https://github.com/vertical-cloud-lab/byu-vcl/pull/488#issuecomment-7373873181 ("a better way to collect the leftover powder that reduces cross-contamination… using a brush of some kind. That might warrant a modification of the LPBF system itself").

**No DAL thread covers it.** #266's docs describe the current powder path as follows:
- README §3.3: "**Small overflow.** It is sealed and recoverable, because every gram of a new alloy matters."
- `modules.md` §4: "At the end of a build, the recoater sweeps loose powder into the overflow." And: "the overflow jar is weighed after each build to close the mass balance."
- Operation U4.8: "Sieve (63 um) and return powder in the glovebox; log mass". `powder-spreading.md`: "**Sieve the overflow** before reuse, since it is coarse-enriched."
- `requirements-later.md` §4, plate removal route 1: "**Through the door, after vacuum depowdering.** This is the simplest." Cleaning: "a floor sloped to the overflow… a KF-25 port for a HEPA vacuum wand, and argon sweep jets".
- `hot-swap.md`: "**Not solved: the funnel can't drain the slot's back end by gravity.**" Options, "none drawn": a pneumatic vibrator, an argon pulse, or "A slot-length overflow bin instead of a round jar". "Decide before the funnel block is machined."

What a brush would touch in the current design:
- **Recoater:** BOM M5 already lists a "carbon-fiber brush" blade cartridge (for spreading; the model's default is the HSS blade). Cartridges sit on 2 × Ø3 dowels and 2 ball plungers, robot-swappable.
- **Overflow:** a 104 mm slot at x 90–110, a 316L funnel block whose pocket slopes 13°, and a KF-40 2.5 in 316L cup of about 104 cm³ on a toggle clamp with a grip fin (BOM M4). An L75 build fills it after about 22 mm, and removing it vents the chamber. The robot can't open the toggle clamp yet.
- **Chamber floor and walls:** flat blade path (|y| ≤ 52 mm), 5 mm coves, six 0.5 mm 316L lift-out liners kept per alloy family.
- **Vacuum cleaning it would replace or precede:** robot job "Chamber vacuum, 3 lanes (wand from the MiR cradle)" passes, but "**The vacuum misses one strip**… under the dose chute (x < −60 mm, |y| ≤ 50 mm)". BOM A2 carries the vacuum (McMaster 5572N116, $3,189.78; alternative "Ruwac MX200 wet immersion separator (quote; recommended for Al)").
- **Build module:** the plate's carbon-filled PTFE rim wiper and the plate rising 8 mm above the floor at unload.
- **Collection cup:** no interface with the printer.
