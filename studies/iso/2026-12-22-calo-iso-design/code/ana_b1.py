"""ana_b1.py (23 Dec 2026): PLAN_B1_v3 sections 1-3, isolation efficiency and rejection per muon at the isolation step, and the cut scan.
usage: ana_b1.py <dir of ext_b1 json files> > out/b1_scan_<tag>.md          NOT CHECKED until a blind recompute.
Legs (a muon "reached the isolation step"):
  IsoMu24: the muon is in muhltL3fL1TkSingleMu22L3Filtered24Q (L1 SingleTkMuon22 fired, L1 match, L3 pT > 24), from the path's filter objects.
  IsoMu20: muon-only steps (his "yes." 07:41 PT): a corrected L1 tracker muon above 18 GeV within dR 0.3, L3 pT > 20, |eta| < 2.1. The tau L1 seed is left out.
Regions: barrel |eta| < 1.5, endcap 1.5 <= |eta| < 2.4 (2.1 for IsoMu20), by the HLT muon's eta.
Prompt muons = efficiency, all other classes (b, c, light, pileup, hadron, other) = rejection, from ext_b1 classes.
Variables, each divided by the muon pT: track R03 (release offline definition, filled in the muon), track MuhltTrackIso (dz 0.05 cm, pT > 0.8),
  calorimeter: barrel B1 = ECAL + HCAL PF cluster pT in veto <= dR < 0.3, cluster pT > thr, minus k * rho * pi (0.3^2 - veto^2);
  endcap = the menu's HGCAL depth isolation sumSub (rho-subtracted already).
  Combined = track < a and calorimeter < b.
Even events derive: for each target prompt efficiency, the cut (and for B1 the veto, threshold and k) with the highest background rejection
  among those with even-event efficiency >= target. Odd events evaluate it. Intervals: 68 % Clopper-Pearson. Cells below 10 muons: counts only.
"""
import sys, glob, json, math, itertools
import numpy as np
from scipy.stats import beta
D = sys.argv[1]
M = []; ANN = THR = None
for f in sorted(glob.glob(D + "/*.json")):
    d = json.load(open(f)); ANN, THR = d["ANN"], d["THR"]
    s = f.split("/")[-1].split("_")[0]
    for m in d["muons"]: m["sample"] = s; M.append(m)
def cp(k, n):
    if n < 10: return "%d/%d" % (k, n)
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return "%d/%d = %.3f [%.3f, %.3f]" % (k, n, k / n, lo, hi)
def legs(m):
    a = abs(m["eta"]); out = []
    if m["in24"]: out.append(("IsoMu24", "barrel" if a < 1.5 else "endcap"))
    if m["l1pt"] > 18 and m["pt"] > 20 and a < 2.1: out.append(("IsoMu20", "barrel" if a < 1.5 else "endcap"))
    return out
VETO = [0., 0.01, 0.02, 0.05]
def b1(m, veto, ti, k):
    i0 = ANN.index(veto)
    s = sum(m["ecal"][ti][i0:]) + sum(m["hcal"][ti][i0:])
    return (s - k * m["rho"] * math.pi * (0.09 - veto * veto)) / m["pt"]
def calo_vars(region):
    if region == "endcap": return {"HGCAL depth (menu)": lambda m: (m["hgsub"] if m["hgsub"] is not None else 0.) / m["pt"]}
    return {"B1 veto %.2f thr %g k %d" % (v, THR[t], k): (lambda m, v=v, t=t, k=k: b1(m, v, t, k)) for v in VETO for t in range(len(THR)) for k in (0, 1)}
TRK = {"track R03": lambda m: m["r03"] / m["pt"], "track MuhltTrackIso": lambda m: m["tki"] / m["pt"]}
BKG = ["b", "c", "light", "pileup", "hadron", "other"]
TARGETS = [0.95, 0.97, 0.98, 0.99]
def best1(sig_e, bkg_e, target):
    """loosest-needed cut: the smallest cut value with even efficiency >= target maximises rejection for a one-sided cut"""
    if not len(sig_e): return None
    c = np.quantile(sig_e, target, method="higher")
    return c + 1e-9
print("# B1 calorimeter isolation scan, PLAN_B1_v3 sections 1-3, NOT CHECKED\n")
print("Samples: " + ", ".join("%s %d muons" % (s, sum(1 for m in M if m["sample"] == s)) for s in sorted(set(m["sample"] for m in M))) + ". Side M, isolation filled, CMSSW_20_1_0_pre5 D128 PU200.\n")
for leg, region in itertools.product(("IsoMu24", "IsoMu20"), ("barrel", "endcap")):
    R = [m for m in M if (leg, region) in legs(m)]
    sig = {p: [m for m in R if m["cls"] == "prompt" and m["par"] == p] for p in (0, 1)}
    bkg = {p: [m for m in R if m["cls"] in BKG and m["par"] == p] for p in (0, 1)}
    print("## %s, %s\n" % (leg, region))
    print("Reached the isolation step: prompt even %d odd %d; background even %d odd %d (odd: %s)\n" % (len(sig[0]), len(sig[1]), len(bkg[0]), len(bkg[1]),
          ", ".join("%s %d" % (c, sum(1 for m in bkg[1] if m["cls"] == c)) for c in BKG)))
    ref = [m for m in sig[1]]; rb = [m for m in bkg[1]]
    print("Menu today (muhltIso025) on odd events: prompt pass %s; background fail %s\n" % (cp(sum(bool(m["iso025"]) for m in ref), len(ref)), cp(sum(not m["iso025"] for m in rb), len(rb))))
    if len(sig[0]) < 20 or len(bkg[0]) < 5:
        print("Too few muons to derive a cut.\n"); continue
    fam = dict(TRK); fam.update(calo_vars(region))
    print("| Variable | Target eff (even) | Cut | Prompt eff, odd | Background rejection, odd | b | c | light | pileup | hadron |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    rows = []
    for tgt in TARGETS:
        # one-dimensional
        cands = []
        for name, fn in fam.items():
            c = best1(np.array([fn(m) for m in sig[0]]), None, tgt)
            rej_e = sum(fn(m) >= c for m in bkg[0]) / len(bkg[0])
            cands.append((rej_e, name, c, fn))
        best_calo = max([x for x in cands if not x[1].startswith("track")], key=lambda y: y[0])
        show = [x for x in cands if x[1].startswith("track")] + [best_calo]
        # combined: each track definition with the best calo variable of this target, grid over the track cut
        for tname in TRK:
            tf = TRK[tname]; cf = best_calo[3]; best = None
            se = [(tf(m), cf(m)) for m in sig[0]]; be = [(tf(m), cf(m)) for m in bkg[0]]
            for a in np.unique(np.quantile([x[0] for x in se], np.linspace(tgt, 1, 21), method="higher")):
                rest = [x[1] for x in se if x[0] < a + 1e-9]
                need = tgt * len(se) / max(1, len(rest))
                if need > 1: continue
                b = np.quantile(rest, need, method="higher") + 1e-9
                rej = sum(not (x[0] < a + 1e-9 and x[1] < b) for x in be) / len(be)
                if best is None or rej > best[0]: best = (rej, a + 1e-9, b)
            if best:
                show.append((best[0], "%s + %s" % (tname, best_calo[1]), (best[1], best[2]), (lambda m, tf=tf, cf=cf, a=best[1], b=best[2]: 0. if (tf(m) < a and cf(m) < b) else 1e9)))
        for rej_e, name, c, fn in show:
            cut = c if isinstance(c, tuple) else (c,)
            if "+" in name: passf = lambda m, fn=fn: fn(m) < 1.
            else: passf = lambda m, fn=fn, c=c: fn(m) < c
            eff = cp(sum(passf(m) for m in sig[1]), len(sig[1]))
            rej = cp(sum(not passf(m) for m in bkg[1]), len(bkg[1]))
            per = [cp(sum(not passf(m) for m in bkg[1] if m["cls"] == k), sum(1 for m in bkg[1] if m["cls"] == k)) for k in ("b", "c", "light", "pileup", "hadron")]
            print("| %s | %.2f | %s | %s | %s | %s |" % (name, tgt, ", ".join("%.3f" % x for x in cut), eff, rej, " | ".join(per)))
    print()
