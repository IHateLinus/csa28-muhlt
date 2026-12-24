# ana_t2worth.py (23 Dec 2026). NOT CHECKED. Tables for RESULT.md from the two csv files of ext_t2worth.py and its log. Plain python, no ROOT.
# usage: ana_t2worth.py <prefix of the csv files> <log of ext_t2worth.py> <RESULT.md to write>
import sys, csv, re, math
from collections import OrderedDict
pre, log, res = sys.argv[1], sys.argv[2], sys.argv[3]
def binom_cdf(k, n, p):   # P(X <= k)
    if p <= 0: return 1.
    if p >= 1: return 1. if k >= n else 0.
    lg = math.lgamma
    return min(1., sum(math.exp(lg(n + 1) - lg(i + 1) - lg(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)) for i in range(0, k + 1)))
def cp(k, n, cl=0.6827):  # Clopper-Pearson central interval
    if n == 0: return (0., 1.)
    a = (1 - cl) / 2
    def solve(f, target):
        lo, hi = 0., 1.
        for _ in range(60):
            mid = (lo + hi) / 2
            if f(mid) > target: lo = mid
            else: hi = mid
        return (lo + hi) / 2
    low = 0. if k == 0 else solve(lambda p: 1 - binom_cdf(k - 1, n, p) < a and 1 or 0, 0.5)   # smallest p with P(X>=k) >= a
    up = 1. if k == n else solve(lambda p: binom_cdf(k, n, p), a)
    return (low, up)
def frac(k, n):
    if n == 0: return "%d of 0" % k
    lo, up = cp(k, n)
    return "%d (%.1f%%, %.1f to %.1f)" % (k, 100. * k / n, 100 * lo, 100 * up)
def group(st, s):
    if st == "B": return "ZMM, set B (13 other files)"
    return {"zmm": "ZMM, set A", "tt": "TTbar, set A", "qcd50": "QCD mu-enriched 50-80, set A", "qcd80": "QCD mu-enriched 80-120, set A"}[s.split("_")[0]]
HEAD = """Question (A. Yagil, 23 Dec 18:29 PT): "first check if they are worth savibg". They are the type-2 muons of our menu whose global fit fails.
Nothing was run except FWLite on stored outputs. No conclusion is drawn here beyond the counts.

## The two sets of outputs, never added together
- Set A: /ceph/users/yagil/hltmenu/muint-2026-12-23/muint-c8ad906, the master's integration test of the menu. Build demo-dev (pre5 + 52259), menu code c8ad906, type 2 on, MuhltGlobalFit V7 with calo compatibility and isolation filled. 7 files: RelValZMM 2, RelValTTbar 3, QCD mu-enriched 50-80 and 80-120 one each (300 events each). PU200, D128. These are the files of dump_t2.py.
- Set B: /ceph/users/yagil/muhlt/menu-v1-52259/type2-pf-2b2558c-zmm15-fixL1-1, the type-2 PF test of 22 Dec. Build menu-v1-52259 (pre5 + 52259), code 2b2558c, pfprobe_cfg.py with fixL1=1 chamberSearch=1 outlierChi2=25 type2=1, MuhltGlobalFit V5. 15 RelValZMM files. Two of them are the ZMM files of set A: for those 163 events set A is used and set B is skipped.
- Set B is not the same menu configuration. On the 163 shared events (out/overlap_A_vs_B_bc73918.txt) set B has no muon at all for 22 of the 227 generator prompt muons that set A has (21 with a fit in A, most of them 12 to 20 GeV, and 1 of the 2 prompt failed type-2 muons of A, event 12921). So set B counts are a lower bound for the menu of set A. Why set B has fewer muons was not looked at.
- Not used: /ceph/users/yagil/muhlt/menu-v1-type2-pre5 (bs25, check8, check-type2). Plain pre5, BsToMuMu and MinBias, no muhltGlobalMuons stored, so no fit status. No W to mu nu sample exists in any stored output with type 2 on.

## Definitions
- Type-2 muon: an entry of muhltL3Muons whose value in the product muhltL3Muons:type is 2.
- Failed global fit: the muhltGlobalMuons entry with the same inner track (same track key, as dump_t2.py) is missing or has isGlobalMuon false. In these files every failed type-2 muon has an entry, with isStandAloneMuon false and isGlobalMuon false. So failed = no standalone fit = no global fit, the 26 of dump_t2.py.
- Generator muon: status 1, pT > 1 GeV. Match: nearest in dR, dR < 0.1 (ext_b1.py lines 77, 94-95).
- Class (ext_b1.py lines 48-59): prompt if the first-mother chain through muons and taus reaches a W or Z (so W or Z to tau to mu counts as prompt). Otherwise non-prompt b, c or light by the heaviest hadron among the ancestors (light includes pion and kaon decays in flight). No generator muon within 0.1: pileup if the track vz is more than 0.1 cm from the generator vertex, hadron if a generator charged hadron is within 0.05, else other (lines 96-98).
- Direction used for the match: the muon's p4. For all 50 type-2 muons of set A it equals the tracker track (checked, column trk_eq_mu). No standalone or segment direction is stored for a failed type-2 muon: the L3 muon has no outer track and the fit made none. Only the segments' local positions are stored. So the two matches asked for are one and the same here. In set B the tracker tracks are not stored and the muon p4 is used.
- Generator prompt muon status: every muhltL3Muons muon within dR < 0.1 is taken. Found with a global fit if any of them has isGlobalMuon. Only as a failed type-2 muon if none has a fit and at least one is a failed type 2. Only as a failed muon of type 1 or 4 if none has a fit and none is type 2.
"""
FOOT = """## What the counts say and do not say
- Set A, 763 events: 26 failed type-2 muons, 3 prompt, 14 non-prompt (2 b, 12 light), 9 with no generator muon. The 3 prompt ones are found by nothing else of ours.
- The counts of prompt muons are tiny (2 in ZMM, 1 in TTbar, 0 in QCD). The fractions are not measured to better than a factor of a few.
- ZMM in set A (2 of 177 above 24 GeV, both in one file, lumi block 130) and ZMM in set B (0 of 1373 in 13 other files) do not agree well, also after allowing that set B found only 1 of the 2 on the shared events. In the configuration of set B all 15 files together have 1 such muon in 1288 events.
- No W sample, and no ZMM beyond these files, exists in the configuration of set A.

## Choices that can change a count, for him to strike
1. Failed fit = isGlobalMuon false in muhltGlobalMuons (here the same as no standalone fit).
2. Generator match dR < 0.1, nearest, no pT requirement (ext_b1.py). Several failed type-2 muons called light have 1.3 to 2.3 times the generator muon pT (all 12 of set A).
3. Generator muons: status 1, pT > 1 GeV. Prompt includes W or Z to tau to mu (8 of the 1930 prompt muons above 8 GeV).
4. Acceptance |eta| < 2.4 with pT > 24 GeV or pT > 8 GeV, on generator quantities.
5. A generator prompt muon counts as found with a global fit when any muon of ours within 0.1 has one, of any type and any pT.
6. Set A and set B kept apart. Set A used for the 163 shared events.
7. Events needed are for 11 counts (30% relative), scaled from the counts seen, which are themselves 0 to 2.
8. All events used, no odd/even split (nothing is tuned).
9. QCD samples are muon-enriched (generator muon pT > 5 GeV), 300 events each. Their rates are not those of plain QCD.
"""
ORDER = ["ZMM, set A", "ZMM, set B (13 other files)", "TTbar, set A", "QCD mu-enriched 50-80, set A", "QCD mu-enriched 80-120, set A"]
ev = OrderedDict((g, [0, 0, 0, 0, 0, 0]) for g in ORDER); files = []
for l in open(log):
    m = re.match(r"EVENTS set (\S+) sample (\S+) file (\S+) events (\d+) L3 muons (\d+) with global fit (\d+) type 2 (\d+) type 2 failed (\d+)", l)
    if m:
        g = group(m.group(1), m.group(2)); v = [int(m.group(i)) for i in range(4, 9)]
        ev[g][0] += 1
        for i in range(5): ev[g][i + 1] += v[i]
        files.append((m.group(1), m.group(2), m.group(3), v))
    if l.startswith("SKIPPED") or l.startswith("global-fit entries"): files.append(("note", l.strip(), "", []))
mu = list(csv.DictReader(open(pre + "_t2muons.csv"))); ge = list(csv.DictReader(open(pre + "_genprompt.csv")))
for r in mu: r["g"] = group(r["set"], r["sample"])
for r in ge: r["g"] = group(r["set"], r["sample"])
o = []
o.append("# Are the type-2 muons with a failed global fit worth saving. Counts from stored outputs, 23 Dec 2026. NOT CHECKED\n")
o.append("Made by code/ext_t2worth.py and code/ana_t2worth.py from %s_t2muons.csv and %s_genprompt.csv. Every number is [M] from these two files.\n" % (pre.split("/")[-1], pre.split("/")[-1]))
o.append(HEAD)
o.append("## Inputs\n")
o.append("| sample and set | files | events | muhltL3Muons muons | with global fit | type 2 | type 2 with failed fit |\n|---|---|---|---|---|---|---|")
for g in ORDER: o.append("| %s | %d | %d | %d | %d | %d | %d |" % ((g,) + tuple(ev[g])))
o.append("")
for f in files:
    if f[0] == "note": o.append("- " + f[1])
o.append("")
for acc, name in (("acc24", "|eta| < 2.4 and pT > 24 GeV"), (None, "|eta| < 2.4 and pT > 8 GeV")):
    o.append("## Generator prompt muons, %s\n" % name)
    o.append("Fractions of the first column, with the Clopper-Pearson 68% interval in %.\n")
    o.append("| sample and set | N generator prompt muons | found with a global fit | only as a failed type-2 muon | only as a failed muon of type 1 or 4 | not found | hltPhase2L3Muons muon of the same job within 0.1 (this is not the release reference job) |\n|---|---|---|---|---|---|---|")
    for g in ORDER:
        rows = [r for r in ge if r["g"] == g and (acc is None or r[acc] == "1")]
        n = len(rows); c = lambda s: sum(1 for r in rows if r["status"] == s)
        rel = [r for r in rows if r["release_l3"] != ""]
        o.append("| %s | %d | %s | %s | %s | %s | %s |" % (g, n, frac(c("fit"), n), frac(c("failed_type2_only"), n), frac(c("failed_other_type_only"), n), frac(c("not_found"), n),
                 (frac(sum(1 for r in rel if r["release_l3"] == "1"), len(rel)) if rel else "not stored")))
    o.append("")
    o.append("Generator prompt muons found only as a failed type-2 muon:\n")
    for r in ge:
        if r["status"] == "failed_type2_only" and (acc is None or r[acc] == "1"):
            o.append("- %s %s %s:%s:%s generator pT %.1f eta %.2f, via tau %s, our muon pT %s" % (r["g"], r["sample"], r["run"], r["lumi"], r["event"], float(r["pt"]), float(r["eta"]), r["via_tau"], r["best_pt"]))
    o.append("")
o.append("## Type-2 muons with a failed global fit, by generator class\n")
o.append("Class from the muon's direction (the tracker track's, see definitions). Fractions of the first column, Clopper-Pearson 68% interval in %.\n")
o.append("| sample and set | N failed type 2 | prompt | non-prompt b | non-prompt c | non-prompt light | no generator muon | of the failed, no standalone fit either | type 2 with a fit (for reference) |\n|---|---|---|---|---|---|---|---|---|")
for g in ORDER:
    rows = [r for r in mu if r["g"] == g and r["failed"] == "1"]; n = len(rows); c = lambda s: sum(1 for r in rows if r["cls"] == s)
    o.append("| %s | %d | %s | %s | %s | %s | %s | %d | %d |" % (g, n, frac(c("prompt"), n), frac(c("b"), n), frac(c("c"), n), frac(c("light"), n), frac(c("nogen"), n),
             sum(1 for r in rows if r["isSA"] == "0"), sum(1 for r in mu if r["g"] == g and r["failed"] == "0")))
o.append("")
o.append("Every failed type-2 muon (all classes have fewer than 20 per sample unless the table above says otherwise):\n")
o.append("| sample | event | pT | eta | class | generator muon pT, dR | class from the tracker track | standalone direction stored | no-generator-muon kind | standalone fit |\n|---|---|---|---|---|---|---|---|---|---|")
for r in mu:
    if r["failed"] != "1": continue
    o.append("| %s %s | %s:%s:%s | %.1f | %.2f | %s | %s | %s | %s | %s | %s |" % (r["set"], r["sample"], r["run"], r["lumi"], r["event"], float(r["pt"]), float(r["eta"]), r["cls"],
             ("%.1f, %.3f" % (float(r["gen_pt"]), float(r["gen_dr"])) if r["gen_pt"] else "none within 0.1 (nearest %s at %.2f)" % (r["near_gen_cls"] or "none", float(r["near_gen_dr"]))),
             (r["cls_trk"] or "track not stored"), ("yes, class %s" % r["cls_sa"]) if r["sa_dir_stored"] == "1" else "no", r["nolabel_sub"], "yes" if r["isSA"] == "1" else "no"))
o.append("")
nd = sum(1 for r in mu if r["failed"] == "1" and r["match_differs"] == "1")
o.append("Failed type-2 muons whose class differs between the muon direction, the tracker track and the standalone direction (where stored): %d.\n" % nd)
o.append("## Events needed\n")
o.append("A fraction is known to 30% relative with about 11 counts (1/sqrt(11) = 0.30). Events needed = 11 / (counts per event seen).\n")
o.append("| sample and set | events | prompt found only as failed type 2 (pT > 8) | events for 11 such muons | failed type 2 that are prompt | events for 11 |\n|---|---|---|---|---|---|")
for g in ORDER:
    n = ev[g][1]; k1 = sum(1 for r in ge if r["g"] == g and r["status"] == "failed_type2_only"); k2 = sum(1 for r in mu if r["g"] == g and r["failed"] == "1" and r["cls"] == "prompt")
    need = lambda k: ("%d" % round(11. * n / k)) if k else ("more than %d (0 seen, upper edge of the 68%% interval %.2f per %d events)" % (round(11. * n / 1.84), 1.84, n))
    o.append("| %s | %d | %d | %s | %d | %s |" % (g, n, k1, need(k1), k2, need(k2)))
o.append("")
o.append(FOOT)
open(res, "w").write("\n".join(o) + "\n")
print("\n".join(o))
