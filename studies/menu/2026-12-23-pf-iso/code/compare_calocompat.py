# compare_calocompat.py (23 Dec 2026, PLAN_calocompat.md section 4): calo compatibility off (isotest-448f04e-vtxadd, flow rows in
# out/isotest) against on (calocompat-<tag>, flow rows in out/calocompat), same events, same muons (V7 does not change the muon list: checked
# here by pt and eta per row). Classes as the flow rows (generator muon within dR 0.1, prompt = W or Z through muons and taus).
# PF muon = pf_ref_ok (a PF muon candidate whose muonRef is this muon). 68 % Clopper-Pearson intervals, counts only below 10.
# usage: compare_calocompat.py <tag>          NOT CHECKED
import sys, glob, json, csv, collections
from scipy.stats import beta
TAG = sys.argv[1]; C = "/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso/out"
def cp(k, n):
    if n < 10: return "%d/%d" % (k, n)
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return "%d/%d = %.3f [%.3f, %.3f]" % (k, n, k / n, lo, hi)
def cls(r): return "no match" if r["gen_dr"] >= 0.1 else ("prompt" if r["gen_prompt"] else "non-prompt")
def ebin(eta):
    a = abs(eta)
    return "0-1.2" if a < 1.2 else ("1.2-1.52" if a < 1.52 else ("1.52-2.4" if a < 2.4 else "above 2.4"))
rows = []
for f in sorted(glob.glob(C + "/calocompat/flow_*_M.json")):
    b = f.split("flow_")[1][:-7]
    on = json.load(open(f))["rows"]; off = json.load(open(C + "/isotest/flow_%s_M.json" % b))["rows"]
    cal = json.load(open(C + "/calocompat/calo_%s.json" % b))
    assert len(on) == len(off) == len(cal), (b, len(on), len(off), len(cal))
    for a, o, k in zip(on, off, cal):
        assert abs(a["pt"] - o["pt"]) < 1e-4 and abs(a["eta"] - o["eta"]) < 1e-4 and abs(a["pt"] - k["pt"]) < 1e-4, b
        rows.append(dict(s=b, cls=cls(a), eb=ebin(a["eta"]), cc=k["cc"], em=k["em"], had=k["had"], ho=k["ho"], ev=k["ev"], on=a, off=o))
print("# Calo compatibility test (V7), off (isotest) against on, same events. NOT CHECKED\n")
print("Muons: %d, from %s.\n" % (len(rows), ", ".join(sorted(set(r["s"] for r in rows)))))
print("## 1. caloCompatibility values, by class and |eta|\n")
print("| class | abs(eta) | muons | -9999 (not filled) | 0.12345 (no ECAL or HCAL deposit) | 0.5 (Phase-2 endcap, unknown) | other values: 16 %, 50 %, 84 % |")
print("|---|---|---|---|---|---|---|")
for c in ("prompt", "non-prompt", "no match"):
    for e in ("0-1.2", "1.2-1.52", "1.52-2.4", "above 2.4"):
        R = [r for r in rows if r["cls"] == c and r["eb"] == e]
        if not R: continue
        v = sorted(r["cc"] for r in R if r["cc"] not in (-9999.0,) and abs(r["cc"] - 0.12345) > 1e-6 and abs(r["cc"] - 0.5) > 1e-9)
        q = (lambda p: v[min(len(v) - 1, int(p * len(v)))]) if v else None
        print("| %s | %s | %d | %d | %d | %d | %s |" % (c, e, len(R), sum(r["cc"] < -9000 for r in R), sum(abs(r["cc"] - 0.12345) < 1e-6 for r in R),
              sum(abs(r["cc"] - 0.5) < 1e-9 for r in R), ("%d values: %.2f, %.2f, %.2f" % (len(v), q(0.16), q(0.5), q(0.84))) if len(v) >= 10 else "%d values" % len(v)))
print("\n## 2. PF muon criteria, off and on, by class and |eta|\n")
print("| class | abs(eta) | muons | TM2DCompatibilityTight off | on | TrackerTight off | on | GlobalTight off | on | PF muon off | on | gained | lost |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in ("prompt", "non-prompt", "no match"):
    for e in ("0-1.2", "1.2-1.52", "1.52-2.4", "above 2.4"):
        R = [r for r in rows if r["cls"] == c and r["eb"] == e]
        if not R: continue
        n = len(R); g = lambda side, k: sum(bool(r[side][k]) for r in R)
        print("| %s | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %d | %d |" % (c, e, n, cp(g("off", "TM2DT"), n), cp(g("on", "TM2DT"), n),
              cp(g("off", "trackerTight"), n), cp(g("on", "trackerTight"), n), cp(g("off", "globalTight"), n), cp(g("on", "globalTight"), n),
              cp(g("off", "pf_ref_ok"), n), cp(g("on", "pf_ref_ok"), n),
              sum(r["on"]["pf_ref_ok"] and not r["off"]["pf_ref_ok"] for r in R), sum(r["off"]["pf_ref_ok"] and not r["on"]["pf_ref_ok"] for r in R)))
print("\n## 3. Per event changes, MET and leading jet (|difference| above 1e-3 GeV), off against on\n")
I = "/ceph/users/yagil/muhlt/isotest-448f04e-vtxadd/tables"; O = "/ceph/users/yagil/muhlt/calocompat-%s/tables" % TAG
pf_ev = collections.defaultdict(bool)
for r in rows: pf_ev[(r["s"], r["on"].get("event", None))] |= (r["on"]["pf_ref_ok"] != r["off"]["pf_ref_ok"])
nev = nmet = 0; dmet = []
for f in sorted(glob.glob(I + "/*_M_met.csv")):
    b = f.split("/")[-1].replace("_M_met.csv", "")
    A = {(x["run"], x["lumi"], x["event"]): float(x["met"]) for x in csv.DictReader(open(f))}
    B = {(x["run"], x["lumi"], x["event"]): float(x["met"]) for x in csv.DictReader(open(O + "/%s_M_met.csv" % b))}
    for k in A:
        if k not in B: continue
        nev += 1; d = B[k] - A[k]
        if abs(d) > 1e-3: nmet += 1; dmet.append(d)
dmet.sort()
print("Events %d, MET changes in %s; differences (GeV) min %s, median %s, max %s.\n" % (nev, cp(nmet, nev),
      "%.1f" % dmet[0] if dmet else "-", "%.1f" % dmet[len(dmet) // 2] if dmet else "-", "%.1f" % dmet[-1] if dmet else "-"))
print("Jets, MET and taus against the generator: offon_%s.md (ana_studyB.py, R = off, M = on).\n" % TAG)
