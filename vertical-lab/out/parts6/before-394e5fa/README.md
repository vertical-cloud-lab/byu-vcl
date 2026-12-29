# The six-part benchmark with thread 3's property checks, before the P3 rerun (superseded for P3)

**Simulated.** This is the benchmark as reported at byu-vcl `394e5fa`: 576 campaigns (four arms × 24 seeds × six
parts, 1,826 days) with thread 3's property checks and lot counts (DAL PR 629, `CONSISTENCY.md` C5 and C6), thread 1
read at DAL `8d87766` and thread 3 at `a92010e`. It is kept for the before-and-after comparison in
[`../compare.md`](../compare.md).

Since then, P3-fuelnozzle's 96 campaigns have been rerun with thread 3 at DAL `0270678`, where P3-T09 (the engine
tests: 150-h endurance, initial maintenance inspection and teardown, 120-365 days and $2M-$20M) is gone and P3-T10
depends on the component and material rows (C10). The parts are now valued with thread 1 at `1fa0c42`, which changes
only P2's value of a month, $162,506 → $148,339 (C11). The other five parts' 480 campaigns are the same lines here and
in [`../runs/runs.jsonl`](../runs/runs.jsonl). See [`../README.md`](../README.md#the-p3-rerun-without-the-engine-tests).

| File | What it holds |
|---|---|
| [`runs.jsonl`](runs.jsonl) | The 576 campaigns, one line each (was `runs/runs.jsonl`) |
| [`summary.json`](summary.json), [`tables.md`](tables.md) | Their tables, as reported |
| [`fig/gates.png`](fig/gates.png), [`fig/curves.png`](fig/curves.png) | Their figures |
| [`compare.md`](compare.md) | This run against the one at `4cd5c94`: what thread 3's property checks changed (`python -m twin.parts6.compare checks`; the numbers are as reported at `394e5fa`, and only the links and this note differ) |
| [`sources/`](sources/) | The copies of thread 1's and thread 3's files this run read, so its value of the speed-up can be remade as it was |
