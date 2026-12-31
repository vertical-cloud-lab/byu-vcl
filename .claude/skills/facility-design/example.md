# Example: a robotic lab designed over many review rounds

One lab designed a "vertical lab" with an agent: storage towers (vertical lift modules) holding instruments on
trays, mobile robot arms serving them, and about fifty instrument models. Each round the agent updated the
models, rendered every workflow as a clip, joined the clips into one long narrated video with chapters, and the
PI replied with notes keyed to timestamps. It ran for about five weeks. This is one project, so the rules in
`SKILL.md` are generalizations from it, not measured effects.

**A check that passed because it was lax.** After "the robot arm didn't respect collisions with itself, at all",
the agent added collision checking, and a later round reported zero collisions. A screenshot showed a gripper
inside a fixture: the rule had allowed it. The stricter audit (every link and the gripper against every drawn
body, every frame, reported per clip) found faults that no path planning could remove; they needed new poses or
new hardware, such as an ejector pin to lift a part off a shelf.

**A decision that kept coming back.** The design switched from a rail-mounted arm to mobile arms ("Just stick
with the mobile manipulator setup"). It took three prompts, and a clip reused from an earlier round still showed
the rail days after a reply said it was gone everywhere. Removing something from every output needs a search
of every output, reused media included.

**Timestamped review.** Notes like "28:08 that vacuuming seems pretty clearly to have interference with the
machine" and "the angle and transparency at 32:20 is off" worked because the video had chapters and a running
clock, so each note mapped to one clip and frame. A feedback ledger (every point, its status, where it landed)
later showed that one of the first requests had gone unanswered for eleven days.

**Models checked against footage.** Drawing each model's outline over frames of real video showed that two
instruments had been modeled as the wrong machine (another maker's polisher, another generation of a
diffractometer). Nothing in the renders alone had looked wrong.

**What the renders found.** Checking the models against the vendors' numbers turned up real design problems: a
powder doser 3.5 mm too tall for the tower's tray opening, a vial held so that no arm could lift it straight
out, and a press too tall and heavy for any tray. Each became a decision for the lab, not a quiet adjustment.

**What broke the runs** is in [environment.md](environment.md): overloaded runners, renders lost with the
machine, and targets the CPU couldn't meet.
