#!/usr/bin/env python3
"""Pull / direction scan (15 Dec 2026): extraction of the extra per-segment and per-track quantities. NOT CHECKED.

Request: A. Yagil 15 Dec ~13:16 PT (go on the proposal) "an efficiency-against-objects curve per bin x region, scanning a pull
cut and a direction cut on the stored ntuples, with the cut derived on even events and tested on odd". Study README: ../README.md.

The segment rows are built exactly as y_conditions.load() builds them (studies/io-match/2026-12-14-y-conditions/code), with the
same row order, so that the DT/CSC rows can be checked row by row against ptbinned-windows segments.csv.gz. Added columns:
  sdx, sdy        signed io_seg_dx, io_seg_dy (segment x - track x in the chamber, cm)
  pullx, pully    io_seg_pullx, io_seg_pully = d / hypot(segment error, propagated track error); -999 when an error is 0
  nhit, nown      io_seg_nhit (hits of the segment), io_seg_nown (hits owned by the best signal truth muon)
  mask, hasphi    io_seg_mask (arbitration), io_seg_hasphi
  ring            io_ch_ring (DT: wheel, CSC: ring, GEM: ring)
  xerr, yerr      io_ch_xerr, io_ch_yerr (propagated track errors in the chamber, cm)
  edgex, edgey    io_ch_edgex, io_ch_edgey (distance to the chamber edge, negative inside)
  nseg, nrh10     io_ch_nseg, io_ch_nrh10 (rechits within 10 cm in x of the track, DT/CSC, -1 otherwise)
GEM rows (det 3) are written to gem.csv.gz (track, station, ring, dx, pullx), not to the DT/CSC table.
tracks_extra.csv.gz: every track with a DT/CSC/GEM row: trk_q, trk_dxy, trk_dz, trk_nhits, trk_phi and, when the track is
linked to a signal-interaction truth muon (trk_tp >= 0), that muon's tp_pt, tp_eta, tp_q, production radius r and z, motherId.
The ntuple stores truth only for muons of the signal interaction (|pdgId| 13, bunch crossing 0, event 0, tp pT > 0.5):
pdgId of other particles and pileup truth are not stored.
usage: extract_pd.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, pandas as pd, awkward as ak

BR = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_dxy', 'trk_dz', 'trk_nhits', 'trk_tp',
      'tp_pt', 'tp_eta', 'tp_q', 'tp_vx', 'tp_vy', 'tp_vz', 'tp_motherId',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_xerr', 'io_ch_yerr', 'io_ch_edgex', 'io_ch_edgey',
      'io_ch_nseg', 'io_ch_nrh10',
      'io_seg_ch', 'io_seg_dx', 'io_seg_dy', 'io_seg_pullx', 'io_seg_pully', 'io_seg_haszed', 'io_seg_hasphi', 'io_seg_mask',
      'io_seg_tp', 'io_seg_nhit', 'io_seg_nown']


def flat(x, t=np.float64):
    return np.asarray(ak.flatten(x)).astype(t)


def one(lab, f):
    a = uproot.open(f)['probe/t'].arrays(BR)
    fb = os.path.basename(f)
    nev = len(a); evt = np.asarray(a.evt).astype(np.int64)
    prompt = (a.tp_pt > 2) & (abs(a.tp_eta) < 2.4) & (np.hypot(a.tp_vx, a.tp_vy) < 1)
    nseg = np.asarray(ak.num(a.io_seg_dx)); sev = np.repeat(np.arange(nev), nseg)
    nch = np.asarray(ak.num(a.io_ch_trk)); choff = np.concatenate([[0], np.cumsum(nch)[:-1]])
    g = choff[sev] + flat(a.io_seg_ch, np.int64)
    ctrk = flat(a.io_ch_trk, np.int64)[g]
    ntrk = np.asarray(ak.num(a.trk_pt)); toff = np.concatenate([[0], np.cumsum(ntrk)[:-1]])
    gt = toff[sev] + ctrk
    ttp = flat(a.trk_tp, np.int64)[gt]
    npt = np.asarray(ak.num(a.tp_pt)); poff = np.concatenate([[0], np.cumsum(npt)[:-1]])
    pfl = flat(prompt, bool); isp = np.zeros(len(ttp), bool); ok = ttp >= 0
    isp[ok] = pfl[poff[sev[ok]] + ttp[ok]]
    sdx = flat(a.io_seg_dx); sdy = flat(a.io_seg_dy)
    s = pd.DataFrame({'sample': lab, 'file': fb, 'ev': sev, 'evt': evt[sev], 'trk': ctrk,
                      'det': flat(a.io_ch_det, np.int64)[g], 'st': flat(a.io_ch_st, np.int64)[g],
                      'ring': flat(a.io_ch_ring, np.int64)[g],
                      'dx': np.abs(sdx), 'dy': np.abs(sdy), 'sdx': sdx, 'sdy': sdy,
                      'pullx': flat(a.io_seg_pullx), 'pully': flat(a.io_seg_pully),
                      'haszed': flat(a.io_seg_haszed, np.int64), 'hasphi': flat(a.io_seg_hasphi, np.int64),
                      'mask': flat(a.io_seg_mask, np.int64), 'stp': flat(a.io_seg_tp, np.int64),
                      'nhit': flat(a.io_seg_nhit, np.int64), 'nown': flat(a.io_seg_nown, np.int64),
                      'xerr': flat(a.io_ch_xerr)[g], 'yerr': flat(a.io_ch_yerr)[g],
                      'edgex': flat(a.io_ch_edgex)[g], 'edgey': flat(a.io_ch_edgey)[g],
                      'nseg': flat(a.io_ch_nseg, np.int64)[g], 'nrh10': flat(a.io_ch_nrh10, np.int64)[g],
                      'trk_tp': ttp, 'trk_pt': flat(a.trk_pt)[gt], 'trk_eta': flat(a.trk_eta)[gt],
                      'cls': np.where(ttp < 0, 0, np.where(isp, 1, 2))})
    s['own'] = ((s.stp == s.trk_tp) & (s.trk_tp >= 0)).astype(int)
    s['measy'] = ((s.det == 2) | ((s.det == 1) & (s.haszed == 1))).astype(int)
    gem = s[s.det == 3][['sample', 'file', 'ev', 'evt', 'trk', 'st', 'ring', 'dx', 'sdx', 'pullx', 'own', 'cls']].copy()
    seg = s[(s.det == 1) | (s.det == 2)].copy()
    # tracks with any io row
    keys = s[['ev', 'trk']].drop_duplicates()
    e_, k_ = keys.ev.values, keys.trk.values
    gk = toff[e_] + k_
    tq = flat(a.trk_q, np.int64)[gk]; tp_ = flat(a.trk_tp, np.int64)[gk]
    T = pd.DataFrame({'sample': lab, 'file': fb, 'ev': e_, 'evt': evt[e_], 'trk': k_,
                      'trk_pt': flat(a.trk_pt)[gk], 'trk_eta': flat(a.trk_eta)[gk], 'trk_phi': flat(a.trk_phi)[gk],
                      'trk_q': tq, 'trk_dxy': flat(a.trk_dxy)[gk], 'trk_dz': flat(a.trk_dz)[gk],
                      'trk_nhits': flat(a.trk_nhits, np.int64)[gk], 'trk_tp': tp_})
    ok = tp_ >= 0
    gp = poff[e_[ok]] + tp_[ok]
    for c, br, t in (('tp_pt', 'tp_pt', float), ('tp_eta', 'tp_eta', float), ('tp_q', 'tp_q', np.int64),
                     ('tp_motherId', 'tp_motherId', np.int64), ('tp_vz', 'tp_vz', float)):
        v = np.full(len(T), np.nan); v[ok] = flat(a[br], t)[gp]; T[c] = v
    v = np.full(len(T), np.nan); v[ok] = np.hypot(flat(a.tp_vx)[gp], flat(a.tp_vy)[gp]); T['tp_r'] = v
    return seg, gem, T


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    S, G, T = [], [], []
    for x in sys.argv[2:]:
        lab, f = x.split('=', 1)
        s, g, t = one(lab, f)
        print(f'{lab} {os.path.basename(f)}: {len(s)} DT/CSC rows, {len(g)} GEM rows, {len(t)} tracks', flush=True)
        S.append(s); G.append(g); T.append(t)
    cols = ['sample', 'file', 'ev', 'evt', 'trk', 'det', 'st', 'ring', 'dx', 'dy', 'sdx', 'sdy', 'pullx', 'pully', 'measy', 'own',
            'cls', 'hasphi', 'haszed', 'mask', 'nhit', 'nown', 'xerr', 'yerr', 'edgex', 'edgey', 'nseg', 'nrh10', 'trk_pt', 'trk_eta']
    pd.concat(S, ignore_index=True)[cols].to_csv(f'{out}/segments_pd.csv.gz', index=False, float_format='%.6g')
    pd.concat(G, ignore_index=True).to_csv(f'{out}/gem.csv.gz', index=False, float_format='%.6g')
    pd.concat(T, ignore_index=True).to_csv(f'{out}/tracks_extra.csv.gz', index=False, float_format='%.6g')
    print('EXTRACT END ok', flush=True)


if __name__ == '__main__':
    main()
