"""Independent recomputation of the L1 barrel stub test v2 (stored, a, b tkmu collections).
Reads only the *_tkmu.csv and *_gen.csv tables. Python 3.6, numpy, scipy. No pandas.
Usage: python3 recompute.py <data_dir> <out_dir>
"""
import csv, math, os, sys
from collections import defaultdict, Counter
import numpy as np
from scipy.stats import beta

DATA, OUT = sys.argv[1], sys.argv[2]
SAMPLES = ["BsToMuMu-f1-100", "BsToMuMu-f2-100", "MinBias-f1-100", "MinBias-f2-100"]
COLLS = ["stored", "a", "b"]
DR = 0.025
REGIONS = ["barrel", "overlap", "endcap", "beyond2.4"]
PTBINS = [(0, 2), (2, 3), (3, 4), (4, 5), (5, 10), (10, 1e9)]
PTLAB = ["<2", "2-3", "3-4", "4-5", "5-10", ">10"]


def region(eta):
    a = abs(eta)
    if a < 0.83:
        return "barrel"
    if a < 1.24:
        return "overlap"
    if a < 2.4:
        return "endcap"
    return "beyond2.4"


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d <= -math.pi:
        d += 2 * math.pi
    return d


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def cp(k, n, cl=0.6827):
    if n == 0:
        return (float("nan"), float("nan"))
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def eff(k, n):
    if n == 0:
        return "%d/%d  n/a" % (k, n)
    lo, hi = cp(k, n)
    return "%d/%d = %.3f [%.3f, %.3f]" % (k, n, k / n, lo, hi)


def read(path):
    with open(path) as f:
        r = csv.reader(f)
        hdr = next(r)
        rows = [row for row in r]
    return hdr, rows


log = open(os.path.join(OUT, "recompute_output.txt"), "w")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    log.write(s + "\n")


data = {}
for s in SAMPLES:
    th, tr = read(os.path.join(DATA, s, s + "_tkmu.csv"))
    gh, gr = read(os.path.join(DATA, s, s + "_gen.csv"))
    data[s] = (th, tr, gh, gr)
    P("%s: tkmu rows %d, gen rows %d" % (s, len(tr), len(gr)))
    P("  tkmu columns:", ",".join(th))
    P("  gen columns:", ",".join(gh))

# ---------------- 1. a vs stored, b vs stored ----------------
P("\n=== 1. Collection identity ===")
for s in SAMPLES:
    th, tr, gh, gr = data[s]
    ic = th.index("coll")
    other = [i for i in range(len(th)) if i != th.index("coll")]
    by = defaultdict(list)
    for row in tr:
        by[row[ic]].append(tuple(row[i] for i in other))
    P("%s: rows per coll %s" % (s, dict(Counter(row[ic] for row in tr))))
    st, a, b = by["stored"], by["a"], by["b"]
    P("  a == stored (ordered, all columns except coll, as strings): %s" % (a == st))
    P("  a == stored (as multisets): %s" % (Counter(a) == Counter(st)))
    # per-event counts
    key = lambda t: t[:3]
    ce = {c: Counter(key(t) for t in by[c]) for c in COLLS}
    evs = set().union(*[set(ce[c]) for c in COLLS])
    nmore = sum(1 for e in evs if ce["b"][e] > ce["a"][e])
    nless = sum(1 for e in evs if ce["b"][e] < ce["a"][e])
    nsame = sum(1 for e in evs if ce["b"][e] == ce["a"][e])
    P("  b vs a: total %d vs %d; events (with any tkmu) where b has more %d, fewer %d, same count %d" % (len(b), len(a), nmore, nless, nsame))
    sa, sb = Counter(a), Counter(b)
    # compare ignoring idx column (index 3 in other: run,lumi,evt,idx,...)
    noidx = lambda t: t[:3] + t[4:]
    na, nb = Counter(noidx(t) for t in a), Counter(noidx(t) for t in b)
    common = sum((na & nb).values())
    P("  b rows identical to an a row (all columns except coll and idx): %d; b-only %d; a-only %d" % (common, len(b) - common, len(a) - common))
    # kinematics-only comparison
    ik = [th.index(c) for c in ("run", "lumi", "evt", "pt", "eta", "phi", "charge")]
    ka = Counter(tuple(row[i] for i in ik) for row in tr if row[ic] == "a")
    kb = Counter(tuple(row[i] for i in ik) for row in tr if row[ic] == "b")
    ck = sum((ka & kb).values())
    P("  b rows with same (evt,pt,eta,phi,charge) as an a row: %d; b-only %d; a-only %d" % (ck, len(b) - ck, len(a) - ck))
    # which columns differ in those kinematic-matching rows
    if ck:
        ia = defaultdict(list)
        for row in tr:
            if row[ic] == "a":
                ia[tuple(row[i] for i in ik)].append(row)
        diffcols = Counter()
        for row in tr:
            if row[ic] == "b":
                k = tuple(row[i] for i in ik)
                if ia.get(k):
                    ra = ia[k][0]
                    for j, c in enumerate(th):
                        if c not in ("coll", "idx") and ra[j] != row[j]:
                            diffcols[c] += 1
        P("  in kinematically identical a/b pairs, columns that differ (count of pairs):", dict(diffcols))
    # b-only rows by region
    bonly = kb - ka
    aonly = ka - kb
    P("  b-only rows by |eta| region:", dict(Counter(region(float(k[4])) for k in bonly.elements())))
    P("  a-only rows by |eta| region:", dict(Counter(region(float(k[4])) for k in aonly.elements())))

# ---------------- build objects ----------------
def objs(s):
    th, tr, gh, gr = data[s]
    I = {c: th.index(c) for c in th}
    J = {c: gh.index(c) for c in gh}
    tk = defaultdict(lambda: defaultdict(list))  # evt -> coll -> list
    for row in tr:
        e = (s, row[I["run"]], row[I["lumi"]], row[I["evt"]])
        tk[e][row[I["coll"]]].append(dict(pt=float(row[I["pt"]]), eta=float(row[I["eta"]]), phi=float(row[I["phi"]]), q=int(float(row[I["charge"]]))))
    gen = defaultdict(list)
    genev = set()
    for row in gr:
        e = (s, row[J["run"]], row[J["lumi"]], row[J["evt"]])
        genev.add(e)
        pid = int(row[J["pdgId"]])
        if abs(pid) == 13:
            gen[e].append(dict(pt=float(row[J["pt"]]), eta=float(row[J["eta"]]), phi=float(row[J["phi"]]), q=-int(np.sign(pid))))
    return tk, gen, genev


O = {s: objs(s) for s in SAMPLES}

# ---------------- 2/3. efficiency and charge ----------------
P("\n=== 2. BsToMuMu f1+f2: found k/n per region ===")
truth = []  # (region, pt, {coll: (found, chargeok)})
for s in ["BsToMuMu-f1-100", "BsToMuMu-f2-100"]:
    tk, gen, genev = O[s]
    for e, mus in gen.items():
        for m in mus:
            res = {}
            for c in COLLS:
                best = None
                for t in tk.get(e, {}).get(c, []):
                    d = dr(m["eta"], m["phi"], t["eta"], t["phi"])
                    if d < DR and (best is None or d < best[0]):
                        best = (d, t)
                res[c] = (best is not None, best is not None and best[1]["q"] == m["q"])
            truth.append((region(m["eta"]), m["pt"], res, s))
P("truth muons total: %d" % len(truth))
rows = []
for reg in REGIONS:
    sel = [t for t in truth if t[0] == reg]
    line = "%-10s" % reg
    for c in COLLS:
        k = sum(t[2][c][0] for t in sel)
        line += "  %s: %s" % (c, eff(k, len(sel)))
        rows.append(("eff_region", reg, c, k, len(sel)))
    P(line)
P("\nBarrel by truth pT")
for (lo, hi), lab in zip(PTBINS, PTLAB):
    sel = [t for t in truth if t[0] == "barrel" and lo <= t[1] < hi]
    line = "pT %-5s" % lab
    for c in COLLS:
        k = sum(t[2][c][0] for t in sel)
        line += "  %s: %s" % (c, eff(k, len(sel)))
        rows.append(("eff_barrel_pt", lab, c, k, len(sel)))
    P(line)
P("\nFound by only one of a and b, per region (and barrel pT)")
for reg in REGIONS:
    sel = [t for t in truth if t[0] == reg]
    ao = [t for t in sel if t[2]["a"][0] and not t[2]["b"][0]]
    bo = [t for t in sel if t[2]["b"][0] and not t[2]["a"][0]]
    P("%-10s a-only %d, b-only %d   a-only pT %s   b-only pT %s" % (reg, len(ao), len(bo), [round(t[1], 2) for t in ao], [round(t[1], 2) for t in bo]))
    rows.append(("only", reg, "a_only", len(ao), len(sel)))
    rows.append(("only", reg, "b_only", len(bo), len(sel)))
P("found by stored but not a, or a but not stored: %d" % sum(1 for t in truth if t[2]["stored"][0] != t[2]["a"][0]))

P("\n=== 3. Charge of nearest matched tkmu equals truth charge ===")
for reg in REGIONS:
    sel = [t for t in truth if t[0] == reg]
    line = "%-10s" % reg
    for c in COLLS:
        f = [t for t in sel if t[2][c][0]]
        k = sum(t[2][c][1] for t in f)
        line += "  %s: %s" % (c, eff(k, len(f)))
        rows.append(("charge", reg, c, k, len(f)))
    P(line)
for c in COLLS:
    f = [t for t in truth if t[2][c][0]]
    k = sum(t[2][c][1] for t in f)
    P("all regions %s: %s" % (c, eff(k, len(f))))

# ---------------- 4. fakes ----------------
P("\n=== 4. Fakes per event ===")
rng = np.random.RandomState(12345)
NB = 2000
for s in SAMPLES:
    tk, gen, genev = O[s]
    tkev = set(tk)
    allev = sorted(genev | tkev)
    P("\n%s: distinct events in gen file %d; distinct events with any tkmu %d; union %d; tkmu events not in gen %d" % (s, len(genev), len(tkev), len(allev), len(tkev - genev)))
    # per-event fake counts
    cnt = {c: {r: np.zeros(len(allev)) for r in REGIONS + ["total"]} for c in ["a", "b"]}
    for i, e in enumerate(allev):
        for c in ["a", "b"]:
            for t in tk.get(e, {}).get(c, []):
                if not any(dr(m["eta"], m["phi"], t["eta"], t["phi"]) < DR for m in gen.get(e, [])):
                    cnt[c][region(t["eta"])][i] += 1
                    cnt[c]["total"][i] += 1
    idx = rng.randint(0, len(allev), size=(NB, len(allev)))
    for norm_name, N in [("N=gen events (given definition)", len(genev)), ("N=union of gen and tkmu events", len(allev))]:
        P("  normalisation %s = %d" % (norm_name, N))
    P("  %-10s %8s %8s | %-34s | %-34s | %-34s" % ("region", "fakes a", "fakes b", "a per event [68% boot], N=union", "b per event [68% boot], N=union", "b-a per event [68% paired boot]"))
    for r in REGIONS + ["total"]:
        A, B = cnt["a"][r], cnt["b"][r]
        n = len(allev)
        ba, bb = A[idx].sum(1) / n, B[idx].sum(1) / n
        bd = bb - ba
        f = lambda v, x: "%.3f [%.3f, %.3f]" % (v, np.percentile(x, 16), np.percentile(x, 84))
        P("  %-10s %8d %8d | %-34s | %-34s | %-34s" % (r, A.sum(), B.sum(), f(A.sum() / n, ba), f(B.sum() / n, bb), f((B.sum() - A.sum()) / n, bd)))
        P("  %-10s  per gen-event (N=%d): a %.3f  b %.3f  b-a %.3f" % ("", len(genev), A.sum() / max(len(genev), 1), B.sum() / max(len(genev), 1), (B.sum() - A.sum()) / max(len(genev), 1)))
        rows.append(("fakes", s + ":" + r, "a", int(A.sum()), len(allev)))
        rows.append(("fakes", s + ":" + r, "b", int(B.sum()), len(allev)))

# ---------------- 5. oddities ----------------
P("\n=== 5. Checks ===")
for s in SAMPLES:
    th, tr, gh, gr = data[s]
    I = {c: th.index(c) for c in th}
    J = {c: gh.index(c) for c in gh}
    P(s, "gen pdgId counts:", dict(Counter(row[J["pdgId"]] for row in gr)))
    P("  gen rows with |eta|>2.4: %d; gen pT min %.3f max %.3f" % (sum(abs(float(r[J["eta"]])) > 2.4 for r in gr), min(float(r[J["pt"]]) for r in gr), max(float(r[J["pt"]]) for r in gr)))
    dup = Counter((r[I["run"]], r[I["lumi"]], r[I["evt"]], r[I["coll"]], r[I["idx"]]) for r in tr)
    P("  duplicate (evt,coll,idx) in tkmu: %d" % sum(v > 1 for v in dup.values()))
    P("  tkmu charge values:", dict(Counter(r[I["charge"]] for r in tr)), " hwCharge:", dict(Counter(r[I["hwCharge"]] for r in tr)))
    P("  charge vs hwCharge pairs:", dict(Counter((r[I["charge"]], r[I["hwCharge"]]) for r in tr)))
    P("  tkmu pT min %.3f; |eta| max %.3f; |phi| max %.4f" % (min(float(r[I["pt"]]) for r in tr), max(abs(float(r[I["eta"]])) for r in tr), max(abs(float(r[I["phi"]])) for r in tr)))
    for c in COLLS:
        sub = [r for r in tr if r[I["coll"]] == c]
        P("  %s: nStations %s; nMatches %s; hwQual %s" % (c, dict(sorted(Counter(r[I["nStations"]] for r in sub).items())), dict(sorted(Counter(r[I["nMatches"]] for r in sub).items())), dict(sorted(Counter(r[I["hwQual"]] for r in sub).items()))))
        P("     stub_types top: %s" % Counter(r[I["stub_types"]] for r in sub).most_common(8))
        P("     stub_layers top: %s" % Counter(r[I["stub_layers"]] for r in sub).most_common(8))
        P("     rows by region: %s" % dict(Counter(region(float(r[I["eta"]])) for r in sub)))
    # gen events: idx order, duplicated muons
    gd = Counter((r[J["run"]], r[J["lumi"]], r[J["evt"]], r[J["idx"]]) for r in gr)
    P("  duplicate gen (evt,idx): %d" % sum(v > 1 for v in gd.values()))
    P("  gen muons per event:", dict(Counter(Counter((r[J["run"]], r[J["lumi"]], r[J["evt"]]) for r in gr).values())))
# two truth muons within dR<0.025 of one tkmu, and one tkmu matched to two truth
for s in ["BsToMuMu-f1-100", "BsToMuMu-f2-100"]:
    tk, gen, genev = O[s]
    close = 0
    for e, mus in gen.items():
        for i in range(len(mus)):
            for j in range(i + 1, len(mus)):
                if dr(mus[i]["eta"], mus[i]["phi"], mus[j]["eta"], mus[j]["phi"]) < 2 * DR:
                    close += 1
    P(s, "truth muon pairs closer than 0.05 in one event: %d" % close)
# overlap of event ids between files
evsets = {s: set(k[1:] for k in O[s][2]) | set(k[1:] for k in O[s][0]) for s in SAMPLES}
P("event-id overlap f1/f2 Bs: %d; MinBias: %d" % (len(evsets["BsToMuMu-f1-100"] & evsets["BsToMuMu-f2-100"]), len(evsets["MinBias-f1-100"] & evsets["MinBias-f2-100"])))

with open(os.path.join(OUT, "recompute_table.csv"), "w") as f:
    w = csv.writer(f)
    w.writerow(["quantity", "bin", "coll", "k", "n"])
    w.writerows(rows)
P("\nwrote", os.path.join(OUT, "recompute_table.csv"))
log.close()
