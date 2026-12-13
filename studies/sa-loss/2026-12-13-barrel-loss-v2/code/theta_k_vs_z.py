# barrel-loss-v2: is the DT theta TP slope k consistent with its position z (k ~ z/R for a muon from the origin)?
# Input: clamp-test released_dtk.csv (stored HLT dtTriggerPhase2PrimitivePairDigis of 500 SingleMuPt10 PU200 events, all pairs).
# Units as in L1TPhase2GMTBarrelStubProcessor.cc:147-148: zPhys = z*1500/2^16 cm, kPhys = k*2/2^16. R = station radius (same file, line 122).
# Every pair with a real theta digi (th_quality >= 0) is used, muon or not (PU200: mostly the gun muons, not checked one by one).
import sys, pandas as pd, numpy as np
d = pd.read_csv(sys.argv[1]); d = d[d.th_quality >= 0].copy()
R = {1: 445., 2: 526., 3: 635., 4: 730.}
d['zr'] = d.th_z * 1500 / 65536 / d.stNum.map(R); d['kp'] = d.th_k * 2 / 65536
d['bad'] = (d.kp - d.zr).abs() > 0.2
d['flip'] = (np.sign(d.kp) != np.sign(d.zr)) & (d.zr.abs() > 0.1)
print('pairs with theta', len(d))
print(d.groupby(['stNum', 'th_quality']).agg(n=('bad', 'size'), k_off_by_more_than_0p2=('bad', 'sum'), sign_flipped_with_absZoverR_gt_0p1=('flip', 'sum')).to_string())
print(d.groupby(['stNum', 'whNum']).agg(n=('bad', 'size'), k_off=('bad', 'sum'), flipped=('flip', 'sum'), median_k_minus_zr=('kp', lambda x: float(np.median(x - d.loc[x.index, 'zr'])))).to_string())
# wheels -1, 0, +1 only (all stations), by theta quality, and the |zr| range of wheel +-2 MB1 pairs
c = d[d.whNum.abs() <= 1]
print('wheels -1,0,1:'); print(c.groupby(['stNum', 'th_quality']).agg(n=('bad', 'size'), k_off=('bad', 'sum'), flipped=('flip', 'sum')).to_string())
w2 = d[(d.whNum.abs() == 2) & (d.stNum == 1)]
print('MB1 wheel +-2: |z/R| quantiles', np.quantile(w2.zr.abs(), [0.1, 0.5, 0.9]).round(3), ' |kPhys| quantiles', np.quantile(w2.kp.abs(), [0.1, 0.5, 0.9]).round(3))
