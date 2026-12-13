"""Counts for the README from barrel_sa_pw.csv and stub_k_singlemupt10.csv (usage: summary.py <outdir>, plain python3)."""
import sys, os, csv, math, collections
D = sys.argv[1]
sa = list(csv.DictReader(open(os.path.join(D, 'barrel_sa_pw.csv'))))
st = list(csv.DictReader(open(os.path.join(D, 'stub_k_singlemupt10.csv'))))
f = float
o = []
SAMP = ['SingleMuPt10', 'SingleMuPt100', 'ZMM', 'TTbar', 'BsToMuMu']


def dcls(r):
    d = abs(f(r['de_trk']))
    return '<0.2' if d < 0.2 else ('0.2-0.5' if d < 0.5 else ('0.5-1.0' if d < 1 else '>=1.0'))


o.append('A. Theta stubs (etaQuality 3) of SingleMuPt10 near a truth muon: k against the truth slope sinh(eta)')
o.append('   truth |eta| bin: N, |k - sinh(eta)| > 0.3, k of opposite sign (|sinh(eta)| > 0.1), k within 0.15 of the 16-bit wrapped value')
th = [r for r in st if r['eq'] == '3']
for lo, hi in [(0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 0.88), (0.88, 1.0), (1.0, 1.3)]:
    x = [r for r in th if lo <= abs(f(r['tp_eta'])) < hi]
    o.append(f'   {lo}-{hi}: {len(x)}, {sum(abs(f(r["k"]) - f(r["k_true"])) > 0.3 for r in x)}, '
             f'{sum(abs(f(r["k_true"])) > 0.1 and f(r["k"]) * f(r["k_true"]) < 0 for r in x)}, '
             f'{sum(abs(f(r["k"]) - f(r["k_wrap"])) < 0.15 for r in x)}')
o.append('')
o.append('B. Barrel SA, PX association (nearest in phi within 0.05 at MB1, no eta bound), |deta| = |eta(SA) - eta(true track)|')
o.append('   per sample and truth |eta| < 0.8 / >= 0.8: N, |deta| < 0.2, 0.2-0.5, 0.5-1.0, >= 1.0')
for n in SAMP + ['all']:
    for lab, cut in (('|eta|<0.8', lambda e: e < 0.8), ('|eta|>=0.8', lambda e: e >= 0.8)):
        x = [r for r in sa if (n == 'all' or r['sample'] == n) and cut(abs(f(r['tp_eta'])))]
        c = collections.Counter(dcls(r) for r in x)
        o.append(f'   {n} {lab}: {len(x)}, {c["<0.2"]}, {c["0.2-0.5"]}, {c["0.5-1.0"]}, {c[">=1.0"]}')
x = [r for r in sa if 0.9 <= abs(f(r['tp_eta'])) < 1.1]
o.append(f'   truth |eta| 0.9-1.1: SA eta of opposite sign {sum(f(r["sa_eta"]) * f(r["tp_eta"]) < 0 for r in x)}/{len(x)}')
o.append(f'   |dphi(SA, track at MB1)| of the |deta| >= 0.5 SA: max {max(abs(f(r["dp_trk"])) for r in sa if abs(f(r["de_trk"])) >= 0.5):.3f}')
o.append('')
o.append('C. SingleMuPt10 barrel SA (PX): theta stubs near the truth with a bad slope, per |deta| class')
o.append('   class: N, with a theta stub of flipped k sign, with a theta stub |k - sinh(eta)| > 0.3 (not flipped), neither')
sm = [r for r in sa if r['sample'] == 'SingleMuPt10']
for c in ('<0.2', '0.2-0.5', '0.5-1.0', '>=1.0'):
    x = [r for r in sm if dcls(r) == c]
    fl = [r for r in x if int(r['n_theta_k_flipped']) > 0]
    of = [r for r in x if int(r['n_theta_k_flipped']) == 0 and int(r['n_theta_k_off03']) > 0]
    o.append(f'   {c}: {len(x)}, {len(fl)}, {len(of)}, {len(x) - len(fl) - len(of)}')
x = [r for r in sm if r['in_P'] == '1']
o.append(f'   found by the 0.5 window association P: {len(x)}; with a flipped theta stub {sum(int(r["n_theta_k_flipped"]) > 0 for r in x)}, '
         f'with a stub off by > 0.3 (not flipped) {sum(int(r["n_theta_k_flipped"]) == 0 and int(r["n_theta_k_off03"]) > 0 for r in x)}')
o.append('')
o.append('D. The 31 (PW, |dphi| < 0.08, 0.5 <= |deta| < 1.0)')
t = [r for r in sa if r['in31'] == '1']
hi = [r for r in t if abs(f(r['tp_eta'])) >= 0.78]
o.append(f'   N {len(t)}; truth |eta| >= 0.78: {len(hi)} ({collections.Counter(r["sample"] for r in hi)}); < 0.78: {len(t) - len(hi)}')
o.append(f'   SA |eta| below truth |eta| or of opposite sign, among |eta| >= 0.78: {sum(f(r["sa_eta"]) * math.copysign(1, f(r["tp_eta"])) < abs(f(r["tp_eta"])) for r in hi)}')
o.append(f'   KMTF rerun number of stubs: {collections.Counter(r["sa_nstub"] for r in t)}; SA quality: {collections.Counter(r["sa_qual"] for r in t)}')
o.append(f'   other barrel SA within 0.05 in phi: {collections.Counter(r["n_other_barrel_sa"] for r in t)}')
for r in t:
    o.append(f'   {r["sample"]} evt {r["evt"]} truth eta {f(r["tp_eta"]):+.2f} pt {f(r["tp_pt"]):.0f} wheel MB1/MB2 {r["wheel_mb1"]}/{r["wheel_mb2"]} '
             f'SA eta {f(r["sa_eta"]):+.3f} hwEta {r["sa_hweta"]} kSlope(from hwEta) {r["ksl_from_hweta"]} nstub {r["sa_nstub"]} '
             f'flipped {r["n_theta_k_flipped"]} off {r["n_theta_k_off03"]} {r["stubs"]}')
open(os.path.join(D, 'summary.txt'), 'w').write('\n'.join(o) + '\n')
print('\n'.join(o))
