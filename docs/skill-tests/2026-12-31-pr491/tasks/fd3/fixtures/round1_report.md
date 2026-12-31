# Thin-film characterization cell: round 1

The arm moves a sample from the hotel to the four-point probe, the ellipsometer and the UV-vis, then back
(`motion.csv`, 102 s). Geometry is in `cell.json`; `arm.py` turns the keyframes into joint angles and link
positions at 30 fps.

- Animation: `round1_topview.gif` (top view, 10 fps, clock top left), made by `render_round1.py`.
- Collision check: **PASS, no collisions** (`check_round1.py`, every frame at 30 fps).
