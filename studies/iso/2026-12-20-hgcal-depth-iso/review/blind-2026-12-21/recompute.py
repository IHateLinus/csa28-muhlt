# Independent recomputation, blind A/B isolation study. Written from scratch 2026-12-21.
import math, sys
import numpy as np, pandas as pd
from scipy.stats import beta
D = sys.argv[1] if len(sys.argv) > 1 else '.'
sig = pd.read_csv(f'{D}/input/sig_rho_muons.csv'); bkg = pd.read_csv(f'{D}/input/qcd_muons.csv')
V = ['pt','eta','iso_raw','iso_sub_menu','trkiso']
def cp(k, n, cl=0.68):
    a = (1-cl)/2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n-k+1)
    hi = 1.0 if k == n else beta.ppf(1-a, k+1, n-k)
    return lo, hi
def fmt(k, n):
    lo, hi = cp(k, n); return f'{k}/{n} = {100*k/n:.2f}% [{100*lo:.2f}, {100*hi:.2f}]'
print('== data checks ==')
for name, df, key in [('sig', sig, 'sample'), ('bkg', bkg, 'bin')]:
    print(name, 'rows', len(df), 'NaN per column', df.isna().sum().to_dict())
    print(name, 'duplicate full rows', df.duplicated().sum(), '| duplicate (group,event) rows', df.duplicated([key,'event']).sum(),
          '| duplicate (group,event,pt) rows', df.duplicated([key,'event','pt']).sum())
    for v in V: print(f'  {name} {v}: min {df[v].min():.5g} max {df[v].max():.5g} n<0 {(df[v]<0).sum()}')
    print(f'  {name} pt<=24: {(df.pt<=24).sum()}  |eta| outside (1.5,2.4): {((df.eta.abs()<=1.5)|(df.eta.abs()>=2.4)).sum()}')
print('sig odd column != event%2:', (sig.odd != sig.event % 2).sum(), ' odd values', sorted(sig.odd.unique()))
sig['par'] = sig.event % 2; bkg['par'] = bkg.event % 2
print('== counts (even / odd) ==')
for name, df, key in [('sig', sig, 'sample'), ('bkg', bkg, 'bin')]:
    print(name, 'total even', (df.par==0).sum(), 'odd', (df.par==1).sum())
    print(df.groupby([key,'par']).size().unstack().rename(columns={0:'even',1:'odd'}).to_string())
se, so = sig[sig.par==0], sig[sig.par==1]; be, bo = bkg[bkg.par==0], bkg[bkg.par==1]
def set_h(t, hv, tgt):
    """smallest-efficiency (tightest) h with frac of even sig passing trk<t AND hv<h >= tgt.
    Returns (h_mid, h_edge) or None. h_edge = k-th smallest value (pass needs strictly below, so h must exceed it);
    h_mid = midpoint between k-th and next distinct value above it (the reported cut)."""
    n = len(se); k = math.ceil(tgt*n - 1e-9)
    x = np.sort(se.loc[se.trkiso < t, hv].values)
    if len(x) < k: return None
    xk = x[k-1]; above = x[x > xk]
    hmid = (xk + above[0]) / 2 if len(above) else xk + 1e-3
    return hmid, xk
def npass(df, t, hv, h): return int(((df.trkiso < t) & (df[hv] < h)).sum())
TG = [0.95, 0.96, 0.97, 0.975, 0.98, 0.985, 0.99]
TS = [round(0.100 + 0.025*i, 3) for i in range(9)]
rows = []
def report(meth, hv, tgt, t, hmid, xk, extra=''):
    ks, kb = npass(so, t, hv, hmid), npass(bo, t, hv, hmid)
    ke_s, ke_b = npass(se, t, hv, hmid), npass(be, t, hv, hmid)
    # sensitivity: h placed just above the k-th even value instead of midpoint
    ks2, kb2 = npass(so, t, hv, np.nextafter(xk, np.inf)), npass(bo, t, hv, np.nextafter(xk, np.inf))
    print(f'{meth} {hv:12s} tgt {tgt:.3f} t {t:.3f} h {hmid:.4f} (k-th even value {xk:.4f}) | even sig {ke_s}/{len(se)} even bkg {ke_b}/{len(be)} | '
          f'odd sig {fmt(ks,len(so))} | odd bkg {fmt(kb,len(bo))} | h=edge: odd sig {ks2} odd bkg {kb2} {extra}')
    rows.append(dict(method=meth, hgcal=hv, target=tgt, t=t, h=hmid, h_edge=xk, even_sig=ke_s, even_bkg=ke_b,
                     odd_sig=ks, n_odd_sig=len(so), odd_bkg=kb, n_odd_bkg=len(bo), odd_sig_edge=ks2, odd_bkg_edge=kb2))
print('== method A (trkiso<0.25 fixed) ==')
for tgt in TG:
    r = set_h(0.25, 'iso_raw', tgt)
    if r is None: print('A iso_raw', tgt, 'unreachable'); continue
    report('A', 'iso_raw', tgt, 0.25, *r)
print('== method B (scan t) ==')
for hv in ['iso_raw', 'iso_sub_menu']:
    for tgt in TG:
        cands = []
        for t in TS:
            r = set_h(t, hv, tgt)
            if r is None: continue
            cands.append((npass(be, t, hv, r[0]), t, r))
        if not cands: print('B', hv, tgt, 'unreachable for all t'); continue
        best = min(c[0] for c in cands); ties = [c for c in cands if c[0] == best]
        scan = ' '.join(f'{c[1]:.3f}:{c[0]}' for c in cands)
        c = ties[0]
        report('B', hv, tgt, c[1], *c[2], extra=f'| ties at min even bkg {best}: t={[x[1] for x in ties]} | scan t:even_bkg {scan}')
print('== fixed cuts on odd muons ==')
for lab, f in [('trkiso<0.25', lambda d: d.trkiso < 0.25),
               ('trkiso<0.15 & iso_sub_menu<0.738', lambda d: (d.trkiso < 0.15) & (d.iso_sub_menu < 0.738)),
               ('trkiso<0.15 & iso_raw<1.438', lambda d: (d.trkiso < 0.15) & (d.iso_raw < 1.438))]:
    print(f'{lab:34s} sig {fmt(int(f(so).sum()), len(so))} | bkg {fmt(int(f(bo).sum()), len(bo))}')
pd.DataFrame(rows).to_csv(f'{D}/results.csv', index=False)
