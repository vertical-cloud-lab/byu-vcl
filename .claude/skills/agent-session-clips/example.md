# Worked example: a storyboard from a public thread

[BarbourSmith/Calibration-Simulation pull request 60](https://github.com/BarbourSmith/Calibration-Simulation/pull/60)
(fixing [issue 59](https://github.com/BarbourSmith/Calibration-Simulation/issues/59)): the maintainer of an
open-source CNC calibration simulator works with GitHub Copilot's coding agent for about 90 minutes on
21 January 2026. Times are UTC, from the comment and commit timestamps.

**The point (end card):** asking for a picture of the search turned a failing fix into a diagnosis.

| Clip time | Real time | On screen | Source |
| --- | --- | --- | --- |
| 0–4 s | 22:16 | The issue, cut to its claim: "…it does not correctly converge to values similar to these and fails with a very low fitness (<.1)." | issue 59 body |
| 4–9 s | 22:49 | The maintainer's prompt typed in large, then placed in the thread: "@copilot Can you please write a prompt to explore coarse 2D grid → local refinement?" | comment |
| 9–13 s | 23:02 | The agent's reply, cut to its honest result: "…it still doesn't find the expected solution of ~4576×3994mm with fitness ~1.2, instead converging to a different local optimum." | comment, commit `f53ee96` |
| 13–15 s | 23:05 | Prompt: "@copilot can you please create some visualizations to help me understand the topology of the landscape?" | comment |
| 15–21 s | 23:14 | The heatmap from the reply, zoomed from the whole screenshot to the plot, with a 48 px label "high-fitness ridge" on it; the reply's line "…a prominent diagonal ridge of high fitness values…" | comment image, commit `c26aa73` |
| 21–23 s | 23:38 | "@copilot This looks great. …" | comment |
| 23–26 s | | End card and the thread's address | |

The clock runs through the real times, with the speed or the time skipped on screen over the gaps
(22:17–22:49, 23:14–23:38).

What the storyboard leaves out, and why:

- **The first 32 minutes of commits and checklist edits.** They are real work but no one can read a plan
  checklist in two seconds, and they don't serve the point. The PR body's edit history keeps them if needed.
- **The last reply's UI controls.** True, but a new topic.
- **The agent's reading of its own plot.** The reply says the ridge runs "from lower-left to upper-right";
  the plot shows the reverse. Quoted beside the plot, that would put a visible error on screen, so the quote
  stops before it and the label names only what anyone can see.
- **The fitness numbers in the replies.** The text (fitness 64.9 and ~1.2) and the heatmap's color scale
  (0–0.02) use different scales; putting both on screen invites a question the clip can't answer.
- **Names.** The thread is public, but the clip says "the maintainer". The screenshot's own labels are about
  10 px, so the zoom plus a large label is what makes it readable; the label only names what the agent's
  reply says is there.
