"""Deep check: shared functions (independent code). Loads the per-file tables, builds method B, matching helpers."""
import glob, os, csv, numpy as np
P = os.path.dirname(os.path.abspath(__file__)) + '/../out/perfile/'
CUTS = '/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/cuts_T_f0.99_all.csv'
PTB = ['3-4', '4-5', '5-10', '10-200', '>200']; REG = ['barrel', 'overlap', 'endcap']
def ptbin(pt): return np.select([pt < 4, pt < 5, pt < 10, pt < 200], [0, 1, 2, 3], 4)
def region(eta): return np.select([np.abs(eta) < 0.83, np.abs(eta) < 1.24], [0, 1], 2)
def load_cuts():
    C = np.full((5, 3, 8, 2), np.nan)
    for r in csv.DictReader(open(CUTS)):
        C[PTB.index(r['ptbin']), REG.index(r['region']), (int(r['det']) - 1) * 4 + int(r['st']) - 1] = [float(r['Cs'] or 'nan'), float(r['Ct'] or 'nan')]
    return C
def load_all(labels=None):
    out = []
    for f in sorted(glob.glob(P + '*.npz')):
        lab = os.path.basename(f).split('__')[0]
        if labels and lab not in labels: continue
        d = dict(np.load(f)); d['label'] = lab; d['file'] = f; out.append(d)
    return out
def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
def min_dr(ev1, eta1, phi1, ev2, eta2, phi2, nev):
    """for each object 1: min dR to any object 2 in the same event (inf if none), and its index"""
    r = np.full(len(ev1), np.inf); idx = np.full(len(ev1), -1)
    o2 = np.argsort(ev2, kind='stable'); e2 = ev2[o2]; lo = np.searchsorted(e2, np.arange(nev)); hi = np.searchsorted(e2, np.arange(nev), side='right')
    for i in range(len(ev1)):
        j = o2[lo[ev1[i]]:hi[ev1[i]]]
        if len(j):
            dr = np.hypot(eta1[i] - eta2[j], dphi(phi1[i], phi2[j])); k = np.argmin(dr); r[i] = dr[k]; idx[i] = j[k]
    return r, idx
def seg_base(d, C, dxmax=50.):
    """segment passes the pull cut table (x, and y where the segment measures y). Returns mask and helper arrays."""
    t = d['seg_trk']; pt = d['trk_pt'][t]; b = ptbin(pt); r = region(d['trk_eta'][t]); si = (d['seg_det'] - 1) * 4 + d['seg_st'] - 1
    px = np.abs(d['seg_pullx']); py = np.abs(d['seg_pully'])
    my = (d['seg_det'] == 2) | (d['seg_haszed'] == 1); xd = (d['seg_det'] == 2) | (d['seg_hasphi'] == 1)
    c = C[b, r, si]
    ok = (np.abs(d['seg_dx']) < dxmax) & (px < 998) & (px < c[:, 0]) & (~my | np.isnan(c[:, 1]) | ((py < 998) & (py < c[:, 1])))
    with np.errstate(all='ignore'):
        ax = np.abs(d['seg_dxdz'] - d['seg_ch_dxdz']) / np.hypot(d['seg_dxdzerr'], d['seg_ch_dxdzerr'])
        ay = np.abs(d['seg_dydz'] - d['seg_ch_dydz']) / np.hypot(d['seg_dydzerr'], d['seg_ch_dydzerr'])
    ax = np.where(xd, ax, 0.); ay = np.where(my, ay, 0.)
    return dict(ok=ok, t=t, b=b, r=r, si=si, px=px, ax=ax, ay=ay, my=my, xd=xd)
def true_sel(d, ptmin=3.0): return (d['tp_pt'] > ptmin) & (np.abs(d['tp_eta']) < 2.4) & (np.hypot(d['tp_vx'], d['tp_vy']) < 1.0)
def derive_dir(D, C, q=0.98, parity=0, nmin=200):
    """direction thresholds: q quantile of |direction residual|/error of the best own segment (smallest |pull x|, base cuts passed)
    per track and station, prompt signal muon tracks (pt > 3), events with evt%2 == parity (None: all), all non-MinBias samples."""
    E = []
    for d in D:
        if d['label'] == 'MinBias': continue
        s = seg_base(d, C); t = s['t']; ttp = d['trk_tp'][t]
        off = np.concatenate([[0], np.cumsum(np.bincount(d['tp_ev'], minlength=len(d['evt'])))])[:-1]
        sel = true_sel(d); prompt = np.zeros(len(t), bool); k = ttp >= 0
        prompt[k] = sel[off[d['trk_ev'][t[k]]] + ttp[k]]
        par = np.ones(len(t), bool) if parity is None else (d['evt'][d['trk_ev'][t]] % 2 == parity)
        m = s['ok'] & (d['trk_pt'][t] > 3) & prompt & (d['seg_tp'] == ttp) & k & par
        ix = np.where(m)[0]; ix = ix[np.lexsort((s['px'][ix], s['si'][ix], t[ix]))]
        _, u = np.unique(t[ix] * 8 + s['si'][ix], return_index=True); ix = ix[u]
        E.append(np.c_[s['b'][ix], s['r'][ix], s['si'][ix], s['ax'][ix], s['ay'][ix], s['my'][ix]])
    E = np.concatenate(E); W = np.full((5, 3, 8, 2), np.inf); src = np.zeros((5, 3, 8, 2), int)
    for b in range(5):
        for r in range(3):
            for s in range(8):
                for v in (0, 1):
                    z = E[(E[:, 2] == s) & np.isfinite(E[:, 3 + v]) & ((v == 0) | (E[:, 5] == 1))]
                    for lev, h in enumerate([z[(z[:, 0] == b) & (z[:, 1] == r)], z[z[:, 0] == b], z]):
                        if len(h) >= nmin: break
                    src[b, r, s, v] = lev if len(h) >= nmin else 3
                    if len(h): W[b, r, s, v] = np.quantile(h[:, 3 + v], q)
    return W, src, len(E)
def nstations(d, C, W=None, dxmax=50.):
    """number of DT/CSC stations (of 8) with a segment passing pull (and direction if W) per kept track"""
    s = seg_base(d, C, dxmax); ok = s['ok'].copy()
    if W is not None:
        w = W[s['b'], s['r'], s['si']]; ok &= (s['ax'] <= w[:, 0]) & (s['ay'] <= w[:, 1])
    return np.bincount(np.unique(s['t'][ok] * 8 + s['si'][ok]) // 8, minlength=len(d['trk_pt']))
