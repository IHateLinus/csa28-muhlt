#!/usr/bin/env python3
"""Audit 15 Dec 2026, numbers auditor. Own code. Per ntuple file: tracks found by the pull matching (cut table T f=0.99),
L1 tracker muon distance (dump variant c1), release L3 match, and the own segments needed to re-derive the cut values.
usage: a_extract.py <version 13|14> <outdir on ceph>     (8 single-thread processes)
Definitions taken from: recompute-blind/DEFINITIONS.md, dir_scan.py header, release_same_events.py header, extract_ptw.py header."""
import sys, os, csv, glob
import numpy as np, uproot, awkward as ak, pandas as pd
from multiprocessing import Pool
V = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
REPO = '/home/users/yagil/csa28/exchange/muhlt'
FL = REPO + '/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt'
CUTS = os.environ.get('AUDIT_CUTS', REPO + '/studies/io-match/2026-12-15-pull-direction-scan/recompute-blind/out/cuts_T_f0.99_all.csv')   # stage 2: AUDIT_CUTS=...tagged.csv for the like-for-like seeded count
DUMP = '/ceph/users/yagil/muhlt/l1test/out-patch/all'
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']; REGS = ['barrel', 'overlap', 'endcap']
C = np.full((5, 3, 8, 2), np.nan)
for r in csv.DictReader(open(CUTS)):
    C[BINS.index(r['ptbin']), REGS.index(r['region']), (int(r['det']) - 1) * 4 + int(r['st']) - 1] = [float(r['Cs']), float(r['Ct'])]
assert not np.isnan(C).any()


def ptb(pt): return np.digitize(pt, [4, 5, 10, 200])          # below 4 -> bin 0
def reg(ae): return np.digitize(ae, [0.83, 1.24])
def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi


def one(arg):
    lab, path = arg
    fid = os.path.basename(path)[:-5]
    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_trk',
          'l3_pt', 'l3_eta', 'l3_phi', 'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_dx', 'io_seg_pullx',
          'io_seg_pully', 'io_seg_haszed', 'io_seg_tp']
    a = uproot.open(path)['probe/t'].arrays(br)
    d = pd.read_csv(f'{DUMP}/{lab}/{fid}_tkmu.csv', usecols=['evt', 'coll', 'phEta', 'phPhi'])
    d = d[d.coll == 'c1']
    l1 = {int(k): (g.phEta.values, g.phPhi.values) for k, g in d.groupby('evt')}
    mus, trks, evs, segs = [], [], [], []
    for ie in range(len(a)):
        e = a[ie]; evt = int(e.evt)
        tpt = np.asarray(e.trk_pt, float); teta = np.asarray(e.trk_eta, float); tphi = np.asarray(e.trk_phi, float)
        ttp = np.asarray(e.trk_tp, int); nt = len(tpt)
        ch_trk = np.asarray(e.io_ch_trk, int); ch_det = np.asarray(e.io_ch_det, int); ch_st = np.asarray(e.io_ch_st, int)
        sch = np.asarray(e.io_seg_ch, int)
        st_trk = ch_trk[sch]; det = ch_det[sch]; st = ch_st[sch]
        px = np.asarray(e.io_seg_pullx, float); py = np.asarray(e.io_seg_pully, float)
        dx = np.abs(np.asarray(e.io_seg_dx, float)); hz = np.asarray(e.io_seg_haszed, int) == 1
        stp = np.asarray(e.io_seg_tp, int)
        m = (det == 1) | (det == 2)
        st_trk, det, st, px, py, dx, hz, stp = [x[m] for x in (st_trk, det, st, px, py, dx, hz, stp)]
        apx = np.where(px <= -998, 999., np.abs(px)); apy = np.where(py <= -998, 999., np.abs(py))
        si = (det - 1) * 4 + st - 1
        measy = (det == 2) | hz
        cb = ptb(tpt); cr = reg(np.abs(teta))
        c = C[cb[st_trk], cr[st_trk], si]
        ok = (apx < c[:, 0]) & (~measy | (apy < c[:, 1]))
        nst = np.zeros(nt, int); nst50 = np.zeros(nt, int)
        for k_, s_ in set(zip(st_trk[ok], si[ok])): nst[k_] += 1
        ok50 = ok & (dx < 50)
        for k_, s_ in set(zip(st_trk[ok50], si[ok50])): nst50[k_] += 1
        le, lp = l1.get(evt, (np.zeros(0), np.zeros(0)))
        if len(le):
            drl = np.hypot(teta[None, :] - le[:, None], dphi(tphi[None, :], lp[:, None])).min(axis=0)
        else:
            drl = np.full(nt, np.inf)
        found = (nst >= 2) & (tpt > 3); found50 = (nst50 >= 2) & (tpt > 3)
        l3pt = np.asarray(e.l3_pt, float); l3q = l3pt > 3
        l3e = np.asarray(e.l3_eta, float)[l3q]; l3p = np.asarray(e.l3_phi, float)[l3q]
        evs.append(dict(sample=lab, file=fid, ev=ie, evt=evt, n_trk3=int((tpt > 3).sum()), n_unseeded=int(found.sum()),
                        n_unseeded_dx50=int(found50.sum()), n_seeded=int((found & (drl < 0.025)).sum()),
                        n_l3=int(l3q.sum()), n_l1c1=len(le)))
        for k in np.flatnonzero(found | found50):
            trks.append(dict(sample=lab, file=fid, ev=ie, evt=evt, trk=int(k), pt=tpt[k], eta=teta[k], trk_tp=int(ttp[k]),
                             nst=int(nst[k]), nst50=int(nst50[k]), drl1=drl[k]))
        ppt = np.asarray(e.tp_pt, float); peta = np.asarray(e.tp_eta, float); pphi = np.asarray(e.tp_phi, float)
        pr = np.hypot(np.asarray(e.tp_vx, float), np.asarray(e.tp_vy, float)); ptrk = np.asarray(e.tp_trk, int)
        prompt2 = (ppt > 2) & (np.abs(peta) < 2.4) & (pr < 1)
        for j in np.flatnonzero(prompt2 & (ppt > 3)):
            k = ptrk[j]; has = k >= 0
            d3 = np.hypot(l3e - peta[j], dphi(l3p, pphi[j])) if len(l3e) else np.zeros(0)
            mus.append(dict(sample=lab, file=fid, ev=ie, evt=evt, tp=int(j), tp_pt=ppt[j], tp_eta=peta[j], trk=int(k),
                            trk_pt=tpt[k] if has else np.nan, trk_eta=teta[k] if has else np.nan,
                            nst=int(nst[k]) if has else 0, nst50=int(nst50[k]) if has else 0,
                            drl1=drl[k] if has else np.nan, l3=int((d3 < 0.05).any()),
                            l3_dr=float(d3.min()) if len(d3) else np.nan))
        if lab != 'MinBias' and evt % 2 == 0:
            # own segments of prompt (truth pT > 2) muon tracks, for the cut derivation
            tprompt = np.zeros(nt, bool); kk = ttp >= 0; tprompt[kk] = prompt2[ttp[kk]]
            own = (stp == ttp[st_trk]) & (ttp[st_trk] >= 0) & tprompt[st_trk]
            for i in np.flatnonzero(own):
                segs.append((ie, st_trk[i], si[i], cb[st_trk[i]], cr[st_trk[i]], apx[i], apy[i], int(measy[i]), dx[i]))
    S = pd.DataFrame(segs, columns=['ev', 'trk', 'si', 'b', 'r', 'apx', 'apy', 'measy', 'dx'])
    S.insert(0, 'file', fid); S.insert(0, 'sample', lab)
    return pd.DataFrame(mus), pd.DataFrame(trks), pd.DataFrame(evs), S


jobs = []
for l in open(FL):
    lab, p = l.split()[:2]
    if V == '14':
        p = p.replace('probe-v13-prod-v1', 'probe-v14-prod-v1')
        lg = p[:-5] + '.log'
        if not (os.path.exists(p) and os.path.exists(lg) and 'RUN END rc=0' in open(lg).read()):
            continue
    jobs.append((lab, p))
print('files', len(jobs), pd.Series([j[0] for j in jobs]).value_counts().to_dict(), flush=True)
with Pool(8) as P:
    res = P.map(one, jobs, chunksize=1)
for i, n in enumerate(['muons', 'tracks', 'events', 'ownsegs']):
    pd.concat([r[i] for r in res], ignore_index=True).to_csv(f'{OUT}/{n}.csv.gz', index=False, float_format='%.7g')
print('END ok')
