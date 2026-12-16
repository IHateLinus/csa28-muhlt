"""Stage 2: seeded counts with THEIR cut table chosen for tagged tracks (cuts_T_f0.99_tagged.csv), my extraction, v13, odd events."""
import pandas as pd, numpy as np
I = '/ceph/users/yagil/muhlt/audit-2026-12-15/numbers/tagged/v13'
M = pd.read_csv(I + '/muons.csv.gz'); M = M[(M['sample'] == 'BsToMuMu') & (M.evt % 2 == 1)]
f = (M.trk >= 0) & (M.trk_pt > 3) & (M.nst >= 2) & (M.drl1 < 0.025)
M = M.assign(seeded=f, b=np.digitize(M.tp_pt, [4, 5, 10, 200]), r=np.digitize(M.tp_eta.abs(), [0.83, 1.24]))
print('BsToMuMu odd: seeded found', int(f.sum()), 'of', len(M)); print(M.groupby(['b', 'r']).seeded.agg(['sum', 'size']).T.to_string())
E = pd.read_csv(I + '/events.csv.gz'); E = E[(E['sample'] == 'MinBias') & (E.evt % 2 == 1)]; x = E.n_seeded.values
print('MinBias odd events', len(x), 'seeded objects', int(x.sum()), 'per event %.4f +- %.4f' % (x.mean(), x.std(ddof=1) / np.sqrt(len(x))))
