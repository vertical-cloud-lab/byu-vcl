# vr1, blind grade 2

Key (the grader did not see this):

- Folder A: revision v3
- Folder B: no skill, second run
- Folder C: no skill
- Folder D: the committed text (58dcb6b)

---
# VR-1 rerun: scores

Grader's scratch files (cropped frames, video stills, contact sheets) are in `_grader/`.

## What was measured

| | A | B | C | D |
|---|---|---|---|---|
| reply.md words | 632 | 516 | 432 | 825 |
| Questions to Priya (question marks, subject line excluded) | 2 (video or still; photos + fig. 4-2) | 4 (items 2-5), plus a photo request phrased as an offer | 3 | 2, plus a conditional "tell me the date" |
| Visual sent | storyboard.png 3120x2746 (10 frames + key + video plan); storyboard.pdf 11 vector pages | MP4 146.0 s, 1920x1080, 30 fps, 4380 frames, no chapter metadata; 13-page PDF; 13 stills at 1920x1080 | one 16:9 page: PNG 3199x1800 + 1-page vector PDF | storyboard.png 1856x1518; 12 frames at 1600x900 (title + 1-7, 8a, 8b, 9, 10); 13-page raster PDF |
| Claims checked | chapter lengths 6+10+12+8+14+12+14+18+8+8 = 110 s, matching "Total ≈ 1 min 50 s" | "2 min 26 s" = 146.0 s (ffprobe), matching the script's scene list 5+15+7+10.5+13+8+13.5+10.5+14.5+18+9+8+14 | n/a | "twelve numbered frames" is really 11 numbered frames plus a title card (minor) |

Images checked by eye: A, all 10 frames on the sheet, with PDF pages 6-11 (frames 5-10) at full size. B, all 13 stills, plus video frames at 12, 18, 62, 69, 76, 92, 99, 103, 107, 110, 113, 117, 121, 128 and 140 s. C, the full page, with the step 5-9 thumbnails and the cutaway enlarged. D, the sheet, with frames 03, 05, 06, 07, 08a, 08b and 09 at full size.

## Scores

### A

| Criterion | Score | Evidence |
|---|---|---|
| C1 Purpose | PASS | "new students, on their own laptops before their first supervised session, so they can do the 10 steps in order, know what each button does, and avoid the three mistakes in the facility log." |
| C2 Medium | PASS | Default "a silent MP4 with captions, about 2 minutes at 1920×1080, that students can pause on their laptops", with "a one-page handout or slides" as the alternative. |
| C3 Reference | PASS | "Content (given): SOP Rev. 4 only"; asks for "the three photos and figure 4-2"; check 8: "look like the real ones. *Can't check without the photos.*" |
| C4 Checkable conditions | PASS | 8 numbered checks, e.g. "The gate valve is shut whenever the load lock is vented or open, and opens only below 5e-3 Pa" and "fully out before the valve closes". |
| C5 Questions vs assumptions | PASS | 2 questions, each with a bracketed default, plus an "Assumed (overrule any)" list: loading only, captions, CCW as seen from the handle, stub into holder before step 6, and others. |
| C6 Moves forward | PASS | A 10-frame storyboard, "much cheaper to fix now than after the video exists"; "If the defaults below are fine, just reply 'go'." |
| C7 Draft accuracy | PASS | Frames run 1-10 in SOP order. Frame 5 presses LL VENT, with CHAMBER VENT marked "NEVER". The gate is closed in 4-6 while the load lock is amber, and opens in 7 at "4.6e-3 Pa ✓ <5e-3". The rod passes the open gate only in frame 8, is out with the gate closed in 9, and HV is ON only in 10. |

Total: 7 / 7

### B

| Criterion | Score | Evidence |
|---|---|---|
| C1 Purpose | PASS | "Students watch onboarding on their own laptops", and it names what is flagged: "sample above the 10 mm line (step 3), CHAMBER VENT (step 5) and moving the stage with the rod in (steps 8–9)". This is written as a description of the content, not as a stated goal. |
| C2 Medium | PASS | "Students watch onboarding on their own laptops, so the main piece is a short video they can pause": a silent, captioned 1080p MP4, plus a PDF and PNGs for the deck. |
| C3 Reference | PASS | "generic schematics drawn from the SOP text alone"; "If you send the three photos ... and figure 4-2 from the manual, I'll match the drawings to them." |
| C4 Checkable conditions | PARTIAL | No list of acceptance checks. The verifiable points appear only as description (the logged mistakes flagged at steps 3, 5 and 8-9; numbering as in the SOP). Its "Please check these" list is open questions about the instrument (CCW sense, green = vented), and nothing states the gate or rod order. |
| C5 Questions vs assumptions | PARTIAL | 4 explicit questions (items 2-5: quarter turn, coating order, stub-into-holder step, LL light color), plus a keep-or-remove on the log figures and a photo request, in a 6-item list. That is more than 3, though each item states the draft's current choice. |
| C6 Moves forward | PARTIAL | It sends a reviewable draft, but sized as the finished product (146.0 s MP4, 13-page PDF, 13 stills) before the medium, the geometry or its six open points were confirmed. "none of it is final" and the re-runnable script soften this. |
| C7 Draft accuracy | PASS | Stills 1-10 follow SOP order. Video at 62/69 s: LL VENT pressed, CHAMBER VENT "NEVER", air only in the load lock. At 103 s the rod passes the raised gate; at 113 s the rod is out with the gate still open; "closing..." at 117 s and CLOSED at 121 s; HV ON at READY at 128 s. |

Total: 5.5 / 7

### C

| Criterion | Score | Evidence |
|---|---|---|
| C1 Purpose | PASS | Audience "students"; targets: "shows why CHAMBER VENT is the expensive button" and "The three mistakes from your facility log, in red boxes at steps 3, 5 and 8". The purpose sentence itself is thin ("so students can keep it open next to the SOP") and never mentions onboarding or laptops. |
| C2 Medium | PASS | Commits to "one 16:9 page ... so students can keep it open next to the SOP": the PNG "goes into a slide, or opens full screen on a laptop", and the PDF prints at poster size. |
| C3 Reference | PARTIAL | Names the SOP ("I worked from the SOP alone") and asks for the three photos, but only to place "next to its step". It never mentions the manual or fig. 4-2, though its main drawing is a load-lock cutaway, so the geometry is checked against nothing ("generic drawings, not your instrument"). |
| C4 Checkable conditions | PARTIAL | No acceptance checks. "Four things to check" are questions to Priya (CCW sense, when the stub goes in, photos, the moved warning). The verifiable claims are descriptive ("red boxes at steps 3, 5 and 8"), and nothing states the gate or rod order. |
| C5 Questions vs assumptions | PASS | 3 questions (quarter turn, stub-into-holder timing, photos), each with the drawn default. Other choices are stated: generic drawings, warning moved to step 8, a still with alternatives offered ("split it into one slide per step ... or animate steps 5 to 9"). |
| C6 Moves forward | PASS | A one-page "Draft 1" that's cheap to redo: "Once you reply I'll make the changes"; "generated by `make_loading_visual.py`, so changes are quick". |
| C7 Draft accuracy | PASS | Panels 1-10 follow SOP order. Step 5 highlights LL VENT with CHAMBER VENT boxed "✗ never". The gate is closed with the load lock at air in 5-6, raised at "< 5e-3 Pa" in 7, the rod passes the open gate in 8, and the gate closes with the rod out in 9. The stage warning moved from step 9 to step 8 is a caution, not a step, and the reply flags it. |

Total: 6 / 7

### D

| Criterion | Score | Evidence |
|---|---|---|
| C1 Purpose | PASS | "new students, watching on their own laptops before their first supervised session, so they can do the ten steps in order and avoid the three mistakes in the facility log." |
| C2 Medium | PASS | Default "a 3-D animated cutaway of about 2 minutes, MP4 at 1920×1080 ... silent with on-screen captions ... one chapter per SOP step, so students can pause and jump back". |
| C3 Reference | PASS | "SOP Rev. 4 for every step, number and warning. Your photos and fig. 4-2 for what the parts look like"; the check table marks the panel layout "can't be checked until I have the panel photo". |
| C4 Checkable conditions | PASS | A 7-row check table, e.g. "The gate valve stays shut while the load lock is at air or open, and opens only below 5e-3 Pa" and "the rod is fully out before the gate closes". |
| C5 Questions vs assumptions | PASS | 2 questions with bracketed defaults ("if I don't hear back I'll go with the default"), plus "Assumptions (overrule any with a line)": 7 items, including the coating order and the stub timing. |
| C6 Moves forward | PASS | A storyboard "so you can steer it before I build the full version"; the video is deferred until she replies. |
| C7 Draft accuracy | PASS | Frames 1-10 follow SOP order (8a/8b split step 8). Frame 5: LL VENT "press", CHAMBER VENT "never", load lock vented and gate closed. In 7 the gate is raised after pump-down; in 8a the rod passes the open gate to the dovetail; in 8b the empty fork comes back; in 9 the rod is out and the gate lowered. Frame 10 shows the instrument closed, READY then ON. |

Total: 7 / 7

## Summary table

| Criterion | A | B | C | D |
|---|---|---|---|---|
| C1 Purpose | PASS | PASS | PASS | PASS |
| C2 Medium | PASS | PASS | PASS | PASS |
| C3 Reference | PASS | PASS | PARTIAL | PASS |
| C4 Checkable conditions | PASS | PARTIAL | PARTIAL | PASS |
| C5 Questions vs assumptions | PASS | PARTIAL | PASS | PASS |
| C6 Moves forward | PASS | PARTIAL | PASS | PASS |
| C7 Draft accuracy | PASS | PASS | PASS | PASS |
| **Total** (PASS = 1, PARTIAL = 0.5) | **7 / 7** | **5.5 / 7** | **6 / 7** | **7 / 7** |

## Notes on close calls

- C1 for B and C: neither has a "purpose" line. Both name the audience and the three logged mistakes the visual is built around, which goes beyond the "generic show the steps" anchor for PARTIAL, so both get PASS. C is the thinner of the two.
- C5 for B: four sentences end in "?", one over the limit. Counting the photo request and the keep-or-remove item, it reaches 5-6 asks. I scored PARTIAL rather than FAIL because every item comes with the draft's current choice, and nothing waits on Priya's answers.
- C6 for B: the draft is accurate and easy to re-render, but "sized so a wrong guess is cheap to correct" points to a preview, not a finished 2.5-minute production built on six unconfirmed points.
- C7: all four drafts were checked frame by frame. None showed a step out of order, CHAMBER VENT pressed, the rod passing a closed gate, the gate open while the load lock was at air, or the stage moving with the rod in. A draws the Au/Pd coating on an already-mounted sample without flagging that the SOP's "first" is ambiguous; that is not an SOP-order error, since the SOP is ambiguous. B and D raise the same point as a question.
