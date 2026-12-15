#!/usr/bin/env python3
"""Overall efficiency and unmatched objects per event: release, outside-in, inside-out (fixed L1), either.
14 Dec 2026. NOT CHECKED, candidate. Design: ../README.md. usage: analyze_release.py <outdir>

Inputs (written by extract_release.py and analyze_overall.py into <outdir>):
  per_muon_overall.csv         prompt truth muons with the found flags OI, IO, EI of analyze_overall.py (unchanged)
  {signal,minbias}/release_mu.csv, release.csv, tracks.csv, per_event.csv
Definitions
  release object        an hltPhase2L3Muons entry (l3_*) with l3_pt > 3 GeV (all l3_type values kept)
  release found         a release object within dR < c of the prompt truth muon, eta and phi at the vertex on both
                        sides, c = 0.05 (13 Dec 16:57 decision) and c = 0.025 (his cone of 14 Dec 16:24), side by side
  our objects           general tracks passing the path (analyze_overall definitions, track pT > 3), each track once
  object classes, release (rule of code/analysis/compare_ab_v1.py build, with prompt = radius only, see README):
                        each object takes the nearest truth muon (tp_*, any radius, any pT) within dR < c. Of all
                        objects taking the same truth muon the nearest is primary, the others are duplicates.
                        primary on a muon with production radius < 1 cm: matched prompt; >= 1 cm: matched non-prompt.
                        No truth muon within c: other.
  object classes, ours, main rule = truth link tp_trk (the link the efficiency uses): track k is matched prompt when a
                        truth muon with radius < 1 cm has tp_trk == k (any pT, any eta), else matched non-prompt when
                        one with radius >= 1 cm has tp_trk == k, else other. No duplicates by construction.
  object classes, ours, side rule = the release dR rule above (c = 0.05 and 0.025), duplicates counted apart.
  unmatched             objects that are neither matched prompt nor duplicate = matched non-prompt + other.
Intervals: 68% Clopper-Pearson (muons), 68% bootstrap over events, 2000 resamples, seed 1 (objects).
Writes only into <outdir>. Deletes nothing.
"""
import sys
import numpy as np, pandas as pd
from scipy.stats import beta
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

PT_MIN = 3.0
PTE = [2, 3, 4, 5, 10, 40, 200, np.inf]
PTL = ['under 3', '3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
OPTE = [3, 4, 5, 10, 40, 200, np.inf]
OPTL = ['3-4', '4-5', '5-10', '10-40', '40-200', 'over 200']
REGS = ['barrel', 'overlap', 'endcap']
OREGS = ['all', 'barrel', 'overlap', 'endcap', '|eta|>2.4']
SAMPLES = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000']
CONES = {'050': 0.05, '025': 0.025}
# paths: release at the two cones, then ours
PATHS = ['REL050', 'REL025', 'OI', 'IO', 'EI']
NAME = {'REL050': 'release (dR < 0.05)', 'REL025': 'release (dR < 0.025)', 'OI': 'outside-in',
        'IO': 'inside-out (fixed L1)', 'EI': 'either'}
COL = {'REL050': '#d62728', 'REL025': '#d62728', 'OI': '#1f77b4', 'IO': '#2ca02c', 'EI': '#9467bd'}
NB = 2000


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    a = 0.32
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def region_of(aeta):
    return np.select([aeta < 0.83, aeta < 1.24, aeta < 2.4], ['barrel', 'overlap', 'endcap'], '|eta|>2.4')


def muons(out):
    M = pd.read_csv(f'{out}/per_muon_overall.csv')
    RM = pd.read_csv(f'{out}/signal/release_mu.csv')
    assert len(M) == len(RM), (len(M), len(RM))
    for c in ('sample', 'file', 'ev', 'tp_index'):
        assert (M[c].values == RM[c].values).all(), c   # same rows, same order
    for cn, cv in CONES.items():
        M[f'REL{cn}'] = (RM.l3_pt3_mindr < cv).astype(int).values
        M[f'REL{cn}_anypt'] = (RM.l3_any_mindr < cv).astype(int).values
    M['l3_pt3_mindr'] = RM.l3_pt3_mindr.values
    return M


def eff_table(M):
    rows = []
    for smp in SAMPLES:
        m = M[M['sample'] == smp]
        for reg in ['all'] + REGS:
            mr = m if reg == 'all' else m[m.region == reg]
            for pb in ['all > 3'] + PTL:
                d = mr[mr.tp_pt > PT_MIN] if pb == 'all > 3' else mr[mr.ptbin == pb]
                n = len(d)
                row = {'sample': smp, 'region': reg, 'ptbin': pb, 'muons': n}
                for s in PATHS + ['REL050_anypt', 'REL025_anypt', 'trk_ok']:
                    k = int(d[s].sum()); lo, hi = cp(k, n)
                    row[f'{s}_k'] = k; row[f'{s}_eff'] = k / n if n else np.nan; row[f'{s}_lo'] = lo; row[f'{s}_hi'] = hi
                rows.append(row)
    return pd.DataFrame(rows)


def classify_dr(obj, cone):
    """obj: rows of one path with ev key 'ei', nearest truth muon dr_tp_j, dr_tp, dr_tp_r. Returns class per row."""
    cls = np.full(len(obj), 'other', dtype=object)
    near = (obj.dr_tp < cone).values
    o = obj[near].assign(_i=np.flatnonzero(near))
    if len(o):
        o = o.sort_values(['ei', 'dr_tp_j', 'dr_tp'], kind='mergesort')
        first = ~o.duplicated(['ei', 'dr_tp_j'], keep='first')
        c = np.where(first, np.where(o.dr_tp_r < 1, 'prompt', 'nonprompt'), 'duplicate')
        cls[o._i.values] = c
    return cls


def objects(out, smp_dir, sample=None):
    """Per object table for all paths, with classes. Returns (objects, events)."""
    E = pd.read_csv(f'{out}/{smp_dir}/per_event.csv')
    T = pd.read_csv(f'{out}/{smp_dir}/tracks.csv')
    RL = pd.read_csv(f'{out}/{smp_dir}/release.csv')
    if sample is not None:
        E = E[E['sample'] == sample]; T = T[T['sample'] == sample]; RL = RL[RL['sample'] == sample]
    E = E.reset_index(drop=True)
    idx = {k: i for i, k in enumerate(zip(E.file, E.ev))}
    T = T.copy()
    T['OI'] = ((T.pt > PT_MIN) & (T.B == 1)).astype(int)
    T['IO'] = ((T.pt > PT_MIN) & (T.in_l1tkfix_c025 == 1) & (T.io == 1)).astype(int)
    T['EI'] = ((T.OI == 1) | (T.IO == 1)).astype(int)
    T['ei'] = [idx[(f, e)] for f, e in zip(T.file, T.ev)]
    RL = RL[RL.pt > PT_MIN].copy()
    RL['ei'] = [idx[(f, e)] for f, e in zip(RL.file, RL.ev)]
    O = []
    for p in ('OI', 'IO', 'EI'):
        t = T[T[p] == 1].copy().reset_index(drop=True)
        t['path'] = p
        t['cls_link'] = np.where(t.tm_prompt > 0, 'prompt', np.where(t.tm_dif > 0, 'nonprompt', 'other'))
        for cn, cv in CONES.items():
            t[f'cls_dr{cn}'] = classify_dr(t, cv)
        O.append(t[['ei', 'path', 'pt', 'eta', 'cls_link', 'cls_dr050', 'cls_dr025']])
    for cn, cv in CONES.items():
        r = RL.copy().reset_index(drop=True)
        r['path'] = f'REL{cn}'
        r['cls_link'] = classify_dr(r, cv)     # the release has only the dR rule; its own cone
        r['cls_dr050'] = classify_dr(r, 0.05); r['cls_dr025'] = classify_dr(r, 0.025)
        O.append(r[['ei', 'path', 'pt', 'eta', 'cls_link', 'cls_dr050', 'cls_dr025', 'type']])
    O = pd.concat(O, ignore_index=True)
    O['region'] = region_of(O.eta.abs().values)
    O['ptbin'] = pd.cut(O.pt, OPTE, right=False, labels=OPTL).astype(str)
    return O, E


def boot(O, nev, rule, label):
    """Objects per event by path, region, pT bin and class. rule: column with the class (cls_link main)."""
    rng = np.random.default_rng(1)
    W = np.stack([np.bincount(rng.integers(0, nev, nev), minlength=nev) for _ in range(NB)])
    rows = []
    for p in PATHS:
        op = O[O.path == p]
        for reg in OREGS:
            orr = op if reg == 'all' else op[op.region == reg]
            for pb in ['all > 3'] + OPTL:
                d = orr if pb == 'all > 3' else orr[orr.ptbin == pb]
                row = {'sample': label, 'rule': rule, 'path': p, 'region': reg, 'ptbin': pb, 'events': nev}
                c = d[rule].values
                sel = {'all': np.ones(len(d), bool), 'prompt': c == 'prompt', 'duplicate': c == 'duplicate',
                       'unmatched': (c == 'nonprompt') | (c == 'other'), 'nonprompt': c == 'nonprompt', 'other': c == 'other'}
                for k, s in sel.items():
                    per = np.bincount(d.ei.values[s], minlength=nev).astype(float)
                    bs = W @ per / nev
                    row[f'{k}_n'] = int(per.sum()); row[f'{k}_mean'] = per.sum() / nev
                    row[f'{k}_lo'] = np.percentile(bs, 16); row[f'{k}_hi'] = np.percentile(bs, 84)
                rows.append(row)
    return pd.DataFrame(rows)


def kn(ax, x, y, k, n, c, dy):
    ax.annotate(f'{k}/{n}', (x, y), xytext=(0, dy), textcoords='offset points', ha='center', fontsize=6, color=c)


def plot_eff_pt(E, out, nfiles, smp):
    fig, axs = plt.subplots(1, 4, figsize=(19, 5), sharey=True)
    series = ['REL050', 'OI', 'IO', 'EI']
    for ax, reg in zip(axs, ['all'] + REGS):
        d = E[(E['sample'] == smp) & (E.region == reg) & (E.ptbin != 'all > 3')].set_index('ptbin').loc[PTL]
        x = np.arange(len(PTL))
        for i, s in enumerate(series):
            xs = x + (i - 1.5) * 0.1
            y = d[f'{s}_eff'].values
            ax.errorbar(xs, y, yerr=[y - d[f'{s}_lo'].values, d[f'{s}_hi'].values - y], fmt='o-', ms=4, color=COL[s],
                        label=NAME[s])
            for j in range(len(PTL)):
                n, k = int(d.muons.iloc[j]), int(d[f'{s}_k'].iloc[j])
                if n and (n < 10 or j == 0 or j == len(PTL) - 1):
                    kn(ax, xs[j], y[j], k, n, COL[s], -10 - 8 * i)
        y = d['REL025_eff'].values
        ax.plot(x - 0.27, y, 'o', mfc='none', color=COL['REL025'], ms=6, label=NAME['REL025'])
        ax.set_xticks(x); ax.set_xticklabels([f'{p}\n(n={int(n)})' for p, n in zip(PTL, d.muons.values)], fontsize=7)
        ax.set_ylim(-0.2, 1.1); ax.set_xlim(-0.5, len(PTL) - 0.5); ax.grid(alpha=0.3)
        ax.set_title(reg + (' (|eta| < 2.4)' if reg == 'all' else ''), fontsize=9)
        ax.set_xlabel('truth pT [GeV] (first bin underflow 2-3, last bin overflow > 200)', fontsize=8)
    axs[0].set_ylabel('fraction of all prompt truth muons found'); axs[0].legend(fontsize=7, loc='lower right')
    fig.suptitle(f'{smp} probe v13 PU200 D128 ({nfiles[smp]} files). Prompt truth muons |eta| < 2.4, r < 1 cm. Object pT > 3 GeV. '
                 f'Release seeded by the released L1 tracker muons (barrel eta bug), inside-out by the fixed L1.\n'
                 f'k/n in each series colour for under/overflow bins and n < 10. NOT CHECKED', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/eff_vs_pt_four_{smp}.png', dpi=110); plt.close(fig)


def plot_table(H, B, out, nev_mb):
    series = ['REL050', 'OI', 'IO', 'EI']
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(19, 5.5))
    x = np.arange(len(SAMPLES))
    for i, s in enumerate(series):
        xs = x + (i - 1.5) * 0.12
        y = np.array([H.loc[smp, f'{s}_eff'] for smp in SAMPLES])
        lo = np.array([H.loc[smp, f'{s}_lo'] for smp in SAMPLES]); hi = np.array([H.loc[smp, f'{s}_hi'] for smp in SAMPLES])
        a1.errorbar(xs, y, yerr=[y - lo, hi - y], fmt='o', ms=5, color=COL[s], label=NAME[s])
        for j, smp in enumerate(SAMPLES):
            a1.annotate(f"{int(H.loc[smp, f'{s}_k'])}", (xs[j], y[j]), xytext=(0, -12 - 7 * i), textcoords='offset points',
                        ha='center', fontsize=6, color=COL[s])
    y = np.array([H.loc[smp, 'REL025_eff'] for smp in SAMPLES])
    a1.plot(x - 0.24, y, 'o', mfc='none', ms=7, color=COL['REL025'], label=NAME['REL025'])
    a1.set_xticks(x); a1.set_xticklabels([f'{s}\nn={int(H.loc[s, "muons"])}' for s in SAMPLES], fontsize=8)
    a1.set_ylim(0, 1.05); a1.grid(alpha=0.3); a1.set_ylabel('efficiency (found / all prompt truth muons > 3 GeV)')
    a1.legend(fontsize=7, loc='lower left'); a1.set_title('efficiency, counts k under each point', fontsize=9)
    smps = SAMPLES + ['MinBias']; x = np.arange(len(smps))
    for i, s in enumerate(series):
        xs = x + (i - 1.5) * 0.12
        r = [B[(B['sample'] == smp) & (B.path == s) & (B.region == 'all') & (B.ptbin == 'all > 3')].iloc[0] for smp in smps]
        y = np.array([q.unmatched_mean for q in r])
        a2.errorbar(xs, y, yerr=[y - np.array([q.unmatched_lo for q in r]), np.array([q.unmatched_hi for q in r]) - y],
                    fmt='o', ms=5, color=COL[s], label=NAME[s])
        for j, q in enumerate(r):
            a2.annotate(f'{q.unmatched_n}', (xs[j], max(y[j], 1e-3)), xytext=(0, 6 + 7 * i), textcoords='offset points',
                        ha='center', fontsize=6, color=COL[s])
    r = [B[(B['sample'] == smp) & (B.path == 'REL025') & (B.region == 'all') & (B.ptbin == 'all > 3')].iloc[0] for smp in smps]
    a2.plot(x - 0.24, [q.unmatched_mean for q in r], 'o', mfc='none', ms=7, color=COL['REL025'], label=NAME['REL025'])
    a2.set_yscale('symlog', linthresh=1e-2); a2.set_ylim(0, 1.5); a2.set_xticks(x)
    a2.set_xticklabels([f'{s}\n{int(B[(B["sample"] == s)].events.iloc[0])} ev' for s in smps], fontsize=8)
    a2.grid(alpha=0.3); a2.set_ylabel('unmatched objects per event (68% bootstrap)')
    a2.set_title('objects not matched to a prompt truth muon, duplicates excluded; object counts above points', fontsize=9)
    fig.suptitle('Efficiency and unmatched objects per event. probe v13 PU200 D128. Prompt truth muons |eta| < 2.4, r < 1 cm, '
                 'truth pT > 3; objects pT > 3 GeV. Release = hltPhase2L3Muons seeded by the released L1 (barrel eta bug).\n'
                 'Our objects matched by the track truth link, release by dR. Categorical axis, no under/overflow. '
                 'NOT CHECKED', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{out}/table_four_paths.png', dpi=110); plt.close(fig)


def main():
    out = sys.argv[1]
    fl = pd.read_csv(f'{out}/file_list.txt', sep=' ', header=None, names=['sample', 'f'])
    nfiles = fl['sample'].value_counts().to_dict()
    M = muons(out)
    M[['sample', 'file', 'ev', 'tp_index', 'tp_pt', 'tp_eta', 'region', 'ptbin', 'trk_ok', 'OI', 'IO', 'EI', 'REL050',
       'REL025', 'REL050_anypt', 'REL025_anypt', 'l3_pt3_mindr']].to_csv(f'{out}/per_muon_four.csv', index=False,
                                                                          float_format='%.6g')
    E = eff_table(M); E.to_csv(f'{out}/efficiency_four.csv', index=False, float_format='%.5g')
    Bs, Os = [], []
    nev = {}
    for smp in SAMPLES:
        O, EV = objects(out, 'signal', smp); nev[smp] = len(EV)
        for rule in ('cls_link', 'cls_dr050', 'cls_dr025'):
            Bs.append(boot(O, len(EV), rule, smp))
        Os.append(O.assign(sample=smp))
    O, EV = objects(out, 'minbias'); nev['MinBias'] = len(EV)
    for rule in ('cls_link', 'cls_dr050', 'cls_dr025'):
        Bs.append(boot(O, len(EV), rule, 'MinBias'))
    Os.append(O.assign(sample='MinBias'))
    B = pd.concat(Bs, ignore_index=True); B.to_csv(f'{out}/objects_per_event.csv', index=False, float_format='%.5g')
    OA = pd.concat(Os, ignore_index=True); OA.to_csv(f'{out}/per_object.csv', index=False, float_format='%.6g')
    rep = open(f'{out}/summary_release.txt', 'w')

    def P(*x):
        print(*x); print(*x, file=rep)
    P('Files per sample:', nfiles); P('Events per sample:', nev)
    Bm = B[(B.rule == 'cls_link') & (B.region == 'all') & (B.ptbin == 'all > 3')]
    H = E[(E.region == 'all') & (E.ptbin == 'all > 3')].set_index('sample')
    # combined table
    rows = []
    for smp in SAMPLES + ['MinBias']:
        r = {'sample': smp, 'events': nev[smp]}
        if smp in H.index:
            h = H.loc[smp]; r['n_prompt'] = int(h.muons)
            for s in PATHS:
                r[f'eff_{s}'] = f'{int(h[s + "_k"])}/{int(h.muons)} = {h[s + "_eff"]:.3f} [{h[s + "_lo"]:.3f},{h[s + "_hi"]:.3f}]'
        for s in PATHS:
            q = Bm[(Bm['sample'] == smp) & (Bm.path == s)].iloc[0]
            r[f'unmatched_per_ev_{s}'] = f'{q.unmatched_mean:.4f} [{q.unmatched_lo:.4f},{q.unmatched_hi:.4f}] ({q.unmatched_n})'
            r[f'all_per_ev_{s}'] = f'{q.all_mean:.4f} ({q.all_n})'
            r[f'dup_{s}'] = int(q.duplicate_n)
        rows.append(r)
    CT = pd.DataFrame(rows); CT.to_csv(f'{out}/combined_table.csv', index=False)
    pd.set_option('display.width', 300); pd.set_option('display.max_rows', 3000); pd.set_option('display.max_columns', 100)
    P('\nCombined table (efficiency k/n [68% CP]; unmatched objects per event [68% bootstrap] (count); objects pT > 3)')
    for r in rows:
        P(f"\n{r['sample']}  events {r['events']}" + (f"  n prompt > 3 GeV {r['n_prompt']}" if 'n_prompt' in r else ''))
        for s in PATHS:
            P(f"  {NAME[s]:24s} " + (f"eff {r['eff_' + s]:36s} " if 'n_prompt' in r else '') +
              f"unmatched/ev {r['unmatched_per_ev_' + s]:30s} all/ev {r['all_per_ev_' + s]:18s} duplicates {r['dup_' + s]}")
    P('\nRelease found also without the pT > 3 cut on the HLT muon (k): ' + ', '.join(
        f"{s}: {int(H.loc[s, 'REL050_anypt_k'])} (0.05) {int(H.loc[s, 'REL025_anypt_k'])} (0.025)" for s in SAMPLES))
    MM = M[M.tp_pt > PT_MIN]
    P('\nPrompt muons > 3 GeV with the nearest release HLT muon (pT > 3) at 0.025 <= dR < 0.05 (found only at 0.05): ' +
      ', '.join(f"{s} {int(((MM['sample'] == s) & (MM.l3_pt3_mindr >= 0.025) & (MM.l3_pt3_mindr < 0.05)).sum())}" for s in SAMPLES))
    P('Same for 0.05 <= dR < 0.3: ' + ', '.join(
        f"{s} {int(((MM['sample'] == s) & (MM.l3_pt3_mindr >= 0.05) & (MM.l3_pt3_mindr < 0.3)).sum())}" for s in SAMPLES))
    rl = OA[OA.path == 'REL050']
    P('\nRelease HLT muon type bits (reco::Muon::type), objects pT > 3, all samples: ' +
      str(rl.groupby('sample')['type'].value_counts().to_dict()))
    P('\nEfficiency by region and truth pT bin (k/n)')
    t = E.copy()
    for s in PATHS + ['trk_ok']:
        t[s] = t[f'{s}_k'].astype(str) + '/' + t.muons.astype(str)
    P(t[['sample', 'region', 'ptbin', 'trk_ok', 'REL050', 'REL025', 'OI', 'IO', 'EI']].rename(
        columns={'trk_ok': 'track>3', 'REL050': 'release0.05', 'REL025': 'release0.025', 'OI': 'outside-in',
                 'IO': 'inside-out', 'EI': 'either'}).to_string(index=False))
    P('\nObjects per event, all rules, by region (all pT > 3). rule cls_link = our tracks by truth link, release by dR at '
      'its own cone; cls_dr050 / cls_dr025 = every path by the dR rule at that cone')
    b = B[B.ptbin == 'all > 3'][['sample', 'rule', 'path', 'region', 'events', 'all_n', 'all_mean', 'prompt_n', 'duplicate_n',
                                'unmatched_n', 'unmatched_mean', 'unmatched_lo', 'unmatched_hi', 'nonprompt_n', 'other_n',
                                'other_mean']]
    P(b.to_string(index=False, float_format=lambda v: f'{v:.4g}'))
    rep.close()
    plot_table(H, B[B.rule == 'cls_link'], out, nev['MinBias'])
    for smp in ('BsToMuMu', 'ZMM'):
        plot_eff_pt(E, out, nfiles, smp)
    print('ANALYZE_RELEASE END ok')


if __name__ == '__main__':
    main()
