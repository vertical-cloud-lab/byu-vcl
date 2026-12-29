import sys, time, os
sys.path.insert(0, sys.argv[1])  # a PR 580 or 589 checkout's vertical-lab
import numpy as np
t0=time.time()
from twin.parts6 import engine as E, policies as P, truth as T, network as N
print('import', round(time.time()-t0,2))
t0=time.time()
run = E.Run("P2-tank", "bofn", 0, days=30)
print('Run()', round(time.time()-t0,2))
nm = P.NetModel(run)
U = np.random.default_rng(0).random((2000, 8))
tc = run.truth.calphad(U)
c1 = nm.calphad(U); c2 = nm.calphad(U)
err = c1 - tc[:,1]
print('crack range', tc[:,1].min().round(3), tc[:,1].max().round(3), 'sd', tc[:,1].std().round(3))
print('err sd', err.std().round(4), 'call-to-call diff sd', (c1-c2).std().round(4))
f = run.truth.f
for part in N.PARTS:
    r = E.Run(part, "bofn", 0, days=30); tr = r.truth; ff = tr.f
    tc = tr.calphad(U)
    dT = tc[:,0]
    c2k = T.sig((dT + 2.0 - ff["crack_mid"]) / ff["crack_w"]) - tc[:,1]
    ch = tr.chain(U)
    print(part, 'crack min/med/max', np.round(np.percentile(tc[:,1],[0,50,100]),3), '2K-err rms', np.sqrt(np.mean(c2k**2)).round(4),
          'corr(crack,defects)', np.corrcoef(tc[:,1], ch['defects'])[0,1].round(3))
