# Independent recomputation from the four CSV tables only.
import sys, numpy as np, pandas as pd
D = "/home/users/yagil/csa28/exchange/muhlt/studies/kmtf-aphi-wrap/2026-12-13-v1/"
LSB = np.pi / 2**17   # KMTFCore.cc:1278 phi = (phiAtMuon/32)*M_PI/2^12  ->  pi/2^17 per unit of the 18-bit phi
rng = np.random.default_rng(12345)
NB = 2000
def wrap(x, half):  # wrap integer into [-half, half)
    return ((x + half) % (2 * half)) - half
def wrapphi(x):
    return (x + np.pi) % (2 * np.pi) - np.pi

for s in ["singlemu10", "zmm"]:
    for kind in ["tracks", "samuons"]:
        t = pd.read_csv(D + f"{s}_{kind}.csv")
        print(f"\n===== {s} {kind}: rows={len(t)}  by coll: {t.coll.value_counts().to_dict()}  events={t[['run','lumi','event']].drop_duplicates().shape[0]}")
        flds = [c[4:] for c in t.columns if c.startswith("rel_")]
        for coll in ["prompt", "displaced", "ALL"]:
            u = t if coll == "ALL" else t[t.coll == coll]
            out = []
            for f in flds:
                n = int((u["rel_" + f] != u["fix_" + f]).sum())
                out.append(f"{f}={n}")
            print(f"  Q2 differ [{coll} n={len(u)}]: " + " ".join(out))
    t = pd.read_csv(D + f"{s}_tracks.csv")
    print(f"\n  gen columns NaN counts: {t[['gen_pt','gen_eta','gen_phi','gen_q']].isna().sum().to_dict()}")
    print(f"  gen_q values: {t.gen_q.value_counts().to_dict()}")
    # muon-station phi vs gen, for orientation of the matching
    for coll in ["prompt", "displaced", "ALL"]:
        u = t if coll == "ALL" else t[t.coll == coll]
        u = u[u.gen_pt.notna()]
        q = u.gen_q.values
        g = u.gen_phi.values
        qtrk = np.where(u.rel_curvatureAtVertex.values < 0, -1, 1)
        print(f"\n  --- Q3 {s} {coll}: matched tracks n={len(u)}; gen_q vs sign(rel K_vtx) disagree: {int((q != qtrk).sum())};"
              f" deta(trk_eta-gen_eta) |.|>0.3: {int((abs(u.trk_eta-u.gen_eta)>0.3).sum())}")
        res = {}
        for v in ["rel", "fix"]:
            p = u[f"{v}_phiAtVertex"].values * LSB
            d = wrapphi(p - g)
            res[v] = d
            for name, x in [("q*dphi", q * d), ("|dphi|", np.abs(d))]:
                med = np.median(x)
                qs = np.quantile(x, [0.16, 0.84, 0.025, 0.975, 0.68, 0.95])
                bs = np.array([np.median(x[rng.integers(0, len(x), len(x))]) for _ in range(NB)])
                lo, hi = np.quantile(bs, [0.16, 0.84])
                if name == "q*dphi":
                    print(f"    {v} {name}: median={med:+.5f} rad [boot68 {lo:+.5f},{hi:+.5f}]  68% central [{qs[0]:+.5f},{qs[1]:+.5f}]  95% central [{qs[2]:+.5f},{qs[3]:+.5f}]")
                else:
                    print(f"    {v} {name}: median={med:.5f} rad [boot68 {lo:.5f},{hi:.5f}]  q68={qs[4]:.5f}  q95={qs[5]:.5f}")
        closer = int((np.abs(res["fix"]) < np.abs(res["rel"])).sum())
        farther = int((np.abs(res["fix"]) > np.abs(res["rel"])).sum())
        print(f"    fix closer to gen phi: {closer}/{len(u)}; rel closer: {farther}; equal: {len(u)-closer-farther}")
    # Q4
    print(f"\n  --- Q4 {s}")
    K = t.rel_curvatureAtMuon.values.astype(np.int64)
    print(f"    curvatureAtMuon rel!=fix: {int((t.rel_curvatureAtMuon != t.fix_curvatureAtMuon).sum())}")
    dphi = (t.fix_phiAtVertex - t.rel_phiAtVertex).values.astype(np.int64)
    dw = wrap(dphi, 2**17)
    for c in [4]:
        resid_raw = dphi - c * K
        resid = wrap(dphi - c * K, 2**17)
        print(f"    dphi - {c}*K_muon: ==0 raw (no wrap) {int((resid_raw==0).sum())}/{len(t)}; ==0 modulo 2^18 {int((resid==0).sum())}/{len(t)}")
        ex = t[resid != 0]
        big = np.abs(5.6533203125 * K) >= 2**15
        print(f"    tracks with |5.6533*K_muon| >= 2^15 (phi11 ap_fixed<16,16> would wrap): {int(big.sum())}")
        if len(ex):
            print("    exceptions:")
            print(ex.assign(dphi=dphi[resid != 0], fourK=4 * K[resid != 0], resid=resid[resid != 0])[
                ["run", "lumi", "event", "itrk", "coll", "rel_curvatureAtMuon", "rel_curvatureAtVertex", "fix_curvatureAtVertex", "rel_phiAtVertex", "fix_phiAtVertex", "dphi", "fourK", "resid", "rel_hitPattern"]].to_string())
    # ratio summary
    nz = K != 0
    r = dw[nz] / K[nz]
    print(f"    ratio dphi(wrapped)/K: unique values (rounded 4dp) {np.unique(np.round(r,4))[:20]}  K==0 tracks: {int((~nz).sum())}, their dphi: {dphi[~nz]}")
