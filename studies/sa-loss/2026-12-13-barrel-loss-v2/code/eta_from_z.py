# barrel-loss-v2: for the wrong-eta lost muons (out/<sample>_wrong_eta.csv), would the theta stubs' position z give the right eta?
# eta_z(stub) = asinh(z/R) (see wrong_eta.py). Uses the innermost stub WITH a theta digi (eq3), the first-look truth eta at the vertex.
import sys, re, numpy as np, pandas as pd
for p in sys.argv[1:]:
    T = pd.read_csv(p + '_wrong_eta.csv'); res = []
    for _, r in T.iterrows():
        th = [float(m.group(1)) for m in re.finditer(r'eq3 eta_z=([+-][0-9.]+)', r.stubs)]
        res.append(th[-1] - r.truth_eta if th else np.nan)
    T['deta_z_inner_theta'] = res
    d = T.deta_z_inner_theta.dropna().abs()
    print(p, 'wrong-eta lost', len(T), ' with a theta stub', len(d), ' |eta_z - truth| < 0.05:', int((d < 0.05).sum()), ' < 0.1:', int((d < 0.1).sum()), ' max %.3f' % d.max(),
          ' | SA |deta| < 0.1:', int((T.deta.abs() < 0.1).sum()))
