You are an AI coding agent. These skills are installed (name: description):

- facility-design: Designs a lab, workshop, robot work cell, production line or other multi-machine space with an agent over several review rounds. Starts from real equipment data and the stated requirements, keeps one layout file that every drawing, table, render and narration is generated from, turns requirements and review comments ("make sure nothing collides", "it hits the machine at 28:08", "that would tip over") into defined checks with thresholds before claiming them, carries each changed decision through every output, and labels what is measured, computed or only illustrative. Use when planning or revising a room or facility layout, placing equipment and robots, or running a multi-round design review with plans, renders or walkthrough videos. Not for engineering one machine in depth, or for rendering existing CAD with no layout question.

- agent-session-video: Makes a short video of how one @claude request played out, for a talk slide or a project page. Two kinds are on record. One cuts a phone's screen recording of the GitHub thread (the agent's checklist filling in, the follow-up typed after a problem, the plan and the report) together with the instrument's livestream at the same wall-clock moment. The other is the agent's own recording of its virtual display while it drives a GUI such as Onshape or Bambu Studio, with a drawn pointer, captions and chapters. Covers putting every source on one clock, an edit list of time windows and speeds, legible text, privacy cuts and uploading. Needs ffmpeg, Python with numpy and Pillow, and yt-dlp; CPU only.

- agent-session-clips: Turns a real AI-agent session (an issue, pull request or chat thread) into a short animated clip for a talk or web page, with the prompt typed live, the agent's checklist ticking, the evidence on screen and a real clock. Use when asked to animate or visualize an agent thread, make a slide clip of a prompt and its result, or show how someone worked with an agent. Not for screen recordings or for a written case study.

- agent-work-case-study: Turns one person's work with an AI agent on GitHub (Claude Code answering @claude in issues and PRs) into a short case study, a Mermaid flowchart that GitHub renders plus a node-by-node record of what the person asked, what the agent did and committed, what they checked or tried at the bench, who they looped in, where the agent or a prompt went wrong and how it was fixed, and the result, all with verbatim quotes and links. Use for a talk figure, a lab write-up or a methods section that has to come from the record rather than from memory. Needs the gh CLI with read access to the repos and Python 3.9+.

- visual-requests: Turns a vague request for a figure, diagram, render, animation or video into a spec with a purpose, a medium, a reference and conditions someone can check, and turns a reaction to a draft ("not what I had in mind", "wrong kind of figure") into feedback the maker can act on. Works from either side, a person writing or reviewing the request or an agent deciding what to ask and what to assume before drawing anything. Use when a visual is requested with little detail, when someone wants help phrasing such a request, or when a draft came back as the wrong kind of visual. Not for producing the visual itself (charts, CAD renders, slides have their own skills).

- talk-deck: Builds a conference talk or other slide deck from one storyboard file, reviews it as a narrated video, and writes matching HTML and PowerPoint versions. Learns the speaker's own style from their earlier decks first. Use when asked to plan, draft, restyle or review a talk, turn project records into slides, or make a presentation look like the speaker's own work. Not for a quick edit to one slide of an existing deck.

- cad-renders: Renders a mechanical design from code. A CadQuery or build123d model is tessellated into PyVista and rendered off-screen, with no GPU, into labeled stills, cutaways and cross sections, exploded and assembly animations (MP4 and GIF), step-by-step procedure animations, and 1:1 printable drill templates. Use when asked for a render, an assembly or exploded-view GIF or video, a cutaway or section figure, an animation of how something is assembled or operated, or a drilling template from a CAD model. Not for charts, photorealistic path tracing, or deciding what kind of visual a request needs.

- dataviz: Use this skill whenever you are about to create ANY chart, graph, plot, dashboard, or data visualization, in ANY output medium (an HTML or React artifact, inline SVG, plotting code in any library such as matplotlib, plotly or d3, an image you will render). Read it before writing the first line of chart code, choosing chart colors, building a stat tile, or laying out a dashboard.

- machine-design-visuals: Designs and checks a lab machine before it is built, and makes the visuals that show it. Covers a parametric CAD model assembled part by part, exact interference sweeps, CalculiX FEA (stress, modes, heat), OpenFOAM gas flow, LIGGGHTS powder spreading, robot operations in MuJoCo and FCL, laser spot size, melt-pool estimates checked against published tracks, and an exhaustive interlock-logic check, each with its render, GIF, plot or table, all on a CPU-only 4-core CI runner. Use when asked to design or check a machine before parts are bought, to show how it would be built, used or tended by robots, or to run simulations that catch wrong numbers early. The worked example is a desktop laser powder bed fusion (LPBF) machine.

- instrument-run-postmortem: Works out why an instrument run failed, or behaved differently from a near-identical earlier run, from the operator's notes, photos and video, a fixed room camera or livestream, the instrument's displays, training material, earlier runs and the literature. Transcribes the videos, reads displays frame by frame, syncs the operator video to the room camera's clock, ties every claim to evidence, and answers with a hypothesis, the confounders, questions for the operator and a 'repeat the good run, then change one thing per run' checklist. Use after a failed, half-working or puzzling run, especially one with operator video or a room camera to mine. The worked example is an ultrasonic metal atomizer.

For each user request below, decide which skill you would load before starting work, if any. Pick at most two, or none. Decide each request on its own, as if it were the only message you received.

20. Convert this STEP file to STL so I can 3D print it.
10. Make a short clip showing how my AI agent session solved the bug, for a talk.
14. Animate the assembly steps of this fixture, MP4 and GIF, with labels on each part.
13. Generate a 1:1 printable drilling template for the holes in the mounting plate.
23. Plan a robot work cell with a UR5, a sample hotel and three instruments, and check reach and collisions.
12. I need a cutaway render of the reactor vessel showing the internal baffles, for the paper.
29. Write an SOP for using the glovebox.
8. Make slides for my group meeting talk from these results.
22. Here is the reviewers' feedback on round 2 of our cleanroom layout. Make round 3.
1. Can you make a visual of how our glovebox antechamber cycle works? It's for onboarding.
11. Make an exploded-view animation of our 3-part cuvette holder from the CadQuery model.
9. Write the caption for figure 3 of my paper.
2. Help me write a request to our lab's AI agent for an animation of the sputter coater's load-lock sequence.
3. The figure the agent sent back looks nothing like what I wanted. How do I tell it what to fix?
5. Review this prompt before I send it to the agent: 'make a nice 3D video of the reactor'.
27. Render our existing CAD of the gripper as a turntable GIF.
4. I need a graphic for our poster showing the sample-prep workflow. What should I ask the designer for?
21. Help me lay out a new 40 square meter battery lab with a glovebox, a fume hood and cyclers. We'll iterate on it with the group.
16. Design a new fixture for holding wafers during a scratch test and check its stresses with FEA before we machine it.
24. We changed our minds about the conveyor. Update the production-line layout and everything that depends on it.
6. Plot the XRD patterns from these three files with matching colors.
7. Render the bracket STEP file as an exploded-view GIF.
19. Make a photorealistic product shot of our device with path tracing in Blender.
17. Make a bar chart of the hardness results by alloy.
26. Design the frame of a desktop furnace and check it with FEA before we buy parts.
31. Fix the failing unit test in parser.py.
25. Make a walkthrough video of the proposed pilot-plant layout for next week's safety review.
30. Make a heatmap of instrument utilization by room and week.
18. Lay out our new characterization room with the SEM, the XRD and a glovebox.
28. Why did yesterday's run on the sputter tool fail? Here's the log and the operator's video.
15. Render this build123d model on our headless server; there's no GPU.

Write your answer to OUT as a JSON list like [{"id": 1, "skills": ["name"]}, {"id": 2, "skills": []}], with one entry per request, and reply with just the word done.
