#!/usr/bin/env python3
"""Endcap 3-4 and 4-5 GeV: why the windows are wide, what the MinBias objects are, finer |eta| and p-binned windows (15 Dec 2026).
NOT CHECKED.

Requests: A. Yagil 15 Dec ~13:17 PT "be good to understand the endcap in particular at low pT"; ~13:18 PT "as p is gonna be huge"
(an endcap 3-4 GeV track has p = pT cosh(eta) of about 6 to 20 GeV, so why are the |dx| windows 32-45 cm?).

Part 1 (why wide). True muons: best own segment (smallest |dx|) of prompt muon tracks per CSC station, track cell endcap 3-4 and
  4-5 (track bin as in ptbinned: track pT < 4 incl. 2-3 GeV goes to 3-4). All signal events (description only, no derivation).
  Per |eta| slice (track |eta| 1.24-1.6, 1.6-2.0, 2.0-2.4) and per true-p bin: quantiles of |dx|, |pull x|, the propagated
  track error xerr, the signed residual q*sign(eta)*dx (bending offset), track pT / true pT, own-hit fraction, and the share of
  entries at |dx| > 45 cm (the ntuple stores |dx| < 50 only).
Part 2 (what the MinBias objects are). Objects = MinBias tracks with track pT > 3 found by binsxreg (unseeded), track cell
  endcap 3-4 or 4-5, ALL 5500 MinBias events (MinBias is not used in any derivation). Compared with true muons = tracks of
  prompt muons in ODD signal events found by binsxreg in the same track cell. Per object: track pT, |eta|, nhits, dxy, dz, number
  of passing stations and which, per passing station the best passing segment (smallest |dx|) |dx|, |pull x|, |pull y|, hits,
  ring (ME1/1 = ring 1 or 4, ME1/2 = ring 2), rechits within 10 cm (nrh10), GE0 segments on the track, truth link (trk_tp >= 0
  is a muon of the MinBias signal interaction; motherId, production radius). pdgId of non-muons and pileup truth not stored.
Part 3 (schemes, endcap tracks of track bin 3-4 and 4-5 only; every other track keeps binsxreg). Thresholds derived on even
  events as in pdlib (99.5% per default, scanned in q), counted on odd events:
  bxr      binsxreg window (reference, the ptbinned set; q scan of the same cells)
  bxr_pt3  binsxreg window derived without tracks of pT < 3 in the endcap 3-4 cell (the inherited FIXME removed)
  eta      window per track-pT bin x track |eta| slice (1.24-1.6, 1.6-2.0, 2.0-2.4, >= 2.4 -> 2.0-2.4 slice)
  p        window per track-p bin (p = track pT cosh(track eta)): PBINS, both pT bins pooled
  pull     pull cut per binsxreg cell (P2 of scan_pd)
  Chains: own cell -> own + neighbour cell (NEIGH, eta and p schemes) -> the binsxreg chain of the track's (bin, endcap) cell, first with >= 200 entries.
  Working point: smallest q with even BsToMuMu efficiency >= f x binsxreg even efficiency in the truth cell (f = 1, 0.99,
  0.98, 0.95); odd efficiency and odd MinBias objects per event of the track cell reported.
usage: endcap_lowpt.py <run dir>  (writes <run>/ana/endcap/)
"""
import sys, os, textwrap
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdlib as L   # noqa: E402
import scan_pd as SP   # noqa: E402

SL = [(1.24, 1.6), (1.6, 2.0), (2.0, 2.4)]
PBINS = [0, 7, 10, 14, 20, np.inf]
QS = SP.QS
Q0 = 0.995
CE = ['3-4|endcap', '4-5|endcap']
# neighbour a thin cell (< 200 entries) is merged with before the pooled fallback (added 15 Dec 13:3x PT)
NEIGH = {'eta': {'1.24-1.6': '1.6-2.0', '1.6-2.0': '2.0-2.4', '2.0-2.4': '1.6-2.0'},
         'p': {'p0-7': 'p7-10', 'p7-10': 'p10-14', 'p10-14': 'p14-20', 'p14-20': 'p20-inf', 'p20-inf': 'p14-20'}}
TAG = 'probe-v13-prod-v1, PU200. NOT CHECKED'


def sup(fig, text, **kw):
    """figure title wrapped to the figure width, so that the selection is never cut off"""
    fig.suptitle('\n'.join(textwrap.wrap(text.replace('\n', ' '), int(fig.get_figwidth() * 11))), **kw)


def slab(ae):
    return np.select([ae < 1.6, ae < 2.0], ['1.24-1.6', '1.6-2.0'], '2.0-2.4')


def plab(p):
    return np.select([p < PBINS[i + 1] for i in range(len(PBINS) - 1)],
                     [f'p{PBINS[i]}-{PBINS[i + 1]}' for i in range(len(PBINS) - 1)], '')


def hist_uo(ax, x, lo, hi, nb, label, color, density=True, log=False):
    """histogram with explicit underflow and overflow bins (one bin width outside [lo, hi]), counts in the legend"""
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    w = (hi - lo) / nb
    e = np.concatenate([[lo - w], np.linspace(lo, hi, nb + 1), [hi + w]])
    u, o = int((x < lo).sum()), int((x >= hi).sum())
    h = np.histogram(np.clip(x, lo - w / 2, hi + w / 2), e)[0].astype(float)
    if density and h.sum() > 0:
        h /= h.sum()
    ax.stairs(h, e, color=color, label=f'{label}: N={len(x)}, under {u}, over {o}', lw=1.5)
    for v in (lo, hi):
        ax.axvline(v, color='grey', ls=':', lw=0.8)
    if log:
        ax.set_yscale('log')


def main():
    run = sys.argv[1]; out = f'{run}/ana/endcap'; os.makedirs(out, exist_ok=True)
    rep = open(f'{out}/summary.txt', 'w')

    def P(*x):
        print(*x, flush=True); print(*x, file=rep, flush=True)
    Ds = L.Data(run, 'signal'); Dm = L.Data(run, 'minbias')
    for D in (Ds, Dm):
        D.S['cell'] = D.S.bin + '|' + D.S.reg
        D.S['ae'] = D.S.trk_eta.abs()
    # ======================= part 1
    S = Ds.S; T = Ds.T
    own = S[(S.cls == 1) & (S.own == 1)]
    best = own.loc[own.groupby(['tid', 'sidx']).dx.idxmin()].merge(
        T[['tid', 'tp_pt', 'tp_eta', 'tp_q', 'trk_q', 'pt']], on='tid')
    best['p_true'] = best.tp_pt * np.cosh(best.tp_eta); best['sl'] = slab(best.ae.values)
    best['sres'] = best.sdx * best.trk_q * np.sign(best.trk_eta); best['ptr'] = best.trk_pt / best.tp_pt
    best['ownfrac'] = best.nown / best.nhit.clip(lower=1)
    best.to_csv(f'{out}/true_best_own_segments.csv.gz', index=False, float_format='%.6g')
    P('PART 1. True muons, best own CSC segment per station, track cell endcap 3-4 / 4-5, all signal events.')
    P('  columns: n, true p median, |dx| q50 q90 q99 q99.5 max, frac |dx|>45, xerr median, |pull x| q50 q99 q99.5, '
      'q*sign(eta)*dx mean +- err, track pT/true pT q01 q99, own-hit fraction min')
    r1 = []
    for c in CE:
        for st in (1, 2, 3, 4):
            for sl in ['all'] + [f'{a}-{b}' for a, b in SL] + ['pT>=3 only']:
                g = best[(best.cell == c) & (best.det == 2) & (best.st == st)]
                if sl == 'pT>=3 only':
                    g = g[g.trk_pt >= 3]
                elif sl != 'all':
                    g = g[g.sl == sl]
                if not len(g):
                    continue
                ap = g.pullx.abs()
                row = {'cell': c, 'station': f'ME{st}', 'slice': sl, 'n': len(g), 'p_med': g.p_true.median(),
                       'dx_q50': g.dx.quantile(.5), 'dx_q90': g.dx.quantile(.9), 'dx_q99': g.dx.quantile(.99),
                       'dx_q995': g.dx.quantile(.995), 'dx_max': g.dx.max(), 'frac_dx_gt45': (g.dx > 45).mean(),
                       'xerr_med': g.xerr.median(), 'pull_q50': ap.quantile(.5), 'pull_q99': ap.quantile(.99),
                       'pull_q995': ap.quantile(.995), 'sres_mean': g.sres.mean(), 'sres_err': g.sres.std() / np.sqrt(len(g)),
                       'ptr_q01': g.ptr.quantile(.01), 'ptr_q99': g.ptr.quantile(.99), 'ownfrac_min': g.ownfrac.min()}
                r1.append(row)
                P(f'  {c:10s} ME{st} {sl:10s} n={len(g):5d} p {row["p_med"]:5.1f} |dx| {row["dx_q50"]:5.1f} {row["dx_q90"]:5.1f} '
                  f'{row["dx_q99"]:5.1f} {row["dx_q995"]:5.1f} {row["dx_max"]:5.1f} >45 {row["frac_dx_gt45"]:.3f} xerr {row["xerr_med"]:5.1f} '
                  f'pull {row["pull_q50"]:.2f} {row["pull_q99"]:.2f} {row["pull_q995"]:.2f} sres {row["sres_mean"]:5.2f}+-{row["sres_err"]:.2f} '
                  f'ptr {row["ptr_q01"]:.3f}-{row["ptr_q99"]:.3f} own>= {row["ownfrac_min"]:.2f}')
    pd.DataFrame(r1).to_csv(f'{out}/part1_true_dx_by_slice.csv', index=False, float_format='%.5g')
    # by true p
    r2 = []
    for st in (1, 2, 3, 4):
        g0 = best[best.cell.isin(CE) & (best.det == 2) & (best.st == st)]
        for i in range(len(PBINS) - 1):
            g = g0[(g0.p_true >= PBINS[i]) & (g0.p_true < PBINS[i + 1])]
            if len(g):
                r2.append({'station': f'ME{st}', 'p_true_bin': f'{PBINS[i]}-{PBINS[i + 1]}', 'n': len(g),
                           'dx_q50': g.dx.quantile(.5), 'dx_q99': g.dx.quantile(.99), 'dx_q995': g.dx.quantile(.995),
                           'xerr_med': g.xerr.median(), 'pull_q99': g.pullx.abs().quantile(.99)})
    R2 = pd.DataFrame(r2); R2.to_csv(f'{out}/part1_true_dx_by_p.csv', index=False, float_format='%.5g')
    P('\n  by true p (endcap 3-4 and 4-5 cells pooled):'); P(R2.to_string(index=False, float_format=lambda v: f'{v:.2f}'))
    plot_part1(best, out)

    # ======================= part 2
    W = pd.read_csv(f'{L.PTW}/ana/windows.csv'); W = W[W.set == 'binsxreg']
    thr_ref = {(f'{r.bin}|{r.region}', L.STN.index((r.det, r.st))): (r.dx_window, r.dy_window) for r in W.itertuples()}
    G = {w: pd.read_csv(f'{run}/{w}/gem.csv.gz') for w in ('signal', 'minbias')}
    P('\nGEM rows by station, ring: ' + '; '.join(f'{w}: {g.groupby(["st", "ring"]).size().to_dict()}' for w, g in G.items()))
    objs = {}
    for w, D in (('signal', Ds), ('minbias', Dm)):
        wx, wy = L.seg_thr(D, 'cell', thr_ref)
        ok = (D.S.dx.values < wx) & (~D.measy | (D.S.dy.values < wy))
        nst = D.nst(ok); io = nst >= 2
        IOu, _ = L.track_flags(D, io)
        ps = D.S[ok]
        bp = ps.loc[ps.groupby(['tid', 'sidx']).dx.idxmin()]
        T = D.T.copy(); T['nst'] = nst; T['IOu'] = IOu
        T['cell'] = L.ptbin(T.pt.values) + '|' + L.treg(np.abs(T.eta.values))
        if w == 'signal':
            mt = Ds.mtid[(Ds.M.evt.values % 2 == 1) & ~np.isnan(Ds.mtid)].astype(int)
            sel = np.zeros(len(T), bool); sel[mt] = True
            T = T[sel & T.IOu & T.cell.isin(CE)]
        else:
            T = T[T.IOu & T.cell.isin(CE)]
        gq = G[w].merge(D.T[L.TKEY + ['tid']], on=L.TKEY)
        ng = gq.groupby('tid').size(); T['n_ge0'] = T.tid.map(ng).fillna(0).astype(int)
        gb = gq.groupby('tid').pullx.apply(lambda v: np.abs(v[v > -998]).min() if (v > -998).any() else np.nan)
        T['ge0_best_pull'] = T.tid.map(gb)
        bp = bp[bp.tid.isin(T.tid)]
        T['pattern'] = T.tid.map(bp.groupby('tid').sidx.apply(lambda v: '+'.join(L.SNAME[i] for i in sorted(v))))
        T['ae'] = np.abs(T.eta)
        objs[w] = (T, bp)
        T.to_csv(f'{out}/part2_{w}_objects.csv.gz', index=False, float_format='%.6g')
        bp.to_csv(f'{out}/part2_{w}_passing_segments.csv.gz', index=False, float_format='%.6g')
    P('\nPART 2. binsxreg unseeded objects, track cell endcap 3-4 / 4-5. MinBias: all 5500 events. True muons: odd signal events.')
    for c in CE:
        tm, bm = objs['minbias'][0], objs['minbias'][1]
        ts, bs = objs['signal'][0], objs['signal'][1]
        tm = tm[tm.cell == c]; ts = ts[ts.cell == c]
        bm = bm[bm.tid.isin(tm.tid)]; bs = bs[bs.tid.isin(ts.tid)]
        P(f'\n  {c}: MinBias objects {len(tm)} in 5500 events ({len(tm) / 5500:.4f}/event); true muons {len(ts)}')
        for nm, t in (('MinBias', tm), ('true mu', ts)):
            lk = t.trk_tp >= 0
            P(f'   {nm}: |eta| slices {dict(zip(*np.unique(slab(t.ae.values), return_counts=True)))}; nst {t.nst.value_counts().sort_index().to_dict()}; '
              f'truth-linked {int(lk.sum())} (motherId {t[lk].tp_motherId.value_counts().head(6).to_dict()}, prod r>1cm {int((t[lk].tp_r > 1).sum())}); '
              f'GE0 segs on track {int((t.n_ge0 > 0).sum())}; trk nhits med {t.trk_nhits.median():.0f}; |dxy|>0.1cm {int((t.trk_dxy.abs() > 0.1).sum())}')
            P(f'      patterns: {t.pattern.value_counts().head(6).to_dict()}')
        for nm, b in (('MinBias', bm), ('true mu', bs)):
            for st in (1, 2, 3, 4):
                g = b[(b.det == 2) & (b.st == st)]
                if len(g):
                    P(f'   {nm} ME{st} passing best seg n={len(g):5d}: |dx| med {g.dx.median():5.1f} |pullx| med {g.apx.median():.2f} q90 {g.apx.quantile(.9):.2f} '
                      f'|pully| med {g.apy.median():.2f} nhit med {g.nhit.median():.0f} (<=4: {(g.nhit <= 4).mean():.2f}) nrh10 med {g.nrh10.median():.0f} '
                      f'xerr med {g.xerr.median():.1f} own-linked {(g.nown * 2 >= g.nhit).mean():.2f}' + (f' rings {g.ring.value_counts().to_dict()}' if st == 1 else ''))
    plot_part2(objs, out)

    # ======================= part 3
    part3(Ds, Dm, thr_ref, out, P)
    rep.close()


def scheme_cells(D, scheme):
    """per segment: threshold cell label for the scheme (endcap track bins 3-4 / 4-5 get a scheme label)"""
    S = D.S
    base = S.cell.values.astype(object).copy()
    dom = np.isin(base, CE)
    if scheme in ('bxr', 'pull'):
        return base
    if scheme == 'bxr_pt3':
        lab = np.where(S.bin.values == '3-4', '3-4|endcap pt3', base)
    elif scheme == 'eta':
        lab = S.bin.values + '|endcap ' + slab(S.ae.values)
    elif scheme == 'p':
        lab = 'endcap ' + plab(S.trk_pt.values * np.cosh(S.trk_eta.values))
    out = base.copy(); out[dom] = lab[dom]
    return out


def part3(Ds, Dm, thr_ref, out, P):
    ch0 = SP.chains_bxr()
    res = []
    K = SP.Counter(Ds, Dm)   # cells incl. the |eta| slices
    for scheme in ('bxr', 'bxr_pt3', 'eta', 'p', 'pull'):
        for D in (Ds, Dm):
            D.S['scell'] = scheme_cells(D, scheme)
            D.__dict__.get('_thrcache', {}).pop('scell', None)   # seg_thr caches the label codes per column name
        S = Ds.S
        ev = S[(S.cls == 1) & (S.own == 1) & (S.evt % 2 == 0)]
        lab = ev.scell.values
        cells = sorted(set(Ds.S.scell[np.isin(Ds.S.cell, CE)]) | set(Dm.S.scell[np.isin(Dm.S.cell, CE)]))
        # scheme labels replace the endcap 3-4 / 4-5 cell labels; chain sources naming those cells are expanded to the
        # scheme labels that came from them
        if scheme == 'bxr_pt3':   # derivation sample of the 3-4 endcap cell without tracks below 3 GeV
            ev = ev[~((ev.scell == '3-4|endcap pt3') & (ev.trk_pt < 3))]; lab = ev.scell.values
        sub = {ce: [c for c in cells if c not in CE and (scheme == 'p' or c.startswith(ce))] for ce in CE}
        for ce in CE:
            if ce in cells:
                sub[ce] = [ce]

        def expand(cs):
            return tuple(x for y in cs for x in (sub[y] if y in CE else [y]))
        chains = {}
        for c in cells:
            parent = c if c in CE else ('3-4|endcap' if scheme == 'p' else c.split(' ')[0])
            first = [('3-4|endcap', '4-5|endcap')] if scheme == 'p' else []
            near = [(c, NEIGH[scheme][c.split(' ')[1]])] if scheme in NEIGH else []   # thin cell: merge with its neighbour first
            near = [tuple(x if x in cells else f"{c.split(' ')[0]} {x}" for x in t) for t in near]
            chains[c] = {d: [(c,)] + near + [expand(cs) for cs in first + ch0[parent][d]] for d in (1, 2)}
        allc = sorted(set(cells) | set(SP.CELLS))
        allch = {c: chains.get(c, ch0.get(c)) for c in allc}
        xv, yv = ('apx', 'apy') if scheme == 'pull' else ('dx', 'dy')
        thr = L.thresholds(ev, lab, cells, allch, xv, yv, QS)
        rows = [{'scheme': scheme, 'q': q, 'cell': c, 'station': L.SNAME[si], 'x_cut': v[0], 'y_cut': v[1], 'n_x': v[2],
                 'n_y': v[3], 'x_src': v[4]} for q in QS for (c, si), v in thr[q].items()]
        pd.DataFrame(rows).to_csv(f'{out}/part3_thresholds_{scheme}.csv', index=False, float_format='%.5g')
        for q in QS:
            fl = []
            for D in (Ds, Dm):
                t = dict(thr_ref); t.update(thr[q])
                wx, wy = L.seg_thr(D, 'scell', t)
                if scheme == 'pull':
                    rx, ry = L.seg_thr(D, 'cell', thr_ref)
                    dom = np.isin(D.S.cell.values, CE)
                    okp = (D.S.apx.values < wx) & (~D.measy | (D.S.apy.values < wy))
                    okw = (D.S.dx.values < rx) & (~D.measy | (D.S.dy.values < ry))
                    ok = np.where(dom, okp, okw)
                else:
                    ok = (D.S.dx.values < wx) & (~D.measy | (D.S.dy.values < wy))
                fl.append(L.track_flags(D, D.nst(ok) >= 2)[0])
            sig = K.signal(L.muon_found(Ds, fl[0])); mb = K.minbias(fl[1])
            for c in CE + [x for x in SP.XCELLS]:
                ko, no, ke, ne = sig[(c, 'BsToMuMu')]; lo, hi = L.cp(ko, no); o, pe, blo, bhi = mb[c]
                res.append({'scheme': scheme, 'q': q, 'cell': c, 'k_odd': ko, 'n_odd': no, 'eff_odd': ko / no, 'eff_lo': lo,
                            'eff_hi': hi, 'k_even': ke, 'n_even': ne, 'eff_even': ke / ne, 'mb_objects': o, 'mb_per_event': pe,
                            'mb_lo': blo, 'mb_hi': bhi})
        P(f'  part 3 scheme {scheme} done')
    R = pd.DataFrame(res); R.to_csv(f'{out}/part3_curves.csv', index=False, float_format='%.6g')
    ref = R[(R.scheme == 'bxr') & (R.q == Q0)].set_index('cell')
    wr = []
    for c in CE + SP.XCELLS:
        for scheme in R.scheme.unique():
            cc = R[(R.scheme == scheme) & (R.cell == c)].sort_values('q')
            for f in SP.FS:
                tgt = f * ref.loc[c, 'eff_even']
                ok = cc[cc.eff_even >= tgt - 1e-12]
                x = ok.iloc[0] if len(ok) else cc.iloc[-1]
                wr.append({'cell': c, 'scheme': scheme, 'f': f, 'target_eff_even': tgt, 'reached': int(len(ok) > 0), 'q': x.q,
                           'eff_even': x.eff_even, 'k_odd': x.k_odd, 'n_odd': x.n_odd, 'eff_odd': x.eff_odd, 'eff_lo': x.eff_lo,
                           'eff_hi': x.eff_hi, 'mb_objects': x.mb_objects, 'mb_per_event': x.mb_per_event, 'mb_lo': x.mb_lo,
                           'mb_hi': x.mb_hi, 'ref_k_odd': ref.loc[c, 'k_odd'], 'ref_mb_objects': ref.loc[c, 'mb_objects']})
    WR = pd.DataFrame(wr); WR.to_csv(f'{out}/part3_working_points.csv', index=False, float_format='%.6g')
    P('\nPART 3. Working points (even BsToMuMu eff >= f x binsxreg even eff), odd events: BsToMuMu k/n, MinBias objects (per event)')
    for c in CE + SP.XCELLS:
        P(f'  {c}: binsxreg {int(ref.loc[c, "k_odd"])}/{int(ref.loc[c, "n_odd"])}, MinBias {int(ref.loc[c, "mb_objects"])}')
        for f in SP.FS:
            x = WR[(WR.cell == c) & (WR.f == f)]
            P(f'    f={f:.2f} ' + ' | '.join(f'{r.scheme} q{r.q:g} {int(r.k_odd)}/{int(r.n_odd)} MB {int(r.mb_objects)} ({r.mb_per_event:.4f})'
                                         for r in x.itertuples()))
    plot_part3(R, out)


def plot_part1(best, out):
    fig, axs = plt.subplots(3, 4, figsize=(20, 13))
    cols = {'1.24-1.6': 'C3', '1.6-2.0': 'C2', '2.0-2.4': 'C0'}
    for j, st in enumerate((1, 2, 3, 4)):
        g = best[best.cell.isin(CE) & (best.det == 2) & (best.st == st)]
        ax = axs[0, j]
        for sl, cc in cols.items():
            h = g[g.sl == sl]
            ax.scatter(h.p_true, h.dx, s=4, color=cc, alpha=.5, label=f'track |eta| {sl} (n={len(h)})')
        ax.axhline(50, color='orange', ls=':', label='50 cm: ntuple stores |dx| < 50 only')
        ax.set_xscale('log'); ax.set_xlabel('true muon p [GeV]'); ax.set_ylabel('|dx| best own segment [cm]')
        ax.set_title(f'ME{st}: |dx| vs true p'); ax.legend(fontsize=7)
        ax = axs[1, j]
        for sl, cc in cols.items():
            hist_uo(ax, g[g.sl == sl].dx, 0, 50, 25, f'|eta| {sl}', cc, log=True)
        ax.set_xlabel('|dx| [cm]'); ax.set_ylabel('fraction'); ax.set_title(f'ME{st}: |dx| per |eta| slice'); ax.legend(fontsize=7)
        ax = axs[2, j]
        for sl, cc in cols.items():
            hist_uo(ax, g[g.sl == sl].pullx.where(g[g.sl == sl].pullx > -998).abs(), 0, 5, 25, f'|eta| {sl}', cc, log=True)
        ax.set_xlabel('|pull x| = |dx| / (segment and propagated track error)'); ax.set_ylabel('fraction')
        ax.set_title(f'ME{st}: |pull x| per |eta| slice'); ax.legend(fontsize=7)
    sup(fig, 'True prompt muons (pT > 2, |eta| < 2.4, r < 1 cm), best own CSC segment per station, track cell endcap (|eta| >= 1.24), '
                 'track pT < 5 GeV (3-4 bin incl. 2-3 GeV tracks, as in ptbinned), 7 signal samples, all events. '
                 f'Histograms normalised, first and last bins are under/overflow. {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/part1_true_dx_pull.png', dpi=100); plt.close(fig)


def plot_part2(objs, out):
    tm, bm = objs['minbias']; ts, bs = objs['signal']
    fig, axs = plt.subplots(3, 4, figsize=(20, 13))
    A = axs.flat
    for ax, (v, lo, hi, nb, lab) in zip(A, [('pt', 2, 5, 15, 'track pT [GeV]'), ('ae', 1.2, 2.5, 26, 'track |eta|'),
                                            ('nst', 1, 5, 4, 'stations passing'), ('trk_nhits', 0, 30, 30, 'track valid hits'),
                                            ('trk_dxy', -0.2, 0.2, 40, 'track dxy [cm]'), ('n_ge0', 0, 6, 6, 'GE0 segments on the track'),
                                            ('ge0_best_pull', 0, 10, 20, 'GE0 best |pull x|')]):
        hist_uo(ax, tm[v], lo, hi, nb, 'MinBias objects', 'C3'); hist_uo(ax, ts[v], lo, hi, nb, 'true muons', 'C0')
        ax.set_xlabel(lab); ax.set_ylabel('fraction'); ax.legend(fontsize=7)
    for ax, (v, lo, hi, nb, lab, lg) in zip(list(A)[7:], [('apx', 0, 6, 24, 'best passing segment |pull x|, all CSC stations', False),
                                                          ('apy', 0, 6, 24, 'best passing segment |pull y|, all CSC stations', False),
                                                          ('nhit', 0, 8, 8, 'hits of the best passing segment', False),
                                                          ('nrh10', 0, 60, 30, 'CSC rechits within 10 cm of the track (nrh10)', True),
                                                          ('dx', 0, 50, 25, 'best passing segment |dx| [cm]', False)]):
        x1 = bm[bm.det == 2][v]; x2 = bs[bs.det == 2][v]
        hist_uo(ax, x1, lo, hi, nb, 'MinBias objects', 'C3', log=lg); hist_uo(ax, x2, lo, hi, nb, 'true muons', 'C0', log=lg)
        ax.set_xlabel(lab); ax.set_ylabel('fraction'); ax.legend(fontsize=7)
    sup(fig, 'Inside-out objects found by the binsxreg windows (unseeded, >= 2 stations), track cell endcap 3-4 and 4-5 GeV. '
                 'MinBias: all 5500 events. True muons: prompt muons of odd signal events (7 samples). Normalised, first and last bins are '
                 f'under/overflow. {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/part2_objects_vs_true.png', dpi=100); plt.close(fig)
    # station patterns and ME1 ring
    fig, axs = plt.subplots(1, 2, figsize=(16, 5))
    for ax, (nm, t, c) in zip([axs[0]] * 2, [('MinBias objects', tm, 'C3'), ('true muons', ts, 'C0')]):
        pass
    pm = tm.pattern.value_counts(normalize=True); pt = ts.pattern.value_counts(normalize=True)
    keys = list(pm.index[:8]) + [k for k in pt.index[:8] if k not in pm.index[:8]]
    x = np.arange(len(keys))
    axs[0].bar(x - .2, [pm.get(k, 0) for k in keys], .4, color='C3', label=f'MinBias objects (N={len(tm)})')
    axs[0].bar(x + .2, [pt.get(k, 0) for k in keys], .4, color='C0', label=f'true muons (N={len(ts)})')
    axs[0].set_xticks(x); axs[0].set_xticklabels(keys, rotation=45, ha='right', fontsize=8); axs[0].set_ylabel('fraction')
    axs[0].set_title('passing-station pattern (most frequent)'); axs[0].legend(fontsize=8)
    for i, (nm, b, c) in enumerate([('MinBias objects', bm, 'C3'), ('true muons', bs, 'C0')]):
        g = b[(b.det == 2) & (b.st == 1)].ring.value_counts(normalize=True)
        axs[1].bar(np.arange(3) + (i - .5) * .4, [g.get(1, 0), g.get(4, 0), g.get(2, 0)], .4, color=c,
                   label=f'{nm} (N={int(((b.det == 2) & (b.st == 1)).sum())} ME1 passing segments)')
    axs[1].set_xticks(range(3)); axs[1].set_xticklabels(['ME1/1b (ring 1)', 'ME1/1a (ring 4)', 'ME1/2 (ring 2)'])
    axs[1].set_ylabel('fraction'); axs[1].legend(fontsize=8); axs[1].set_title('ME1 ring of the passing segment')
    sup(fig, f'Endcap 3-4 and 4-5 GeV inside-out objects (binsxreg, unseeded). {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/part2_patterns_rings.png', dpi=100); plt.close(fig)


def plot_part3(R, out):
    cells = CE + SP.XCELLS
    fig, axs = plt.subplots(2, 4, figsize=(22, 10))
    sty = {'bxr': ('k', 'o'), 'bxr_pt3': ('C7', 'v'), 'eta': ('C2', 's'), 'p': ('C1', 'D'), 'pull': ('C4', '^')}
    for ax, c in zip(axs.flat, cells):
        for sc, (col, mk) in sty.items():
            g = R[(R.scheme == sc) & (R.cell == c)].sort_values('q')
            ax.errorbar(g.mb_per_event, g.eff_odd, xerr=[g.mb_per_event - g.mb_lo, g.mb_hi - g.mb_per_event],
                        yerr=[g.eff_odd - g.eff_lo, g.eff_hi - g.eff_odd], color=col, marker=mk, ms=3, lw=1, capsize=1.5, label=sc)
        r = R[(R.scheme == 'bxr') & (R.cell == c) & (R.q == Q0)].iloc[0]
        ax.plot(r.mb_per_event, r.eff_odd, '*', ms=16, mfc='none', mec='r', label=f'binsxreg (ptbinned): {int(r.k_odd)}/{int(r.n_odd)}, {int(r.mb_objects)} obj')
        ax.set_xscale('symlog', linthresh=1e-3); ax.set_xlim(-1e-4, 3)
        ax.set_xlabel('MinBias inside-out objects per event (odd, track cell)'); ax.set_ylabel('BsToMuMu efficiency (odd, truth cell)')
        ax.set_title(c); ax.grid(alpha=.3); ax.legend(fontsize=7)
    sup(fig, 'Endcap low pT: efficiency vs MinBias objects, thresholds derived on even events at q = 0.5 ... 0.999 per station, '
                 'counted on odd events (2750 MinBias events). Error bars: 68% Clopper-Pearson (eff), 68% bootstrap over events (objects). '
                 f'Unseeded. Cells: truth pT/|eta| for signal, track pT/|eta| for MinBias. {TAG}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/part3_curves.png', dpi=100); plt.close(fig)


if __name__ == '__main__':
    main()
