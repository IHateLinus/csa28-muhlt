"""Track isolation and HGCAL depth isolation together (21 Dec 2026, A. Yagil "1 is the key and we should definitely use both sensibly").
NOT CHECKED. Cuts as decided or derived before, no new tuning: our track isolation < 0.25 (his decision of 19 Dec) and the raw four-depth
HGCAL isolation < 1.260 (99% of even-event prompt muons, plots_live.py). Muons pT > 24 GeV, 1.5 < abs(eta) < 2.4.
Prompt muons: RelVal ZMM, W, ttbar PU200, odd events (out/l8_muons.csv, out/depthiso_sig_bkg.csv). Background: QCD MuEnrichedPt5 PU200
hadron-decay muons (out/qcd_muons.csv), and ttbar hadron-decay muons (30). Fractions with 68% Clopper-Pearson intervals.
usage: both_iso.py > ../out/both_iso.txt"""
import numpy as np, pandas as pd
from scipy.stats import beta

OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
TRK, HG = 0.25, 1.260


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


m = pd.read_csv(f'{OUT}/l8_muons.csv').set_index('mu')
h = pd.read_csv(f'{OUT}/depthiso_sig_bkg.csv').set_index('mu')
m = m.loc[h.index]; m['hg'] = h.iso
sig = m[(m.gen == 1) & (m.odd == 1)]; tt = m[(m['sample'] == 'TTbar') & (m.gen == 0)]
q = pd.read_csv(f'{OUT}/qcd_muons.csv')
sets = [('prompt muons, odd events (ZMM, W, ttbar)', sig.trkiso, sig.hg)]
for b in ('Pt-50to80', 'Pt-80to120', 'Pt-120to170'):
    x = q[q.bin == b]; sets.append((f'QCD MuEnriched {b[3:]} GeV, hadron decays', x.trkiso, x.iso_raw))
sets.append(('QCD MuEnriched all three bins, hadron decays', q.trkiso, q.iso_raw))
sets.append(('ttbar hadron decays', tt.trkiso, tt.hg))
print(__doc__.split('usage')[0])
print(f'| muons | N | track iso < {TRK} | HGCAL iso < {HG} | both |\n|---|---|---|---|---|')
for name, t, g in sets:
    n = len(t)
    print(f'| {name} | {n} | {cp(int((t < TRK).sum()), n)} | {cp(int((g < HG).sum()), n)} | {cp(int(((t < TRK) & (g < HG)).sum()), n)} |')
x = q[q.trkiso < TRK]
print(f'\nQCD muons that pass the track isolation: {len(x)}. The HGCAL cut keeps {cp(int((x.iso_raw < HG).sum()), len(x))} of them.')
s = sig[sig.trkiso < TRK]
print(f'Prompt muons that pass the track isolation: {len(s)}. The HGCAL cut keeps {cp(int((s.hg < HG).sum()), len(s))} of them.')
