#!/usr/bin/env python3
"""Inside-out matching v2 (14 Dec 2026): 99.5% cuts, dx flat or binned in pT, dy cut or in-chamber y; GEM rows.

A. Yagil 14 Dec 2026 about 11:4x PT: "try 1 with 99.5 and 2 w chamber only and compare / dx as a function of pT.
99.5 eff based / GE1/2 need plot(s)".
Reads the same ntuples as ../2026-12-14-y-conditions (load() is imported from there). DT and CSC stations.
Cuts from even events, all 4 samples pooled, the muon track's best own segment per station (smallest |dx|):
  dx flat     per station, 99.5% quantile of |dx|.
  dx vs pT    per station, equal-population track-pT bins of at least 200 entries [choice], 99.5% quantile per bin,
              a step function in pT (below the first / above the last edge: the first / last bin).
  dy          per station, 99.5% quantile of |dy| of the best own segment passing the dx cut and measuring y
              (CSC, DT with z). DT4 and DT segments without z: no dy cut.
  in chamber  io_ch_edgey < 0, no dy cut.
Test on odd events: a muon (prompt, track pT > 2) passes with >= 2 DT/CSC stations having a segment passing all cuts.
Other tracks: trk_tp < 0, pT > 2.
GEM: per GEM station (0 = GE0, 1 = GE1/1, 2 = GE2/1), chamber rows crossed by muon tracks and rows with >= 1 segment.
usage: y_cond_v2.py <outdir> <label>=<ntuple.root> [...]
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../2026-12-14-y-conditions/code'))
import y_conditions as v1
Q = 0.995
NAME = {(1, 1): 'DT1', (1, 2): 'DT2', (1, 3): 'DT3', (1, 4): 'DT4', (2, 1): 'CSC1', (2, 2): 'CSC2', (2, 3): 'CSC3', (2, 4): 'CSC4'}


def gem_rows(lab, fname):
    a = uproot.open(fname)['probe/t'].arrays(['trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_nst_gem',
                                              'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_nseg'])
    prompt = (a.tp_pt > 2) & (abs(a.tp_eta) < 2.4) & (np.hypot(a.tp_vx, a.tp_vy) < 1)
    ttp = a.trk_tp[a.io_ch_trk]
    pr = ak.where(ttp >= 0, prompt[ak.where(ttp >= 0, ttp, 0)], False)
    m = (a.io_ch_det == 3)
    df = pd.DataFrame({'sample': lab, 'st': ak.to_numpy(ak.flatten(a.io_ch_st[m])),
                       'muon': ak.to_numpy(ak.flatten(pr[m])), 'nseg': ak.to_numpy(ak.flatten(a.io_ch_nseg[m]))})
    return df


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    args = [x.split('=', 1) for x in sys.argv[2:]]
    S, M, O = zip(*[v1.load(*x) for x in args])
    s = pd.concat(S, ignore_index=True); m = pd.concat(M, ignore_index=True); o = pd.concat(O, ignore_index=True)
    rep = open(f'{out}/summary.txt', 'w')
    def P(*x):
        print(*x); print(*x, file=rep)
    key = ['sample', 'ev', 'trk', 'det', 'st']
    own = s[(s.cls == 1) & s.own]
    best = own.loc[own.groupby(key).dx.idxmin()]
    ev = best[best.evt % 2 == 0]
    # ---- dx flat and dx vs pT
    flat, bins = {}, []
    P(f'dx cuts at {Q:.1%}, even events, best own segment per muon track and station')
    for (d, t), g in ev.groupby(['det', 'st']):
        flat[(d, t)] = float(np.quantile(g.dx, Q))
        nb = max(1, len(g) // 200)
        edges = np.quantile(g.trk_pt, np.linspace(0, 1, nb + 1))
        for i in range(nb):
            gi = g[(g.trk_pt >= edges[i]) & ((g.trk_pt < edges[i + 1]) | (i == nb - 1))]
            bins.append({'station': NAME[(d, t)], 'det': d, 'st': t, 'pt_lo': edges[i], 'pt_hi': edges[i + 1], 'n': len(gi),
                         'q95': np.quantile(gi.dx, .95), 'q99': np.quantile(gi.dx, .99), 'cut': np.quantile(gi.dx, Q),
                         'max': gi.dx.max()})
        P(f'  {NAME[(d,t)]}: N={len(g)} flat {flat[(d,t)]:.2f} cm; vs pT: ' + ', '.join(
            f"[{b['pt_lo']:.1f},{b['pt_hi']:.1f}) n={b['n']} {b['cut']:.2f}" for b in bins if b['det'] == d and b['st'] == t))
    B = pd.DataFrame(bins); B.to_csv(f'{out}/dx_cuts_vs_pt.csv', index=False, float_format='%.4g')
    pd.DataFrame([{'station': NAME[k], 'det': k[0], 'st': k[1], 'dx_flat': v} for k, v in flat.items()]).to_csv(
        f'{out}/dx_cuts_flat.csv', index=False, float_format='%.4g')

    def cut_pt(d, t, pt):
        b = B[(B.det == d) & (B.st == t)].sort_values('pt_lo')
        i = np.clip(np.searchsorted(b.pt_lo.values, pt, side='right') - 1, 0, len(b) - 1)
        return b.cut.values[i]
    s['Cflat'] = [flat[(d, t)] for d, t in zip(s.det, s.st)]
    s['Cpt'] = 0.0
    for (d, t), idx in s.groupby(['det', 'st']).groups.items():
        s.loc[idx, 'Cpt'] = cut_pt(d, t, s.loc[idx, 'trk_pt'].values)
    s['inch'] = s.edgey < 0
    # ---- dy cut for each dx form
    DY = {}
    for form, col in (('flat', 'Cflat'), ('pT', 'Cpt')):
        e = own[(own.evt % 2 == 0) & (own.dx < own.index.map(s[col])) & own.measy]
        bb = e.loc[e.groupby(key).dx.idxmin()]
        DY[form] = {k: float(np.quantile(g.dy, Q)) for k, g in bb.groupby(['det', 'st'])}
        P(f'dy cut {Q:.1%} with dx {form}: ' + ', '.join(f'{NAME[k]} {v:.1f}' for k, v in DY[form].items()) + ' cm (DT4: none)')
        s[f'pdy_{form}'] = (~s.measy) | (s.dy < [DY[form].get((d, t), np.inf) for d, t in zip(s.det, s.st)])
    pd.DataFrame([{'dx_form': f, 'station': NAME[k], 'dycut': v} for f in DY for k, v in DY[f].items()]).to_csv(
        f'{out}/dy_cuts.csv', index=False, float_format='%.4g')
    # ---- variants and test on odd events
    V = {}
    for form, col in (('flat', 'Cflat'), ('pT', 'Cpt')):
        pdx = s.dx < s[col]
        V[f'dx {form}'] = pdx
        V[f'dx {form} + dy'] = pdx & s[f'pdy_{form}']
        V[f'dx {form} + in chamber y'] = pdx & s.inch
    odd_m = m[m.evt % 2 == 1]; odd_o = o[o.evt % 2 == 1]
    trk_odd = s[(s.cls == 0) & (s.evt % 2 == 1) & (s.trk_pt > 2)][['sample', 'ev', 'trk']].drop_duplicates()
    rows, passm, passo = [], {}, {}
    for vn, sel in V.items():
        nst = s[sel][['sample', 'ev', 'trk', 'det', 'st']].drop_duplicates().groupby(['sample', 'ev', 'trk']).size().rename('nst').reset_index()
        mm = odd_m.merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
        tt = trk_odd.merge(nst, on=['sample', 'ev', 'trk'], how='left').fillna({'nst': 0})
        passm[vn] = mm.nst.values >= 2; passo[vn] = tt.nst.values >= 2
        for smp in sorted(m['sample'].unique()):
            a, b = mm['sample'] == smp, tt['sample'] == smp
            rows.append({'variant': vn, 'sample': smp, 'muons': int(a.sum()), 'mu_pass': int((mm.nst[a] >= 2).sum()),
                         'other_tracks': int(odd_o[odd_o['sample'] == smp].n.sum()), 'oth_pass': int((tt.nst[b] >= 2).sum()),
                         'events': int((odd_o['sample'] == smp).sum())})
    R = pd.DataFrame(rows)
    # paired differences against 'dx flat + dy' (muons and other tracks), per sample
    ref = 'dx flat + dy'
    mmS = odd_m['sample'].values; ttS = trk_odd['sample'].values
    for col in ('dmu', 'dmu_sig', 'doth', 'doth_sig'):
        R[col] = 0.0
    for i, r in R.iterrows():
        a = mmS == r['sample']; b = ttS == r['sample']
        x, y = passm[r.variant][a], passm[ref][a]
        R.loc[i, 'dmu'] = int(x.sum() - y.sum()); R.loc[i, 'dmu_sig'] = np.sqrt((x & ~y).sum() + (~x & y).sum())
        x, y = passo[r.variant][b], passo[ref][b]
        R.loc[i, 'doth'] = int(x.sum() - y.sum()); R.loc[i, 'doth_sig'] = np.sqrt((x & ~y).sum() + (~x & y).sum())
    R.to_csv(f'{out}/eff_other_odd.csv', index=False, float_format='%.4g')
    P(f'\nOdd events, >= 2 DT/CSC stations. dmu/doth = difference to "{ref}", paired sigma = sqrt(only-one counts)')
    P(R.to_string(index=False))
    # ---- in-chamber failures with the 99.5% flat dx cut
    ow = s[(s.cls == 1) & s.own & (s.dx < s.Cflat)]
    fs = ow.groupby(key).agg(any_in=('inch', 'max'), min_edgey=('edgey', 'min')).reset_index()
    f = fs[~fs.any_in]
    P(f'\nIn chamber y with dx flat 99.5%: muon-track stations {len(fs)}, failures {len(f)}, edgey cm <1: {(f.min_edgey<1).sum()}, '
      f'1-2: {((f.min_edgey>=1)&(f.min_edgey<2)).sum()}, 2-5: {(f.min_edgey>=2).sum()}, max {f.min_edgey.max():.2f}')
    # ---- GEM rows
    G = pd.concat([gem_rows(*x) for x in args], ignore_index=True)
    gt = G.groupby(['st', 'muon']).agg(rows=('nseg', 'size'), rows_with_seg=('nseg', lambda x: int((x > 0).sum())),
                                       segs=('nseg', 'sum')).reset_index()
    gt.to_csv(f'{out}/gem_rows.csv', index=False)
    P('\nGEM chamber rows from the matcher (all 4 samples). st 0 = GE0, 1 = GE1/1, 2 = GE2/1; muon = track of a prompt muon')
    P(gt.to_string(index=False))
    rep.close()
    # ---- plots
    fig, axs = plt.subplots(2, 4, figsize=(20, 8), sharey=False)
    for ax, ((d, t), b) in zip(axs.flat, B.groupby(['det', 'st'])):
        g = best[(best.det == d) & (best.st == t)]
        ax.scatter(g.trk_pt, g.dx, s=3, c='grey', alpha=.4, label=f'muon best own seg, all events, N={len(g)}')
        for c, lab, col in (('q95', '95%', 'C2'), ('q99', '99%', 'C1'), ('cut', '99.5% (cut)', 'C3')):
            ax.stairs(b[c].values, np.r_[b.pt_lo.values, b.pt_hi.values[-1]], color=col, lw=2, label=f'{lab} per pT bin, even ev')
        ax.axhline(flat[(d, t)], c='k', ls='--', label=f'flat 99.5% {flat[(d,t)]:.1f} cm')
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(0.01, 60); ax.set_xlabel('track pT [GeV]'); ax.set_ylabel('|dx| [cm]')
        ax.set_title(NAME[(d, t)]); ax.legend(fontsize=6.5)
    fig.suptitle('|dx| of the muon track\'s best own segment vs track pT, 4 samples (SingleMuPt10, SingleMuPt100, ZMM, BsToMuMu), '
                 'PU200 D128, |dx| window 50 cm. Bins: equal population, >= 200 entries', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/dx_vs_pt.png', dpi=110); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    lab = {0: 'GE0', 1: 'GE1/1', 2: 'GE2/1'}
    gm = gt[gt.muon]
    x = np.arange(len(gm))
    ax.bar(x - 0.2, gm.rows, 0.4, label='chamber rows crossed by muon tracks', color='C0')
    ax.bar(x + 0.2, gm.rows_with_seg, 0.4, label='rows with >= 1 GEM segment', color='C3')
    for xi, r in zip(x, gm.itertuples()):
        ax.text(xi - 0.2, r.rows, str(r.rows), ha='center', va='bottom', fontsize=8)
        ax.text(xi + 0.2, max(r.rows_with_seg, 1), str(r.rows_with_seg), ha='center', va='bottom', fontsize=8)
    ax.set_xticks(x, [lab[s_] for s_ in gm.st]); ax.set_yscale('log'); ax.set_ylim(0.8, None); ax.legend(fontsize=8)
    ax.set_title('GEM rows for prompt-muon tracks, 4 samples, PU200 D128.\nGE1/1, GE2/1 segments not built (enableGE12 = False)', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/gem_rows.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
