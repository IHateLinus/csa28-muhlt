# Tables from the saved per-muon and per-event tables (independent recomputation, 14 Dec 2026)
import sys, numpy as np, pandas as pd
from scipy.stats import beta
D = sys.argv[1]
m = pd.read_csv(f'{D}/muons.csv'); e = pd.read_csv(f'{D}/events.csv'); fl = pd.read_csv(f'{D}/files.csv')
rng = np.random.default_rng(12345); NB = 1000
def cp(k, n, cl=0.68):
    a = (1 - cl) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi
def fr(k, n):
    if n == 0: return f'{k}/{n}'
    lo, hi = cp(k, n); p = k / n
    return f'{k}/{n} = {p:.4f} [{lo:.4f}, {hi:.4f}]'
def pdiff(d, ca, cb):
    # paired bootstrap over events of eff(B)-eff(A) on the same muons
    if len(d) == 0: return 'n/a'
    g = d.groupby(['file', 'ev']).agg(a=(ca, 'sum'), b=(cb, 'sum'), n=(ca, 'size'))
    a, b, n = g.a.values, g.b.values, g.n.values
    idx = rng.integers(0, len(g), (NB, len(g)))
    ds = (b[idx].sum(1) - a[idx].sum(1)) / n[idx].sum(1)
    return f'{(b.sum()-a.sum())/n.sum():+.4f} [{np.percentile(ds,16):+.4f}, {np.percentile(ds,84):+.4f}]'
ae = m.eta.abs()
m['reg'] = np.where(ae < 0.83, 'barrel', np.where(ae < 1.24, 'overlap', 'endcap'))
edges = [2, 3, 4, 5, 10, 40, 200, np.inf]
lab = ['2-3', '3-4', '4-5', '5-10', '10-40', '40-200', '>200']
m['ptbin'] = pd.cut(m.pt, edges, right=False, labels=lab)
print('=== 4. Events and files per sample')
print(fl.groupby('sample').agg(files=('file', 'size'), events=('nev', 'sum'), l1A=('nl1A', 'sum'), l1B=('nl1B', 'sum')).to_string())
print('files with 0 events:', (fl.nev == 0).sum(), '  files with 0 l1tkfix objects:', (fl.nl1B == 0).sum(), '  with 0 l1tk:', (fl.nl1A == 0).sum())
print('prompt truth muons per sample:'); print(m.groupby('sample').size().to_string())
print('tp_trk == -1 fraction:'); print(m.groupby('sample').apply(lambda d: fr(int((d.tp_trk < 0).sum()), len(d))).to_string())
print('\n=== 1. Q1 L1 found, k/n = eff [68% CP]; B-A paired bootstrap over events [16,84]; onlyA, onlyB counts')
def q(d, ca, cb, title):
    print(f'{title:28s} A {fr(int(d[ca].sum()), len(d)):38s} B {fr(int(d[cb].sum()), len(d)):38s} B-A {pdiff(d, ca, cb):28s} onlyA {int((d[ca]&~d[cb]).sum())} onlyB {int((d[cb]&~d[ca]).sum())}')
for s, d in m.groupby('sample'):
    print(f'--- {s}')
    q(d, 'L1A', 'L1B', 'all |eta|<2.4')
    for r in ('barrel', 'overlap', 'endcap'): q(d[d.reg == r], 'L1A', 'L1B', r)
    for b in lab: q(d[(d.reg == 'barrel') & (d.ptbin == b)], 'L1A', 'L1B', f'barrel pT {b}')
print('\n=== 2. Q2 inside-out found (gained = only B, lost = only A)')
for s, d in m.groupby('sample'):
    print(f'--- {s}')
    q(d, 'IOA', 'IOB', 'all |eta|<2.4')
    q(d[d.reg == 'barrel'], 'IOA', 'IOB', 'barrel')
print('\n=== 3. Q3 MinBias inside-out candidates per event; mean [68% bootstrap over events]; B-A paired')
mb = e[e['sample'] == 'MinBias']
print('MinBias events', len(mb))
idx = rng.integers(0, len(mb), (NB, len(mb)))
for c in ('', '_barrel', '_overlap', '_endcap'):
    a = mb['nA' + c].values; b = mb['nB' + c].values
    def bs(x): v = x[idx].mean(1); return f'{x.mean():.4f} [{np.percentile(v,16):.4f}, {np.percentile(v,84):.4f}] (sum {x.sum()})'
    print(f'{("total" + c):16s} A {bs(a):40s} B {bs(b):40s} B-A {bs(b - a)}')
