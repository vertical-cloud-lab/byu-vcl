# The prompts, in order

Every prompt is quoted verbatim, whole or by its key lines, with a link. Times are UTC. Run time is the
job's wall time, and cost is the SDK's `total_cost_usd` (not billing). ★ marks a prompt that moved the
design, ↺ a change of direction. The logs keep no transcripts, so what a run did comes from its reply,
commits and files.

## Contents

1. [#303: from a slide-style GIF to rounds 1–3](#303-from-a-slide-style-gif-to-rounds-13)
2. [#318: rounds 4–19](#318-rounds-419)
3. [#329: the GIF for the organisation's page](#329-the-gif-for-the-organisations-page)
4. [#353: automating the atomizer](#353-automating-the-atomizer)
5. [#393: the digital twin and the schedule model](#393-the-digital-twin-and-the-schedule-model)
6. [Every change of direction](#every-change-of-direction)
7. [Prompts that didn't work](#prompts-that-didnt-work)

## #303: from a slide-style GIF to rounds 1–3

**Oct 27, the issue body** ([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303)):

> @claude animated visualization similar to the one on the org page, done in a similar style to the many cases across this repo, DAL, and powder-doser. GIF and MP4. Assembly and disassembly. Real equipment models (model these individually, get real ones where possible)

The page's GIF was a 2025 slide-style schematic: boxes for storage, an elevator and an operation table,
a mobile cobot. Run [40553358440](https://github.com/vertical-cloud-lab/byu-vcl/actions/runs/40553358440),
55 min, $8.70: a Kardex Shuttle XP 500 built from the brochure's figures, three trays, a small arm, and
assembly, operation and disassembly at 1280 × 720 and 15 fps ([`ba6c6f0`](https://github.com/vertical-cloud-lab/byu-vcl/commit/ba6c6f0)).
The vendors' STEP files were fetched and hash-checked at run time, not committed.

**★↺ Oct 27, round 2** ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/303#issuecomment-6450434552)), key lines:

> The visualization with the robot arm is kind of silly. The robot arm should actually do something.. not just move side to side. Demonstrate an actual workflow here. Bring in the latest multi-doser design (there should be CAD for this) from powder-doser repo. Assume the large bay opening, and double check against official kardex images and visualizations to help fine-tune the VLM model.
>
> The animated 3D visualization should show the equipment being loaded onto the trays one at a time at the beginning, before showing full workflows.
>
> The mobile base for the piper looks weird. Put a UR10e or a UR7e in there instead, depending on what seems better from an overhead clearance and access standpoint.

97 min, $28.48 ([`516f796`](https://github.com/vertical-cloud-lab/byu-vcl/commit/516f796)). The arm was chosen
by measurement: `reach.py` parked each candidate where the animation does and asked its inverse
kinematics. A UR10e reached 83 % of the tray's depth, a UR7e 31 %, a UR3e 3 %. Checking against the
maker's order sheet found that "The multi-doser is 3.5 mm too tall for the opening". The same text had
been posted 86 s earlier without `@claude`, and started nothing.

**★ Nov 3, round 3** ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/303#issuecomment-6610848755)):

> @claude add a bunch of other modules on there, using real models as much as possible:
>
> Total: Three OT-2's, Three CubXL-s, 3 H2D's, 3 A2Ls, 3 A1 Mini's
> [...]
> Is that vial oriented the correct way for the multi-doser?
>
> Also show a visualization of this scaling to 50 ft up, and having an array of VLMs serviced by a rail

74 min, $20.58. "**No, round 2 had it wrong.**" (the vial turned with the gripper and lay on its side).

**Nov 3, ten minutes later** ([comment](https://github.com/vertical-cloud-lab/byu-vcl/issues/303#issuecomment-6611069263)),
a list of fourteen instruments to model, starting "@claude try to make/get some renders of the following".
49 min, $49.41. OpenFlexure microscopes came from their own OpenSCAD at pinned tags; for the rest,
"**No other maker offers CAD freely.**" The reply warned that the two runs' branches "will clash";
only this one was carried on. #318 was opened from its branch, and the issue closed the thread:
"Moving conversation to PR".

## #318: rounds 4–19

51 runs, 106.9 h of job time, $3,412 over the 43 runs that logged a cost. One long-form video per round from Nov 4.

| Round | Prompt | Video | Run |
| --- | --- | --- | --- |
| 4 | ★↺ [Nov 3](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6613794646): "I want to see the entire lab getting set up from scratch as well" ... "I want rendered visualizations for each of the machines and demonstrations of full workflows (where you show what's actually happening on the inside, fading out what's around it ...)" ... "Show a version that assumes a mobile manipulator in more of a warehouse setting." | clips | 117 min, $129.09 |
| – | ★ [Nov 3](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6615464100): "instead of a vial - it should be the charge cups (high-purity Al and Cu ones) and adding the plugs inside the charge cups should be part of the visualization. Remember, we want to see the full alloy workflow going on, start to finish" | clips | 90 min, $39.48 |
| – | ★ [Nov 3](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6615639964): "the amount of sheen is a bit distracting. Looks like early 2000's renders. ... The furnace door swings the wrong way ..." The agent then reviewed 28 other models and "found faults in all but three" | clips | 110 min, $52.23 |
| – | ★ [Nov 4](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6622322875): "You could see if you could register the model to frames at different angles to help with refinement." `register.py`; "the polisher in your SOPs is a LECO PX500, not the Buehler EcoMet 30 that was modelled" | | 80 min, $75.87 |
| 5 | ★ [Nov 4](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6622599733): "We can atomize far more than 80 grams. We load multiple charges into the crucible (4)" ... "couldn't you use something like mujocu (sp?) to simulate this?" ... "this would be a good time to cut back and forth from the real atomizer videos we have." | 11:09 | 138 min, $166.21 |
| – | ★ [Nov 4](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6623032979): "the robot arm didn't respect collisions with itself, at all. Passed through the MiR250 and collided with the vial holder." A collision checker, a planner, an audit; 130 of 1,140 frames → 0 | | 123 min, $41.99 |
| 6 | ★ [Nov 4](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6624668119): "bring all disparate changes together in a single, long-form render (e.g., 10-30 min video, with chapters)" | 35 min, 39 chapters; every later round kept the format | 144 min, $140.28 |
| 7 | ★↺ [Nov 4](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6638658450), about 30 points: "Assume UPS for now", "Let's remove the retractable line option for now. It overcomplicates things for now.", "Just stick with the mobile manipulator setup.", "I got as far as 14:18 into the video." | 41:31 | 169 min, $250.68 |
| 8 | ★↺ [Nov 5](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6646276541), about 30 points: "In 9:09, suddenly the VLM only has a few things on board", "multi-colored candy... keep it all gray", "Rather than a bunch of individual videos, better to do kind of what you did with one long video.", "Take your full three hours." The runner was shut down twice. Then "@claude:medium why did it fail again?" (59 s, $1.11) and [the retry](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6662117390): "pick up round 8, at most 3 renders at once ... I upped the time limit to 6 hours" | 53:26 | 337 min, $222.21 (the retry) |
| 9 | ↺ [Nov 5](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6671706461): "What's with the technicolor jars?", "28:08 that vacuuming seems pretty clearly to have interference with the machine.", "The angle and transparency at 32:20 is off." Out of credits at 34 min; "continue" | 57:25 | 295 min, $186.89 |
| 10 | ★ [Nov 7](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6701736396): "You probably still have a lot to do if you carefully comb through all my feedback here and do some careful thinking". The feedback ledger, which found three early asks never done | 1:00:03 | 137 min, $85.71 |
| 11 | ★↺ [Nov 13](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6867635611): "Do we actual need cameras on the jars at all times?", "Below shows at 32:57 the arm passing through the camera / collision", "Yikes.. That's kind of a cringy looking human". 753 jars fit instead of 581; a stricter audit showed round 10's zero had been lax | 1:01:00 | 319 min, $376.19 (the most expensive) |
| – | ★ [Nov 18](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6991977453): "I think we need something more real and high-fidelity for the liquid, gas, and power transfer modules (quick disconnect, etc.) for the VLM", and [two minutes later](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6992016185) "you should also probably identify real UPS's rather than what looks like a placeholder there". Real couplings drawn part by part, and real UPS units sized tray by tray | | 110 min, $29.82; 63 min, $51.31 |
| 12 | ↺ [Nov 20](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7030074368): "create a fresh render of the entire full video, add a mild amount of non-cringe-AI narration, and upload that to YouTube as public". The reply: "30 fps is the encoding, not the motion." | 1:19:15, public | 301 min, $46.74 |
| 13 | [Nov 20](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7041047852): "continue fixing collisions or weird artifacts and rendering at higher resolution and fps". Everything re-rendered, because round 12's renders had gone with its runner | 1:17:17 | 273 min, $113.86 |
| 14 | ↺ [Nov 20](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7046840630) (`@claude-super`): 36 paragraphs of notes, 17 with timestamps: "5:56 shows a rail still", "The VLMs here seem.. short ... maybe something closer to 30'", "Potentiostat is mispronounced", "20:05 - that's not my video." Split into four runs, each owning its own files, plus six new issues | none, by design | 108–206 min each |
| 15 | ★ [Nov 23](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7113094484): "pull in the latest results from all the other relevant PRs ... and re-render everything in a self-consistent and cohesive way. Fix collisions, nonsensical parts, etc." | 1:28:55, public | 313 min, $197.57 |
| 16 | ★ [Nov 26](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7184823286): "address https://github.com/vertical-cloud-lab/byu-vcl/pull/371#issuecomment-7184403979 in full and rerender and get on YouTube. Can be longer if needed. Careful with memory. Plan ahead so you'll take the full six hours." The linked check had found "Nothing about waste handling is animated" | 1:31:05 | not logged |
| 17–19 | [Dec 1](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7304662075), [Dec 1](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7310817575), [Dec 1](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-7319480667): numbered checklists drafted in a local session, each with "**Plan ahead so the full 6 hours get used well.** ... push after each finished piece ... end with what's done and not done." | 1:32:41 → 1:32:55, 73 chapters | not logged |

## #329: the GIF for the organisation's page

13 runs, about 18 h of job time, about $170. A loop of the lab to replace the page's 2025 schematic.

| Prompt (verbatim) | What changed |
| --- | --- |
| ↺ "that gif is way over-simplified. At the very least, it should show interaction with multiple trays and an interaction with at least one module sitting outside the VLM. Remove the warehouse stuff, remove the 2nd VLM." ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6687613836)) | one VLM, several trays, an outside module |
| "the GIF can be larger. Doesn't have to be 5 MB. Can be more like 50 MB, so you don't have to restrict yourself so much in terms of time." ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6692333172)) | lifted a limit the agent had set itself: 4.7 MB → 40 MB |
| "you should have started backed off to see the full overview and then zoomed in" and "Wouldn't it be more interest[ing] ..." ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6698086804)) | opens wide, then zooms; a charge cup dosed and taken to the atomizer |
| "that's a really high distance between the cup and the nozzle. Put the cup on some kind of pedestal" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6701641320)) | a pedestal |
| "the atomizer melting furnace area seems to be misproportioned (maybe just rotated 90 degrees?)" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6712853811)) | the **wrong fix**: the run kept the lid and redrew the cabinet |
| "the repowder is getting even more ridiculous. You need to do a thorough look back at the training videos, specs, etc." ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6716212491)) | "**What was wrong: the lid was turned 90°, as you suspected in round 6.**" Found from registered frames, measuring guides and 22 new frames |
| "I need the mp4" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6751905953)) | found the committed MP4 was empty (262 bytes), and a shading bug |
| "looks like that charge cup would fall straight off when being dosed into" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6756130859)) | "**You were right.** ... a sideways jolt of under 0.2 g would have tipped it" |
| "attempt making a more photorealistic version of this" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/329#issuecomment-6987879226)) | Blender Cycles on the CPU: 506 of 1,707 frames path-traced, the rest interpolated, 71.7 MB |

The page still shows the 2025 schematic: the run's token couldn't write to the repository that hosts it,
so the PR gives the command for a person to run.

## #353: automating the atomizer

Opened from #318 ([Nov 19](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6995602621), 151 min,
$197.11), which ended: "Don't get lazy with the above items I've described. You have a full 3 hrs to run and a full
environment to install things in. Just keep in mind render concurrency". The result: every line of the atomizer's run
checklist assigned to an arm, the machine or a person, eight clips in a 16.5-min reel, and two corrections to the
atomizer model that "Two of the streams found ... independently".

The one prompt on the PR ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/353#issuecomment-7018521266)):

> @claude also what about the arm getting powder on it, especially considering it's meant to do other workflows across the plant. Should the cleaning tools have a whole sleeve that the arm fits into, sorry of like a shoulder length glove?

30 min, $17.42. "Yes, sleeve the arms for the powder work, and shoulder length is the right length", backed by
re-walking all eight clips' arm paths and measuring each link's time inside the chamber.

## #393: the digital twin and the schedule model

Opened from #318 on Nov 26: synthetic instruments, Bayesian optimisation over the lab's workflow, economics, and a
campaign trace. The schedule model grew from `timelapse.py` to `bottleneck.py` (#332) to `twin/facility.py`, and
`lab3d_sched.py` animates the 3-D lab from the twin's event log.

**These four prompts were not typed as posted.** Each carries a block, "Written by Claude Code from Sterling's prompt",
that quotes his short original. A local Claude Code session expanded the notes into structured prompts. For example, the
original of the first:

> I was also hoping to see a render of the lab trays moving and the robots moving during the timelapse

was posted as "In the campaign video's timelapse, I was hoping to see the lab actually move: the trays going up and down
in the two Kardex towers ... Make a version of the replay where the 3-D lab is animated from the event log" with a
render budget ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7180747777); 101 min, $18.41).

| Prompt | Result |
| --- | --- |
| the lab animated from the event log (above) | an 11:41 re-cut. "A 1080p whole-lab frame takes 0.6 s without depth peeling" |
| narration, waiting for the run above, working in a git worktree meanwhile ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7180846741)) | a 12:50 narrated cut; it re-rendered the first run's 21 jobs because they were in a git-ignored folder (125 min, $25.65) |
| ★ "remove the scheduling constraints that aren't physical, then rerun", from the original "You are not constrained to iterative, sequential evaluation!" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181130853)) | the hypothesis was tested and mostly refuted, and the run said so: "**The cap wasn't what made copper slow; money is.**" (324 min, $32.65, in a new stacked PR) |
| a wording fix, "Wait until both runs on this branch have finished" ([link](https://github.com/vertical-cloud-lab/byu-vcl/pull/393#issuecomment-7181151870)) | the Fable run waited past its one-hour token and pushed nothing |

## Every change of direction

| Topic | What was said, in order | What happened |
| --- | --- | --- |
| Rail or mobile robots | "Show a version that assumes a mobile manipulator in more of a warehouse setting." → "Just stick with the mobile manipulator setup." → "5:56 shows a rail still. We moved fully over to the mobile manipulator setup, no?" | a reply said "the rail is gone everywhere", but a reused clip kept it for 13 more days |
| Services | quick disconnects, retractable cabling or a UPS → "Assume UPS for now", "remove the retractable line option" → real couplings and real UPS units | `coupling.py`, `ups.py` |
| Uploads | "upload all remaining and intermediate videos" → "Rather than a bunch of individual videos, better to do ... one long video." | one long-form per round, after YouTube's upload limit |
| Colour | "multi-colored candy... keep it all gray"; "What's with the technicolor jars?" | grey; colour only with a legend, then grey again |
| Microscopes | "Put one more openflexure (6 total)" → "I'm now not entirely sure what to use the OpenFlexures for" | dropped |
| Hazards | "I don't want to deal with HF in these workflows, especially not with robotics." | a different etchant |
| The person | "Yikes.. That's kind of a cringy looking human, although I don't totally dislike the idea of showing an actual person with movement." | a skinned CC0 body mesh |
| VLM size | "996 mm or whatever the bay height was" → "The VLMs here seem.. short ... maybe something closer to 30'." | 9.15 m units |
| Narration | "add a mild amount of non-cringe-AI narration" → "Potentiostat is mispronounced" | sparse lines, then spoken from phonemes |
| Resolution | "Probably 1080p at 30 fps" → "max fps for 720p" | 1080p in rounds 12–14, then 720p; motion drawn at 6–15 fps |

## Prompts that didn't work

- **A correct hunch phrased as a question** ("maybe just rotated 90 degrees?") was explained away; the next prompt
  asked for evidence ("a thorough look back at the training videos") and got the fix.
- **A list with "Take your full three hours"** on a 4-core runner: eight parallel renders, two runners lost.
- **Repeating the agent's diagnosis back to it**: "Make sure to refresh the token after an hour" was the wrong cause,
  and that run died too.
- **A note without `@claude`** started nothing, unless a run already going re-read the thread.
- **Two prompts ten minutes apart** on one issue made two branches that clashed.
- **"Pull in the latest changes"** while the runner couldn't execute Python on bot-opened PRs (Nov 13–14) gave notes only.
- **Waiting for other runs** with a one-hour token: the run that only waited pushed nothing; the one that worked in a
  worktree while it waited finished.
