# Where the signs go in CB154

The three caution signs in [`SOP/signs/`](..), placed in CB154 on the room model from
[PR #441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441) (issue #434), and the supplies each one
needs beside it. The model's positions come from the two-phone walk of 30 November 2026, so the room may
have changed since.

![Where the signs go, on PR #441's plan of CB154](plan.png)

*[`plan.png`](plan.png): PR #441's [`populate/plan.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/plan.png)
at `97a1dc3`, marked up by [`annotate_plan.py`](annotate_plan.py). Grid 1 m.*

"Containment" is the atomizer enclosure in the top left of the plan: galvanized steel, 17 × 10.3 ft, with
clear PVC strip curtains in two doorways. The **island door** is the 4.3 × 7 ft opening at the free corner,
facing the island and the H2D bench. The **sink door** is in the other face, at the wall end, facing the sink
counter and door 154-2. The powder cabinet, the consumables desk, the prep table with the doser and balance,
and the rePowder are all inside.

## The seven signs

Every sign is centred at eye level, 60 in off the floor, except R2, which sits a little higher to clear the
doser. The strips move, so the door signs go on the steel beside each doorway, not on the curtain.

| Code | Sign | Where | Plan position (m) | Faces |
| --- | --- | --- | --- | --- |
| G1 | Gloves | Outside the island door, on the steel panel just left of the doorway | x 3.31, y 3.19 | the room |
| G2 | Gloves | Outside the sink door, on the steel panel between the doorway and the free corner | x 5.25, y 2.69 | the room |
| I1 | IPA | Inside the island door, back to back with G1 | x 3.31, y 3.14 | into the enclosure |
| I2 | IPA | Inside the sink door, back to back with G2 | x 5.20, y 2.69 | into the enclosure |
| R1 | Respirator | On the powder cabinet's doors, where the jars are kept | x 0.49, y 1.28 | into the enclosure |
| R2 | Respirator | On the steel behind the prep table, above the doser and balance, centred 64 in | x 2.71, y 3.14 | into the enclosure |
| R3 | Respirator | On the block wall just left of the rePowder, where the chamber is opened and powder collected | x 2.60, y 0.00 | into the enclosure |

Plan positions are PR #441's: x from the page-left wall, y down from the page-top wall.

**Printing seven.** [`safety-signs-letter.pdf`](../safety-signs-letter.pdf) printed twice gives two of each
sign. Print its page 2 once more for the third respirator sign.

**Mounting.** The doors' signs and R2 go on galvanized steel, so magnetic sign pockets or magnet strips on
the back of the laminate hold them and let them move. R1 goes on the cabinet's steel doors the same way.
R3 is on painted block, so it needs removable mounting tape.

### Why these spots

- **A sign belongs where its action happens, with what it asks for right beside it.** Warnings work best
  close to the hazard in place and time, and people follow them more when doing so is easy
  ([Wogalter, Conzola and Smith-Jackson 2002](https://doi.org/10.1016/S0003-6870(02)00009-1); the
  [signs README](../README.md#where-to-put-them) has more).
  - So the gloves sign is on the outside of each doorway, where you decide to go in, with gloves under it.
  - The IPA sign is on the inside, where a tool is about to leave, with the brush, the IPA and the wipes
    under it.
  - The respirator signs are where powder is opened and moved: the jars' cabinet, the doser and balance,
    and the atomizer's chamber.
- **Both doors get the pair.** People use both, so a sign at only one of them is skipped half the time.
  Putting G and I back to back on the same panel keeps them to one spot per door.
- **Not more than seven.** Every extra sign makes the rest easier to ignore (Wogalter et al. 2002), so
  there is no sign where nothing is decided, such as on the room's main door.

## What else is needed

What the 30 November walk shows, from PR #441's [`inventory.csv`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/inventory.csv),
and what the signs need in place before they make sense:

1. **Move the gloves out of containment.** The box of nitrile gloves the walk found is on the
   consumables desk *inside*, in the far corner (frame `t0329_B`): about 3.7 m in a straight line from the
   island door and 4.4 m from the sink door, past the prep table or the atomizer. As things stand, the gloves sign
   can't be followed. Mount a glove dispenser (S, M, L, XL) under G1 and under G2.
2. **Move the respirators out too, and store them sealed.** A respirator lies on the same desk, beside a
   bag of powder (`t0329_B`). OSHA wants respirators "stored to protect them from damage, contamination,
   dust" ([1910.134(h)(2)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134)),
   and a mask kept in the dustiest room in the lab is contaminated on the inside before it is ever put on.
   Keep them in a closed box or labelled bags outside the island door, beside G1, and put them on there.
   This is also where the sign's own conditions get checked: fit test, medical evaluation, filters.
   The [signs README](../README.md#before-the-respirator-sign-goes-up) covers what has to happen before
   the respirator sign goes up.
3. **An IPA station inside each door, under I1 and I2.** A non-sparking brush, IPA in a wash bottle or a
   tub of IPA wipes, lint-free wipes, and a small **self-closing metal can for used wipes** on the floor
   below. That last item answers the signs README's open question of where used wipes go: a wipe with IPA
   and aluminium fines in it is flammable waste, and AMAZEMET's own equipment list asks for a "Container
   for flammable waste". Empty the can into the lab's hazardous-waste stream, not the general bin. The walk
   found the lab's Kimtech wipes on the sink counter, outside, and a blue wash bottle on the second work table
   inside. It also shows a coiled blue air hose on the consumables desk. If that is ever used as a blow gun,
   it is what the IPA sign's "Never blow powder off" rules out.
4. **Take gloves off at the exit, then wash.** The gloves sign's note says to take them off inside before
   leaving and wash your hands. The sink door opens onto the sink counter (with the eye-rinse hose), so the
   natural route out is through that door. Gloves go in the used-wipe can or a lidded bin by the door, then
   hands get washed at the sink. One-way traffic (in by the island door, out by the sink door) is the green
   route on the plan. It is optional, but it keeps clean hands and fresh gloves away from the way out.
5. **Wall-mount the Class D extinguisher.** It stands on the floor by the 154A door, about 3 m from the
   sink door, which is close enough: NFPA 10 and OSHA
   ([1910.157(d)(6)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.157)) ask for a Class D
   unit within 75 ft of a combustible metal powder hazard. Its wall
   mount is still open on the punch list ([#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288)),
   and a location sign above it would make it findable from the enclosure.
6. **Check the sign spots in the room before mounting.** The model is from one walk. G1 has the tall
   carton and the H2D bench in front of it, and R2's spot behind the doser has not been photographed
   square-on. If something blocks a spot, move the sign along the same panel rather than to another wall.

## Regenerating `plan.png`

```bash
pip install pillow
python3 SOP/signs/cb154/annotate_plan.py            # fetches #441's plan.png at 97a1dc3
python3 SOP/signs/cb154/annotate_plan.py plan.png   # or marks up a local copy
```

The positions are in `SIGNS` at the top of the script, in the plan's metres. The thumbnails come from
[`../previews/`](../previews), so rerun it after changing a sign.
