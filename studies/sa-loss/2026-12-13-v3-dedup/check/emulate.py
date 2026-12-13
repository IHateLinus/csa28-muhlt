# Independent check (13 Dec 2026): Python re-implementation of the ghost cleaner described in the task
# (written from the release SAMuonCleaner logic and the option text), run on the cleaner inputs saved in the EDM
# file, compared with the EDM outputs of each variant. Also counts how often each stub-matching path fires.
# usage: python3 emulate.py <edm.pkl> <name>
import sys, math, pickle, collections

edm = pickle.load(open(sys.argv[1], "rb"))
name = sys.argv[2]
EQF = ("etaR", "phiR", "depth", "id", "c1", "c2", "q", "bx", "e1", "e2", "eq", "type")
VARS = {"sar120bzoff": (-1, -1, -1), "sar120bzd1": (0.001, -1, -1), "sar120bzd30": (0.03, -1, -1),
        "sar120bzd30e": (0.03, 0.01, 5.0)}
fires = collections.Counter()


def exact(s, t):
    return all(s[k] == t[k] for k in EQF)


def same_inter(s, t, par, pair):
    dphimax, detamax, dzmax = par
    if exact(s, t):
        fires[pair, "exact"] += 1
        return True
    if dphimax < 0:
        return False
    if any(s[k] != t[k] for k in ("type", "etaR", "phiR", "depth", "bx")):
        return False
    d = s["oc1"] - t["oc1"]
    if d > math.pi:
        d -= 2 * math.pi
    if d < -math.pi:
        d += 2 * math.pi
    if abs(d) > dphimax:
        return False
    de = abs(s["oe1"] - t["oe1"])
    if s["type"] == 1 and dzmax >= 0 and de > dzmax:
        return False
    if s["type"] == 0 and detamax >= 0 and de > detamax:
        return False
    fires[pair, "chamber, |dphi|=0" if d == 0 else "chamber, 0<|dphi|<=%.3g" % dphimax] += 1
    return True


def clean_intra(mus, minstubs=2):
    out = []
    for i, m in enumerate(mus):
        st = list(m["stubs"])
        for j, o in enumerate(mus):
            if i == j:
                continue
            keep = not (m["qual"] < o["qual"])
            if keep:
                continue
            st = [s for s in st if not any(exact(s, t) for t in o["stubs"])]
        if len(st) >= minstubs:
            out.append(dict(m, stubs=st))
    return out


def clean_inter(src, others, par, pair, minstubs):
    out = []
    for m in src:
        st = list(m["stubs"])
        for o in others:
            st = [s for s in st if not any(same_inter(s, t, par, pair) for t in o["stubs"])]
        if len(st) >= minstubs:
            out.append(dict(m, stubs=st))
    return out


def sort(lst):
    null = dict(pt=0.0, stubs=[], null=True)
    lst = list(lst) + [null] * max(0, 32 - len(lst))

    def sw(i, j):
        if not (int(lst[i]["pt"]) > int(lst[j]["pt"])):
            lst[i], lst[j] = lst[j], lst[i]
    for _ in range(16):
        for i in range(0, 32, 2):
            sw(i, i + 1)
        for i in range(1, 31, 2):
            sw(i, i + 1)
    out = []
    for m in lst:
        if m["stubs"] and len(out) < 12:
            out.append(m)
    return out


def ghost(inp, par):
    b = [m for m in inp if m["tf"] == 0]
    op = [m for m in inp if m["tf"] == 2]
    on = [m for m in inp if m["tf"] == 1]
    ep = [m for m in inp if m["tf"] == 4]
    en = [m for m in inp if m["tf"] == 3]
    o = sort(clean_intra(op) + clean_intra(on))
    e = sort(clean_intra(ep) + clean_intra(en))
    out = list(e) + clean_inter(o, e, par, "OMTF<-EMTF", 2) + clean_inter(b, o, par, "BMTF<-OMTF", 2)
    return sort(out)


def sig(mus, shift):
    return sorted((m["tf"], m["hwpt"], round(m["eta"], 6), round(m["phi"], 6),
                   (m["qual"] >> 4) if (shift and m["tf"] == 0) else m["qual"],
                   tuple((s["prod"], s["key"]) for s in m["stubs"])) for m in mus)


for v, par in VARS.items():
    fires.clear()
    nbad = 0
    nbad_order = 0
    for r in edm:
        inp = r["col"]["l1tKMTFMuonsGmt"] + r["col"]["fwdr120bz"]
        em = ghost(inp, par)
        if sig(em, True) != sig(r["col"][v], False):
            nbad += 1
            if nbad <= 3:
                print("  MISMATCH", v, r["id"], "\n    emul", sig(em, True), "\n    edm ", sig(r["col"][v], False))
        if [(m["tf"], m["hwpt"]) for m in em] != [(m["tf"], m["hwpt"]) for m in r["col"][v]]:
            nbad_order += 1
    print("%s %-13s emulation vs EDM output: events with different SA content %d, different order %d, of %d | stub removals by path: %s"
          % (name, v, nbad, nbad_order, len(edm), dict(sorted(fires.items()))))
