#!/usr/bin/env python3
"""Inside-out |dx| cut options, stage 2: set the cuts on even events, test on odd events (14 Dec 2026).

A. Yagil 14 Dec 2026, "1+2", "can we combine 1 and 2 ?". Three options, all per station (det, station):
  option 1   cut = C_st, the 95% quantile of the muon's own-segment |dx| in that station
  option 2   cut = sqrt(a^2 + (k/p)^2), fitted to the 95% quantile of own-segment |dx| in momentum bins
  combined   cut = min(sqrt(a^2 + (k/p)^2), C_st)
A scale factor f multiplies every cut of an option. Release point: |dx| < 3 cm in every station.
Reads only the tables written by make_tables.py (see its docstring for the columns).

Choices (stated in the README):
  muon tracks for setting the cuts: cls == 1 (trk_tp is a prompt signal muon), even evt, own segments only
  (io_seg_tp == trk_tp), one entry per (track, station) = the smallest own |dx| in the station.
  minimum entries: 100 per station for option 1; option 2 uses equal-population momentum bins, nbins = min(10, N // 50),
  at least 4 bins, else the fit is declared not done for that station.
  quantile uncertainty: bootstrap, 200 resamples, seed 12345.
  matched station: smallest |dx| over all segments in the station's chambers below the cut (any segment, no truth).
  station count: DT1-4 and CSC1-4 only. GEM cuts are derived and reported, but GEM stations are not counted.
  uncertainties: Clopper-Pearson 68.27% for efficiencies and fractions, Garwood 68.27% for counts.
usage: cut_options.py <tabledir> <outdir>
"""
import sys
import os
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.stats import beta, chi2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker

Q = 0.95
NMIN1 = int(os.environ.get("NMIN1", 100))  # environment override only for debugging on tiny files
SEED = 12345
NBOOT = 200
DTCSC = [(1, s) for s in (1, 2, 3, 4)] + [(2, s) for s in (1, 2, 3, 4)]


def sname(d, s):
    return {1: 'DT', 2: 'CSC', 3: 'GEM'}[d] + str(s)


def cp(k, n, cl=0.6827):
    k, n = np.asarray(k, float), np.asarray(n, float)
    a = (1 - cl) / 2
    lo = np.where(k > 0, beta.ppf(a, k, n - k + 1), 0.0)
    hi = np.where(k < n, beta.ppf(1 - a, k + 1, n - k), 1.0)
    return lo, hi


def garwood(k, cl=0.6827):
    a = (1 - cl) / 2
    lo = 0.5 * chi2.ppf(a, 2 * k) if k > 0 else 0.0
    hi = 0.5 * chi2.ppf(1 - a, 2 * k + 2)
    return lo, hi


def qfun(p, a, k):
    return np.sqrt(a * a + (k / p) ** 2)


def boot_q(v, rng):
    b = [np.quantile(rng.choice(v, len(v)), Q) for _ in range(NBOOT)]
    return float(np.std(b))


def set_cuts(st, out):
    rng = np.random.default_rng(SEED)
    tr = st[(st.cls == 1) & (st.evt % 2 == 0) & (st.mindx_own >= 0)]
    stations = sorted(set(zip(tr.det, tr.st)))
    c1, c2, pts, rows1, rows2 = {}, {}, [], [], []
    for d, s in stations:
        m = tr[(tr.det == d) & (tr.st == s)]
        v, p = m.mindx_own.values, m.p.values
        nmu = len(set(zip(m['sample'], m.evt, m.trk_tp)))
        if len(v) >= NMIN1:
            c1[(d, s)] = float(np.quantile(v, Q)); e1 = boot_q(v, rng); note1 = 'ok'
        else:
            c1[(d, s)] = np.nan; e1 = np.nan; note1 = f'not set, {len(v)} entries < {NMIN1}'
        rows1.append(dict(station=sname(d, s), det=d, st=s, entries=len(v), muons=nmu, C=c1[(d, s)], C_err=e1, note=note1))
        nb = min(10, len(v) // 50)
        fit = dict(station=sname(d, s), det=d, st=s, entries=len(v), muons=nmu, nbins=nb, a=np.nan, a_err=np.nan,
                   k=np.nan, k_err=np.nan, chi2=np.nan, ndf=np.nan, note='')
        if nb >= 4:
            edges = np.quantile(p, np.linspace(0, 1, nb + 1))
            pc, qc, qe = [], [], []
            for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
                mm = (p >= lo) & ((p < hi) if i < nb - 1 else (p <= hi))
                pc.append(float(np.median(p[mm]))); qc.append(float(np.quantile(v[mm], Q)))
                qe.append(max(boot_q(v[mm], rng), 1e-3))
                pts.append(dict(station=sname(d, s), p_lo=lo, p_hi=hi, p_median=pc[-1], n=int(mm.sum()), q95=qc[-1], q95_err=qe[-1]))
            try:
                popt, pcov = curve_fit(qfun, np.array(pc), np.array(qc), sigma=np.array(qe), absolute_sigma=True,
                                       p0=[1.0, 50.0], bounds=([0, 0], [100, 1e5]))
                r = (np.array(qc) - qfun(np.array(pc), *popt)) / np.array(qe)
                fit.update(a=popt[0], a_err=np.sqrt(pcov[0, 0]), k=popt[1], k_err=np.sqrt(pcov[1, 1]),
                           chi2=float((r ** 2).sum()), ndf=nb - 2, note='ok')
            except Exception as ex:  # FIXME: a failed fit leaves option 2 undefined for this station
                fit['note'] = f'fit failed: {ex}'
                print(f'WARNING fit failed for {sname(d, s)}: {ex}', flush=True)
        else:
            fit['note'] = f'not fitted, {len(v)} entries give {nb} bins < 4'
        c2[(d, s)] = (fit['a'], fit['k'])
        rows2.append(fit)
    pd.DataFrame(rows1).to_csv(f'{out}/option1_cuts.csv', index=False, float_format='%.4g')
    pd.DataFrame(rows2).to_csv(f'{out}/option2_fits.csv', index=False, float_format='%.4g')
    pd.DataFrame(pts).to_csv(f'{out}/option2_fit_points.csv', index=False, float_format='%.4g')
    return c1, c2, tr, pd.DataFrame(pts)


def base_cut(opt, d, s, p, c1, c2):
    """cut at f = 1, vectorised in p; NaN where the option has no cut for the station"""
    p = np.asarray(p, float)
    if opt == 'release 3 cm':
        return np.full_like(p, 3.0)
    C = c1.get((d, s), np.nan)
    a, k = c2.get((d, s), (np.nan, np.nan))
    if opt == 'option 1':
        return np.full_like(p, C)
    if opt == 'option 2':
        return qfun(p, a, k)
    if opt == 'combined':
        return np.minimum(qfun(p, a, k), C)
    raise ValueError(opt)


OPTS = ['option 1', 'option 2', 'combined']
COL = {'option 1': '#1f77b4', 'option 2': '#d62728', 'combined': '#2ca02c', 'release 3 cm': '#ff7f0e'}


def track_ratios(st, opt, c1, c2):
    """per track (sample, evt, trk): r1, r2 = smallest and second smallest of mindx_any / cut over DT/CSC stations.
    A track passes >= n stations at scale f exactly when r_n < f."""
    x = st[st.det.isin([1, 2])].copy()
    x['b'] = np.nan
    for d, s in DTCSC:
        m = (x.det == d) & (x.st == s)
        x.loc[m, 'b'] = base_cut(opt, d, s, x.loc[m, 'p'].values, c1, c2)
    nb = x.b.isna().sum()
    if nb:
        print(f'WARNING {opt}: {nb} station rows without a cut, treated as never matched', flush=True)  # FIXME
    x['r'] = (x.mindx_any / x.b).fillna(np.inf)
    x = x.sort_values(['sample', 'evt', 'trk', 'r'])
    key = ['sample', 'evt', 'trk']
    x['rank'] = x.groupby(key).cumcount()
    out = x[x['rank'] == 0][key + ['cls', 'trk_pt', 'p', 'r']].rename(columns={'r': 'r1'})
    second = x[x['rank'] == 1][key + ['r']].rename(columns={'r': 'r2'})
    out = out.merge(second, on=key, how='left')
    out['r2'] = out.r2.fillna(np.inf)
    return out.reset_index(drop=True)


def main():
    tdir, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    st = pd.read_csv(f'{tdir}/station_table.csv.gz')
    mu = pd.read_csv(f'{tdir}/muon_table.csv.gz')
    ev = pd.read_csv(f'{tdir}/events.csv')
    samples = list(dict.fromkeys(mu['sample']))
    log = []

    def P(s=''):
        print(s, flush=True); log.append(s)

    P('io |dx| cut options, ' + ', '.join(f"{s} {int(ev[ev['sample'] == s].events.sum())} events" for s in samples))
    c1, c2, tr, pts = set_cuts(st, out)

    # ---- per-station cut table at f = 1
    rows = []
    for (d, s) in sorted(c1):
        r = dict(station=sname(d, s), option1_C=c1[(d, s)], option2_a=c2[(d, s)][0], option2_k=c2[(d, s)][1])
        for p in (5, 10, 20, 50, 100, 500):
            r[f'option2_p{p}'] = float(base_cut('option 2', d, s, [p], c1, c2)[0])
            r[f'combined_p{p}'] = float(base_cut('combined', d, s, [p], c1, c2)[0])
        rows.append(r)
    cut_tab = pd.DataFrame(rows)
    cut_tab.to_csv(f'{out}/cuts_f1.csv', index=False, float_format='%.3g')
    P('cuts at f = 1 [cm] (set on even events, own segments of prompt muon tracks, all samples pooled)')
    P(cut_tab.to_string(index=False, float_format=lambda v: f'{v:.3g}'))
    P(pd.read_csv(f'{out}/option1_cuts.csv').to_string(index=False))
    P(pd.read_csv(f'{out}/option2_fits.csv').to_string(index=False))

    # ---- containment check on odd events, own segments
    te = st[(st.cls == 1) & (st.evt % 2 == 1) & (st.mindx_own >= 0)]
    crow = []
    for (d, s) in sorted(c1):
        m = te[(te.det == d) & (te.st == s)]
        for opt in OPTS:
            b = base_cut(opt, d, s, m.p.values, c1, c2)
            k = int((m.mindx_own.values < b).sum()); n = len(m)
            lo, hi = cp(k, n) if n else (np.nan, np.nan)
            crow.append(dict(station=sname(d, s), option=opt, entries=n, inside=k, containment=k / n if n else np.nan,
                             lo=float(lo), hi=float(hi)))
    ctab = pd.DataFrame(crow)
    ctab.to_csv(f'{out}/containment_odd.csv', index=False, float_format='%.4g')
    P('containment of own-segment |dx| at f = 1 on odd events (nominal 0.95)')
    P(ctab.to_string(index=False, float_format=lambda v: f'{v:.3f}'))

    # ---- test on odd (and even, for the single-f variant) events
    R = {opt: track_ratios(st, opt, c1, c2) for opt in OPTS + ['release 3 cm']}
    mu = mu[mu.has_trk_pt2 == 1].copy()
    mu['parity'] = mu.evt % 2
    for opt in R:
        t = R[opt][['sample', 'evt', 'trk', 'r1', 'r2']].rename(columns={'r1': f'r1_{opt}', 'r2': f'r2_{opt}'})
        mu = mu.merge(t, on=['sample', 'evt', 'trk'], how='left')
    for c in mu.columns:
        if c.startswith('r1_') or c.startswith('r2_'):
            mu[c] = mu[c].fillna(np.inf)
    both = R['option 1'][(R['option 1'].cls == 0) & (R['option 1'].trk_pt > 2)].merge(
        mu[['sample', 'evt', 'trk']], on=['sample', 'evt', 'trk'])
    P(f'tracks that are both a muon track (tp_trk) and an other track (trk_tp < 0) with io entries: {len(both)}')
    oth = {opt: R[opt][(R[opt].cls == 0) & (R[opt].trk_pt > 2)].copy() for opt in R}
    for opt in oth:
        oth[opt]['parity'] = oth[opt].evt % 2
    mu.to_csv(f'{out}/muon_ratios.csv.gz', index=False, float_format='%.5g')

    fgrid = np.round(np.arange(0.05, 3.0001, 0.01), 2)
    scan = []
    for smp in samples:
        e = ev[(ev['sample'] == smp) & (ev.parity == 1)].iloc[0]
        mm = mu[(mu['sample'] == smp) & (mu.parity == 1)]
        for opt in OPTS + ['release 3 cm']:
            oo = oth[opt][(oth[opt]['sample'] == smp) & (oth[opt].parity == 1)]
            fl = fgrid if opt in OPTS else [1.0]
            m1, m2 = np.sort(mm[f'r1_{opt}'].values), np.sort(mm[f'r2_{opt}'].values)
            o1, o2 = np.sort(oo.r1.values), np.sort(oo.r2.values)
            for f in fl:
                scan.append(dict(sample=smp, option=opt, f=f, events=int(e.events), muons=len(mm),
                                 mu_ge1=int(np.searchsorted(m1, f)), mu_ge2=int(np.searchsorted(m2, f)),
                                 other_tracks=int(e.other_tracks), oth_ge1=int(np.searchsorted(o1, f)),
                                 oth_ge2=int(np.searchsorted(o2, f))))
    scan = pd.DataFrame(scan)
    scan.to_csv(f'{out}/scan_odd.csv', index=False)

    # ---- equal-efficiency comparison on odd events, per sample
    def at_eff(smp, opt, nst, ntarget, parity=1):
        """smallest f at which >= ntarget muons pass; returns f and the other-track set passing"""
        mm = mu[(mu['sample'] == smp) & (mu.parity == parity)] if smp != 'all' else mu[mu.parity == parity]
        r = np.sort(mm[f'r{nst}_{opt}'].values)
        if ntarget == 0:
            return 0.0
        if ntarget > np.isfinite(r).sum():
            return np.nan
        return float(np.nextafter(r[ntarget - 1], np.inf))

    def passing(smp, opt, nst, f, kind):
        if kind == 'mu':
            mm = mu[(mu['sample'] == smp) & (mu.parity == 1)]
            return set(map(tuple, mm.loc[mm[f'r{nst}_{opt}'] < f, ['evt', 'tp']].values))
        oo = oth[opt][(oth[opt]['sample'] == smp) & (oth[opt].parity == 1)]
        return set(map(tuple, oo.loc[oo[f'r{nst}'] < f, ['evt', 'trk']].values))

    eq = []
    for nst in (2, 1):
        for ref, fref in (('option 1', 1.0), ('release 3 cm', 1.0)):
            for smp in samples:
                e = ev[(ev['sample'] == smp) & (ev.parity == 1)].iloc[0]
                nmu = len(mu[(mu['sample'] == smp) & (mu.parity == 1)])
                ref_mu = passing(smp, ref, nst, fref, 'mu'); ref_o = passing(smp, ref, nst, fref, 'oth')
                for opt in OPTS:
                    f = fref if opt == ref else at_eff(smp, opt, nst, len(ref_mu))
                    if np.isnan(f):
                        eq.append(dict(target=f'{ref} f=1', nst=nst, sample=smp, option=opt, f=np.nan, note='efficiency not reachable'))
                        continue
                    pm, po = passing(smp, opt, nst, f, 'mu'), passing(smp, opt, nst, f, 'oth')
                    lo, hi = cp(len(pm), nmu); glo, ghi = garwood(len(po)); flo, fhi = cp(len(po), int(e.other_tracks))
                    b, c = len(ref_o - po), len(po - ref_o)
                    eq.append(dict(target=f'{ref} f=1', nst=nst, sample=smp, option=opt, f=f, events=int(e.events),
                                   muons=nmu, mu_pass=len(pm), eff=len(pm) / nmu, eff_lo=float(lo), eff_hi=float(hi),
                                   other_tracks=int(e.other_tracks), oth_pass=len(po),
                                   oth_lo=glo, oth_hi=ghi, oth_per_event=len(po) / e.events,
                                   oth_frac=len(po) / e.other_tracks, oth_frac_lo=float(flo), oth_frac_hi=float(fhi),
                                   ref_oth_pass=len(ref_o), oth_only_ref=b, oth_only_this=c, diff=c - b,
                                   diff_sigma=np.sqrt(b + c), z=(c - b) / np.sqrt(b + c) if b + c else 0.0))
                # the release point itself
                if ref == 'release 3 cm':
                    continue
                pm, po = passing(smp, 'release 3 cm', nst, 1.0, 'mu'), passing(smp, 'release 3 cm', nst, 1.0, 'oth')
                lo, hi = cp(len(pm), nmu); glo, ghi = garwood(len(po)); flo, fhi = cp(len(po), int(e.other_tracks))
                b, c = len(ref_o - po), len(po - ref_o)
                eq.append(dict(target=f'{ref} f=1', nst=nst, sample=smp, option='release 3 cm (own point)', f=1.0,
                               events=int(e.events), muons=nmu, mu_pass=len(pm), eff=len(pm) / nmu, eff_lo=float(lo),
                               eff_hi=float(hi), other_tracks=int(e.other_tracks), oth_pass=len(po), oth_lo=glo, oth_hi=ghi,
                               oth_per_event=len(po) / e.events, oth_frac=len(po) / e.other_tracks,
                               oth_frac_lo=float(flo), oth_frac_hi=float(fhi), ref_oth_pass=len(ref_o),
                               oth_only_ref=b, oth_only_this=c, diff=c - b, diff_sigma=np.sqrt(b + c),
                               z=(c - b) / np.sqrt(b + c) if b + c else 0.0))
    eq = pd.DataFrame(eq)
    eq.to_csv(f'{out}/equal_eff_odd.csv', index=False, float_format='%.5g')
    P('equal-efficiency comparison, odd events, per sample. f of options 2 and combined = smallest f giving at least '
      'the reference number of muons. diff = other tracks passing this option minus the reference, sigma = sqrt(b+c) '
      'from the tracks passing only one of the two (paired)')
    cols = ['target', 'nst', 'sample', 'option', 'f', 'muons', 'mu_pass', 'eff', 'other_tracks', 'oth_pass',
            'oth_per_event', 'oth_only_ref', 'oth_only_this', 'diff', 'diff_sigma', 'z']
    P(eq[cols].to_string(index=False, float_format=lambda v: f'{v:.4g}'))

    # ---- single f per option, chosen on even events pooled (a trigger has one f), tested on odd
    sf = []
    for nst in (2, 1):
        ne = int((mu[(mu.parity == 0)][f'r{nst}_option 1'] < 1.0).sum())
        fsel = {'option 1': 1.0}
        for opt in ('option 2', 'combined'):
            fsel[opt] = at_eff('all', opt, nst, ne, parity=0)
        for smp in samples:
            e = ev[(ev['sample'] == smp) & (ev.parity == 1)].iloc[0]
            nmu = len(mu[(mu['sample'] == smp) & (mu.parity == 1)])
            ref_o = passing(smp, 'option 1', nst, 1.0, 'oth')
            for opt in OPTS:
                pm, po = passing(smp, opt, nst, fsel[opt], 'mu'), passing(smp, opt, nst, fsel[opt], 'oth')
                b, c = len(ref_o - po), len(po - ref_o)
                sf.append(dict(nst=nst, even_muons_pass_option1=ne, sample=smp, option=opt, f=fsel[opt],
                               muons=nmu, mu_pass=len(pm), eff=len(pm) / nmu, events=int(e.events),
                               other_tracks=int(e.other_tracks), oth_pass=len(po), oth_per_event=len(po) / e.events,
                               diff=c - b, diff_sigma=np.sqrt(b + c), z=(c - b) / np.sqrt(b + c) if b + c else 0.0))
    sf = pd.DataFrame(sf)
    sf.to_csv(f'{out}/single_f_odd.csv', index=False, float_format='%.5g')
    P('single f per option, chosen on even events of all samples pooled to match option 1 f=1, tested on odd events')
    P(sf.to_string(index=False, float_format=lambda v: f'{v:.4g}'))

    # ================= plots
    sel = 'PU200 D128, |dx| window 50 cm, inside-out general tracks'
    # fits
    stations = sorted(c1)
    nc = 4; nr = (len(stations) + nc - 1) // nc
    fig, axs = plt.subplots(nr, nc, figsize=(18, 4.2 * nr), squeeze=False)
    for i, (d, s) in enumerate(stations):
        ax = axs[i // nc, i % nc]
        m = tr[(tr.det == d) & (tr.st == s)]
        nlow = int((m.mindx_own < 1e-3).sum())
        ax.scatter(m.p, np.maximum(m.mindx_own, 1e-3), s=4, color='#9467bd',
                   label=f'own-segment |dx|, even events, N={len(m)} ({nlow} below 1e-3 cm drawn at 1e-3)')
        pp = pts[pts.station == sname(d, s)] if len(pts) else pts
        if len(pp):
            ax.errorbar(pp.p_median, pp.q95, yerr=pp.q95_err, fmt='o', color='k', ms=4,
                        label='95% quantile per p bin (bootstrap error)')
        xx = np.logspace(np.log10(max(1.0, m.p.min())), np.log10(max(m.p.max(), 2.0)), 200)
        if np.isfinite(c1[(d, s)]):
            ax.plot(xx, base_cut('option 1', d, s, xx, c1, c2), '--', color=COL['option 1'], label=f'option 1 C={c1[(d, s)]:.2f}')
        a, k = c2[(d, s)]
        if np.isfinite(a):
            ax.plot(xx, base_cut('option 2', d, s, xx, c1, c2), '-', color=COL['option 2'], label=f'option 2 a={a:.2f} k={k:.0f}')
            ax.plot(xx, base_cut('combined', d, s, xx, c1, c2), ':', color=COL['combined'], lw=2.5, label='combined')
        ax.axhline(3, color=COL['release 3 cm'], ls='-.', label='release 3 cm')
        ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(1e-3, 60)
        ax.set_xlabel('track p [GeV]'); ax.set_ylabel('smallest own-segment |dx| in station [cm]')
        ax.set_title(sname(d, s), fontsize=10); ax.legend(fontsize=7)
    for j in range(len(stations), nr * nc):
        axs[j // nc, j % nc].set_visible(False)
    fig.suptitle(f'Cut setting: prompt signal muon tracks (pT > 2, |eta| < 2.4, r < 1 cm), even events, all 4 samples pooled, '
                 f'{sel}. Entries below 1e-3 cm drawn at 1e-3', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/cuts_vs_p.png', dpi=100); plt.close(fig)

    # efficiency vs other-track rate
    for nst in (2, 1):
        fig, axs = plt.subplots(1, len(samples), figsize=(5.2 * len(samples), 4.8), squeeze=False)
        for i, smp in enumerate(samples):
            ax = axs[0, i]
            sc = scan[scan['sample'] == smp]
            for opt in OPTS:
                t = sc[sc.option == opt]
                ax.plot(t[f'oth_ge{nst}'] / t.events, t[f'mu_ge{nst}'] / t.muons, '-', color=COL[opt], label=f'{opt}, f = 0.05 to 3')
                t1 = t[t.f == 1.0].iloc[0]
                lo, hi = cp(t1[f'mu_ge{nst}'], t1.muons); glo, ghi = garwood(t1[f'oth_ge{nst}'])
                y = t1[f'mu_ge{nst}'] / t1.muons; x = t1[f'oth_ge{nst}'] / t1.events
                ax.errorbar([x], [y], yerr=[[y - lo], [hi - y]], xerr=[[x - glo / t1.events], [ghi / t1.events - x]],
                            fmt='o', color=COL[opt], ms=6, label=f'{opt} f = 1: {t1[f"mu_ge{nst}"]}/{t1.muons} muons, '
                                                               f'{t1[f"oth_ge{nst}"]} other')
                ee = eq[(eq.target == 'option 1 f=1') & (eq.nst == nst) & (eq['sample'] == smp) & (eq.option == opt)]
                if opt != 'option 1' and len(ee) and np.isfinite(ee.f.iloc[0]):
                    ax.plot(ee.oth_per_event, ee.eff, '*', color=COL[opt], ms=13, mec='k',
                            label=f'{opt} at option-1 efficiency, f = {ee.f.iloc[0]:.3f}: {int(ee.oth_pass.iloc[0])} other')
            t1 = sc[sc.option == 'release 3 cm'].iloc[0]
            lo, hi = cp(t1[f'mu_ge{nst}'], t1.muons); glo, ghi = garwood(t1[f'oth_ge{nst}'])
            y = t1[f'mu_ge{nst}'] / t1.muons; x = t1[f'oth_ge{nst}'] / t1.events
            ax.errorbar([x], [y], yerr=[[y - lo], [hi - y]], xerr=[[x - glo / t1.events], [ghi / t1.events - x]], fmt='s',
                        color=COL['release 3 cm'], ms=7,
                        label=f'release 3 cm: {t1[f"mu_ge{nst}"]}/{t1.muons} muons, {t1[f"oth_ge{nst}"]} other')
            ax.set_xlabel(f'other tracks with >= {nst} matched stations, per event')
            ax.set_ylabel(f'muon efficiency (>= {nst} matched DT/CSC stations)')
            ax.set_xscale('log'); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            ax.set_title(f'{smp}, odd events ({int(t1.events)}), {int(t1.muons)} prompt muons with track pT > 2', fontsize=9)
            ax.legend(fontsize=6.5, loc='lower right')
        fig.suptitle(f'Muon efficiency vs other-track rate, >= {nst} matched DT/CSC stations. Prompt muons pT > 2, |eta| < 2.4, r < 1 cm. '
                     f'Other tracks: pT > 2, trk_tp < 0. '
                     f'Cuts set on even events. Error bars: 68% Clopper-Pearson (y), Garwood (x). {sel}', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/eff_vs_other_ge{nst}.png', dpi=100); plt.close(fig)

    # efficiency vs track momentum at the chosen points (option 1 f = 1, others at option-1 efficiency)
    edges = np.array([2, 3, 5, 7, 10, 15, 20, 30, 50, 100, 200, 500, 1000.])
    erows = []
    for nst in (2, 1):
        fig, axs = plt.subplots(1, len(samples), figsize=(5.2 * len(samples), 4.6), squeeze=False)
        for i, smp in enumerate(samples):
            ax = axs[0, i]
            mm = mu[(mu['sample'] == smp) & (mu.parity == 1)]
            ofl = int((mm.p >= edges[-1]).sum())
            for j, opt in enumerate(OPTS + ['release 3 cm']):
                if opt in ('option 1', 'release 3 cm'):
                    f = 1.0
                else:
                    ee = eq[(eq.target == 'option 1 f=1') & (eq.nst == nst) & (eq['sample'] == smp) & (eq.option == opt)]
                    f = float(ee.f.iloc[0])
                    if not np.isfinite(f):
                        continue
                ok = (mm[f'r{nst}_{opt}'] < f).values
                n, _ = np.histogram(mm.p, edges); k, _ = np.histogram(mm.p[ok], edges)
                xc = np.sqrt(edges[:-1] * edges[1:]) * (1 + 0.03 * (j - 1.5))
                has = n > 0
                lo, hi = cp(k[has], n[has]); y = k[has] / n[has]
                small = n[has] < 5
                ax.errorbar(xc[has][~small], y[~small], yerr=[(y - lo)[~small], (hi - y)[~small]], fmt='o', color=COL[opt], ms=4,
                            label=f'{opt} f = {f:.3g}: {k.sum()}/{n.sum()}; overflow p > 1000: {int(((mm.p >= 1000) & ok).sum())}/{ofl}')
                if small.any():
                    ax.errorbar(xc[has][small], y[small], yerr=[(y - lo)[small], (hi - y)[small]], fmt='o', mfc='none',
                                color=COL[opt], ms=4)
                for b in range(len(n)):
                    erows.append(dict(nst=nst, sample=smp, option=opt, f=f, p_lo=edges[b], p_hi=edges[b + 1], muons=int(n[b]), passing=int(k[b])))
            ax.set_xscale('log'); ax.set_ylim(0, 1.05); ax.set_xlim(1.8, 1100)
            ax.set_xlabel('muon track p [GeV]'); ax.set_ylabel(f'muon efficiency (>= {nst} matched DT/CSC stations)')
            ax.set_title(f'{smp}, odd events, prompt muons with track pT > 2', fontsize=9)
            ax.legend(fontsize=6.5, loc='lower right')
        fig.suptitle(f'Muon efficiency vs track momentum, >= {nst} stations, options 2 and combined at the option-1 f = 1 efficiency '
                     f'of each sample. Open markers: bins with < 5 muons. Error bars 68% Clopper-Pearson. {sel}', fontsize=9)
        fig.tight_layout(); fig.savefig(f'{out}/eff_vs_p_ge{nst}.png', dpi=100); plt.close(fig)
    pd.DataFrame(erows).to_csv(f'{out}/eff_vs_p_odd.csv', index=False)
    open(f'{out}/summary.txt', 'w').write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main()
