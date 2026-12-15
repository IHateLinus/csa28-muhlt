#!/usr/bin/env python3
"""Independent check, Part B."""
import numpy as np, pandas as pd
from scipy.stats import binomtest
IN = '/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/union'
OUT = '/ceph/users/yagil/muhlt/l1test/blind-2026-12-15-part3/check/out'

def sp(g, l):
    return 1.0 if g + l == 0 else binomtest(int(g), int(g + l), 0.5).pvalue

P = pd.read_csv(f'{IN}/per_muon.csv')
checks = []
checks.append(f'per_muon rows {len(P)}; dup (sample,file,evt,tp_index): {P.duplicated(["sample","file","evt","tp_index"]).sum()}')
checks.append(f'tp_pt min {P.tp_pt.min():.4f}; max |tp_eta| {P.tp_eta.abs().max():.4f}')
checks.append(f'trk<0 count {(P.trk<0).sum()}; trk<0 with any of io,B,in_R,in_K nonzero: {((P.trk<0)&((P.io!=0)|(P.B!=0)|(P.in_R!=0)|(P.in_K!=0))).sum()}')
for c in ['io', 'B', 'in_R', 'in_K']: checks.append(f'{c} values {sorted(P[c].unique().tolist())}')
checks.append(f'same track shared by two truth muons (sample,file,evt,trk>=0): {P[P.trk>=0].duplicated(["sample","file","evt","trk"]).sum()}')

ok = (P.trk >= 0) & (P.trk_pt > 3)
P['OI'] = ok & (P.B == 1)
for X in 'RK':
    P['IO_' + X] = ok & (P['in_' + X] == 1) & (P.io == 1)
    P['U_' + X] = P.OI | P['IO_' + X]
a = np.abs(P.tp_eta)
P['reg'] = np.where(a < 0.83, 'barrel', np.where(a < 1.24, 'overlap', 'endcap'))

def pair(c, A, Bc):
    g = int((c[Bc] & ~c[A]).sum()); l = int((~c[Bc] & c[A]).sum())
    return g, l

t4 = []
for s, c in P[P.tp_pt >= 3].groupby('sample'):
    g, l = pair(c, 'U_R', 'U_K'); gi, li = pair(c, 'IO_R', 'IO_K')
    t4.append({'sample': s, 'n': len(c), 'U_R': int(c.U_R.sum()), 'U_K': int(c.U_K.sum()), 'gained': g, 'lost': l, 'p': sp(g, l),
               'IO_R': int(c.IO_R.sum()), 'IO_K': int(c.IO_K.sum()), 'IO_gained': gi, 'IO_lost': li, 'IO_p': sp(gi, li),
               'OI': int(c.OI.sum())})
t4 = pd.DataFrame(t4)
t5 = []
B = P[P['sample'] == 'BsToMuMu']
for reg in ['barrel', 'overlap', 'endcap']:
    for lo, hi in [(3, 4), (4, 5)]:
        c = B[(B.reg == reg) & (B.tp_pt >= lo) & (B.tp_pt < hi)]
        g, l = pair(c, 'U_R', 'U_K')
        t5.append({'region': reg, 'pt': f'[{lo},{hi})', 'n': len(c), 'U_R': int(c.U_R.sum()), 'U_K': int(c.U_K.sum()),
                   'gained': g, 'lost': l, 'p': sp(g, l)})
t5 = pd.DataFrame(t5)

MT = pd.read_csv(f'{IN}/minbias_tracks.csv'); ME = pd.read_csv(f'{IN}/minbias_events.csv')
checks.append(f'minbias events {len(ME)}; dup (file,ev): {ME.duplicated(["file","ev"]).sum()}; dup (file,evt): {ME.duplicated(["file","evt"]).sum()}; files {ME.file.nunique()}')
checks.append(f'minbias tracks {len(MT)}; dup (file,ev,trk): {MT.duplicated(["file","ev","trk"]).sum()}')
mk = MT.merge(ME, on=['file', 'ev', 'evt'], how='left', indicator=True)
checks.append(f'tracks whose (file,ev,evt) is not in events: {(mk._merge!="both").sum()}; track pt min {MT.pt.min():.3f}')
t6 = []
for X in 'RK':
    o = (MT.pt > 3) & ((MT.B == 1) | ((MT['in_' + X] == 1) & (MT.io == 1)))
    ob = o & (MT.eta.abs() < 0.83)
    t6.append({'input': X, 'objects_all': int(o.sum()), 'per_event_all': o.sum() / len(ME),
               'objects_barrel': int(ob.sum()), 'per_event_barrel': ob.sum() / len(ME), 'n_events': len(ME)})
t6 = pd.DataFrame(t6)
oR = (MT.pt > 3) & ((MT.B == 1) | ((MT.in_R == 1) & (MT.io == 1)))
oK = (MT.pt > 3) & ((MT.B == 1) | ((MT.in_K == 1) & (MT.io == 1)))
checks.append(f'minbias objects K-only {int((oK&~oR).sum())}, R-only {int((oR&~oK).sum())}, sign p {sp(int((oK&~oR).sum()), int((oR&~oK).sum())):.3g}')
P.to_csv(f'{OUT}/per_muon_flags.csv', index=False)
for n, t in [('table4', t4), ('table5', t5), ('table6', t6)]: t.to_csv(f'{OUT}/{n}.csv', index=False)
pd.set_option('display.width', 250)
fmt = lambda df: df.to_string(index=False, float_format=lambda x: f'{x:.4g}')
with open(f'{OUT}/partB.txt', 'w') as f:
    f.write('CHECKS\n' + '\n'.join(checks) + '\n\nTABLE 4\n' + fmt(t4) + '\n\nTABLE 5 BsToMuMu\n' + fmt(t5) + '\n\nTABLE 6 MinBias\n' + fmt(t6) + '\n')
print(open(f'{OUT}/partB.txt').read())
