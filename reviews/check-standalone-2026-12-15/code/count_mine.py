"""independent counting. usage: count_mine.py <outdir> <cone> <phi rotation of the truth in rad> [parity=1]
candidates: stored cands-v1.npz (columns read from light_sa.py: ev,k,sk,chi2,eta,phi0,nst,nseg,s_in,s_out,parity,label,form). truth: my truth.npz.
'matched global track' flag of a true muon: column 7 of the stored mu array (their definition), rows checked against my truth."""
import numpy as np, sys, os
out, CONE, ROT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); PAR = int(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(out, exist_ok=True)
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
S = np.load(os.environ.get('CANDS', '/ceph/users/yagil/muhlt/light-standalone-build/cands-v1.npz')); C = S['cand']; SM = S['mu']
T = np.load('/ceph/users/yagil/muhlt/check-standalone/truth.npz'); M = T['mu']; EV = T['ev']
par = EV[:, 1].astype(int); lab = EV[:, 2].astype(int)
# cross-check of my truth with theirs (tp rows), to take over their matched-track flag
mt = M[M[:, 6] == 1]; st = SM[SM[:, 10] == 1]
assert len(mt) == len(st) and np.array_equal(mt[:, :6], st[:, :6]); gmatch = st[:, 7] == 1; assert np.array_equal(mt[:, 8] >= 0, st[:, 6] >= 0)
assert np.array_equal(C[:, 10], par[C[:, 0].astype(int)]) and np.array_equal(C[:, 11], lab[C[:, 0].astype(int)])
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
cev = C[:, 0].astype(int); cpt = 1 / np.maximum(np.abs(C[:, 1]), 1e-9); cform = C[:, 12].astype(int)
def wilson(k, n):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; z = 1; d = 1 + z * z / n; c = (p + z * z / 2 / n) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return p, c - h, c + h
def index(ev):  # event -> rows
    o = np.argsort(ev, kind='stable'); e = ev[o]; return o, e
def nearest(tev, teta, tphi, sel):
    """for each truth row: dR and row of the nearest candidate among sel (same event). inf if none"""
    rows = np.where(sel)[0]; o, e = index(cev[rows]); rows = rows[o]; lo = np.searchsorted(e, tev, 'left'); hi = np.searchsorted(e, tev, 'right')
    d = np.full(len(tev), np.inf); w = np.full(len(tev), -1)
    for n in range(len(tev)):
        if hi[n] > lo[n]:
            r = rows[lo[n]:hi[n]]; x = np.hypot(C[r, 4] - teta[n], wrap(C[r, 5] - tphi[n])); m = np.argmin(x); d[n] = x[m]; w[n] = r[m]
    return d, w
REG = ['barrel', 'overlap', 'endcap']; PB = [3, 4, 5, 7, 10, 1e9]; PBN = ['3-4', '4-5', '5-7', '7-10', '>10', 'all>3']
# ---- c. efficiency for prompt true muons
tev = mt[:, 0].astype(int); pt, eta, phi, rr = mt[:, 1], mt[:, 2], wrap(mt[:, 3] + ROT), mt[:, 5]; notrk = mt[:, 8] < 0
den = (pt > 3) & (np.abs(eta) < 2.4) & (rr < 1) & (par[tev] == PAR)
reg = np.select([np.abs(eta) < .83, np.abs(eta) < 1.24], [0, 1], 2)
found = {}; near = {}
for f in (0, 1):
    d, w = nearest(tev, eta, phi, (cform == f) & (cpt > 3)); found[f] = d < CONE
    d, w = nearest(tev, eta, phi, cform == f); near[f] = (d, w)
L = open(out + '/eff.csv', 'w'); L.write('sample,region,pt,n,all_k,all_eff,all_lo,all_hi,left_k,left_eff,left_lo,left_hi,track_k,track_eff,union_k,union_eff,union_lo,union_hi,notrk_n,notrk_all_k,notrk_left_k\n')
for s in ('BsToMuMu', 'ZMM'):
    for r in range(4):
        for b in range(6):
            h = den & (lab[tev] == LAB.index(s)) & ((reg == r) if r < 3 else True) & ((pt >= PB[b]) & (pt < PB[b + 1]) if b < 5 else True); n = h.sum()
            a = wilson(found[0][h].sum(), n); l = wilson(found[1][h].sum(), n); u = wilson((found[1] | gmatch)[h].sum(), n); nt = h & notrk
            L.write('%s,%s,%s,%d,%d,%.4f,%.4f,%.4f,%d,%.4f,%.4f,%.4f,%d,%.4f,%d,%.4f,%.4f,%.4f,%d,%d,%d\n' % (s, (REG + ['all'])[r], PBN[b], n, found[0][h].sum(), *a, found[1][h].sum(), *l, gmatch[h].sum(), gmatch[h].mean() if n else np.nan, (found[1] | gmatch)[h].sum(), *u, nt.sum(), found[0][nt].sum(), found[1][nt].sum()))
L.close()
# ---- e. pT bias and spread: nearest candidate of any pT (all segments) within the cone
L = open(out + '/ptres.csv', 'w'); L.write('sample,region,pt,n_matched,median_ptcand_over_pttrue_minus1,half_width_16_84,q_ratio_p16,q_ratio_p84,wrong_charge_k,wrong_charge_frac,cand_below_3_frac\n')
d, w = near[0]; ok = den & (d < CONE); kq = C[np.maximum(w, 0), 1] * mt[:, 4] * pt     # (q/pT)cand / (q/pT)true
for s in ('BsToMuMu', 'ZMM'):
    for r in range(4):
        for b in range(6):
            h = ok & (lab[tev] == LAB.index(s)) & ((reg == r) if r < 3 else True) & ((pt >= PB[b]) & (pt < PB[b + 1]) if b < 5 else True); n = h.sum()
            if n < 5: L.write('%s,%s,%s,%d,,,,,,,\n' % (s, (REG + ['all'])[r], PBN[b], n)); continue
            x = 1 / np.abs(kq[h]) - 1; q = np.percentile(x, [16, 50, 84]); qq = np.percentile(kq[h], [16, 84])
            L.write('%s,%s,%s,%d,%.3f,%.3f,%.3f,%.3f,%d,%.4f,%.4f\n' % (s, (REG + ['all'])[r], PBN[b], n, q[1], (q[2] - q[0]) / 2, qq[0], qq[1], (kq[h] < 0).sum(), (kq[h] < 0).mean(), (np.abs(C[w[h], 1]) > 1 / 3).mean()))
L.close()
# ---- d. candidates per MinBias event
mb = LAB.index('MinBias'); evs = np.where((lab == mb) & (par == PAR))[0]; nev = len(evs)
def anymatch(crow, trow):
    """for each candidate row: is there a truth row of the same event within the cone"""
    o, e = index(M[trow, 0].astype(int)); tr = trow[o]; lo = np.searchsorted(e, cev[crow], 'left'); hi = np.searchsorted(e, cev[crow], 'right'); res = np.zeros(len(crow), bool)
    for n in range(len(crow)):
        if hi[n] > lo[n]:
            t = tr[lo[n]:hi[n]]; res[n] = (np.hypot(M[t, 2] - C[crow[n], 4], wrap(M[t, 3] + ROT - C[crow[n], 5])) < CONE).any()
    return res
L = open(out + '/minbias.csv', 'w'); L.write('form,ptmin,events,cands,per_event,err,intime_mu2,err,oot_mu1,err,oot_mu2_only,err,rest,err,rest_if_oot2,err\n')
acc = np.abs(M[:, 2]) < 9
intime = np.where((M[:, 7] == 0) & (M[:, 1] > 2) & acc)[0]; oot1 = np.where((M[:, 7] != 0) & (M[:, 1] > 1))[0]; oot2 = np.where((M[:, 7] != 0) & (M[:, 1] > 2))[0]
slot = np.full(len(par), -1); slot[evs] = np.arange(nev)
for f in (0, 1):
    crow = np.where((cform == f) & (lab[cev] == mb) & (par[cev] == PAR))[0]; A = anymatch(crow, intime); B1 = anymatch(crow, oot1) & ~A; B2 = anymatch(crow, oot2) & ~A
    for pm in (3, 5, 10):
        h = cpt[crow] > pm; vals = []
        for cls in (h, h & A, h & B1, h & B2, h & ~A & ~B1, h & ~A & ~B2):
            per = np.bincount(slot[cev[crow[cls]]], minlength=nev); vals += [per.mean(), per.std(ddof=1) / np.sqrt(nev)]
        L.write('%d,%g,%d,%d,' % (f, pm, nev, h.sum()) + ','.join('%.4f' % v for v in vals) + '\n')
L.close()
# truth muon densities per MinBias event, for the chance estimate
tm = M[np.isin(M[:, 0].astype(int), evs)]
open(out + '/minbias_truth_density.txt', 'w').write('MinBias parity %d events %d. true muons per event |eta|<2.4: in time pT>2: %.3f ; out of time pT>1: %.2f ; out of time pT>2: %.3f\n' % (PAR, nev, ((tm[:, 7] == 0) & (tm[:, 1] > 2) & (np.abs(tm[:, 2]) < 2.4)).sum() / nev, ((tm[:, 7] != 0) & (tm[:, 1] > 1) & (np.abs(tm[:, 2]) < 2.4)).sum() / nev, ((tm[:, 7] != 0) & (tm[:, 1] > 2) & (np.abs(tm[:, 2]) < 2.4)).sum() / nev))
print('done', out)
