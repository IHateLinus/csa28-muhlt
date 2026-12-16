"""Counts and plot for the light standalone muon (15 Dec 2026). NOT CHECKED. usage: count.py <cands.npz> <outdir> <parity: 1 = odd (test), 0 = even>
found: a true muon has a candidate within dR < 0.2 (candidate eta and phi at the beam line against true eta and phi).
real: a candidate has a true muon of the same crossing (signal or in-time pileup) with pT > 2 GeV within dR < 0.2. fake: all others.
fake, other crossing: a fake with a true muon pT > 2 GeV of crossings -3..-1, 1..3 within the cone. fake, no muon: the rest."""
import sys, csv, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
inp, out, par = sys.argv[1], sys.argv[2], int(sys.argv[3]); f = np.load(inp); C, M, F = f['cand'], f['mu'], f['files']
C = C[C[:, 10] == par]; M = M[M[:, 8] == par]; CONE = .2; RG = ['barrel', 'overlap', 'endcap']; FORM = ['all', 'leftover']
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
reg = lambda e: np.select([np.abs(e) < .83, np.abs(e) < 1.24], [0, 1], 2); wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
PT = [3, 4, 5, 7, 10, 15, 20, 30, 50, 100, 1e9]


def join(ea, eb):
    o = np.argsort(eb, kind='stable'); s = eb[o]; a = np.searchsorted(s, ea, 'left'); n = np.searchsorted(s, ea, 'right') - a
    return np.repeat(np.arange(len(ea)), n), o[np.repeat(a, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)]


def nearest(c, t, rot=0.):
    """for each row of t the row of the nearest candidate and dR, and for each candidate the dR of its nearest true muon"""
    i, j = join(t[:, 0], c[:, 0]); d = np.hypot(c[j, 4] - t[i, 2], wrap(c[j, 5] - t[i, 3] - rot)); o = np.argsort(-d); b = np.full(len(t), -1); bd = np.full(len(t), 9.); cd = np.full(len(c), 9.)
    b[i[o]] = j[o]; bd[i[o]] = d[o]; np.minimum.at(cd, j, d); return b, bd, cd


def write(name, head, rows):
    w = csv.writer(open(f'{out}/{name}.csv', 'w')); w.writerow(head); w.writerows(rows); print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]


# a, b, e: true muons
sig = M[(M[:, 10] == 1) & (np.abs(M[:, 2]) < 2.4) & (M[:, 5] < 1)]; res = {}
for fo in (0, 1):
    c = C[C[:, 12] == fo]; b, d, _ = nearest(c, sig); h = d < CONE; pt3 = np.zeros(len(sig), bool)
    i, j = join(sig[:, 0], c[:, 0]); k = (np.hypot(c[j, 4] - sig[i, 2], wrap(c[j, 5] - sig[i, 3])) < CONE) & (np.abs(c[j, 1]) < 1 / 3); pt3[i[k]] = True
    res[fo] = dict(found=h, pt3=pt3, k=np.where(h, c[b, 1], np.nan), rot=nearest(c, sig, np.pi / 2)[1] < CONE, ncand=np.bincount(i[np.hypot(c[j, 4] - sig[i, 2], wrap(c[j, 5] - sig[i, 3])) < CONE], minlength=len(sig)))
pt = sig[:, 1]; R = reg(sig[:, 2]); trk = sig[:, 7] == 1; notrk = sig[:, 6] < 0; lowtrk = sig[:, 6] < 3; A, B = res[0], res[1]
cols = lambda s: [int(s.sum()), int((A['found'] & s).sum()), '%.3f' % (A['found'][s].mean() if s.any() else np.nan), int((A['pt3'] & s).sum()), int((trk & s).sum()), int((B['found'] & s).sum()), int((B['pt3'] & s).sum()), int((B['pt3'] & ~trk & s).sum()), int(((trk | B['pt3']) & s).sum())]
H = ['muons', 'all: found', 'fraction', 'all: found pT>3', 'matched track', 'leftover: found', 'leftover: found pT>3', 'of these without matched track', 'matched track or leftover pT>3']
rows = []
for L in (0, 3):
    for r in range(3):
        for lo, hi in zip(PT[:-1], PT[1:]):
            s = (sig[:, 9] == L) & (R == r) & (pt >= lo) & (pt < hi)
            if s.sum(): rows.append([LAB[L], RG[r], f'{lo}-{hi}' if hi < 1e9 else f'>{lo}'] + cols(s))
        rows.append([LAB[L], RG[r], '>3'] + cols((sig[:, 9] == L) & (R == r) & (pt > 3)))
    rows.append([LAB[L], 'all', '>3'] + cols((sig[:, 9] == L) & (pt > 3)))
write('a_found', ['sample', 'region', 'pT'] + H, rows)
rows = []
for nm, sel in (('no global track', notrk), ('no global track above 3 GeV', lowtrk)):
    for s_, ls in (('BsToMuMu', [0]), ('ZMM', [3]), ('BsToMuMu+ZMM+Upsilon+EtaB+W', [0, 1, 2, 3, 4])):
        for r in range(3): rows.append([nm, s_, RG[r]] + cols(sel & np.isin(sig[:, 9], ls) & (R == r) & (pt > 3)))
write('b_no_track', ['muons with', 'sample', 'region'] + H, rows)
rows = []
for r in range(3):
    for lo, hi in ((3, 4), (4, 5), (5, 10), (10, 30), (30, 60)):
        for fo in (0,):
            s = np.isin(sig[:, 9], [0, 1, 2, 3, 4]) & (R == r) & (pt >= lo) & (pt < hi) & res[fo]['found']; x = np.abs(res[fo]['k'][s]) * pt[s]; q = np.percentile(x, [16, 50, 84]) if s.sum() > 20 else [np.nan] * 3
            rows.append([RG[r], f'{lo}-{hi}', int(s.sum()), '%.3f' % (q[1] - 1), '%.3f' % ((q[2] - q[0]) / 2), '%.3f' % (x < .5).mean(), '%.3f' % (np.sign(res[fo]['k'][s]) == sig[s, 4]).mean()])
write('e_resolution', ['region', 'pT', 'found muons (five signal samples)', 'bias of 1/pT', 'spread of 1/pT (half 16-84%)', 'fraction with pT over 2 x true', 'right charge'], rows)
s = np.isin(sig[:, 9], [0, 3]) & (pt > 3); print('\nchance level, true phi turned by 90 degrees: all %d, leftover %d of %d muons' % ((A['rot'] & s).sum(), (B['rot'] & s).sum(), s.sum())); print('found muons with more than one candidate in the cone (all segments): %d of %d' % ((A['ncand'][s] > 1).sum(), A['found'][s].sum()))

# c: candidates in MinBias
nev = F[F[:, 0] == 7][:, 1 + par].sum(); mb = C[C[:, 11] == 7]; T = M[(M[:, 9] == 7) & (M[:, 1] > 2)]; rows = []
for fo in (0, 1):
    c = mb[mb[:, 12] == fo]; real = nearest(c, T[T[:, 11] == 0])[2] < CONE; oot = ~real & (nearest(c, T[T[:, 11] != 0])[2] < CONE); crot = nearest(c, T[T[:, 11] == 0], np.pi / 2)[2] < CONE; orot = nearest(c, T[T[:, 11] != 0], np.pi / 2)[2] < CONE
    for th in (3, 5, 10):
        for r in (0, 1, 2, -1):
            h = (np.abs(c[:, 1]) < 1 / th) & ((reg(c[:, 4]) == r) | (r < 0)); e = lambda z: '%.4f +- %.4f' % (z.sum() / nev, np.sqrt(z.sum()) / nev)
            rows.append([FORM[fo], th, RG[r] if r >= 0 else 'all', int(h.sum()), e(h), e(h & real), e(h & ~real), e(h & oot), e(h & ~real & ~oot), int((h & crot).sum()), int((h & orot).sum())])
write('c_minbias', ['segments', 'pT above', 'region', 'candidates', 'per event', 'real (in time)', 'fake', 'fake: muon of another crossing', 'fake: no muon', 'chance in time (count)', 'chance other crossing (count)'], rows); print('MinBias events', nev)
t = T[(T[:, 11] == 0) & (T[:, 1] > 3) & (np.abs(T[:, 2]) < 2.4)]; print('true in-time muons pT>3, |eta|<2.4 in MinBias: %.3f per event, %d of %d made within 1 cm' % (len(t) / nev, (t[:, 5] < 1).sum(), len(t)))
# f: cost, both halves
rows = []
for L in (0, 3, 7):
    z = F[F[:, 0] == L]; n = z[:, 1:3].sum(); rows.append([LAB[L], int(n)] + ['%.1f' % x for x in z[:, 3:14].sum(0) / n])
write('f_cost', ['sample', 'events (even and odd)', 'segments', 'with phi', 'used by matched tracks', 'all: pairs tried', 'in windows', 'chi2<10', 'candidates (any pT)', 'leftover: pairs tried', 'in windows', 'chi2<10', 'candidates (any pT)'], rows)

# plot: found against pT. first bin = muons below 3 GeV (underflow), last = above 100 GeV (overflow)
def wilson(k, n, z=1.):
    p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); w = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n); return p, np.maximum(p - (c - w), 0), np.maximum((c + w) - p, 0)
E_ = [0] + PT; NM = ['<3'] + [f'{a}-{b}' for a, b in zip(PT[:-2], PT[1:-1])] + ['>100']; fig, ax = plt.subplots(2, 3, figsize=(15, 8.6), sharey=True)
for fo in (0, 1):
    for r in range(3):
        a = ax[fo, r]
        for L, col, mk, dx, yt in ((0, '#2a78d6', 'o', -.13, -.10), (3, '#eb6834', 's', .13, -.17)):
            n = np.array([((sig[:, 9] == L) & (R == r) & (pt >= lo) & (pt < hi)).sum() for lo, hi in zip(E_[:-1], E_[1:])]); g = res[fo]['pt3']; k = np.array([((sig[:, 9] == L) & (R == r) & (pt >= lo) & (pt < hi) & g).sum() for lo, hi in zip(E_[:-1], E_[1:])])
            z = n > 0; p, l, u = wilson(k[z], n[z]); x = np.arange(len(n))[z] + dx; few = n[z] < 10; a.errorbar(x, p, [l, u], fmt='none', color=col, lw=1.5)
            a.plot(x[~few], p[~few], mk, color=col, ms=7, label=LAB[L]); a.plot(x[few], p[few], mk, color=col, mfc='white', ms=7)
            for xx, kk, nn in zip(np.arange(len(n)), k, n): a.text(xx, yt, f'{kk}/{nn}', ha='center', fontsize=6.3, color='#52514e')
            a.text(-.55, yt, ['Bs', 'Z'][L == 3], ha='right', fontsize=8, color='#52514e')
        a.axvspan(-.5, .5, color='#eeeeec', zorder=0); a.axvspan(len(NM) - 1.5, len(NM) - .5, color='#eeeeec', zorder=0); a.set_xticks(range(len(NM))); a.set_xticklabels(NM, fontsize=8); a.set_xlim(-.5, len(NM) - .5); a.set_ylim(-.22, 1.04); a.set_yticks(np.arange(0, 1.01, .2)); a.grid(axis='y', color='#e4e3df', lw=.8); a.set_axisbelow(True)
        a.set_title(['|eta| < 0.83', '0.83 < |eta| < 1.24', '1.24 < |eta| < 2.4'][r] + [', all segments', ', only segments no matched track has used'][fo], fontsize=10); a.set_xlabel('true muon pT [GeV]. Grey = underflow and overflow')
        if r == 0: a.set_ylabel('fraction found, candidate pT > 3 GeV')
ax[0, 0].legend(loc='lower right', frameon=False, bbox_to_anchor=(1, .17))
fig.suptitle('NOT CHECKED. Light standalone muon from DT and CSC segments alone. %s events, 200 pileup. Prompt true muons, |eta| < 2.4, made within 1 cm of the beam line.\nFound = a candidate with pT > 3 GeV within dR < 0.2. Numbers = found / muons, upper row Bs (BsToMuMu), lower row Z (ZMM). Bars 68%%. Open marker = fewer than 10 muons.' % ['Even', 'Odd'][par], fontsize=10)
fig.tight_layout(); fig.savefig(out + '/found_vs_pt.png', dpi=130); fig.savefig(out + '/found_vs_pt.pdf')
