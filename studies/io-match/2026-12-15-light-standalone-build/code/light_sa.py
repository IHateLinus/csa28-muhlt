"""Light standalone muon from DT and CSC segments alone (15 Dec 2026). NOT CHECKED.
Uses no track and no L1. Truth is used only to make the table (even events) and to count (odd events).

Segment: station, phi, eta, b = phi(direction) - phi(position), t = slope in r-z minus the slope that points to the beam line.
  In the endcap b uses the radial slope of the position, because the radial slope of a CSC segment is poorly measured.
  DT without z view: eta of the chamber centre, t not used. DT without phi view: not used.
Pair of segments in different stations (a inside, b outside), table cell = station pair and |eta| bin of 0.1:
  y = (b_a, b_b, phi_b - phi_a) = a1 k + a2 k|k| + a3 k^3 with k = q/pT (3 tabulated a per component)
  k = least-squares value of the three numbers, 4 fixed iterations, no stepping. Covariance = errors stored with the segments + FLOOR + C1/pT^2. chi2 (2 d.o.f.) = consistency.
Windows on |y|, |eta_b - eta_a|, |t| hold 99.5% of the true muons above 3 GeV per cell and variable (even events). chi2 < 10 (even events).
  A pair type that cannot measure pT (spread of 1/pT above 100%, this is ME3-ME4) is not used.
Candidate: all pairs that share segments. pT, charge from its pair with the smallest expected error on k.
  phi at the beam line = phi_a - g(k), g tabulated per station and |eta| bin. eta = eta of the inner segment.
(the counts of the README come from count.py)
steps: light_sa.py fit <list> <constants.npz> | run <list> <constants.npz> <cands.npz>   (list: label path)"""
import sys, csv, os, itertools, uproot, numpy as np, awkward as ak
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H = os.path.dirname(os.path.abspath(__file__))
LAB = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000', 'MinBias']
ST = ['MB1', 'MB2', 'MB3', 'MB4', 'ME1/1', 'ME1', 'ME2', 'ME3', 'ME4']       # inside to outside
PAIRS = [p for p in itertools.combinations(range(9), 2) if p != (4, 5)]       # ME1/1 and ME1 are one station
CHI2 = 10.                                                                     # cut on chi2, chosen on even events
PID = np.full((9, 9), -1); NETA, WQ, MINMU = 25, 99.5, 40    # |eta| bins, window quantile in %, true muons needed per cell
for i, (a, b) in enumerate(PAIRS): PID[a, b] = i
G = np.genfromtxt(H + '/../../2026-12-15-light-match/out/chambers.csv', delimiter=',', names=True, dtype=None, encoding=None)
G = G[np.argsort(G['id'])]; GID = G['id'].astype(np.int64); POS = np.c_[G['px'], G['py'], G['pz']]
ROT = np.stack([np.c_[G[a + 'x'], G[a + 'y'], G[a + 'z']] for a in 'xyz'], 1)
GST = np.where(G['det'] == 1, G['st'] - 1, np.where((G['st'] == 1) & ((G['ring'] == 1) | (G['ring'] == 4)), 4, G['st'] + 4))
BR = ('evt trk_pt trk_eta tp_pt tp_eta tp_phi tp_q tp_vx tp_vy tp_trk pumu_pt pumu_eta pumu_phi pumu_q pumu_r pumu_bx io_ch_trk io_ch_id io_ch_x '
      'io_seg_ch io_seg_dx io_seg_pullx io_seg_pully io_seg_haszed io_seg_tp ms_id ms_x ms_y ms_dxdz ms_dydz ms_dxdzerr ms_xerr ms_hasphi ms_haszed ms_nhit').split()
flat = lambda x, t=float: ak.to_numpy(ak.flatten(x)).astype(t)
num = lambda x: ak.to_numpy(ak.num(x))
start = lambda x: np.concatenate([[0], np.cumsum(num(x))[:-1]]).astype(int)
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi


def chamber(i):
    g = np.minimum(np.searchsorted(GID, i), len(GID) - 1)
    return g, GID[g] == i


def segments(a):
    """all segments of the events of one file with global quantities"""
    g, ok = chamber(flat(a.ms_id, np.int64)); st = GST[g]; dt = st < 4
    hz = ~dt | (flat(a.ms_haszed, int) == 1)
    X = np.einsum('nji,nj->ni', ROT[g], np.c_[flat(a.ms_x), np.where(hz, flat(a.ms_y), 0), np.zeros(len(g))]) + POS[g]
    V = np.einsum('nji,nj->ni', ROT[g], np.c_[flat(a.ms_dxdz), np.where(hz, flat(a.ms_dydz), 0), np.ones(len(g))])
    V *= np.sign((V * X).sum(1))[:, None]
    r = np.hypot(X[:, 0], X[:, 1]); phi = np.arctan2(X[:, 1], X[:, 0]); z = X[:, 2]
    vr = V[:, 0] * np.cos(phi) + V[:, 1] * np.sin(phi); vp = -V[:, 0] * np.sin(phi) + V[:, 1] * np.cos(phi); vz = np.abs(V[:, 2])
    with np.errstate(all='ignore'):
        b = np.where(dt, np.arctan2(vp, vr), np.arctan(vp / vz * np.abs(z) / r)); t = np.where(dt, V[:, 2] / vr - z / r, vr / vz - r / np.abs(z))
    eb = flat(a.ms_dxdzerr) * np.where(dt, np.cos(b)**2, np.abs(z) / r)
    return dict(eb=np.minimum(eb, 1), ep=flat(a.ms_xerr) / r, ev=np.repeat(np.arange(len(a)), num(a.ms_id)), st=st, phi=phi, eta=np.arcsinh(z / r), b=b, t=t, hz=hz, nhit=flat(a.ms_nhit, int),
                ok=ok & (flat(a.ms_hasphi, int) == 1) & np.isfinite(b))


# cuts of the existing matching of global tracks to segments (release propagation, pull cut f = 0.99, at least 2 stations)
FLOOR = np.array([1.5e-3, 1.5e-3, 1e-3])                                        # rad, added to the stored errors of b_a, b_b, dphi
PB = ['3-4', '4-5', '5-10', '10-200']; RG = ['barrel', 'overlap', 'endcap']; CUT = np.zeros((5, 3, 8, 2))
for r in csv.DictReader(open('/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv')):
    CUT[PB.index(r['ptbin']) if r['ptbin'] in PB else 4, RG.index(r['region']), (int(r['det']) - 1) * 4 + int(r['st']) - 1] = [float(r['Cs']), float(r['Ct'])]
region = lambda eta: np.select([np.abs(eta) < .83, np.abs(eta) < 1.24], [0, 1], 2)


def track_segments(a):
    """link of the stored track-segment matches to the ms_ list: segment used by a matched track, true muon of the segment, matched tracks"""
    n = len(a); ev = np.repeat(np.arange(n), num(a.io_seg_dx)); c = start(a.io_ch_id)[ev] + flat(a.io_seg_ch, int)
    cid = flat(a.io_ch_id, np.int64)[c]; g, ok = chamber(cid); x = flat(a.io_ch_x)[c] + flat(a.io_seg_dx); t = start(a.trk_pt)[ev] + flat(a.io_ch_trk, int)[c]
    s = ((G['det'] - 1) * 4 + G['st'] - 1)[g].astype(int); pt = flat(a.trk_pt)
    cut = CUT[np.select([pt < 4, pt < 5, pt < 10, pt < 200], [0, 1, 2, 3], 4)[t], region(flat(a.trk_eta))[t], s]
    good = ok & (pt[t] > 3) & (np.abs(flat(a.io_seg_dx)) < 50) & (np.abs(flat(a.io_seg_pullx)) < cut[:, 0]) & (((s < 4) & (flat(a.io_seg_haszed, int) == 0)) | (np.abs(flat(a.io_seg_pully)) < cut[:, 1]))
    matched = np.bincount(np.unique(t[good] * 8 + s[good]) // 8, minlength=len(pt)) >= 2
    # ms_ row with the same event, chamber and x
    mid = flat(a.ms_id, np.int64); mev = np.repeat(np.arange(n), num(a.ms_id)); mx = flat(a.ms_x)
    key = lambda e, i, x: e * 1e7 + np.searchsorted(GID, i) * 1e3 + x + 500
    k = key(mev, mid, mx); o = np.argsort(k); q = key(ev, cid, x); j = np.clip(np.searchsorted(k[o], q), 1, len(o) - 1)
    j = np.where(np.abs(k[o][j] - q) < np.abs(k[o][j - 1] - q), j, j - 1); row = o[j]; linked = ok & (np.abs(k[row] - q) < .01)
    used = np.zeros(len(mid), bool); used[row[linked & good & matched[t]]] = True
    tp = np.full(len(mid), -1); h = linked & (flat(a.io_seg_tp, int) >= 0); tp[row[h]] = start(a.tp_pt)[ev[h]] + flat(a.io_seg_tp, int)[h]
    return used, tp, matched, (int(linked.sum()), int(ok.sum()))


def same_event_pairs(S, idx):
    """all pairs i, j of the rows idx in the same event with station(i) < station(j), allowed pairs only"""
    idx = idx[np.argsort(S['ev'][idx], kind='stable')]; e = S['ev'][idx]; first = np.searchsorted(e, e, 'left'); n = np.searchsorted(e, e, 'right') - first
    i = np.repeat(np.arange(len(idx)), n); j = np.repeat(first, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    i, j = idx[i], idx[j]; k = PID[S['st'][i], S['st'][j]] >= 0
    return i[k], j[k]


def pair_values(S, i, j):
    eta = np.where(S['hz'][i] | ~S['hz'][j], S['eta'][i], S['eta'][j]); both = S['hz'][i] & S['hz'][j]
    y = np.c_[S['b'][i], S['b'][j], wrap(S['phi'][j] - S['phi'][i])]
    w = np.c_[y, np.where(both, S['eta'][j] - S['eta'][i], 0), np.where(S['hz'][i], S['t'][i], 0), np.where(S['hz'][j], S['t'][j], 0)]
    D = np.c_[S['eb'][i], S['eb'][j], np.hypot(S['ep'][i], S['ep'][j])]**2 + FLOOR**2                            # measured variances
    return PID[S['st'][i], S['st'][j]], np.minimum((np.abs(eta) / .1).astype(int), NETA - 1), eta, y, w, D


def curvature(y, D, T, p, e):
    """k = q/pT, its expected error and the chi2 of the pairs"""
    A, C0, C1 = T['A'][p, e], D[:, :, None] * np.eye(3), T['C1'][p, e]; k = np.zeros(len(y)); u = np.full(len(y), .15)
    for it in range(5):
        W = np.linalg.inv(C0 + C1 * (u * u)[:, None, None]); ak_ = np.abs(k)
        F = A[:, :, 0] * k[:, None] + A[:, :, 1] * (k * ak_)[:, None] + A[:, :, 2] * (k**3)[:, None]
        J = A[:, :, 0] + 2 * A[:, :, 1] * ak_[:, None] + 3 * A[:, :, 2] * (k * k)[:, None]; r = y - F
        JW = np.einsum('ni,nij->nj', J, W); I = (JW * J).sum(1); chi2 = np.einsum('ni,nij,nj->n', r, W, r)
        if it < 4: k = np.clip(k + (JW * r).sum(1) / I, -.5, .5); u = np.abs(k)
    return k, 1 / np.sqrt(I), chi2


cubic = lambda u: np.c_[u, u**2, u**3]


def robust_cubic(u, v):
    w = 1 / np.maximum(u, .02); h = np.ones(len(u), bool)
    for _ in range(3):
        c = np.linalg.lstsq(cubic(u[h]) * w[h, None], v[h] * w[h], rcond=None)[0]; r = (v - cubic(u) @ c) * w; h = np.abs(r) < 4 * 1.48 * np.median(np.abs(r)) + 1e-9
    return c, h


def read(p): return uproot.open(p)['probe/t'].arrays(BR)


def fit(lst, out):
    rows = []; g = []; link = np.zeros(2, int)
    for l in open(lst):
        lab, p = l.split()[:2]
        if lab == 'MinBias': continue
        a = read(p); S = segments(a); used, tp, _, n = track_segments(a); link += n; even = ak.to_numpy(a.evt) % 2 == 0
        tpt, teta, tphi, q = [flat(a['tp_' + x]) for x in ('pt', 'eta', 'phi', 'q')]; prompt = (tpt > 2.5) & (np.abs(teta) < 2.4) & (np.hypot(flat(a.tp_vx), flat(a.tp_vy)) < 1)
        k = np.where(S['ok'] & (tp >= 0) & even[S['ev']])[0]; k = k[prompt[tp[k]]]; o = np.lexsort((-S['nhit'][k], S['st'][k], tp[k])); k = k[o]
        k = k[np.unique(tp[k] * 9 + S['st'][k], return_index=True)[1]]                                             # most hits per station
        i, j = same_event_pairs(S, k); s = tp[i] == tp[j]; i, j = i[s], j[s]; P, e, eta, y, w, D = pair_values(S, i, j); t = tp[i]
        rows.append(np.c_[P, e, 1 / tpt[t], q[t], y * q[t, None], np.abs(w), np.full(len(t), LAB.index(lab)), D])
        t = tp[k]; g.append(np.c_[S['st'][k], np.minimum((np.abs(S['eta'][k]) / .1).astype(int), NETA - 1), 1 / tpt[t], q[t] * wrap(S['phi'][k] - tphi[t])])
    R = np.concatenate(rows); g = np.concatenate(g); print('DT and CSC matches of the tracks found in the ms_ list: %d of %d' % tuple(link)); print('true pairs, even events', len(R))
    nP = len(PAIRS); T = dict(A=np.full((nP, NETA, 3, 3), np.nan), C1=np.full((nP, NETA, 3, 3), np.nan), W=np.zeros((nP, NETA, 6)), N=np.zeros((nP, NETA)), g=np.full((9, NETA, 3), np.nan), use=np.ones(nP, bool))
    for p in range(nP):
        inp = R[:, 0] == p; res = np.full((len(R), 3), np.nan); hc = np.zeros(len(R), bool)
        for e in range(NETA):
            c = np.where(inp & (R[:, 1] == e))[0]; T['N'][p, e] = len(c)
            if len(c) < MINMU: continue
            u = R[c, 2]; h = np.ones(len(c), bool)
            for m in range(3): T['A'][p, e, m], hh = robust_cubic(u, R[c, 4 + m]); h &= hh
            res[c] = R[c, 4:7] - cubic(u) @ T['A'][p, e].T; hc[c] = h
            T['W'][p, e] = np.percentile(R[c][u < 1 / 3][:, 7:13], WQ, axis=0)
        for e in range(NETA):                                                                  # scattering part of the errors: cell and its two neighbours
            if not np.isfinite(T['A'][p, e, 0, 0]): continue
            lo = inp & (np.abs(R[:, 1] - e) <= 1) & hc & (R[:, 2] > .05); v = res[lo] / R[lo, 2:3]
            c = (v.T @ v - np.diag((R[lo, 14:17] / R[lo, 2:3]**2).sum(0))) / max(lo.sum(), 1); val, vec = np.linalg.eigh(c)         # scattering = spread - measured
            T['C1'][p, e] = vec @ np.diag(np.maximum(val, 1e-6)) @ vec.T
    for s in range(9):
        for e in range(NETA):
            z = g[(g[:, 0] == s) & (g[:, 1] == e)]
            if len(z) >= MINMU: T['g'][s, e] = robust_cubic(z[:, 2], z[:, 3])[0]
    P, e = R[:, 0].astype(int), R[:, 1].astype(int); ok = np.isfinite(T['A'][P, e, 0, 0]) & (R[:, 2] < 1 / 3); R, P, e = R[ok], P[ok], e[ok]; k, sk, chi2 = curvature(R[:, 4:7], R[:, 14:17], T, P, e)
    print('pair: true pairs pT>3, cells, bias of 1/pT, spread of 1/pT (5-30 GeV), fraction with chi2 < %g. A pair type with spread above 1 is not used' % CHI2)
    for p in range(nP):
        h = P == p
        if h.sum() < MINMU: continue
        m = h & (R[:, 2] < .2) & (R[:, 2] > 1 / 30)
        q = np.percentile(k[m] / R[m, 2] - 1, [16, 50, 84]) if m.sum() > 5 else [np.nan] * 3
        print('%s-%s %d %d %.3f %.3f %.3f' % (ST[PAIRS[p][0]], ST[PAIRS[p][1]], h.sum(), np.isfinite(T['A'][p, :, 0, 0]).sum(), q[1], (q[2] - q[0]) / 2, (chi2[h] < CHI2).mean())); T['use'][p] = (q[2] - q[0]) / 2 < 1
    np.savez(out, **T)
    w = csv.writer(open(out.replace('.npz', '.csv'), 'w')); w.writerow(['inside', 'outside', 'abs_eta_low', 'used', 'true_muons'] + [f'a{n+1}_{m}' for m in ('ba', 'bb', 'dphi') for n in range(3)] + [f'window_{m}' for m in ('ba', 'bb', 'dphi', 'deta', 'ta', 'tb')] + [f'C1_{m}{n}' for m in range(3) for n in range(3)])
    for p, e in zip(*np.where(np.isfinite(T['A'][:, :, 0, 0]))): w.writerow([ST[PAIRS[p][0]], ST[PAIRS[p][1]], round(e * .1, 1), int(T['use'][p]), int(T['N'][p, e])] + ['%.4g' % x for x in np.r_[T['A'][p, e].ravel(), T['W'][p, e], T['C1'][p, e].ravel()]])


def build(S, idx, T):
    """candidates from the segments idx. returns per candidate: event, k, error, chi2, eta, phi at beam line, stations, segments, first station; and pair counts"""
    i, j = same_event_pairs(S, idx); n0 = len(i); P, e, eta, y, w, D = pair_values(S, i, j)
    h = (np.abs(w) <= T['W'][P, e]).all(1) & np.isfinite(T['A'][P, e, 0, 0]); i, j, P, e, eta, y, D = [x[h] for x in (i, j, P, e, eta, y, D)]; n1 = len(i)
    k, sk, chi2 = curvature(y, D, T, P, e); h = (chi2 < CHI2) & T['use'][P]; i, j, P, e, eta, k, sk, chi2 = [x[h] for x in (i, j, P, e, eta, k, sk, chi2)]
    n = len(S['ev']); lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)), directed=False)[1]; c = lab[i]
    o = np.lexsort((sk, c)); _, f = np.unique(c[o], return_index=True); b = o[f]                                    # best pair of each candidate
    seg = np.unique(np.r_[i, j]); sid = np.where(S['st'] == 4, 5, S['st']); nseg = np.bincount(lab[seg], minlength=n)[c[b]]
    nst = np.bincount(np.unique(lab[seg] * 9 + sid[seg]) // 9, minlength=n)[c[b]]; s = S['st'][i[b]]; u = np.abs(k[b])
    eb = np.minimum((np.abs(eta[b]) / .1).astype(int), NETA - 1); phi0 = wrap(S['phi'][i[b]] - np.sign(k[b]) * (cubic(u) * np.nan_to_num(T['g'][s, eb])).sum(1))
    return np.c_[S['ev'][i[b]], k[b], sk[b], chi2[b], eta[b], phi0, nst, nseg, s, S['st'][j[b]]], (n0, n1, len(i), len(b))


def run(lst, cons, out):
    """both forms: 0 = all segments, 1 = segments not used by a matched global track. events of both halves are stored with their parity"""
    T = dict(np.load(cons)); C = []; M = []; E = []; ne = 0
    for l in open(lst):
        lab, p = l.split()[:2]; L = LAB.index(lab); a = read(p); n = len(a); S = segments(a); used, _, matched, link = track_segments(a); par = ak.to_numpy(a.evt) % 2
        cnt = []
        for form in (0, 1):
            c, m = build(S, np.where(S['ok'] & ~(used & (form == 1)))[0], T); cnt += m; ev = c[:, 0].astype(int); c[:, 0] += ne; C.append(np.c_[c, par[ev], np.full(len(c), L), np.full(len(c), form)])
        to = start(a.trk_pt); ev = np.repeat(np.arange(n), num(a.tp_pt)); tk = flat(a.tp_trk, int); at = np.where(tk >= 0, to[ev] + tk, 0); pt = flat(a.trk_pt)
        M.append(np.c_[ev + ne, flat(a.tp_pt), flat(a.tp_eta), flat(a.tp_phi), flat(a.tp_q), np.hypot(flat(a.tp_vx), flat(a.tp_vy)), np.where(tk >= 0, pt[at], -1), (tk >= 0) & matched[at], par[ev], np.full(len(ev), L), np.ones(len(ev)), np.zeros(len(ev))])
        bx = flat(a.pumu_bx, int); h = (flat(a.pumu_pt) > 1) | (bx == 0); ev = np.repeat(np.arange(n), num(a.pumu_pt))[h]
        M.append(np.c_[ev + ne, *[flat(a['pumu_' + x])[h] for x in ('pt', 'eta', 'phi', 'q', 'r')], np.full((h.sum(), 2), -1), par[ev], np.full(len(ev), L), np.zeros(len(ev)), bx[h]])
        E.append([L, (par == 0).sum(), (par == 1).sum(), len(S['ev']), S['ok'].sum(), (S['ok'] & used).sum(), *cnt, *link]); ne += n
    np.savez(out, cand=np.concatenate(C), mu=np.concatenate(M), files=np.array(E))
    print('done', out, len(E), 'files', ne, 'events')


if __name__ == '__main__': {'fit': fit, 'run': run}[sys.argv[1]](*sys.argv[2:])
