"""Options for the fix of the MinBias displaced hot spots. A. Yagil 19 Dec (message read 13:47 PT), "2. y", to the proposal
"add a check that the standalone pT agrees with the tracker track in the displaced path".
Inputs (check-final-2026-12-17, columns lumi evt eta phi kpt ok tpt nhit chi2ndof; kpt = Kalman pT of our displaced muon,
tpt = pT of the tracker track found by the inward search, 0 if none):
  gun.npz 'displaced' (displaced gun, no pileup, odd events), displaced_MinBias.npz 'cand_both_halves' (5500 events, PU200).
Counts muons with ok == 1 and kpt > 10 (the sample of the hot spots), kept by each option. usage: ptagree.py > ../out/ptagree.log"""
import numpy as np
D = '/ceph/users/yagil/muhlt/check-final-2026-12-17/'
S = {'gun': np.load(D + 'gun.npz')['displaced'], 'MinBias': np.load(D + 'displaced_MinBias.npz')['cand_both_halves']}
for nm, d in S.items():
    base = (d[:, 5] == 1) & (d[:, 4] > 10)
    trk = d[:, 6] > 0
    ec = np.abs(d[:, 2]) >= 1.5
    r = np.where(trk, d[:, 4] / np.maximum(d[:, 6], 1e-3), 0.)
    print('\n%s: ok and Kalman pT > 10, N = %d, with a track %d, without %d, at |eta| >= 1.5 %d (without a track %d)' % (
        nm, base.sum(), (base & trk).sum(), (base & ~trk).sum(), (base & ec).sum(), (base & ec & ~trk).sum()))
    if nm == 'gun':
        print('  Kalman over track pT, with a track, quantiles 5 16 50 84 95%:', np.round(np.quantile(r[base & trk], [.05, .16, .5, .84, .95]), 2))
    else:
        print('  Kalman over track pT, all with a track:', np.round(np.sort(r[base & trk]), 2))
    for c in (2, 3, 4, 5):
        keep = base & (~trk | ((r < c) & (r > 1. / c)))
        print('  A, agreement within a factor %d when a track is found: kept %d' % (c, keep.sum()))
    keepB = base & (~trk | (d[:, 6] > 10))
    print('  B, track pT used when a track is found, still above 10: kept %d' % keepB.sum())
    keepC = keepB & ~(ec & ~trk)
    print('  C, B and a track required at |eta| >= 1.5: kept %d' % keepC.sum())
    keepAC = base & ~(ec & ~trk) & (~trk | ((r < 3) & (r > 1. / 3)))
    print('  A3 and a track required at |eta| >= 1.5: kept %d' % keepAC.sum())
print('END ok')
