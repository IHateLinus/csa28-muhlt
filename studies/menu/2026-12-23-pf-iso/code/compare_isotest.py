# compare_isotest.py (23 Dec 2026): PF isolation test (fillIsolation on, isotest-448f04e-vtxadd) against study B side M (off, studyB-5744401).
# Inputs: flow rows of both (flow_freshagent.py, same code), r03_iso.py offline sums (out/r03), and our vertex z per event (vtx.py).
# 1. per muon: the module's isolationR03 sumPt against the offline release-definition sum (same muon, same order); isIsolationValid.
# 2. PF muons by generator class, off against on, and the change against the offline estimate (+48: 22 prompt, 5 non-prompt, 21 no match).
# 3. dz cut test (his "only the cut on dz is a test", offline only): |muon track vz - hltSeededPrimaryVertex z| < X, PF muons with isolation on.
import json, glob, os, collections
from scipy.stats import beta
D = os.path.dirname(os.path.abspath(__file__)) + "/../out"
def cp(k, n, cl=0.68):
    if n == 0: return "0/0"
    a = (1 - cl) / 2; lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.
    return "%d/%d = %.3f [%.3f, %.3f]" % (k, n, k / n, lo, hi)
def cls(r):
    gp = r["gen_prompt"] if r["gen_dr"] < 0.1 else None
    return "nomatch" if gp is None else ("prompt" if gp else "nonprompt")
c = collections.Counter(); dmax = 0.; nchk = 0; bad = []; dz = collections.defaultdict(list)
for f in sorted(glob.glob(D + "/isotest/flow_*_M.json")):
    b = os.path.basename(f)[5:-7]
    on = json.load(open(f))["rows"]; off = json.load(open(D + "/r03/flow_%s_M.json" % b))["rows"]; r3 = json.load(open(D + "/r03/%s_M.json" % b))["rows"]
    vz = json.load(open(D + "/isotest/vtx_%s.json" % b))
    assert len(on) == len(off) == len(r3), (b, len(on), len(off), len(r3))
    for a, o, x, v in zip(on, off, r3, vz["muons"]):
        assert abs(a["pt"] - o["pt"]) < 1e-4 and abs(a["pt"] - x["pt"]) < 1e-4 and abs(a["pt"] - v["pt"]) < 1e-4
        nchk += 1; c["isoValid"] += bool(a["isoValid"])
        d = abs(a["sumPtR03"] - x["sum_rel"]); dmax = max(dmax, d)
        if d > 1e-3: bad.append((b, x["event"], a["pt"], a["sumPtR03"], x["sum_rel"]))
        k = cls(a); assert k == cls(o)
        c[(k, "off")] += bool(o["pf_ref_ok"]); c[(k, "on")] += bool(a["pf_ref_ok"]); c[(k, "N")] += 1
        c[(k, "gained")] += bool(a["pf_ref_ok"]) and not o["pf_ref_ok"]; c[(k, "lost")] += bool(o["pf_ref_ok"]) and not a["pf_ref_ok"]
        c[(k, "gained_pred")] += bool(x["iso_rel"]) and not o["pf_ref_ok"]
        c[(k, "isMuon_on")] += a["isMuon"] is True
        if a["pf_ref_ok"] and v["dz_vtx"] is not None: dz[k].append(abs(v["dz_vtx"]))
print("1. muons checked", nchk, "isIsolationValid", c["isoValid"], "max |module R03 sumPt - offline sum|", round(dmax, 5), "GeV, muons above 1e-3:", len(bad))
for x in bad[:20]: print("   ", x)
print("2. PF muons by generator class | N | off | on | gained | lost | gained, offline estimate | isMuon on")
for k in ("prompt", "nonprompt", "nomatch"):
    print("  ", k, "|", c[(k, "N")], "|", c[(k, "off")], "|", c[(k, "on")], "|", c[(k, "gained")], "|", c[(k, "lost")], "|", c[(k, "gained_pred")], "|", c[(k, "isMuon_on")])
print("3. dz cut, PF muons with isolation on, |muon vz - hltSeededPrimaryVertex z| < X (68% CP)")
for k in ("prompt", "nonprompt", "nomatch"):
    v = dz[k]
    print("  ", k, " ".join("X=%.2f: %s" % (X, cp(sum(y < X for y in v), len(v))) for X in (0.05, 0.1, 0.2, 0.5)))
