"""At which step does our standalone lose a true muon. NOT CHECKED. Steps are followed on the muon's own segments (link io_seg_tp), in the order of the build, the first one that stops all its pairs is named.
0 no own segment, 1 own segments in one station, 2 two stations or more, no table for any pair (cell empty or pair type ME3-ME4), 3 windows, 4 chi2 >= 10,
5 a pair passes, the candidate has pT < 3 GeV, 6 the candidate is above 3 GeV but off by dR > 0.2, 7 found.
For 5 and 6: 'own pair right' = the best pair made only of the muon's own segments has pT > 3 and dR < 0.2, so other segments in the candidate spoil it."""
from lib import *
NAMES = ['no own segment', 'one station', 'no table', 'windows', 'chi2', 'pT under 3', 'direction', 'found']


def steps(C):
    M = C['mu']; key = M[:, 17]; x = own(C); n = len(M); found = nearest(mu(C), x, x[:, 3] > 3)[1] < CONE
    S = C['seg']; s = (S[:, 6] == 1) & (S[:, 9] >= 0); o = np.argsort(key); pos = lambda k: o[np.clip(np.searchsorted(key[o], k), 0, n - 1)]
    si = np.where(s)[0]; mi = pos(S[si, 9]); h = key[mi] == S[si, 9]; si, mi = si[h], mi[h]; sid = np.where(S[si, 1] == 4, 5, S[si, 1]).astype(int); nst = np.bincount(np.unique(mi * 9 + sid) // 9, minlength=n)
    P = C['pair']; pm = pos(P[:, 0]); h = key[pm] == P[:, 0]; P, pm = P[h], pm[h]; tab = (P[:, 6] == 1) & (P[:, 7] == 1); win = tab & (P[:, 14:20] <= 1).all(1); good = win & (P[:, 10] < 10)
    has = lambda c: np.bincount(pm[c], minlength=n) > 0
    cs = C['cs_all'].astype(int); so = np.full(len(S), -1); so[cs[:, 1]] = cs[:, 0]; cand = np.full(n, -1); best = np.full(n, -1)
    g = np.where(good)[0]; g = g[np.argsort(-P[g, 9])]; best[pm[g]] = g; b = best >= 0; cand[b] = so[P[best[b], 1].astype(int)]; assert (cand[b] >= 0).all()
    cp = np.where(b, x[cand, 3], np.nan); cd = np.where(b, np.hypot(x[cand, 1] - M[:, 2], wrap(x[cand, 2] - M[:, 3])), np.nan)
    op = np.where(b, 1 / np.abs(P[best, 8]), np.nan); od = np.where(b, np.hypot(P[best, 11] - M[:, 2], wrap(P[best, 12] - M[:, 3])), np.nan)
    st = np.select([found, nst == 0, nst == 1, ~has(tab), ~has(win), ~has(good), ~(cp > 3)], [7, 0, 1, 2, 3, 4, 5], 6)
    # nearest to passing pair of a muon lost by the windows: number of failed variables and the worst one
    f = np.where(tab & ~win)[0]; nf = (P[f, 14:20] > 1).sum(1); wv = P[f, 14:20].argmax(1); wr = P[f, 14:20].max(1); oo = np.argsort(-wr); worst = np.full(n, -1); wratio = np.full(n, np.nan); worst[pm[f[oo]]] = wv[oo]; wratio[pm[f[oo]]] = wr[oo]
    c2 = np.full(n, np.nan); f = np.where(win)[0]; f = f[np.argsort(-P[f, 10])]; c2[pm[f]] = P[f, 10]
    return dict(step=st, nst=nst, candpt=cp, canddr=cd, ownpt=op, owndr=od, worst=worst, wratio=wratio, chi2=c2, found=found, ownok=(op > 3) & (od < CONE))


if __name__ == '__main__':
    for s in ('BsToMuMu', 'ZMM'):
        C = load(s); R = steps(C); M = C['mu']; r = reg(M[:, 2]); p = pbin(M[:, 1]); rows = []
        for g in range(3):
            for b in list(range(4)) + [-1]:
                h = (r == g) & ((p == b) | (b < 0)); rows.append([s, RG[g], PN[b] if b >= 0 else 'all', int(h.sum())] + [int((h & (R['step'] == k)).sum()) for k in range(8)])
        rows.append([s, 'all', 'all', len(M)] + [int((R['step'] == k).sum()) for k in range(8)]); write('steps_' + s, ['sample', 'region', 'pt', 'muons'] + NAMES, rows)
        l = R['step'] == 3; print('windows, worst variable (ba, bb, dphi, deta, ta, tb)', np.bincount(R['worst'][l], minlength=6), 'ratio quantiles', np.nanpercentile(R['wratio'][l], [10, 50, 90]).round(2) if l.any() else '')
        for k in (5, 6): print(NAMES[k], int((R['step'] == k).sum()), 'own pair right', int(((R['step'] == k) & R['ownok']).sum())); 
        l = R['step'] == 5; print('pT under 3: own-pair pT / true', np.nanpercentile(R['ownpt'][l] / M[l, 1], [10, 50, 90]).round(2) if l.any() else '', 'candidate pT', np.nanpercentile(R['candpt'][l], [10, 50, 90]).round(2) if l.any() else '', 'of these dR < 0.2:', int((l & (R['canddr'] < .2)).sum()))
