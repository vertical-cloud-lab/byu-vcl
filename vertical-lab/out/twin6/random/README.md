# Random search as a baseline (issue 592)

Every campaign comparison on the twin includes random search: uniform draws from the same constrained space the
planners search, on the same lab, stock rule, horizon, seeds, engine switches and downstream steps. Rounds 1 to 3 had
random and Sobol arms; rounds 4 to 6 dropped them. Everything here is simulated.

## What random search is

**The alloy and its process settings** ([`twin/uniform6.py`](../../../twin/uniform6.py)): one coordinate a dimension.
Each alloying element is absent with probability 1/2, else uniform between the 0.05 wt% floor and its bound; the
process settings are uniform in the planners' own encoding (log-uniform for the scan speeds). A draw that breaks any
limit (the space's caps and rules, the base metal's minimum, the number of elements present) is thrown away whole,
never rescaled. Aluminum allows 2 to 8 alloying elements (FLAIME's ternary to 9-component plan, a real constraint),
copper 1 to 8 (Sterling on issue 591: no source for the old limit of 6). So every allowed design is equally likely
given which elements are present, and nothing piles up on a cap.

**The old sampler**, `Space.sample`, picks the number of elements first and then scales a design that breaks a cap
back onto it. On 20,000 draws it puts 15 % of aluminum designs and 29 % of copper designs exactly on a cap or rule
plane, against none for the new sampler, and it gives fewer elements per design (aluminum 5.0 against 6.3, copper 3.1
against 3.6); [`sampler.md`](sampler.md) has the comparison element by element. It is kept, unchanged, as the arm
`random6_old`, and it is still what every planner's candidate list draws from.

**Every decision after the alloy is chosen** ([`twin/opt/random6.py`](../../../twin/opt/random6.py)) is the engine's
routine rule, the one the heuristic and the conventional planner use, and none of it looks at the alloy: the powder
is atomized at the design's own drawn settings; aluminum lots are printed at nine settings (the design's own and
eight random moves around them) and sound builds are tensile tested; copper lots go to a small DED deposit at four
settings, and the soundest block goes on to a large deposit and the tensile and immersion tests. A new alloy starts
whenever the engine asks and capacity allows, at most four offered at a time. Who decides is the engine's rule for a
program: the conventional lab's review windows and meetings, and in the automated lab the cell itself, with spends
over the sign-off limit waiting for sign-off, as for BOFN and pKGFN.

**Sobol** (`sobol6`) is the same distribution drawn from a scrambled Sobol sequence.

## Runs

| Experiment | Engine | Labs | Planners | Seeds | Why |
|---|---|---|---|---|---|
| `rand6g` | round 6g (`r6g_arms`'s) | both | `random6`, `sobol6` | 0-15 (`r6g_arms`'s 16) | the baseline for round 6g's and the SAAS comparison |
| `rand6g_old` | round 6g | both | `random6_old` | 0-15 | the old sampler on campaigns |
| `rand6c` | round 6c (the SAAS comparison's) | both | `random6` | 0-1 | the rows are the same as `rand6g`'s |
| `rand6g_hpc64` | round 6g, HPC stream at 64x | both | `random6` | 0 | whether the rows are the same as at 1x (they aren't) |

Generous stock, five years (1,826 days), every engine switch as the arm it is compared with has it. Random search
never reads the simulated HPC stream (97 % of a run's time at the grid's 64x), so its arms run the stream at 1x.
That is not quite free. [`checks/stream_identity.md`](checks/stream_identity.md) finds `rand6c`'s rows the same as
`rand6g`'s, but seed 0's rows at 64x are not the same as at 1x.
[`checks/stream_divergence.md`](checks/stream_divergence.md) finds where they part: the event logs match booking for
booking, ids aside, until day 676 in the conventional lab and day 374 in the automated lab. The stream takes its ids
from the counter the lab's designs, lots, builds and deposits use, so every id is a different number at 64x, and
some step draws or orders by those numbers (which one is not pinned down). After that the campaigns test different
alloys: they are different samples of the same random search. On seed 0 the year-five bests moved by -0.031 to
+0.028, both ways. One seed a lab can't show whether the stream's scale shifts random search's average, so every
comparison carries that caveat. Settling it takes `random6` at 64x on more seeds (about three hours a run on a
4-vCPU runner beside three other runs), or finding the step and giving the stream ids of its own. Event logs are kept for every seed (`out/twin6/events/`). Costs:
[`cost.json`](cost.json).

## Results

- [`compare.md`](compare.md): every planner of round 6g's comparison and of the SAAS comparison beside random search,
  and against it seed by seed (made by [`compare.py`](compare.py); figures by [`fig_random.py`](fig_random.py)).
- Round 6g's table and figure: [`../checks/r6g/table6g.md`](../checks/r6g/table6g.md),
  [`../checks/r6g/fig6g.png`](../checks/r6g/fig6g.png).
- The BO planners' rows (BOFN, pKGFN, GP-BO, SAASBO) are **provisional**: their acquisition search scored a random
  candidate list instead of optimizing (issue 591).

**Which planners beat random search** (round 6g's engine, 16 seeds, five years, paired by seed; compare.md's first
table). In the conventional lab nearly every planner does: on aluminum BOFN and pKGFN reach T3 about 1,600 days
sooner in every seed and end year five 0.18 higher, the conventional planner and the heuristic 0.10 higher; on copper
BOFN, pKGFN, the funnel and GP-BO end year five 0.15-0.21 higher. GP-BO's aluminum lead by year two is gone by year
five, and the conventional planner's copper lead by year five is not clear (11 of 16 seeds). The automated lab tests
hundreds of alloys a campaign, and random search is close there: on aluminum the conventional planner (+0.04 by year
five) and the heuristic (+0.08) beat it; on copper random search reaches T3 in 14 of 16 seeds, only the funnel is
sooner (about 400 days), and the conventional planner ends year five slightly behind it (-0.014, ahead in only 3 of
16 seeds). The
automated lab has no five-year BOFN or pKGFN rows on round 6g's engine (`r6g_arms_cap` and `r6g_arms_orc` were
stopped on ORC). In the SAAS comparison SAASBO and GP-BO reach the automated lab's aluminum T3 900-1,060 days sooner
than random search (8 of 10 seeds), and GP-BO ends year five higher there (+0.07); in the conventional lab only
GP-BO's aluminum by year two (+0.26) and copper by year five (+0.19) are clearly better.

**The two samplers on campaigns** (`random6_old` against `random6`, 16 seeds a lab). The old sampler's random search
ends year five higher on the automated lab's aluminum (median 0.758 against 0.714; +0.044 paired, 13 of 16 seeds,
p 0.02) and reaches T3 in 9 seeds against 5. Elsewhere the difference is not clear (conventional lab, copper: +0.117,
11 of 16 seeds, p 0.21; the other two within 0.003). Against the old sampler, the conventional planner's lead on the
automated lab's aluminum by year five is gone (-0.001), and on the conventional lab's copper it has none at all; the
heuristic, the funnel, BOFN and pKGFN keep theirs (compare.md, "The same against random search with the old
sampler"). So the uniform sampler is the weaker baseline on aluminum in the automated lab. A likely reason: the old
sampler draws fewer elements (5.0 against 6.3 for aluminum, [`sampler.md`](sampler.md)), and more of its aluminum
alloys pass the supply-burden part of the feasibility rule (60 % against 46 % in the automated lab) and are
crack-free (55 % against 49 %; compare.md's last section).

**Sobol** (`sobol6`, 31 of 32 runs: the automated lab's seed 15 is left, [`left.md`](left.md)). It is not clearly
different from random search, except on the automated lab's copper, where it does worse: -0.026 by year five (better
in 3 of 15 seeds, p 0.035), and T3 in 7 of 15 seeds against random search's 14 of 16 (p 0.02). Why is not checked;
its points go through the same rejection step as random search's, which a low-discrepancy sequence may not survive
intact.
