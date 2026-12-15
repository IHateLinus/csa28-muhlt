# Independent recomputation (14 Dec 2026). Builds per-muon, per-track-candidate and per-event tables
# from the probe-v13 ntuples in the given file list, with the given cut table. Own code, written from the definitions.
import sys, numpy as np, pandas as pd, awkward as ak, uproot
flist, cutcsv, outdir = sys.argv[1:4]
DR = 0.025
cuts = pd.read_csv(cutcsv)
# lookup arrays [table(0=lo,1=hi)][det][st]
DX = np.full((2, 3, 5), np.nan); DY = np.full((2, 3, 5), np.nan)
for _, r in cuts.iterrows():
    ti = 1 if r.table == 'hi' else 0
    DX[ti, int(r.det), int(r.station)] = float(r.dx_cut_cm)
    DY[ti, int(r.det), int(r.station)] = float(r.dy_cut_cm)
print(cuts.to_string())

def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi

def mindr(eta, phi, l1eta, l1phi):
    # eta, phi: jagged per event (objects); l1: jagged per event. returns jagged min dR (inf if none)
    p = ak.cartesian({'o': ak.zip({'e': eta, 'p': phi}), 'l': ak.zip({'e': l1eta, 'p': l1phi})}, nested=True)
    dr = np.sqrt((p.o.e - p.l.e) ** 2 + dphi(p.o.p, p.l.p) ** 2)
    m = ak.min(dr, axis=-1)
    return ak.fill_none(m, np.inf)

BR = ['tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_trk', 'trk_pt', 'trk_eta', 'trk_phi',
      'l1tk_eta', 'l1tk_phi', 'l1tkfix_eta', 'l1tkfix_phi',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_haszed', 'io_seg_dx', 'io_seg_dy', 'run', 'lumi', 'evt']
mu_rows, trk_rows, ev_rows, file_rows = [], [], [], []
anomalies = []
lines = [l.split() for l in open(flist) if l.strip()]
for fi, (sample, path) in enumerate(lines):
    t = uproot.open(path)['probe/t']
    a = t.arrays(BR, library='ak')
    n = len(a)
    file_rows.append(dict(file=fi, sample=sample, path=path, nev=n,
                          nl1A=int(ak.sum(ak.num(a.l1tk_eta))), nl1B=int(ak.sum(ak.num(a.l1tkfix_eta)))))
    # segments
    segch = a.io_seg_ch
    sdet = a.io_ch_det[segch]; sst = a.io_ch_st[segch]; strk = a.io_ch_trk[segch]
    strkpt = a.trk_pt[strk]
    evs = ak.broadcast_arrays(ak.local_index(a.run, axis=0), segch)[0]
    f = lambda x: ak.to_numpy(ak.flatten(x))
    E, det, st, trk, tpt = f(evs), f(sdet), f(sst), f(strk), f(strkpt)
    haz, dx, dy = f(a.io_seg_haszed), f(a.io_seg_dx), f(a.io_seg_dy)
    sel = (det == 1) | (det == 2)
    E, det, st, trk, tpt, haz, dx, dy = [x[sel] for x in (E, det, st, trk, tpt, haz, dx, dy)]
    badst = (st < 1) | (st > 4)
    if badst.any():
        anomalies.append(f'{path}: {badst.sum()} DT/CSC segments with station outside 1-4: {np.unique(st[badst])}')
    stc = np.clip(st, 0, 4)
    tab = (tpt > 15).astype(int)
    dxc = DX[tab, det, stc]; dyc = DY[tab, det, stc]
    measy = (det == 2) | ((det == 1) & (haz == 1))
    ok = (np.abs(dx) < dxc) & (~measy | (np.abs(dy) < dyc))
    ps = pd.DataFrame(dict(ev=E[ok], trk=trk[ok], det=det[ok], st=st[ok])).drop_duplicates()
    nst = ps.groupby(['ev', 'trk']).size()
    # tracks
    drA = mindr(a.trk_eta, a.trk_phi, a.l1tk_eta, a.l1tk_phi)
    drB = mindr(a.trk_eta, a.trk_phi, a.l1tkfix_eta, a.l1tkfix_phi)
    tev = ak.broadcast_arrays(ak.local_index(a.run, axis=0), a.trk_pt)[0]
    td = pd.DataFrame(dict(ev=f(tev), trk=f(ak.local_index(a.trk_pt)), pt=f(a.trk_pt), eta=f(a.trk_eta),
                           drA=f(drA), drB=f(drB)))
    td['nst'] = nst.reindex(pd.MultiIndex.from_frame(td[['ev', 'trk']])).fillna(0).astype(int).values
    base = (td.pt > 3) & (td.nst >= 2)
    td['candA'] = base & (td.drA < DR)
    td['candB'] = base & (td.drB < DR)
    cand = td[td.candA | td.candB].copy()
    cand['file'] = fi; cand['sample'] = sample
    trk_rows.append(cand)
    # events
    ae = np.abs(td.eta.values)
    td['reg'] = np.where(ae < 0.83, 'barrel', np.where(ae < 1.24, 'overlap', 'endcap'))
    ed = pd.DataFrame(dict(ev=np.arange(n), run=ak.to_numpy(a.run), lumi=ak.to_numpy(a.lumi), evt=ak.to_numpy(a.evt)))
    for X in 'AB':
        g = td[td['cand' + X]]
        ed['n' + X] = g.groupby('ev').size().reindex(ed.ev).fillna(0).astype(int).values
        for r in ('barrel', 'overlap', 'endcap'):
            ed[f'n{X}_{r}'] = g[g.reg == r].groupby('ev').size().reindex(ed.ev).fillna(0).astype(int).values
    ed['file'] = fi; ed['sample'] = sample
    ev_rows.append(ed)
    # truth muons
    mA = mindr(a.tp_eta, a.tp_phi, a.l1tk_eta, a.l1tk_phi)
    mB = mindr(a.tp_eta, a.tp_phi, a.l1tkfix_eta, a.l1tkfix_phi)
    pev = ak.broadcast_arrays(ak.local_index(a.run, axis=0), a.tp_pt)[0]
    md = pd.DataFrame(dict(ev=f(pev), tp=f(ak.local_index(a.tp_pt)), pt=f(a.tp_pt), eta=f(a.tp_eta), phi=f(a.tp_phi),
                           rxy=np.hypot(f(a.tp_vx), f(a.tp_vy)), tp_trk=f(a.tp_trk), drA=f(mA), drB=f(mB)))
    md = md[(md.pt > 2) & (md.eta.abs() < 2.4) & (md.rxy < 1)].copy()
    md['L1A'] = md.drA < DR; md['L1B'] = md.drB < DR
    tk = td.set_index(['ev', 'trk'])
    key = pd.MultiIndex.from_arrays([md.ev.values, md.tp_trk.values])
    has = md.tp_trk.values >= 0
    md['IOA'] = False; md['IOB'] = False
    md.loc[has, 'IOA'] = tk.candA.reindex(key[has]).fillna(False).values
    md.loc[has, 'IOB'] = tk.candB.reindex(key[has]).fillna(False).values
    md['file'] = fi; md['sample'] = sample
    mu_rows.append(md)
    print(fi, sample, n, len(md), len(cand), flush=True)

pd.concat(mu_rows).to_csv(f'{outdir}/muons.csv', index=False)
pd.concat(trk_rows).to_csv(f'{outdir}/io_candidates.csv', index=False)
pd.concat(ev_rows).to_csv(f'{outdir}/events.csv', index=False)
pd.DataFrame(file_rows).to_csv(f'{outdir}/files.csv', index=False)
print('ANOMALIES', len(anomalies)); [print(x) for x in anomalies]
print('DONE')
