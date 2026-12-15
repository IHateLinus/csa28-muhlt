# Independent recomputation, 14 Dec 2026: outside-in (L1 SA windows), inside-out (L1TkMuon fix + 2 stations), union.
# Stage 1: per-muon table (prompt truth muons) and per-event track-object counts. Written from the definitions only.
import sys, csv, math
import numpy as np
import uproot, awkward as ak
import pandas as pd

FL = sys.argv[1]; CUTS = sys.argv[2]; OUT = sys.argv[3]
DETA = {0: 0.5, 1: 0.1, 2: 0.1, 3: 0.1, 4: 0.1}
DPHI = 0.08

cuts = {}
for r in csv.DictReader(open(CUTS)):
    cuts[(r['table'], int(r['det']), int(r['station']))] = (float(r['dx_cut_cm']), float(r['dy_cut_cm']))

def wrap(d):
    return (d + np.pi) % (2 * np.pi) - np.pi

BR = ['run', 'lumi', 'evt', 'l1sb_pt', 'l1sb_eta', 'l1sb_phi', 'l1sb_tf', 'l1sb_kind',
      'trk_pt', 'trk_eta', 'trk_phi', 'trk_mb1_phi', 'trk_me2_phi',
      'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_trk',
      'l1tkfix_eta', 'l1tkfix_phi',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_dx', 'io_seg_dy', 'io_seg_haszed']

mu_rows, ev_rows = [], []
odd = []
for line in open(FL):
    if not line.strip():
        continue
    sample, path = line.split()
    a = uproot.open(path)['probe/t'].arrays(BR, library='ak')
    for i in range(len(a)):
        e = a[i]
        tpt = np.asarray(e.trk_pt, dtype=float); teta = np.asarray(e.trk_eta, dtype=float)
        tphi = np.asarray(e.trk_phi, dtype=float)
        mb1 = np.asarray(e.trk_mb1_phi, dtype=float); me2 = np.asarray(e.trk_me2_phi, dtype=float)
        nt = len(tpt)
        # outside-in
        lpt = np.asarray(e.l1sb_pt, dtype=float); leta = np.asarray(e.l1sb_eta, dtype=float)
        lphi = np.asarray(e.l1sb_phi, dtype=float); ltf = np.asarray(e.l1sb_tf); lk = np.asarray(e.l1sb_kind)
        keep = (lk == 0) & (lpt > 0)
        oi = np.zeros(nt, bool)
        for j in np.nonzero(keep)[0]:
            tf = int(ltf[j])
            if tf == 0:
                sphi = mb1
            elif tf in (3, 4):
                sphi = me2
            elif tf in (1, 2):
                sphi = np.where(me2 > -900, me2, mb1)
            else:
                odd.append(f'{sample} {path} entry {i}: l1sb_tf={tf} not in 0..4, L1 muon skipped')
                continue
            ok = (tpt > 3) & (sphi > -900) & (np.abs(leta[j] - teta) < DETA[tf]) & (np.abs(wrap(lphi[j] - sphi)) < DPHI)
            oi |= ok
        # inside-out
        fe = np.asarray(e.l1tkfix_eta, dtype=float); fp = np.asarray(e.l1tkfix_phi, dtype=float)
        l1m = np.zeros(nt, bool)
        if len(fe) and nt:
            dr2 = (teta[:, None] - fe[None, :]) ** 2 + wrap(tphi[:, None] - fp[None, :]) ** 2
            l1m = (dr2 < 0.025 ** 2).any(axis=1)
        chtrk = np.asarray(e.io_ch_trk); chdet = np.asarray(e.io_ch_det); chst = np.asarray(e.io_ch_st)
        sch = np.asarray(e.io_seg_ch); sdx = np.asarray(e.io_seg_dx, dtype=float)
        sdy = np.asarray(e.io_seg_dy, dtype=float); shz = np.asarray(e.io_seg_haszed)
        stations = [set() for _ in range(nt)]
        for k in range(len(sch)):
            r = int(sch[k]); ti = int(chtrk[r]); det = int(chdet[r]); st = int(chst[r])
            if det not in (1, 2):
                continue
            if ti < 0 or ti >= nt:
                odd.append(f'{sample} {path} entry {i}: io_ch_trk {ti} out of range {nt}')
                continue
            tab = 'hi' if tpt[ti] > 15 else 'lo'
            dxc, dyc = cuts[(tab, det, st)]
            p = abs(sdx[k]) < dxc
            if p and (det == 2 or int(shz[k]) == 1):
                p = abs(sdy[k]) < dyc
            if p:
                stations[ti].add((det, st))
        nst = np.array([len(s) for s in stations], int)
        io = (tpt > 3) & l1m & (nst >= 2)
        # per event objects
        aeta = np.abs(teta)
        def reg(m):
            return [int((m & (aeta < 0.83)).sum()), int((m & (aeta >= 0.83) & (aeta < 1.24)).sum()),
                    int((m & (aeta >= 1.24) & (aeta < 2.4)).sum()), int((m & (aeta >= 2.4)).sum())]
        row = dict(sample=sample, file=path.split('/')[-1], entry=i, run=int(e.run), lumi=int(e.lumi), evt=int(e.evt),
                   ntrk=nt, nl1=int(keep.sum()), nl1tkfix=len(fe))
        for nm, m in (('oi', oi), ('io', io), ('either', oi | io)):
            r4 = reg(m)
            row[nm] = int(m.sum())
            for rn, v in zip(('B', 'O', 'E', 'fwd'), r4):
                row[f'{nm}_{rn}'] = v
        ev_rows.append(row)
        # truth muons
        ppt = np.asarray(e.tp_pt, dtype=float); peta = np.asarray(e.tp_eta, dtype=float)
        pvx = np.asarray(e.tp_vx, dtype=float); pvy = np.asarray(e.tp_vy, dtype=float); ptrk = np.asarray(e.tp_trk)
        for m in range(len(ppt)):
            if not (ppt[m] > 3 and abs(peta[m]) < 2.4 and math.hypot(pvx[m], pvy[m]) < 1):
                continue
            ti = int(ptrk[m])
            has = 0 <= ti < nt
            if ti >= nt:
                odd.append(f'{sample} {path} entry {i}: tp_trk {ti} >= ntrk {nt}')
            mu_rows.append(dict(sample=sample, file=path.split('/')[-1], entry=i, evt=int(e.evt), tp_pt=ppt[m],
                                tp_eta=peta[m], tp_trk=ti, trk_pt=tpt[ti] if has else -1,
                                oi=int(has and oi[ti]), io=int(has and io[ti]),
                                l1tkfix_match=int(has and l1m[ti]), nst=int(nst[ti]) if has else -1))
    print(sample, path, len(a), flush=True)

pd.DataFrame(mu_rows).to_csv(f'{OUT}/muons.csv', index=False)
pd.DataFrame(ev_rows).to_csv(f'{OUT}/events.csv', index=False)
open(f'{OUT}/odd.txt', 'w').write('\n'.join(odd) + '\n')
print('done', len(mu_rows), len(ev_rows), len(odd))
