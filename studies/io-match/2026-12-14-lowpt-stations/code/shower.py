#!/usr/bin/env python3
"""Shower measures per candidate track and station, from the stored ntuple (14 Dec 2026).

A. Yagil 14 Dec 2026 about 14:04 PT: "these BGs will have a 'shower' of hits not just a segment.." "so we may use these."
The ntuple stores no raw hit counts. Available per crossed chamber: io_ch_nseg (segments in the chamber, as stored by the
probe), and per segment in the 50 cm window: io_seg_nhit. Per (track, det, station), over the chambers it crosses:
  ch_nseg  = max io_ch_nseg,  nseg_win = number of segments in the window,  nhit_best = nhit of the segment with smallest |dx|.
Joined to out/per_track.csv on (file, ev, trk). usage: shower.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, uproot, awkward as ak, pandas as pd


def flat(x, t=np.float64):
    return np.asarray(ak.flatten(x)).astype(t)


def one(lab, f):
    a = uproot.open(f)['probe/t'].arrays(['io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_nseg', 'io_seg_ch', 'io_seg_dx',
                                          'io_seg_nhit'])
    nev = len(a)
    nch = np.asarray(ak.num(a.io_ch_trk)); cev = np.repeat(np.arange(nev), nch)
    ch = pd.DataFrame({'ev': cev, 'trk': flat(a.io_ch_trk, np.int64), 'det': flat(a.io_ch_det, np.int64),
                       'st': flat(a.io_ch_st, np.int64), 'ch_nseg': flat(a.io_ch_nseg, np.int64)})
    choff = np.concatenate([[0], np.cumsum(nch)[:-1]])
    nseg = np.asarray(ak.num(a.io_seg_dx)); sev = np.repeat(np.arange(nev), nseg)
    g = choff[sev] + flat(a.io_seg_ch, np.int64)
    sg = pd.DataFrame({'ev': sev, 'trk': ch.trk.values[g], 'det': ch.det.values[g], 'st': ch.st.values[g],
                       'adx': np.abs(flat(a.io_seg_dx)), 'nhit': flat(a.io_seg_nhit, np.int64)})
    k = ['ev', 'trk', 'det', 'st']
    A = ch.groupby(k).ch_nseg.max().rename('ch_nseg')
    B = sg.groupby(k).size().rename('nseg_win')
    C = sg.sort_values('adx').groupby(k).nhit.first().rename('nhit_best')
    t = pd.concat([A, B, C], axis=1).reset_index()
    t['file'] = os.path.basename(f); t['sample'] = lab
    return t[(t.det == 1) | (t.det == 2)]


def main():
    out = sys.argv[1]
    S = pd.concat([one(*x.split('=', 1)) for x in sys.argv[2:]], ignore_index=True)
    T = pd.read_csv(f'{out}/per_track.csv')
    M = T.merge(S, on=['sample', 'file', 'ev', 'trk'], how='left')
    M.to_csv(f'{out}/per_track_station_shower.csv', index=False, float_format='%.4g')
    print(f'{len(T)} tracks, {len(M)} track-station rows written')


if __name__ == '__main__':
    main()
