"""Two side checks for barrel_eta.py (usage: check_misc.py <outdir>, cmsenv python).
1. Theta stub slope scale: median k / sinh(eta truth) for stubs with |k - sinh(eta)| < 0.3, per station and |eta| bin
   (SingleMuPt10, stub_k_singlemupt10.csv). Tells at which truth |eta| the local slope reaches 1 (the 16-bit limit).
2. For the PX-associated barrel SA with |deta| >= 0.5: is there another truth muon (pT > 2, any origin) within 0.1 in phi
   at the vertex whose eta is within 0.3 of the SA eta? If so the SA might belong to that muon instead.
"""
import sys, os, csv, math
import numpy as np
import uproot
sys.path.insert(0, os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v5/plots'))
import sa_window_plots as W

out = []
D = sys.argv[1]
st = list(csv.DictReader(open(os.path.join(D, 'stub_k_singlemupt10.csv'))))
out.append('1. median k / sinh(eta truth), theta stubs with |k - sinh(eta)| < 0.3 (N)')
for s in ('1', '2', '3'):
    line = f'  MB{s}:'
    for lo, hi in [(0.2, 0.5), (0.5, 0.7), (0.7, 0.8), (0.8, 0.88)]:
        x = [float(r['k']) / float(r['k_true']) for r in st if r['eq'] == '3' and r['station'] == s
             and lo <= abs(float(r['tp_eta'])) < hi and abs(float(r['k']) - float(r['k_true'])) < 0.3]
        line += f' |eta| {lo}-{hi}: {np.median(x):.3f} ({len(x)})' if x else f' |eta| {lo}-{hi}: none'
    out.append(line)

rows = [r for r in csv.DictReader(open(os.path.join(D, 'barrel_sa_pw.csv'))) if abs(float(r['de_trk'])) >= 0.5]
need = {}
for r in rows:
    need.setdefault(r['sample'], set()).add(int(r['event']))
nfound = 0
for name, refdir, files in W.SAMPLES:
    if name not in need:
        continue
    parts = [uproot.open(f)['probe/t'].arrays(['tp_pt', 'tp_eta', 'tp_phi'], library='np') for f in files]
    a = {b: np.concatenate([p[b] for p in parts]) for b in ('tp_pt', 'tp_eta', 'tp_phi')}
    for r in rows:
        if r['sample'] != name:
            continue
        ie = int(r['event'])
        for t in range(len(a['tp_pt'][ie])):
            pt, eta, phi = float(a['tp_pt'][ie][t]), float(a['tp_eta'][ie][t]), float(a['tp_phi'][ie][t])
            if abs(pt - float(r['tp_pt'])) < 1e-3 and abs(eta - float(r['tp_eta'])) < 1e-3:
                continue  # the muon itself
            dp = (phi - float(r['tp_phi']) + math.pi) % (2 * math.pi) - math.pi
            if pt > 2 and abs(dp) < 0.1 and abs(eta - float(r['sa_eta'])) < 0.3:
                nfound += 1
                out.append(f'  other muon near: {name} event {ie} truth eta {r["tp_eta"]} SA eta {r["sa_eta"]} other pt {pt:.1f} eta {eta:.2f}')
out.append(f'2. PX barrel SA with |deta| >= 0.5: {len(rows)}; with another truth muon within 0.1 in phi and 0.3 in eta of the SA: {nfound}')
open(os.path.join(D, 'check_misc.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
