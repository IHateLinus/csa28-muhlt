#!/usr/bin/env python3
"""Audit item d: formula-based light matching on v14 BsToMuMu, own implementation from the header of light_match.py.
Two table sets: 'theirs' = their saved out/pilot3/tables.npz (tests my application of the formula and the counting, not their fit),
'mine' = my own fit on even BsToMuMu events (tests the whole chain, with my own choices where the header is silent).
Full propagation on the same muons = stored io_seg pulls with the same cut table (with and without |dx| < 50 cm).
usage: d_light.py <out dir>"""
import sys, os, csv, numpy as np, uproot, awkward as ak, pandas as pd
from multiprocessing import Pool
O = sys.argv[1] if len(sys.argv) > 1 else "out"   # default so the module can be imported
REPO = '/home/users/yagil/csa28/exchange/muhlt'
LM = REPO + '/studies/io-match/2026-12-15-light-match/out'
CUTS = REPO + '/studies/io-match/2026-12-15-pull-direction-scan/recompute-blind/out/cuts_T_f0.99_all.csv'
V14 = '/ceph/users/yagil/muhlt/probe-v14-prod-v1/RelValBsToMuMu_14TeV'
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']; REGS = ['barrel', 'overlap', 'endcap']
C = np.full((5, 3, 8, 2), np.nan)
for r in csv.DictReader(open(CUTS)):
    C[BINS.index(r['ptbin']), REGS.index(r['region']), (int(r['det']) - 1) * 4 + int(r['st']) - 1] = [float(r['Cs']), float(r['Ct'])]
G = pd.read_csv(LM + '/chambers.csv').sort_values('id').reset_index(drop=True)
GID = G.id.values.astype(np.int64)
POS = G[['px', 'py', 'pz']].values
AX = G[['xx', 'xy', 'xz']].values; AY = G[['yx', 'yy', 'yz']].values; AZ = G[['zx', 'zy', 'zz']].values   # local axes in global coordinates
ST8 = ((G.det.values - 1) * 4 + G.st.values - 1).astype(int)
TAB = np.where((ST8 == 4) & ((G.ring.values == 1) | (G.ring.values == 4)), 8, ST8)
NE = 52
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
files = sorted(f for f in os.listdir(V14) if f.endswith('.root') and 'RUN END rc=0' in open(f'{V14}/{f[:-5]}.log').read())


def gidx(ids):
    g = np.searchsorted(GID, ids); g[g >= len(GID)] = 0
    return g, GID[g] == ids


def fitrows(f):
    a = uproot.open(f'{V14}/{f}')['probe/t'].arrays(['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_dz', 'io_ch_trk', 'io_ch_id',
                                                     'io_ch_x', 'io_ch_y', 'io_ch_xerr', 'io_ch_yerr'])
    rows = []
    for e in a:
        if int(e.evt) % 2: continue
        t = np.asarray(e.io_ch_trk, int); pt = np.asarray(e.trk_pt, float)[t]
        g, ok = gidx(np.asarray(e.io_ch_id, np.int64)); ok &= pt > 3
        g = g[ok]; t = t[ok]; pt = pt[ok]
        lx = np.asarray(e.io_ch_x, float)[ok]; ly = np.asarray(e.io_ch_y, float)[ok]
        gp = POS[g] + lx[:, None] * AX[g] + ly[:, None] * AY[g]
        eta = np.asarray(e.trk_eta, float)[t]; rt = np.hypot(gp[:, 0], gp[:, 1])
        dph = np.asarray(e.trk_q, float)[t] * wrap(np.arctan2(gp[:, 1], gp[:, 0]) - np.asarray(e.trk_phi, float)[t])
        rel = (gp[:, 2] - np.asarray(e.trk_dz, float)[t]) / rt / np.sinh(eta) - 1
        rows.append(np.c_[TAB[g], np.abs(eta), dph, rel, 1 / pt, np.asarray(e.io_ch_xerr, float)[ok], np.asarray(e.io_ch_yerr, float)[ok], rt])
    return np.concatenate(rows) if rows else np.zeros((0, 8))


def myfit(X):
    A = np.full((9, NE, 3), np.nan); B = np.zeros((9, NE, 3)); S = np.full((9, NE, 4), np.nan)
    eb = np.minimum((X[:, 1] / 0.05).astype(int), NE - 1)
    for s in range(9):
        for b in range(NE):
            z = X[(X[:, 0] == s) & (eb == b) & np.isfinite(X[:, 2])]
            if len(z) < 30: continue
            u = z[:, 4]; w = 1 / np.maximum(u, 0.02); D = np.c_[u, u**2, u**3]
            keep = np.ones(len(z), bool)
            for it in range(3):
                c = np.linalg.lstsq(D[keep] * w[keep, None], z[keep, 2] * w[keep], rcond=None)[0]
                r = (z[:, 2] - D @ c) * w
                if it < 2: keep = np.abs(r) < 5 * 1.4826 * np.median(np.abs(r[keep])) + 1e-9
            A[s, b] = c
            z = z[keep]; u = u[keep]; D = D[keep]
            k2 = np.isfinite(z[:, 3]) & (np.abs(z[:, 3]) < 0.5) & (b > 1)
            D2 = np.c_[np.ones(len(u)), u**2, u**3]
            if k2.sum() > 30: B[s, b] = np.linalg.lstsq(D2[k2], z[k2, 3], rcond=None)[0]
            fx = (z[:, 2] - D @ A[s, b]) * z[:, 7]                    # cm, at the true transverse radius
            ft = z[:, 3] - D2 @ B[s, b]; ft = np.where(np.isfinite(ft) & (np.abs(ft) < 0.5), ft, 0)
            fy = ft * z[:, 7] * (np.sinh(z[:, 1]) if s < 4 else 1)   # barrel: along z, endcap: radial
            Q = np.c_[np.ones(len(u)), u**2]
            for j, v in ((0, fx), (1, fy)):
                e2 = z[:, 5 + j]**2
                c = np.linalg.lstsq(Q / e2[:, None], (e2 + v**2) / e2, rcond=None)[0]
                S[s, b, 2 * j:2 * j + 2] = np.maximum(c, [np.percentile(e2, 1), 0])
    return A, B, S


def apply(f):
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_dz', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk', 'io_ch_trk', 'io_ch_id',
          'io_seg_ch', 'io_seg_dx', 'io_seg_pullx', 'io_seg_pully', 'io_seg_haszed', 'ms_id', 'ms_x', 'ms_y', 'ms_xerr', 'ms_yerr',
          'ms_haszed', 'ms_hasphi']
    a = uproot.open(f'{V14}/{f}')['probe/t'].arrays(br)
    out = []
    for e in a:
        evt = int(e.evt)
        ppt = np.asarray(e.tp_pt, float); peta = np.asarray(e.tp_eta, float)
        sel = np.flatnonzero((ppt > 3) & (np.abs(peta) < 2.4) & (np.hypot(np.asarray(e.tp_vx, float), np.asarray(e.tp_vy, float)) < 1))
        if not len(sel): continue
        pt = np.asarray(e.trk_pt, float); eta = np.asarray(e.trk_eta, float); phi = np.asarray(e.trk_phi, float)
        q = np.asarray(e.trk_q, float); dz = np.asarray(e.trk_dz, float); nt = len(pt)
        cb = np.digitize(pt, [4, 5, 10, 200]); cr = np.digitize(np.abs(eta), [0.83, 1.24])
        # full propagation
        ch = np.asarray(e.io_seg_ch, int); t = np.asarray(e.io_ch_trk, int)[ch]
        g, ok = gidx(np.asarray(e.io_ch_id, np.int64)[ch]); s = ST8[g]
        px = np.abs(np.asarray(e.io_seg_pullx, float)); py = np.abs(np.asarray(e.io_seg_pully, float))
        my = (s >= 4) | (np.asarray(e.io_seg_haszed, int) == 1); c = C[cb[t], cr[t], s]
        k = ok & (pt[t] > 3) & (px < c[:, 0]) & (~my | (py < c[:, 1]))
        k50 = k & (np.abs(np.asarray(e.io_seg_dx, float)) < 50)
        nfull = np.zeros(nt, int); nfull50 = np.zeros(nt, int)
        for a_, b_ in set(zip(t[k], s[k])): nfull[a_] += 1
        for a_, b_ in set(zip(t[k50], s[k50])): nfull50[a_] += 1
        # light, only the tracks of the selected muons (the muon count needs nothing else)
        mid, mok = gidx(np.asarray(e.ms_id, np.int64))
        mx = np.asarray(e.ms_x, float); my_ = np.asarray(e.ms_y, float); mxe = np.asarray(e.ms_xerr, float); mye = np.asarray(e.ms_yerr, float)
        mhz = np.asarray(e.ms_haszed, int) == 1; mhp = np.asarray(e.ms_hasphi, int) == 1
        ms = ST8[mid]; mt = TAB[mid]
        for j in sel:
            kt = int(e.tp_trk[j])
            r = dict(file=f, evt=evt, tp_pt=ppt[j], tp_eta=peta[j], trk=kt, trk_pt=pt[kt] if kt >= 0 else np.nan,
                     trk_eta=eta[kt] if kt >= 0 else np.nan, nfull=0, nfull50=0, nl_theirs=0, nl_mine=0)
            if kt >= 0 and pt[kt] > 3:
                r['nfull'] = int(nfull[kt]); r['nfull50'] = int(nfull50[kt])
                u = 1 / pt[kt]; eb = min(int(abs(eta[kt]) / 0.05), NE - 1)
                for name, (A, B, S) in TABLES.items():
                    aa = A[mt, eb]; bb = B[mt, eb]; ss = S[mt, eb]
                    okm = mok & mhp & np.isfinite(aa[:, 0])
                    ph = phi[kt] + q[kt] * (aa[:, 0] * u + aa[:, 1] * u**2 + aa[:, 2] * u**3)
                    tl = np.sinh(eta[kt]) * (1 + bb[:, 0] + bb[:, 1] * u**2 + bb[:, 2] * u**3)
                    d = np.c_[np.cos(ph), np.sin(ph), tl]
                    w = POS[mid] - np.array([0, 0, dz[kt]])
                    with np.errstate(all='ignore'):
                        lam = (AZ[mid] * w).sum(1) / (AZ[mid] * d).sum(1)
                    v = d * lam[:, None] - w
                    x = (AX[mid] * v).sum(1); y = (AY[mid] * v).sum(1)
                    hl = G.hlen.values[mid]; hb = G.hwbot.values[mid]; ht = G.hwtop.values[mid]
                    hw = hb + (ht - hb) * np.clip((y + hl) / (2 * hl), 0, 1)
                    measy = (ms >= 4) | mhz
                    sx2 = ss[:, 0] + ss[:, 1] * u * u; sy2 = ss[:, 2] + ss[:, 3] * u * u
                    cc = C[cb[kt], cr[kt], ms]; dx = mx - x; dy = my_ - y
                    with np.errstate(all='ignore'):
                        p = okm & (lam > 0) & (np.abs(x) < hw + 5) & (np.abs(y) < hl + 5) & (np.abs(dx) < 50) \
                            & (dx**2 < cc[:, 0]**2 * (sx2 + mxe**2)) & (~measy | (dy**2 < cc[:, 1]**2 * (sy2 + mye**2)))
                    r['nl_' + name] = len(set(ms[p]))
            out.append(r)
    return pd.DataFrame(out)


z = np.load(LM + '/pilot3/tables.npz'); TABLES = {'theirs': (z['A'], z['Bt'], z['S'])}
if __name__ == '__main__':
    print('complete v14 BsToMuMu files', len(files), flush=True)
    with Pool(8) as P:
        X = np.concatenate(P.map(fitrows, files, chunksize=1))
    print('fit rows (even events, track pT > 3)', len(X), flush=True)
    TABLES['mine'] = myfit(X)
    np.savez(O + '/d_my_tables.npz', A=TABLES['mine'][0], Bt=TABLES['mine'][1], S=TABLES['mine'][2])
    dA = TABLES['mine'][0][..., 0] / z['A'][..., 0] - 1
    print('first coefficient a1, mine/theirs(pilot3) - 1: median %.4f, 16-84%% %.4f %.4f, cells both defined %d, only mine %d, only theirs %d' % (
        np.nanmedian(dA), *np.nanpercentile(dA, [16, 84]), np.isfinite(dA).sum(), (np.isfinite(TABLES['mine'][0][..., 0]) & ~np.isfinite(z['A'][..., 0])).sum(),
        (~np.isfinite(TABLES['mine'][0][..., 0]) & np.isfinite(z['A'][..., 0])).sum()))
    with Pool(8) as P:
        M = pd.concat(P.map(apply, files, chunksize=1), ignore_index=True)
    M.to_csv(O + '/d_muons.csv.gz', index=False, float_format='%.7g')
    M = M[M.evt % 2 == 1].copy()
    M['treg'] = np.digitize(M.tp_eta.abs(), [0.83, 1.24]); M['kreg'] = np.where(M.trk_eta.notna(), np.digitize(M.trk_eta.abs().fillna(0), [0.83, 1.24]), -1)
    M['tb'] = np.digitize(M.tp_pt, [4, 5, 10, 200])
    for c in ('nfull', 'nfull50', 'nl_theirs', 'nl_mine'): M['F_' + c] = M[c] >= 2
    cols = ['F_nfull', 'F_nfull50', 'F_nl_theirs', 'F_nl_mine']
    M['both_theirs'] = M.F_nfull50 & M.F_nl_theirs; M['both_mine'] = M.F_nfull50 & M.F_nl_mine
    M['lost_theirs'] = M.F_nfull50 & ~M.F_nl_theirs; M['gained_theirs'] = ~M.F_nfull50 & M.F_nl_theirs
    M['lost_mine'] = M.F_nfull50 & ~M.F_nl_mine; M['gained_mine'] = ~M.F_nfull50 & M.F_nl_mine
    cols += ['both_theirs', 'lost_theirs', 'gained_theirs', 'both_mine', 'lost_mine', 'gained_mine']
    print('odd muons', len(M)); print(M[cols].sum().to_string())
    a = M.groupby('treg')[cols].sum(); a.insert(0, 'n', M.groupby('treg').size()); a.index = REGS; print('by truth region'); print(a.to_string())
    a.to_csv(O + '/d_by_truth_region.csv')
    b = M[M.kreg >= 0].groupby('kreg')[cols].sum(); b.index = REGS; print('by track region (muons with a track)'); print(b.to_string()); b.to_csv(O + '/d_by_track_region.csv')
    c = M.groupby(['tb', 'treg'])[cols].sum(); c.insert(0, 'n', M.groupby(['tb', 'treg']).size()); print(c.to_string()); c.to_csv(O + '/d_by_bin_region.csv')
    print('END ok')
