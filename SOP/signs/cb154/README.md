# Where the signs go in CB154

The four caution signs in [`SOP/signs/`](..), placed in CB154 on the room model from
[PR #441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441) (issue #434), and the supplies each one
needs beside it. The model's positions come from the two-phone walk of 30 November 2026, so the room may
have changed since.

![Where the signs go, on PR #441's plan of CB154](plan.png)

*[`plan.png`](plan.png): PR #441's [`populate/plan.png`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/plan.png)
at `97a1dc3`, marked up by [`annotate_plan.py`](annotate_plan.py). Grid 1 m.*

![The signs and supplies in PR #441's 3-D model](views.jpg)

*[`views.jpg`](views.jpg), and each view on its own in [`views/`](views): the seven signs at true size (8.5 × 5.5 in)
on the walls of PR #441's three.js model, rendered by [`render.mjs`](render.mjs) and labelled by
[`compose_views.py`](compose_views.py). The boxes are placeholders for supplies, not products: blue for a glove
dispenser, purple for sealed respirator and goggle storage, orange for the brush, IPA and wipes, and red for the self-closing
can.*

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
| R1 | Respirator and goggles | On the powder cabinet's doors, where the jars are kept | x 0.54, y 1.28 | into the enclosure |
| R2 | Respirator and goggles | On the steel behind the prep table, above the doser and balance, centred 64 in | x 2.71, y 3.14 | into the enclosure |
| R3 | Full-face respirator | On the block wall just left of the rePowder, where the chamber is opened and powder collected | x 2.60, y 0.00 | into the enclosure |

Plan positions are PR #441's: x from the page-left wall, y down from the page-top wall.

**Printing seven.** Print [`safety-signs-letter.pdf`](../safety-signs-letter.pdf) twice. That gives two of
each sign, and one full-face sign is spare. Cougar Creations (1010 WSC) can print them on card stock, cut
them and laminate them in one visit ([Printing and mounting](../README.md#printing-and-mounting)).

**Mounting.** The doors' signs and R2 go on galvanized steel, so magnet sheet on
the back of the laminate holds them and lets them move. Not magnetic pockets: their open slot collects
powder ([Printing and mounting](../README.md#printing-and-mounting)). R1 goes on the cabinet's steel doors the same way.
R3 is on painted block, so it needs removable mounting tape.

### Why these spots

- **A sign belongs where its action happens, with what it asks for right beside it.** Warnings work best
  close to the hazard in place and time, and people follow them more when doing so is easy
  ([Wogalter, Conzola and Smith-Jackson 2002](https://doi.org/10.1016/S0003-6870(02)00009-1); the
  [signs README](../README.md#where-to-put-them) has more).
  - So the gloves sign is on the outside of each doorway, where you decide to go in, with gloves under it.
  - The IPA sign is on the inside, where a tool is about to leave, with the brush, the IPA and the wipes
    under it.
  - The respirator signs are where powder is opened and moved. The respirator-and-goggles sign is on the
    jars' cabinet and over the doser and balance. The full-face sign is beside the atomizer's chamber.
    [Full face or half mask](../README.md#full-face-or-half-mask) has the reasons for the split.
- **Both doors get the pair.** People use both, so a sign at only one of them is skipped half the time.
  Putting G and I back to back on the same panel keeps them to one spot per door.
- **Not more than seven.** Every extra sign makes the rest easier to ignore (Wogalter et al. 2002), so
  there is no sign where nothing is decided, such as on the room's main door.

## What else is needed

What the 30 November walk shows (PR #441's [`inventory.csv`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97a1dc3/docs/lab-tour/populate/inventory.csv)),
what the threads say, and what the signs need in place before they can be followed. Ronnie's list in
[DAL#267](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/267), where the three rules come
from, already asks for the first of these: "Have gloves and other PPE on the outside of the box so you have to
suit up before you go in." Its "Figure out where to print/put signs" box is still unticked; this page is the
answer.

1. **Move the gloves out of containment.** The walk's box of nitrile gloves is on the consumables desk
   *inside*, in the far corner (frame `t0329_B`), about 3.7 m from the island door and 4.4 m from the sink
   door. As things stand, the gloves sign can't be followed. Put a glove dispenser (S to XL) under G1 and
   under G2. Brackets for glove boxes, a coat hook and an IPA-bottle holder were designed to print in
   [DAL#231](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/231#issuecomment-6531430553), but
   "Nothing has been printed". Ronnie also asked for longer gloves, since wrists were exposed (DAL#267).
2. **Move the respirators out too, one sealed and labelled per person, with goggles.** A respirator lies on the same desk,
   beside a bag of powder (`t0329_B`). OSHA wants respirators "stored to protect them from damage,
   contamination, dust" ([1910.134(h)(2)(i)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134)),
   and a mask kept in the enclosure is dusty inside before anyone puts it on. Keep them in a closed box
   outside the island door, beside G1, each in its own labelled bag ("Designated masks for everybody",
   DAL#267). The lab has two full-face P3 masks from AMAZEMET
   ([DAL#309](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/309#issuecomment-7327205786))
   and 3M half masks with 2291 P100 filters, the first kept in its resealable bag
   ([#15](https://github.com/vertical-cloud-lab/byu-vcl/issues/15#issuecomment-3930191927)). The half masks
   need close-fitting goggles beside them, since the respirator-and-goggles sign allows a half mask only
   with goggles. Two full-face masks cover two people at the atomizer; anyone else who opens it or cleans it
   needs their own. Nothing on record shows a fit test or medical clearance for anyone. That has to come first: see the signs README's
   [Before the respirator signs go up](../README.md#before-the-respirator-signs-go-up).
3. **Coat hooks and a lidded bin inside each door, under I1 and I2, with the IPA station.** Hooks and a
   glove bin inside the strips are on the punch list, and #32 proposed the way out: "Close containers → coat
   off → gloves off → tacky mat → wash hands"
   ([#32](https://github.com/vertical-cloud-lab/byu-vcl/issues/32#issuecomment-5719890109)). So under each I
   sign put:
   - the ESD coat hooks (AMAZEMET sent two ESD coats; the only hooks now are on the room door,
     [#22](https://github.com/vertical-cloud-lab/byu-vcl/issues/22#issuecomment-4049016760));
   - a non-sparking brush, IPA in a labelled squeeze bottle, and Kimwipes;
   - a small **self-closing metal can** for used wipes and gloves.

   The order follows [PR #80's advice](https://github.com/vertical-cloud-lab/byu-vcl/pull/80#issuecomment-5531494754),
   since the SDS lists alcohols as incompatible with the powder: dry-wipe the visible powder off first, then
   use a damp wipe, never a wet one or a spray. Let tools and wipes dry for at least 5 minutes before anything
   is bagged.

   The can answers the signs README's open question of where used wipes go. A wipe holding IPA and aluminium
   fines is flammable waste, and AMAZEMET's equipment list asks for a "Container for flammable waste". The
   punch list still has the waste stream for metal-powder wipes open. Until it's settled, empty the can into
   hazardous waste, not the general bin.

   Ronnie's other idea cuts the wiping down: tools that always stay inside (DAL#267). The walk also shows a
   coiled blue air hose on the consumables desk. If that is ever used as a blow gun, that is what the IPA
   sign's "Never blow it off" rules out.
4. **Wash hands at the sink on the way out.** The gloves sign says to take them off inside and wash. The sink
   door opens onto the sink counter with its eye-rinse hose, so leaving that way puts the hand wash two steps
   from the strips. #32 puts it plainly: "The hand-wash is the control, not a second pair of gloves." One-way
   traffic, in by the island door and out by the sink door, is the green route on the plan. It is optional.
   The eye rinse has no test or flush log on record ([#18](https://github.com/vertical-cloud-lab/byu-vcl/issues/18)
   is open), and tacky mats are unconfirmed.
5. **Check the strips hold the air in.** Negative pressure has never been tested, and on one run "the smell
   made it out of the enclosure, too" ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)). A
   tissue held at each strip door should be drawn inward. The punch list has this test. The only AirGradient
   is inside the enclosure (alert above 5 µg/m³ PM2.5 for 15 min; peaks of 15.0 on 10 Nov and 17.7 on 13 Nov),
   so nothing measures the room the doors open onto.
6. **Wall-mount the Class D extinguisher.** It stands on the floor by the 154A door, about 3 m from the sink
   door, which is close enough: NFPA 10 and OSHA
   ([1910.157(d)(6)](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.157)) want a Class D
   unit within 75 ft of a combustible metal powder hazard. A mount about 4 ft west of the strip curtain was
   proposed in [DAL#126](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/126#issuecomment-7022893851).
   The mount is still open on the punch list ([#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288)).
7. **Store the IPA and the powder the way the college's plan says.** Page 9 of the
   [chemical hygiene plan](../../../byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf) says:
   - "Flammable chemicals are to be stored in Flammable Storage Cabinets unless permission by the College is
     otherwise granted". The lab bought 4 L of IPA
     ([DAL#143](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/143#issuecomment-6353377493)),
     and no flammables cabinet is on record. Only the day's squeeze bottle belongs at the IPA station.
   - "Do not store chemicals above shoulder level". Yet powder bags and dosed cups have gone on the "top shelf
     of metal cabinet within the enclosure"
     ([PR #232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232#issuecomment-6326950156)). If that shelf
     is above shoulder height, keep the jars on the shelves below it, and secure the cabinet to the wall, which
     the same page asks of shelving.
8. **Check the sign spots in the room before mounting.** The model is from one walk. G1 has the tall carton
   and the H2D bench in front of it, and R2's spot behind the doser has not been photographed square-on. If
   something blocks a spot, move the sign along the same panel rather than to another wall.

## Regenerating the pictures

```bash
pip install pillow
python3 SOP/signs/cb154/annotate_plan.py            # plan.png; fetches #441's plan.png at 97a1dc3

# views: PR #441's lab-tour folder, set up once
mkdir -p /tmp/labtour && git fetch origin claude/issue-434-20261129-0336
git archive 97a1dc3 docs/lab-tour | tar -x -C /tmp/labtour
(cd /tmp/labtour/docs/lab-tour && npm ci && pip install cascadio trimesh pyyaml numpy scipy && python3 populate/build_assets.py)
LABTOUR=/tmp/labtour/docs/lab-tour node SOP/signs/cb154/render.mjs /tmp/cb154   # four PNGs, about 10 s in headless Chrome
python3 SOP/signs/cb154/compose_views.py /tmp/cb154                              # views/ and views.jpg
```

`render.mjs` changes nothing in the lab-tour folder: as it serves `scene/populate.js` it adds one line that hands
the scene to the script, then puts the signs (from [`../previews/`](../previews)) and the supply boxes in it.
`build_assets.py` needs `scipy` for the PiPER. Without it the script stops before writing the doser's GLB, and the
scene then never finishes loading, so `render.mjs` stops at the first page error instead of waiting.

The positions are in `PLACED` in `render.mjs`, and repeated in `SIGNS` in the two Python scripts, all in the
plan's metres. Rerun all three after changing a sign or moving one.
