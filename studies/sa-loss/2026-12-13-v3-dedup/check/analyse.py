# Independent check (13 Dec 2026): efficiency, duplicates, unmatched SA, lost/gained muons and stub sharing.
# usage: python3 analyse.py <truth.pkl> <edm.pkl> <sample-name> <out-prefix>
import sys, math, pickle, json, collections, itertools

truthf, edmf, name, outp = sys.argv[1:5]
truth = pickle.load(open(truthf, "rb"))
edm = pickle.load(open(edmf, "rb"))
VARS = ["sar120bz", "sar120bzoff", "sar120bzd1", "sar120bzd30", "sar120bzd30e"]
POS = ["csc2", "dt2", "csc1", "dt1"]
TFN = {0: "BMTF", 1: "OMTF", 2: "OMTF", 3: "EMTF", 4: "EMTF"}


def dphi(a, b):
    d = a - b
    while d > math.pi:
        d -= 2 * math.pi
    while d < -math.pi:
        d += 2 * math.pi
    return d


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def has(p):
    return p[0] > -998 and p[1] > -998


def region(aeta):
    if aeta < 0.83:
        return "barrel"
    if aeta < 1.24:
        return "overlap"
    return "endcap"


def cp(k, n, cl=0.6827):
    # Clopper-Pearson interval via bisection on the binomial cdf (no scipy needed)
    if n == 0:
        return (0.0, 1.0)
    a = (1 - cl) / 2

    def cdf(k, n, p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))

    def bis(g):  # g increasing in p, find g(p)=0
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if g(mid) < 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    low = 0.0 if k == 0 else bis(lambda p: (1 - cdf(k - 1, n, p)) - a)
    up = 1.0 if k == n else bis(lambda p: a - cdf(k, n, p))
    return (low, up)


out = []


def P(*x):
    s = " ".join(str(y) for y in x)
    print(s)
    out.append(s)


ids_edm = [r["id"] for r in edm]
P("=== sample", name, "| EDM events", len(edm), "| truth events", len(truth),
  "| EDM events with truth", sum(1 for i in ids_edm if i in truth), "| distinct EDM ids", len(set(ids_edm)))
for r in edm:
    for v in VARS + ["l1tKMTFMuonsGmt", "fwdr120bz"]:
        if r["col"].get(v) is None:
            P("WARNING missing collection", v, r["id"])

# ---- truth muons
muons = []  # (evid, index, tp, ref, region)
nnoref = collections.Counter()
nall = collections.Counter()
for r in edm:
    if r["id"] not in truth:
        continue
    for i, tp in enumerate(truth[r["id"]]["tps"]):
        if math.hypot(tp["vx"], tp["vy"]) >= 1.0 or tp["pt"] <= 2 or abs(tp["eta"]) >= 2.4:
            continue
        reg = region(abs(tp["eta"]))
        nall[reg] += 1
        ref = next((tp[p] for p in POS if has(tp[p])), None)
        if ref is None:
            nnoref[reg] += 1
            continue
        muons.append((r["id"], i, tp, ref, reg))
REGS = ["barrel", "overlap", "endcap"]
P("truth muons (prompt, pT>2, |eta|<2.4):", dict(nall), "total", sum(nall.values()),
  "| without any station position:", dict(nnoref), "total", sum(nnoref.values()))
P("N below = muons with a reference position:", {g: sum(1 for m in muons if m[4] == g) for g in REGS}, "total", len(muons))

evmap = {r["id"]: r for r in edm}

# ---- per-variant results
found = {}
dup = {}
for v in VARS:
    fd, dd = {}, {}
    for (eid, i, tp, ref, reg) in muons:
        sas = evmap[eid]["col"][v]
        n = sum(1 for m in sas if dr(m["eta"], m["phi"], ref[0], ref[1]) < 0.1)
        fd[(eid, i)] = n >= 1
        dd[(eid, i)] = n >= 2
    found[v], dup[v] = fd, dd

P("")
P("-- efficiency and duplicates (found = SA within dR<0.1 of reference; duplicate = found with >=2 SA within dR<0.1)")
P("   68% Clopper-Pearson intervals in brackets")
for v in VARS:
    line = ["%-13s" % v]
    nf = sum(found[v].values())
    lo, hi = cp(nf, len(muons))
    line.append("found %d/%d = %.4f [%.4f,%.4f]" % (nf, len(muons), nf / max(1, len(muons)), lo, hi))
    for g in REGS:
        keys = [(m[0], m[1]) for m in muons if m[4] == g]
        f = sum(found[v][k] for k in keys)
        d = sum(dup[v][k] for k in keys)
        line.append("%s found %d/%d dup %d/%d" % (g, f, len(keys), d, f))
    P(" | ".join(line))

# ---- SA counts and unmatched
P("")
P("-- SA counts and unmatched SA (no truth TP with pT>=0.5, any vertex, with any station position within dR<0.3)")
nev = sum(1 for r in edm if r["id"] in truth)
P("   events used", nev)
unm_rows = {}
for v in VARS:
    cnt = collections.Counter()
    unm = collections.Counter()
    for r in edm:
        if r["id"] not in truth:
            continue
        tps = [tp for tp in truth[r["id"]]["tps"] if tp["pt"] >= 0.5]
        for m in r["col"][v]:
            t = TFN[m["tf"]]
            cnt[t] += 1
            ok = any(has(tp[p]) and dr(m["eta"], m["phi"], tp[p][0], tp[p][1]) < 0.3 for tp in tps for p in POS)
            if not ok:
                unm[t] += 1
    tot = sum(cnt.values())
    tu = sum(unm.values())
    unm_rows[v] = (cnt, unm)
    P("%-13s SA total %d (B %d O %d E %d) | unmatched total %d = %.3f/ev | B %d (%.3f/ev) O %d (%.3f/ev) E %d (%.3f/ev)" % (
        v, tot, cnt["BMTF"], cnt["OMTF"], cnt["EMTF"], tu, tu / nev, unm["BMTF"], unm["BMTF"] / nev,
        unm["OMTF"], unm["OMTF"] / nev, unm["EMTF"], unm["EMTF"] / nev))

# ---- do variants differ at all (event by event, full SA content incl. stubs)
P("")
P("-- identity of SA collections between variants (events where the collection differs, compared as sorted lists of (tf,hwpt,eta,phi,qual,stub keys))")


def sig(mus):
    return sorted((m["tf"], m["hwpt"], round(m["eta"], 6), round(m["phi"], 6), m["qual"],
                   tuple((s["prod"], s["key"]) for s in m["stubs"])) for m in mus)


for a, b in itertools.combinations(VARS, 2):
    nd = sum(1 for r in edm if sig(r["col"][a]) != sig(r["col"][b]))
    nd_ns = sum(1 for r in edm if [x[:5] for x in sig(r["col"][a])] != [x[:5] for x in sig(r["col"][b])])
    P("%-13s vs %-13s: events differing %d (ignoring stubs: %d) of %d" % (a, b, nd, nd_ns, len(edm)))

# ---- lost / gained vs off
P("")
P("-- truth muons lost or gained relative to sar120bzoff (found status), and duplicate status changes")
for v in ["sar120bz", "sar120bzd1", "sar120bzd30", "sar120bzd30e"]:
    lost = [m for m in muons if found["sar120bzoff"][(m[0], m[1])] and not found[v][(m[0], m[1])]]
    gained = [m for m in muons if not found["sar120bzoff"][(m[0], m[1])] and found[v][(m[0], m[1])]]
    dlost = [m for m in muons if dup["sar120bzoff"][(m[0], m[1])] and not dup[v][(m[0], m[1])]]
    dgain = [m for m in muons if not dup["sar120bzoff"][(m[0], m[1])] and dup[v][(m[0], m[1])]]
    P("%s: lost %d gained %d | duplicates removed %d added %d" % (v, len(lost), len(gained), len(dlost), len(dgain)))
    for tag, L in (("LOST", lost), ("GAINED", gained), ("DUP-REMOVED", dlost), ("DUP-ADDED", dgain)):
        for (eid, i, tp, ref, reg) in L:
            P("   %s run:lumi:evt %d:%d:%d tp#%d %s pT %.2f eta %.3f phi %.3f" % (tag, eid[0], eid[1], eid[2], i, reg, tp["pt"], tp["eta"], tp["phi"]))

# ---- stub sharing between candidates of different TFs matched to the same truth muon
P("")
P("-- stub sharing: pairs of SA candidates from two different track finders, both within dR<0.1 of the same truth muon reference")


def exact(s, t):
    return all(s[k] == t[k] for k in ("etaR", "phiR", "depth", "id", "c1", "c2", "q", "bx", "e1", "e2", "eq", "type"))


def chamber(s, t):
    return all(s[k] == t[k] for k in ("type", "etaR", "phiR", "depth"))


rows = []
for col in ["inputs", "sar120bzoff", "sar120bzd30"]:
    stat = collections.defaultdict(collections.Counter)
    dphis = collections.defaultdict(list)
    for (eid, i, tp, ref, reg) in muons:
        r = evmap[eid]
        sas = (r["col"]["l1tKMTFMuonsGmt"] + r["col"]["fwdr120bz"]) if col == "inputs" else r["col"][col]
        ms = [m for m in sas if dr(m["eta"], m["phi"], ref[0], ref[1]) < 0.1]
        for a, b in itertools.combinations(ms, 2):
            ta, tb = TFN[a["tf"]], TFN[b["tf"]]
            if ta == tb:
                continue
            pk = "-".join(sorted([ta, tb]))
            st = stat[pk]
            st["pairs"] += 1
            ex = any(exact(s, t) for s in a["stubs"] for t in b["stubs"])
            sameref = any(s["prod"] == t["prod"] and s["key"] == t["key"] for s in a["stubs"] for t in b["stubs"])
            ch = [(s, t) for s in a["stubs"] for t in b["stubs"] if chamber(s, t)]
            st["exact-equal stub"] += ex
            st["same stub ref"] += sameref
            st["same chamber"] += bool(ch)
            st["same chamber and bx"] += any(s["bx"] == t["bx"] for s, t in ch)
            st["same chamber, no exact-equal"] += bool(ch) and not ex
            if ch:
                md = min(abs(dphi(s["oc1"], t["oc1"])) for s, t in ch if True)
                dphis[pk].append(md)
                # same-chamber pairs that are not exactly equal: smallest |dphi| among those
                ne = [abs(dphi(s["oc1"], t["oc1"])) for s, t in ch if not exact(s, t)]
                if ne:
                    m2 = min(ne)
                    st["non-equal same-chamber stub pair present"] += 1
                    st["  of which min|dphi|==0"] += m2 == 0
                    st["  of which 0<min|dphi|<=0.001"] += 0 < m2 <= 0.001
                    st["  of which 0.001<min|dphi|<=0.03"] += 0.001 < m2 <= 0.03
                    st["  of which min|dphi|>0.03"] += m2 > 0.03
                    dphis[pk + " non-equal"].append(m2)
            st["pairs in " + reg] += 1
    P(" collection:", col, "(inputs = l1tKMTFMuonsGmt:prompt + fwdr120bz:prompt, before the ghost cleaner)" if col == "inputs" else "")
    for pk in sorted(stat):
        P("   %s: %s" % (pk, dict(stat[pk])))
        for key in (pk, pk + " non-equal"):
            if dphis.get(key):
                L = sorted(dphis[key])
                P("     min|dphi(offline_coord1)| %s values (n=%d): %s" % (
                    "same-chamber" if key == pk else "same-chamber non-equal", len(L), ", ".join("%.5f" % x for x in L[:60]) + (" ..." if len(L) > 60 else "")))

open(outp + ".txt", "w").write("\n".join(out) + "\n")
