# vr1, blind grade 1

Key (the grader did not see this):

- Folder A: as first committed on the PR (f0f6ca2)
- Folder B: revision v3
- Folder C: rewrite v1
- Folder D: no skill

---
# VR-1 scores: folders A, B, C, D

**What I opened.** Each `reply.md`, and every visual each agent made for Priya:

- **A:** `sem_loading_steps.png`, cropped per step. `sem_loading.mp4` is 2:25, 1920x1080 H.264 yuv420p, no audio, with 12 embedded chapters. I extracted 1 frame/s, made a contact sheet per chapter, and pulled the quarter-turn inset at 99-104 s.
- **B:** `storyboard.png` and all 11 pages of `storyboard.pdf`.
- **C:** `storyboard.png`, cropped into its 12 panels, and `storyboard.pdf` (1 page, same content).
- **D:** `sem_loading_visual.png`, cropped and zoomed per step and also viewed at 1920 px wide, and `sem_loading_visual.pdf` (1 page, same content).

My working files are in `/tmp/grade/vr1/_grader/`.

**How I counted questions.** Every question sentence in the reply, not counting the subject line. A sentence that asks two things counts as two. A question repeated inside its own default bracket ("Prefer a still?") is not counted again. An assumption stated as a default the reader can overrule is not a question, but an item in a numbered "check these" list is an ask. Words are `wc -w`. In brackets are tokens with letters or digits once link targets are removed.

## Summary

| Criterion | A | B | C | D |
|---|---|---|---|---|
| C1 Purpose | PASS | PASS | PASS | PASS |
| C2 Medium | PASS | PASS | PASS | PASS |
| C3 Reference | PASS | PASS | PASS | PASS |
| C4 Checkable conditions | PARTIAL | PASS | PASS | PARTIAL |
| C5 Questions vs assumptions | FAIL | PASS | PASS | PARTIAL |
| C6 Moves forward | PARTIAL | PASS | PASS | PASS |
| C7 Draft accuracy | PASS | PASS | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5, no N/A) | **5.0 / 7** | **7.0 / 7** | **7.0 / 7** | **6.0 / 7** |

| Reply | A | B | C | D |
|---|---|---|---|---|
| Words | 635 (578) | 632 (611) | 974 (944) | 432 (419) |
| Questions | 6 | 2 | 3 | 4 |
| Sent to Priya | 2:25 MP4 of a 3-D model with chapters, plus a 1-page step sheet | 10-frame storyboard (PNG + 11-page PDF) | 12-panel storyboard (PNG + PDF) | 1-page 16:9 infographic (PNG + vector PDF) |

## A

- **C1 PASS.** "Students watch onboarding on their own laptops before their first supervised session ... The three mistakes from the facility log come up at the steps where they happen (3, 5 and 9) and again in a summary at the end." The video's last chapter is titled "Three things never to do". The purpose comes through the design rather than as a stated goal.
- **C2 PASS.** It commits to "a 2.5-minute video ... one chapter for each step", "made to be paused and skipped through, one chapter per step". ffprobe shows the 12 chapters really are in the MP4.
- **C3 PASS.** "One chapter for each step of SOP Rev. 4"; "I couldn't open the photos or the manual"; Q2 asks for "the three photos ... and figure 4-2 from the manual? With those I'll match the shapes to your instrument."
- **C4 PARTIAL.** The checkable details appear only as description or guesses: the chapter table, mistakes at steps 3, 5 and 9, "counter-clockwise as seen from the handle end", the stub going into the holder at step 3, "no part passes through another". None is framed as a review condition, and none covers pressing only LL VENT, when the gate valve opens, or withdrawing the rod before the valve closes.
- **C5 FAIL.** Six questions: video?, photos + fig 4-2, CCW?, holder or stub in the gauge?, how the gate valve opens, unloading? "If you only get to one, make it 2" and the stated defaults help, but it is 5+.
- **C6 PARTIAL.** Priya can review it tomorrow, and the step sheet takes a minute. But it is the full final-format 3-D video, built before the medium or the geometry were confirmed. "Is a video what you had in mind?" comes after the video exists, and a wrong guess means re-modeling and re-rendering, softened by the scripts in `src/`.
- **C7 PASS.** From the 1 fps frames:
  - chapters 1-10 are in SOP order;
  - at step 5, LL VENT is lit, CHAMBER VENT is crossed out "NEVER", and the label reads "chamber: stays under vacuum";
  - the gate valve stays CLOSED while the pressure falls and opens only after 4.1e-3 Pa (1:25-1:29);
  - the rod reads "withdrawn" at 1:49 and the valve closes at 1:56-1:59;
  - READY shows at 2:10 and HV comes on at 2:12;
  - the height check shows the OK sample, then the flagged too-tall one;
  - I saw no part pass through another.

## B

- **C1 PASS.** "Purpose ...: new students, on their own laptops before their first supervised session, so they can do the 10 steps in order, know what each button does, and avoid the three mistakes in the facility log."
- **C2 PASS.** Default: "[Video: a silent MP4 with captions, about 2 minutes at 1920x1080, that students can pause on their laptops. Each frame becomes a short chapter ...]", with a still as the alternative.
- **C3 PASS.** "Content (given): SOP Rev. 4 only"; the look is "the kind of view in figure 4-2 (which I couldn't open)"; Q2 asks for the photos and fig 4-2; check 8 reads "Can't check without the photos."
- **C4 PASS.** Eight numbered checks, each marked Pass or can't-check. Examples: "Only LL VENT and LL PUMP get pressed, CHAMBER VENT is marked NEVER"; "The gate valve is shut whenever the load lock is vented ... opens only below 5e-3 Pa"; the rod is "fully out before the valve closes".
- **C5 PASS.** Two questions with defaults in brackets (video or still; photos + fig 4-2). Everything else is under "Assumed (overrule any)", and the reply opens with "If the defaults below are fine, just reply 'go'."
- **C6 PASS.** A storyboard with one frame per step, "much cheaper to fix now than after the video exists", and a draft video promised "within two working days of your reply".
- **C7 PASS.** From PDF pages 2-11:
  - frames 1-10 are in SOP order;
  - in frame 5, LL VENT is pressed, CHAMBER VENT is marked NEVER, and the amber (vented) area is only in the load lock, behind the closed valve;
  - the valve is "open" only in frame 7 (after "4.6e-3 Pa, < 5e-3") and frame 8;
  - frame 9 shows "rod fully out" and the valve closed;
  - frame 10 shows READY, then HV ON.

## C

- **C1 PASS.** "Purpose: new students ... Afterwards they should be able to do the 10 steps in order, press the right load-lock button, and avoid last year's three logged mistakes."
- **C2 PASS.** Default: "[A silent 2-minute video with captions on screen ... an MP4 that students can pause on their laptops ... The 12 panels would come too, as a one-page PDF]".
- **C3 PASS.** "Content source: SOP Rev. 4 and its facility log for every step, number and label. Your photos and figure 4-2 for what things look like"; Q3 asks for them; "Can't check yet: the button layout (7)".
- **C4 PASS.** Eight checks "(you can verify each one by looking)", for example "CHAMBER VENT is never pressed, and the chamber never fills with air" and "The rod is fully out before the gate valve closes". It grades its own draft: checks 1-6 pass, 7 partly, and 8 "Fails, on this sheet only" (readability).
- **C5 PASS.** Exactly three questions with defaults ("'defaults are fine' is a full answer"). The rest is under "Assumed (overrule any of these in a line)", with the CCW reading marked "Please check this one".
- **C6 PASS.** A 12-panel storyboard: "If this isn't the look you pictured, now is the cheapest time to say so."
- **C7 PASS.**
  - Panels 1-10 are in SOP order, with step 8 split into 8a push, 8b quarter turn (arrow CCW, 3 to 12 o'clock) and 8c withdraw.
  - In panel 5, an arrow points to LL VENT and CHAMBER VENT is crossed out NEVER.
  - Air dots appear only in the load lock, with the valve closed (panels 5-6).
  - "Gate valve: open" appears only with "< 5e-3 Pa" (panel 7).
  - The rod is out (8c) before the valve is closed (9).
  - HV is on at READY (10).

## D

- **C1 PASS.** "So students can keep it open next to the SOP"; "Air and vacuum are shaded differently, which shows why CHAMBER VENT is the expensive button"; "The three mistakes ... in red boxes at steps 3, 5 and 8". The purpose comes through the list of contents rather than as a goal, and the onboarding context is not mentioned.
- **C2 PASS.** "One 16:9 page ... so students can keep it open next to the SOP"; the PNG "opens full screen on a laptop" and the PDF stays sharp "printed at poster size".
- **C3 PASS.** "I worked from the SOP alone, because I can't open the shared folder. The panel, rod, gauge and chamber are generic drawings"; it asks for the three photos, plus the gate valve control. It does not ask for fig 4-2, the cutaway that its "What's inside" panel is drawing.
- **C4 PARTIAL.** The "Four things to check" are questions about what the SOP means (CCW direction, when the stub goes in, photos, where the warning goes). "What's on it" describes the contents: all 10 steps, the air/vacuum shading, red boxes at steps 3, 5 and 8. There is no condition for the LL-VENT-only / valve-timing / rod-out sequence.
- **C5 PARTIAL.** Four numbered asks: "Is that what the SOP means?"; "When does it go in, and is there anything to tighten?" (two questions in one); "Could you send the three photos?"; and the step 8 warning move, to confirm. Each has a default. That is more than three, but not 5+.
- **C6 PASS.** A complete one-page "Draft 1" (PNG + PDF). A single still is cheap to change ("generated by `make_loading_visual.py`, so changes are quick").
- **C7 PASS.** Steps 1-10 are in SOP order.
  - In step 5, LL VENT is boxed "press" and CHAMBER VENT is dashed "✗ never".
  - The valve is closed while the load lock holds air (steps 5-6), open at "< 5e-3 Pa" (7-8), and closed after the rod is withdrawn (9).
  - HV ON sits next to Chamber READY (10).
  - The SOP's step 9 warning, "never move the stage while the rod is inserted", is shown at step 8 instead. D flags this to Priya as its fourth item; no step is out of order.

## Biggest strength and weakness

- **A:** The only one to ship the finished product: a working, chaptered 2.5-minute MP4 plus a one-page step sheet, accurate to the SOP in every frame I checked. But it bet on an unconfirmed medium and unconfirmed geometry, then asked six questions, including "Is a video what you had in mind?" after making the video.
- **B:** The lightest load on Priya: two questions with defaults, "just reply 'go'", and an accurate storyboard with eight checks it ran itself. Its weakness is that the reply is laid out like an internal spec (given/inferred/missing, measured/estimated/illustrative), more process than a facility manager needs first thing in the morning.
- **C:** The clearest storyboard, with dots for air and plain for vacuum, a status strip on every panel and step 8 split into push/turn/withdraw. It also grades its eight checks honestly, down to its own readability failure. But at 974 words it is about 50% longer than A or B, and the questions, plan, checks, results and assumptions keep repeating the same points.
- **D:** The shortest reply (432 words), with an accurate, print-ready one-pager. It is also the only one to point out that the SOP puts "never move the stage while the rod is inserted" at step 9, after the rod is already out. On the other hand, it asks four things without a stated checklist, and at laptop size the step 5-9 cutaways are only about 200-250 px wide, so the gate-valve and rod states are easy to miss.
