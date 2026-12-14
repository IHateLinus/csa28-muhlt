#!/usr/bin/env python3
"""Independent recomputation of L1 tracker-muon efficiency / fakes from the saved CSVs.
Reads only <sample>_tkmu.csv and <sample>_gen.csv. Writes tables to ../out/."""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import beta

BASE = "/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-barrel-stub-test/out"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
SAMPLES = ["SingleMuPt100", "SingleMuPt10"]
COLLS = ["stored", "a", "b"]
DR = 0.02
KEY = ["run", "lumi", "evt"]

def cp(k, n, cl=0.6827):
    if n == 0: return (np.nan, np.nan, np.nan)
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return (k / n, lo, hi)

def region(aeta):
    aeta = np.asarray(aeta)
    return np.where(aeta < 0.83, "barrel", np.where(aeta < 1.24, "overlap",
           np.where(aeta < 2.4, "endcap", "beyond2.4")))
REGIONS = ["barrel", "overlap", "endcap", "beyond2.4"]

def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi

def run(sample):
    print(f"\n==================== {sample} ====================")
    tk = pd.read_csv(f"{BASE}/{sample}/{sample}_tkmu.csv", dtype={"stub_layers": str, "stub_types": str}, keep_default_na=False)
    gen = pd.read_csv(f"{BASE}/{sample}/{sample}_gen.csv")
    print(f"tkmu rows {len(tk)}, coll counts {tk.coll.value_counts().to_dict()}")
    print(f"gen rows {len(gen)}, pdgId counts {gen.pdgId.value_counts().to_dict()}")
    # numeric conversion of non-string columns
    for c in tk.columns:
        if c not in ("coll", "stub_layers", "stub_types"):
            tk[c] = pd.to_numeric(tk[c])
    mu = gen[gen.pdgId.abs() == 13].copy()
    gen_ev = set(map(tuple, gen[KEY].drop_duplicates().values))
    tk_ev = set(map(tuple, tk[KEY].drop_duplicates().values))
    print(f"events: gen {len(gen_ev)}, tkmu (any coll) {len(tk_ev)}, tkmu-not-in-gen {len(tk_ev - gen_ev)}, gen-without-any-tkmu {len(gen_ev - tk_ev)}")
    mu_per_ev = mu.groupby(KEY).size()
    print(f"truth muons {len(mu)}; muons per event distribution {mu_per_ev.value_counts().sort_index().to_dict()}")
    print(f"truth muon pt range {mu.pt.min():.3f}-{mu.pt.max():.3f}, |eta| max {mu.eta.abs().max():.3f}")
    dup = gen.duplicated(KEY + ["idx"]).sum(); dupt = tk.duplicated(KEY + ["coll", "idx"]).sum()
    print(f"duplicate (event,idx) rows: gen {dup}, tkmu {dupt}")
    print(f"tkmu NaN/empty strings: stub_layers empty {(tk.stub_layers=='').sum()}, stub_types empty {(tk.stub_types=='').sum()}")
    print(f"tkmu charge values {tk.charge.value_counts().to_dict()}")

    # ---------- 1. stored vs a vs b ----------
    cols = [c for c in tk.columns if c not in KEY + ["coll"]]
    def cmp(x, y):
        X = tk[tk.coll == x].sort_values(KEY + ["idx"]).reset_index(drop=True)
        Y = tk[tk.coll == y].sort_values(KEY + ["idx"]).reset_index(drop=True)
        nx = X.groupby(KEY).size(); ny = Y.groupby(KEY).size()
        allev = sorted(gen_ev | tk_ev)
        nx = nx.reindex(pd.MultiIndex.from_tuples(allev, names=KEY), fill_value=0)
        ny = ny.reindex(pd.MultiIndex.from_tuples(allev, names=KEY), fill_value=0)
        ev_diff_count = int((nx != ny).sum())
        M = X.merge(Y, on=KEY + ["idx"], how="outer", suffixes=("_x", "_y"), indicator=True)
        only = M._merge.value_counts().to_dict()
        both = M[M._merge == "both"]
        coldiff = {}
        rowdiff = np.zeros(len(both), bool)
        for c in cols:
            if c == "idx": continue
            d = (both[c + "_x"] != both[c + "_y"]).values
            coldiff[c] = int(d.sum()); rowdiff |= d
        ev_with_diff = set(map(tuple, both.loc[rowdiff, KEY].values)) | set(map(tuple, M.loc[M._merge != "both", KEY].values))
        print(f"\n[1] {x} vs {y}: rows {len(X)} vs {len(Y)}; events with different multiplicity {ev_diff_count}; "
              f"rows matched by (event,idx) {len(both)}, only-{x} {only.get('left_only',0)}, only-{y} {only.get('right_only',0)}; "
              f"matched rows with any column different {int(rowdiff.sum())}; events with any difference {len(ev_with_diff)} of {len(gen_ev|tk_ev)}")
        print("    per-column differing matched rows: " + ", ".join(f"{c}={n}" for c, n in coldiff.items()))
        rows = [dict(sample=sample, pair=f"{x}_vs_{y}", column=c, n_matched_rows=len(both), n_differ=n) for c, n in coldiff.items()]
        rows.append(dict(sample=sample, pair=f"{x}_vs_{y}", column="_only_" + x, n_matched_rows=len(both), n_differ=only.get('left_only', 0)))
        rows.append(dict(sample=sample, pair=f"{x}_vs_{y}", column="_only_" + y, n_matched_rows=len(both), n_differ=only.get('right_only', 0)))
        rows.append(dict(sample=sample, pair=f"{x}_vs_{y}", column="_events_with_any_diff", n_matched_rows=len(gen_ev|tk_ev), n_differ=len(ev_with_diff)))
        if rowdiff.any():
            ex = both.loc[rowdiff].head(5)
            print("    first differing matched rows:")
            for _, r in ex.iterrows():
                print("     ", tuple(int(r[k]) for k in KEY), "idx", int(r.idx), "; ".join(f"{c}: {r[c+'_x']} -> {r[c+'_y']}" for c in cols if c != "idx" and r[c+"_x"] != r[c+"_y"]))
        return rows
    cmprows = cmp("stored", "a") + cmp("a", "b") + cmp("stored", "b")

    # ---------- 2. efficiency ----------
    mu = mu.reset_index(drop=True)
    mu["region"] = region(mu.eta.abs())
    match = {}   # coll -> per-truth-muon: found flag, matched tkmu index (closest)
    tk["ri"] = np.arange(len(tk))
    tk["has_truth"] = False
    for coll in COLLS:
        T = tk[tk.coll == coll]
        found = np.zeros(len(mu), bool); best = np.full(len(mu), -1)
        g = dict(tuple(T.groupby(KEY)))
        for i, m in mu.iterrows():
            t = g.get((m.run, m.lumi, m.evt))
            if t is None: continue
            dr = np.hypot(t.eta.values - m.eta, dphi(t.phi.values, m.phi))
            if (dr < DR).any():
                found[i] = True; best[i] = t.ri.values[np.argmin(dr)]
        match[coll] = (found, best)
    # fakes flag: tkmu with no truth muon within DR in its event
    gm = dict(tuple(mu.groupby(KEY)))
    for i, t in tk.iterrows():
        m = gm.get((t.run, t.lumi, t.evt))
        if m is None: continue
        dr = np.hypot(m.eta.values - t.eta, dphi(m.phi.values, t.phi))
        tk.at[i, "has_truth"] = bool((dr < DR).any())

    effrows = []
    print(f"\n[2] efficiency, dR<{DR}, 68% Clopper-Pearson")
    for coll in COLLS:
        found = match[coll][0]
        for reg in REGIONS + ["all"]:
            sel = np.ones(len(mu), bool) if reg == "all" else (mu.region.values == reg)
            n = int(sel.sum()); k = int(found[sel].sum())
            e, lo, hi = cp(k, n)
            effrows.append(dict(sample=sample, coll=coll, region=reg, k=k, n=n, eff=e, cp68_lo=lo, cp68_hi=hi))
            print(f"    {coll:6s} {reg:9s} {k:4d}/{n:<4d} = {e:.4f} [{lo:.4f}, {hi:.4f}]" if n else f"    {coll:6s} {reg:9s} 0/0")
    fa, fb = match["a"][0], match["b"][0]
    fs = match["stored"][0]
    onlyrows = []
    print("    found only by a / only by b / by both / by neither (per region):")
    for reg in REGIONS + ["all"]:
        sel = np.ones(len(mu), bool) if reg == "all" else (mu.region.values == reg)
        r = dict(sample=sample, region=reg, n=int(sel.sum()), only_a=int((fa & ~fb & sel).sum()), only_b=int((fb & ~fa & sel).sum()),
                 both=int((fa & fb & sel).sum()), neither=int((~fa & ~fb & sel).sum()),
                 only_stored_vs_a=int((fs & ~fa & sel).sum()), only_a_vs_stored=int((fa & ~fs & sel).sum()))
        onlyrows.append(r); print("     ", r)
    lst = mu[(fa != fb)][KEY + ["idx", "pt", "eta", "phi", "region"]].copy()
    lst["found_a"] = fa[fa != fb]; lst["found_b"] = fb[fa != fb]; lst["sample"] = sample
    if len(lst): print("    muons found by only one of a/b:\n" + lst.to_string(index=False))

    # ---------- 3. fakes ----------
    nev = len(gen_ev)
    tk["region"] = region(tk.eta.abs())
    tk["ptbin"] = np.where(tk.pt > 5, "pt>5", "pt<=5")
    fk = tk[(~tk.has_truth)]
    print(f"\n[3] fakes (no truth muon within dR<{DR}); events = {nev} (gen events); tkmu in events with no gen record: {len(tk[[k not in gen_ev for k in map(tuple, tk[KEY].values)]])}")
    fakerows = []
    for coll in COLLS:
        F = fk[fk.coll == coll]
        for reg in REGIONS + ["all"]:
            for pb in ["pt<=5", "pt>5", "all"]:
                s = F
                if reg != "all": s = s[s.region == reg]
                if pb != "all": s = s[s.ptbin == pb]
                nf = len(s); nevf = s[KEY].drop_duplicates().shape[0]
                e, lo, hi = cp(nevf, nev)
                fakerows.append(dict(sample=sample, coll=coll, region=reg, pt=pb, n_fake=nf, n_events=nev, fake_per_event=nf / nev,
                                     n_events_with_fake=nevf, frac_events_with_fake=e, cp68_lo=lo, cp68_hi=hi))
        sub = [r for r in fakerows if r["coll"] == coll]
        print(f"    {coll}: total fakes {sub[-1]['n_fake']} in {nev} events = {sub[-1]['fake_per_event']:.3f}/event; events with >=1 fake {sub[-1]['n_events_with_fake']}/{nev}")
        for r in sub:
            if r["region"] != "all" or r["pt"] != "all":
                print(f"       {r['region']:9s} {r['pt']:6s} n_fake={r['n_fake']:4d} ({r['fake_per_event']:.3f}/ev)  events_with_fake {r['n_events_with_fake']}/{nev}")
    # also total tkmu counts for context
    print("    total tkmu per coll:", tk.coll.value_counts().to_dict(), " with truth match:", tk[tk.has_truth].coll.value_counts().to_dict())
    # truth-matched tkmu count vs found muons: multiple tkmu matching one muon
    for coll in COLLS:
        print(f"    {coll}: truth-matched tkmu {int(tk[(tk.coll==coll)&tk.has_truth].shape[0])} vs found truth muons {int(match[coll][0].sum())}")

    # ---------- 4. nStations of matched tkmu, found barrel muons ----------
    nsrows = []
    print("\n[4] nStations of closest matched tkmu, found barrel truth muons")
    for coll in COLLS:
        found, best = match[coll]
        sel = found & (mu.region.values == "barrel")
        ns = tk.set_index("ri").loc[best[sel], "nStations"].values
        vc = pd.Series(ns).value_counts().sort_index()
        # also: number of matched tkmu per muon (multiplicity)
        print(f"    {coll}: n={sel.sum()} " + ", ".join(f"nStations={int(k)}: {int(v)}" for k, v in vc.items()))
        for k, v in vc.items():
            nsrows.append(dict(sample=sample, coll=coll, nStations=int(k), count=int(v), n_found_barrel=int(sel.sum())))
    # multiplicity of matches within dR for found barrel muons
    for coll in COLLS:
        T = tk[tk.coll == coll]; g = dict(tuple(T.groupby(KEY))); mult = []
        for i, m in mu[mu.region == "barrel"].iterrows():
            t = g.get((m.run, m.lumi, m.evt))
            if t is None: continue
            dr = np.hypot(t.eta.values - m.eta, dphi(t.phi.values, m.phi)); c = int((dr < DR).sum())
            if c: mult.append(c)
        print(f"    {coll}: found barrel muons with >1 tkmu within dR: {sum(1 for x in mult if x > 1)} of {len(mult)}")
    return cmprows, effrows, onlyrows, lst, fakerows, nsrows

allr = [[] for _ in range(6)]
for s in SAMPLES:
    res = run(s)
    for i, r in enumerate(res):
        allr[i].append(pd.DataFrame(r) if not isinstance(r, pd.DataFrame) else r)
names = ["compare_columns", "efficiency", "found_only_a_or_b", "muons_found_by_one_only", "fakes", "nstations_found_barrel"]
for nm, lst in zip(names, allr):
    pd.concat(lst, ignore_index=True).to_csv(os.path.join(OUT, nm + ".csv"), index=False)
print("\nwrote tables to", os.path.abspath(OUT))
