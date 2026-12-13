#!/usr/bin/env python3
# Diagnostic: track-finder type of SA muons matched (dR<0.1) to prompt truth muons, per truth region, for given collections.
# Usage: python3 diag_tf.py <sa_prefix> <truth.root> [...]
import sys, math, csv
from collections import defaultdict, Counter
import uproot, numpy as np
pre, truths = sys.argv[1], sys.argv[2:]
TF = {0: "B", 1: "O", 2: "O", 3: "E", 4: "E"}
sa = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open(pre + "-sa.csv")):
    sa[(int(r["run"]), int(r["lumi"]), int(r["evt"]))][r["coll"]].append((float(r["eta"]), float(r["phi"]), TF[int(r["tf"])]))
cols = ["run", "lumi", "evt", "tp_pt", "tp_eta", "tp_vx", "tp_vy"] + ["tp_%s_%s" % (s, c) for s in ["csc2", "dt2", "csc1", "dt1"] for c in ("eta", "phi")]
cnt = defaultdict(Counter)
for fn in truths:
    a = uproot.open(fn)["probe/t"].arrays(cols, library="np")
    for i in range(len(a["run"])):
        k = (int(a["run"][i]), int(a["lumi"][i]), int(a["evt"][i]))
        for j in range(len(a["tp_pt"][i])):
            if not (math.hypot(a["tp_vx"][i][j], a["tp_vy"][i][j]) < 1 and a["tp_pt"][i][j] > 2): continue
            ae = abs(a["tp_eta"][i][j])
            reg = "barrel" if ae < 0.83 else "overlap" if ae < 1.24 else "endcap" if ae < 2.4 else None
            if reg is None: continue
            ref = None
            for s in ["csc2", "dt2", "csc1", "dt1"]:
                e, p = a["tp_%s_eta" % s][i][j], a["tp_%s_phi" % s][i][j]
                if e > -998 and p > -998: ref = (e, p); break
            if ref is None: continue
            for c in ["rel", "bz", "om0", "r0"]:
                m = [t for (e, p, t) in sa[k][c] if math.hypot(e - ref[0], (p - ref[1] + math.pi) % (2 * math.pi) - math.pi) < 0.1]
                cnt[(c, reg)]["".join(sorted(m)) or "-"] += 1
for key in sorted(cnt):
    print(key, dict(cnt[key].most_common()))
