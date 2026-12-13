# barrel-loss-v2: how many of the lost muons (dR < 0.1 truth rule at MB2/MB1) would pass the decided path-B matching window
# (barrel |deta| < 0.5 and |dphi| < 0.08 at the SA station, A. Yagil 13 Dec 11:37 and 09:58 PT), using the nearest released SA
# of the first-look table (near_deta, near_dphi at the found station, from studies/sa-loss/2026-12-13-barrel-loss/barrel_loss.py).
# Note: the nearest SA there is chosen by dR; a muon with several SA could have another SA inside the window (not checked here).
import sys, pandas as pd
for f in sys.argv[1:]:
    T = pd.read_csv(f); L = T[~T.found]
    w = (L.near_deta.abs() < 0.5) & (L.near_dphi.abs() < 0.08)
    print(f.split('/')[-1], 'lost', len(L), ' nearest SA inside |deta|<0.5 & |dphi|<0.08:', int(w.sum()),
          ' |deta|<0.2:', int(((L.near_deta.abs() < 0.2) & (L.near_dphi.abs() < 0.08)).sum()))
