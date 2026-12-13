#!/usr/bin/env python3
# Independent recomputation (check-bypass2): efficiency, duplicates, unmatched SA muons per variant.
# Usage: python3 analyse.py <sample> <sa_prefix> <truth1.root> [truth2.root ...]
# Reads <sa_prefix>-events.csv and <sa_prefix>-sa.csv (from dump_sa.py) and the probe/t truth trees.
import sys, math, csv
from collections import defaultdict
import numpy as np
import uproot
from scipy.stats import beta

VARS = ["rel", "r0", "r120", "bz", "om0", "r120bz", "r0bz"]
ALL = ["hlt", "saloss"] + VARS
STATIONS_REF = ["csc2", "dt2", "csc1", "dt1"]  # order for reference position
TFNAME = {0: "barrel", 1: "overlap", 2: "overlap", 3: "endcap", 4: "endcap"}  # l1t::tftype bmtf, omtf_neg/pos, emtf_neg/pos


def cp(k, n, cl=0.6827):
    """Clopper-Pearson central interval."""
    if n == 0:
        return (float("nan"), float("nan"))
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def fr(k, n):
    if n == 0:
        return "%d/%d" % (k, n)
    lo, hi = cp(k, n)
    return "%d/%d=%.3f[%.3f,%.3f]" % (k, n, k / n, lo, hi)


def dphi(a, b):
    d = a - b
    return (d + math.pi) % (2 * math.pi) - math.pi


def dr(e1, p1, e2, p2):
    return math.hypot(e1 - e2, dphi(p1, p2))


def region(aeta):
    if aeta < 0.83:
        return "barrel"
    if aeta < 1.24:
        return "overlap"
    if aeta < 2.4:
        return "endcap"
    return None


EC_BINS = [(1.24, 1.6), (1.6, 2.0), (2.0, 2.2), (2.2, 2.4)]
OV_BINS = [(0.83, 0.9), (0.9, 1.0), (1.0, 1.1), (1.1, 1.24)]


def binlab(aeta, bins):
    for lo, hi in bins:
        if lo <= aeta < hi:
            return "%.2f-%.2f" % (lo, hi)
    return None


sample, pre, truths = sys.argv[1], sys.argv[2], sys.argv[3:]

# --- EDM events and SA muons
edm_events = []
for row in csv.DictReader(open(pre + "-events.csv")):
    edm_events.append((int(row["run"]), int(row["lumi"]), int(row["evt"])))
sa = defaultdict(lambda: defaultdict(list))  # key -> coll -> list of dict
for row in csv.DictReader(open(pre + "-sa.csv")):
    k = (int(row["run"]), int(row["lumi"]), int(row["evt"]))
    sa[k][row["coll"]].append(dict(pt=float(row["pt"]), eta=float(row["eta"]), phi=float(row["phi"]),
                                   tf=int(row["tf"]), hwPt=int(row["hwPt"]), hwEta=int(row["hwEta"]),
                                   hwPhi=int(row["hwPhi"]), hwQual=int(row["hwQual"]), nstub=int(row["nstub"])))

# --- truth
cols = ["run", "lumi", "evt", "tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy"] + \
       ["tp_%s_%s" % (s, c) for s in STATIONS_REF for c in ("eta", "phi")]
truth = {}
ndup_truth = 0
for fn in truths:
    t = uproot.open(fn)["probe/t"]
    arr = t.arrays(cols, library="np")
    for i in range(len(arr["run"])):
        k = (int(arr["run"][i]), int(arr["lumi"][i]), int(arr["evt"][i]))
        if k in truth:
            ndup_truth += 1
        truth[k] = {c: np.asarray(arr[c][i]) for c in cols[3:]}

edm_set = set(edm_events)
print("=== sample %s" % sample)
print("EDM events %d (unique %d); truth events %d (duplicate keys %d); matched %d; EDM without truth %d; truth without EDM %d"
      % (len(edm_events), len(edm_set), len(truth), ndup_truth, len(edm_set & set(truth)), len(edm_set - set(truth)),
         len(set(truth) - edm_set)))
events = [k for k in edm_events if k in truth]

# --- efficiency and duplicates
N = defaultdict(int)  # (bin) -> n truth
F = defaultdict(int)  # (coll, bin) -> found
DUP = defaultdict(int)  # (coll, region) -> duplicates
nexcl = defaultdict(int)
nprompt_total = 0
evtable = []  # event-level rel vs hlt
for k in events:
    tr = truth[k]
    n = len(tr["tp_pt"])
    for i in range(n):
        if not (math.hypot(tr["tp_vx"][i], tr["tp_vy"][i]) < 1.0 and tr["tp_pt"][i] > 2.0):
            continue
        aeta = abs(tr["tp_eta"][i])
        reg = region(aeta)
        if reg is None:
            continue
        nprompt_total += 1
        ref = None
        for s in STATIONS_REF:
            e, p = tr["tp_%s_eta" % s][i], tr["tp_%s_phi" % s][i]
            if e > -998 and p > -998:
                ref = (e, p)
                break
        if ref is None:
            nexcl[reg] += 1
            continue
        bins = [reg]
        if reg == "endcap":
            bins.append("ec " + binlab(aeta, EC_BINS))
        if reg == "overlap":
            bins.append("ov " + binlab(aeta, OV_BINS))
        for b in bins:
            N[b] += 1
        for c in ALL:
            nm = sum(1 for m in sa[k][c] if dr(m["eta"], m["phi"], ref[0], ref[1]) < 0.1)
            if nm >= 1:
                for b in bins:
                    F[(c, b)] += 1
            if nm >= 2:
                DUP[(c, reg)] += 1

print("prompt truth muons pT>2 |eta|<2.4: %d; excluded (no station position) barrel %d overlap %d endcap %d"
      % (nprompt_total, nexcl["barrel"], nexcl["overlap"], nexcl["endcap"]))
binorder = ["barrel", "overlap"] + ["ov %.2f-%.2f" % b for b in OV_BINS] + ["endcap"] + ["ec %.2f-%.2f" % b for b in EC_BINS]
print("-- found/N (68%% Clopper-Pearson)")
print("%-16s %s" % ("bin", "  ".join("%-28s" % c for c in ALL)))
for b in binorder:
    print("%-16s %s" % (b, "  ".join("%-28s" % fr(F[(c, b)], N[b]) for c in ALL)))
print("-- duplicates (truth muons with >=2 SA within dR<0.1) / N")
for reg in ["barrel", "overlap", "endcap"]:
    print("%-16s %s" % (reg, "  ".join("%-28s" % fr(DUP[(c, reg)], N[reg]) for c in ALL)))

# --- unmatched SA muons
nev = len(events)
U = defaultdict(int)
UEC20 = defaultdict(int)
NSA = defaultdict(int)
for k in events:
    tr = truth[k]
    pos = []
    for i in range(len(tr["tp_pt"])):
        if tr["tp_pt"][i] < 0.5:
            continue
        for s in STATIONS_REF:
            e, p = tr["tp_%s_eta" % s][i], tr["tp_%s_phi" % s][i]
            if e > -998 and p > -998:
                pos.append((e, p))
    for c in ALL:
        for m in sa[k][c]:
            tfr = TFNAME[m["tf"]]
            NSA[(c, tfr)] += 1
            if any(dr(m["eta"], m["phi"], e, p) < 0.3 for e, p in pos):
                continue
            U[(c, tfr)] += 1
            U[(c, "total")] += 1
            if tfr == "endcap" and m["pt"] > 20:
                UEC20[c] += 1
print("-- SA muons and unmatched SA muons (no truth muon pT>=0.5, any vertex, with a station position within dR<0.3); events %d" % nev)
print("%-22s %s" % ("", "  ".join("%-16s" % c for c in ALL)))
for tfr in ["barrel", "overlap", "endcap"]:
    print("%-22s %s" % ("all SA " + tfr, "  ".join("%-16d" % NSA[(c, tfr)] for c in ALL)))
for tfr in ["total", "barrel", "overlap", "endcap"]:
    print("%-22s %s" % ("unmatched " + tfr, "  ".join("%-16s" % ("%d (%.3f/ev)" % (U[(c, tfr)], U[(c, tfr)] / nev)) for c in ALL)))
print("%-22s %s" % ("unm. endcap pT>20", "  ".join("%-16s" % ("%d (%.3f/ev)" % (UEC20[c], UEC20[c] / nev)) for c in ALL)))


# --- event by event comparison of collections
def key(m):
    return (m["hwPt"], m["hwEta"], m["hwPhi"], m["hwQual"], m["tf"])


def compare(a, b):
    nsame = ndiff = 0
    firstdiff = []
    for k in edm_events:
        la = sorted(key(m) for m in sa[k][a])
        lb = sorted(key(m) for m in sa[k][b])
        if la == lb:
            nsame += 1
        else:
            ndiff += 1
            if len(firstdiff) < 5:
                firstdiff.append((k, len(la), len(lb), sorted(set(la) ^ set(lb))[:4]))
    print("-- %s vs %s (hwPt,hwEta,hwPhi,hwQual,tf multiset per event): identical %d, differ %d of %d" % (
        a, b, nsame, ndiff, len(edm_events)))
    for d in firstdiff:
        print("   differ:", d)


compare("rel", "hlt")
compare("rel", "saloss")
compare("saloss", "hlt")
