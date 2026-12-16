"""Candidates of the standalone muons per MinBias event, odd events, 55 files. NOT CHECKED.
real: a true muon of crossing 0 above 2 GeV within dR < 0.2. fake: all others. other: a fake with a muon of another crossing above 2 GeV within 0.2. Errors sqrt(N), too small by about 1.2 (repeated pileup).
The release L2 with the FIXED L1 does not exist for MinBias (needs the full rerun). The line with the RELEASED L1 is the stored l2_*, for the record only."""
from lib import *
C = load('MinBias'); n = C['n']; t0 = C['tin0']; pu = C['pu']; fx = C['fix'][:, [0, 2, 3, 1]]; T = np.r_[t0[t0[:, 1] > 2][:, [0, 2, 3]], pu[(pu[:, 1] > 2) & (pu[:, 4] == 0)][:, [0, 2, 3]]]; X = pu[(pu[:, 1] > 2) & (pu[:, 4] != 0)][:, [0, 2, 3]]
x, y = own(C), own(C, 'free'); s = C['l2s']; s = np.c_[s[:, [0, 2, 3, 1, 4]]]; near = nearest(x[:, :3], fx, fx[:, 3] > 2)[1] < .2; rows = []
for nm, o in (('ours, all segments, no time cut', x), ('ours, all segments, time cut', x[tin(x[:, 5])]), ('ours, all segments, time cut, fixed L1 above 2 GeV within 0.2', x[tin(x[:, 5]) & near]), ('ours as designed, leftover segments, time cut', y[tin(y[:, 5])]), ('release L2, RELEASED L1, not the asked comparison', s)):
    for th in (3, 5, 10):
        for g in (0, 1, 2, -1):
            h = (o[:, 3] > th) & ((reg(o[:, 1]) == g) | (g < 0)); o_ = o[h]; re = nearest(o_[:, :3], T)[1] < CONE; ot = ~re & (nearest(o_[:, :3], X)[1] < CONE); e = lambda k: '%.4f+-%.4f' % (k / n, np.sqrt(k) / n); k = int((~re).sum())
            rows.append([nm, th, RG[g] if g >= 0 else 'all', len(o_), int(re.sum()), k, int(ot.sum()), e(int(re.sum())), e(k)])
write('minbias', ['what', 'pT above', 'region', 'objects', 'real', 'fake', 'of these other crossing', 'real per event', 'fake per event'], rows)
# efficiency of the time cut and of the two uses on the signal, all files
for q in ('BsToMuMu', 'ZMM'):
    C = load(q); m = mu(C); x, y = own(C), own(C, 'free'); f = lambda o, h: int((nearest(m, o, h)[1] < CONE).sum()); fx = C['fix'][:, [0, 2, 3, 1]]; l = nearest(m, fx, fx[:, 3] > 2)[1] < .025; a = nearest(m, x, x[:, 3] > 3)[1] < CONE; at = nearest(m, x, (x[:, 3] > 3) & tin(x[:, 5]))[1] < CONE
    print(q, len(m), '| all segments pT > 3', int(a.sum()), 'with time cut', int(at.sum()), '| pT > 5 and time cut', f(x, (x[:, 3] > 5) & tin(x[:, 5])), '| as designed (leftover, pT > 5, time cut)', f(y, (y[:, 3] > 5) & tin(y[:, 5])), '| linked to the fixed L1', int(l.sum()), 'of these ours', int((a & l).sum()), 'with time cut', int((at & l).sum()))
print('END ok')
