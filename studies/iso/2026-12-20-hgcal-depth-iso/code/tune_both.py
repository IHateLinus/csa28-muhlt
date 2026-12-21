"""Track isolation and HGCAL depth isolation tuned together (21 Dec 2026, A. Yagil "yes, tune both cuts together"). NOT CHECKED.
Signal: prompt endcap muons of the rho-on RelVal rerun (ZMM, W; out/sig_rho_muons.csv). Background: QCD MuEnrichedPt5 hadron-decay
muons (out/qcd_muons.csv). Both: pT > 24 GeV, 1.5 < abs(eta) < 2.4, same build (menu-v1-v3rho, rho on).
Target: the prompt efficiency of the separate cuts (track < 0.25 and raw HGCAL < 1.26), 98.8% (out/both_iso.txt).
Tuning on even events of signal and background: for each track cut t on a grid (0.100 to 0.300 in steps of 0.025), the HGCAL cut h is the loosest that gives the target
even-event prompt efficiency with t; the pair with the fewest even background muons kept wins. Result on odd events of both.
Done for the raw HGCAL sum and for the menu's rho-subtracted sum. The separate cuts are shown on the same odd muons for comparison.
usage: tune_both.py > ../out/tune_both.txt"""
import numpy as np, pandas as pd
from scipy.stats import beta

OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
TARGET = 0.988


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k} of {n}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


s = pd.read_csv(f'{OUT}/sig_rho_muons.csv'); b = pd.read_csv(f'{OUT}/qcd_muons.csv'); b['odd'] = b.event % 2
se, so, be, bo = s[s.odd == 0], s[s.odd == 1], b[b.odd == 0], b[b.odd == 1]
print(__doc__.split('usage')[0])
print(f'prompt muons: even {len(se)}, odd {len(so)} ({dict(s["sample"].value_counts())}); QCD muons: even {len(be)}, odd {len(bo)}\n')


def kept(df, t, var, h):
    return int(((df.trkiso < t) & (df[var] < h)).sum())


def tune(var):
    best = None
    for t in np.arange(0.100, 0.3001, 0.025):   # coarse grid: a fine one fits fluctuations of ~325 even prompt muons
        ok = se[se.trkiso < t]
        need = int(np.ceil(TARGET * len(se)))
        if len(ok) < need:
            continue
        h = np.sort(ok[var].values)[need - 1] + 1e-9   # loosest h that keeps 'need' even prompt muons with t
        nb = kept(be, t, var, h)
        if best is None or nb < best[2]:
            best = (t, h, nb)
    return best


print('| cuts | how set | prompt kept, odd | QCD kept, odd | QCD kept, all |\n|---|---|---|---|---|')
print(f'| track < 0.250, raw HGCAL < 1.260 | separate (as decided, 99% raw) | {cp(kept(so, 0.25, "iso_raw", 1.26), len(so))} | {cp(kept(bo, 0.25, "iso_raw", 1.26), len(bo))} | {cp(kept(b, 0.25, "iso_raw", 1.26), len(b))} |')
for var, name in (('iso_raw', 'raw HGCAL'), ('iso_sub_menu', 'rho-subtracted HGCAL')):
    t, h, nb = tune(var)
    print(f'| track < {t:.3f}, {name} < {h:.3f} | together, even events | {cp(kept(so, t, var, h), len(so))} | {cp(kept(bo, t, var, h), len(bo))} | {cp(kept(b, t, var, h), len(b))} |')

# Equal-efficiency comparison (added 21 Dec 12:5x PT): the tuned rows above end at different odd prompt efficiencies, so scan the target.
# For each target efficiency: tune on even events as above (separate: track cut fixed at 0.250, only the HGCAL cut moves), then the odd
# prompt efficiency and odd QCD fraction. Compare methods where their odd prompt efficiencies agree.
print('\nScan of the target efficiency. Each cell: odd prompt kept % / odd QCD kept % (cuts tuned on even events).')
print('| target | track 0.250 fixed, raw HGCAL | together, raw HGCAL | together, rho-subtracted HGCAL |\n|---|---|---|---|')


def tune_fixed(var, t):
    need = int(np.ceil(TARGET * len(se))); ok = se[se.trkiso < t]
    return (t, np.sort(ok[var].values)[need - 1] + 1e-9, 0) if len(ok) >= need else None


rows = []
for TARGET in (0.95, 0.96, 0.97, 0.975, 0.98, 0.985, 0.99):
    cells = []
    for f, var in ((lambda v: tune_fixed(v, 0.25), 'iso_raw'), (tune, 'iso_raw'), (tune, 'iso_sub_menu')):
        r = f(var)
        if r is None:
            cells.append('-'); continue
        t, h, _ = r
        cells.append(f'{100 * kept(so, t, var, h) / len(so):.1f} / {100 * kept(bo, t, var, h) / len(bo):.1f} (t {t:.3f}, h {h:.3f})')
    print(f'| {100 * TARGET:.1f}% | ' + ' | '.join(cells) + ' |')
