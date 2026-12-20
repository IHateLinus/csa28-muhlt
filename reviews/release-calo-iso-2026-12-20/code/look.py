"""Review of the release calorimeter isolation in studies/iso/2026-12-19-pf-calo-iso. Read-only on the study.
Reads out/pfiso_cands_1.csv (odd events), relabels classes as ana.py does, and prints per class:
pT, |eta|, match quality, release ECAL/HCAL/HGCAL sums (GeV, as stored), which release component fails, our PF neutral sums,
and the release pass rate in pT bins. usage: python3 look.py > ../look.log"""
import numpy as np, pandas as pd
O = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-19-pf-calo-iso/out/'
def relabel(d):  # same as ana.py
    d = d.copy(); m = d.tp_motherId.abs(); nosig = d['class'].isin(['pileup', 'fake'])
    d.loc[nosig, 'class'] = np.where(d.trk_any_pdg[nosig].abs() == 13, 'pileup', 'fake')
    onium = (d['class'] == 'c') & (m < 1000000) & (((m % 1000) // 10) == 44); d.loc[onium, 'class'] = 'ccbar_out'; return d
def rows(d): return [('W/Z', d['sample'].isin(['WToMuNu', 'ZMM']) & (d['class'] == 'prompt')),
    ('tt W', (d['sample'] == 'TTbar') & (d['class'] == 'W')), ('tt b', (d['sample'] == 'TTbar') & (d['class'] == 'b')),
    ('tt c', (d['sample'] == 'TTbar') & (d['class'] == 'c')), ('tt fake', (d['sample'] == 'TTbar') & (d['class'] == 'fake')),
    ('MB fake', (d['sample'] == 'MinBias') & (d['class'] == 'fake')), ('tt PU mu', (d['sample'] == 'TTbar') & (d['class'] == 'pileup')),
    ('MB PU mu', (d['sample'] == 'MinBias') & (d['class'] == 'pileup')), ('Bs b', (d['sample'] == 'BsToMuMu') & (d['class'] == 'bdecay'))]
o = relabel(pd.read_csv(O + 'pfiso_cands_1.csv'))
o['ae'] = o.eta.abs()
o['pe'] = o.rel_ecal / o.rel_pt < 0.41; o['ph'] = o.rel_hcal / o.rel_pt < 0.40; o['pg'] = o.rel_hgcal / o.rel_pt < 4.70
o['rel_pass'] = (o.rel_dr >= 0) & o.pe & o.ph & o.pg
q = lambda x: '%6.2f %6.2f %6.2f' % tuple(np.percentile(x, [16, 50, 84])) if len(x) else '   -'
print('odd events, muons with a release match (rel_dr >= 0). Quantiles 16/50/84 %.')
print('\nA. Basic: N, our pT, release pT / our pT, |eta|, rel_dr; matched muons with any release value == -1')
for n, h in rows(o):
    m = h & (o.rel_dr >= 0); d = o[m]
    neg = int(((d.rel_ecal < 0) | (d.rel_hcal < 0) | (d.rel_hgcal < 0)).sum())
    print(f'{n:9s} N {len(d):5d}  pT {q(d.pt)}  relpt/pt {q(d.rel_pt/d.pt)}  |eta| {q(d.ae)}  dR {q(d.rel_dr)}  barrel(|eta|<1.479) {int((d.ae<1.479).sum()):4d}  neg {neg}')
print('\nB. Release sums in GeV (16/50/84 %) and pass counts per component (cut x release pT)')
for n, h in rows(o):
    d = o[h & (o.rel_dr >= 0)]; N = len(d)
    print(f'{n:9s} N {N:5d} ecal {q(d.rel_ecal)} hcal {q(d.rel_hcal)} hgcal {q(d.rel_hgcal)} | pass ecal {int(d.pe.sum())} hcal {int(d.ph.sum())} hgcal {int(d.pg.sum())} all {int(d.rel_pass.sum())}')
print('\nC. Our sums in GeV (16/50/84 %): track iso sum = reliso_dz005*pt, PF neutral > 0.5 (n_0.5_0.0), > 3 GeV (n_3.0_0.0), PF charged (c_0.5_0), rho')
for n, h in rows(o):
    d = o[h & (o.rel_dr >= 0)]
    print(f'{n:9s} trk {q(d.reliso_dz005*d.pt)} neu0.5 {q(d["n_0.5_0.0"])} neu3 {q(d["n_3.0_0.0"])} chPF {q(d["c_0.5_0"])} rho {q(d.rho)}')
print('\nD. Release calo pass (k/N) in bins of our muon pT, barrel |eta|<1.479 and endcap separately')
bins = [0, 5, 10, 20, 30, 1e9]
for reg, rm in (('barrel', o.ae < 1.479), ('endcap', o.ae >= 1.479)):
    print(' ', reg, ' pT bins', bins[:-1])
    for n, h in rows(o):
        d = o[h & (o.rel_dr >= 0) & rm]; s = ''
        for a, b in zip(bins[:-1], bins[1:]):
            x = d[(d.pt >= a) & (d.pt < b)]; s += f'  {int(x.rel_pass.sum()):4d}/{len(x):<4d}'
        print(f'    {n:9s}{s}')
print('\nE. Release ECAL / HCAL / HGCAL sums against rho, W/Z and backgrounds together, |eta| regions: median sum in rho terciles')
d = o[(o.rel_dr >= 0)]
for reg, rm in (('barrel', d.ae < 1.479), ('endcap', d.ae >= 1.479)):
    x = d[rm]; t = np.percentile(x.rho, [0, 33, 67, 100])
    for a, b in zip(t[:-1], t[1:]):
        y = x[(x.rho >= a) & (x.rho <= b)]
        print(f'  {reg} rho {a:5.1f}-{b:5.1f} N {len(y):5d} median ecal {y.rel_ecal.median():6.2f} hcal {y.rel_hcal.median():6.2f} hgcal {y.rel_hgcal.median():7.2f} neu0.5 {y["n_0.5_0.0"].median():6.2f}')
print('\nF. Same-pT check: muons with our pT 24-60 GeV, release pass k/N and our 3 GeV rho combined at the ana.py equal-efficiency cut 0.1688')
EA = None
e = relabel(pd.read_csv(O + 'pfiso_cands_0.csv')); ew = e['sample'].isin(['WToMuNu', 'ZMM']) & (e['class'] == 'prompt')
EA = e['n_3.0_0.0'][ew].mean() / e.rho[ew].mean()
comb = (o.reliso_dz005 * o.pt + np.maximum(0, o['n_3.0_0.0'] - EA * o.rho)) / o.pt
print(f'  EA(3 GeV) = {EA:.4f}')
for n, h in rows(o):
    m = h & (o.rel_dr >= 0) & (o.pt >= 24) & (o.pt < 60); d = o[m]
    print(f'    {n:9s} N {len(d):4d}  release calo {int(d.rel_pass.sum()):4d}  trk<0.25 & release {int(((d.reliso_dz005<0.25)&d.rel_pass).sum()):4d}  ours(3,rho)<0.1688 {int((comb[m]<0.1688).sum()):4d}')
print('\nG. Muons where release fails but ours (3 GeV, rho, cut 0.1688) passes: release sums and our neutral sum, first 12 background rows')
bg = ~(o['sample'].isin(['WToMuNu', 'ZMM']) & (o['class'] == 'prompt'))
x = o[bg & (o.rel_dr >= 0) & ~o.rel_pass & (comb < 0.1688)]
print('  count', len(x), 'of', int((bg & (o.rel_dr >= 0)).sum()), 'matched background muons')
print(x[['sample', 'class', 'pt', 'eta', 'rel_pt', 'rel_ecal', 'rel_hcal', 'rel_hgcal', 'reliso_dz005', 'n_0.5_0.0', 'n_3.0_0.0', 'g_0.5_0', 'h_0.5_0', 'c_0.5_0', 'rho']].head(12).round(2).to_string())
print('\nH. Release cut written as an absolute sum: 0.41 x pT (ECAL), 0.40 x pT (HCAL), 4.70 x pT (HGCAL) at pT 5, 10, 30 GeV:')
for p in (5, 10, 30): print(f'  pT {p}: ECAL < {0.41*p:.1f}  HCAL < {0.40*p:.1f}  HGCAL energy < {4.7*p:.1f} GeV')
