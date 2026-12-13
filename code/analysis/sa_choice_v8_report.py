#!/usr/bin/env python3
"""muhlt sa-match v8-choice report (13 Dec 2026): tables and plots for items 1-4 from the tables of sa_choice_v8.py.

Common selection: prompt truth muons (production r < 1 cm), truth pT > 2 GeV, with a truth-matched HLT general track
(any pT; a track at pT <= 2 GeV is never inside the windows, so it counts as not found). Regions by truth |eta|:
barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4 (truth muons at |eta| >= 2.4 are left out and counted in the log).
SA cost regions by SA |eta| (barrel < 0.83, overlap 0.83-1.24, endcap >= 1.24, all SA kept).
Intervals: 68% Clopper-Pearson for fractions; 68% Garwood (exact Poisson) for counts per event; standard error of the
mean for tracks per SA; 68% distribution-free order-statistic interval for quantiles.
usage: sa_choice_v8_report.py <data dir> <out dir>
"""
import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SAMPLES = ['singlemupt10', 'singlemupt100', 'zmm', 'ttbar', 'bstomumu']
SNAME = {'singlemupt10': 'SingleMuPt10', 'singlemupt100': 'SingleMuPt100', 'zmm': 'ZMM', 'ttbar': 'TTbar', 'bstomumu': 'BsToMuMu'}
REG = [('barrel', 0.0, 0.83), ('overlap', 0.83, 1.24), ('endcap', 1.24, 2.4)]
REGT = {'barrel': 'barrel |eta| < 0.83', 'overlap': 'overlap 0.83-1.24', 'endcap': 'endcap 1.24-2.4'}
LNAME = {'rel': 'release l1sa (probe-v9)', 'byp': 'bypass l1sb (probe-v9)', 'dedup': 'bypass + dedup 0.001 rad l1sb (probe-v10)',
         'kmtfkeep': 'EMULATION keep KMTF of pair (offline, ntuple)'}
COL = {'rel': '#257de0', 'byp': '#f47230', 'dedup': '#00b894', 'kmtfkeep': '#6a4ce2'}
FOOT = ('CMSSW_20_1_0_pre5, PU200, D128. Prompt truth muons (r < 1 cm), pT > 2 GeV, with a truth-matched HLT general track. '
        'Windows |dphi| < 0.08, |deta| < 0.5 bmtf, 0.1 omtf, emtf; tracks pT > 2. Not checked independently.')
RULES = {'r1': 'R1: SA with dR < 0.1 to truth at its station, true track inside its windows',
         'r2': 'R2: true track inside the windows of any SA of the list'}


def cp(k, n, cl=0.68):
    if n == 0:
        return np.nan, np.nan, np.nan
    a = (1 - cl) / 2
    lo = stats.beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return k / n, lo, hi


def garwood(k, cl=0.68):
    a = (1 - cl) / 2
    lo = stats.chi2.ppf(a, 2 * k) / 2 if k > 0 else 0.0
    hi = stats.chi2.ppf(1 - a, 2 * k + 2) / 2
    return lo, hi


def qci(x, q, cl=0.68):
    x = np.sort(np.asarray(x)); n = len(x)
    if n == 0:
        return np.nan, np.nan, np.nan, 0
    a = (1 - cl) / 2
    v = np.quantile(x, q)
    il = int(stats.binom.ppf(a, n, q)) - 1; ih = int(stats.binom.ppf(1 - a, n, q))
    lo = x[max(il, 0)]; hi = x[min(ih, n - 1)] if ih <= n - 1 else np.inf
    return v, lo, hi, n


def region(eta):
    a = np.abs(eta)
    out = np.full(len(a), '', dtype=object)
    for name, lo, hi in REG:
        out[(a >= lo) & (a < hi)] = name
    return out


def sa_region(eta):
    a = np.abs(eta)
    return np.where(a < 0.83, 'barrel', np.where(a < 1.24, 'overlap', 'endcap'))


def main(dd, od):
    M = pd.concat([pd.read_csv(os.path.join(dd, s, 'muons.csv')) for s in SAMPLES], ignore_index=True)
    S = pd.concat([pd.read_csv(os.path.join(dd, s, 'sas.csv')) for s in SAMPLES], ignore_index=True)
    E = pd.concat([pd.read_csv(os.path.join(dd, s, 'events.csv')) for s in SAMPLES], ignore_index=True)
    P = pd.concat([pd.read_csv(os.path.join(dd, s, 'pairs.csv')) for s in SAMPLES if os.path.getsize(os.path.join(dd, s, 'pairs.csv'))],
                  ignore_index=True)
    M['region'] = region(M.tp_eta.values)
    S['region'] = sa_region(S.eta.values)
    nev = E.groupby('sample').size().to_dict()
    log = []
    base = (M.prompt == 1) & (M.tp_pt > 2)
    for s in SAMPLES:
        m0 = base & (M.list == 'rel') & (M.surf == 'me2only') & (M['sample'] == s)
        log.append(f'{SNAME[s]}: {nev[s]} events; prompt truth muons pT > 2: {int(m0.sum())}, with a truth-matched track '
                   f'{int((m0 & (M.has_trk == 1)).sum())}, of these at |eta| >= 2.4 (left out) '
                   f'{int((m0 & (M.has_trk == 1) & (M.region == "")).sum())}; non-prompt truth muons pT > 2 (left out) '
                   f'{int(((M.prompt == 0) & (M.tp_pt > 2) & (M.list == "rel") & (M.surf == "me2only") & (M["sample"] == s)).sum())}')
    D = M[base & (M.has_trk == 1) & (M.region != '')].copy()

    # ---------------- item 1 ----------------
    rows = []
    for s in SAMPLES:
        for rg, _, _ in REG:
            for ln in ('rel', 'byp', 'dedup'):
                m = D[(D['sample'] == s) & (D.region == rg) & (D.list == ln) & (D.surf == 'me2only')]
                for r in ('r1', 'r2'):
                    k, n = int(m[f'{r}_found'].sum()), len(m)
                    f, lo, hi = cp(k, n)
                    rows.append(dict(sample=SNAME[s], region=rg, list=ln, rule=r, found=k, N=n, frac=f, lo68=lo, hi68=hi))
    T1 = pd.DataFrame(rows)
    T1.to_csv(os.path.join(od, 'item1_found.csv'), index=False, float_format='%.4f')
    rows = []
    for s in SAMPLES:
        for rg, _, _ in REG:
            for ln in ('rel', 'byp', 'dedup'):
                m = S[(S['sample'] == s) & (S.region == rg) & (S.list == ln) & (S.surf == 'me2only')]
                d = dict(sample=SNAME[s], region=rg, list=ln, events=nev[s], n_sa=len(m))
                for r in ('r1', 'r2'):
                    u = int((m[f'{r}_matched'] == 0).sum()); lo, hi = garwood(u)
                    d[f'{r}_unmatched'] = u; d[f'{r}_unm_per_ev'] = u / nev[s]
                    d[f'{r}_unm_lo68'] = lo / nev[s]; d[f'{r}_unm_hi68'] = hi / nev[s]
                d['trk_per_sa_mean'] = m.ntrk_in.mean() if len(m) else np.nan
                d['trk_per_sa_sem'] = m.ntrk_in.std(ddof=1) / np.sqrt(len(m)) if len(m) > 1 else np.nan
                d['trk_per_sa_max'] = m.ntrk_in.max() if len(m) else np.nan
                d['sa_per_ev'] = len(m) / nev[s]
                rows.append(d)
    C1 = pd.DataFrame(rows)
    C1.to_csv(os.path.join(od, 'item1_cost.csv'), index=False, float_format='%.4f')

    fig, axs = plt.subplots(4, 3, figsize=(17, 16), sharex=True)
    x0 = np.arange(len(SAMPLES)); off = {'rel': -0.22, 'byp': 0.0, 'dedup': 0.22}
    for c, (rg, _, _) in enumerate(REG):
        for ir, r in enumerate(('r1', 'r2')):
            ax = axs[ir, c]
            for ln in ('rel', 'byp', 'dedup'):
                t = T1[(T1.region == rg) & (T1.list == ln) & (T1.rule == r)].set_index('sample').loc[[SNAME[s] for s in SAMPLES]]
                ax.errorbar(x0 + off[ln], t.frac, yerr=[t.frac - t.lo68, t.hi68 - t.frac], fmt='o', ms=7, color=COL[ln],
                            capsize=2, lw=1.5, label=LNAME[ln])
                for xi, (k, n) in enumerate(zip(t.found, t.N)):
                    ax.annotate(f'{k}/{n}', (x0[xi] + off[ln], 0.02 + 0.075 * ['rel', 'byp', 'dedup'].index(ln)), fontsize=7,
                                ha='center', color='#333333')
            ax.set_ylim(0, 1.05); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
            ax.set_title(f'{REGT[rg]} (truth eta)\n{RULES[r]}', fontsize=9)
            if c == 0:
                ax.set_ylabel('fraction of truth muons found (68% Clopper-Pearson)\ncounts, bottom to top: rel, byp, dedup')
        ax = axs[2, c]
        for ln in ('rel', 'byp', 'dedup'):
            t = C1[(C1.region == rg) & (C1.list == ln)].set_index('sample').loc[[SNAME[s] for s in SAMPLES]]
            for r, mk, fc in (('r1', 'o', None), ('r2', 's', 'none')):
                y = t[f'{r}_unm_per_ev']
                ax.errorbar(x0 + off[ln] + (0.05 if r == 'r2' else -0.05), y, yerr=[y - t[f'{r}_unm_lo68'], t[f'{r}_unm_hi68'] - y],
                            fmt=mk, ms=7, color=COL[ln], mfc=fc if fc else COL[ln], capsize=2, lw=1.5,
                            label=f'{ln}: {"filled circle R1" if r == "r1" else "open square R2"}' if c == 0 else None)
        ax.set_ylim(bottom=0); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
        ax.set_title(f'{REGT[rg]} (SA eta' + ('; also SA |eta| >= 2.4)' if rg == 'endcap' else ')') + '\nunmatched SA per event. Filled R1 no truth within dR 0.1, open R2 no true track inside', fontsize=8)
        if c == 0:
            ax.set_ylabel('unmatched SA per event\n(68% Garwood)')
            ax.legend(fontsize=7, ncol=1)
        ax = axs[3, c]
        for ln in ('rel', 'byp', 'dedup'):
            t = C1[(C1.region == rg) & (C1.list == ln)].set_index('sample').loc[[SNAME[s] for s in SAMPLES]]
            ax.errorbar(x0 + off[ln], t.trk_per_sa_mean, yerr=t.trk_per_sa_sem, fmt='o', ms=7, color=COL[ln], capsize=2, lw=1.5)
            for xi, n in enumerate(t.n_sa):
                ax.annotate(f'{n} SA', (x0[xi] + off[ln], 0.05 + 0.12 * ['rel', 'byp', 'dedup'].index(ln)), fontsize=7, ha='center', color='#333333')
        ax.set_ylim(bottom=0); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
        ax.set_title(f'{REGT[rg]} (SA eta)\ntracks (pT > 2) inside the windows per SA, all SA', fontsize=9)
        ax.set_xticks(x0); ax.set_xticklabels([f'{SNAME[s]}\n{nev[s]} ev' for s in SAMPLES], fontsize=8)
        if c == 0:
            ax.set_ylabel('mean tracks inside per SA (standard error)\nSA counts, bottom to top: rel, byp, dedup')
    axs[0, 0].legend(fontsize=8, loc='lower left', bbox_to_anchor=(0, 0.25))
    fig.suptitle('Item 1. Which L1 SA list: truth muons found (rows 1-2) and the cost (rows 3-4), surface MB1 bmtf, ME2 omtf and emtf.\n'
                 + FOOT, fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(os.path.join(od, 'item1_sa_list_choice.png'), dpi=110)
    plt.close(fig)

    # ---------------- item 2 ----------------
    rows, lost_rows = [], []
    for s in SAMPLES:
        for rg, _, _ in REG:
            sub = D[(D['sample'] == s) & (D.region == rg) & (D.surf == 'me2only')]
            A = sub[sub.list == 'byp'].set_index(['ievt', 'tp'])
            for bn in ('dedup', 'kmtfkeep'):
                B = sub[sub.list == bn].set_index(['ievt', 'tp']).loc[A.index]
                for r in ('r1', 'r2'):
                    dA = A[f'{r}_ntf'] >= 2; dB = B[f'{r}_ntf'] >= 2
                    fA = A[f'{r}_found'] == 1; fB = B[f'{r}_found'] == 1
                    rows.append(dict(sample=SNAME[s], region=rg, A='byp', B=bn, rule=r, N=len(A), dup_A=int(dA.sum()),
                                     dup_B=int(dB.sum()), dup_removed=int((dA & ~dB).sum()), dup_new=int((~dA & dB).sum()),
                                     found_A=int(fA.sum()), found_B=int(fB.sum()), lost=int((fA & ~fB).sum()),
                                     gained=int((~fA & fB).sum())))
                    for idx in A.index[(fA & ~fB) | (~fA & fB)]:
                        a, b = A.loc[idx], B.loc[idx]
                        lost_rows.append(dict(sample=SNAME[s], region=rg, B=bn, rule=r, change='lost' if a[f'{r}_found'] == 1 else 'gained',
                                              run=a.run, lumi=a.lumi, evt=a.evt, tp_pt=a.tp_pt, tp_eta=a.tp_eta, tp_phi=a.tp_phi,
                                              A_r1_tf=a.r1_tf, B_r1_tf=b.r1_tf, A_r1_sa_eta=a.r1_sa_eta, B_r1_sa_eta=b.r1_sa_eta,
                                              A_r2_fams=a.r2_fams, B_r2_fams=b.r2_fams))
    T2 = pd.DataFrame(rows)
    T2.to_csv(os.path.join(od, 'item2_dedup_paired.csv'), index=False)
    pd.DataFrame(lost_rows).to_csv(os.path.join(od, 'item2_lost_gained_muons.csv'), index=False, float_format='%.4f')
    P.to_csv(os.path.join(od, 'item2_emulation_pairs.csv'), index=False, float_format='%.4f')
    for bn, fname, ttl in (('dedup', 'item2_dedup_choice.png', 'bypass + dedup 0.001 rad (probe-v10), as run in the emulator'),
                           ('kmtfkeep', 'item2_dedup_emulation_keep_kmtf.png',
                            'OFFLINE EMULATION on the ntuple: dedup, but keep the KMTF SA of each removed pair and drop its OMTF partner (nearest OMTF in phi)')):
        fig, axs = plt.subplots(2, 3, figsize=(17, 9.5))
        w = 0.26
        for c, (rg, _, _) in enumerate(REG):
            for ir, r in enumerate(('r1', 'r2')):
                ax = axs[ir, c]
                t = T2[(T2.region == rg) & (T2.B == bn) & (T2.rule == r)].set_index('sample').loc[[SNAME[s] for s in SAMPLES]]
                for k, (col, lab, cc) in enumerate((('dup_removed', 'duplicates removed', '#257de0'),
                                                    ('lost', 'truth muons lost', '#ec4647'), ('gained', 'truth muons gained', '#008a17'))):
                    v = t[col].values
                    ax.bar(x0 + (k - 1) * w, v, width=w - 0.03, color=cc, label=lab)
                    for xi, vv in enumerate(v):
                        ax.annotate(str(int(vv)), (x0[xi] + (k - 1) * w, vv), ha='center', va='bottom', fontsize=8)
                ax.set_ylim(bottom=0, top=max(5, ax.get_ylim()[1] * 1.15)); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
                ax.set_title(f'{REGT[rg]} (truth eta)\n{RULES[r]}', fontsize=9)
                if c == 0:
                    ax.set_ylabel('truth muons (paired counts)')
                ax.set_xticks(x0); ax.set_xticklabels([f'{SNAME[s]}\nN {n}, dup in A {da}' for s, n, da in zip(SAMPLES, t.N, t.dup_A)], fontsize=7)
        axs[0, 0].legend(fontsize=8)
        fig.suptitle(f'Item 2. Duplicate removal, same truth muons. A = bypass l1sb (probe-v9), B = {ttl}.\n'
                     'Duplicate = truth muon with SA from two track finders (R1: SA within dR 0.1; R2: SA with the true track inside). '
                     'Lost = found by A, not by B. Gained = found by B, not by A.\n' + FOOT, fontsize=9)
        fig.tight_layout(rect=(0, 0, 1, 0.93))
        fig.savefig(os.path.join(od, fname), dpi=110)
        plt.close(fig)

    # ---------------- item 3 ----------------
    rows, rec_rows = [], []
    for s in SAMPLES:
        for rg, _, _ in REG:
            for ln in ('rel', 'byp', 'dedup'):
                sub = D[(D['sample'] == s) & (D.region == rg) & (D.list == ln)]
                A = sub[sub.surf == 'me2only'].set_index(['ievt', 'tp'])
                B = sub[sub.surf == 'fallback'].set_index(['ievt', 'tp']).loc[A.index]
                for r in ('r1', 'r2'):
                    fA = A[f'{r}_found'] == 1; fB = B[f'{r}_found'] == 1
                    om = A.r1_tf.isin([1, 2])
                    d = dict(sample=SNAME[s], region=rg, list=ln, rule=r, N=len(A), found_me2only=int(fA.sum()),
                             found_fallback=int(fB.sum()), gained=int((~fA & fB).sum()), lost=int((fA & ~fB).sum()))
                    if r == 'r1':
                        d['n_r1_sa_omtf'] = int(om.sum()); d['omtf_inside_me2only'] = int((fA & om).sum())
                        d['omtf_inside_fallback'] = int((fB & om).sum())
                    rows.append(d)
                    for idx in A.index[~fA & fB]:
                        a = A.loc[idx]
                        rec_rows.append(dict(sample=SNAME[s], region=rg, list=ln, rule=r, run=a.run, lumi=a.lumi, evt=a.evt,
                                             tp_pt=a.tp_pt, tp_eta=a.tp_eta, tp_phi=a.tp_phi, trk_pt=a.trk_pt,
                                             trk_has_me2=a.trk_has_me2, trk_has_mb1=a.trk_has_mb1, r1_tf=a.r1_tf, r1_sa_eta=a.r1_sa_eta))
    T3 = pd.DataFrame(rows)
    T3.to_csv(os.path.join(od, 'item3_omtf_fallback.csv'), index=False)
    R3 = pd.DataFrame(rec_rows)
    R3.to_csv(os.path.join(od, 'item3_recovered_muons.csv'), index=False, float_format='%.4f')
    rows = []
    for s in SAMPLES:
        for ln in ('rel', 'byp', 'dedup'):
            for sf in ('me2only', 'fallback'):
                m = S[(S['sample'] == s) & (S.list == ln) & (S.surf == sf) & (S.fam == 'omtf')]
                rows.append(dict(sample=SNAME[s], list=ln, surf=sf, events=nev[s], n_omtf_sa=len(m),
                                 trk_in_mean=m.ntrk_in.mean() if len(m) else np.nan, trk_in_total=int(m.ntrk_in.sum()),
                                 r1_unmatched=int((m.r1_matched == 0).sum()), r2_unmatched=int((m.r2_matched == 0).sum())))
    C3 = pd.DataFrame(rows)
    C3.to_csv(os.path.join(od, 'item3_omtf_cost.csv'), index=False, float_format='%.4f')
    fig, axs = plt.subplots(2, 3, figsize=(17, 9.5), sharex=True)
    for c, (rg, _, _) in enumerate(REG):
        for ir, r in enumerate(('r1', 'r2')):
            ax = axs[ir, c]
            for ln in ('rel', 'byp', 'dedup'):
                t = T3[(T3.region == rg) & (T3.list == ln) & (T3.rule == r)].set_index('sample').loc[[SNAME[s] for s in SAMPLES]]
                if r == 'r1':
                    kA, kB, n = t.omtf_inside_me2only.values, t.omtf_inside_fallback.values, t.n_r1_sa_omtf.values
                else:
                    kA, kB, n = t.found_me2only.values, t.found_fallback.values, t.N.values
                for kk, mk, fc, dx in ((kA, 'o', 'none', -0.04), (kB, 'o', COL[ln], 0.04)):
                    f = np.array([cp(k, nn)[0] for k, nn in zip(kk, n)]); lo = np.array([cp(k, nn)[1] for k, nn in zip(kk, n)])
                    hi = np.array([cp(k, nn)[2] for k, nn in zip(kk, n)])
                    ax.errorbar(x0 + off[ln] + dx, f, yerr=[f - lo, hi - f], fmt=mk, ms=7, color=COL[ln], mfc=fc, capsize=2, lw=1.2,
                                label=(f'{LNAME[ln]}, ' + ('open ME2 only' if fc == 'none' else 'filled ME2, MB1 fallback')) if (c == 0 and ir == 0) else None)
                for xi in range(len(SAMPLES)):
                    ax.annotate(f'{int(kA[xi])}>{int(kB[xi])}/{int(n[xi])}', (x0[xi] + off[ln], 0.03 + 0.075 * ['rel', 'byp', 'dedup'].index(ln)),
                                fontsize=6.5, ha='center', color='#333333')
            ax.set_ylim(0, 1.05); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
            ax.set_title(f'{REGT[rg]} (truth eta)\n' + ('R1, truth muons whose R1 SA is omtf: true track inside' if r == 'r1'
                                                         else RULES['r2']), fontsize=9)
            if c == 0:
                ax.set_ylabel('fraction (68% Clopper-Pearson)\nlabels: ME2 only > fallback / N')
            ax.set_xticks(x0); ax.set_xticklabels([SNAME[s] for s in SAMPLES], fontsize=8)
    axs[0, 0].legend(fontsize=7, loc='lower left', bbox_to_anchor=(0, 0.28))
    fig.suptitle('Item 3. OMTF SA window surface: ME2 only (open) against ME2 with MB1 when the track has no ME2 position (filled).\n' + FOOT, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(od, 'item3_omtf_fallback.png'), dpi=110)
    plt.close(fig)

    # ---------------- item 4a ----------------
    rows = []
    for u in ('u1', 'u2'):
        for ln in ('rel', 'byp', 'dedup'):
            for assoc, fcol, has in (('r1', 'r1_found', 'r1_tf'), ('phi-only', 'pa_found', 'pa_tf')):
                for s in SAMPLES + ['pooled']:
                    for rg, _, _ in REG:
                        m = D[(D.list == ln) & (D.surf == 'me2only') & (D.region == rg) & (D[has] >= 0)]
                        if s != 'pooled':
                            m = m[m['sample'] == s]
                        for used in (1, 0):
                            mm = m[m[f'used_{u}'] == used]
                            k, n = int(mm[fcol].sum()), len(mm)
                            f, lo, hi = cp(k, n)
                            rows.append(dict(used_set=u, list=ln, assoc=assoc, sample=SNAME.get(s, s), region=rg,
                                             used='used' if used else 'not used', inside=k, N=n, frac=f, lo68=lo, hi68=hi))
    T4 = pd.DataFrame(rows)
    T4.to_csv(os.path.join(od, 'item4a_heldout.csv'), index=False, float_format='%.4f')
    fig, axs = plt.subplots(2, 3, figsize=(17, 9.5), sharex=True)
    xs = SAMPLES + ['pooled']; xl = np.arange(len(xs))
    for c, (rg, _, _) in enumerate(REG):
        for ir, u in enumerate(('u1', 'u2')):
            ax = axs[ir, c]
            for used, fc, dx in ((1, '#257de0', -0.12), (0, '#f47230', 0.12)):
                t = T4[(T4.used_set == u) & (T4.list == 'rel') & (T4.assoc == 'r1') & (T4.region == rg) &
                       (T4.used == ('used' if used else 'not used'))].set_index('sample').loc[[SNAME.get(s, s) for s in xs]]
                ok = t.N.values > 0
                ax.errorbar(xl[ok] + dx, t.frac[ok], yerr=[(t.frac - t.lo68)[ok], (t.hi68 - t.frac)[ok]], fmt='o', ms=7, color=fc,
                            capsize=2, lw=1.5, label=('events used for the choice' if used else 'events not used') if c == 0 else None)
                for xi in range(len(xs)):
                    ax.annotate(f'{int(t.inside.iloc[xi])}/{int(t.N.iloc[xi])}' if t.N.iloc[xi] else 'none', (xl[xi] + dx, 0.03 + (0.06 if used else 0)),
                                fontsize=7, ha='center', color=fc)
            ax.set_ylim(0, 1.05); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
            uset = ('U1 = sa-match v2/v3 events (SingleMuPt10 f1 100 ev, TTbar 200 ev): dphi 0.08, deta 0.1' if u == 'u1'
                    else 'U2 = sa-match v4/v5 events (all files of 11:37 PT): barrel deta 0.5')
            ax.set_title(f'{REGT[rg]} (truth eta)\n{uset}', fontsize=8)
            if c == 0:
                ax.set_ylabel('true track inside the windows\nof the R1 SA (68% CP)')
            ax.set_xticks(xl); ax.set_xticklabels([SNAME.get(s, 'pooled\n(samples mixed)') for s in xs], fontsize=8)
    axs[0, 0].legend(fontsize=8, loc='lower left', bbox_to_anchor=(0, 0.2))
    fig.suptitle('Item 4a. Held-out test of the fixed windows, release list l1sa (probe-v9), truth muons with an R1 SA and a truth-matched track.\n' + FOOT, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(od, 'item4a_heldout.png'), dpi=110)
    plt.close(fig)

    # ---------------- item 4b ----------------
    rows = []
    for ln in ('rel', 'byp', 'dedup'):
        for assoc, tfc, dec, dpc in (('loose', 'la_tf', 'la_deta_trk', 'la_dphi_trk'), ('r1', 'r1_tf', 'r1_deta_trk', 'r1_dphi_trk'),
                                     ('phi-only', 'pa_tf', 'pa_deta_trk', 'pa_dphi_trk')):
            m = D[(D.list == ln) & (D.surf == 'me2only') & (D[tfc] >= 0)]
            fam = m[tfc].map({0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'})
            for fm in ('bmtf', 'omtf', 'emtf'):
                for par in (0, 1):
                    mm = m[(fam == fm) & (m.parity == par)]
                    for var, col, win in (('|dphi|', dpc, 0.08), ('|deta|', dec, 0.5 if fm == 'bmtf' else 0.1)):
                        x = np.abs(mm[col].dropna().values)
                        d = dict(list=ln, assoc=assoc, fam=fm, half='even' if par == 0 else 'odd', var=var, n=len(x), window=win)
                        for q in (0.95, 0.99):
                            v, lo, hi, n = qci(x, q)
                            d[f'q{int(q*100)}'] = v; d[f'q{int(q*100)}_lo68'] = lo; d[f'q{int(q*100)}_hi68'] = hi
                        k = int((x < win).sum()); f, lo, hi = cp(k, len(x))
                        d['inside'] = k; d['frac_inside'] = f; d['frac_lo68'] = lo; d['frac_hi68'] = hi
                        rows.append(d)
    T5 = pd.DataFrame(rows)
    T5.to_csv(os.path.join(od, 'item4b_parity_containment.csv'), index=False, float_format='%.4f')
    fig, axs = plt.subplots(2, 3, figsize=(17, 9.5))
    for c, fm in enumerate(('bmtf', 'omtf', 'emtf')):
        for ir, var in enumerate(('|dphi|', '|deta|')):
            ax = axs[ir, c]
            for il, ln in enumerate(('rel', 'byp', 'dedup')):
                for iq, q in enumerate((95, 99)):
                    for par, mfc, dx in (('even', COL[ln], -0.06), ('odd', 'none', 0.06)):
                        t = T5[(T5.list == ln) & (T5.assoc == 'loose') & (T5.fam == fm) & (T5['var'] == var) & (T5.half == par)].iloc[0]
                        xx = il * 2 + iq + dx
                        hi = t[f'q{q}_hi68'] if np.isfinite(t[f'q{q}_hi68']) else t[f'q{q}']
                        ax.errorbar([xx], [t[f'q{q}']], yerr=[[t[f'q{q}'] - t[f'q{q}_lo68']], [hi - t[f'q{q}']]], fmt='o', ms=7,
                                    color=COL[ln], mfc=mfc, capsize=2, lw=1.3,
                                    label=f'{ln}, {par} events' if (c == 0 and ir == 0 and iq == 0) else None)
                        if iq == 0 and par == 'even':
                            ax.annotate(f'n {t.n}', (il * 2 + 0.5, 0), xytext=(0, -26), textcoords='offset points', ha='center', fontsize=7,
                                        annotation_clip=False)
            win = 0.08 if var == '|dphi|' else (0.5 if fm == 'bmtf' else 0.1)
            ax.axhline(win, color='#666666', ls='--', lw=1); ax.annotate(f'window {win}', (5.4, win), fontsize=8, va='bottom', ha='right')
            ax.set_xticks([0, 1, 2, 3, 4, 5]); ax.set_xticklabels(['rel 95%', 'rel 99%', 'byp 95%', 'byp 99%', 'dedup 95%', 'dedup 99%'], fontsize=8)
            ax.set_ylim(bottom=0); ax.grid(axis='y', color='#e5e5e5'); ax.set_axisbelow(True)
            ax.set_title(f'{fm} SA, {var} (SA vs truth-matched track; surface MB1 bmtf, ME2 omtf, emtf)', fontsize=9)
            if c == 0:
                ax.set_ylabel(f'{var} containing 95% / 99%\n(68% order-statistic interval)')
    axs[0, 0].legend(fontsize=7)
    fig.suptitle('Item 4b. Window stability: events split by event-number parity (filled even, open odd), all five samples pooled.\n'
                 'SA by loose association (nearest in dR with |deta(SA, truth)| < 1.0 and |dphi(SA, truth at station)| < 0.3).\n' + FOOT, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(od, 'item4b_parity.png'), dpi=110)
    plt.close(fig)

    # ---------------- text tables ----------------
    pd.set_option('display.width', 250); pd.set_option('display.max_rows', 2000); pd.set_option('display.max_columns', 40)
    txt = ['\n'.join(log), '', '== item 1, found (me2only)',
           T1.pivot_table(index=['region', 'sample'], columns=['rule', 'list'], values='found', aggfunc='first').astype(int).astype(str)
           .add('/').add(T1.pivot_table(index=['region', 'sample'], columns=['rule', 'list'], values='N', aggfunc='first').astype(int).astype(str)).to_string(),
           '', '== item 1, cost (SA eta regions)', C1[['sample', 'region', 'list', 'events', 'n_sa', 'r1_unmatched', 'r1_unm_per_ev', 'r2_unmatched',
                                                      'r2_unm_per_ev', 'trk_per_sa_mean', 'trk_per_sa_sem']].to_string(index=False, float_format='%.3f'),
           '', '== item 2, paired (A = byp)', T2.to_string(index=False),
           '', '== item 2, emulation pairs: partner dphi quantiles 50/90/100%, n with >1 OMTF within 0.1, n without OMTF',
           P.groupby('sample').agg(n=('dphi', 'size'), med=('dphi', 'median'), q90=('dphi', lambda x: x.quantile(0.9)),
                                   mx=('dphi', 'max'), multi=('n_omtf_within_0p1', lambda x: int((x > 1).sum())),
                                   none=('omtf_idx', lambda x: int((x < 0).sum()))).to_string(),
           '', '== item 3, OMTF fallback', T3.to_string(index=False),
           '', '== item 3, OMTF SA cost', C3.to_string(index=False, float_format='%.3f'),
           '', '== item 3, recovered muons (found with fallback, not with ME2 only)', R3.to_string(index=False, float_format='%.3f'),
           '', '== item 4a (list rel; r1 and phi-only)', T4[(T4.list == 'rel')].to_string(index=False, float_format='%.3f'),
           '', '== item 4b (all lists, associations)', T5.to_string(index=False, float_format='%.4f')]
    open(os.path.join(od, 'tables.txt'), 'w').write('\n'.join(txt) + '\n')
    print('\n'.join(txt))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
