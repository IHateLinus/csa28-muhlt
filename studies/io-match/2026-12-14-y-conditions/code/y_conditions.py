#!/usr/bin/env python3
"""Inside-out matching, y conditions added to the option-1 |dx| cut (14 Dec 2026).

A. Yagil 14 Dec 2026, "add loose dy cut. require to be in chanber in y and report failures and by how much".
Input: probe-v11b pilot ntuples (|dx| window 50 cm, no dy cut, chamber preselection 5 cm).
Option-1 |dx| cuts per station from studies/io-match/2026-12-14-cut-options/results/option1_cuts.csv (f = 1).
Inside-out branches only (trk_, tp_, io_). DT and CSC stations only (GEM, ME0, RPC not used).

Definitions
  own segment   io_seg_tp == trk_tp of the track, track of a prompt signal muon (pT > 2, |eta| < 2.4, r < 1 cm).
  measures y    CSC segments, DT segments with io_seg_haszed == 1. A DT segment without z gets no dy cut (FIXME:
                its stored dy is not a measurement and is not used).
  in chamber y  io_ch_edgey < 0 (track position inside the chamber bounds in local y). [choice: 0 cm margin]
  loose dy cut  per station, the 99% quantile of |dy| of the muon's best own segment (smallest |dx|, passing the
                option-1 |dx| cut, measuring y), even events, all four samples pooled. [choice: 99%]
  failure       a muon-track station that the |dx| cut matches with an own segment, where every own segment
                passing the |dx| cut sits in a chamber with edgey > 0. How much = smallest edgey of those (cm),
                also in units of io_ch_yerr.
  efficiency    odd events. Prompt muons with a track of pT > 2. A muon passes when its track has at least
                2 DT/CSC stations with a segment passing all cuts. Other tracks: trk_tp < 0, pT > 2.
usage: y_conditions.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
C1 = pd.read_csv(os.path.join(HERE, '../../2026-12-14-cut-options/results/option1_cuts.csv'))
C1 = {(int(r.det), int(r.st)): float(r.C) for r in C1.itertuples()}
BR = ['evt', 'trk_pt', 'trk_eta', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_edgey', 'io_ch_yerr',
      'io_seg_ch', 'io_seg_dx', 'io_seg_dy', 'io_seg_haszed', 'io_seg_tp']
NAME = {1: 'DT', 2: 'CSC'}


def flat(x, t=np.float64):
    return np.asarray(ak.flatten(x)).astype(t)


def load(lab, fname):
    a = uproot.open(fname)['probe/t'].arrays(BR)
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
    s = pd.DataFrame({'sample': lab, 'ev': sev, 'evt': evt[sev], 'trk': ctrk, 'ch': g,
                      'det': flat(a.io_ch_det, np.int64)[g], 'st': flat(a.io_ch_st, np.int64)[g],
                      'ring': flat(a.io_ch_ring, np.int64)[g], 'edgey': flat(a.io_ch_edgey)[g],
                      'yerr': flat(a.io_ch_yerr)[g], 'dx': np.abs(flat(a.io_seg_dx)), 'dy': np.abs(flat(a.io_seg_dy)),
                      'haszed': flat(a.io_seg_haszed, np.int64), 'stp': flat(a.io_seg_tp, np.int64),
                      'trk_tp': ttp, 'trk_pt': flat(a.trk_pt)[gt], 'trk_eta': flat(a.trk_eta)[gt],
                      'cls': np.where(ttp < 0, 0, np.where(isp, 1, 2))})
    s = s[(s.det == 1) | (s.det == 2)].copy()
    s['own'] = (s.stp == s.trk_tp) & (s.trk_tp >= 0)
    s['measy'] = (s.det == 2) | ((s.det == 1) & (s.haszed == 1))
    s['C'] = [C1[(d, t)] for d, t in zip(s.det, s.st)]
    s['pdx'] = s.dx < s.C
    s['inch'] = s.edgey < 0
    # muons
    pm = prompt; tpi = ak.local_index(a.tp_pt)
    mev = np.repeat(np.arange(nev), np.asarray(ak.sum(pm, axis=1)))
    mtrk = flat(a.tp_trk[pm], np.int64)
    tptv = flat(a.trk_pt)
    mtpt = np.array([tptv[toff[e] + j] if j >= 0 else np.nan for e, j in zip(mev, mtrk)])
    m = pd.DataFrame({'sample': lab, 'ev': mev, 'evt': evt[mev], 'trk': mtrk, 'trk_pt': mtpt})
    m = m[(m.trk >= 0) & (m.trk_pt > 2)]
    oth = pd.DataFrame({'sample': lab, 'evt': evt, 'n': np.asarray(ak.sum((a.trk_tp < 0) & (a.trk_pt > 2), axis=1))})
    print(f'{lab}: {nev} events, {len(m)} muons with track pT>2, {len(s)} DT/CSC segment rows', flush=True)
    return s, m, oth


def hist_uo(ax, x, bins, label, color):
    lo, hi = bins[0], bins[-1]; x = np.asarray(x)
    u, o = int((x < lo).sum()), int((x >= hi).sum())
    w = bins[1] - bins[0]
    xb = np.concatenate([[lo - w], bins, [hi + w]])
    h = np.histogram(np.clip(x, lo - w / 2, hi + w / 2), xb)[0]
    ax.stairs(h, xb, color=color, label=f'{label} N={len(x)}, under {u}, over {o}')
    for e in (lo, hi):
        ax.axvline(e, ls=':', c='grey', lw=0.8)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    S, M, O = zip(*[load(*arg.split('=', 1)) for arg in sys.argv[2:]])
    s = pd.concat(S, ignore_index=True); m = pd.concat(M, ignore_index=True); o = pd.concat(O, ignore_index=True)
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    P('Option-1 |dx| cuts (cm):', {f'{NAME[d]}{t}': c for (d, t), c in C1.items() if d in NAME})
    # ---- loose dy cut from even events, muon tracks, best own segment passing dx and measuring y
    mu = s[(s.cls == 1) & s.own & s.pdx & s.measy]
    best = mu.loc[mu.groupby(['sample', 'ev', 'trk', 'det', 'st']).dx.idxmin()]
    best.to_csv(f'{out}/own_best_measy.csv.gz', index=False, float_format='%.5g')
    ev = best[best.evt % 2 == 0]
    D = {}
    P('\nLoose dy cut = 99% quantile of |dy|, own best segment, even events, 4 samples pooled')
    for (d, t), gg in ev.groupby(['det', 'st']):
        D[(d, t)] = float(np.quantile(gg.dy, 0.99))
        P(f'  {NAME[d]}{t}: N={len(gg)}  q68={np.quantile(gg.dy,0.68):.2f} q95={np.quantile(gg.dy,0.95):.2f} '
          f'q99={D[(d,t)]:.2f} max={gg.dy.max():.2f} cm')
    pd.DataFrame([{'station': f'{NAME[d]}{t}', 'det': d, 'st': t, 'dycut': v} for (d, t), v in D.items()]).to_csv(
        f'{out}/dy_cuts.csv', index=False)
    s['Dy'] = [D.get((d, t), np.inf) for d, t in zip(s.det, s.st)]
    s['pdy'] = (~s.measy) | (s.dy < s.Dy)
    # ---- in-chamber-y failures: muon-track stations matched by own segments under dx only
    own = s[(s.cls == 1) & s.own & s.pdx]
    g = own.groupby(['sample', 'ev', 'evt', 'trk', 'det', 'st'])
    fs = g.agg(any_in=('inch', 'max'), min_edgey=('edgey', 'min'), trk_pt=('trk_pt', 'first'),
               trk_eta=('trk_eta', 'first')).reset_index()
    # yerr of the chamber that has the smallest edgey
    idx = own.groupby(['sample', 'ev', 'trk', 'det', 'st']).edgey.idxmin()
    fs = fs.merge(own.loc[idx, ['sample', 'ev', 'trk', 'det', 'st', 'yerr', 'ring']], on=['sample', 'ev', 'trk', 'det', 'st'])
    fs['fail'] = ~fs.any_in
    fs['edgey_over_yerr'] = fs.min_edgey / fs.yerr
    fs.to_csv(f'{out}/inchamber_stations.csv.gz', index=False, float_format='%.5g')
    P('\nIn-chamber-y requirement (edgey < 0). Muon-track stations matched by an own segment under the |dx| cut,')
    P('failure = every such own segment in a chamber with edgey > 0. How much = smallest edgey (cm), and edgey/yerr')
    for (d, t), gg in fs.groupby(['det', 'st']):
        f = gg[gg.fail]
        txt = (f'  {NAME[d]}{t}: stations {len(gg)}, failures {len(f)}')
        if len(f):
            txt += (f', edgey cm: min {f.min_edgey.min():.2f} median {f.min_edgey.median():.2f} max {f.min_edgey.max():.2f}'
                    f'; edgey/yerr median {f.edgey_over_yerr.median():.2f} max {f.edgey_over_yerr.max():.2f}')
        P(txt)
    f = fs[fs.fail]
    P(f'  all: stations {len(fs)}, failures {len(f)}; edgey bins (cm) <1: {(f.min_edgey<1).sum()}, 1-2: '
      f'{((f.min_edgey>=1)&(f.min_edgey<2)).sum()}, 2-5: {((f.min_edgey>=2)&(f.min_edgey<5)).sum()}, >=5: {(f.min_edgey>=5).sum()}')
    P('  by sample: ' + ', '.join(f'{k} {int(v.fail.sum())}/{len(v)}' for k, v in fs.groupby('sample')))
    P('  failures listed (sample evt station ring edgey yerr trk_pt trk_eta):')
    for r in f.sort_values('min_edgey').itertuples():
        P(f'    {r.sample} {r.evt} {NAME[r.det]}{r.st} r{r.ring} {r.min_edgey:.2f} {r.yerr:.2f} {r.trk_pt:.1f} {r.trk_eta:.3f}')
    # ---- efficiency and other tracks, odd events
    variants = {'dx only': s.pdx, 'dx + loose dy': s.pdx & s.pdy, 'dx + in chamber y': s.pdx & s.inch,
                'dx + dy + in chamber y': s.pdx & s.pdy & s.inch}
    rows = []
    odd_m = m[m.evt % 2 == 1]; odd_o = o[o.evt % 2 == 1]
    keep = {}
    for vn, sel in variants.items():
        nst = s[sel].groupby(['sample', 'ev', 'trk']).apply(lambda x: x[['det', 'st']].drop_duplicates().shape[0])
        nst = nst.rename('nst').reset_index()
        keep[vn] = nst
        mm = odd_m.merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
        tr = s[(s.cls == 0) & (s.evt % 2 == 1)][['sample', 'ev', 'trk']].drop_duplicates().merge(nst, on=['sample', 'ev', 'trk'])
        tr = tr.merge(s[['sample', 'ev', 'trk', 'trk_pt']].drop_duplicates(), on=['sample', 'ev', 'trk'])
        tr = tr[tr.trk_pt > 2]
        for smp in sorted(m['sample'].unique()):
            mms = mm[mm['sample'] == smp]; trs = tr[tr['sample'] == smp]
            rows.append({'variant': vn, 'sample': smp, 'events': int((odd_o['sample'] == smp).sum()),
                         'muons': len(mms), 'mu_pass_ge2': int((mms.nst >= 2).sum()), 'mu_pass_ge1': int((mms.nst >= 1).sum()),
                         'other_tracks': int(odd_o[odd_o['sample'] == smp].n.sum()),
                         'oth_pass_ge2': int((trs.nst >= 2).sum()), 'oth_pass_ge1': int((trs.nst >= 1).sum())})
    R = pd.DataFrame(rows); R.to_csv(f'{out}/eff_other_odd.csv', index=False)
    P('\nOdd events, option-1 |dx| cuts (f = 1). Muons with >= 2 DT/CSC stations / muons; other tracks with >= 2 stations')
    P(R.to_string(index=False))
    rep.close()
    # ---- plots
    fig, axs = plt.subplots(2, 4, figsize=(20, 8))
    allseg = s[(s.cls == 0) & s.pdx & s.measy]
    for ax, ((d, t), gg) in zip(axs.flat, best.groupby(['det', 'st'])):
        bins = np.linspace(0, 60, 61)
        hist_uo(ax, gg.dy, bins, 'muon own best seg', 'C0')
        oo = allseg[(allseg.det == d) & (allseg.st == t)]
        hist_uo(ax, oo.dy, bins, 'other-track segs', 'C3')
        ax.axvline(D[(d, t)], c='k', lw=1.2, label=f'99% cut {D[(d,t)]:.1f} cm')
        ax.set_yscale('log'); ax.set_title(f'{NAME[d]}{t}'); ax.set_xlabel('|dy| [cm]'); ax.legend(fontsize=7)
    fig.suptitle('|dy| of segments passing the option-1 |dx| cut, segments measuring y. 4 samples, 500 ev each (ZMM 435), '
                 'PU200 D128, inside-out general tracks pT>2. Cut from even events', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/dy_by_station.png', dpi=110); plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.5))
    for (d, gg), c in zip(fs.groupby('det'), ['C0', 'C1']):
        hist_uo(axs[0], gg.min_edgey, np.linspace(-20, 10, 61), f'{NAME[d]} stations', c)
        hist_uo(axs[1], gg.edgey_over_yerr, np.linspace(-10, 5, 61), f'{NAME[d]} stations', c)
    for ax, xl in zip(axs, ['smallest edgey of own matched segments [cm] (>0 is outside)', 'edgey / yerr']):
        ax.axvline(0, c='k', lw=1.2); ax.set_yscale('log'); ax.set_xlabel(xl); ax.legend(fontsize=8)
    fig.suptitle('Muon-track stations matched by an own segment under the option-1 |dx| cut. Right of 0 = fails the '
                 'in-chamber-y requirement. 4 samples, PU200 D128', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/inchamber_edgey.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
