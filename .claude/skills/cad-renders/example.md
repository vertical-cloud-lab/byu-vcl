# Example: ten step animations of a machine, from request to corrections

A lab asked for animations of the key steps of running an ultrasonic metal atomizer, for operator training. The
agent built a CadQuery model of the machine from the maker's renders, training videos and documented sizes, and
rendered ten step animations with `scripts/scene.py` (CPU only). Its own caveat, on screen and in the README: "The
3D model isn't measured."

What reviewers sent back, and what each correction became in the method:

| Reviewer said | Became |
| --- | --- |
| "the cut-out should be introduced at the appropriate time ... opening the lid initially without the cut out" | Every animation opens on the closed machine and cuts open only while the action is inside (`add_cuttable()`, `set_cut()`). |
| "You should be doing measurements, even if it's partly to get geometry ratios" | A source for every dimension, estimates marked ±15 %, and a comparison image of the model beside three video frames. |
| "things that are passing through other things like ghosts, which gets me wondering if the steps are in the right order, too" | An interference replay of every step without rendering. The draft had about 240 runs of interference; after fixes, none above 1.5 mm. The step order was fixed too. |
| "versions that I can use in a PPT presentation ... max 4-6 words at a time" | Switches for no text, frame size and frame rate, from the same scripts. |
| "the ultrasonic stack ... is assembled wrong, and every animation that shows the stack inherits it", with the real part order and sources | The stack rebuilt as separate parts; one model change, then every animation re-rendered with "re-render". |

Two things went wrong outside the scene itself. A run started a long render in the background and ended its turn,
which killed the render: keep long renders in the foreground. And two GIFs came out over the 5 MB limit after the
final re-render, because the GIF writer keeps its last attempt; check file sizes after every render.
