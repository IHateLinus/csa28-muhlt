#!/usr/bin/env python3
"""Inside-out matching sanity plots, v1 (14 Dec 2026).

Question (A. Yagil, 14 Dec 2026, "make plots of the entries to see if they make sense"): do the io_* branches of
probe-v11 (release HLT tracker-muon builder run on hltGeneralTracks, segment match |dx| < 3 cm only) look sensible?

Inside-out only. Reads trk_*, tp_* and io_* branches. No L1 and no outside-in branch is used.

Track classes (fixed by data, not a cut choice):
  muon track   trk_tp >= 0, the general track whose best truth match is a signal muon TrackingParticle
  other track  trk_tp < 0
Both with trk_pt > 2 GeV (the builder's own minimum).

usage: io_match_plots_v1.py <outdir> <label> <ntuple.root> [more.root ...]
Writes <outdir>/*.png and <outdir>/summary.txt. Reads only.
"""
import sys, os
import numpy as np
import awkward as ak
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DET = {1: 'DT', 2: 'CSC', 3: 'GEM'}
BR = ['trk_pt', 'trk_eta', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk', 'tp_nst_dt', 'tp_nst_csc',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_nseg', 'io_ch_edgex',
      'io_seg_ch', 'io_seg_dx', 'io_seg_pullx', 'io_seg_dy', 'io_seg_pully', 'io_seg_haszed', 'io_seg_mask']


def hist_uo(ax, v, nb, lo, hi, label, density=False, **kw):
    """Histogram with an explicit underflow bin left of lo and overflow bin right of hi (one bin width each, shaded),
    their counts written in the label (A. Yagil 14 Dec 2026: "always include in plots over/underflow bin/counts")."""
    v = np.asarray(v, float)
    w = (hi - lo) / nb
    nu, no = int(np.sum(v < lo)), int(np.sum(v > hi))
    vv = np.where(v < lo, lo - w / 2, np.where(v > hi, hi + w / 2, v))
    ax.hist(vv, bins=nb + 2, range=(lo - w, hi + w), histtype='step', density=density and len(v) > 0,
            label=f'{label} N={len(v)}, under {nu}, over {no}', **kw)
    # mark the two outer bins by thin dotted lines at lo and hi, no shading: each series keeps its own colour
    # in its under and overflow bins (A. Yagil 14 Dec 2026, "keep original colors")
    for x0 in (lo, hi):
        ax.axvline(x0, color='0.5', linestyle=':', linewidth=0.8)
    return nu, no


def load(files):
    arrs = [uproot.open(f)['probe/t'].arrays(BR) for f in files]
    return ak.concatenate(arrs)


def main():
    out, label, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    a = load(files)
    nev = len(a)
    sel = f'{label}, {nev} events, CMSSW_20_1_0_pre5 PU200 D128, tracks pT > 2 GeV'  # dx window added below
    lines = [f'io match plots v1: {label} {nev} events', f'files: {files}']

    # per chamber and per segment rows, flattened with event-local track index -> class
    rows_ch, rows_seg = [], []
    trk_cls = []  # per event: array of class per track (1 muon, 0 other)
    for e in range(nev):
        ttp = np.asarray(a.trk_tp[e]); tpt = np.asarray(a.trk_pt[e])
        cls = (ttp >= 0).astype(int)
        trk_cls.append(cls)
        cht = np.asarray(a.io_ch_trk[e]); chd = np.asarray(a.io_ch_det[e]); chs = np.asarray(a.io_ch_st[e])
        chn = np.asarray(a.io_ch_nseg[e])
        for i in range(len(cht)):
            rows_ch.append((e, cht[i], cls[cht[i]], chd[i], chs[i], chn[i], tpt[cht[i]]))
        sc = np.asarray(a.io_seg_ch[e])
        for k in range(len(sc)):
            i = sc[k]
            rows_seg.append((e, cht[i], cls[cht[i]], chd[i], chs[i], float(a.io_seg_dx[e][k]), float(a.io_seg_pullx[e][k]),
                             float(a.io_seg_dy[e][k]), int(a.io_seg_haszed[e][k])))
    ch = np.array(rows_ch, dtype=float).reshape(-1, 7)
    sg = np.array(rows_seg, dtype=float).reshape(-1, 9)
    lines.append(f'chamber rows {len(ch)}, segment rows {len(sg)}')
    sel += ', segment window |dx| < 3 cm' if len(sg) == 0 or np.max(np.abs(sg[:, 5])) <= 3.01 else ', segment window |dx| < 50 cm'

    DXR = 3.2 if len(sg) == 0 or np.max(np.abs(sg[:, 5])) <= 3.01 else 50.0  # job dx window 3 cm or wider
    # 1-3: dx, pull_x, dy per segment, by detector and track class
    for col, name, rng in ((5, 'dx [cm]', (-DXR, DXR)), (6, 'pull x', (-15, 15)), (7, 'dy [cm]', (-60, 60))):
        fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
        for ax, d in zip(axs, (1, 2, 3)):
            for c, lab, sty in ((1, 'muon track', '-'), (0, 'other track', '--')):
                m = (sg[:, 3] == d) & (sg[:, 2] == c)
                if name.startswith('dy'):
                    m &= (sg[:, 8] == 1) | (d != 1)  # DT: only segments with z information have a y
                v = sg[m, col]
                v = v[v > -998]
                hist_uo(ax, v, 64, rng[0], rng[1], lab, density=True, linestyle=sty)
            ax.set_title(f'{DET[d]} segments (outside the dotted lines: under and overflow bins)', fontsize=10); ax.set_xlabel(name); ax.set_ylabel('fraction per bin')
            ax.legend(fontsize=8)
        fig.suptitle(sel, fontsize=9); fig.tight_layout()
        fn = {'dx [cm]': 'seg_dx', 'pull x': 'seg_pullx', 'dy [cm]': 'seg_dy'}[name]
        fig.savefig(f'{out}/{fn}.png', dpi=110); plt.close(fig)

    # 3b: dx per station, muon tracks only, DT and CSC (range from the job's dx window: 3 cm or wider)
    dxmax = 3.2 if len(sg) == 0 or np.max(np.abs(sg[:, 5])) <= 3.01 else 50.0
    fig, axs = plt.subplots(2, 4, figsize=(18, 8))
    for r, d in enumerate((1, 2)):
        for c, s in enumerate((1, 2, 3, 4)):
            ax = axs[r, c]
            m = (sg[:, 3] == d) & (sg[:, 4] == s) & (sg[:, 2] == 1)
            v = sg[m, 5]
            q = np.percentile(np.abs(v), [68, 95]) if len(v) else [np.nan, np.nan]
            hist_uo(ax, v, 50, -dxmax, dxmax, 'muon tracks')
            ax.legend(fontsize=8)
            ax.set_title(f'{DET[d]} station {s}, muon tracks N={len(v)}, |dx| 68% {q[0]:.2f} 95% {q[1]:.2f} cm', fontsize=9)
            ax.set_xlabel('dx [cm]')
    fig.suptitle(sel + ', segments of muon tracks by station', fontsize=9); fig.tight_layout()
    fig.savefig(f'{out}/seg_dx_station.png', dpi=100); plt.close(fig)

    # 4: segments per crossed chamber
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
    for ax, d in zip(axs, (1, 2, 3)):
        for c, lab, sty in ((1, 'muon track', '-'), (0, 'other track', '--')):
            m = (ch[:, 3] == d) & (ch[:, 2] == c)
            v = ch[m, 5]
            hist_uo(ax, v, 8, -0.5, 7.5, f'{lab} chambers', density=True, linestyle=sty)
        ax.set_title(f'{DET[d]}: matched segments per crossed chamber (right of the dotted line: overflow, 8 or more)', fontsize=10); ax.set_xlabel('segments')
        ax.legend(fontsize=8)
    fig.suptitle(sel, fontsize=9); fig.tight_layout(); fig.savefig(f'{out}/ch_nseg.png', dpi=110); plt.close(fig)

    # 5: per prompt truth muon (r < 1 cm, pT > 2, |eta| < 2.4) with a general track: matched DT+CSC stations
    #    against DT+CSC stations with sim hits of the muon
    tab = np.zeros((5, 5), int)
    nmu = nmu_trk = nmu_io = 0
    for e in range(nev):
        for t in range(len(a.tp_pt[e])):
            if not (a.tp_pt[e][t] > 2 and abs(a.tp_eta[e][t]) < 2.4 and np.hypot(a.tp_vx[e][t], a.tp_vy[e][t]) < 1):
                continue
            nmu += 1
            j = int(a.tp_trk[e][t])
            if j < 0 or a.trk_pt[e][j] <= 2:
                continue
            nmu_trk += 1
            m = (ch[:, 0] == e) & (ch[:, 1] == j) & ((ch[:, 3] == 1) | (ch[:, 3] == 2)) & (ch[:, 5] > 0)
            st = {(int(x[3]), int(x[4])) for x in ch[m]}
            if st:
                nmu_io += 1
            nsim = min(4, int(a.tp_nst_dt[e][t]) + int(a.tp_nst_csc[e][t]))
            tab[min(4, len(st)), nsim] += 1
    lines.append(f'prompt truth muons pT>2 |eta|<2.4: {nmu}; with a general track pT>2: {nmu_trk}; '
                 f'with >=1 matched DT/CSC segment: {nmu_io}')
    lines.append('matched DT+CSC stations (rows 0..4+) vs stations with sim hits DT+CSC (cols 0..4+):')
    for r in range(5):
        lines.append('  ' + ' '.join(f'{x:5d}' for x in tab[r]))
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    ax.imshow(tab, origin='lower', cmap='Blues')
    for r in range(5):
        for c in range(5):
            ax.text(c, r, str(tab[r, c]), ha='center', va='center', fontsize=10)
    ax.set_xlabel('DT+CSC stations with sim hits of the muon (4 = 4 or more)')
    ax.set_ylabel('DT+CSC stations with a matched segment')
    ax.set_title(f'Prompt truth muons with a general track, N={nmu_trk}', fontsize=10)
    fig.suptitle(sel, fontsize=8); fig.tight_layout(); fig.savefig(f'{out}/mu_stations.png', dpi=110); plt.close(fig)

    # 6: fraction of tracks with >=1 matched DT/CSC segment against track pT
    edges = np.array([2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 100, 1000])
    fig, ax = plt.subplots(figsize=(7, 5))
    for c, lab, mk in ((1, 'muon track', 'o'), (0, 'other track', 's')):
        num = np.zeros(len(edges) - 1); den = np.zeros(len(edges) - 1)
        for e in range(nev):
            pt = np.asarray(a.trk_pt[e]); cl = trk_cls[e]
            m = (cl == c) & (pt > 2)
            has = np.zeros(len(pt), bool)
            sel_ch = (ch[:, 0] == e) & ((ch[:, 3] == 1) | (ch[:, 3] == 2)) & (ch[:, 5] > 0)
            has[ch[sel_ch, 1].astype(int)] = True
            den += np.histogram(pt[m], edges)[0]; num += np.histogram(pt[m & has], edges)[0]
        nover = sum(int(np.sum((trk_cls[e] == c) & (np.asarray(a.trk_pt[e]) > edges[-1]))) for e in range(nev))
        x = np.sqrt(edges[:-1] * edges[1:])
        ok = den > 0
        f = np.where(ok, num / np.maximum(den, 1), np.nan)
        err = np.where(ok, np.sqrt(np.maximum(f * (1 - f), 0) / np.maximum(den, 1)), np.nan)
        ax.errorbar(x[ok], f[ok], yerr=err[ok], fmt=mk, label=f'{lab} (tracks {int(den.sum())}, matched {int(num.sum())}, over {edges[-1]} GeV {nover})')
        lines.append(f'{lab}: per pT bin {list(zip(edges[:-1].tolist(), num.astype(int).tolist(), den.astype(int).tolist()))}')
    ax.set_xscale('log'); ax.set_ylim(-0.02, 1.05); ax.set_xlabel('track pT [GeV]')
    ax.set_ylabel('fraction with >= 1 matched DT/CSC segment'); ax.legend(fontsize=8)
    ax.set_title('Error bars binomial, sqrt(f(1-f)/N)', fontsize=9)
    fig.suptitle(sel, fontsize=8); fig.tight_layout(); fig.savefig(f'{out}/frac_vs_pt.png', dpi=110); plt.close(fig)

    open(f'{out}/summary.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
