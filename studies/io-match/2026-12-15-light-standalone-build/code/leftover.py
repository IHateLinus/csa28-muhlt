"""The decided standalone muon next to the matched track and the release HLT (15 Dec 2026). NOT CHECKED. Odd events.
Decided by A. Yagil, 15 Dec 17:23 PT: only segments that no matched global track has claimed, candidate pT > 5 GeV. Nothing is tuned here.
Matched track: global track pT > 3 GeV, segments in >= 2 stations, release propagation, pull cut f = 0.99 ('pull'), or the same plus the
  direction cut x and y at q = 0.98 ('pull+dir'). Cuts and selection from dir_scan.py unchanged, the result is asserted equal track by track.
Release: the stored l3_* muons, pT > 3 GeV.
Muons: prompt true muons pT > 3 GeV, |eta| < 2.4, made within 1 cm.  Found by release or track = object within dR < 0.05 of the true muon
  (rule of proper-comparison/compare.py). Found by standalone = candidate within dR < 0.2. Added = found by standalone and not by the track.
MinBias: real = a true muon of the same crossing (signal or in-time pileup), pT > 2 GeV, within dR < 0.05 (release, track) or 0.2 (standalone).
  Fake = all others. For the standalone the fakes are split: true muon of another crossing pT > 2 GeV within 0.2, or no muon.
usage: leftover.py <list> <constants.npz> <outdir>"""
import sys, os, csv, io, contextlib, numpy as np, uproot
from collections import Counter
lst, cons, out = sys.argv[1:4]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light_sa as m
G = {}; sys.argv = ['dir_scan.py', os.environ.get('TMPDIR', '/tmp') + '/dirscan', lst]
with contextlib.redirect_stdout(io.StringIO()): exec(open(m.H + '/../../2026-12-15-direction-cut/code/dir_scan.py').read(), G)
D, found, W = G['D'], G['found'], G['W'][.98]; T = dict(np.load(cons)); flat, num, start = m.flat, m.num, m.start
EX = 'trk_phi l3_pt l3_eta l3_phi io_ch_dxdz io_ch_dydz io_ch_dxdzerr io_ch_dydzerr io_seg_dxdz io_seg_dydz io_seg_dxdzerr io_seg_dydzerr'.split(); m.BR += EX
MODE = ['pull', 'pull+dir']; RN = ['barrel', 'overlap', 'endcap']; PB = [3, 4, 5, 7, 10, 20, 30, 1e9]; PN = ['3-4', '4-5', '5-7', '7-10', '10-20', '20-30', '>30']


def claimed(a, direction):
    """segments claimed by a matched track, and the matched tracks. Same selection as dir_scan.py, plus the link to the ms_ list"""
    n = len(a); ev = np.repeat(np.arange(n), num(a.io_seg_dx)); c = start(a.io_ch_id)[ev] + flat(a.io_seg_ch, int); cid = flat(a.io_ch_id, np.int64)[c]; g, ok = m.chamber(cid)
    t = start(a.trk_pt)[ev] + flat(a.io_ch_trk, int)[c]; s = ((m.G['det'] - 1) * 4 + m.G['st'] - 1)[g].astype(int); pt = flat(a.trk_pt); b = np.select([pt < 4, pt < 5, pt < 10, pt < 200], [0, 1, 2, 3], 4)[t]; r = m.region(flat(a.trk_eta))[t]
    cut = m.CUT[b, r, s]; my = (s > 3) | (flat(a.io_seg_haszed, int) == 1); good = ok & (pt[t] > 3) & (np.abs(flat(a.io_seg_dx)) < 50) & (np.abs(flat(a.io_seg_pullx)) < cut[:, 0]) & (~my | (np.abs(flat(a.io_seg_pully)) < cut[:, 1]))
    if direction:
        with np.errstate(all='ignore'): d = [np.abs(flat(a['io_seg_' + v]) - flat(a['io_ch_' + v])[c]) / np.hypot(flat(a[f'io_seg_{v}err']), flat(a[f'io_ch_{v}err'])[c]) for v in ('dxdz', 'dydz')]
        w = W[b, r, s]; good &= ((s < 4) & (flat(a.io_seg_hasphi, int) == 0) | (d[0] <= w[:, 0])) & (~my | (d[1] <= w[:, 1]))
    matched = np.bincount(np.unique(t[good] * 8 + s[good]) // 8, minlength=len(pt)) >= 2
    mid = flat(a.ms_id, np.int64); mev = np.repeat(np.arange(n), num(a.ms_id)); key = lambda e, i, x: e * 1e7 + np.searchsorted(m.GID, i) * 1e3 + x + 500
    k = key(mev, mid, flat(a.ms_x)); o = np.argsort(k); q = key(ev, cid, flat(a.io_ch_x)[c] + flat(a.io_seg_dx)); j = np.clip(np.searchsorted(k[o], q), 1, len(o) - 1); j = np.where(np.abs(k[o][j] - q) < np.abs(k[o][j - 1] - q), j, j - 1)
    z = good & matched[t]; assert (np.abs(k[o][j] - q)[z] < .01).all(); used = np.zeros(len(mid), bool); used[o[j[z]]] = True; return used, matched


m.BR += ['io_seg_hasphi']
def near(a, b, cone, rot=0.):
    """rows (event, eta, phi): is there a row of b of the same event within the cone"""
    o = np.argsort(b[:, 0], kind='stable'); b = b[o]; i0 = np.searchsorted(b[:, 0], a[:, 0], 'left'); n = np.searchsorted(b[:, 0], a[:, 0], 'right') - i0; i = np.repeat(np.arange(len(a)), n); j = np.repeat(i0, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    h = np.zeros(len(a), bool); h[i[np.hypot(a[i, 1] - b[j, 1], m.wrap(a[i, 2] - b[j, 2] - rot)) < cone]] = True; return h


N = Counter(); MB = Counter(); nev = 0; chance = Counter(); dup = Counter()
for l, d in zip(open(lst), D):
    lab, p = l.split()[:2]; a = m.read(p); n = len(a); odd = m.ak.to_numpy(a.evt) % 2 == 1; S = m.segments(a); rep = lambda x: np.repeat(np.arange(n), num(x)); col = lambda pre: np.c_[rep(a[pre + '_pt']), flat(a[pre + '_eta']), flat(a[pre + '_phi'])]
    l3 = col('l3')[flat(a.l3_pt) > 3]; OBJ = {'release': l3}; SA = {}
    for mode in MODE:
        used, matched = claimed(a, mode == 'pull+dir'); ref = found(d, .98 if mode == 'pull+dir' else 0, 1 if mode == 'pull+dir' else 0); assert (matched == ref).all(), (p, mode)
        OBJ[mode] = col('trk')[matched]; c, _ = m.build(S, np.where(S['ok'] & ~used)[0], T); SA[mode] = c[np.abs(c[:, 1]) < 1 / 5][:, [0, 4, 5]]
    for q in (OBJ, SA):
        for k in q: q[k] = q[k][odd[q[k][:, 0].astype(int)]]
    if lab == 'MinBias':
        nev += odd.sum(); bx = flat(a.pumu_bx, int); pp = flat(a.pumu_pt) > 2; tin = np.r_[col('tp')[flat(a.tp_pt) > 2], col('pumu')[pp & (bx == 0)]]; tout = col('pumu')[pp & (bx != 0)]
        for k, x in OBJ.items():
            r = near(x, tin, .05); g = m.region(x[:, 1]); [MB.update({(k, RN[v], kind): int((z & (g == v)).sum())}) for v in range(3) for kind, z in (('real', r), ('fake', ~r))]
        for k, x in SA.items():
            r = near(x, tin, .2); o = ~r & near(x, tout, .2); g = m.region(x[:, 1]); kr = OBJ[k]; dup[k] += int((r & near(x, kr, .2)).sum())
            [MB.update({('SA ' + k, RN[v], kind): int((z & (g == v)).sum())}) for v in range(3) for kind, z in (('real', r), ('fake', ~r), ('other', o), ('none', ~r & ~o))]
        continue
    tp = col('tp'); pt = flat(a.tp_pt); s = (pt > 3) & (np.abs(tp[:, 1]) < 2.4) & (np.hypot(flat(a.tp_vx), flat(a.tp_vy)) < 1) & odd[tp[:, 0].astype(int)]; tp, pt = tp[s], pt[s]; g = m.region(tp[:, 1]); b = np.searchsorted(PB, pt, 'right') - 1
    H = {'muons': np.ones(len(tp), bool), 'release': near(tp, l3, .05)}
    for k in MODE: t = near(tp, OBJ[k], .05); sa = near(tp, SA[k], .2); H[k] = t; H['added ' + k] = sa & ~t; H['union ' + k] = sa | t; chance[lab, k] += int((~t & near(tp, SA[k], .2, np.pi / 2)).sum())
    for k, h in H.items():
        for i in np.where(h)[0]: N[k, lab, RN[g[i]], PN[b[i]]] += 1
COL = ['muons', 'release', 'pull', 'added pull', 'union pull', 'pull+dir', 'added pull+dir', 'union pull+dir']; HEAD = ['true muons', 'release HLT', 'track (pull)', 'added by standalone > 5', 'track or standalone', 'track (pull+dir)', 'added by standalone > 5', 'track or standalone']
rows = []
for lab in ('BsToMuMu', 'ZMM'):
    for r in RN + ['all']:
        for q in PN + ['all > 3']: rows.append([lab, r, q] + [sum(v for (k, L, R, P), v in N.items() if k == c and L == lab and r in (R, 'all') and q in (P, 'all > 3')) for c in COL])


def table(name, head, rows):
    w = csv.writer(open(f'{out}/{name}.csv', 'w')); w.writerow(head); w.writerows(rows); print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]


table('found', ['sample', 'region', 'true pT'] + HEAD, rows); print('added by chance, true phi turned by 90 degrees:', dict(chance))
e = lambda k: '%.4f +- %.4f' % (k / nev, k**.5 / nev); get = lambda k, r, kind: sum(v for (a, b, c), v in MB.items() if a == k and r in (b, 'all') and c == kind); rows = []
for r in RN + ['all']:
    for nm, ks in [('release HLT', ['release'])] + [z for q in MODE for z in ((f'track ({q})', [q]), (f'track ({q}) + standalone > 5', [q, 'SA ' + q]))]: rows.append([r, nm] + [x for kind in ('real', 'fake') for x in (sum(get(k, r, kind) for k in ks), e(sum(get(k, r, kind) for k in ks)))])
table('minbias', ['region', 'setup', 'real', 'real per event', 'fake', 'fake per event'], rows); print('MinBias odd events', nev, '| real standalone candidates within 0.2 of a matched track (second object for the same muon):', dict(dup))
table('minbias_standalone', ['region', 'claimed by', 'candidates > 5', 'per event', 'real, same crossing', 'real muon of another crossing', 'no muon'], [[r, q, get('SA ' + q, r, 'real') + get('SA ' + q, r, 'fake'), e(get('SA ' + q, r, 'real') + get('SA ' + q, r, 'fake'))] + [f"{get('SA ' + q, r, z)}, {e(get('SA ' + q, r, z))}" for z in ('real', 'other', 'none')] for q in MODE for r in RN + ['all']])
print('END ok')
