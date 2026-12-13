# gmt-dedup: in the release cleaner (bypass variant rel), does any KMTF muon lose a stub or get dropped?
# Compares per event the KMTF prompt muons before cleaning (rerun file) with the BMTF-type muons of sarel (after cleaning):
# (pt, eta, phi, number of stubs). usage: python3 kmtf_noop.py <sample>
import sys, pandas as pd
s = sys.argv[1]
K = pd.read_csv(f'tables/kmtf-{s}.csv'); B = pd.read_csv(f'tables/byp-{s}.csv')
k = K[K.coll == 'kmtf'].drop_duplicates(['run', 'lumi', 'evt', 'imu'])[['run', 'lumi', 'evt', 'pt', 'eta', 'phi', 'nstub']]
b = B[(B.coll == 'sarel') & (B.tf == 0)].drop_duplicates(['run', 'lumi', 'evt', 'imu'])[['run', 'lumi', 'evt', 'pt', 'eta', 'phi', 'nstub']]
m = k.merge(b, on=['run', 'lumi', 'evt', 'pt', 'eta', 'phi'], how='left', suffixes=('_pre', '_rel'))
print(f'{s}: KMTF prompt muons before cleaning {len(k)}, with >1 stub {int((k.nstub > 1).sum())}; found after release cleaning {int(m.nstub_rel.notna().sum())}, '
      f'of which with fewer stubs {int((m.nstub_rel < m.nstub_pre).sum())}; BMTF-type muons after cleaning {len(b)}')
