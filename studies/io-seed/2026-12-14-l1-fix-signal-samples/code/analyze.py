#!/usr/bin/env python3
"""Released vs fixed L1 tracker muons on the signal samples: tables and plots (14 Dec 2026). NOT CHECKED.
Definitions in build.py. Reads out/truth.csv.gz, l1.csv.gz, events.csv.gz, files_used.txt.
Writes out/tables/*.csv, out/plots/<view>/*.png, out/summary.md. Deletes nothing.
Views. 'signal' = every truth muon of the analyzer (tp_*), 'prompt' = the subset with production radius < 1 cm.
Regions by truth |eta| for truth muons (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4), by L1 |eta| for fakes.
Intervals. 68% Clopper-Pearson for fractions. Fakes per event: 16-84% of 2000 bootstrap resamples of events (seed 12345),
the difference fixed - released on the same resampled events (paired).
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

DR_CONE = 0.025
REG = [('barrel', 0.0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4), ('abs eta >= 2.4', 2.4, 99.)]
PTB = [('< 3', 0, 3), ('3-4', 3, 4), ('4-5', 4, 5), ('5-10', 5, 10), ('10-40', 10, 40), ('40-200', 40, 200), ('> 200', 200, 1e9)]
ETAB = [0, 0.2, 0.4, 0.6, 0.83, 1.0, 1.24, 1.6, 2.0, 2.4]
SORDER = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM6TeV', 'SingleMuPt1000']
COL = {'rel': '#2c6fbb', 'fix': '#d9531e'}
NAME = {'rel': 'released L1', 'fix': 'fixed L1'}
MK = {'rel': 'o', 'fix': 's'}


def cp(k, n, cl=0.68):
    if n == 0:
        return np.nan, np.nan
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def region(ae):
    return np.select([ae < 0.83, ae < 1.24, ae < 2.4], ['barrel', 'overlap', 'endcap'], default='abs eta >= 2.4')


def ptbin(pt):
    return np.select([pt < b[2] for b in PTB], [b[0] for b in PTB], default='none')


def effrow(g):
    n = len(g)
    r = dict(n=n)
    for c in ('rel', 'fix'):
        k = int(g[f'{c}_found'].sum())
        lo, hi = cp(k, n)
        r.update({f'{c}_k': k, f'{c}_frac': k / n if n else np.nan, f'{c}_lo': lo, f'{c}_hi': hi})
        f = g[g[f'{c}_found'] == 1]
        r[f'{c}_qwrong'] = int((f[f'{c}_l1q'] != f['q']).sum())
    r['gained'] = int(((g.fix_found == 1) & (g.rel_found == 0)).sum())
    r['lost'] = int(((g.fix_found == 0) & (g.rel_found == 1)).sum())
    return r


def eff_table(T):
    rows = []
    for s in [x for x in SORDER if x in set(T['sample'])]:
        t = T[T['sample'] == s]
        for rg, _, _ in REG:
            tr = t[t.reg == rg]
            pts = PTB if rg != 'abs eta >= 2.4' else []
            for pb, _, _ in pts:
                rows.append(dict(sample=s, region=rg, pt=pb, **effrow(tr[tr.ptb == pb])))
            rows.append(dict(sample=s, region=rg, pt='all', **effrow(tr)))
        rows.append(dict(sample=s, region='all', pt='all', **effrow(t)))
    return pd.DataFrame(rows)


def fmt(k, n, lo, hi):
    if n == 0:
        return '0/0'
    if n < 10:
        return f'{k}/{n}'
    return f'{k}/{n} = {k / n:.2f} [{lo:.2f}, {hi:.2f}]'


def boot_fakes(L, E, s, rng_seed=12345, nb=2000):
    ev = E[E['sample'] == s][['file', 'ie']].reset_index(drop=True)
    nev = len(ev)
    rows = []
    f = L[(L['sample'] == s) & (L.fake == 1)].copy()
    f['reg'] = region(np.abs(f.l1_eta.values))
    key = ev.file.astype(str) + ':' + ev.ie.astype(str)
    for rg in ['all', 'barrel', 'overlap', 'endcap', 'abs eta >= 2.4']:
        ff = f if rg == 'all' else f[f.reg == rg]
        cnt = {}
        for c in ('rel', 'fix'):
            g = ff[ff.coll == c]
            k = (g.file.astype(str) + ':' + g.ie.astype(str)).value_counts()
            cnt[c] = key.map(k).fillna(0).values
        rng = np.random.default_rng(rng_seed)
        idx = rng.integers(0, nev, size=(nb, nev))
        br = cnt['rel'][idx].mean(1); bf = cnt['fix'][idx].mean(1)
        bd = bf - br
        q = lambda x: np.percentile(x, [16, 84])
        r = dict(sample=s, region=rg, events=nev, rel_fakes=int(cnt['rel'].sum()), fix_fakes=int(cnt['fix'].sum()),
                 rel_per_event=cnt['rel'].mean(), fix_per_event=cnt['fix'].mean(), diff=cnt['fix'].mean() - cnt['rel'].mean())
        r['rel_lo'], r['rel_hi'] = q(br); r['fix_lo'], r['fix_hi'] = q(bf); r['diff_lo'], r['diff_hi'] = q(bd)
        rows.append(r)
    return rows


def station_table(T):
    rows = []
    b = T[(T.reg == 'barrel') & (T.pt >= 3) & (T.pt < 5)]
    for s in [x for x in SORDER if x in set(b['sample'])] + ['all samples (sum)']:
        t = b if s.startswith('all') else b[b['sample'] == s]
        for pb in ['3-4', '4-5']:
            tp = t[t.ptb == pb]
            for nst in range(0, 5):
                g = tp[tp.nst_dt == nst]
                if len(g) == 0:
                    continue
                r = dict(sample=s, pt=pb, sim_dt_stations=nst, n=len(g),
                         rel_found=int(g.rel_found.sum()), fix_found=int(g.fix_found.sum()),
                         l1track=int((g.nl1trk > 0).sum()), own_fix_l1tk_anywhere=int((g.fix_nown > 0).sum()),
                         csc_sim_hits=int((g.nst_csc > 0).sum()))
                for k in range(0, 5):
                    r[f'dtseg_st{k}'] = int((g.nst_dtseg == k).sum())
                for k in range(0, 5):
                    r[f'fixmiss_dtseg_st{k}'] = int(((g.fix_found == 0) & (g.nst_dtseg == k)).sum())
                for k in range(1, 5):
                    r[f'fix_found_l1nst{k}'] = int(((g.fix_found == 1) & (g.fix_l1nst == k)).sum())
                    r[f'rel_found_l1nst{k}'] = int(((g.rel_found == 1) & (g.rel_l1nst == k)).sum())
                rows.append(r)
    return pd.DataFrame(rows)


def label_kn(ax, x, k, n, c, y):
    ax.text(x, y, f'{k}/{n}', color=COL[c], ha='center', va='center', fontsize=7)


def plot_series(ax, xs, kn, show_all_kn, xunder=None, xover=None):
    """kn[c] = list of (k, n) for the regular bins, plus optional under/over (k, n) at xunder/xover."""
    for ic, c in enumerate(('rel', 'fix')):
        pts = list(zip(xs, kn[c]['bins']))
        if xunder is not None:
            pts = [(xunder, kn[c]['under'])] + pts
        if xover is not None:
            pts = pts + [(xover, kn[c]['over'])]
        dx = (-0.012 if c == 'rel' else 0.012) * (ax.get_xlim()[1] - ax.get_xlim()[0])
        X, Y, LO, HI = [], [], [], []
        for x, (k, n) in pts:
            if n == 0:
                ax.text(x, -0.08 - 0.1 * ic, '0/0', color=COL[c], ha='center', va='center', fontsize=7)
                continue
            lo, hi = cp(k, n)
            X.append(x + dx); Y.append(k / n); LO.append(k / n - lo); HI.append(hi - k / n)
            special = (x == xunder) or (x == xover)
            if n < 10 or special or show_all_kn:
                label_kn(ax, x, k, n, c, -0.08 - 0.1 * ic)
        ax.errorbar(X, Y, yerr=[LO, HI], fmt=MK[c], color=COL[c], ms=5, capsize=2, lw=1.2, label=NAME[c])


def plot_eta(t, s, title_sel, fname, nfiles, nev):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.set_xlim(-0.05, 2.75)
    ae = np.abs(t.eta.values)
    kn = {}
    for c in ('rel', 'fix'):
        fd = t[f'{c}_found'].values
        bins = []
        for lo, hi in zip(ETAB[:-1], ETAB[1:]):
            m = (ae >= lo) & (ae < hi)
            bins.append((int(fd[m].sum()), int(m.sum())))
        m = ae >= 2.4
        kn[c] = dict(bins=bins, over=(int(fd[m].sum()), int(m.sum())))
    xs = [(lo + hi) / 2 for lo, hi in zip(ETAB[:-1], ETAB[1:])]
    plot_series(ax, xs, kn, False, xover=2.6)
    for e in ETAB:
        ax.axvline(e, color='0.85', lw=0.6, zorder=0)
    ax.axvline(2.5, color='k', lw=0.8)
    ax.text(2.6, 1.05, 'overflow\n|eta| >= 2.4', ha='center', fontsize=7)
    ax.axhline(0, color='k', lw=0.6)
    ax.set_ylim(-0.27, 1.12)
    ax.set_xlabel('truth |eta| at the vertex (no underflow, |eta| >= 0)')
    ax.set_ylabel('fraction found (L1 tk muon within dR < 0.025)')
    ax.text(-0.04, -0.08, 'k/n', fontsize=6, color='0.3', ha='left', va='center')
    ax.set_title(f'{s}, {title_sel}, cone dR < {DR_CONE}, {nfiles} files, {nev} events\n'
                 f'region lines at 0.83, 1.24, 2.4. k/n shown where n < 10 and in overflow. NOT CHECKED', fontsize=9)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1.0), fontsize=8)
    fig.tight_layout()
    fig.savefig(fname, dpi=120)
    plt.close(fig)


def plot_pt(t, s, view, fname, nfiles, nev):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.set_xlim(-0.6, len(PTB) - 0.4)
    kn = {}
    for c in ('rel', 'fix'):
        bins = []
        for pb, _, _ in PTB:
            g = t[t.ptb == pb]
            bins.append((int(g[f'{c}_found'].sum()), len(g)))
        kn[c] = dict(bins=bins[1:-1], under=bins[0], over=bins[-1])
    xs = list(range(1, len(PTB) - 1))
    plot_series(ax, xs, kn, False, xunder=0, xover=len(PTB) - 1)
    ax.set_xticks(range(len(PTB)))
    ax.set_xticklabels(['underflow\n< 3'] + [b[0] for b in PTB[1:-1]] + ['overflow\n> 200'])
    ax.axvline(0.5, color='k', lw=0.8); ax.axvline(len(PTB) - 1.5, color='k', lw=0.8)
    ax.axhline(0, color='k', lw=0.6)
    ax.set_ylim(-0.27, 1.12)
    ax.set_xlabel('truth pT [GeV] (bins of unequal width)')
    ax.set_ylabel('fraction found (L1 tk muon within dR < 0.025)')
    ax.set_title(f'{s}, {view} muons, barrel truth |eta| < 0.83, cone dR < {DR_CONE}, {nfiles} files, {nev} events\n'
                 f'k/n shown where n < 10 and in under/overflow. NOT CHECKED', fontsize=9)
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1.0), fontsize=8)
    fig.tight_layout()
    fig.savefig(fname, dpi=120)
    plt.close(fig)


def main():
    out = sys.argv[1]
    T = pd.read_csv(f'{out}/truth.csv.gz')
    L = pd.read_csv(f'{out}/l1.csv.gz')
    E = pd.read_csv(f'{out}/events.csv.gz')
    files = [ln.split() for ln in open(f'{out}/files_used.txt') if ln.strip()]
    nfiles = pd.Series([f[0] for f in files]).value_counts().to_dict()
    nev = E['sample'].value_counts().to_dict()
    T['reg'] = region(np.abs(T.eta.values))
    T['ptb'] = ptbin(T.pt.values)
    os.makedirs(f'{out}/tables', exist_ok=True)
    md = ['# Summary (generated by code/analyze.py). NOT CHECKED', '']
    md.append('Files and events per sample. ' + ', '.join(f'{s} {nfiles.get(s, 0)} files {nev.get(s, 0)} events'
                                                         for s in SORDER if s in nev))
    md.append('')
    for view, sel in (('signal', T), ('prompt', T[T.prompt == 1])):
        et = eff_table(sel)
        et.to_csv(f'{out}/tables/eff_{view}.csv', index=False)
        md.append(f'## Efficiency, {view} truth muons')
        for s in [x for x in SORDER if x in set(et['sample'])]:
            md.append(f'### {s} ({nfiles.get(s)} files, {nev.get(s)} events)')
            md.append('| region | truth pT | n | released L1 | fixed L1 | gained | lost | wrong q rel | wrong q fix |')
            md.append('|---|---|---|---|---|---|---|---|---|')
            for _, r in et[et['sample'] == s].iterrows():
                if r.n == 0:
                    continue
                md.append(f'| {r.region} | {r.pt} | {r.n} | {fmt(r.rel_k, r.n, r.rel_lo, r.rel_hi)} | '
                          f'{fmt(r.fix_k, r.n, r.fix_lo, r.fix_hi)} | {r.gained} | {r.lost} | {r.rel_qwrong}/{r.rel_k} | '
                          f'{r.fix_qwrong}/{r.fix_k} |')
            md.append('')
        pdir = f'{out}/plots/{view}'
        os.makedirs(pdir, exist_ok=True)
        for s in [x for x in SORDER if x in set(sel['sample'])]:
            t = sel[sel['sample'] == s]
            plot_eta(t[t.pt > 5], s, f'{view} muons, truth pT > 5 GeV', f'{pdir}/{s}_eff_vs_abseta_ptgt5.png',
                     nfiles[s], nev[s])
            plot_eta(t[(t.pt > 3) & (t.pt <= 5)], s, f'{view} muons, truth pT 3-5 GeV',
                     f'{pdir}/{s}_eff_vs_abseta_pt3to5.png', nfiles[s], nev[s])
            plot_pt(t[t.reg == 'barrel'], s, view, f'{pdir}/{s}_eff_vs_pt_barrel.png', nfiles[s], nev[s])
    # fakes
    fr = []
    for s in [x for x in SORDER if x in nev]:
        fr += boot_fakes(L, E, s)
    F = pd.DataFrame(fr)
    F.to_csv(f'{out}/tables/fakes_per_event.csv', index=False)
    md.append('## Fakes per event (L1 tracker muon with no truth muon of the analyzer within 0.025), region by L1 |eta|')
    md.append('| sample | region | events | released fakes | per event [68%] | fixed fakes | per event [68%] | fixed - released [68%] |')
    md.append('|---|---|---|---|---|---|---|---|')
    for _, r in F.iterrows():
        md.append(f'| {r["sample"]} | {r.region} | {r.events} | {r.rel_fakes} | {r.rel_per_event:.3f} [{r.rel_lo:.3f}, {r.rel_hi:.3f}] | '
                  f'{r.fix_fakes} | {r.fix_per_event:.3f} [{r.fix_lo:.3f}, {r.fix_hi:.3f}] | '
                  f'{r["diff"]:+.3f} [{r.diff_lo:+.3f}, {r.diff_hi:+.3f}] |')
    md.append('')
    # stations
    for view, sel in (('signal', T), ('prompt', T[T.prompt == 1])):
        S = station_table(sel)
        S.to_csv(f'{out}/tables/barrel_3to5_stations_{view}.csv', index=False)
        md.append(f'## Barrel 3-5 GeV, {view} truth muons, by DT stations with own sim hits')
        md.append('| sample | truth pT | sim DT stations | n | released found | fixed found | L1 track | own fixed L1 tk anywhere | '
                  'own DT seg stations 0/1/2/3/4 | same, not found by fixed L1 | fixed found by L1 nst 1/2/3/4 | released found by L1 nst 1/2/3/4 |')
        md.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
        for _, r in S.iterrows():
            md.append(f'| {r["sample"]} | {r.pt} | {r.sim_dt_stations} | {r.n} | {r.rel_found} | {r.fix_found} | {r.l1track} | '
                      f'{r.own_fix_l1tk_anywhere} | ' + '/'.join(str(r[f"dtseg_st{k}"]) for k in range(5)) + ' | ' +
                      '/'.join(str(r[f"fixmiss_dtseg_st{k}"]) for k in range(5)) + ' | ' +
                      '/'.join(str(r[f"fix_found_l1nst{k}"]) for k in range(1, 5)) + ' | ' +
                      '/'.join(str(r[f"rel_found_l1nst{k}"]) for k in range(1, 5)) + ' |')
        md.append('')
    open(f'{out}/summary.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
