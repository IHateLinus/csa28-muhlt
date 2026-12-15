# probe-v13 pilot sanity (14 Dec 2026), NOT a study: does l1tkfix_* behave like the stub test's (b) in the ntuple?
# Counts per region of signal truth muons (tp_*, the ntuple's signal list, tp_pt > 2 GeV) that have at least one L1 tracker
# muon whose L1 track is truth-linked to them (l1tk_tp / l1tkfix_tp == tp index), and the number of L1 tracker muons per
# event with no signal-muon link (l1tk_tp == -1). Regions by tp |eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.
# This is a different definition from the stub test (dR < 0.02 to generator muons), so numbers are not expected equal.
# usage: python3 sanity_fix_counts.py <v13.root> [...] > out.txt
import sys
import numpy as np, uproot

for path in sys.argv[1:]:
    d = uproot.open(path)['probe/t'].arrays(['tp_pt', 'tp_eta', 'l1tk_tp', 'l1tkfix_tp'], library='np')
    n = len(d['tp_pt'])
    print(f'{path}: {n} events')
    for p in ('l1tk', 'l1tkfix'):
        cnt = {'barrel': [0, 0], 'overlap': [0, 0], 'endcap': [0, 0]}
        nunl = 0
        for i in range(n):
            linked = set(int(x) for x in d[f'{p}_tp'][i] if x >= 0)
            nunl += int(np.sum(d[f'{p}_tp'][i] < 0))
            for j, (pt, eta) in enumerate(zip(d['tp_pt'][i], d['tp_eta'][i])):
                if pt <= 2:
                    continue
                a = abs(eta)
                reg = 'barrel' if a < 0.83 else 'overlap' if a < 1.24 else 'endcap' if a < 2.4 else None
                if reg is None:
                    continue
                cnt[reg][1] += 1
                cnt[reg][0] += j in linked
        print(f'  {p:8s}: ' + ', '.join(f'{r} {c[0]}/{c[1]}' for r, c in cnt.items())
              + f'; tracker muons not linked to a signal muon {nunl} ({nunl / n:.2f} per event)')
