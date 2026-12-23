"""three_b1.py (23 Dec 2026): the three isolation options asked by the master for his "we need to combine calo & trk iso" (after
"so cut on muon iso is OK at .1"). usage: three_b1.py <ext_b1 json dir>         NOT CHECKED until a blind recompute.
Definitions from ana_b1.py (head executed). Denominators as at_cut0p1_5815a3c.txt (muons reaching the isolation step, odd events).
Track = release R03 sum / pT. Calo / pT: barrel B1 = ECAL + HCAL PF cluster pT in dR < 0.3, no veto, no threshold, NO pileup correction;
endcap = menu HGCAL depth sumSub (rho x area subtracted, rho = hltHgcalTowerRho).
(1) track < 0.1.  (2) track < 0.1 and calo < c, c = 99 % quantile of calo among even prompt muons passing (1).
(3) (track + calo) / pT < c, c = quantile so that the even prompt efficiency equals that of (1) on even.
Fake fraction = background muons passing / background muons (b, c, light, pileup, hadron, other).
"""
import sys
exec(open(__file__.replace("three_b1.py", "ana_b1.py")).read().split('print("# B1')[0])
trk = lambda m: m["r03"] / m["pt"]
def calo(region):
    if region == "barrel": return lambda m: b1(m, 0., 0, 0)
    return lambda m: (m["hgsub"] if m["hgsub"] is not None else 0.) / m["pt"]
print("| Path, region | (1) track < 0.1: prompt eff | fake fraction | (2) + calo < c: c | prompt eff | fake fraction | (3) (track+calo)/pT < c: c | prompt eff | fake fraction |")
print("|---|---|---|---|---|---|---|---|---|")
for leg, region in itertools.product(("IsoMu24", "IsoMu20"), ("barrel", "endcap")):
    R = [m for m in M if (leg, region) in legs(m)]; cf = calo(region)
    s = {p: [m for m in R if m["cls"] == "prompt" and m["par"] == p] for p in (0, 1)}
    b = {p: [m for m in R if m["cls"] in BKG and m["par"] == p] for p in (0, 1)}
    c2 = np.quantile([cf(m) for m in s[0] if trk(m) < 0.1], 0.99, method="higher") + 1e-9
    e1 = np.mean([trk(m) < 0.1 for m in s[0]])
    c3 = np.quantile([trk(m) + cf(m) for m in s[0]], e1, method="higher") + 1e-9
    P = (lambda m: trk(m) < 0.1, lambda m: trk(m) < 0.1 and cf(m) < c2, lambda m: trk(m) + cf(m) < c3)
    cells = []
    for i, f in enumerate(P):
        if i == 1: cells.append("%.3f" % c2)
        if i == 2: cells.append("%.3f" % c3)
        cells += [cp(sum(f(m) for m in s[1]), len(s[1])), cp(sum(f(m) for m in b[1]), len(b[1]))]
    print("| %s %s | %s |" % (leg, region, " | ".join(cells)))
