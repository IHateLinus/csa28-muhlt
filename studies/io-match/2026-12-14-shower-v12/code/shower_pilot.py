# probe-v12 shower pilot (14 Dec 2026), NOT CHECKED.
# 1. Order check: nrh5 <= nrh10 <= nrh20 <= nrh in every DT/CSC io_ch_ row; -1 exactly for the other detectors.
# 2. Frame check: rows with a matched segment owned by a signal muon (io_seg_tp >= 0) and |dx| < 2 cm: how many of its
#    hits fall in the 5 cm road (CSC: nrh5 >= hits of the segment). DT: the segment's nhit counts phi and theta hits,
#    so DT is shown as medians only.
# 3. Plot: io_ch_nrh10 in ME1 (CSC station 1, all rings) for general tracks of pT 2-5 GeV, one entry per io_ch_ row:
#    BsToMuMu tracks matched to a signal muon (trk_tp >= 0) against all MinBias tracks. Unit area, under/overflow bins.
#    Left panel: all ME1 rows (as asked). Right panel: rows with the track inside the chamber (io_ch_edgex < 0 and
#    io_ch_edgey < 0), since a row is also made for neighbour chambers within 5 cm of the edge (my addition, a choice).
# usage: python3 shower_pilot.py <bs v12.root> <minbias v12.root> <outdir>
import sys, os
import uproot, awkward as ak, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

bsf, mbf, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
BR = ['io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_nrh', 'io_ch_nrh5', 'io_ch_nrh10', 'io_ch_nrh20',
      'io_ch_nrhz10', 'io_ch_edgex', 'io_ch_edgey', 'io_seg_ch', 'io_seg_tp', 'io_seg_dx', 'io_seg_nhit', 'trk_pt', 'trk_tp']
log = []


def p(*x):
    s = ' '.join(str(v) for v in x)
    print(s)
    log.append(s)


def load(f):
    return uproot.open(f)['probe/t'].arrays(BR)


def rows(a):
    # flat per-row table with the pT and truth of the row's track
    d = {k: ak.to_numpy(ak.flatten(a[k])) for k in BR if k.startswith('io_ch_')}
    d['pt'] = ak.to_numpy(ak.flatten(a['trk_pt'][a['io_ch_trk']]))
    d['tp'] = ak.to_numpy(ak.flatten(a['trk_tp'][a['io_ch_trk']]))
    return d


A = {'BsToMuMu': load(bsf), 'MinBias': load(mbf)}
R = {k: rows(v) for k, v in A.items()}
for name, r in R.items():
    p(f'== {name}: {len(A[name])} events, {len(r["io_ch_det"])} io_ch_ rows')
    for det, dn in ((1, 'DT'), (2, 'CSC'), (3, 'GEM'), (4, 'ME0'), (5, 'RPC'), (0, 'other')):
        m = r['io_ch_det'] == det
        if det == 1 or det == 2:
            ok = ((r['io_ch_nrh5'][m] >= 0) & (r['io_ch_nrh5'][m] <= r['io_ch_nrh10'][m])
                  & (r['io_ch_nrh10'][m] <= r['io_ch_nrh20'][m]) & (r['io_ch_nrh20'][m] <= r['io_ch_nrh'][m]))
            zbad = (r['io_ch_nrhz10'][m] < 0).sum() if det == 1 else (r['io_ch_nrhz10'][m] != -1).sum()
            p(f'  {dn}: rows {m.sum()}, order 0<=nrh5<=nrh10<=nrh20<=nrh fails in {(~ok).sum()} rows, '
              f'nrhz10 not as expected (DT >= 0, CSC -1) in {zbad}; '
              f'mean nrh {r["io_ch_nrh"][m].mean() if m.sum() else 0:.2f}, nrh10 {r["io_ch_nrh10"][m].mean() if m.sum() else 0:.2f}')
        else:
            nm1 = sum(int((r[k][m] != -1).sum()) for k in ('io_ch_nrh', 'io_ch_nrh5', 'io_ch_nrh10', 'io_ch_nrh20', 'io_ch_nrhz10'))
            p(f'  {dn}: rows {m.sum()}, values other than -1: {nm1}')

# 2. frame check on muon-owned segments
for name, a in A.items():
    nch = ak.to_numpy(ak.num(a['io_ch_det']))
    nsg = ak.to_numpy(ak.num(a['io_seg_ch']))
    off = np.repeat(np.concatenate([[0], np.cumsum(nch)[:-1]]), nsg)
    row = ak.to_numpy(ak.flatten(a['io_seg_ch'])) + off
    tp = ak.to_numpy(ak.flatten(a['io_seg_tp']))
    dx = ak.to_numpy(ak.flatten(a['io_seg_dx']))
    nh = ak.to_numpy(ak.flatten(a['io_seg_nhit']))
    r = R[name]
    sel = (tp >= 0) & (np.abs(dx) < 2)
    for det, dn in ((2, 'CSC'), (1, 'DT')):
        s = sel & (r['io_ch_det'][row] == det)
        if s.sum() == 0:
            p(f'  frame check {name} {dn}: no muon-owned segment with |dx| < 2 cm')
            continue
        n5 = r['io_ch_nrh5'][row[s]]
        n20 = r['io_ch_nrh20'][row[s]]
        if det == 2:
            p(f'  frame check {name} CSC: {s.sum()} muon-owned segments with |dx|<2 cm: nrh5 >= segment hits in {(n5 >= nh[s]).sum()}, '
              f'nrh20 >= segment hits in {(n20 >= nh[s]).sum()}; median nrh5 - segment hits {np.median(n5 - nh[s]):.0f}')
        else:
            p(f'  frame check {name} DT: {s.sum()} muon-owned segments with |dx|<2 cm: segment hits (phi+theta) median {np.median(nh[s]):.0f}, '
              f'nrh5 median {np.median(n5):.0f}, nrh5 == 0 in {(n5 == 0).sum()}')

# 3. plot
bins = np.arange(0, 31)  # 0..29, overflow >= 30, underflow < 0 (-1 = not filled)


def hist(v):
    h, _ = np.histogram(v[(v >= 0) & (v < 30)], bins=bins)
    return (v < 0).sum(), h, (v >= 30).sum()


rbs, rmb = R['BsToMuMu'], R['MinBias']
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
x = np.arange(-1, 31)  # -1 = underflow, 0..29, 30 = overflow
tab = ['panel,value,BsToMuMu signal-muon tracks,MinBias all tracks']
for ax, (pname, inside) in zip(axes, (('all ME1 rows', False), ('track inside the chamber (edgex<0, edgey<0)', True))):
    selb = (rbs['io_ch_det'] == 2) & (rbs['io_ch_st'] == 1) & (rbs['pt'] > 2) & (rbs['pt'] < 5) & (rbs['tp'] >= 0)
    selm = (rmb['io_ch_det'] == 2) & (rmb['io_ch_st'] == 1) & (rmb['pt'] > 2) & (rmb['pt'] < 5)
    if inside:
        selb &= (rbs['io_ch_edgex'] < 0) & (rbs['io_ch_edgey'] < 0)
        selm &= (rmb['io_ch_edgex'] < 0) & (rmb['io_ch_edgey'] < 0)
    series = [('BsToMuMu, track matched to a signal muon (trk_tp >= 0)', rbs['io_ch_nrh10'][selb], '#1f77b4'),
              ('MinBias, all tracks', rmb['io_ch_nrh10'][selm], '#d62728')]
    cols = []
    for lab, v, c in series:
        u, h, o = hist(v)
        n = len(v)
        cnt = np.concatenate([[u], h, [o]])
        cols.append(cnt)
        y = cnt / max(n, 1)
        ax.step(x, y, where='mid', color=c, label=f'{lab}: {n} rows, underflow {u}, overflow {o}, mean {v.mean() if n else 0:.2f}')
        ax.plot([-1, 30], [y[0], y[-1]], 'o', color=c, ms=5)
        p(f'plot [{pname}] {lab}: rows {n}, underflow {u}, overflow {o}, median {np.median(v) if n else -1}, '
          f'fraction >= 6: {(v >= 6).sum()}/{n}, fraction >= 10: {(v >= 10).sum()}/{n}')
    for i, xv in enumerate(x):
        tab.append(pname.split(' (')[0] + ',' + ('underflow(<0)' if xv == -1 else 'overflow(>=30)' if xv == 30 else str(xv)) + ',' + ','.join(str(int(cc[i])) for cc in cols))
    ax.set_xticks([-1, 0, 5, 10, 15, 20, 25, 30])
    ax.set_xticklabels(['under', '0', '5', '10', '15', '20', '25', 'over'])
    ax.set_xlabel('io_ch_nrh10: CSC rechits with |x_hit - x_track| < 10 cm in the crossed chamber')
    ax.set_ylabel('fraction of rows')
    ax.set_title(f'probe-v12 pilot, ME1 (all rings), {pname}\ngeneral tracks 2 < pT < 5 GeV, one entry per chamber row\n'
                 'BsToMuMu 1 file 100 ev vs MinBias 1 file 100 ev, PU200 D128 pre5. NOT CHECKED', fontsize=8)
    ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig(os.path.join(out, 'nrh10_me1_pt2to5.png'), dpi=110)
open(os.path.join(out, 'nrh10_me1_pt2to5.csv'), 'w').write('\n'.join(tab) + '\n')
open(os.path.join(out, 'pilot_checks.txt'), 'w').write('\n'.join(log) + '\n')
