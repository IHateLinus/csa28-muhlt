#!/usr/bin/env python3
"""pT-binned inside-out station windows (15 Dec 2026): windows, validation, efficiency, MinBias objects. NOT CHECKED.

Request A. Yagil 15 Dec 2026 12:42-12:50 PT, "this is bad. we already saw that we need diff treatment of 3-4, 4-5, 5-10,
10-200, >200", "window size will differ a lot". Inputs: the outputs of extract_ptw.py in <run>/signal and <run>/minbias.
usage: analyze_ptw.py <run dir>      (writes into <run>/ana/)

Window sets (a station passes when one of its DT/CSC segments has |dx| < Wx and, if the segment measures y, |dy| < Wy;
a track is found inside-out (io) when >= 2 stations pass; window chosen by the TRACK pT and TRACK |eta|):
  present   overlap.cuts() unchanged: track pT > 15 -> dx-highpt 'pT>15 q=0.995', else y-conditions-v2 flat 99.5%.
  bins      per station and track-pT bin 3-4, 4-5, 5-10, 10-200, >200 GeV, all |eta| pooled.
  binsxreg  per station, track-pT bin and track region (barrel < 0.83, overlap 0.83-1.24, endcap >= 1.24).
Derivation (bins, binsxreg), definitions of y-conditions-v2 / dx-highpt kept: even events (evt % 2 == 0) of the 7 signal
samples pooled; per muon track (track of a prompt truth muon, cls == 1) and station, the best own segment (own = io_seg_tp ==
trk_tp, smallest |dx|). Wx = 99.5% quantile of its |dx|. Wy = 99.5% quantile of |dy| of the best own segment that measures y
and passes Wx of the same cell. No measuring segment in the cell (DT4) -> no dy cut, as in the present code.
Minimum entries [rule of the request]: 200 per cell. A cell with fewer takes its quantile from the next source in its chain:
  bins      (bin, all regions) -> for >200 only: (10-200, all regions)        [request: reuse 10-200 when > 200 is thin]
  binsxreg  (bin, region) -> (bin, region + neighbour) -> (bin, all regions) -> for >200 only: the same chain in 10-200
            neighbour of barrel and of endcap = overlap; neighbour of overlap = barrel for DT, endcap for CSC [choice]
  If no source reaches 200, the last one is used and the cell is flagged (column below200).
FIXME: tracks of 2-3 GeV get the 3-4 window and tracks with |eta| >= 2.4 the endcap window. Neither enters a count above 3 GeV
       of a track in |eta| < 2.4, but the MinBias table lists |eta| > 2.4 and 2-3 GeV for information.
Validation: the present set on ALL events must reproduce BsToMuMu > 3 GeV IO seeded 5560, IO unseeded 5913 of 7396 and MinBias
IO seeded 1188, IO unseeded 6281 in 5500 events; the script stops (exit 3) when it does not.
Counting on ODD events: signal efficiency by truth sample, truth region and truth pT (denominator = prompt truth muons with
tp_pt > 3, |eta| < 2.4, r < 1 cm), 68% Clopper-Pearson; flags
  OI = track pT > 3 and B; IOs = track pT > 3, in_l1tkc1_c025 and io; IOu = track pT > 3 and io; Us = OI or IOs; Uu = OI or IOu.
MinBias objects per event by track pT bin and track region, 68% bootstrap over events (2000 resamples, seed 1, as in
overall-eff-coord2 analyze_overall_coll.py).
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'code/analysis'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-y-conditions/code'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-overlap-outin/code'))
import overlap as ov   # noqa: E402

Q = 0.995
NMIN = 200
PTMIN = 3.0
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']
BEDGE = [3, 4, 5, 10, 200, np.inf]
REGS = ['barrel', 'overlap', 'endcap']
STN = {(1, 1): 'MB1', (1, 2): 'MB2', (1, 3): 'MB3', (1, 4): 'MB4', (2, 1): 'ME1', (2, 2): 'ME2', (2, 3): 'ME3', (2, 4): 'ME4'}
HOME = {1: 'barrel', 2: 'endcap'}
SETS = ['present', 'bins', 'binsxreg']
SAMPLES = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000']
FLAGS = ['OI', 'IOs', 'IOu', 'Us', 'Uu']
FNAME = {'OI': 'outside-in', 'IOs': 'inside-out seeded (l1tkc1, dR<0.025)', 'IOu': 'inside-out unseeded',
         'Us': 'union OI or IO seeded', 'Uu': 'union OI or IO unseeded'}
TKEY = ['sample', 'file', 'ev', 'trk']
NB = 2000


def ptbin(pt):
    """track-pT bin label; pT < 4 (incl. 2-3) -> '3-4' (FIXME, see header)"""
    return np.select([pt < 4, pt < 5, pt < 10, pt < 200], BINS[:4], BINS[4])


def treg(aeta):
    """track region; |eta| >= 2.4 -> endcap (FIXME, see header)"""
    return np.select([aeta < 0.83, aeta < 1.24], REGS[:2], 'endcap')


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    lo = 0.0 if k == 0 else beta.ppf(0.16, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.84, k + 1, n - k)
    return lo, hi


def load(d):
    S = pd.read_csv(f'{d}/segments.csv.gz'); T = pd.read_csv(f'{d}/tracks.csv.gz')
    M = pd.read_csv(f'{d}/per_muon.csv.gz'); E = pd.read_csv(f'{d}/per_event.csv.gz')
    S['bin'] = ptbin(S.trk_pt.values); S['reg'] = treg(S.trk_eta.abs().values)
    return S, T, M, E


# ---------------------------------------------------------------- windows
def derive(S):
    key = TKEY + ['det', 'st']
    own = S[(S.cls == 1) & (S.own == 1) & (S.evt % 2 == 0)]
    best = own.loc[own.groupby(key).dx.idxmin()]
    rows = []

    def chain(mode, det, b, r):
        bl = [b] + (['10-200'] if b == '>200' else [])
        out = []
        for bb in bl:
            if mode == 'binsxreg':
                nb = 'overlap' if r != 'overlap' else HOME[det]
                out += [(bb, (r,)), (bb, tuple(sorted({r, nb})))]
            out.append((bb, tuple(REGS)))
        return out

    for (det, st) in STN:
        bs = best[(best.det == det) & (best.st == st)]
        ow = own[(own.det == det) & (own.st == st) & (own.measy == 1)]
        for mode in ('bins', 'binsxreg'):
            for b in BINS:
                for r in (REGS if mode == 'binsxreg' else ['all']):
                    ch = chain(mode, det, b, r)
                    n_cell = int(((bs.bin == b) & (bs.reg.isin(REGS if r == 'all' else [r]))).sum())
                    src = None
                    for bb, rr in ch:
                        g = bs[(bs.bin == bb) & bs.reg.isin(rr)]
                        if len(g) >= NMIN:
                            src = (bb, rr, g); break
                    if src is None:
                        bb, rr = ch[-1]; src = (bb, rr, bs[(bs.bin == bb) & bs.reg.isin(rr)])
                    bb, rr, g = src
                    wx = float(np.quantile(g.dx, Q)) if len(g) else np.inf
                    # dy: same chain, counted on measuring own segments passing wx, best by |dx|
                    dsrc = None
                    for bb2, rr2 in ch:
                        e = ow[(ow.bin == bb2) & ow.reg.isin(rr2) & (ow.dx < wx)]
                        e = e.loc[e.groupby(key).dx.idxmin()] if len(e) else e
                        if len(e) >= NMIN:
                            dsrc = (bb2, rr2, e); break
                    if dsrc is None:
                        bb2, rr2 = ch[-1]
                        e = ow[(ow.bin == bb2) & ow.reg.isin(rr2) & (ow.dx < wx)]
                        e = e.loc[e.groupby(key).dx.idxmin()] if len(e) else e
                        dsrc = (bb2, rr2, e)
                    bb2, rr2, e = dsrc
                    wy = float(np.quantile(e.dy, Q)) if len(e) else np.inf
                    rows.append({'set': mode, 'station': STN[(det, st)], 'det': det, 'st': st, 'bin': b, 'region': r,
                                 'n_cell': n_cell, 'dx_src_bin': bb, 'dx_src_regions': '+'.join(rr), 'n_dx': len(g),
                                 'dx_window': wx, 'dx_max_in_src': float(g.dx.max()) if len(g) else np.nan,
                                 'frac_dx_gt45': float((g.dx > 45).mean()) if len(g) else np.nan,
                                 'dy_src_bin': bb2, 'dy_src_regions': '+'.join(rr2), 'n_dy': len(e), 'dy_window': wy,
                                 'below200': int(len(g) < NMIN or (0 < len(e) < NMIN))})
    W = pd.DataFrame(rows)
    hi, lo = ov.cuts()
    pres = [{'set': 'present', 'station': STN[k], 'det': k[0], 'st': k[1], 'bin': lab, 'region': 'all',
             'dx_window': c[k][0], 'dy_window': c[k][1]} for lab, c in (('pT<=15', lo), ('pT>15', hi)) for k in STN]
    return pd.concat([W, pd.DataFrame(pres)], ignore_index=True), hi, lo


def windows_for(S, W, wset, hi, lo):
    """per segment row: (Wx, Wy) of its track for window set wset"""
    if wset == 'present':
        C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(S.det, S.st, S.trk_pt)])
        return C[:, 0], C[:, 1]
    w = W[W.set == wset]
    if wset == 'bins':
        m = S[['det', 'st', 'bin']].merge(w[['det', 'st', 'bin', 'dx_window', 'dy_window']], on=['det', 'st', 'bin'], how='left')
    else:
        m = S[['det', 'st', 'bin', 'reg']].merge(w[['det', 'st', 'bin', 'region', 'dx_window', 'dy_window']].rename(
            columns={'region': 'reg'}), on=['det', 'st', 'bin', 'reg'], how='left')
    assert len(m) == len(S) and m.dx_window.notna().all()
    return m.dx_window.values, m.dy_window.values


def nst(S, W, wset, hi, lo):
    wx, wy = windows_for(S, W, wset, hi, lo)
    ok = (S.dx.values < wx) & ((S.measy.values == 0) | (S.dy.values < wy))
    return S[ok][TKEY + ['det', 'st']].drop_duplicates().groupby(TKEY).size().rename('nst')


def flag_tracks(T, ns):
    t = T.merge(ns.reset_index(), on=TKEY, how='left').fillna({'nst': 0})
    t['io'] = (t.nst >= 2).astype(int)
    p = t.pt > PTMIN
    t['OI'] = (p & (t.B == 1)).astype(int); t['IOs'] = (p & (t.in_l1tkc1_c025 == 1) & (t.io == 1)).astype(int)
    t['IOu'] = (p & (t.io == 1)).astype(int); t['Us'] = t.OI | t.IOs; t['Uu'] = t.OI | t.IOu
    return t


def flag_muons(M, t):
    m = M.merge(t[TKEY + ['nst'] + FLAGS], on=TKEY, how='left')
    for f in FLAGS + ['nst']:
        m[f] = m[f].fillna(0).astype(int)
    m['tbin'] = pd.cut(m.tp_pt, BEDGE, right=False, labels=BINS).astype(str)
    return m


# ---------------------------------------------------------------- main
def main():
    run = sys.argv[1]; out = f'{run}/ana'; os.makedirs(out, exist_ok=True)
    rep = open(f'{out}/summary.txt', 'w')

    def P(*x):
        print(*x, flush=True); print(*x, file=rep, flush=True)
    sS, sT, sM, sE = load(f'{run}/signal'); mS, mT, mM, mE = load(f'{run}/minbias')
    P(f'signal: {len(sE)} events, {len(sM)} prompt muons, {len(sS)} segment rows; MinBias: {len(mE)} events, {len(mS)} segment rows')
    W, hi, lo = derive(sS)
    W.to_csv(f'{out}/windows.csv', index=False, float_format='%.4g')
    NS = {ws: (nst(sS, W, ws, hi, lo), nst(mS, W, ws, hi, lo)) for ws in SETS}

    # ---- validation, present set, all events
    st_ = flag_tracks(sT, NS['present'][0]); mt_ = flag_tracks(mT, NS['present'][1]); sm_ = flag_muons(sM, st_)
    b = sm_[(sm_['sample'] == 'BsToMuMu') & (sm_.tp_pt > 3)]
    got = {'Bs muons > 3': len(b), 'Bs IO seeded': int(b.IOs.sum()), 'Bs IO unseeded': int(b.IOu.sum()),
           'MinBias events': len(mE), 'MinBias IO seeded': int(mt_.IOs.sum()), 'MinBias IO unseeded': int(mt_.IOu.sum())}
    ref = {'Bs muons > 3': 7396, 'Bs IO seeded': 5560, 'Bs IO unseeded': 5913, 'MinBias events': 5500,
           'MinBias IO seeded': 1188, 'MinBias IO unseeded': 6281}
    P('\nVALIDATION, present windows, all events (reference: overall-eff-coord2 run-20261215-0853 ana-l1tkc1, unseeded-io run-20261215-1204)')
    for k in ref:
        P(f'  {k:22s} got {got[k]:6d}  reference {ref[k]:6d}  {"OK" if got[k] == ref[k] else "DIFFERS"}')
    # row-by-row: nst of every MinBias track of the unseeded-io extraction, nst of every signal muon of coord2
    old = pd.read_csv(os.path.join(R, 'studies/io-match/2026-12-15-unseeded-io/out/run-20261215-1204/minbias/tracks.csv'),
                      usecols=TKEY + ['nst', 'io', 'B', 'in_l1tkc1_c025'])
    j = old.merge(mt_[TKEY + ['nst', 'io', 'B', 'in_l1tkc1_c025']], on=TKEY, how='left', suffixes=('_old', ''))
    dif = {c: int((j[c].fillna(-1) != j[f'{c}_old']).sum()) for c in ('nst', 'io', 'B', 'in_l1tkc1_c025')}
    P(f'  MinBias tracks of unseeded-io tracks.csv: {len(old)} rows, rows that differ here: {dif}')
    oldm = pd.read_csv(os.path.join(R, 'studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/ana-l1tkc1/per_muon_overall.csv'),
                       usecols=['sample', 'file', 'ev', 'tp_index', 'trk', 'nst', 'B', 'in_l1tkc1_c025', 'tp_pt'])
    P(f'  signal prompt muons: coord2 {len(oldm)}, here {len(sm_)}; nst sum coord2 {int(oldm.nst.sum())}, here {int(sm_.nst.sum())}')
    ok = all(got[k] == ref[k] for k in ref) and all(v == 0 for v in dif.values()) and len(oldm) == len(sm_) \
        and int(oldm.nst.sum()) == int(sm_.nst.sum())
    P(f'  VALIDATION {"PASSED" if ok else "FAILED"}')
    if not ok:
        rep.close(); sys.exit(3)

    # ---- windows table printout
    P('\nWINDOWS (cm), 99.5% quantile, even signal events. n = muon-track stations in the source; * = source below 200')
    for (det, st) in STN:
        w = W[(W.det == det) & (W.st == st)]
        p = w[w.set == 'present'].set_index('bin')
        P(f'  {STN[(det, st)]}: present dx {p.dx_window["pT<=15"]:.1f} / {p.dx_window["pT>15"]:.1f} (<=15 / >15 GeV), '
          f'dy {p.dy_window["pT<=15"]:.1f} / {p.dy_window["pT>15"]:.1f}')
        for r in ['all'] + REGS:
            ww = w[(w.set == ('bins' if r == 'all' else 'binsxreg')) & (w.region == r)].set_index('bin').loc[BINS]
            P(f'    {("bins, all" if r == "all" else "x " + r):12s} dx ' + '  '.join(
                f'{bb} {x.dx_window:5.1f} n{x.n_cell}{"" if (x.dx_src_bin == bb and (x.dx_src_regions == r or r == "all")) else "->" + x.dx_src_bin + ":" + x.dx_src_regions}{"*" if x.below200 else ""}'
                for bb, x in ww.iterrows()))
            P(f'    {"":12s} dy ' + '  '.join(f'{bb} {x.dy_window:5.1f} n{x.n_dy}' for bb, x in ww.iterrows()))

    # ---- efficiency, odd events
    erows, prs = [], []
    MU = {}
    for ws in SETS:
        t = flag_tracks(sT, NS[ws][0]); m = flag_muons(sM, t)
        MU[ws] = m[(m.evt % 2 == 1) & (m.tp_pt > 3)].reset_index(drop=True)
    for ws in SETS:
        m = MU[ws]
        for smp in SAMPLES:
            for reg in ['all'] + REGS:
                for pb in ['all > 3'] + BINS:
                    sel = (m['sample'] == smp) & ((m.region == reg) if reg != 'all' else True) & ((m.tbin == pb) if pb != 'all > 3' else True)
                    g = m[sel]; n = len(g)
                    row = {'set': ws, 'sample': smp, 'region': reg, 'tp_ptbin': pb, 'muons': n}
                    for f in FLAGS:
                        k = int(g[f].sum()); lo_, hi_ = cp(k, n)
                        row[f] = k; row[f'{f}_eff'] = k / n if n else np.nan; row[f'{f}_lo'] = lo_; row[f'{f}_hi'] = hi_
                    if ws != 'present':
                        g0 = MU['present'][sel]
                        for f in ('IOs', 'IOu', 'Us', 'Uu'):
                            row[f'{f}_gain_vs_present'] = int(((g[f] == 1) & (g0[f] == 0)).sum())
                            row[f'{f}_loss_vs_present'] = int(((g[f] == 0) & (g0[f] == 1)).sum())
                    erows.append(row)
    EF = pd.DataFrame(erows); EF.to_csv(f'{out}/efficiency_odd.csv', index=False, float_format='%.5g')
    P('\nSIGNAL EFFICIENCY, odd events, truth pT > 3, all regions (k / n; gain/loss = muons found only with this set / only with present)')
    for smp in SAMPLES:
        for ws in SETS:
            x = EF[(EF.set == ws) & (EF['sample'] == smp) & (EF.region == 'all') & (EF.tp_ptbin == 'all > 3')].iloc[0]
            gl = '' if ws == 'present' else '  IOs +%d/-%d IOu +%d/-%d Uu +%d/-%d' % (
                x.IOs_gain_vs_present, x.IOs_loss_vs_present, x.IOu_gain_vs_present, x.IOu_loss_vs_present,
                x.Uu_gain_vs_present, x.Uu_loss_vs_present)
            P(f'  {smp:15s} {ws:9s} n={x.muons:5d} ' + ' '.join(f'{f} {int(x[f])} ({x[f + "_eff"]:.4f})' for f in FLAGS) + gl)

    # ---- MinBias objects per event, odd events
    ME = mE[mE.evt % 2 == 1].reset_index(drop=True); nev = len(ME)
    idx = {k: i for i, k in enumerate(zip(ME.file, ME.ev))}
    rng = np.random.default_rng(1)
    Wb = np.stack([np.bincount(rng.integers(0, nev, nev), minlength=nev) for _ in range(NB)])
    orows = []
    for ws in SETS:
        t = flag_tracks(mT, NS[ws][1]); t = t[t.evt % 2 == 1].copy()
        t['ei'] = [idx[(f, e)] for f, e in zip(t.file, t.ev)]
        ae = t.eta.abs()
        t['region'] = np.select([ae < 0.83, ae < 1.24, ae < 2.4], REGS, '|eta|>2.4')
        t['pb'] = np.where(t.pt <= PTMIN, 'under 3 (2-3, info)', ptbin(t.pt.values))
        # under-3 bin: 2-3 GeV tracks that pass without the 3 GeV threshold (window of 3-4, FIXME), information only
        u = t.pt <= PTMIN
        t.loc[u, 'IOs'] = ((t.in_l1tkc1_c025 == 1) & (t.io == 1))[u].astype(int)
        t.loc[u, 'IOu'] = t.io[u]; t.loc[u, 'OI'] = t.B[u]
        t.loc[u, 'Us'] = (t.OI | t.IOs)[u]; t.loc[u, 'Uu'] = (t.OI | t.IOu)[u]
        for reg in ['all'] + REGS + ['|eta|>2.4']:
            tr = t if reg == 'all' else t[t.region == reg]
            for pb in ['all > 3', 'under 3 (2-3, info)'] + BINS:
                d = tr[tr.pt > PTMIN] if pb == 'all > 3' else tr[tr.pb == pb]
                row = {'set': ws, 'region': reg, 'trk_ptbin': pb, 'events': nev}
                for f in FLAGS:
                    per = np.bincount(d.ei.values, weights=d[f].values, minlength=nev)
                    bs = Wb @ per / nev
                    row[f'{f}_objects'] = int(per.sum()); row[f'{f}_per_event'] = per.sum() / nev
                    row[f'{f}_lo'] = np.percentile(bs, 16); row[f'{f}_hi'] = np.percentile(bs, 84)
                orows.append(row)
    OB = pd.DataFrame(orows); OB.to_csv(f'{out}/minbias_objects_odd.csv', index=False, float_format='%.5g')
    P(f'\nMINBIAS OBJECTS, odd events ({nev}), per event [68% bootstrap], objects in brackets')
    for reg in ['all'] + REGS:
        for pb in ['all > 3'] + BINS:
            line = []
            for ws in SETS:
                x = OB[(OB.set == ws) & (OB.region == reg) & (OB.trk_ptbin == pb)].iloc[0]
                line.append(f'{ws}: IOs {x.IOs_per_event:.4f} ({x.IOs_objects}) IOu {x.IOu_per_event:.4f} ({x.IOu_objects})')
            P(f'  {reg:8s} {pb:8s} ' + ' | '.join(line))
    rep.close()
    plots(W, OB, out, len(sE), nev)


def plots(W, OB, out, nsig, nev):
    xe = np.array([3, 4, 5, 10, 200, 1000.])
    xc = np.sqrt(xe[:-1] * xe[1:])
    mk = {'barrel': ('o', 'C0', 0.93), 'overlap': ('s', 'C2', 1.0), 'endcap': ('^', 'C3', 1.07)}
    for q, lab in (('dx', '|dx|'), ('dy', '|dy|')):
        fig, axs = plt.subplots(2, 4, figsize=(20, 9), sharex=True)
        for ax, (det, st) in zip(axs.flat, STN):
            w = W[(W.det == det) & (W.st == st)]
            p = w[w.set == 'present'].set_index('bin')[f'{q}_window']
            pv = [p['pT<=15'], p['pT>15']]
            if np.all(np.isfinite(pv)):
                ax.stairs(pv, [3, 15, 1000], color='k', ls='--', lw=1.5, label=f'present (split at 15 GeV)')
            b = w[w.set == 'bins'].set_index('bin').loc[BINS]
            v = b[f'{q}_window'].values
            if np.isfinite(v).any():
                ax.stairs(np.where(np.isfinite(v), v, np.nan), xe, color='grey', lw=2, label='bins (regions pooled)')
            for r in REGS:
                x = w[(w.set == 'binsxreg') & (w.region == r)].set_index('bin').loc[BINS]
                own = (x.dx_src_bin.values == np.array(BINS)) & (x.dx_src_regions.values == r)
                yv = x[f'{q}_window'].values
                m_, c_, f_ = mk[r]
                ax.scatter(xc[own] * f_, yv[own], marker=m_, color=c_, s=40, label=f'bins x {r} (own cell)')
                ax.scatter(xc[~own] * f_, yv[~own], marker=m_, facecolors='none', edgecolors=c_, s=40,
                           label=f'bins x {r} (merged / fallback, < 200)')
            for i_, bb in enumerate(BINS):
                if not np.isfinite(b.loc[bb, f'{q}_window']) and (q == 'dx' or det == 2 or b.loc[bb, 'n_dy'] > 0):
                    ax.annotate('no cut\n(0 entries)', (xc[i_], 1.0), fontsize=7, ha='center', color='grey')
            ax.axhline(50, color='orange', lw=1, ls=':', label='50 cm: ntuple stores |dx| < 50 only' if q == 'dx' else None)
            ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(0.3, 300)
            ax.set_xticks(xc); ax.set_xticklabels(['3-4', '4-5', '5-10', '10-200', '>200\n(open)'], fontsize=8)
            ax.set_title(STN[(det, st)] + ('' if q == 'dx' or det == 2 else '  (dy only for DT with z; MB4: none)'))
            ax.set_xlabel('track pT bin [GeV]'); ax.set_ylabel(f'{lab} window [cm]')
            if (det, st) == (1, 1):
                ax.legend(fontsize=6.5)
        fig.suptitle(f'Inside-out station window {lab} (99.5% quantile of the prompt muon track\'s best own segment) per track-pT bin. '
                     f'Derived on even events of 7 signal samples pooled (probe-v13-prod-v1, PU200, {nsig} events in total), '
                     f'prompt truth muons pT > 2, |eta| < 2.4, r < 1 cm.\nRegion by track |eta|: barrel < 0.83, overlap 0.83-1.24, '
                     f'endcap >= 1.24. Open marker = cell below 200 entries, value from the merged or fallback source (windows.csv). '
                     f'Tracks below 3 GeV not counted. NOT CHECKED', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/windows_{q}.png', dpi=110); plt.close(fig)
    # MinBias objects per event vs track pT bin
    cats = ['under 3 (2-3, info)'] + BINS
    fig, axs = plt.subplots(1, 4, figsize=(22, 5.5), sharey=True)
    sty = {'present': 'k', 'bins': 'C1', 'binsxreg': 'C4'}
    for ax, reg in zip(axs, ['all'] + REGS):
        for i, ws in enumerate(SETS):
            for f, ls, mkk in (('IOu', '-', 'o'), ('IOs', '--', 's')):
                x = OB[(OB.set == ws) & (OB.region == reg)].set_index('trk_ptbin').loc[cats]
                y = x[f'{f}_per_event'].values; lo_ = y - x[f'{f}_lo'].values; hi_ = x[f'{f}_hi'].values - y
                xp = np.arange(len(cats)) + (i - 1) * 0.12 + (0.04 if f == 'IOs' else -0.04)
                yz = np.where(y > 0, y, np.nan)
                ax.errorbar(xp, yz, yerr=[lo_, hi_], color=sty[ws], ls=ls, marker=mkk, ms=4, capsize=2, lw=1,
                            label=f'{ws}, {"unseeded" if f == "IOu" else "seeded"}')
                for xx, yy in zip(xp, y):
                    if yy == 0:
                        ax.annotate('0', (xx, 2e-5), color=sty[ws], fontsize=7, ha='center')
        ax.set_yscale('log'); ax.set_ylim(1e-5, 20)
        ax.set_xticks(range(len(cats))); ax.set_xticklabels(['2-3\n(info, 3-4 window)', '3-4', '4-5', '5-10', '10-200', '>200\n(open)'], fontsize=8)
        ax.set_title(f'track region: {reg}' + (' (|eta| < 2.4 and > 2.4)' if reg == 'all' else ''))
        ax.set_xlabel('track pT bin [GeV]'); ax.grid(alpha=.3)
    axs[0].set_ylabel('inside-out objects per MinBias event'); axs[0].legend(fontsize=7)
    fig.suptitle(f'MinBias PU200 (probe-v13-prod-v1), odd events ({nev}). Inside-out objects = tracks with >= 2 DT/CSC stations passing the window; '
                 f'seeded = also within dR < 0.025 of an l1tkc1 L1 tracker muon. Error bars: 68% bootstrap over events. "0" = no object.\n'
                 f'Random-event control not done (ntuple has no chamber id, README). NOT CHECKED', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/minbias_objects.png', dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
