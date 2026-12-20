"""Summary of zpv.py (20 Dec 2026). For each sample and z estimate: events, the half width of the 16-84% interval of z - zgen, and the
share of events with |z - zgen| below 0.1, 0.5 and 1 mm and above 5 mm (another collision), with 68% Clopper-Pearson intervals.
usage: ana_zpv.py > ../out/zpv_summary.txt. NOT CHECKED."""
import numpy as np, pandas as pd
from scipy.stats import beta
OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/vertex/2026-12-20-seeded-pv/out'


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


E = [('l1mu', 'L1 tracker muon z0'), ('hltmu', 'HLT muon track z'), ('refined', 'muon plus tracks within 1 mm, weighted mean'),
     ('menuPV', 'menu vertex with largest sum pT2'), ('l1PV', 'L1 vertex')]
for tag, name in (('zmm', 'ZMM'), ('wmunu', 'WToMuNu'), ('ttbar', 'TTbar')):
    try:
        d = pd.read_csv(f'{OUT}/zpv_{tag}.csv')
    except FileNotFoundError:
        continue
    print(f'== {name}: {len(d)} events with an HLT muon pT > 20 GeV, |eta| < 2.4, matched to a generated muon. z - zgen of the signal collision.')
    print('| z estimate | N | half width 16-84% (um) | within 0.1 mm | within 0.5 mm | within 1 mm | off by more than 5 mm |')
    print('|---|---|---|---|---|---|---|')
    for k, lab in E:
        x = pd.to_numeric(d[k], errors='coerce'); ok = x.notna(); r = (x[ok] - d.zgen[ok]).abs().to_numpy() * 1e4  # cm -> um
        dd = (x[ok] - d.zgen[ok]).to_numpy() * 1e4; n = len(r)
        if n == 0:
            continue
        hw = (np.percentile(dd, 84) - np.percentile(dd, 16)) / 2
        print(f'| {lab} | {n} | {hw:.0f} | {cp((r < 100).sum(), n)} | {cp((r < 500).sum(), n)} | {cp((r < 1000).sum(), n)} | {cp((r > 5000).sum(), n)} |')
    print(f'median number of tracks in the 1 mm window: {d.ntrk_win.median():.0f}, median number of menu vertices: {d.npv.median():.0f}')
    print()
