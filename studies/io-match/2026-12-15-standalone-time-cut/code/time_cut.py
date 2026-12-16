"""Standalone muon with a time cut, all files (15 Dec 2026). Ntuple v15 (v14 plus the segment time), same 150 files.
Track and standalone exactly as in 2026-12-15-light-standalone-build/code/leftover_own_match.py: own matching, pT > 3 GeV, >= 2 stations, standalone from
  unclaimed segments, pT > 5 GeV. Release with released L1 from the ntuple, release with the fixed L1 from the final table (it is not in the ntuple).
Segment time: CSC CSCSegment::time(), DT t0 of the phi view, not usable when the value is -999 or 0.
Candidate time: median over its usable segments of (segment time - offset of DT or CSC). A candidate without a usable time is kept.
SET on even events: candidates from ALL segments, pT > 5 GeV, all true muons pT > 2 GeV within dR < 0.2 from crossing 0, BsToMuMu + ZMM + MinBias. Offset = median segment
  time of DT and of CSC. Window 'w99' = 0.5 to 99.5 percentile of the candidate time. Window 'w12' = +-12.5 ns, half a crossing, not tuned.
TEST on odd events: unclaimed segments. Found, real, fake as in leftover_own_match.py. The track and release counts must equal found.csv and minbias.csv of the final table, else stop.
usage: time_cut.py <outdir> <processes>"""
import sys, os, csv, numpy as np, uproot
from multiprocessing import Pool
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); ST = H + '/../../../timing/2026-12-15-two-paths-consistent/'; LS = H + '/../../2026-12-15-light-standalone-build/'; sys.path[:0] = [LS + 'code', ST + 'code']
import light_sa as m, match as own
FT = H + '/../../2026-12-15-final-table/out/'; TO = own.load_tables(); SC, DC = float(TO['scale']), TO['D']; T = dict(np.load(LS + 'out/constants.npz')); flat, num = m.flat, m.num; RN = ['barrel', 'overlap', 'endcap']
BR = sorted(set(own.BR) | set('tp_pt tp_eta tp_phi tp_vx tp_vy pumu_pt pumu_eta pumu_phi pumu_bx l3_pt l3_eta l3_phi ms_nhit ms_time'.split()))
PB = [3, 4, 5, 7, 10, 20, 30, 1e9]; PN = ['3-4', '4-5', '5-7', '7-10', '10-20', '20-30', '>30']; COARSE = {'3-4': ['3-4'], '4-5': ['4-5'], '5-10': ['5-7', '7-10'], '>10': ['10-20', '20-30', '>30'], 'all': PN}


def near(a, b, cone, rot=0.):
    """rows (event, eta, phi): is there a row of b of the same event within the cone"""
    o = np.argsort(b[:, 0], kind='stable'); b = b[o]; i0 = np.searchsorted(b[:, 0], a[:, 0], 'left'); n = np.searchsorted(b[:, 0], a[:, 0], 'right') - i0; i = np.repeat(np.arange(len(a)), n); j = np.repeat(i0, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    h = np.zeros(len(a), bool); h[i[np.hypot(a[i, 1] - b[j, 1], m.wrap(a[i, 2] - b[j, 2] - rot)) < cone]] = True; return h


def candidates(S, idx):
    """light_sa.build, and the segments of each candidate (from 2026-12-15-probe-v15/code/seg_time.py)"""
    c, _ = m.build(S, idx, T); i, j = m.same_event_pairs(S, idx); P, e, eta, y, w, D = m.pair_values(S, i, j); h = (np.abs(w) <= T['W'][P, e]).all(1) & np.isfinite(T['A'][P, e, 0, 0]); i, j, P, e, y, D = [x[h] for x in (i, j, P, e, y, D)]
    k, sk, chi2 = m.curvature(y, D, T, P, e); h = (chi2 < m.CHI2) & T['use'][P]; i, j = i[h], j[h]; sk = sk[h]; n = len(S['ev'])
    lab = m.connected_components(m.coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)), directed=False)[1]; o = np.lexsort((sk, lab[i])); u = np.unique(lab[i][o], return_index=True)[0]; assert len(u) == len(c)
    seg = np.unique(np.r_[i, j]); assert np.isin(lab[seg], u).all(); return c, seg, np.searchsorted(u, lab[seg])          # segment rows, candidate of each


def one(job):
    lab, p = job; out = {}
    for par in (0, 1):
        a = uproot.open(p)['probe/t'].arrays(BR, cut=f'evt%2=={par}'); n = len(a); rep = lambda x: np.repeat(np.arange(n), num(x)); col = lambda pre: np.c_[rep(a[pre + '_pt']), flat(a[pre + '_eta']), flat(a[pre + '_phi'])]
        q = own.pairs(a, TO); k = own.passes(q, SC, DC); matched = own.nst(own.mask(q, k)) >= 2; S = m.segments(a); used = np.zeros(len(S['ev']), bool); used[q['m'][k & matched[q['t']]]] = True
        tm = flat(a.ms_time); dt = S['st'] < 4; good = ~dt | ((tm > -998) & (tm != 0)); bx = flat(a.pumu_bx, int); pp = flat(a.pumu_pt) > 2
        tin = np.r_[col('tp')[flat(a.tp_pt) > 2], col('pumu')[pp & (bx == 0)]]; by = {b: col('pumu')[pp & (bx == b)] for b in range(-3, 4) if b}; by[0] = tin; assert np.abs(bx[pp]).max(initial=0) <= 3
        r = {'n': n, 'dt': int((S['ok'] & dt).sum()), 'dtbad': int((S['ok'] & dt & ~good).sum())}
        for form in ('all', 'free'):
            c, seg, ci = candidates(S, np.where(S['ok'] & ~(used & (form == 'free')))[0]); x = c[:, [0, 4, 5]]; hit = np.c_[[near(x, by[b], .2) for b in range(-3, 4)]].T.reshape(len(x), 7)
            s = np.abs(c[:, 1]) < 1 / 5; g = good[seg] & s[ci]
            r[form] = dict(x=np.c_[x, 1 / np.abs(c[:, 1])], hit=hit, hard=s, seg=np.c_[ci, dt[seg], tm[seg]][g])
        r['track'] = col('trk')[matched]; r['release'] = col('l3')[flat(a.l3_pt) > 3]; r['tin'] = tin; tp = col('tp'); pt = flat(a.tp_pt); s = (pt > 3) & (np.abs(tp[:, 1]) < 2.4) & (np.hypot(flat(a.tp_vx), flat(a.tp_vy)) < 1); r['tp'] = np.c_[tp[s], pt[s]]; out[par] = r
    return lab, os.path.basename(p), out


def ctime(f, off):
    """candidate time, nan without a usable segment"""
    n = len(f['x']); s = f['seg']; v = s[:, 2] - np.where(s[:, 1] == 1, off[1], off[0]); r = np.full(n, np.nan)
    if len(s):
        o = np.lexsort((v, s[:, 0])); cs, v = s[o, 0].astype(int), v[o]; u, i0, cnt = np.unique(cs, return_index=True, return_counts=True); r[u] = (v[i0 + (cnt - 1) // 2] + v[i0 + cnt // 2]) / 2
    return r


if __name__ == '__main__':
    out = sys.argv[1]; J = [(l, p.replace('probe-v14-prod-v1', 'probe-v15-prod-v1')) for l, p in own.files() if l in ('BsToMuMu', 'ZMM', 'MinBias')]; assert all('probe-v15-prod-v1' in p for _, p in J)
    with Pool(int(sys.argv[2])) as P: Q = P.map(one, J, chunksize=1)
    print('files', Counter(l for l, _, _ in Q), 'even events', sum(o[0]['n'] for *_, o in Q), 'odd events', sum(o[1]['n'] for *_, o in Q)); print('DT segments with phi', sum(o[p]['dt'] for *_, o in Q for p in (0, 1)), 'without usable time', sum(o[p]['dtbad'] for *_, o in Q for p in (0, 1)))
    # ---- SET, even events
    only0 = lambda h: h[:, 3] & (h.sum(1) == 1); Z = []
    for l, _, o in Q: f = o[0]['all']; w = only0(f['hit']) & f['hard']; Z.append(f['seg'][w[f['seg'][:, 0].astype(int)]])
    Z = np.concatenate(Z); off = {d: float(np.median(Z[Z[:, 1] == d, 2])) for d in (0, 1)}; V = np.concatenate([ctime(o[0]['all'], off)[only0(o[0]['all']['hit']) & o[0]['all']['hard']] for *_, o in Q]); nn = np.isnan(V).sum(); V = V[~np.isnan(V)]
    lo, hi = np.percentile(V, [.5, 99.5]); WIN = {'none': (-1e9, 1e9), 'w99': (lo, hi), 'w12': (-12.5, 12.5)}; print('SET even: in-time candidates', len(V) + nn, 'without time', nn, '| offsets CSC %.3f DT %.3f ns | w99 = %.2f to %.2f ns | +-12.5 keeps %.4f' % (off[0], off[1], lo, hi, (np.abs(V) <= 12.5).mean()), '| percentiles 0.1 1 16 84 99 99.9', np.percentile(V, [.1, 1, 16, 84, 99, 99.9]).round(1))
    inside = lambda t, w: np.isnan(t) | ((t >= WIN[w][0]) & (t <= WIN[w][1]))
    # ---- TEST, odd events
    N = Counter(); MB = Counter(); nev = 0; SG = []; CT = []; chance = Counter(); rowsC = []; keep0 = Counter()
    for lab, fn, o in Q:
        r = o[1]; f = r['free']; t = ctime(f, off); hit = f['hit']; real = hit[:, 3]; oth = ~real & hit.any(1); kind = np.where(real, 'real', np.where(oth, 'other', 'none')); hd = f['hard']; ta = ctime(r['all'], off); w = only0(r['all']['hit']) & r['all']['hard']; keep0['all'] += int(w.sum()); s_ = r['all']['seg']; hb = r['all']['hit']; one_ = hb.sum(1) == 1
        for k in WIN: keep0[k] += int((w & inside(ta, k)).sum())
        ci = s_[:, 0].astype(int); z = one_[ci]; SG.append(np.c_[s_[z, 1:], hb.argmax(1)[ci][z] - 3])
        for i in np.where(hd)[0]: rowsC.append([lab, fn, int(f['x'][i, 0])] + ['%.4f' % v for v in f['x'][i, 1:]] + ['' if np.isnan(t[i]) else '%.3f' % t[i], kind[i]])
        if lab == 'MinBias':
            nev += r['n']; reg = m.region(f['x'][:, 1])
            for k in WIN:
                for v in range(3):
                    for kd in ('real', 'other', 'none'): MB['SA ' + k, RN[v], kd] += int((hd & inside(t, k) & (reg == v) & (kind == kd)).sum())
            for nm in ('track', 'release'):
                x = r[nm]; rr = near(x, r['tin'], .05); g = m.region(x[:, 1])
                for v in range(3): MB[nm, RN[v], 'real'] += int((rr & (g == v)).sum()); MB[nm, RN[v], 'fake'] += int((~rr & (g == v)).sum())
            continue
        tp = r['tp'][:, :3]; b = np.searchsorted(PB, r['tp'][:, 3], 'right') - 1; g = m.region(tp[:, 1]); tr = near(tp, r['track'], .05); H_ = {'muons': np.ones(len(tp), bool), 'release': near(tp, r['release'], .05), 'track': tr}
        for k in WIN: sa = near(tp, f['x'][hd & inside(t, k), :3], .2); H_['added ' + k] = sa & ~tr; H_['union ' + k] = sa | tr; chance[lab, k] += int((~tr & near(tp, f['x'][hd & inside(t, k), :3], .2, np.pi / 2)).sum())
        for k, h in H_.items():
            for i in np.where(h)[0]: N[k, lab, RN[g[i]], PN[b[i]]] += 1
    cnt = lambda c, L, r, bins: sum(N[c, L, R_, P_] for R_ in (RN if r == 'all' else [r]) for P_ in bins); get = lambda n, r, kind: sum(MB[n, R_, kind] for R_ in (RN if r == 'all' else [r]))
    FF = {(r['path'], r['sample'], r['region'], r['pt']): (int(r['found']), int(r['muons'])) for r in csv.DictReader(open(FT + 'found.csv'))}; MM = {(r['path'], r['quantity']): int(r['count']) for r in csv.DictReader(open(FT + 'minbias.csv'))}; CE = Counter()
    for r in csv.DictReader(open(FT + 'minbias_cells.csv')): CE[r['path'], r['kind'], r['region']] += int(r['objects'])
    nc = 0
    for (pth, L, r, b), v in FF.items():
        if pth in ('R', 'N all') and L in ('BsToMuMu', 'ZMM'): x = (cnt('release' if pth == 'R' else 'track', L, r, COARSE[b]), cnt('muons', L, r, COARSE[b])); nc += 1; assert x == v, (pth, L, r, b, x, v)
    for pth, nm in (('R', 'release'), ('N all', 'track')):
        for kd in ('real', 'fake'): nc += 1; assert get(nm, 'all', kd) == MM[pth, kd + ' objects'], (pth, kd)
    print('equal to the final table:', nc, 'numbers'); assert nev == 2750

    def table(name, head, rows): w = csv.writer(open(f'{out}/{name}.csv', 'w')); w.writerow(head); w.writerows(rows); print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]
    K = list(WIN); table('window', ['name', 'low_ns', 'high_ns', 'offset_csc', 'offset_dt', 'in-time candidates odd, all segments', 'kept'], [[k, *['%.3f' % v for v in WIN[k]], '%.3f' % off[0], '%.3f' % off[1], keep0['all'], keep0[k]] for k in K])
    table('found', ['sample', 'region', 'pt', 'muons', 'release', 'release_fix', 'track'] + [f'{q}_{k}' for k in K for q in ('added', 'with_sa')], [[L, r, b, cnt('muons', L, r, bb), cnt('release', L, r, bb), FF['R fix', L, r, b][0], cnt('track', L, r, bb)] + [cnt(f'{q} {k}', L, r, bb) for k in K for q in ('added', 'union')] for L in ('BsToMuMu', 'ZMM') for r in RN + ['all'] for b, bb in COARSE.items()])
    table('minbias', ['region', 'release', 'release_fix', 'track'] + [f'{q}_{k}' for k in K for q in ('sa_real', 'sa_other', 'sa_none', 'fakes_with_sa')], [[r, get('release', r, 'fake'), CE['R fix', 'fake', r] if r != 'all' else MM['R fix', 'fake objects'], get('track', r, 'fake')] + [v for k in K for v in (get('SA ' + k, r, 'real'), get('SA ' + k, r, 'other'), get('SA ' + k, r, 'none'), get('track', r, 'fake') + get('SA ' + k, r, 'other') + get('SA ' + k, r, 'none'))] for r in RN + ['all']])
    print('added by chance, true phi turned by 90 degrees', dict(chance)); w = csv.writer(open(out + '/candidates_odd.csv', 'w')); w.writerow(['sample', 'file', 'event_in_odd', 'eta', 'phi', 'pt', 'time_ns', 'kind']); w.writerows(rowsC)
    E = np.arange(-100, 101, 5); SG = np.concatenate(SG); rr = []
    for d, nm in ((1, 'DT'), (0, 'CSC')):
        for k, bs in (('0', (0,)), ('-1', (-1,)), ('+1', (1,)), ('other', (-3, -2, 2, 3))): v = SG[(SG[:, 0] == d) & np.isin(SG[:, 2], bs), 1]; h = np.histogram(v, E)[0]; ov = int((v > 100).sum()); un = int((v < -100).sum()); assert un + h.sum() + ov == len(v); rr += [[nm, k, 'under', '', un]] + [[nm, k, int(E[i]), int(E[i + 1]), int(h[i])] for i in range(len(h))] + [[nm, k, 'over', '', ov]]
    w = csv.writer(open(out + '/segment_hist.csv', 'w')); w.writerow(['detector', 'crossing', 'lo_ns', 'hi_ns', 'segments']); w.writerows(rr); print('END ok')
