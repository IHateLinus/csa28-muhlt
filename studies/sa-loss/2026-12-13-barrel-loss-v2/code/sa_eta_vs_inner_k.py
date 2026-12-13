# barrel-loss-v2: does the KMTF SA eta follow the k (theta slope, stub eta2) of the innermost stub?
# KMTF eta = round(0.03602*kSlope + 0.6684) * pi/2^12 (KMTFCore.cc:1250-1258). Prediction from the innermost stub's k alone:
# eta_k = round(0.03602*k_inner + 0.6684)*pi/4096. Input: out/<sample>_sa.csv (dump_chain.py), KMTF prompt SA rerun (KTHETA).
import sys, numpy as np, pandas as pd
for p in sys.argv[1:]:
    s = pd.read_csv(p + '_sa.csv'); s = s[s.coll == 'kmtf_prompt_KTHETA'].copy()
    s['inner'] = s.stubs.str.split(';').str[-1]
    s['k_in'] = s.inner.str.split('/').str[5].str[1:].astype(int)
    s['eq_in'] = s.inner.str.split('/').str[4]
    s['eta_k'] = np.round(0.03602 * s.k_in + 0.6684) * np.pi / 4096
    s['d'] = (s.eta - s.eta_k).abs()
    print(p, 'KMTF prompt SA', len(s), ' |eta - eta(inner k)| < 0.01:', int((s.d < 0.01).sum()), ' < 0.05:', int((s.d < 0.05).sum()))
    print(s.groupby('eq_in').agg(n=('d', 'size'), within_0p01=('d', lambda x: int((x < 0.01).sum())), within_0p05=('d', lambda x: int((x < 0.05).sum()))).to_string())
