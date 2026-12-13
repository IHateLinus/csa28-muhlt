# Check of the file (lumi) dependence of the endcap loss seen in the sa-loss study.
import pandas as pd, numpy as np
from scipy.stats import chi2_contingency, fisher_exact, mannwhitneyu
d = pd.read_csv('classified_v1.csv', dtype={'trk_mask': str})
e = d[(d.reg == 'endcap')].copy(); e['lost'] = e['cat'] != 'found'
h = pd.read_csv('tables-v1/emtf_hits.csv')
pu = h[(h.neighbor == 0)].groupby(['run', 'lumi', 'evt']).size().rename('nhits').reset_index()
e = e.merge(pu, on=['run', 'lumi', 'evt'], how='left')
tab = e.groupby('lumi').lost.agg(['size', 'sum']); tab['frac'] = tab['sum'] / tab['size']; print(tab)
ct = np.array([[r['sum'], r['size'] - r['sum']] for _, r in tab.iterrows()]); c2 = chi2_contingency(ct); print('chi2 over 5 lumis: chi2 %.1f dof %d p %.3g' % (c2[0], c2[2], c2[1]))
for lo, hi in [(1.24, 1.6), (1.6, 2.0), (2.0, 2.2), (2.2, 2.4)]:
    x = e[(e.eta.abs() >= lo) & (e.eta.abs() < hi)]
    t = x.groupby('lumi').lost.agg(['size', 'sum'])
    a = [[int(x[x.file == 'f1'].lost.sum()), int((~x[x.file == 'f1'].lost).sum())], [int(x[x.file == 'f2to5'].lost.sum()), int((~x[x.file == 'f2to5'].lost).sum())]]
    print(f'|eta| {lo}-{hi}: per lumi lost/N', {l: f"{r['sum']}/{r['size']}" for l, r in t.iterrows()}, ' f1 vs f2to5 Fisher p %.3g' % fisher_exact(a)[1])
print('EMTF non-neighbour hits per event (PU proxy), mean by lumi:', e.drop_duplicates(['run', 'lumi', 'evt']).groupby('lumi').nhits.mean().round(1).to_dict())
print('nhits lost vs found: median %.0f vs %.0f, MWU p %.3g' % (e[e.lost].nhits.median(), e[~e.lost].nhits.median(), mannwhitneyu(e[e.lost].nhits, e[~e.lost].nhits)[1]))
print('best-track rels median by lumi', e.groupby('lumi').trk_rels.median().to_dict())
print('mean |eta| of endcap truth by lumi', e.groupby('lumi').eta.apply(lambda v: round(v.abs().mean(), 3)).to_dict())
print('lost by endcap side', e.groupby(np.sign(e.eta)).lost.agg(['size', 'sum']).to_dict())
print('lost by charge', e.groupby('q').lost.agg(['size', 'sum']).to_dict())
# stratified (|eta| bins of 0.1) test of f1 vs f2to5: Cochran-Mantel-Haenszel
from scipy.stats import chi2
num = 0.; var = 0.; orn = 0.; ord_ = 0.
for lo in np.arange(1.2, 2.4, 0.1):
    x = e[(e.eta.abs() >= lo) & (e.eta.abs() < lo + 0.1)]
    a = x[x.file == 'f1'].lost.sum(); b = (~x[x.file == 'f1'].lost).sum(); c = x[x.file == 'f2to5'].lost.sum(); d_ = (~x[x.file == 'f2to5'].lost).sum()
    N = a + b + c + d_
    if N < 2 or (a + b) == 0 or (c + d_) == 0: continue
    num += a - (a + b) * (a + c) / N; var += (a + b) * (c + d_) * (a + c) * (b + d_) / (N * N * (N - 1))
    orn += a * d_ / N; ord_ += b * c / N
stat = (abs(num) - 0.5) ** 2 / var
print('CMH f1 vs f2to5 stratified in |eta| bins of 0.1: Mantel-Haenszel odds ratio (lost, f1 vs f2to5) %.2f, chi2 %.2f, p %.3g' % (orn / ord_, stat, chi2.sf(stat, 1)))
# the gun makes two muons per event at +eta and -eta: are their losses correlated? (then counts above overstate the significance)
g = e.groupby(['run', 'lumi', 'evt']).lost.agg(['size', 'sum'])
g2 = g[g['size'] == 2]
print('events with 2 endcap truth muons:', len(g2), ' both lost', int((g2['sum'] == 2).sum()), ' one lost', int((g2['sum'] == 1).sum()), ' none lost', int((g2['sum'] == 0).sum()))
p = e.lost.mean(); print('if independent with p=%.2f expect both %.1f one %.1f none %.1f' % (p, len(g2) * p * p, len(g2) * 2 * p * (1 - p), len(g2) * (1 - p) ** 2))
# per-event test: event lost-any, stratified by |eta| of the pair
ev = e.groupby(['run', 'lumi', 'evt']).agg(lost=('lost', 'max'), ae=('eta', lambda v: v.abs().mean()), file=('file', 'first')).reset_index()
num = var = orn = ord_ = 0.
for lo in np.arange(1.2, 2.4, 0.1):
    x = ev[(ev.ae >= lo) & (ev.ae < lo + 0.1)]
    a = x[x.file == 'f1'].lost.sum(); b = (~x[x.file == 'f1'].lost).sum(); c = x[x.file == 'f2to5'].lost.sum(); d_ = (~x[x.file == 'f2to5'].lost).sum()
    N = a + b + c + d_
    if N < 2 or (a + b) == 0 or (c + d_) == 0: continue
    num += a - (a + b) * (a + c) / N; var += (a + b) * (c + d_) * (a + c) * (b + d_) / (N * N * (N - 1)); orn += a * d_ / N; ord_ += b * c / N
stat = (abs(num) - 0.5) ** 2 / var
print('per-event CMH (event has a lost endcap muon), f1 vs f2to5: OR %.2f chi2 %.2f p %.3g, events f1 %d f2to5 %d' % (orn / ord_, stat, chi2.sf(stat, 1), (ev.file == 'f1').sum(), (ev.file == 'f2to5').sum()))
