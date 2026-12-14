#!/usr/bin/env python3
"""CSC station 1 |dx| tail of inside-out matched segments (muhlt, 14 Dec 2026).

Question: in SingleMuPt10, why do segments matched to true-muon HLT general tracks in CSC station 1 show a tail of
large |dx| (10 to 35 cm), and what is it.

Input: probe-v11b-pilot ntuples (tree probe/t), ioMaxAbsDx = 50 cm.
Selection (fixed by the request): trk_tp >= 0, tp prompt (sqrt(vx^2+vy^2) < 1 cm), trk_pt > 2, io_ch_det == 2,
io_ch_st == 1. Per chamber row: the segment with smallest |dx| ("best").
Ownership of the best segment: own (io_seg_tp == trk_tp), other (io_seg_tp >= 0 and != trk_tp), none (io_seg_tp == -1).

Writes, per sample, into ../out/<sample>/: chambers.csv (one row per selected chamber row, the table behind every
number), segments.csv (all segments of those chamber rows), summary.txt (counts and quantiles), plots.
Usage: csc1_tail.py <sample> [<sample> ...]   sample in singlemupt10, singlemupt100, zmm, bstomumu
"""
import os
import sys

import awkward as ak
import matplotlib
import numpy as np
import uproot

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

INDIR = '/ceph/users/yagil/muhlt/probe-v11b-pilot'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out')
TAIL = 10.0  # cm, tail definition from the request
PBINS = [0, 20, 30, 40, 60, 100, 200, 400, 1e9]  # track p bins in GeV, my choice (README)

BR = ['run', 'evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy',
      'tp_trk', 'tp_nst_csc', 'tp_ncsc',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_x', 'io_ch_y', 'io_ch_xerr', 'io_ch_yerr',
      'io_ch_edgex', 'io_ch_edgey', 'io_ch_nseg',
      'io_seg_ch', 'io_seg_dx', 'io_seg_pullx', 'io_seg_dy', 'io_seg_pully', 'io_seg_mask', 'io_seg_hasphi',
      'io_seg_haszed', 'io_seg_tp', 'io_seg_nhit', 'io_seg_nown']


def hist_uo(ax, v, nb, lo, hi, label, **kw):
    """Copy of hist_uo of io_match_plots_v1.py: under and overflow bins drawn one bin width outside, in the series'
    own colour, counts in the label."""
    v = np.asarray(v, float)
    w = (hi - lo) / nb
    nu, no = int(np.sum(v < lo)), int(np.sum(v > hi))
    vv = np.where(v < lo, lo - w / 2, np.where(v > hi, hi + w / 2, v))
    ax.hist(vv, bins=nb + 2, range=(lo - w, hi + w), histtype='step', label=f'{label} N={len(v)}, under {nu}, over {no}',
            **kw)
    for x0 in (lo, hi):
        ax.axvline(x0, color='0.5', linestyle=':', linewidth=0.8)


def flatten(sample):
    f = uproot.open(f'{INDIR}/{sample}_numEvent500.root')
    a = f['probe/t'].arrays(BR, library='ak')
    nev = len(a)
    ch_rows, seg_rows = [], []
    for ie in range(nev):
        e = a[ie]
        chtrk = np.asarray(e.io_ch_trk)
        if len(chtrk) == 0:
            continue
        segch = np.asarray(e.io_seg_ch)
        trk_tp = np.asarray(e.trk_tp)
        tvx, tvy = np.asarray(e.tp_vx), np.asarray(e.tp_vy)
        for r in range(len(chtrk)):
            if not (e.io_ch_det[r] == 2 and e.io_ch_st[r] == 1):
                continue
            ti = int(chtrk[r])
            tp = int(trk_tp[ti])
            if tp < 0:
                continue
            if np.hypot(tvx[tp], tvy[tp]) >= 1.0:
                continue
            pt = float(e.trk_pt[ti])
            if pt <= 2.0:
                continue
            eta = float(e.trk_eta[ti])
            ss = np.nonzero(segch == r)[0]
            base = dict(sample=sample, ie=ie, run=int(e.run), evt=int(e.evt), trk=ti, tp=tp, trk_pt=pt, trk_eta=eta,
                        trk_phi=float(e.trk_phi[ti]), trk_q=int(e.trk_q[ti]), trk_p=pt * np.cosh(eta),
                        tp_pt=float(e.tp_pt[tp]), tp_eta=float(e.tp_eta[tp]), ntp=len(e.tp_pt),
                        tp_nst_csc=int(e.tp_nst_csc[tp]), tp_ncsc=int(e.tp_ncsc[tp]),
                        row=r, ring=int(e.io_ch_ring[r]), ch_x=float(e.io_ch_x[r]), ch_y=float(e.io_ch_y[r]),
                        ch_xerr=float(e.io_ch_xerr[r]), edgex=float(e.io_ch_edgex[r]), edgey=float(e.io_ch_edgey[r]),
                        nseg=int(e.io_ch_nseg[r]))
            # all segments of this chamber row
            best, own_any, own_best_dx = -1, 0, np.nan
            for s in ss:
                dx = float(e.io_seg_dx[s])
                stp = int(e.io_seg_tp[s])
                cls = 'own' if stp == tp else ('other' if stp >= 0 else 'none')
                seg_rows.append(dict(sample=sample, ie=ie, evt=int(e.evt), trk=ti, row=r, ring=base['ring'], seg=int(s),
                                     dx=dx, dy=float(e.io_seg_dy[s]), pullx=float(e.io_seg_pullx[s]),
                                     mask=int(e.io_seg_mask[s]), hasphi=int(e.io_seg_hasphi[s]),
                                     haszed=int(e.io_seg_haszed[s]), seg_tp=stp, cls=cls, nhit=int(e.io_seg_nhit[s]),
                                     nown=int(e.io_seg_nown[s])))
                if cls == 'own':
                    own_any += 1
                    if np.isnan(own_best_dx) or abs(dx) < abs(own_best_dx):
                        own_best_dx = dx
                if best < 0 or abs(dx) < abs(float(e.io_seg_dx[best])):
                    best = int(s)
            rec = dict(base)
            if best >= 0:
                stp = int(e.io_seg_tp[best])
                rec.update(best_dx=float(e.io_seg_dx[best]), best_dy=float(e.io_seg_dy[best]),
                           best_cls='own' if stp == tp else ('other' if stp >= 0 else 'none'), best_tp=stp,
                           best_nhit=int(e.io_seg_nhit[best]), best_nown=int(e.io_seg_nown[best]),
                           best_hasphi=int(e.io_seg_hasphi[best]), best_haszed=int(e.io_seg_haszed[best]),
                           best_mask=int(e.io_seg_mask[best]))
            else:
                rec.update(best_dx=np.nan, best_dy=np.nan, best_cls='noseg', best_tp=-9, best_nhit=0, best_nown=0,
                           best_hasphi=0, best_haszed=0, best_mask=0)
            rec.update(n_own=own_any, own_best_dx=own_best_dx)
            ch_rows.append(rec)
    return nev, ch_rows, seg_rows


def ringname(r):
    return {1: 'ME1/1b(ring1)', 4: 'ME1/1a(ring4)', 2: 'ME1/2', 3: 'ME1/3'}.get(r, f'ring{r}')


def write_csv(path, rows):
    if not rows:
        open(path, 'w').close()
        return
    keys = list(rows[0].keys())
    with open(path, 'w') as fo:
        fo.write(','.join(keys) + '\n')
        for r in rows:
            fo.write(','.join(str(r[k]) for k in keys) + '\n')


def q(v, p):
    return np.quantile(v, p) if len(v) else np.nan


def main():
    for sample in sys.argv[1:]:
        od = os.path.join(OUT, sample)
        os.makedirs(od, exist_ok=True)
        nev, ch, sg = flatten(sample)
        write_csv(os.path.join(od, 'chambers.csv'), ch)
        write_csv(os.path.join(od, 'segments.csv'), sg)
        L = []
        L.append(f'sample {sample}, events read {nev}, probe-v11b-pilot, ioMaxAbsDx 50 cm')
        L.append('selection: trk_tp>=0, prompt tp (rxy<1 cm), trk_pt>2, CSC station 1 chamber rows; best = min |dx|')
        L.append(f'chamber rows selected {len(ch)}, distinct tracks {len({(c["ie"], c["trk"]) for c in ch})}')
        rings = sorted({c['ring'] for c in ch})
        hdr = f'{"group":34s} {"N":>5s} {"q50":>6s} {"q90":>6s} {"q95":>6s} {"q99":>6s} {"max":>6s} {"n>10":>5s}'
        L.append('\n|dx| of best segment [cm], by ring and ownership (all track p)')
        L.append(hdr)
        for rg in rings + ['all']:
            for cls in ['own', 'other', 'none', 'noseg', 'any']:
                sel = [c for c in ch if (rg == 'all' or c['ring'] == rg) and (cls == 'any' or c['best_cls'] == cls)]
                v = np.abs([c['best_dx'] for c in sel if c['best_cls'] != 'noseg'])
                name = f'{ringname(rg) if rg != "all" else "all rings"} {cls}'
                if cls == 'noseg':
                    L.append(f'{name:34s} {len(sel):5d}')
                    continue
                L.append(f'{name:34s} {len(sel):5d} {q(v, .5):6.2f} {q(v, .9):6.2f} {q(v, .95):6.2f} {q(v, .99):6.2f} '
                         f'{(v.max() if len(v) else np.nan):6.2f} {int(np.sum(v > TAIL)):5d}')
        L.append('\n|dx| of best segment [cm] vs track p [GeV], by ring (all ownership classes; own/other/none counts)')
        L.append(f'{"ring":14s} {"p bin":>12s} {"N":>5s} {"own":>5s} {"oth":>5s} {"none":>5s} {"q50":>6s} {"q90":>6s} '
                 f'{"q99":>6s} {"n>10":>5s} {"n>10 own":>8s} {"n>10 oth":>8s} {"n>10 none":>9s}')
        for rg in rings:
            for lo, hi in zip(PBINS[:-1], PBINS[1:]):
                sel = [c for c in ch if c['ring'] == rg and lo <= c['trk_p'] < hi and c['best_cls'] != 'noseg']
                if not sel:
                    continue
                v = np.abs([c['best_dx'] for c in sel])
                cl = [c['best_cls'] for c in sel]
                tl = [c['best_cls'] for c in sel if abs(c['best_dx']) > TAIL]
                L.append(f'{ringname(rg):14s} {f"{lo:g}-{hi:g}":>12s} {len(sel):5d} {cl.count("own"):5d} '
                         f'{cl.count("other"):5d} {cl.count("none"):5d} {q(v, .5):6.2f} {q(v, .9):6.2f} {q(v, .99):6.2f} '
                         f'{len(tl):5d} {tl.count("own"):8d} {tl.count("other"):8d} {tl.count("none"):9d}')
        # tail decomposition
        tail = [c for c in ch if c['best_cls'] != 'noseg' and abs(c['best_dx']) > TAIL]
        L.append(f'\nTAIL |dx|>{TAIL:g}: {len(tail)} chamber rows')
        # for each tail row: same track, other station-1 CSC rows with an own segment
        bytrk = {}
        for c in ch:
            bytrk.setdefault((c['ie'], c['trk']), []).append(c)
        cats = {}
        for c in tail:
            sib = [d for d in bytrk[(c['ie'], c['trk'])] if d['row'] != c['row']]
            sib_own = [d for d in sib if d['best_cls'] == 'own' and abs(d['best_dx']) < TAIL]
            inside = c['edgex'] < 0 and c['edgey'] < 0
            key = (c['best_cls'], ringname(c['ring']), 'track inside chamber' if inside else 'track outside chamber',
                   'own seg in other ME1 row' if sib_own else 'no own seg in other ME1 row',
                   f'own seg in this row: {c["n_own"]}')
            cats[key] = cats.get(key, 0) + 1
            c['_sib'] = sib
        for k, n in sorted(cats.items(), key=lambda x: -x[1]):
            L.append(f'  {n:4d}  ' + ' | '.join(k))
        # detail dump of tail rows
        L.append('\nTAIL rows in detail (track; this row; the other station-1 CSC rows of the same track)')
        segs_by_row = {}
        for s in sg:
            segs_by_row.setdefault((s['ie'], s['row']), []).append(s)
        for c in tail[:40]:
            L.append(f'- ev {c["evt"]} trk {c["trk"]} pt {c["trk_pt"]:.1f} eta {c["trk_eta"]:+.3f} phi {c["trk_phi"]:+.3f} '
                     f'p {c["trk_p"]:.1f} q {c["trk_q"]:+d} tp {c["tp"]} (ntp {c["ntp"]}, tp_nst_csc {c["tp_nst_csc"]})')
            for d in [c] + c['_sib']:
                L.append(f'    row {d["row"]:3d} {ringname(d["ring"]):14s} x {d["ch_x"]:+7.2f} y {d["ch_y"]:+7.2f} '
                         f'edgex {d["edgex"]:+7.2f} edgey {d["edgey"]:+7.2f} nseg {d["nseg"]}'
                         + ('   <- tail row' if d is c else ''))
                for s in sorted(segs_by_row.get((d['ie'], d['row']), []), key=lambda s: abs(s['dx'])):
                    L.append(f'        seg dx {s["dx"]:+7.2f} dy {s["dy"]:+7.2f} {s["cls"]:5s} seg_tp {s["seg_tp"]:2d} '
                             f'nhit {s["nhit"]} nown {s["nown"]} phi/zed {s["hasphi"]}{s["haszed"]} mask {s["mask"]}')
        txt = '\n'.join(L)
        with open(os.path.join(od, 'summary.txt'), 'w') as fo:
            fo.write(txt + '\n')
        print(txt)
        plots(sample, nev, ch, od, rings)


COL = {'own': 'tab:blue', 'other': 'tab:orange', 'none': 'tab:red'}


def plots(sample, nev, ch, od, rings):
    sel_txt = f'{sample} ({nev} ev), true prompt mu tracks pT>2, CSC st1, best seg (min |dx|), window |dx|<50'
    fig, axs = plt.subplots(1, len(rings), figsize=(5 * len(rings), 4.2), squeeze=False)
    for ax, rg in zip(axs[0], rings):
        for cls in ['own', 'other', 'none']:
            v = np.abs([c['best_dx'] for c in ch if c['ring'] == rg and c['best_cls'] == cls])
            hist_uo(ax, v, 50, 0, 50, cls, color=COL[cls])
        ax.set_yscale('log')
        ax.set_xlabel('|dx| best segment [cm]')
        ax.set_title(ringname(rg), fontsize=9)
        ax.legend(fontsize=7)
    fig.suptitle(sel_txt, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(od, 'absdx_by_ring_owner.png'), dpi=110)
    plt.close(fig)
    fig, axs = plt.subplots(1, len(rings), figsize=(5 * len(rings), 4.2), squeeze=False)
    for ax, rg in zip(axs[0], rings):
        for cls in ['own', 'other', 'none']:
            s = [c for c in ch if c['ring'] == rg and c['best_cls'] == cls]
            ax.scatter([c['trk_p'] for c in s], np.abs([c['best_dx'] for c in s]), s=6, color=COL[cls],
                       label=f'{cls} N={len(s)}')
        ax.set_xscale('log')
        ax.set_ylim(0, 52)
        ax.set_xlabel('track p [GeV]')
        ax.set_ylabel('|dx| best segment [cm]')
        ax.set_title(ringname(rg) + ' (all points in range, |dx|<50 by the cut)', fontsize=9)
        ax.legend(fontsize=7)
    fig.suptitle(sel_txt, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(od, 'absdx_vs_p.png'), dpi=110)
    plt.close(fig)


if __name__ == '__main__':
    main()
