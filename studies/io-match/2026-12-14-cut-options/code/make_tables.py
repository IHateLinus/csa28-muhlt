#!/usr/bin/env python3
"""Inside-out |dx| cut options, stage 1: ROOT ntuples -> flat tables (14 Dec 2026).

Study: compare three |dx| cut options for the inside-out HLT muon path (general tracks matched to DT/CSC/GEM
segments by the copy of the release tracker-muon builder, |dx| window 50 cm). A. Yagil 14 Dec 2026, "1+2",
"can we combine 1 and 2 ?". Inside-out branches only (trk_, tp_, io_). No L1, no outside-in branch is read.

Outputs (CSV, gzip) into <outdir>:
  station_table.csv.gz  one row per (sample, event, track, det, station) for every track with io_ entries:
      sample, evt, trk, trk_tp, cls (1 = muon track: trk_tp is a prompt signal muon, 0 = other track: trk_tp < 0,
      2 = track of a non-prompt signal muon), trk_pt, trk_eta, p (= trk_pt cosh trk_eta), det (1 DT, 2 CSC, 3 GEM),
      st, nch (chambers of that station with at least one segment), mindx_any (smallest |dx| over all segments in
      the station, cm), mindx_own (smallest |dx| over segments with io_seg_tp == trk_tp, cm, -1 if none)
      The smallest |dx| per station is complete for every option studied: each cut depends only on (det, st, p),
      so a station is matched for a cut c exactly when mindx_any < c.
  muon_table.csv.gz     one row per prompt signal muon (sqrt(vx^2+vy^2) < 1 cm, pT > 2, |eta| < 2.4):
      sample, evt, tp, tp_pt, tp_eta, tp_nst_dt, tp_nst_csc, trk (tp_trk), trk_pt, trk_eta, p, has_trk_pt2
  events.csv            per sample and parity: events, other tracks (pT > 2, trk_tp < 0)
usage: make_tables.py <outdir> <label>=<ntuple.root> [...]
"""
import sys
import os
import numpy as np
import awkward as ak
import uproot
import pandas as pd

BR = ['evt', 'trk_pt', 'trk_eta', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk', 'tp_nst_dt', 'tp_nst_csc',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_dx', 'io_seg_tp']


def prompt_mask(a):
    return (a.tp_pt > 2) & (abs(a.tp_eta) < 2.4) & (np.hypot(a.tp_vx, a.tp_vy) < 1)


def one_sample(lab, fname):
    a = uproot.open(fname)['probe/t'].arrays(BR)
    nev = len(a)
    evt = np.asarray(a.evt).astype(np.int64)
    prompt = prompt_mask(a)
    # ---- muon table
    tpi = ak.local_index(a.tp_pt)
    pm = prompt
    mu = {'tp': ak.flatten(tpi[pm]), 'tp_pt': ak.flatten(a.tp_pt[pm]), 'tp_eta': ak.flatten(a.tp_eta[pm]),
          'tp_nst_dt': ak.flatten(a.tp_nst_dt[pm]), 'tp_nst_csc': ak.flatten(a.tp_nst_csc[pm]),
          'trk': ak.flatten(a.tp_trk[pm])}
    mu = {k: np.asarray(v) for k, v in mu.items()}
    mu_ev = np.repeat(np.arange(nev), np.asarray(ak.sum(pm, axis=1)))
    trk_pt_l, trk_eta_l = [], []
    for i, (e, j) in enumerate(zip(mu_ev, mu['trk'])):
        if j >= 0:
            trk_pt_l.append(float(a.trk_pt[e][j])); trk_eta_l.append(float(a.trk_eta[e][j]))
        else:
            trk_pt_l.append(np.nan); trk_eta_l.append(np.nan)
    mdf = pd.DataFrame({'sample': lab, 'evt': evt[mu_ev], **mu, 'trk_pt': trk_pt_l, 'trk_eta': trk_eta_l})
    mdf['p'] = mdf.trk_pt * np.cosh(mdf.trk_eta)
    mdf['has_trk_pt2'] = ((mdf.trk >= 0) & (mdf.trk_pt > 2)).astype(int)
    # ---- events and other-track denominators
    oth = np.asarray(ak.sum((a.trk_tp < 0) & (a.trk_pt > 2), axis=1))
    edf = pd.DataFrame({'sample': lab, 'parity': evt % 2, 'oth': oth}).groupby(['sample', 'parity']).agg(
        events=('oth', 'size'), other_tracks=('oth', 'sum')).reset_index()
    # ---- segment-level flat arrays
    nseg = np.asarray(ak.num(a.io_seg_dx))
    sev = np.repeat(np.arange(nev), nseg)
    sch = np.asarray(ak.flatten(a.io_seg_ch)).astype(np.int64)
    sdx = np.abs(np.asarray(ak.flatten(a.io_seg_dx)).astype(np.float64))
    stp = np.asarray(ak.flatten(a.io_seg_tp)).astype(np.int64)
    # chamber info by (event, row): offset of each event into the flat chamber arrays
    nch = np.asarray(ak.num(a.io_ch_trk))
    choff = np.concatenate([[0], np.cumsum(nch)[:-1]])
    gch = choff[sev] + sch
    cht = np.asarray(ak.flatten(a.io_ch_trk)).astype(np.int64)[gch]
    chd = np.asarray(ak.flatten(a.io_ch_det)).astype(np.int64)[gch]
    chs = np.asarray(ak.flatten(a.io_ch_st)).astype(np.int64)[gch]
    ntrk = np.asarray(ak.num(a.trk_pt))
    toff = np.concatenate([[0], np.cumsum(ntrk)[:-1]])
    gt = toff[sev] + cht
    ttp = np.asarray(ak.flatten(a.trk_tp)).astype(np.int64)[gt]
    tpt = np.asarray(ak.flatten(a.trk_pt)).astype(np.float64)[gt]
    teta = np.asarray(ak.flatten(a.trk_eta)).astype(np.float64)[gt]
    # prompt flag of the track's truth muon
    npt = np.asarray(ak.num(a.tp_pt))
    poff = np.concatenate([[0], np.cumsum(npt)[:-1]])
    pflat = np.asarray(ak.flatten(prompt))
    isprompt = np.zeros(len(ttp), bool)
    ok = ttp >= 0
    isprompt[ok] = pflat[poff[sev[ok]] + ttp[ok]]
    cls = np.where(ttp < 0, 0, np.where(isprompt, 1, 2))
    own = (stp == ttp) & (ttp >= 0)
    sdf = pd.DataFrame({'ev': sev, 'trk': cht, 'det': chd, 'st': chs, 'ch': gch, 'dx': sdx, 'own': own,
                        'trk_tp': ttp, 'cls': cls, 'trk_pt': tpt, 'trk_eta': teta})
    sdf = sdf[(sdf.det == 1) | (sdf.det == 2) | (sdf.det == 3)]  # DT, CSC, GEM. ME0 (4) and RPC (5) not used
    g = sdf.groupby(['ev', 'trk', 'det', 'st'])
    st = g.agg(trk_tp=('trk_tp', 'first'), cls=('cls', 'first'), trk_pt=('trk_pt', 'first'),
               trk_eta=('trk_eta', 'first'), nch=('ch', 'nunique'), mindx_any=('dx', 'min')).reset_index()
    own_min = sdf[sdf.own].groupby(['ev', 'trk', 'det', 'st']).dx.min().rename('mindx_own').reset_index()
    st = st.merge(own_min, on=['ev', 'trk', 'det', 'st'], how='left')
    st['mindx_own'] = st.mindx_own.fillna(-1.0)
    st['p'] = st.trk_pt * np.cosh(st.trk_eta)
    st.insert(0, 'evt', evt[st.ev.values])
    st.insert(0, 'sample', lab)
    st = st.drop(columns=['ev'])
    print(f'{lab}: {nev} events, {len(mdf)} prompt muons, {int(sdf.shape[0])} DT/CSC/GEM segments, '
          f'{len(st)} track-station rows', flush=True)
    return st, mdf, edf


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    S, M, E = [], [], []
    for arg in sys.argv[2:]:
        lab, f = arg.split('=', 1)
        s, m, e = one_sample(lab, f)
        S.append(s); M.append(m); E.append(e)
    pd.concat(S).to_csv(f'{out}/station_table.csv.gz', index=False, float_format='%.5g')
    pd.concat(M).to_csv(f'{out}/muon_table.csv.gz', index=False, float_format='%.5g')
    pd.concat(E).to_csv(f'{out}/events.csv', index=False)


if __name__ == '__main__':
    main()
