"""As leftover.py, with our own track-to-segment matching in place of the release propagation (15 Dec 2026). NOT CHECKED. Odd events.
Track: 'N all' of studies/timing/2026-12-15-two-paths-consistent (match.py and tables.npz, unchanged, read only): global track pT > 3 GeV, segments of
  >= 2 stations, tightened pull cuts and direction cuts. A segment is claimed when such a track uses it. Standalone: unclaimed segments, candidate pT > 5 GeV.
Release: stored l3_* muons, pT > 3 GeV. Muons: prompt true muons pT > 3 GeV, |eta| < 2.4, made within 1 cm.
Found: release and track within dR < 0.05 of the true muon, standalone within dR < 0.2. Added = found by standalone and not by the track.
MinBias: real = a true muon of the same crossing (signal or in-time pileup), pT > 2 GeV, within dR < 0.05 (release, track) or 0.2 (standalone). Fake = all others.
  Standalone fakes are split: true muon of another crossing pT > 2 GeV within 0.2, or no muon.
The release and track counts are compared with found.csv and minbias.csv of that study, every sample, region and pT bin. The script stops if one differs.
usage: leftover_own_match.py <constants.npz> <outdir>"""
import sys, os, csv, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ST = H + '/../../../timing/2026-12-15-two-paths-consistent/'; sys.path[:0] = [H, ST + 'code']
import light_sa as m, match as own
cons, out = sys.argv[1:3]; from collections import Counter; import uproot
TO = own.load_tables(); SC, DC = float(TO['scale']), TO['D']; T = dict(np.load(cons)); flat, num = m.flat, m.num; RN = ['barrel', 'overlap', 'endcap']
BR = sorted(set(own.BR) | set('tp_pt tp_eta tp_phi tp_vx tp_vy pumu_pt pumu_eta pumu_phi pumu_bx l3_pt l3_eta l3_phi ms_nhit'.split()))
PB = [3, 4, 5, 7, 10, 20, 30, 1e9]; PN = ['3-4', '4-5', '5-7', '7-10', '10-20', '20-30', '>30']; COARSE = {'3-4': ['3-4'], '4-5': ['4-5'], '5-10': ['5-7', '7-10'], '>10': ['10-20', '20-30', '>30'], 'all': PN}


def near(a, b, cone, rot=0.):
    """rows (event, eta, phi): is there a row of b of the same event within the cone"""
    o = np.argsort(b[:, 0], kind='stable'); b = b[o]; i0 = np.searchsorted(b[:, 0], a[:, 0], 'left'); n = np.searchsorted(b[:, 0], a[:, 0], 'right') - i0; i = np.repeat(np.arange(len(a)), n); j = np.repeat(i0, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    h = np.zeros(len(a), bool); h[i[np.hypot(a[i, 1] - b[j, 1], m.wrap(a[i, 2] - b[j, 2] - rot)) < cone]] = True; return h


N = Counter(); MB = Counter(); nev = 0; chance = Counter(); dup = 0
for lab, p in own.files():
    a = uproot.open(p)['probe/t'].arrays(BR, cut='evt%2==1'); q = own.pairs(a, TO); k = own.passes(q, SC, DC); matched = own.nst(own.mask(q, k)) >= 2
    S = m.segments(a); used = np.zeros(len(S['ev']), bool); used[q['m'][k & matched[q['t']]]] = True
    col = lambda pre: np.c_[np.repeat(np.arange(len(a)), num(a[pre + '_pt'])), flat(a[pre + '_eta']), flat(a[pre + '_phi'])]
    OBJ = {'release': col('l3')[flat(a.l3_pt) > 3], 'track': col('trk')[matched]}; c = m.build(S, np.where(S['ok'] & ~used)[0], T)[0]; SA = c[np.abs(c[:, 1]) < 1 / 5][:, [0, 4, 5]]
    if lab == 'MinBias':
        nev += len(a); bx = flat(a.pumu_bx, int); pp = flat(a.pumu_pt) > 2; tin = np.r_[col('tp')[flat(a.tp_pt) > 2], col('pumu')[pp & (bx == 0)]]; tout = col('pumu')[pp & (bx != 0)]
        r = near(SA, tin, .2); o = ~r & near(SA, tout, .2); dup += int((r & near(SA, OBJ['track'], .2)).sum()); KIND = [('SA', SA, (('real', r), ('fake', ~r), ('other', o), ('none', ~r & ~o)))]
        for n, x in OBJ.items(): r = near(x, tin, .05); KIND.append((n, x, (('real', r), ('fake', ~r))))
        for n, x, kinds in KIND:
            g = m.region(x[:, 1])
            for v in range(3):
                for kind, z in kinds: MB[n, RN[v], kind] += int((z & (g == v)).sum())
        continue
    tp = col('tp'); pt = flat(a.tp_pt); s = (pt > 3) & (np.abs(tp[:, 1]) < 2.4) & (np.hypot(flat(a.tp_vx), flat(a.tp_vy)) < 1); tp, pt = tp[s], pt[s]; g = m.region(tp[:, 1]); b = np.searchsorted(PB, pt, 'right') - 1
    t = near(tp, OBJ['track'], .05); sa = near(tp, SA, .2); chance[lab] += int((~t & near(tp, SA, .2, np.pi / 2)).sum())
    for n, h in (('muons', np.ones(len(tp), bool)), ('release', near(tp, OBJ['release'], .05)), ('track', t), ('added', sa & ~t), ('union', sa | t)):
        for i in np.where(h)[0]: N[n, lab, RN[g[i]], PN[b[i]]] += 1
cnt = lambda c, L, r, bins: sum(N[c, L, R_, P_] for R_ in (RN if r == 'all' else [r]) for P_ in bins); get = lambda n, r, kind: sum(MB[n, R_, kind] for R_ in (RN if r == 'all' else [r])); bad = []; ncmp = 0
for r in csv.DictReader(open(ST + 'out/found.csv')):
    if r['path'] in ('R', 'N all'):
        x = (cnt('release' if r['path'] == 'R' else 'track', r['sample'], r['region'], COARSE[r['pt']]), cnt('muons', r['sample'], r['region'], COARSE[r['pt']])); ncmp += 1
        if x != (int(r['found']), int(r['muons'])): bad.append((dict(r), x))
for r in csv.DictReader(open(ST + 'out/minbias.csv')):
    if r['path'] in ('R', 'N all') and r['quantity'] in ('real objects', 'fake objects'):
        x = (get('release' if r['path'] == 'R' else 'track', 'all', r['quantity'][:4]), nev); ncmp += 1
        if x != (int(r['count']), int(r['events'])): bad.append((dict(r), x))
print('compared with found.csv and minbias.csv of two-paths-consistent:', ncmp, 'numbers, different', len(bad)); [print('DIFFERENT', *z) for z in bad]
if bad: sys.exit('STOP, the track-only row does not reproduce the study')


def table(name, head, rows):
    w = csv.writer(open(f'{out}/{name}.csv', 'w')); w.writerow(head); w.writerows(rows); print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]


e = lambda k: '%.4f +- %.4f' % (k / nev, k**.5 / nev)
table('found', ['sample', 'region', 'true pT', 'true muons', 'release HLT', 'track (own matching)', 'added by standalone > 5', 'track or standalone'], [[L, r, q] + [cnt(c, L, r, PN if q == 'all > 3' else [q]) for c in ('muons', 'release', 'track', 'added', 'union')] for L in ('BsToMuMu', 'ZMM') for r in RN + ['all'] for q in PN + ['all > 3']])
print('added by chance, true phi turned by 90 degrees:', dict(chance))
table('minbias', ['region', 'setup', 'real', 'real per event', 'fake', 'fake per event'], [[r, nm] + [x for kind in ('real', 'fake') for x in (sum(get(k, r, kind) for k in ks), e(sum(get(k, r, kind) for k in ks)))] for r in RN + ['all'] for nm, ks in (('release HLT', ['release']), ('track (own matching)', ['track']), ('track (own matching) + standalone > 5', ['track', 'SA']))])
print('MinBias odd events', nev, '| real standalone candidates within 0.2 of a matched track:', dup)
table('minbias_standalone', ['region', 'claimed by', 'candidates > 5', 'per event', 'real, same crossing', 'real muon of another crossing', 'no muon'], [[r, 'own matching', get('SA', r, 'real') + get('SA', r, 'fake'), e(get('SA', r, 'real') + get('SA', r, 'fake'))] + [f"{get('SA', r, z)}, {e(get('SA', r, z))}" for z in ('real', 'other', 'none')] for r in RN + ['all']])
print('END ok')
