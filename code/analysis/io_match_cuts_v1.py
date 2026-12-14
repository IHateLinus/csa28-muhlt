#!/usr/bin/env python3
"""Inside-out segment matching cut, pilot study v1 (14 Dec 2026).

A. Yagil 14 Dec 2026, "1+2 but lets see the results of the pilot": compare on the pilot ntuples
  option 1  a |dx| cut per station (det, station)
  option 2  a |dx| cut per station that scales with momentum, cut = sqrt(a^2 + (k/p)^2)
against the release dx-only 3 cm cut and no cut (the 50 cm job window). Inside-out only: trk_, tp_, io_ branches.

Definitions (my choices, shown to him with the results):
  per chamber crossed, the segment with the smallest |dx| is the candidate (one per chamber)
  muon track: trk_tp >= 0 for a prompt truth muon (r < 1 cm, pT > 2, |eta| < 2.4); other track: trk_tp < 0
  cuts derived on even events from muon tracks only, tested on odd events
  option 1: cut = 95% quantile of candidate |dx| of muon tracks in that station
  option 2: per station, 95% quantile of |dx| in momentum bins, fit q95(p) = sqrt(a^2 + (k/p)^2)
  a station is matched when one of its chambers has a candidate inside the cut
Reports, on odd events, per sample: muons with >= 1 and >= 2 matched DT/CSC stations, other tracks (pT > 2)
with >= 1 and >= 2, with counts.
usage: io_match_cuts_v1.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np
import awkward as ak
import uproot
from scipy.optimize import curve_fit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BR = ['evt', 'trk_pt', 'trk_eta', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_dx']
STATIONS = [(d, s) for d in (1, 2) for s in (1, 2, 3, 4)]
SNAME = {(d, s): f"{'DT' if d == 1 else 'CSC'}{s}" for d, s in STATIONS}


def candidates(a, sample):
    """rows: sample, event, evt parity, track, is_muon_track, p, det, station, min |dx| in that chamber"""
    rows = []
    for e in range(len(a)):
        ttp = np.asarray(a.trk_tp[e]); pt = np.asarray(a.trk_pt[e]); eta = np.asarray(a.trk_eta[e])
        prompt = set()
        for t in range(len(a.tp_pt[e])):
            if a.tp_pt[e][t] > 2 and abs(a.tp_eta[e][t]) < 2.4 and np.hypot(a.tp_vx[e][t], a.tp_vy[e][t]) < 1:
                prompt.add(t)
        cht = np.asarray(a.io_ch_trk[e]); chd = np.asarray(a.io_ch_det[e]); chs = np.asarray(a.io_ch_st[e])
        best = {}
        for k, c in enumerate(np.asarray(a.io_seg_ch[e])):
            v = abs(float(a.io_seg_dx[e][k]))
            best[c] = min(best.get(c, 1e9), v)
        for c, v in best.items():
            d = int(chd[c])
            if d not in (1, 2):
                continue
            j = int(cht[c])
            mu = 1 if (ttp[j] >= 0 and int(ttp[j]) in prompt) else (0 if ttp[j] < 0 else -1)  # -1: non-prompt truth muon
            rows.append((sample, e, int(a.evt[e]) % 2, j, mu, pt[j] * np.cosh(eta[j]), d, int(chs[c]), v))
    return rows


def qfit(p, a, k):
    return np.sqrt(a * a + (k / p) ** 2)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    data = {}
    for arg in sys.argv[2:]:
        lab, f = arg.split('=', 1)
        data[lab] = uproot.open(f)['probe/t'].arrays(BR)
    rows = []
    for lab, a in data.items():
        rows += candidates(a, lab)
    R = np.array([r[1:] for r in rows], float)  # e, parity, trk, mu, p, det, st, dx
    S = np.array([r[0] for r in rows])
    lines = [f'io match cuts v1, pilot: {", ".join(f"{k} {len(v)} events" for k, v in data.items())}',
             'candidates: smallest |dx| segment per chamber crossed; cuts derived on even events (muon tracks), tested on odd']
    train = (R[:, 1] == 0) & (R[:, 3] == 1)
    cut1, fit2 = {}, {}
    fig, axs = plt.subplots(2, 4, figsize=(18, 8))
    for i, (d, s) in enumerate(STATIONS):
        m = train & (R[:, 5] == d) & (R[:, 6] == s)
        v, p = R[m, 7], R[m, 4]
        cut1[(d, s)] = float(np.percentile(v, 95)) if len(v) >= 10 else np.nan
        # option 2: q95 in momentum bins with >= 10 entries
        edges = np.quantile(p, np.linspace(0, 1, 6)) if len(p) >= 30 else np.array([])
        pc, qc, nc = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            mm = (p >= lo) & (p <= hi)
            if mm.sum() >= 10:
                pc.append(np.median(p[mm])); qc.append(np.percentile(v[mm], 95)); nc.append(int(mm.sum()))
        if len(pc) >= 3:
            (fa, fk), _ = curve_fit(qfit, np.array(pc), np.array(qc), p0=[1.0, 50.0], bounds=([0, 0], [50, 5000]))
            fit2[(d, s)] = (abs(fa), abs(fk))
        else:
            fit2[(d, s)] = (np.nan, np.nan)
        ax = axs[i // 4, i % 4]
        ax.scatter(p, v, s=6, alpha=0.5, label=f'muon tracks, even events N={len(v)}')
        if pc:
            ax.plot(pc, qc, 'ko', label='95% quantile per p bin')
        xx = np.linspace(max(2, p.min() if len(p) else 2), p.max() if len(p) else 100, 200)
        if not np.isnan(fit2[(d, s)][0]):
            ax.plot(xx, qfit(xx, *fit2[(d, s)]), 'r-', label=f'option 2 a={fit2[(d, s)][0]:.2f} k={fit2[(d, s)][1]:.0f}')
        if not np.isnan(cut1[(d, s)]):
            ax.axhline(cut1[(d, s)], color='g', linestyle='--', label=f'option 1 {cut1[(d, s)]:.1f} cm')
        ax.axhline(3, color='0.4', linestyle=':', label='release 3 cm')
        ax.set_xscale('log'); ax.set_ylim(0, 52); ax.set_xlabel('track p [GeV]'); ax.set_ylabel('smallest |dx| in chamber [cm]')
        ax.set_title(SNAME[(d, s)], fontsize=10); ax.legend(fontsize=7)
    fig.suptitle(f'Pilot {", ".join(data)}, PU200 D128, prompt muon tracks, even events, 50 cm job window (no point is above it)', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/cuts_vs_p.png', dpi=100); plt.close(fig)
    lines.append('option 1 cut [cm] per station: ' + ', '.join(f'{SNAME[k]} {v:.1f}' for k, v in cut1.items()))
    lines.append('option 2 (a [cm], k [cm GeV]) per station: ' + ', '.join(f'{SNAME[k]} ({v[0]:.2f}, {v[1]:.0f})' for k, v in fit2.items()))

    def passes(opt, d, s, p, dx):
        if opt == 'release 3 cm':
            return dx < 3
        if opt == 'no cut (50 cm)':
            return dx < 50
        if opt == 'option 1':
            c = cut1[(d, s)]
            return dx < c if not np.isnan(c) else dx < 50
        a, k = fit2[(d, s)]
        return dx < qfit(p, a, k) if not np.isnan(a) else dx < 50

    OPTS = ['release 3 cm', 'option 1', 'option 2', 'no cut (50 cm)']
    lines.append('test (odd events). per sample: muons = prompt truth muons with a general track pT > 2 (odd events); '
                 'other = tracks pT > 2 with trk_tp < 0 (odd events)')
    lines.append('sample,option,muons,mu_ge1,mu_ge2,other_tracks,oth_ge1,oth_ge2')
    tab = []
    for lab, a in data.items():
        # denominators
        nmu, noth = 0, 0
        keys_mu, keys_oth = set(), set()
        for e in range(len(a)):
            if int(a.evt[e]) % 2 != 1:
                continue
            ttp = np.asarray(a.trk_tp[e]); pt = np.asarray(a.trk_pt[e])
            for t in range(len(a.tp_pt[e])):
                if a.tp_pt[e][t] > 2 and abs(a.tp_eta[e][t]) < 2.4 and np.hypot(a.tp_vx[e][t], a.tp_vy[e][t]) < 1:
                    j = int(a.tp_trk[e][t])
                    if j >= 0 and pt[j] > 2:
                        keys_mu.add((e, j))
            for j in np.where((ttp < 0) & (pt > 2))[0]:
                keys_oth.add((e, int(j)))
        mm = (S == lab) & (R[:, 1] == 1)
        for opt in OPTS:
            st = {}
            for r in R[mm]:
                e, _, j, mu, p, d, s, dx = r
                if passes(opt, int(d), int(s), p, dx):
                    st.setdefault((int(e), int(j)), set()).add((int(d), int(s)))
            m1 = sum(1 for k in keys_mu if len(st.get(k, ())) >= 1); m2 = sum(1 for k in keys_mu if len(st.get(k, ())) >= 2)
            o1 = sum(1 for k in keys_oth if len(st.get(k, ())) >= 1); o2 = sum(1 for k in keys_oth if len(st.get(k, ())) >= 2)
            lines.append(f'{lab},{opt},{len(keys_mu)},{m1},{m2},{len(keys_oth)},{o1},{o2}')
            tab.append((lab, opt, len(keys_mu), m1, m2, len(keys_oth), o1, o2))
    open(f'{out}/summary.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
