# Stage 2: tables from muons.csv and events.csv. 68% Clopper-Pearson for efficiencies, 68% bootstrap over events.
import sys
import numpy as np, pandas as pd
from scipy.stats import beta

OUT = sys.argv[1]
mu = pd.read_csv(f'{OUT}/muons.csv'); ev = pd.read_csv(f'{OUT}/events.csv')
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 2000)

def cp(k, n, cl=0.68):
    if n == 0:
        return np.nan, np.nan
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi

def fmt(k, n):
    if n == 0:
        return f'{k}/{n}'
    lo, hi = cp(k, n)
    return f'{k}/{n} = {k/n:.3f} [{lo:.3f},{hi:.3f}]'

ae = mu.tp_eta.abs()
mu['region'] = np.where(ae < 0.83, 'barrel', np.where(ae < 1.24, 'overlap', 'endcap'))
edges = [3, 4, 5, 10, 40, 200, np.inf]
labs = ['3-4', '4-5', '5-10', '10-40', '40-200', '>200']
mu['ptbin'] = pd.cut(mu.tp_pt, edges, labels=labs, right=False)
mu['either'] = ((mu.oi == 1) | (mu.io == 1)).astype(int)
mu['notrk'] = (mu.tp_trk < 0).astype(int)

def rows(g):
    n = len(g); o = int(g.oi.sum()); i = int(g.io.sum()); e = int(g.either.sum())
    miss = g[g.oi == 0]; nm = len(miss); rec = int(miss.io.sum()); nei = nm - rec
    return dict(N=n, notrk=int(g.notrk.sum()), outside_in=fmt(o, n), inside_out=fmt(i, n), either=fmt(e, n),
                oi_missed=nm, recovered_by_io=fmt(rec, nm), neither=fmt(nei, n))

for s in sorted(mu['sample'].unique()):
    g0 = mu[mu['sample'] == s]
    out = []
    out.append(dict(region='all', ptbin='all', **rows(g0)))
    for r in ['barrel', 'overlap', 'endcap']:
        gr = g0[g0.region == r]
        out.append(dict(region=r, ptbin='all', **rows(gr)))
        for b in labs:
            out.append(dict(region=r, ptbin=b, **rows(gr[gr.ptbin == b])))
    t = pd.DataFrame(out)
    print(f'\n===== {s}: prompt truth muons (pT>3, |eta|<2.4, rxy<1 cm), events {int((ev["sample"]==s).sum())} =====')
    print('Table 1 (found / all prompt muons, 68% CP)')
    print(t[['region', 'ptbin', 'N', 'notrk', 'outside_in', 'inside_out', 'either']].to_string(index=False))
    print('Table 2 (missed by outside-in; recovered by inside-out / missed; neither / all)')
    print(t[['region', 'ptbin', 'N', 'oi_missed', 'recovered_by_io', 'neither']].to_string(index=False))
    t.to_csv(f'{OUT}/table_{s}.csv', index=False)

# Table 3 per event, MinBias
mb = ev[ev['sample'] == 'MinBias'].reset_index(drop=True)
rng = np.random.default_rng(12345)
B = 2000
idx = rng.integers(0, len(mb), size=(B, len(mb)))
out = []
for nm in ['oi', 'io', 'either']:
    for rg, col in [('all', nm), ('barrel <0.83', f'{nm}_B'), ('overlap 0.83-1.24', f'{nm}_O'), ('endcap 1.24-2.4', f'{nm}_E'), ('|eta|>=2.4', f'{nm}_fwd')]:
        x = mb[col].to_numpy(float)
        bs = x[idx].mean(axis=1)
        lo, hi = np.percentile(bs, [16, 84])
        out.append(dict(objects=nm, trk_eta_region=rg, total=int(x.sum()), per_event=f'{x.mean():.4f}', boot68=f'[{lo:.4f},{hi:.4f}]',
                        events_with_ge1=int((x > 0).sum())))
t3 = pd.DataFrame(out)
print(f'\n===== MinBias objects per event, {len(mb)} events, 68% bootstrap over events (B={B}) =====')
print(t3.to_string(index=False))
t3.to_csv(f'{OUT}/table3_minbias.csv', index=False)

print('\n===== events per sample, duplicate (run,lumi,evt) check =====')
for s, g in ev.groupby('sample'):
    d = g.duplicated(['run', 'lumi', 'evt']).sum()
    print(f'{s:16s} events {len(g):5d} files {g.file.nunique():3d} dup_events {d}  mean ntrk {g.ntrk.mean():8.1f}  mean nL1sb(kind0,pt>0) {g.nl1.mean():.3f}  events with 0 L1sb {int((g.nl1==0).sum())}  mean nl1tkfix {g.nl1tkfix.mean():.3f}')
print('prompt muons per sample:'); print(mu.groupby('sample').size().to_string())
print('muons with no track per sample:'); print(mu.groupby('sample').notrk.sum().to_string())
print('found by io but not oi, and by oi but not io (all samples):', int(((mu.io == 1) & (mu.oi == 0)).sum()), int(((mu.oi == 1) & (mu.io == 0)).sum()))
