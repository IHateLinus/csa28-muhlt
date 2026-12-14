#!/usr/bin/env python3
"""Low-pT inside-out matching, first look at the variables (14 Dec 2026). Measurement only, no cut chosen.

A. Yagil 14 Dec 2026: three pT regions handled separately (low < 10, medium 10-200, high > 200 GeV, rough); low pT gets its own
looser dx window plus anti-fake cuts ("agree" at about 12:06 PT to doing this study next).
Same ntuples as ../2026-12-14-y-conditions. DT and CSC only. Tracks with pT in [2,5), [5,10), [10,15) GeV.
Classes: muon tracks (track of a prompt signal muon) and other tracks (trk_tp < 0). Window: |dx| < 50 cm (the ntuple window).
Per track and station: best segment = smallest |dx|; its |dx|, |pull x|, |dy| (segments measuring y only).
Per track: number of DT/CSC stations with a segment; number with |pull x| < 3 [reference line only, not a cut].
usage: lowpt_vars.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../2026-12-14-y-conditions/code'))
import y_conditions as v1
v1.BR.append('io_seg_pullx')
PTB = [(2, 5), (5, 10), (10, 15)]


def load(lab, f):
    s, m, o = v1.load(lab, f)
    a = uproot.open(f)['probe/t'].arrays(['io_seg_pullx', 'io_ch_det'])
    # v1.load keeps DT/CSC rows of the flat segment arrays; rebuild the same mask to attach pullx
    nseg = np.asarray(ak.num(a.io_seg_pullx)); px = np.asarray(ak.flatten(a.io_seg_pullx)).astype(float)
    s['pullx'] = px[s.index.values]
    return s, m, o


def hist_uo(ax, x, bins, label, color, dens=True):
    lo, hi = bins[0], bins[-1]; x = np.asarray(x)
    u, o = int((x < lo).sum()), int((x >= hi).sum()); w = bins[1] - bins[0]
    xb = np.concatenate([[lo - w], bins, [hi + w]])
    h = np.histogram(np.clip(x, lo - w / 2, hi + w / 2), xb)[0].astype(float)
    if dens and h.sum() > 0:
        h /= h.sum()
    ax.stairs(h, xb, color=color, label=f'{label} N={len(x)}, under {u}, over {o}')
    for e in (lo, hi):
        ax.axvline(e, ls=':', c='grey', lw=0.8)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    S = [load(*x.split('=', 1))[0] for x in sys.argv[2:]]
    s = pd.concat(S, ignore_index=True)  # unique index: idxmin labels must not repeat across samples
    s = s[(s.cls == 0) | (s.cls == 1)]
    s = s[(s.trk_pt >= 2) & (s.trk_pt < 15)]
    s['apx'] = np.where(s.pullx > -998, np.abs(s.pullx), np.nan)
    key = ['sample', 'ev', 'trk', 'det', 'st']
    best = s.loc[s.groupby(key).dx.idxmin()].copy()
    best['dy_m'] = np.where(best.measy, best.dy, np.nan)
    best['ptbin'] = pd.cut(best.trk_pt, [2, 5, 10, 15], right=False)
    best.to_csv(f'{out}/station_best.csv.gz', index=False, float_format='%.4g')
    trk = best.groupby(['sample', 'ev', 'trk']).agg(cls=('cls', 'first'), trk_pt=('trk_pt', 'first'), trk_eta=('trk_eta', 'first'),
                                                   nst=('st', 'size'), nst_p3=('apx', lambda x: int((x < 3).sum()))).reset_index()
    trk.to_csv(f'{out}/track_table.csv.gz', index=False, float_format='%.4g')
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    P('Tracks with >= 1 DT/CSC station in the 50 cm window, by pT bin: muon tracks / other tracks (all 4 samples, all events)')
    for lo, hi in PTB:
        t = trk[(trk.trk_pt >= lo) & (trk.trk_pt < hi)]
        P(f'  [{lo},{hi}) GeV: muons {int((t.cls==1).sum())}, other {int((t.cls==0).sum())}')
        for c, nm in ((1, 'muon'), (0, 'other')):
            tt = t[t.cls == c]
            P(f'     {nm}: nst distribution ' + ' '.join(f'{k}:{v}' for k, v in tt.nst.value_counts().sort_index().items())
              + ' | nst with |pullx|<3 ' + ' '.join(f'{k}:{v}' for k, v in tt.nst_p3.value_counts().sort_index().items()))
    rep.close()
    vars_ = [('dx', np.linspace(0, 50, 51), '|dx| best segment [cm]'), ('apx', np.linspace(0, 20, 41), '|pull x| best segment'),
             ('dy_m', np.linspace(0, 60, 61), '|dy| best segment, y measured [cm]')]
    for det, dn in ((1, 'DT'), (2, 'CSC')):
        fig, axs = plt.subplots(3, 3, figsize=(18, 12))
        for i, (lo, hi) in enumerate(PTB):
            b = best[(best.det == det) & (best.trk_pt >= lo) & (best.trk_pt < hi)]
            for j, (v, bins, xl) in enumerate(vars_):
                ax = axs[i, j]
                for c, nm, col in ((1, 'muon tracks', 'C0'), (0, 'other tracks', 'C3')):
                    x = b[b.cls == c][v].dropna()
                    hist_uo(ax, x, bins, nm, col)
                ax.set_yscale('log'); ax.set_xlabel(xl); ax.set_ylabel('fraction of stations'); ax.set_title(f'{dn}, track pT {lo}-{hi} GeV')
                ax.legend(fontsize=7)
        fig.suptitle(f'{dn} stations, best segment per track and station (smallest |dx|), |dx| window 50 cm. SingleMuPt10, SingleMuPt100, ZMM, '
                     'BsToMuMu pooled, PU200 D128, all events. Unit area', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/vars_{dn}.png', dpi=100); plt.close(fig)
    fig, axs = plt.subplots(2, 3, figsize=(18, 8))
    for i, (lo, hi) in enumerate(PTB):
        t = trk[(trk.trk_pt >= lo) & (trk.trk_pt < hi)]
        for j, v in enumerate(('nst', 'nst_p3')):
            ax = axs[j, i]
            for c, nm, col in ((1, 'muon tracks', 'C0'), (0, 'other tracks', 'C3')):
                hist_uo(ax, t[t.cls == c][v], np.arange(0, 9), nm, col)
            ax.set_yscale('log'); ax.set_title(f'track pT {lo}-{hi} GeV'); ax.legend(fontsize=7)
            ax.set_xlabel('DT/CSC stations with a segment' if v == 'nst' else 'DT/CSC stations with best |pull x| < 3')
    fig.suptitle('Per track, tracks with >= 1 DT/CSC station in the 50 cm |dx| window. 4 samples pooled, PU200 D128. Unit area', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/nstations.png', dpi=100); plt.close(fig)


if __name__ == '__main__':
    main()
