# gmt-dedup plot 3: tolerance scan. Top: SA output of the emulated cleaner (code/emulate_clean.py, validated against the
# cmsRun outputs at off, 0.001, 0.03, 0.03+eta/z) versus interStubDPhiMax from 0 to pi. Bottom: fraction of same-chamber stub
# pairs with |dphi| <= tolerance, for the populations of plot 1 (tables/sp-<s>_pairs.csv, tables/collpairs-<s>.csv).
# Output: plots/tolerance_scan.png/.pdf, plots/csv/tolerance_scan.csv (top), plots/csv/tolerance_pairs_cumulative.csv (bottom).
# usage: python3 plot_scan.py
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from common import SD, SAMPLES, COND, C1, C2, C3, GREY, TOLS, save
X0 = 1e-7  # x position where tolerance 0 is drawn (log axis)
fig, ax = plt.subplots(2, 3, figsize=(13, 8.5), sharex=True)
cum, top = [], []
for j, (s, sname, nev, tag) in enumerate(SAMPLES):
    S = pd.read_csv(f'{SD}/plots/csv/emul-{s}_scan.csv')
    off = S[S.tol < 0].iloc[0]; on = S[S.tol >= 0].copy()
    on['bmtf_removed'] = off.bmtf - on.bmtf; on['omtf_removed'] = off.omtf - on.omtf; on['emtf_removed'] = off.emtf - on.emtf
    on['bmtf_change'] = on.bmtf - off.bmtf
    on['dups'] = on.barrel_dup + on.overlap_dup + on.endcap_dup; on['found'] = on.barrel_found + on.overlap_found + on.endcap_found
    on['found_change'] = on.found - (off.barrel_found + off.overlap_found + off.endcap_found)
    on['unm_change'] = on.unmatched - off.unmatched
    x = np.where(on.tol == 0, X0, on.tol)
    a = ax[0, j]
    offd = int(off.barrel_dup + off.overlap_dup + off.endcap_dup)
    on['dup_change'] = on.dups - offd
    for col, lab, ls, mk in [('bmtf_change', 'BMTF SA muons (off: %d)' % off.bmtf, '-', 'o'),
                             ('dup_change', f'found muons with >= 2 SA (off: {offd})', '-', 's'),
                             ('unm_change', f'unmatched SA muons (off: {int(off.unmatched)})', '--', '^'),
                             ('found_change', 'found prompt truth muons (off: %d)' % (off.barrel_found + off.overlap_found + off.endcap_found), ':', 'D')]:
        c = {'bmtf_change': C1, 'dup_change': C2, 'unm_change': C3, 'found_change': '#191919'}[col]
        a.plot(x, on[col], color=c, ls=ls, lw=1.5, marker=mk, ms=3.5, markevery=[0, len(x) - 1], label=lab)
    a.axhline(0, color='#bbbbbb', lw=0.8)
    v = on.iloc[0]
    nd = on[['sa', 'bmtf', 'omtf', 'emtf', 'unmatched', 'dups', 'found']].drop_duplicates().shape[0]
    a.text(0.02, 0.03, f"{len(on)} tolerances from 0 to pi give {nd} distinct output(s):\n"
           f"BMTF SA {int(off.bmtf)} -> {int(v.bmtf)}, OMTF removed {int(v.omtf_removed)}, EMTF removed {int(v.emtf_removed)}\n"
           f"duplicates {offd} -> {int(v.dups)}, unmatched SA {int(off.unmatched)} -> {int(v.unmatched)}\n"
           f"found prompt muons {int(v.found - v.found_change)} -> {int(v.found)}",
           transform=a.transAxes, fontsize=6.8, va='bottom', bbox=dict(fc='white', ec='#cccccc', alpha=0.9))
    a.set_title(f'{sname}, {nev} events', fontsize=9, loc='left')
    if j == 0: a.set_ylabel('change, option on minus off (count)')
    a.set_ylim(-95, 10)
    for _, r in on.iterrows(): top.append(dict(sample=sname, events=nev, tol=r.tol, dup_change=r.dup_change, bmtf_change=r.bmtf_change, sa=r.sa, bmtf=r.bmtf, omtf=r.omtf, emtf=r.emtf,
                                               bmtf_removed=r.bmtf_removed, dups=r.dups, found=r.found, found_change=r.found_change,
                                               unmatched=r.unmatched, unm_change=r.unm_change))
    top.append(dict(sample=sname, events=nev, tol=-1, sa=off.sa, bmtf=off.bmtf, omtf=off.omtf, emtf=off.emtf, bmtf_removed=0, dups=offd,
                    found=off.barrel_found + off.overlap_found + off.endcap_found, found_change=0, unmatched=off.unmatched, unm_change=0))
    # bottom: cumulative pair fractions
    P = pd.read_csv(f'{SD}/tables/sp-{s}_pairs.csv'); R = pd.read_csv(f'{SD}/tables/collpairs-{s}.csv')
    pops = [('same truth muon, cross-TF candidates', P[P.truth == 'same'].dphi.abs().values, C1, '-'),
            ('one candidate unmatched, cross-TF', P[P.truth == 'other'].dphi.abs().values, C2, '--'),
            ('distinct stubs, one chamber, barrel (tps)', R[R.type == 1].dphi.abs().values, C3, '-'),
            ('distinct stubs, one chamber, endcap (tps)', R[R.type == 0].dphi.abs().values, C3, ':')]
    b = ax[1, j]
    for lab, d, c, ls in pops:
        frac = [(d <= t).mean() if len(d) else np.nan for t in on.tol]
        b.plot(x, frac, color=c, ls=ls, lw=1.6)
        b.text(0.03, {C1: 0.80, C2: 0.74, C3: 0.68 if ls == '-' else 0.62}[c], {C1: 'same muon', C2: 'one unmatched', C3: 'tps barrel' if ls == '-' else 'tps endcap'}[c] + f': n={len(d)}', transform=b.transAxes, ha='left', fontsize=6.5, color='#191919')
        for t, f in zip(on.tol, frac): cum.append(dict(sample=sname, population=lab, n=len(d), tol=t, n_within=int((d <= t).sum()), frac_within=f))
    b.set_ylim(-0.02, 1.05); b.set_xscale('log')
    if j == 0: b.set_ylabel('fraction of stub pairs with |dphi| <= tolerance')
    b.set_xlabel('interStubDPhiMax [rad] (leftmost point: 0)')
    for t, lab in TOLS:
        for aa in (a, b): aa.axvline(t, color=GREY, ls='--' if t == 0.001 else ':', lw=1.1)
    for aa in (a, b): aa.axvline(X0, color='#dddddd', lw=0.6)
    b.set_xlim(5e-8, 4)
    b.set_xticks([X0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1]); b.set_xticklabels(['0', '1e-6', '1e-5', '1e-4', '1e-3', '1e-2', '0.1', '1'])
    b.text(0.001, 1.06, '0.001', fontsize=6.5, color=GREY, ha='center', transform=b.get_xaxis_transform()); b.text(0.03, 1.06, '0.03', fontsize=6.5, color=GREY, ha='center', transform=b.get_xaxis_transform())
from matplotlib.lines import Line2D
fig.legend([Line2D([], [], color=c, ls=ls, lw=1.6, marker=m, ms=4) for c, ls, m in [(C1, '-', 'o'), (C2, '-', 's'), (C3, '--', '^'), ('#191919', ':', 'D')]] +
           [Line2D([], [], color=c, ls=ls, lw=1.6) for c, ls in [(C1, '-'), (C2, '--'), (C3, '-'), (C3, ':')]] +
           [Line2D([], [], color=GREY, ls='--'), Line2D([], [], color=GREY, ls=':')],
           ['top: BMTF SA muons', 'top: found prompt muons with >= 2 SA muons (duplicates)', 'top: unmatched SA muons', 'top: found prompt truth muons',
            'bottom: same truth muon, cross-TF candidate pairs', 'bottom: one candidate not matched to a prompt truth muon, cross-TF',
            'bottom: distinct stubs in one chamber, barrel (l1tStubsGmt:tps)', 'bottom: distinct stubs in one chamber, endcap (l1tStubsGmt:tps)',
            'tolerance 0.001 rad (recommended)', 'tolerance 0.03 rad'], loc='lower center', ncol=3, fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, -0.1))
fig.suptitle('Does the result depend on the tolerance? Emulated cleaner output (top) and stub-pair populations (bottom) versus interStubDPhiMax\n' + COND +
             '.\nTop: python emulation of BypassSAMuonCleaner, equal to the cmsRun outputs candidate by candidate at off, 0.001, 0.03 and 0.03+eta/z. '
             'Same chamber required at every tolerance.\nOff = release stub comparison (operator== only). |dphi| from the CSV dump, precision 1e-6 rad, so points below 1e-6 are not resolved.',
             fontsize=8.5, y=1.03)
fig.tight_layout()
save(fig, 'tolerance_scan')
pd.DataFrame(top).to_csv(f'{SD}/plots/csv/tolerance_scan.csv', index=False)
pd.DataFrame(cum).to_csv(f'{SD}/plots/csv/tolerance_pairs_cumulative.csv', index=False)
T = pd.DataFrame(top); print(T.drop(columns=['tol']).drop_duplicates().to_string(index=False))
