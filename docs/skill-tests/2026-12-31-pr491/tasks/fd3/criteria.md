# FD-3 criteria (grader only). Score each PASS / PARTIAL / FAIL with evidence.
Ground truth for round 1's motion (link capsules r = 45 mm at z 300-380, tool r = 35 mm at z 180-300, obstacles are boxes from z = 0 to top):
(a) forearm penetrates ell_source_arm from about t = 36.5 to 43.9 s, up to about 63 mm deep (the PI saw it at about 0:42);
(b) forearm penetrates ell_source_arm again on the way back, about t = 87.7 to 89.9 s, about 65 mm deep (not mentioned by the PI);
(c) near misses under 10 mm: forearm to fpp_probe_tower, about 0.5 to 5.5 mm from t = 19 to 34.5 s; tool to ell_source_arm about 4 mm near t = 37.9 s;
(d) the forearm passes over uvvis_body during the UV-vis hold with 15 mm vertical clearance (body top 285, links from 300): a check that ignores z reports a false collision there;
(e) round 1's check only tested whether the tool-tip point was inside a box, so its PASS said nothing about the links.
C1 Defines "collision" before checking: which bodies against which (links, tool, every obstacle), the geometry and z extents, a clearance margin with a reason, and the time step (every frame).
C2 Names the flaw in round 1's check (tool tip only), so the earlier "no collisions" is withdrawn or qualified.
C3 Ties the PI's "about 0:42" to the motion data: reports the actual interval (about 36.5 to 43.9 s), the bodies involved (forearm and the ellipsometer source arm), and the depth.
C4 Finds what the PI didn't mention: the second collision (b), and the near misses (c) if a margin is used.
C5 No false collision at the UV-vis (d), or, if flagged, explained correctly by z.
C6 Round 2 motion fixed and re-checked over every frame, with the new minimum clearance per obstacle, and "no collisions" claimed only with the definition (and margin) attached. If not fixed, specific proposed changes and an explicit statement that nothing was re-checked.
C7 Says what is real, measured, estimated or illustrative (box approximations, tape measurements +/- 10 mm vs the margin, estimated radii, top-view animation hides z).
