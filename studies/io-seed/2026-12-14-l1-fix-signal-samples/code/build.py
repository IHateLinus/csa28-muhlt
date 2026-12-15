#!/usr/bin/env python3
"""Released vs fixed L1 tracker muons on the signal samples, per-object tables (14 Dec 2026). NOT CHECKED.

Request. A. Yagil, 14 Dec 2026 about 16:16 PT, "check in more signal samples later" (barrel L1 stub eta fix), and why the
fixed L1 finds only 4 of 22 BsToMuMu barrel muons at 3-4 GeV. Cone dR < 0.025 (A. Yagil 16:24 PT "Dr<0.025 cone").

Input. probe v13 ntuples (tree probe/t), only files whose .log ends with "RUN END rc=0" (list given by run.sh).
  l1tk_*    released L1 tracker muons (l1tTkMuonsGmt as stored in the RAW)
  l1tkfix_* fixed L1 tracker muons (GMT rerun with barrel tps stub eta from z and k), same layout
Truth muon. As the analyzer (MuhltProbeNtuple.cc) defines tp_*: TrackingParticle with |pdgId| 13 from the signal
  interaction (bunch crossing 0, event 0), tp pT > 0.5 GeV (probe_cfg.py tpPtMin). No production-vertex cut there.
  prompt = production radius sqrt(tp_vx^2 + tp_vy^2) < 1 cm (the muhlt prompt cut), stored as a flag, used as a second view.
Found. An L1 tracker muon (phEta, phPhi at the vertex) within dR < 0.025 of the truth direction at the vertex (tp_eta,
  tp_phi). The L1 muon nearest in dR inside the cone gives the charge, pT, number of stations, and its L1 track truth.
Own L1 tracker muon. One whose L1 track has this muon as truth (l1tk_tp == tp index), anywhere in the event.
Stations. tp_nst_dt, tp_nst_csc: distinct DT / CSC stations with sim hits of the muon itself.
  Own DT segments: io_seg rows on chambers of the muon's own general track (io_ch_trk == tp_trk), DT (io_ch_det == 1),
  whose segment is owned by this muon (io_seg_tp == tp index), no dx cut beyond the 50 cm ntuple window; distinct stations.
  L1 stubs per muon are not stored in the ntuple. For a found muon the L1 tracker muon's numberOfStations is stored.
Fake. An L1 tracker muon with no truth muon (the analyzer definition, any pT > 0.5, any eta) within dR < 0.025.

usage: build.py <outdir> <filelist>   filelist lines "<sample> <root file>". Reads only. Writes <outdir>/truth.csv.gz,
       <outdir>/l1.csv.gz, <outdir>/events.csv.gz. Deletes nothing.
"""
import sys
import numpy as np, awkward as ak, uproot, pandas as pd

DR_CONE = 0.025
COLLS = {'rel': 'l1tk', 'fix': 'l1tkfix'}
TPB = ['tp_pt', 'tp_eta', 'tp_phi', 'tp_q', 'tp_vx', 'tp_vy', 'tp_vz', 'tp_motherId', 'tp_trk', 'tp_ndt', 'tp_nst_dt',
       'tp_ncsc', 'tp_nst_csc', 'tp_nl1trk', 'tp_dt1_r', 'tp_dt2_r']
L1B = ['pt', 'eta', 'phi', 'q', 'nst', 'qual', 'tp', 'tp_pdg']
IOB = ['io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_tp']


def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi


def one_file(sample, fname, ifile):
    t = uproot.open(fname)['probe/t']
    br = ['run', 'lumi', 'evt'] + TPB + IOB + [f'{p}_{c}' for p in COLLS.values() for c in L1B]
    a = t.arrays(br, library='np')
    T, L, E = [], [], []
    for ie in range(len(a['evt'])):
        g = {k: a[k][ie] for k in br}
        ntp = len(g['tp_pt'])
        teta, tphi = np.asarray(g['tp_eta']), np.asarray(g['tp_phi'])
        E.append(dict(sample=sample, file=ifile, ie=ie, evt=int(g['evt']), n_tp=ntp,
                      n_rel=len(g['l1tk_pt']), n_fix=len(g['l1tkfix_pt'])))
        # own DT segment stations per tp index (own track chambers only)
        segst = {}
        chtrk, chdet, chst = np.asarray(g['io_ch_trk']), np.asarray(g['io_ch_det']), np.asarray(g['io_ch_st'])
        for sc, stp in zip(g['io_seg_ch'], g['io_seg_tp']):
            if stp < 0 or chdet[sc] != 1:
                continue
            if chtrk[sc] != g['tp_trk'][stp] or g['tp_trk'][stp] < 0:
                continue
            segst.setdefault(int(stp), set()).add(int(chst[sc]))
        dr = {}
        for c, p in COLLS.items():
            leta, lphi = np.asarray(g[f'{p}_eta']), np.asarray(g[f'{p}_phi'])
            if ntp and len(leta):
                dr[c] = np.hypot(teta[:, None] - leta[None, :], dphi(tphi[:, None], lphi[None, :]))
            else:
                dr[c] = np.zeros((ntp, len(leta)))
            # L1 rows
            for j in range(len(leta)):
                mdr = dr[c][:, j].min() if ntp else np.inf
                L.append(dict(sample=sample, file=ifile, ie=ie, evt=int(g['evt']), coll=c, idx=j,
                              **{f'l1_{k}': g[f'{p}_{k}'][j] for k in L1B}, mindr_truth=mdr,
                              fake=int(not (mdr < DR_CONE))))
        for i in range(ntp):
            r = dict(sample=sample, file=ifile, ie=ie, evt=int(g['evt']), itp=i)
            for k in TPB:
                r[k[3:]] = g[k][i]
            r['rprod'] = float(np.hypot(g['tp_vx'][i], g['tp_vy'][i]))
            r['prompt'] = int(r['rprod'] < 1.0)
            s = segst.get(i, set())
            r['nst_dtseg'] = len(s)
            r['dtseg_st'] = ''.join(str(x) for x in sorted(s))
            for c, p in COLLS.items():
                d = dr[c][i] if ntp else np.zeros(0)
                incone = np.where(d < DR_CONE)[0]
                r[f'{c}_found'] = int(len(incone) > 0)
                r[f'{c}_ncone'] = len(incone)
                r[f'{c}_mindr'] = float(d.min()) if len(d) else np.nan
                own = np.where(np.asarray(g[f'{p}_tp']) == i)[0]
                r[f'{c}_nown'] = len(own)
                r[f'{c}_owndr'] = float(d[own].min()) if len(own) else np.nan
                if len(incone):
                    j = incone[np.argmin(d[incone])]
                    for k in ['pt', 'q', 'nst', 'qual', 'tp']:
                        r[f'{c}_l1{k}'] = g[f'{p}_{k}'][j]
                else:
                    for k in ['pt', 'q', 'nst', 'qual', 'tp']:
                        r[f'{c}_l1{k}'] = np.nan
            T.append(r)
    return T, L, E


def main():
    out, flist = sys.argv[1], sys.argv[2]
    T, L, E = [], [], []
    with open(flist) as f:
        rows = [ln.split() for ln in f if ln.strip()]
    for ifile, (sample, fname) in enumerate(rows):
        t, l, e = one_file(sample, fname, ifile)
        T += t; L += l; E += e
        print(f'{sample} {fname} events {len(e)} truth {len(t)} l1 {len(l)}', flush=True)
    pd.DataFrame(T).to_csv(f'{out}/truth.csv.gz', index=False)
    pd.DataFrame(L).to_csv(f'{out}/l1.csv.gz', index=False)
    pd.DataFrame(E).to_csv(f'{out}/events.csv.gz', index=False)
    print('wrote', out, len(T), len(L), len(E))


if __name__ == '__main__':
    main()
