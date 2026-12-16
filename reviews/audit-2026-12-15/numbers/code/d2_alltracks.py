#!/usr/bin/env python3
"""Audit item d, extra: light matching (their pilot3 tables, my application code) on ALL tracks pT > 3 of
(1) the 3 ntuple files of the timing job (module log says: tracks 24527, segments 37224, pairs 853932, found 647),
(2) the pilot MinBias ntuple probe-v14-pilot/prod-mb.root, odd events (README: 20 full, 26 formula in 50 events).
usage: d2_alltracks.py"""
import sys, os, numpy as np, uproot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_light as L
A, B, S = L.TABLES['theirs']; G = L.G


def run(path, odd_only):
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_dz', 'io_ch_trk', 'io_ch_id', 'io_seg_ch', 'io_seg_dx', 'io_seg_pullx',
          'io_seg_pully', 'io_seg_haszed', 'ms_id', 'ms_x', 'ms_y', 'ms_xerr', 'ms_yerr', 'ms_haszed', 'ms_hasphi']
    a = uproot.open(path)['probe/t'].arrays(br)
    T = dict(events=0, tracks=0, segments=0, pairs_all=0, pairs_used=0, light=0, full50=0, both=0)
    for e in a:
        if odd_only and int(e.evt) % 2 == 0: continue
        pt = np.asarray(e.trk_pt, float); eta = np.asarray(e.trk_eta, float); phi = np.asarray(e.trk_phi, float)
        q = np.asarray(e.trk_q, float); dz = np.asarray(e.trk_dz, float); nt = len(pt)
        cb = np.digitize(pt, [4, 5, 10, 200]); cr = np.digitize(np.abs(eta), [0.83, 1.24])
        ch = np.asarray(e.io_seg_ch, int); t = np.asarray(e.io_ch_trk, int)[ch]
        g, ok = L.gidx(np.asarray(e.io_ch_id, np.int64)[ch]); s = L.ST8[g]
        px = np.abs(np.asarray(e.io_seg_pullx, float)); py = np.abs(np.asarray(e.io_seg_pully, float))
        my = (s >= 4) | (np.asarray(e.io_seg_haszed, int) == 1); c = L.C[cb[t], cr[t], s]
        k = ok & (pt[t] > 3) & (px < c[:, 0]) & (~my | (py < c[:, 1])) & (np.abs(np.asarray(e.io_seg_dx, float)) < 50)
        nfull = np.zeros(nt, int)
        for a_, b_ in set(zip(t[k], s[k])): nfull[a_] += 1
        mid, mok = L.gidx(np.asarray(e.ms_id, np.int64))
        mx = np.asarray(e.ms_x, float); my_ = np.asarray(e.ms_y, float); mxe = np.asarray(e.ms_xerr, float); mye = np.asarray(e.ms_yerr, float)
        mhz = np.asarray(e.ms_haszed, int) == 1; mhp = np.asarray(e.ms_hasphi, int) == 1; ms = L.ST8[mid]; mt = L.TAB[mid]
        hl = G.hlen.values[mid]; hb = G.hwbot.values[mid]; ht = G.hwtop.values[mid]; measy = (ms >= 4) | mhz
        T['events'] += 1; T['segments'] += len(mid)
        for kt in np.flatnonzero(pt > 3):
            u = 1 / pt[kt]; eb = min(int(abs(eta[kt]) / 0.05), L.NE - 1)
            aa = A[mt, eb]; bb = B[mt, eb]; ss = S[mt, eb]; okm = mok & mhp & np.isfinite(aa[:, 0])
            ph = phi[kt] + q[kt] * (aa[:, 0] * u + aa[:, 1] * u**2 + aa[:, 2] * u**3); tl = np.sinh(eta[kt]) * (1 + bb[:, 0] + bb[:, 1] * u**2 + bb[:, 2] * u**3)
            d = np.c_[np.cos(ph), np.sin(ph), tl]; w = L.POS[mid] - np.array([0, 0, dz[kt]])
            with np.errstate(all='ignore'):
                lam = (L.AZ[mid] * w).sum(1) / (L.AZ[mid] * d).sum(1)
                v = d * lam[:, None] - w; x = (L.AX[mid] * v).sum(1); y = (L.AY[mid] * v).sum(1)
                hw = hb + (ht - hb) * np.clip((y + hl) / (2 * hl), 0, 1)
                cc = L.C[cb[kt], cr[kt], ms]; dx = mx - x; dy = my_ - y
                p = okm & (lam > 0) & (np.abs(x) < hw + 5) & (np.abs(y) < hl + 5) & (np.abs(dx) < 50) \
                    & (dx**2 < cc[:, 0]**2 * (ss[:, 0] + ss[:, 1] * u * u + mxe**2)) & (~measy | (dy**2 < cc[:, 1]**2 * (ss[:, 2] + ss[:, 3] * u * u + mye**2)))
            fl = len(set(ms[p])) >= 2; ff = nfull[kt] >= 2
            T['tracks'] += 1; T['pairs_all'] += len(mid); T['pairs_used'] += int(okm.sum()); T['light'] += fl; T['full50'] += ff; T['both'] += fl and ff
    return T


P = '/ceph/users/yagil/muhlt/probe-v14-prod-v1/RelValBsToMuMu_14TeV/'
tot = None
for f in ('00916ac8-620f-4370-8ab7-ce7fa6aae2a3', '01be2cce-a64f-4fb8-b8a8-2afccad24c73', '04ab7075-1035-46b1-8cc6-9ef4d90d2ec1'):
    r = run(P + f + '.root', False); print(f, r, flush=True)
    tot = r if tot is None else {k: tot[k] + r[k] for k in r}
print('timing files, all events', tot)
print('pilot MinBias, odd events', run('/ceph/users/yagil/muhlt/probe-v14-pilot/prod-mb.root', True))
