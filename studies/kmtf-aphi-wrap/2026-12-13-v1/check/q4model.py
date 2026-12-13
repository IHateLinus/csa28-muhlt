# Q4 follow-up: test which overflow model of phi11 = ap_fixed<16,16>(c*K) reproduces fix-rel phiAtVertex
import numpy as np, pandas as pd
D = "/home/users/yagil/csa28/exchange/muhlt/studies/kmtf-aphi-wrap/2026-12-13-v1/"
def wrap(x, half): return ((x + half) % (2 * half)) - half
crel = 1.6533203125           # ap_fixed<15,2>(5.65333...) from conv.cc
cfix = 5.6533203125           # same 13 fractional bits, more integer bits (assumed; fix type not visible to me)
for s in ["singlemu10", "zmm"]:
    t = pd.read_csv(D + f"{s}_tracks.csv")
    K = t.rel_curvatureAtMuon.values.astype(np.int64)
    d = (t.fix_phiAtVertex - t.rel_phiAtVertex).values.astype(np.int64)
    p_rel = np.floor(crel * K).astype(np.int64)
    p_fix = np.floor(cfix * K).astype(np.int64)
    mA = wrap(wrap(p_fix, 2**15) - wrap(p_rel, 2**15), 2**17)   # both phi11 wrap at 16 bits
    mB = wrap(p_fix - wrap(p_rel, 2**15), 2**17)                 # only released phi11 wraps
    mC = wrap(p_fix - p_rel, 2**17)                              # no wrap of phi11 (=4K mod 2^18)
    dd = wrap(d, 2**17)
    relwrap = np.abs(crel * K) >= 2**15; fixwrap = np.abs(cfix * K) >= 2**15
    print(f"{s}: n={len(t)}  |K_muon| max={np.abs(K).max()}  n(|1.653K|>=2^15)={relwrap.sum()}  n(|5.653K|>=2^15)={fixwrap.sum()}")
    print(f"   model A both wrap 16b: agree {int((mA==dd).sum())}; model B rel wraps only: agree {int((mB==dd).sum())}; model C no phi11 wrap: agree {int((mC==dd).sum())}")
    sel = relwrap | fixwrap
    print(t.loc[sel, ["event","itrk","coll","rel_curvatureAtMuon"]].assign(d=dd[sel], A=mA[sel], B=mB[sel], C=mC[sel]).to_string())
