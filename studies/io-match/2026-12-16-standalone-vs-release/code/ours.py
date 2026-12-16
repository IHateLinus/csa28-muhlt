"""Our light standalone muon, true muons, L1 and the stored release standalone, odd events, one npz per ntuple file. NOT CHECKED. usage: ours.py <outdir> <processes>
Standalone exactly as 2026-12-15-light-standalone-build (constants.npz), candidates and their segments with time_cut.candidates. Form 'all' = all segments, 'free' = segments no
matched track has claimed (own matching of the final table, as in time_cut.py). No cut is applied here, pT and time are stored.
For every true muon (prompt, pT > 3, |eta| < 2.4, made within 1 cm) the steps of the form 'all' are followed:
 segments OF the muon = ms_ rows linked to it by io_seg_tp (half of the hits or more are its own). Where the link is missing (no track near), tp_nolink is set by the reader.
 stations = stations (ME1/1 and ME1 one station) with a usable segment (phi measured) of the muon.
 pairs = its segment pairs in different stations: table cell there and pair type used, all six windows, chi2, and k of each pair."""
import sys, os, numpy as np, uproot, awkward as ak
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../2026-12-15-standalone-time-cut/code')
import time_cut as tc; from time_cut import m, own, T, TO, SC, DC
OFF = (-0.174, -0.014)                                           # CSC, DT, window.csv of the time cut study, set on even events
flat, num = m.flat, m.num
EX = ('run lumi tp_q tp_motherId tp_trk tp_ndt tp_ncsc tp_nrpc tp_ngem tp_nst_dt tp_nst_csc tp_nst_rpc tp_nst_gem l1tkfix_pt l1tkfix_eta l1tkfix_phi l1tkfix_nst l1tk_pt l1tk_eta l1tk_phi l2_pt l2_eta l2_phi l2_q l2_nhits '
      'io_ch_trk io_ch_id io_ch_x io_seg_ch io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed io_seg_tp ms_nhitphi tp_trk').split()
BR = sorted(set(tc.BR) | set(m.BR) | set(EX))


def one(job):
    lab, p, out = job; a = uproot.open(p)['probe/t'].arrays(BR, cut='evt%2==1'); n = len(a); rep = lambda x: np.repeat(np.arange(n), num(x))
    S = m.segments(a); q = own.pairs(a, TO); k = own.passes(q, SC, DC); matched = own.nst(own.mask(q, k)) >= 2; used = np.zeros(len(S['ev']), bool); used[q['m'][k & matched[q['t']]]] = True
    _, tp, _, _ = m.track_segments(a); tm = flat(a.ms_time); dt = S['st'] < 4; good = ~dt | ((tm > -998) & (tm != 0)); t = np.where(good, tm - np.where(dt, OFF[1], OFF[0]), np.nan); r = {}
    for form in ('all', 'free'):
        c, seg, ci = tc.candidates(S, np.where(S['ok'] & ~(used & (form == 'free')))[0]); f = dict(x=np.c_[c[:, 0], c[:, 0]], seg=np.c_[ci, dt[seg], t[seg]][good[seg]])
        r['c_' + form] = np.c_[c, tc.ctime(f, (0., 0.))]; r['cs_' + form] = np.c_[ci, seg]          # event, k, sk, chi2, eta, phi, nst, nseg, st_a, st_b, time
    sid = np.where(S['st'] == 4, 5, S['st'])
    r['seg'] = np.c_[S['ev'], S['st'], S['phi'], S['eta'], S['b'], S['hz'], S['ok'], S['nhit'], t, tp, used, flat(a.ms_id, np.int64), flat(a.ms_x), flat(a.ms_y), flat(a.ms_hasphi, int)]
    P_ = lambda pre, v: np.c_[tuple([rep(a[pre + '_pt'])] + [flat(a[pre + '_' + x]) for x in v.split()])]
    MU = P_('tp', 'pt eta phi q vx vy trk ndt ncsc nrpc ngem nst_dt nst_csc nst_rpc nst_gem'); pr = (MU[:, 1] > 3) & (np.abs(MU[:, 2]) < 2.4) & (np.hypot(MU[:, 5], MU[:, 6]) < 1)
    r['mu'] = np.c_[MU, np.arange(len(MU))][pr]; r['tin0'] = MU[:, [0, 1, 2, 3]]; r['pu'] = P_('pumu', 'pt eta phi bx'); r['fix'] = P_('l1tkfix', 'pt eta phi nst'); r['rel'] = P_('l1tk', 'pt eta phi'); r['l2s'] = P_('l2', 'pt eta phi q nhits')
    r['trk'] = np.c_[P_('trk', 'pt eta phi'), matched]
    # pairs of the segments of each true muon
    idx = np.where(S['ok'] & (tp >= 0))[0]; i, j = [], []
    if len(idx):
        o = idx[np.argsort(tp[idx], kind='stable')]; g = np.split(o, np.where(np.diff(tp[o]))[0] + 1)
        for z in g:
            for u in z:
                for v in z:
                    if S['st'][u] < S['st'][v] and sid[u] != sid[v]: i.append(u); j.append(v)
    i, j = np.array(i, int), np.array(j, int); R = np.zeros((0, 21))
    if len(i):
        P, e, eta, y, w, D = m.pair_values(S, i, j); cell = np.isfinite(T['A'][P, e, 0, 0]); W = T['W'][P, e]; kk = np.full(len(i), np.nan); sk = kk.copy(); chi2 = kk.copy()
        kk[cell], sk[cell], chi2[cell] = m.curvature(y[cell], D[cell], T, P[cell], e[cell]); eb = np.minimum((np.abs(eta) / .1).astype(int), m.NETA - 1); s = S['st'][i]; u = np.abs(np.nan_to_num(kk))
        g0 = T['g'][s, eb]; ph = m.wrap(S['phi'][i] - np.sign(np.nan_to_num(kk)) * (m.cubic(u) * np.nan_to_num(g0)).sum(1))
        R = np.c_[tp[i], i, j, S['st'][i], S['st'][j], e, cell, T['use'][P], kk, sk, chi2, eta, ph, np.isfinite(g0[:, 0]), np.where(W > 0, np.abs(w) / np.where(W > 0, W, 1), np.where(w == 0, 0, np.inf)), T['N'][P, e]]
    r['pair'] = R                                                        # tp, i, j, st_i, st_j, cell, has table, type used, k, sk, chi2, eta, phi, has g, |y|/window x6, muons in cell
    r['ev'] = np.c_[flat(a.run[:, None], np.int64) if a.run.ndim > 1 else ak.to_numpy(a.run).astype(np.int64), ak.to_numpy(a.lumi).astype(np.int64), ak.to_numpy(a.evt).astype(np.int64)]
    np.savez_compressed(f'{out}/{lab}__{os.path.basename(p)[:-5]}.npz', **r); return lab, n


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); J = [(l, p.replace('probe-v14-prod-v1', 'probe-v15-prod-v1'), out) for l, p in own.files() if l in ('BsToMuMu', 'ZMM', 'MinBias')]
    with Pool(int(sys.argv[2])) as P: Q = P.map(one, J, chunksize=1)
    for l in ('BsToMuMu', 'ZMM', 'MinBias'): print(l, sum(x == l for x, _ in Q), 'files', sum(n for x, n in Q if x == l), 'odd events')
    print('END ok')
