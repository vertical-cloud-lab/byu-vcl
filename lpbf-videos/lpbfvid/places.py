"""Where the charge station stands inside the atomizer enclosure, as plain numbers (world mm, z up; see cb154.py).

Sterling on PR 488 (2026-12-03): "the multi-doser should have been inside the enclosure". The first enclosure layout
(2026-11-30) had moved it out with the prep table when the printer took that table's wall, so video 4 carried the
cups out through the strip curtain and back in. Powder now stays inside the enclosure from the doser to the printer.

The printer's bench is full (the printer takes x 375..2825 of its 2700 mm), the consumables desk can't be reached by
a MiR250 (the cabinet and the heat exchanger leave a 600 mm gap in front of it, and a MiR250 with its Class D unit is
0.79 m across), and the floor in front of the rePowder's right side is where arm 1 stands to work the furnace's latch,
lid and sealing-rod lever (PR 318's atom_latch.A_AT, whose moves were audited from there: a MiR250 at world
(2652, -1288.5) covers x 2252..3052, y -1578..-998). So the charge station goes to the two walls right of it:

  * the multi-doser (PR 318's chain carousel v5, 920 x 690 mm, 854 mm tall) on a table along the page-right wall,
    where PR 441 draws the Nilfisk ATEX vacuum, its shuttle's port turned to the room (-x);
  * the vacuum press (PR 318's Specac Atlas Autotouch 15T with the evacuable die, alloy_press) on a table against the
    page-top wall between the rePowder's right side and the argon rack, its front to the room (-y), with a block of
    plugs beside it: the arm sets a plug in a cup's mouth there, just before the press drives it home;
  * the Nilfisk, which stands on castors, moves to the dead end of the aisle, between the powder cabinet and the
    heat exchanger, in front of the printer's gas module;
  * the chair that stood there (moved there by the first enclosure layout) goes outside, by the transformer.

The empty Al cups ride in on arm 1's own cup carrier (PR 318's charge.carrier, on its cabinet top), from the powder
cabinet, which PR 441 lists as holding cups.

All of this is assumed (nothing documents it) and is listed in the PR. This module imports nothing, so the route
check (v3_plan) and the shared set (stage) read the same numbers.
"""

LAYOUT_DOSER = "inside"           # lpbfvid.stage reads LPBF_DOSER=inside|outside (outside: the 2026-11-30 layout)

# a table: x0, x1, y0, y1 (its top's outline) and h (its top's height). PR 441's prep table is 0.76 m high.
DOSER_TABLE = dict(x0=3515.0, x1=4235.0, y0=-1380.0, y1=-400.0, h=760.0, t=30.0, leg=50.0)
PRESS_TABLE = dict(x0=2665.0, x1=3470.0, y0=-620.0, y1=-30.0, h=760.0, t=30.0, leg=50.0)

# the multi-doser's frame (carousel.Carousel's "md"): origin on the table top, turned DOSER_YAW about z so its -y side
# (the shuttle's port) faces -x. Its outline, x -530..390, y -470..220 in that frame, is then world x 3530..4220,
# y -1350..-430: 15 mm inside the table's edges at the wall and the room, 30 and 50 mm at its ends
DOSER_XY = (4000.0, -960.0)
DOSER_YAW = -90.0
# the press's frame (vacuum_press: origin at the centre of its footprint, front = -y). Everything of it (the pump at
# x -560..-270, the tower to x 212, the stand and the punch's rest to y -350, the Ar line to y 223, press frame) is then
# on the table: 20 mm inside its left edge, 13 mm inside its right and 6 mm inside its front
PRESS_XY = (3245.0, -264.0)
PLUG_XY = (2765.0, -530.0)        # the block of plugs, on the table's front left, in front of the pump
# the Nilfisk ATEX vacuum (PR 441 station "vacuum", 566 x 760 mm): its centre, and where it goes
VACUUM_C0 = (3931.92, -762.0)
VACUUM_C1 = (845.0, -1785.0)      # x 562..1128 (the cabinet ends at 534), y -1405..-2165; the heat exchanger stands
                                  # just above it since stage.HX_AT moved it off the rePowder's door side
# PR 441's heat exchanger moved off the rePowder's door side, into the tall bin's place by the powder cabinet
# (lpbfvid.stage.HX_AT says why): world x 539..1139, y -1430..-825
HX_MOVE = (-594.0, -28.0)
CHAIR_TO = (1150.0, -3450.0)      # PR 441 prop 5, outside the page-bottom wall between the transformer and the prep table

# where arm 1 stands to make up the charge: one stop for the doser's hand-over, the rack, the press and its rests, and
# the carrier on its own cabinet (all within 0.71 m of the arm's base), its arm side (+y) toward the press table. It
# stands on the line through atom_latch.A_AT (world (2652.3, -1288.4), heading 0), so it goes from here to the furnace
# and back by driving straight along x: nothing near the tables leaves room to turn on the spot (a MiR250 sweeps 526 mm)
CHARGE_STOP = (3060.0, -1288.42, 0.0)
# the camera units and displays DAL PR 189 adds to the rePowder (atom_cams), world bounds in plan: the front unit
# stands 236 mm proud of the chamber, so a MiR250 on the line above must keep its centre at x >= 2511
CAM_UNITS_BOX = (1782.0, 2079.0, -1084.0, -496.0)
