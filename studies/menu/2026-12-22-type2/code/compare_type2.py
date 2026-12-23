"""Muon-by-muon check of the type 2 C++ (MuhltPromptMuons type2Dump) against the python reference (ref_type2.py), same events.
usage: compare_type2.py <cpp dump> <python ref> [<cpp dump> <python ref> ...]
A standalone is the same when lumi, event, its station pair and eta (0.001) agree. Columns compared: k, error, chi2, eta, phi0, stations, segments,
L1 SA deta, dphi, L1 ok, track pT (relative 1e-4), track used. Prints every difference and the counts."""
import sys, numpy as np
def rd(p, cpp):
    R = []
    for l in open(p):
        x = l.split()
        if not x or x[0] != 'SA': continue
        v = [float(z) for z in x[1:]]
        if cpp: v = v[1:]          # drop the run number
        R.append(v)                # lumi evt k sk chi2 eta phi0 nst nseg s sj de dp l1ok (cpp: track index, track pT | py: track pT) first
    return R
NM = 'k sk chi2 eta phi0 nst nseg s sj de dp l1ok trkpt first'.split()
tot = dict(cpp=0, py=0, same=0, onlycpp=0, onlypy=0, diff=0, track_cpp=0, track_py=0)
for cp, pp in zip(sys.argv[1::2], sys.argv[2::2]):
    C = rd(cp, True); P = rd(pp, False)
    C = [c[:14] + c[15:] for c in C]   # drop the C++ track index (column 14 after the run is dropped)
    key = lambda v: (int(v[0]), int(v[1]), int(v[9]), int(v[10]), round(v[5], 3))
    dc = {}; dp = {}
    for v in C: dc.setdefault(key(v), []).append(v)
    for v in P: dp.setdefault(key(v), []).append(v)
    tot['cpp'] += len(C); tot['py'] += len(P); tot['track_cpp'] += sum(v[-1] == 1 for v in C); tot['track_py'] += sum(v[-1] == 1 for v in P)
    for k in sorted(set(dc) | set(dp)):
        a, b = dc.get(k, []), dp.get(k, [])
        if len(a) != len(b): print('COUNT', cp.split('/')[-1], k, 'cpp', len(a), 'py', len(b)); tot['onlycpp'] += max(len(a) - len(b), 0); tot['onlypy'] += max(len(b) - len(a), 0); continue
        for x, y in zip(a, b):
            bad = []
            for i, n in enumerate(NM):
                u, w = x[2 + i], y[2 + i]
                if np.isnan(u) and np.isnan(w): continue
                tol = 1e-4 * max(abs(w), 1e-3) if n in ('k', 'sk', 'chi2', 'trkpt', 'de', 'dp') else 1e-5 if n in ('eta', 'phi0') else 0
                if not abs(u - w) <= tol: bad.append('%s cpp %.6g py %.6g' % (n, u, w))
            if bad: tot['diff'] += 1; print('DIFF', k, '; '.join(bad))
            else: tot['same'] += 1
print(tot)
