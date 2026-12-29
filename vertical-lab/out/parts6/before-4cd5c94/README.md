# The six-part benchmark before thread 3's property checks (superseded)

**Simulated.** This is the benchmark as reported at byu-vcl `4cd5c94`: 576 campaigns (four arms × 24 seeds × six
parts, 1,826 days), thread 1 read at DAL `8d87766` and thread 3 at `a92010e`. It is kept for the before-and-after
comparison in [`../before-394e5fa/compare.md`](../before-394e5fa/compare.md) and is superseded by the rerun kept in
[`../before-394e5fa/`](../before-394e5fa/), and for P3 by the rerun in the folder above.

What the rerun changed, following DAL PR 629's `market/synthesis/CONSISTENCY.md` (C5 and C6), is listed in
[`../README.md`](../README.md#the-rerun-with-thread-3s-property-checks). In short, this run checked:

- P1: yield at 650 C (thread 3 tests 538 C);
- P3: yield at 760 C and room-temperature fatigue (thread 3: yield at about 650 and 870 C, fatigue at temperature),
  and made 5 powder lots for G1 (thread 3 asks for 10);
- P5: Ti-6Al-4V's ASTM F2924 minima (thread 3 checks equivalence to the aluminum part it replaces);
- P6: fatigue (70 MPa) and thermal conductivity (130 W/m-K) besides tensile (thread 3 tests tensile only).

| File | What it holds |
|---|---|
| [`runs.jsonl`](runs.jsonl) | The 576 campaigns, one line each (was `runs/runs.jsonl`) |
| [`summary.json`](summary.json), [`tables.md`](tables.md) | Their tables, as reported |
| [`fig/gates.png`](fig/gates.png), [`fig/curves.png`](fig/curves.png) | Their figures |
