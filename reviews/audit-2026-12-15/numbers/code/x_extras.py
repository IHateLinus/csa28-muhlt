"""Stage 2 extras, v13 odd events: (1) release L3 candidates (l3_pt > 3) in MinBias per region and pT, (2) BsToMuMu barrel 3-4 GeV
prompt muons: how many reach >= 2 DT/CSC stations in simulation (tp_nst_dt + tp_nst_csc), and found by the pull matching among them."""
import uproot, numpy as np, pandas as pd, glob
from collections import Counter
c = Counter(); n = 0
for f in sorted(glob.glob('/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValMinBias_14TeV/*.root')):
    a = uproot.open(f)['probe/t'].arrays(['evt', 'l3_pt', 'l3_eta'], library='np')
    for i in np.flatnonzero(a['evt'] % 2 == 1):
        n += 1
        for p, e in zip(a['l3_pt'][i], np.abs(a['l3_eta'][i])):
            if p > 3: c[('barrel' if e < 0.83 else 'overlap' if e < 1.24 else 'endcap', '3-4' if p < 4 else '4-5' if p < 5 else '>5')] += 1
print('MinBias odd events', n, 'L3 > 3 GeV', sum(c.values()), dict(sorted(c.items())))
M = pd.read_csv('/ceph/users/yagil/muhlt/audit-2026-12-15/numbers/v13/muons.csv.gz'); M = M[(M['sample'] == 'BsToMuMu') & (M.evt % 2 == 1)]
rows = []
for f in sorted(glob.glob('/ceph/users/yagil/muhlt/probe-v13-prod-v1/RelValBsToMuMu_14TeV/*.root')):
    a = uproot.open(f)['probe/t'].arrays(['tp_nst_dt', 'tp_nst_csc'], library='np'); fid = f.split('/')[-1][:-5]
    for ie in range(len(a['tp_nst_dt'])):
        for j, (x, y) in enumerate(zip(a['tp_nst_dt'][ie], a['tp_nst_csc'][ie])): rows.append((fid, ie, j, int(x) + int(y)))
N = pd.DataFrame(rows, columns=['file', 'ev', 'tp', 'nst_sim']); M = M.merge(N, on=['file', 'ev', 'tp'], how='left'); assert M.nst_sim.notna().all()
M['found'] = (M.trk >= 0) & (M.trk_pt > 3) & (M.nst >= 2)
for nm, lo, hi in (('barrel', 0, .83), ('overlap', .83, 1.24), ('endcap', 1.24, 2.4)):
    g = M[(M.tp_pt < 4) & (M.tp_eta.abs() >= lo) & (M.tp_eta.abs() < hi)]; r = g[g.nst_sim >= 2]
    print(nm, '3-4 GeV: muons', len(g), 'reach >= 2 sim stations', len(r), 'found', int(g.found.sum()), 'found among reaching', int(r.found.sum()))
