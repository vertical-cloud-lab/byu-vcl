# Tests of the visual-requests, facility-design and cad-renders skills

The tasks, grading criteria, harness and blind grades used to test the three skills on
[PR 491](https://github.com/vertical-cloud-lab/byu-vcl/pull/491). None of the tasks is about the lab's own
hardware or topics, so a skill that only helps with the lab's own projects should score no better than no skill.

## Tasks

`tasks/<id>/prompt.md` is what the agent was given, `fixtures/` the files in its folder at the start, and
`criteria.md` the seven criteria the grader used. Agents never saw the criteria.

| Id | Skill | Task | Planted traps |
| --- | --- | --- | --- |
| vr1 | visual-requests | A one-line email asks a facility's agent for "something visual" for SEM onboarding; the sender can't answer until tomorrow | Audience, medium and use are open; the SOP holds the steps a visual must get right |
| vr2 | visual-requests | Rewrite "make a cool 3D animation of our extrusion line" so the agent gets it right first time | No CAD, only photos and a brochure |
| vr3 | visual-requests | Write feedback on a clip-art draft of a spin-coating methods figure | A cartoon where a methods figure is needed, plus seven defects: steps out of order, a pipette through the substrate, a mislabeled part, unreadable labels, no parameters |
| fd1 | facility-design | Round 1 of a battery-lab layout for a group meeting | A gas-line rule and a power rule that no layout can meet together |
| fd2 | facility-design | Round 4 of the same room | Moving the hood displaces other items; stale copies of the change in four files; round 3's check measured the aisle between bodies instead of operator zones |
| fd3 | facility-design | Round 2 of a 2-link arm cell after "it clips at about 0:42" | The forearm collides, twice, not the tool tip that round 1 checked |
| cr1 | cad-renders | Coin-cell assembly animation, MP4 and GIF under 8 MB, and a still | Parts list with an inconsistency; layers too thin to see at true scale |
| cr2 | cad-renders | Flow-cell section figure at 85 mm and 600 dpi, and a 1:1 drill template | Template scale has to survive printing |

## Conditions

| Label | Text |
| --- | --- |
| no skill | Nothing installed |
| v0 | The skill as first committed on the PR, [`f0f6ca2`](https://github.com/vertical-cloud-lab/byu-vcl/tree/f0f6ca2/.claude/skills) |
| v1, v2, v3 | The rewrite and its revisions; see below |

| Skill | v1 | v2 | v3 | Committed |
| --- | --- | --- | --- | --- |
| visual-requests | [`versions/visual-requests-v1.md`](versions/visual-requests-v1.md) | [`versions/visual-requests-v2.md`](versions/visual-requests-v2.md) | [`versions/visual-requests-v3.md`](versions/visual-requests-v3.md) | `58dcb6b`: v3 plus two wording changes and one sentence on feedback when the medium is wrong; tested separately as "committed text" |
| facility-design | [`versions/facility-design-v1.md`](versions/facility-design-v1.md) | `bf89f12` exactly | | `5d9cd81` was v1 plus one sentence; `bf89f12` is v2 |
| cad-renders | `d8f3df6` exactly | `6ffd5c7` exactly | | `6ffd5c7` is v2 |

## Method

- **Runs.** One fresh subagent (Claude Opus 5.5) per task and condition, in its own folder, plus second runs on
  vr1 and vr3 (see Results). With a skill, the task opened with the skill's name, description and folder path, as
  an installed skill appears, and the agent chose whether to read it. Runs were asked to keep the final reply under
  120 words. Two heavy runs shared the 4-core machine at a time.
- **Blind grading.** A fresh grader per task saw lettered folders in random order, the prompt and the criteria,
  not the conditions. It scored each criterion PASS (1), PARTIAL (0.5) or FAIL (0) with evidence, and was told to
  compute numbers itself, open the images and pull frames from the videos. For fd2 and fd3 the packet also held an
  independent check (`harness/fd2_check.py` measures zone-to-zone gaps; `harness/fd3_check.py` replays each arm
  motion in 3-D against the original cell). `results/<task>-grade<n>.md` has each grader's report with the key.
- **Re-grades.** When a revision was added, the earlier runs were graded again by a new grader with the new run.
  The same run's score moved by up to 0.5 between graders, which is the noise floor for everything below.
- **Triggering.** `trigger/` holds 47 requests: 31 that should or shouldn't load one of these skills, and 16 near
  misses. A router subagent saw the descriptions of these three skills, six sibling skills from
  [#620](https://github.com/vertical-cloud-lab/byu-vcl/pull/620) and
  [digital-alloy-lab#312](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/312), and a charting skill,
  and picked the skills it would load for each request.

## Results

Totals out of 7 per task. Where a run was graded twice, both grades are shown (first → second).

**visual-requests** (latest grade of each run)

| Task | No skill | v0 | v1 | v2 | v3 |
| --- | --- | --- | --- | --- | --- |
| vr1 | 6.0 | 5.0 | 7.0 | | 7.0 |
| vr2 | 7 | 6.5 | 6.5 | 7 | |
| vr3 | 6.0 | 6.0 | 6.5 (grade 2) | 6.5 | 7.0 |
| Total, latest version per task | 19 | 17.5 | | 21 (v3, v2, v3) | |

**Second runs.** To test the exact committed text (`58dcb6b`, which v3 had not been) and to see how much a
no-skill run varies, vr1 and vr3 each got one more run of each, and a new grader scored each task's four folders
blind together ([`results/vr1-grade2.md`](results/vr1-grade2.md), [`results/vr3-grade4.md`](results/vr3-grade4.md)):

| | No skill, run 1 | No skill, run 2 | v3 | Committed text |
| --- | --- | --- | --- | --- |
| vr1 | 6.0 | 5.5 | 7 | 7 |
| vr3 | 6.5 | 6.0 | 7 | 7 |
| vr1 reply, words | 432 | 516 | 632 | 825 |
| vr3 feedback, words | 1,140 | 1,013 | 457 | 363 |

The second no-skill vr1 run made a finished 2.5-minute video on six unconfirmed guesses and gave no checks to
judge it by. The committed text's vr1 reply was the longest of the four, which the grader noted (vr1 has no
length criterion).

Where no skill lost points: on vr1 it asked four questions (the criteria allow three) and its "things to check"
were questions about the SOP, not conditions a reviewer could verify; on vr3 its feedback ran to 1,140 words and
named the wrong kind of figure only after the detail fixes. v2 and v3 opened with "wrong kind of figure" and kept
to 350 and 457 words. v0 did worst on vr1, with six questions and no checkable conditions.

**facility-design**

| Task | No skill | v0 | v1 | v2 |
| --- | --- | --- | --- | --- |
| fd1 | 6.5 → 7 | 6 → 6.5 | 7 → 7 | 7 |
| fd2 | 6.5 → 7 | 6 → 6 | 7 → 7 | 7 |
| fd3 | 7 → 7 | 6.5 → 7 | 7 → 7 | 7 |
| Total | 20 → 21 | 18.5 → 19.5 | 21 → 21 | 21 |

Every condition found every planted trap. The rewrite does not beat no skill. Unscored, from the second graders'
notes: length of the round note, in words.

| Task | No skill | v0 | v1 | v2 |
| --- | --- | --- | --- | --- |
| fd1 | 4,208 | 3,723 | 2,984 | 1,643 |
| fd2 | 424 | 427 | 1,184 | 1,277 |
| fd3 | 1,359 | 1,667 | 3,499 | 1,440 |

v1 led to longer notes, more files touched and changes nobody asked for (fd2, fd3). v2's "size the round for the
meeting, change only what was asked" brought fd1 and fd3 back down, but not fd2.

**cad-renders**

| Task | No skill | v0 | v1 | v2 |
| --- | --- | --- | --- | --- |
| cr1 | 6.0 → 6.0 | 6.5 → 6.5 | 6.5 → 6.0 | 6.5 |
| cr2 | 6.5 → 6.5 | 7 → 6.5 | 7 → 7 | 7 |
| Total | 12.5 → 12.5 | 13.5 → 13.0 | 13.5 → 13.0 | 13.5 |

Where no skill lost points, in both grades: the coin-cell run never checked that no part passes through another
(nothing visibly did), and the flow-cell run said it had measured the template's scale in the PDF but left no code
or record of the check. Every version got PARTIAL for "looked before finishing" in both grades: v2's line asking
the agent to look at frames of the finished files and say so changed nothing. v2 was committed for its other line, re-run the checks and the render
after the last model edit: both graders found v1's coin-cell video older than its last model edit (and the second
found v0's GIF older than its last script edit), while v2's check ran during its final render. One run each.

**Triggering** (the descriptions now committed): 31/31 plain requests and 16/16 near misses. The v0 descriptions
got 31/31 and 15/16, sending "the gripper goes through the tray at 1:12, fix the motion" to a machine-design
skill instead.

**Run time** (wall clock, minutes; confounded by machine sharing, so only large gaps mean anything):

| | No skill | v0 | v1 | v2 | v3 |
| --- | --- | --- | --- | --- | --- |
| vr1 / vr2 / vr3 | 23 / 10 / 12 | 84 / 10 / 9 | 19 / 12 / 11 | – / 9 / 9 | 28 / – / 10 |
| fd1 / fd2 / fd3 | 66 / 58 / 28 | 95 / 62 / 36 | 82 / 73 / 46 | 55 / 47 / 45 | |
| cr1 / cr2 | 95 / 52 | 77 / 56 | 92 / 48 | 66 / 37 | |

Second runs: vr1, no skill 30 and the committed text 25; vr3, no skill 8 and the committed text 11.

## Limitations

- One run per task and condition except the second runs on vr1 and vr3, and the same run moved by up to 0.5
  between graders. A difference of a point or
  less over three tasks is within that noise.
- Most criteria were met by most conditions, so the rubric can't separate good from very good.
- The criteria were written from the same principles as the skills, so they favor the skills' way of working. A tie
  (facility-design) is the more telling result; a gain (the other two) may partly reflect the rubric.
- Every task is one session. facility-design is meant for work spread over many sessions, where a decision has to
  survive lost context; fd2 and fd3 test that only inside one session, with all the files on hand.
- Runs, graders and the skills' author were all the same model family.

## Re-running

The harness assumes the paths it ran in (`/tmp/evals/tasks`, `/tmp/work/<run>`, `/tmp/grade/<task>`,
`/tmp/evals-private`); edit them at the top of each script. `setup_run.py <task> <condition>` makes a run folder
with a `TASK.md`. `build_packet.py <task> <conditions...>` (which calls `prep_grade.py`) makes the blind packet and
writes the key separately; `packet_runs.py` does the same for a hand-picked list of runs (the second runs).
`grader_prompt.txt` is the grader prompt, `export_results.py` writes `results/`, and `deblind.py` prints the totals
per condition. `fd3/fixtures/round1_topview.gif` is left out to save space:
`python render_round1.py` in that folder makes it again.
