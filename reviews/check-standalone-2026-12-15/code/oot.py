"""MinBias odd events: candidates pT>3 (all segments) against true muons pT>2, by crossing of the nearest muon within 0.2. pT agreement. gain of the union by track status."""
import numpy as np
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
S = np.load('/ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz'); C = S['cand']; T = np.load('/ceph/users/yagil/muhlt/check-standalone/truth.npz'); M = T['mu']; EV = T['ev']
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi; par = EV[:, 1]; lab = EV[:, 2]
c = C[(C[:, 12] == 0) & (C[:, 11] == 7) & (C[:, 10] == 1) & (np.abs(C[:, 1]) < 1 / 3)]; m = M[(M[:, 1] > 2) & (lab[M[:, 0].astype(int)] == 7) & (par[M[:, 0].astype(int)] == 1)]
nev = ((lab == 7) & (par == 1)).sum(); o = np.argsort(m[:, 0], kind='stable'); m = m[o]
for rot in (0, np.pi / 2):
    bx = np.full(len(c), 99); ratio = np.full(len(c), np.nan); qok = np.zeros(len(c), bool)
    for n in range(len(c)):
        a, b = np.searchsorted(m[:, 0], c[n, 0], 'left'), np.searchsorted(m[:, 0], c[n, 0], 'right')
        if b > a:
            d = np.hypot(m[a:b, 2] - c[n, 4], wrap(m[a:b, 3] + rot - c[n, 5])); intime = (m[a:b, 7] == 0) & (d < .2)
            j = np.argmin(np.where(intime, d, 9)) if intime.any() else np.argmin(d)       # in-time first, as in the count
            if d[j] < .2: bx[n] = m[a + j, 7]; ratio[n] = 1 / abs(c[n, 1]) / m[a + j, 1]; qok[n] = np.sign(c[n, 1]) == m[a + j, 4]
    print('truth phi rotated by %.2f. candidates pT>3: %d in %d events' % (rot, len(c), nev))
    print('bx of matched muon | true muons pT>2 |eta|<2.4 per event | candidates per event | candidates per true muon | median pTcand/pTtrue (16%,84%) | same charge')
    for x in (-3, -2, -1, 0, 1, 2, 3):
        h = bx == x; nt = ((m[:, 7] == x) & (np.abs(m[:, 2]) < 2.4)).sum()
        print(x, '| %.3f | %.4f +- %.4f | %.3f | %.2f (%.2f, %.2f) | %.3f' % (nt / nev, h.sum() / nev, np.sqrt(h.sum()) / nev, h.sum() / nt, *(np.percentile(ratio[h], [50, 16, 84]) if h.sum() > 3 else [np.nan] * 3), qok[h].mean() if h.any() else np.nan))
    print('no muon pT>2 within 0.2: %.4f per event' % ((bx == 99).sum() / nev))
# gain of the union in BsToMuMu odd: which muons are added by the leftover candidates
SM = S['mu']; t = SM[(SM[:, 10] == 1) & (SM[:, 9] == 0) & (SM[:, 8] == 1) & (SM[:, 1] > 3) & (np.abs(SM[:, 2]) < 2.4) & (SM[:, 5] < 1)]
l = C[(C[:, 12] == 1) & (np.abs(C[:, 1]) < 1 / 3)]; f = np.zeros(len(t), bool)
for n in range(len(t)):
    h = l[:, 0] == t[n, 0]; f[n] = h.any() and (np.hypot(l[h, 4] - t[n, 2], wrap(l[h, 5] - t[n, 3])) < .2).any()
g = f & (t[:, 7] != 1); print('BsToMuMu odd: muons added by leftover candidates %d. of these: no global track %d, global track with pT<3 %d, global track pT>3 that failed the segment match %d' % (g.sum(), (g & (t[:, 6] < 0)).sum(), (g & (t[:, 6] >= 0) & (t[:, 6] < 3)).sum(), (g & (t[:, 6] >= 3)).sum()))
for lo, hi in ((3, 4), (4, 5), (5, 7), (7, 10), (10, 1e9)): h = (t[:, 1] >= lo) & (t[:, 1] < hi); print('  true pT %g-%g: muons %d, track %d, added %d' % (lo, hi, h.sum(), (h & (t[:, 7] == 1)).sum(), (g & h).sum()))
