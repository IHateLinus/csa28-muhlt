#!/usr/bin/env python3
"""Tables and plots of the fake-seed study from out/per_seed.csv.gz (made by fakeseeds.py). Descriptive, no cut chosen.
usage: report.py <outdir>
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fakeseeds import cp, CONE, PTR_LO, PTR_HI

out = sys.argv[1]
D = pd.read_csv(f'{out}/per_seed.csv.gz')
EV = dict(pd.read_csv(f'{out}/events.csv').values)
SAMPLES = list(EV)
REGS = ['barrel', 'overlap', 'endcap']
PTS = ['2-5', '5-10', '10-20', '>20']
SUBS = ['real', 'muon', 'pion', 'kaon', 'proton', 'electron', 'other', 'noTP']
# plot series: real, then fake split (proton + electron + other merged in the plots only)
SER = [('real', ['real'], '#1f77b4'), ('fake muon', ['muon'], '#d62728'), ('fake pion', ['pion'], '#ff7f0e'),
       ('fake kaon', ['kaon'], '#2ca02c'), ('fake p/e/other', ['proton', 'electron', 'other'], '#9467bd'),
       ('fake no TP', ['noTP'], '#8c564b')]
COND = 'CMSSW_20_1_0_pre5, PU200, D128, probe-v11b-pilot'
rep = open(f'{out}/summary.txt', 'w')


def P(*x):
    print(*x); print(*x, file=rep)


def fr(k, n):
    lo, hi = cp(k, n)
    return f'{k}/{n} = {k/n:.3f} [{lo:.3f}, {hi:.3f}]' if n else f'0/0'


# ---------------- 1. counts
P(f'Fake L1 tracker muon seeds. {COND}. NOT CHECKED. Region and pT by the L1 seed itself.')
P('Class real = l1tk_tp is a denominator muon. fake = l1tk_tp -1. sigother = signal muon outside the denominator.')
rows = []
for s in SAMPLES:
    for reg in REGS + ['beyond', 'all']:
        for pb in ['<2'] + PTS + ['all']:
            g = D[(D['sample'] == s) & ((D.region == reg) if reg != 'all' else True) & ((D.ptbin == pb) if pb != 'all' else True)]
            r = dict(sample=s, events=EV[s], region=reg, ptbin=pb, seeds=len(g))
            for c in ['real', 'fake', 'sigother']:
                r[c] = int((g.cls == c).sum())
            for sb in SUBS[1:]:
                r['fake_' + sb] = int(((g.cls == 'fake') & (g['sub'] == sb)).sum())
            r['fake_per_event'] = r['fake'] / EV[s]
            rows.append(r)
C = pd.DataFrame(rows)
C = C[(C.seeds > 0) | ((C.region == 'all') | (C.ptbin == 'all'))]
C.to_csv(f'{out}/counts.csv', index=False, float_format='%.4g')
P('\n1. Seeds per class [M], by L1 region and L1 pT bin (counts.csv). fake_<x>: fake split by l1tk_tp_pdg.')
P(C[(C.ptbin == 'all')].to_string(index=False))
P(C[(C.region == 'all')].to_string(index=False))

# ---------------- truth check of the 'L1 track among general tracks' definition, real seeds
P(f'\nCheck of the L1-track-found definition (cone dR < {CONE}, trk pT > 2, same charge, {PTR_LO} < pT ratio < {PTR_HI}) on real seeds [M]')
rr = []
for s in SAMPLES:
    for reg in REGS + ['all']:
        g = D[(D['sample'] == s) & (D.cls == 'real') & ((D.region == reg) if reg != 'all' else True)]
        n = len(g)
        rr.append(dict(sample=s, region=reg, real=n, own_track=int((g.own_trk >= 0).sum()), own_in_cone=int((g.own_in_cone == 1).sum()),
                       found=int((g.found == 1).sum()), found_is_own=int((g.found_is_own == 1).sum()),
                       found_not_own=int(((g.found == 1) & (g.found_is_own == 0)).sum()),
                       own_in_cone_not_found=int(((g.own_in_cone == 1) & (g.found == 0)).sum())))
R = pd.DataFrame(rr); R.to_csv(f'{out}/found_check_real.csv', index=False)
P(R.to_string(index=False))

# ---------------- histogram helper with under and overflow bins
def hist_uo(ax, x, lo, hi, w, label, color, norm=True):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    n = len(x)
    u, o = int((x < lo).sum()), int((x >= hi).sum())
    edges = np.arange(lo, hi + w / 2, w)
    xb = np.concatenate([[lo - w], edges, [hi + w]])
    h = np.histogram(np.clip(x, lo - w / 2, hi + w / 2), xb)[0].astype(float)
    if norm and n:
        h = h / n
    ax.stairs(h, xb, color=color, lw=1.3, label=f'{label} N={n} U{u} O{o}')
    for ed in (lo, hi):
        ax.axvline(ed, ls=':', c='k', lw=0.6)
    return u, o


VARS = [  # name, column, lo, hi, width, xlabel
    ('qual', 'qual', 0, 16, 1, 'l1tk_qual'),
    ('nst', 'nst', 0, 6, 1, 'l1tk_nst'),
    ('pt', 'pt', 0, 50, 1, 'l1tk_pt [GeV]'),
    ('aeta', 'aeta', 0, 2.5, 0.05, '|l1tk_eta|'),
    ('z0', 'z0', -20, 20, 1, 'l1tk_z0 [cm]'),
    ('d0', 'd0', -1, 1, 0.05, 'l1tk_d0 [cm]'),
    ('dz_sig', 'dz_sig', -20, 20, 0.5, 'l1tk_z0 - signal vertex z (truth) [cm]'),
    ('cone_ntrk', 'ncone', 0, 10, 1, f'tracks pT>2 in cone dR<{CONE}'),
    ('found', 'found', 0, 2, 1, 'L1 track found among general tracks (0/1)'),
    ('found_st', 'found_st', 0, 6, 1, 'DT/CSC stations of the found track (-1 = none, underflow)'),
    ('cone_maxst', 'cone_maxst', 0, 6, 1, 'max DT/CSC stations over cone tracks (-1 = empty cone, underflow)'),
    ('near_ptr', 'near_ptr', 0, 3, 0.05, 'pT(nearest cone track) / pT(L1) (-1 = empty cone, underflow)'),
    ('log_dr_real', 'log_dr_real', -4, 1, 0.1, 'log10 dR(seed, nearest other real seed) (no real seed: 9 -> overflow)'),
    ('log_dr_prompt', 'log_dr_prompt', -4, 1, 0.1, 'log10 dR(seed, nearest denominator truth muon)'),
]
D['log_dr_real'] = np.log10(D.dr_real_seed.clip(lower=1e-6))
D['log_dr_prompt'] = np.log10(D.dr_prompt_mu.clip(lower=1e-6))
os.makedirs(f'{out}/plots', exist_ok=True)
for s in SAMPLES:
    ds = D[D['sample'] == s]
    for name, col, lo, hi, w, xl in VARS:
        fig, axs = plt.subplots(3, 4, figsize=(22, 13), sharex=True)
        for i, reg in enumerate(REGS):
            for k, pb in enumerate(PTS):
                ax = axs[i, k]
                g = ds[(ds.region == reg) & (ds.ptbin == pb)]
                for lab, subs, colr in SER:
                    x = g[g['sub'].isin(subs)][col]
                    if len(x):
                        hist_uo(ax, x, lo, hi, w, lab, colr)
                ax.set_title(f'{reg} (L1 |eta|), L1 pT {pb} GeV', fontsize=9)
                ax.legend(fontsize=6.5, loc='best')
                if i == 2: ax.set_xlabel(xl + '  (outer bins: under/overflow)', fontsize=8)
                if k == 0: ax.set_ylabel('fraction of class', fontsize=8)
        fig.suptitle(f'{s} ({EV[s]} events), {COND}. L1 tracker muons, real = l1tk_tp prompt muon (pT>2, |eta|<2.4, r<1 cm), '
                     f'fake = no signal truth muon, split by L1 track truth pdg. Unit area per series. NOT CHECKED', fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 0.97))
        fig.savefig(f'{out}/plots/{s}_{name}.png', dpi=80); plt.close(fig)

# ---------------- 3. cut scan, real kept against fake kept (descriptive)
CUTS = [('qual >=', 'qual', [1, 2, 3, 4, 7, 8, 15], 'ge'),
        ('nst >=', 'nst', [1, 2, 3, 4, 5], 'ge'),
        ('pt >=', 'pt', [2, 3, 4, 5, 7, 10, 15, 20], 'ge'),
        ('|z0| <', 'z0', [20, 15, 10, 7, 5, 3, 2], 'absl'),
        ('|d0| <=', 'd0', [0.0], 'absle'),
        ('[cone, not L1] max stations >=', 'cone_maxst', [0, 1, 2, 3, 4], 'ge'),
        ('[cone, not L1] found >=', 'found', [1], 'ge'),
        ('[truth diag] |z0 - zsig| <', 'dz_sig', [10, 5, 2, 1, 0.5], 'absl')]


def keep(x, c, how):
    return x >= c if how == 'ge' else (np.abs(x) < c if how == 'absl' else np.abs(x) <= c)


rows = []
for s in SAMPLES:
    for reg in REGS + ['all']:
        for pb in PTS + ['all']:
            g = D[(D['sample'] == s) & D.ptbin.isin(PTS) & D.region.isin(REGS)]
            if reg != 'all': g = g[g.region == reg]
            if pb != 'all': g = g[g.ptbin == pb]
            re, fk = g[g.cls == 'real'], g[g.cls == 'fake']
            for lab, col, cuts, how in CUTS:
                for c in cuts:
                    kr, kf = int(keep(re[col], c, how).sum()), int(keep(fk[col], c, how).sum())
                    lr, hr = cp(kr, len(re)); lf, hf = cp(kf, len(fk))
                    rows.append(dict(sample=s, region=reg, ptbin=pb, quantity=lab, cut=c, real_kept=kr, real=len(re),
                                     real_frac=kr / len(re) if len(re) else np.nan, real_lo=lr, real_hi=hr, fake_kept=kf,
                                     fake=len(fk), fake_frac=kf / len(fk) if len(fk) else np.nan, fake_lo=lf, fake_hi=hf))
T = pd.DataFrame(rows)
T.to_csv(f'{out}/cut_scan.csv', index=False, float_format='%.4g')
P('\n3. DESCRIPTIVE cut scan, fraction of real and fake seeds kept (cut_scan.csv). No operating point is chosen. All L1 pT 2+ GeV.')
for s in SAMPLES:
    t = T[(T['sample'] == s) & (T.ptbin == 'all')]
    P(f'\n{s}')
    P(t[['region', 'quantity', 'cut', 'real_kept', 'real', 'real_frac', 'fake_kept', 'fake', 'fake_frac']].to_string(index=False))
CC = ['#1f77b4', '#d62728', '#ff7f0e', '#2ca02c', '#9467bd', '#8c564b', '#e377c2', '#17becf']
for s in SAMPLES:
    fig, axs = plt.subplots(3, 5, figsize=(26, 14))
    for i, reg in enumerate(REGS):
        for k, pb in enumerate(PTS + ['all']):
            ax = axs[i, k]
            t = T[(T['sample'] == s) & (T.region == reg) & (T.ptbin == pb)]
            for (lab, col, cuts, how), colr in zip(CUTS, CC):
                u = t[t.quantity == lab]
                if len(u) == 0 or u.real.iloc[0] == 0 or u.fake.iloc[0] == 0:
                    continue
                ax.errorbar(u.fake_frac, u.real_frac, xerr=[u.fake_frac - u.fake_lo, u.fake_hi - u.fake_frac],
                            yerr=[u.real_frac - u.real_lo, u.real_hi - u.real_frac], marker='o', ms=3, color=colr, lw=1,
                            label=lab)
                for _, r in u.iterrows():
                    ax.annotate(f'{r.cut:g}', (r.fake_frac, r.real_frac), fontsize=6, color=colr, xytext=(2, -7), textcoords='offset points')
            n_r = int(t.real.iloc[0]) if len(t) else 0; n_f = int(t.fake.iloc[0]) if len(t) else 0
            ax.set_title(f'{reg}, L1 pT {pb} GeV, real N={n_r}, fake N={n_f}', fontsize=9)
            ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.02, 1.05); ax.grid(alpha=0.3)
            if i == 2: ax.set_xlabel('fake seeds kept')
            if k == 0: ax.set_ylabel('real seeds kept')
            if i == 0 and k == 0: ax.legend(fontsize=7, loc='lower right')
    fig.suptitle(f'{s} ({EV[s]} events), {COND}. DESCRIPTIVE cut scan per quantity (labels = cut value), 68% CP bars. '
                 f'No operating point chosen. NOT CHECKED', fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(f'{out}/plots/{s}_cutscan.png', dpi=80); plt.close(fig)

# ---------------- 4. near a real muon or isolated
D['near_cls'] = np.where(D.dr_real_seed < 0.1, 'within 0.1 of a real seed',
                np.where(D.dr_prompt_mu < 0.1, 'within 0.1 of a prompt muon, no real seed there',
                np.where(D.dr_any_sigmu < 0.1, 'within 0.1 of another signal muon', 'isolated (dR >= 0.1)')))
NEAR = ['within 0.1 of a real seed', 'within 0.1 of a prompt muon, no real seed there', 'within 0.1 of another signal muon', 'isolated (dR >= 0.1)']
F = D[D.cls == 'fake']
rows = []
for s in SAMPLES:
    for reg in REGS + ['all']:
        for pb in PTS + ['all']:
            g = F[(F['sample'] == s)]
            if reg != 'all': g = g[g.region == reg]
            if pb != 'all': g = g[g.ptbin == pb]
            r = dict(sample=s, region=reg, ptbin=pb, fake=len(g))
            for nc in NEAR:
                r[nc] = int((g.near_cls == nc).sum())
            rows.append(r)
NT = pd.DataFrame(rows); NT.to_csv(f'{out}/near_real.csv', index=False)
P('\n4. Fake seeds near a real muon or isolated, dR at the origin (near_real.csv) [M]')
P(NT[NT.ptbin == 'all'].to_string(index=False))
NS = F.groupby(['sample', 'near_cls', 'sub']).size().unstack(fill_value=0).reset_index()
NS.to_csv(f'{out}/near_real_by_pdg.csv', index=False)
P('\nSame, by L1 track truth particle, all regions and pT (near_real_by_pdg.csv)')
P(NS.to_string(index=False))
P('\nFakes within 0.1 of a real seed: same charge as that seed, and pT ratio (near_dup.csv)')
dd = []
for s in SAMPLES:
    ds = D[D['sample'] == s]
    for _, r in ds[(ds.cls == 'fake') & (ds.dr_real_seed < 0.1)].iterrows():
        e = ds[(ds.ev == r.ev) & (ds.cls == 'real')]
        drs = np.hypot(e.eta - r.eta, (e.phi - r.phi + np.pi) % (2 * np.pi) - np.pi)
        m = e.iloc[int(np.argmin(drs.values))]
        dd.append(dict(sample=s, ev=r.ev, seed=r.seed, sub=r['sub'], dr=float(drs.min()), same_q=int(m.q == r.q), ptratio=r.pt / m.pt,
                       fake_pt=r.pt, real_pt=m.pt, fake_qual=r.qual, real_qual=m.qual, fake_nst=r.nst, real_nst=m.nst))
DD = pd.DataFrame(dd); DD.to_csv(f'{out}/near_dup.csv', index=False, float_format='%.4g')
if len(DD):
    P(DD.groupby(['sample']).agg(n=('dr', 'size'), same_q=('same_q', 'sum'), ptratio_median=('ptratio', 'median'),
                                  dr_median=('dr', 'median')).to_string())

# ---------------- 5. what the fakes are: by truth particle, fractions with muon-like features
P('\n5. By L1 track truth particle, L1 pT 2-10 GeV, fraction with each feature (by_truth.csv) [M]')
rows = []
FEAT = [('nst>=2', lambda g: g.nst >= 2), ('qual>=8', lambda g: g.qual >= 8), ('found', lambda g: g.found == 1),
        ('found_st>=1', lambda g: g.found_st >= 1), ('found_st>=2', lambda g: g.found_st >= 2),
        ('cone_maxst>=2', lambda g: g.cone_maxst >= 2), ('|z0|<5', lambda g: g.z0.abs() < 5)]
for s in SAMPLES:
    for reg in REGS + ['all']:
        for sb in SUBS:
            g = D[(D['sample'] == s) & D.ptbin.isin(['2-5', '5-10']) & ((D.region == reg) if reg != 'all' else D.region.isin(REGS))
                  & (D['sub'] == sb) & D.cls.isin(['real', 'fake'])]
            r = dict(sample=s, region=reg, cls=sb, n=len(g))
            for fn, f in FEAT:
                r[fn] = int(f(g).sum())
            rows.append(r)
B = pd.DataFrame(rows); B.to_csv(f'{out}/by_truth.csv', index=False)
B2 = B.copy()
for fn, _ in FEAT:
    B2[fn] = (B[fn] / B.n.where(B.n > 0)).round(3)
P('counts:'); P(B[B.region == 'all'].to_string(index=False))
P('fractions:'); P(B2[B2.region == 'all'].to_string(index=False))
P('\nl1tk_qual against l1tk_nst, all seeds of all samples (qual_nst.csv)')
X = pd.crosstab(D.qual, D.nst); X.to_csv(f'{out}/qual_nst.csv'); P(X.to_string())
rep.close()
print('done')
