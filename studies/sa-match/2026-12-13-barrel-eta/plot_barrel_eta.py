"""Plot for barrel_eta.py and stub_k.py outputs (usage: plot_barrel_eta.py <outdir>).
Left: SingleMuPt10 GMT barrel stubs near a truth muon, stub slope k against sinh(eta truth). Theta stubs (etaQuality 3)
and stubs without theta (etaQuality 0). Lines: k = sinh(eta), the 16-bit wrap k = sinh(eta) -+ 2, the limits k = +-1.
Right: barrel SA eta against truth eta, PX association (nearest barrel SA in phi within 0.05 at MB1, no eta bound),
all five samples; the 31 of sa-match v5 plot 3 circled. Lines: SA eta = truth eta +-0.5 and +-1.0, and |eta| = 0.906,
the largest |eta| KMTF can give (KMTFCore.cc:1249-1252, kSlope 16 bit).
"""
import sys, os, csv, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

D = sys.argv[1]
COL = {'SingleMuPt10': '#257de0', 'SingleMuPt100': '#f47230', 'ZMM': '#00b894', 'TTbar': '#008a17', 'BsToMuMu': '#6a4ce2'}
MRK = {'SingleMuPt10': 'o', 'SingleMuPt100': 's', 'ZMM': '^', 'TTbar': 'D', 'BsToMuMu': 'v'}
st = list(csv.DictReader(open(os.path.join(D, 'stub_k_singlemupt10.csv'))))
sa = list(csv.DictReader(open(os.path.join(D, 'barrel_sa_pw.csv'))))

fig, ax = plt.subplots(1, 2, figsize=(14, 7.6))
a = ax[0]
for eq, mk, lab, c in (('3', 'o', 'theta stub (etaQuality 3)', '#257de0'), ('0', 'x', 'no theta (etaQuality 0, wheel centre)', '#888888')):
    x = [float(r['k_true']) for r in st if r['eq'] == eq]
    y = [float(r['k']) for r in st if r['eq'] == eq]
    a.scatter(x, y, s=14, marker=mk, color=c, label=f'{lab}, N {len(x)}', alpha=0.7)
xx = np.linspace(-1.7, 1.7, 200)
a.plot(xx, xx, color='k', lw=1, label='k = sinh(eta truth)')
for s in (1, -1):
    m = s * xx >= 1
    a.plot(xx[m], xx[m] - 2 * s, color='k', lw=1, ls='--', label='16-bit wrap, k = sinh(eta) - 2 sign' if s == 1 else None)
a.axhline(1, color='#cc0000', lw=0.8, ls=':'); a.axhline(-1, color='#cc0000', lw=0.8, ls=':', label='k = +-1 (ap_int<16> limit)')
a.set_xlim(-1.7, 1.7); a.set_ylim(-1.15, 1.15)
a.set_xlabel('sinh(eta truth at vertex)  (truth slope z/r)')
a.set_ylabel('GMT barrel stub slope k  (offline_eta2)')
a.set_title('SingleMuPt10, 500 ev, GMT barrel stubs bx 0 within 0.1 in phi of a truth muon', fontsize=9)
a.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.11), ncol=2)

a = ax[1]
for n in COL:
    x = [float(r['tp_eta']) for r in sa if r['sample'] == n]
    y = [float(r['sa_eta']) for r in sa if r['sample'] == n]
    a.scatter(x, y, s=14, marker=MRK[n], color=COL[n], label=f'{n}, N {len(x)}', alpha=0.75)
x31 = [float(r['tp_eta']) for r in sa if r['in31'] == '1']
y31 = [float(r['sa_eta']) for r in sa if r['in31'] == '1']
a.scatter(x31, y31, s=80, facecolors='none', edgecolors='k', lw=1, label=f'the 31 (0.5 <= |deta| < 1.0, v5 plot 3)')
e = np.linspace(-1.2, 1.2, 10)
a.plot(e, e, color='k', lw=0.8)
for w, ls in ((0.5, '--'), (1.0, ':')):
    a.plot(e, e + w, color='k', lw=0.8, ls=ls, label=f'SA eta = truth eta +-{w}')
    a.plot(e, e - w, color='k', lw=0.8, ls=ls)
for s in (1, -1):
    a.axhline(s * 0.9058, color='#cc0000', lw=0.8, ls='-.', label='|eta| = 0.906, KMTF maximum' if s == 1 else None)
a.set_xlim(-1.15, 1.15); a.set_ylim(-1.0, 1.0)
a.set_xlabel('truth eta (vertex)'); a.set_ylabel('barrel (KMTF) SA eta')
nflip = sum(1 for r in sa if 0.9 <= abs(float(r['tp_eta'])) < 1.1 and float(r['sa_eta']) * float(r['tp_eta']) < 0)
nall = sum(1 for r in sa if 0.9 <= abs(float(r['tp_eta'])) < 1.1)
a.set_title(f'barrel SA, phi-only association (no eta bound), prompt truth pT > 2 GeV, 5 samples\n'
            f'truth |eta| 0.9-1.1: SA eta of opposite sign {nflip}/{nall}', fontsize=9)
a.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.11), ncol=2)
fig.suptitle('CMSSW_20_1_0_pre5, PU200, D128. Theta-stub slope k wraps at |k| = 1 (|eta| about 0.85) and KMTF eta follows k. Not independently checked.', fontsize=10)
fig.tight_layout()
for ext in ('png', 'pdf'):
    fig.savefig(os.path.join(D, f'barrel_eta_wrap.{ext}'), dpi=110)
print('ok')
