#!/usr/bin/env python3
"""Order-independent a vs b row comparison, constant columns, and dR margin of matches."""
import numpy as np, pandas as pd
BASE = "/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test/out"
KEY = ["run", "lumi", "evt"]
for s in ["SingleMuPt100", "SingleMuPt10"]:
    tk = pd.read_csv(f"{BASE}/{s}/{s}_tkmu.csv", dtype={"stub_layers": str, "stub_types": str}, keep_default_na=False)
    gen = pd.read_csv(f"{BASE}/{s}/{s}_gen.csv"); mu = gen[gen.pdgId.abs() == 13]
    print(f"== {s}")
    for c in tk.columns:
        if c not in ("coll",):
            for coll in ["stored", "b"]:
                u = tk[tk.coll == coll][c].nunique()
                if u == 1: print(f"   column {c} constant in {coll}: {tk[tk.coll==coll][c].iloc[0]}")
    cols = [c for c in tk.columns if c not in ("coll", "idx")]
    A = tk[tk.coll == "a"][cols].astype(str); B = tk[tk.coll == "b"][cols].astype(str)
    ta = A.apply(tuple, axis=1).value_counts(); tb = B.apply(tuple, axis=1).value_counts()
    common = sum(min(ta[k], tb.get(k, 0)) for k in ta.index)
    print(f"   order-independent: a rows {len(A)}, b rows {len(B)}, identical (all cols except idx) rows in both {common}")
    # same for kinematics only
    kc = KEY + ["hwPt", "hwEta", "hwPhi"]
    ka = A[kc].apply(tuple, axis=1).value_counts(); kb = B[kc].apply(tuple, axis=1).value_counts()
    print(f"   rows with same (event,hwPt,hwEta,hwPhi) in a and b: {sum(min(ka[k], kb.get(k,0)) for k in ka.index)}")
    # dR of closest tkmu per truth muon, per coll
    for coll in ["a", "b"]:
        T = tk[tk.coll == coll]; g = dict(tuple(T.groupby(KEY))); d = []
        for _, m in mu.iterrows():
            t = g.get((m.run, m.lumi, m.evt))
            if t is None: d.append(np.inf); continue
            dp = (t.phi.values - m.phi + np.pi) % (2*np.pi) - np.pi
            d.append(np.hypot(t.eta.values - m.eta, dp).min())
        d = np.array(d)
        print(f"   {coll}: closest-dR counts <0.005 {(d<0.005).sum()}, 0.005-0.01 {((d>=0.005)&(d<0.01)).sum()}, 0.01-0.02 {((d>=0.01)&(d<0.02)).sum()}, 0.02-0.05 {((d>=0.02)&(d<0.05)).sum()}, 0.05-0.2 {((d>=0.05)&(d<0.2)).sum()}, >=0.2 {(d>=0.2).sum()}")
