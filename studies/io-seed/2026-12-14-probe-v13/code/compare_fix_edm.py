# probe-v13 pilot check 3b, exact version (14 Dec 2026). The csv of the stub test stores the candidate p4 (pt(), eta(),
# phi(), 5 decimals), the ntuple stores phPt, phEta, phPhi; these are different quantities (they differ by up to 0.37 GeV
# in pt also for the released collection, see compare_l1tkfix_vs_stubtest_b_smu100.txt). So the ntuple is also compared
# with the EDM output of the stub test itself (/ceph/users/yagil/muhlt/l1test/out/SingleMuPt100-f1-100.root, same file
# 02de6b58, same events), reading the same accessors the ntuple uses: phPt, phEta, phPhi, phCharge, phZ0, phD0, hwQual,
# numberOfStations. Exact float equality (the ntuple stores float; values cast to float32 before comparing).
#   l1tkfix_* vs l1tTkMuonsGmtFix (process L1TEST, patched (b))
#   l1tk_*    vs l1tTkMuonsGmt (process HLT, stored) and l1tTkMuonsGmt (process L1TEST, released rerun (a))  [controls]
# usage: python3 compare_fix_edm.py <v13.root> <stubtest EDM .root> <out.txt>
import sys
import numpy as np
import uproot
import ROOT
ROOT.gSystem.Load('libFWCoreFWLite.so'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle

t = uproot.open(sys.argv[1])['probe/t']
pre = ('l1tk', 'l1tkfix')
fields = ('pt', 'eta', 'phi', 'q', 'z0', 'd0', 'qual', 'nst')
d = t.arrays(['run', 'lumi', 'evt'] + [f'{p}_{v}' for p in pre for v in fields], library='np')
ev = {(int(d['run'][i]), int(d['lumi'][i]), int(d['evt'][i])): i for i in range(len(d['run']))}

colls = {'fix L1TEST': ('l1tTkMuonsGmtFix', 'L1TEST', 'l1tkfix'),
         'stored HLT': ('l1tTkMuonsGmt', 'HLT', 'l1tk'),
         'rerun-a L1TEST': ('l1tTkMuonsGmt', 'L1TEST', 'l1tk')}
handles = {k: Handle('std::vector<l1t::io_v1::TrackerMuon>') for k in colls}
acc = {'pt': lambda m: m.phPt(), 'eta': lambda m: m.phEta(), 'phi': lambda m: m.phPhi(), 'q': lambda m: m.phCharge(),
       'z0': lambda m: m.phZ0(), 'd0': lambda m: m.phD0(), 'qual': lambda m: m.hwQual(), 'nst': lambda m: m.numberOfStations()}
res = {k: dict(nev=0, nev_count_diff=0, nobj=0, nobj_edm=0, nobj_ok=0, bad={f: 0 for f in fields}) for k in colls}
missing = 0
for e in Events(sys.argv[2]):
    a = e.eventAuxiliary()
    key = (a.run(), a.luminosityBlock(), a.event())
    if key not in ev:
        missing += 1
        continue
    i = ev[key]
    for k, (lab, proc, p) in colls.items():
        e.getByLabel((lab, '', proc), handles[k])
        ms = list(handles[k].product())
        r = res[k]
        r['nev'] += 1
        r['nobj_edm'] += len(ms)
        if len(ms) != len(d[f'{p}_pt'][i]):
            r['nev_count_diff'] += 1
            continue
        for j, m in enumerate(ms):
            r['nobj'] += 1
            ok = True
            for f in fields:
                x = d[f'{p}_{f}'][i][j]
                y = acc[f](m)
                y = np.float32(y) if np.asarray(x).dtype.kind == 'f' else int(y)
                if not (x == y):
                    r['bad'][f] += 1
                    ok = False
            r['nobj_ok'] += ok
lines = [f'ntuple {sys.argv[1]}: {len(ev)} events; EDM {sys.argv[2]}; EDM events not in the ntuple: {missing}']
for k, (lab, proc, p) in colls.items():
    r = res[k]
    lines.append(f'{p}_* vs {lab} ({proc}): events {r["nev"]}, events with different count {r["nev_count_diff"]}, '
                 f'objects EDM {r["nobj_edm"]}, compared {r["nobj"]}, all 8 fields exactly equal {r["nobj_ok"]}, failures by field {r["bad"]}')
open(sys.argv[3], 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
