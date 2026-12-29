"""At the five best designs a BOFN run found by day 730 (seed 0), the gap between BOFN's network output
(margin_of: each check's mean) and the incumbent's scale (coupon_margin: mean less one sd), over 200 bars draws."""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from twin.parts6 import engine as E, policies as P
for part in ("P1-injector", "P2-tank", "P3-fuelnozzle", "P4-pylonbracket", "P5-kickbracket", "P6-horn"):
    run = E.Run(part, "bofn", 0, days=730)
    run.run(P.BOFN(run, 0))
    tops = P.top_designs(run, 5)
    gaps = []
    for u in tops:
        for _ in range(200):
            m = run.truth.measure_bars(np.asarray(u)[None, :])
            gaps.append(float(P.margin_of(run.part, {k: np.asarray(v, float) for k, v in m.items()})[0]
                              - run.truth.coupon_margin(m)[0]))
    g = np.array(gaps)
    print(f"{part}: model scale minus incumbent scale at the top-5 designs: mean {g.mean():+.3f}, "
          f"10-90 % {np.percentile(g,10):+.3f}..{np.percentile(g,90):+.3f}; best measured {run.best_m:.3f}")
