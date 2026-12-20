"""HGCAL depth isolation with the kept clusters (20 Dec 2026). NOT CHECKED.
Muons pT > 24 GeV, 1.5 < |eta| < 2.4 from out/l8_*.csv (TOPCLUS hadronic 2 from CE-H layer 8, as the menu). Signal: prompt muons of ZMM,
WToMuNu, TTbar. Background: TTbar muons from hadron decays.
1. Where the energy near a prompt muon comes from, per depth: ET within dR < 0.05 (the muon's own deposit), in 0.05-0.3, and the pileup
   estimate (random cone of 0.3 at the same eta, mean of the two).
2. Isolation per depth = ET in veto <= dR < 0.3, clusters above a threshold, minus the random-cone pileup scaled to the annulus area,
   over the muon pT. Grid: veto 0, 0.05, 0.1; threshold 0, 0.5 GeV; pileup subtraction off, on.
3. For each grid point: cut A one cut per depth at the signal 1 - 0.01/4 quantile, cut B the sum at the signal 99% quantile, both from even
   events; prompt muons kept on odd events and background kept (all), with 68% intervals.
usage: ana_l8.py > ../out/ana_l8.txt"""
import numpy as np, pandas as pd
from scipy.stats import beta
OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
m = pd.read_csv(f'{OUT}/l8_muons.csv'); c = pd.read_csv(f'{OUT}/l8_clusters.csv'); rc = pd.read_csv(f'{OUT}/l8_rc.csv')
m = m[(m.pt > 24) & (m.eta.abs() > 1.5) & (m.eta.abs() < 2.4)].set_index('mu')
c = c[c.mu.isin(m.index)]
rc['pu'] = rc[['rc1', 'rc2']].mean(axis=1)   # ET in a 0.3 cone, mean of the usable random cones (NaN if none)
pu = rc.pivot(index='mu', columns='depth', values='pu').reindex(m.index)
sig = m.gen == 1; bkg = (m['sample'] == 'TTbar') & (m.gen == 0)


def cp(k, n):
    if n == 0:
        return '-'
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k} of {n}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


print('muons:', {s: int(((m['sample'] == s) & sig).sum()) for s in ('ZMM', 'WToMuNu', 'TTbar')}, 'prompt |', int(bkg.sum()), 'ttbar hadron-decay')
print('muons with no usable random cone (pileup estimate missing, treated as 0):', int(pu.isna().any(axis=1).sum()))
print('\n1. Prompt muons, median ET (GeV) per depth')
print('| depth | own deposit dR < 0.05 | 0.05 <= dR < 0.3 | pileup in a 0.3 cone (random cone) | background muons, 0.05-0.3 |')
print('|---|---|---|---|---|')
for d in D:
    cd = c[c.depth == d]
    own = cd[cd.dr < 0.05].groupby('mu').et.sum().reindex(m.index, fill_value=0)
    ann = cd[(cd.dr >= 0.05) & (cd.dr < 0.3)].groupby('mu').et.sum().reindex(m.index, fill_value=0)
    print(f'| {d} | {own[sig].median():.2f} | {ann[sig].median():.2f} | {pu[d][sig].median():.2f} | {ann[bkg].median():.2f} |')


def iso(veto, thr, sub):
    out = {}
    for d in D:
        cd = c[(c.depth == d) & (c.dr >= veto) & (c.dr < 0.3) & (c.et > thr)]
        s = cd.groupby('mu').et.sum().reindex(m.index, fill_value=0)
        if sub:
            s = s - pu[d].fillna(0) * (0.3 ** 2 - veto ** 2) / 0.3 ** 2
        out[d] = s / m.pt
    return pd.DataFrame(out)


ev, od = m.odd == 0, m.odd == 1
print('\n3. Cuts from even events, prompt kept on odd events, background (ttbar hadron-decay muons) kept on all events')
print('| veto | threshold GeV | pileup subtracted | A: prompt kept | A: background kept | B: prompt kept | B: background kept |')
print('|---|---|---|---|---|---|---|')
for veto in (0., 0.05, 0.1):
    for thr in (0., 0.5):
        for sub in (False, True):
            r = iso(veto, thr, sub); r['sum'] = r[D].sum(axis=1)
            cutA = {d: r[d][sig & ev].quantile(1 - 0.01 / 4) for d in D}; cutB = r['sum'][sig & ev].quantile(0.99)
            pa = np.all([r[d] <= cutA[d] for d in D], axis=0); pb = (r['sum'] <= cutB).to_numpy()
            so, b = (sig & od).to_numpy(), bkg.to_numpy()
            print(f'| {veto} | {thr} | {"yes" if sub else "no"} | {cp(int(pa[so].sum()), int(so.sum()))} | {cp(int(pa[b].sum()), int(b.sum()))} | '
                  f'{cp(int(pb[so].sum()), int(so.sum()))} | {cp(int(pb[b].sum()), int(b.sum()))} |')

# 4. one sum over a subset of depths (veto 0, no threshold, pileup subtracted), 99% from even events
print('\n4. Sum over a subset of depths, veto 0, no threshold, pileup subtracted, 99% cut from even events')
print('| depths | cut (sum / pT) | prompt kept, odd | background kept, all | background kept, all, after track iso < 0.25 |')
print('|---|---|---|---|---|')
r = iso(0., 0., True)
for sub in (['EM1'], ['EM2'], ['HAD1'], ['HAD2'], ['EM1', 'EM2'], ['EM1', 'EM2', 'HAD2'], D):
    v = r[sub].sum(axis=1); cut = v[sig & ev].quantile(0.99); p = (v <= cut).to_numpy()
    so, b = (sig & od).to_numpy(), bkg.to_numpy(); bt = (bkg & (m.trkiso < 0.25)).to_numpy()
    print(f'| {"+".join(sub)} | {cut:.3f} | {cp(int(p[so].sum()), int(so.sum()))} | {cp(int(p[b].sum()), int(b.sum()))} | {cp(int(p[bt].sum()), int(bt.sum()))} |')
