"""Turn-on figures, one per path (27 Dec 2026). usage: turnon.py outdir sample=rel.pkl,ours.pkl ...
Rows L1 and HLT given L1, one column per sample. x = pT of one generator leg, the others already above their thresholds, nothing asked of the x leg.
One-leg paths: per generator muon. Two and three legs: per event, x = the softest leg. Bars 68 % Clopper-Pearson. Bins under 5 are drawn open."""
import sys, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sigeff import P, load, gens, near, cp, l1sets, hltsets, R_L1, SEED
plt.rcParams.update({'font.size': 24, 'axes.linewidth': 1.5}); O = sys.argv[1]; os.makedirs(O, exist_ok=True); D = load(sys.argv[2:])
BIN = {'IsoMu24': [15, 20, 22, 24, 26, 28, 32, 40, 50, 70, 100, 7000], 'Mu50': [35, 45, 48, 50, 52, 55, 60, 80, 120, 500, 7000], 'Mu37_Mu27': [15, 20, 24, 27, 30, 35, 40, 50, 80, 7000],
       'Mu17_Mu8_TrkIso_DZ': [2, 5, 7, 8, 9, 11, 15, 20, 30, 50, 7000], 'TriMu_10_5_5_DZ': [2, 3, 4, 5, 6, 8, 12, 20]}
txt = open(O + '/turnon.txt', 'w'); NAME = {'ZMM': 'Z to mumu', 'W': 'W to mu nu', 'Zp': "Z' 6 TeV to mumu", 'EtaB': 'EtaB to J/psi J/psi'}
for ip, p in enumerate(P):
    n, seed, thr = p[:3]; use = []
    for s, r, o in D:
        pts = [[], []]
        for m, x in enumerate((r, o)):
            for e in x.values():
                G = sorted(gens(e, s), reverse=True)
                if len(thr) == 1: T = [(g,) for g in G]
                else: T = [tuple(G[:len(thr)])] if len(G) >= len(thr) and all(g[0] > c for g, c in zip(G, thr[:-1])) else []
                for t in T:
                    l = e['seed'][seed][0] and all(l1sets(e, seed, t)); h = e['acc'][ip] and all(hltsets(e, p[3 + m], t)); pts[m].append((t[-1][0], bool(l), bool(l and h)))
        if sum(a[0] > thr[-1] for a in pts[0]) >= 5: use.append((s, pts))
    if not use: continue
    B = BIN[n]; f, A = plt.subplots(2, len(use), figsize=(11 * len(use) + 1, 15), squeeze=False, sharey=True)
    for c, (s, pts) in enumerate(use):
        for row, lab in enumerate(('L1', 'HLT given L1')):
            a = A[row][c]
            for m, (col, mk, nm) in enumerate((('#555555', 's', 'release'), ('#d62728', 'o', 'ours'))):
                X = []; 
                for i in range(len(B) - 1):
                    q = [y for y in pts[m] if B[i] <= y[0] < B[i + 1]]; d = len(q) if row == 0 else sum(y[1] for y in q); k = sum(y[1 + row] for y in q)
                    print(n, s, lab, nm, B[i], B[i + 1], k, d, file=txt)
                    if d:
                        lo, hi = cp(k, d); a.errorbar(i + .5 + (.12 if m else -.12), 100. * k / d, yerr=[[100. * (k / d - lo)], [100. * (hi - k / d)]], color=col, marker=mk, ms=13, lw=3, mfc=col if d >= 5 else 'white')
                und = sum(y[0] < B[0] for y in pts[m]); a.errorbar([], [], color=col, marker=mk, ms=13, lw=3, label=nm)
                print(n, s, lab, nm, 'below', B[0], und, 'above', B[-1], sum(y[0] >= B[-1] for y in pts[m]), file=txt)
            a.set_xticks(range(len(B))); a.set_xticklabels(['%g' % b for b in B], rotation=45); a.set_xlim(0, len(B) - 1); a.set_ylim(0, 106); a.grid(alpha=.4)
            a.axvline(B.index(thr[-1]), color='k', ls='--', lw=2); a.set_ylabel(lab + ' efficiency (%)'); a.set_title('%s, %s' % (n, NAME[s]), fontsize=26)
            a.set_xlabel('generator muon pT (GeV)' if len(thr) == 1 else 'pT of the softest generator leg (GeV)'); a.legend(loc='lower right')
            if row == 0: a.text(.02, .04, 'pre5, PU200, |eta| < 2.4\n%d below %g GeV not shown' % (sum(y[0] < B[0] for y in pts[0]), B[0]), transform=a.transAxes, fontsize=24, bbox=dict(fc='white', ec='none', alpha=.8))
    f.tight_layout(); f.savefig('%s/turnon_%s.png' % (O, n), dpi=60); plt.close(f)
