#!/usr/bin/env python3
"""Independent check of three L1 SA muon lists (A: v9 l1sa, B: v9 l1sb, C: v10 l1sb).
Written from the written definitions only (13 Dec 2026). Reads ntuples, writes CSVs in this folder.
Deletes nothing."""
import glob
import math
import os
import sys
import csv

import numpy as np
import uproot
import awkward as ak
from scipy.stats import beta

OUT = os.path.dirname(os.path.abspath(__file__))
V9 = "/ceph/users/yagil/muhlt/probe-v9"
V10 = "/ceph/users/yagil/muhlt/probe-v10"
SAMPLES = ["singlemupt10", "singlemupt100", "zmm", "ttbar", "bstomumu"]
REGIONS = ["barrel", "overlap", "endcap"]
LISTS = ["A", "B", "C"]
WETA = {"bmtf": 0.5, "omtf": 0.1, "emtf": 0.1}
WPHI = 0.08
# 13 Dec 2026 (coordinator): option --prompt keeps only kind == 0 (prompt) SA entries; outputs get suffix -prompt
PROMPT_ONLY = "--prompt" in sys.argv
SUF = "-prompt" if PROMPT_ONLY else ""

TP_BR = ["tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy", "tp_trk"] + [
    f"tp_{s}_{c}" for s in ("dt1", "dt2", "csc1", "csc2") for c in ("eta", "phi")]
TRK_BR = ["trk_pt", "trk_eta", "trk_tp", "trk_mb1_phi", "trk_me2_phi"]
SA_F = ["pt", "eta", "phi", "tf", "kind"]


def tfname(tf):
    # l1t::tftype {bmtf, omtf_neg, omtf_pos, emtf_neg, emtf_pos}
    if tf == 0:
        return "bmtf"
    if tf == 1 or tf == 2:
        return "omtf"
    if tf == 3 or tf == 4:
        return "emtf"
    raise ValueError(f"unknown tf {tf}")


def dphi(a, b):
    d = a - b
    return (d + math.pi) % (2 * math.pi) - math.pi


def region(aeta):
    if aeta < 0.83:
        return "barrel"
    if aeta < 1.24:
        return "overlap"
    if aeta < 2.4:
        return "endcap"
    return None


def cp(k, n, cl=0.68):
    if n == 0:
        return (float("nan"), float("nan"))
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return (lo, hi)


def r1_dr(sa_eta, sa_phi, tfn, tp, i):
    """dR of one SA to truth muon i by rule R1; None when no reference station exists."""
    deta = sa_eta - tp["tp_eta"][i]
    def st(s):
        p = tp[f"tp_{s}_phi"][i]
        if p < -900:  # -999: no hit in that station
            return None
        return math.hypot(deta, dphi(sa_phi, p))
    if tfn == "bmtf":
        d = st("dt1")
        if d is None:
            d = st("dt2")
        return d
    if tfn == "emtf":
        return st("csc2")
    ds = [x for x in (st("dt1"), st("dt2"), st("csc1"), st("csc2")) if x is not None]
    return min(ds) if ds else None


def window(sa, tfn, trk, j):
    deta = sa["eta"] - trk["trk_eta"][j]
    p = trk["trk_mb1_phi"][j] if tfn == "bmtf" else trk["trk_me2_phi"][j]
    if p < -900:  # not propagated
        return False
    return abs(deta) < WETA[tfn] and abs(dphi(sa["phi"], p)) < WPHI


def load(path, prefix):
    t = uproot.open(path)["probe/t"]
    br = ["run", "lumi", "evt"] + TP_BR + TRK_BR + [f"{prefix}_{f}" for f in SA_F]
    return t.arrays(br, library="ak")


def files(base, sample):
    fs = sorted(glob.glob(f"{base}/{sample}-*/probe*.root"))
    return [f for f in fs if "/validation" not in f]


def ev_dict(arr, i, prefix):
    e = arr[i]
    tp = {k: np.asarray(e[k]) for k in TP_BR}
    trk = {k: np.asarray(e[k]) for k in TRK_BR}
    sa = {f: np.asarray(e[f"{prefix}_{f}"]) for f in SA_F}
    return tp, trk, sa


def analyse_event(tp, trk, sa):
    """Per event, for one list: per selected truth muon the R1/R2 results; per SA whether R1-matched."""
    nsa_all = len(sa["pt"])
    sa_idx = [k for k in range(nsa_all) if sa["pt"][k] > 0 and (not PROMPT_ONLY or sa["kind"][k] == 0)]
    tfn = {k: tfname(int(sa["tf"][k])) for k in sa_idx}
    ntp = len(tp["tp_pt"])
    # dR matrix SA x all truth muons (any pT, radius, eta)
    dr = {}
    for k in sa_idx:
        for i in range(ntp):
            dr[(k, i)] = r1_dr(sa["eta"][k], sa["phi"][k], tfn[k], tp, i)
    sa_r1any = {k: any(dr[(k, i)] is not None and dr[(k, i)] < 0.1 for i in range(ntp)) for k in sa_idx}
    n_unmatched = sum(1 for k in sa_idx if not sa_r1any[k])
    muons = []
    for i in range(ntp):
        pt, eta = tp["tp_pt"][i], tp["tp_eta"][i]
        rho = math.hypot(tp["tp_vx"][i], tp["tp_vy"][i])
        if not (pt > 2 and rho < 1 and abs(eta) < 2.4):
            continue
        trks = [j for j in range(len(trk["trk_pt"])) if trk["trk_tp"][j] == i and trk["trk_pt"][j] > 2]
        matched = [(dr[(k, i)], k) for k in sa_idx if dr[(k, i)] is not None and dr[(k, i)] < 0.1]
        best = min(matched)[1] if matched else None
        tfs = sorted({tfn[k] for _, k in matched})
        found_r1 = best is not None and any(window({"eta": sa["eta"][best], "phi": sa["phi"][best]}, tfn[best], trk, j)
                                            for j in trks)
        found_r2 = any(window({"eta": sa["eta"][k], "phi": sa["phi"][k]}, tfn[k], trk, j) for k in sa_idx for j in trks)
        tp_trk = int(tp["tp_trk"][i])
        muons.append(dict(itp=i, pt=float(pt), eta=float(eta), region=region(abs(eta)), has_trk=len(trks) > 0,
                          ntrk=len(trks), tp_trk=tp_trk,
                          tp_trk_agrees=(tp_trk in trks) if trks else (tp_trk < 0 or trk["trk_pt"][tp_trk] <= 2),
                          has_r1=best is not None, r1_tf=tfn[best] if best is not None else "",
                          r1_dr=min(matched)[0] if matched else float("nan"),
                          found_r1=found_r1, found_r2=found_r2, dup=len(tfs) >= 2, r1_tfs="+".join(tfs)))
    return dict(nsa=len(sa_idx), n_unmatched=n_unmatched, muons=muons, sa_r1any=sa_r1any, dr=dr, tfn=tfn,
                sa_idx=sa_idx)


def main():
    print(f"PROMPT_ONLY={PROMPT_ONLY}")
    table = []
    permuon = []
    removed_rows = []
    log = []
    for sample in SAMPLES:
        f9, f10 = files(V9, sample), files(V10, sample)
        print(f"== {sample}: v9 files {f9}\n   v10 files {f10}")
        a9 = ak.concatenate([load(f, "l1sa") for f in f9])
        b9 = ak.concatenate([load(f, "l1sb") for f in f9])
        c10 = ak.concatenate([load(f, "l1sb") for f in f10])
        key = lambda arr: list(zip(ak.to_list(arr.run), ak.to_list(arr.lumi), ak.to_list(arr.evt)))
        k9, k10 = key(a9), key(c10)
        print(f"   events v9 {len(k9)} v10 {len(k10)} unique v9 {len(set(k9))} unique v10 {len(set(k10))}"
              f" same set {set(k9) == set(k10)} same order {k9 == k10}")
        idx10 = {k: n for n, k in enumerate(k10)}
        common = [k for k in k9 if k in idx10]
        nev = len(common)
        stats = {L: {r: dict(n=0, n_trk=0, n_r1=0, f_r1=0, f_r2=0, dup=0) for r in REGIONS} for L in LISTS}
        unm = {L: 0 for L in LISTS}
        nsa = {L: 0 for L in LISTS}
        pair = {(x, y, rule, r): [0, 0] for (x, y) in (("A", "B"), ("B", "C")) for rule in ("r1", "r2") for r in REGIONS}
        rem = dict(n_removed=0, n_added=0, removed_r1any=0, removed_r1sel=0, removed_dup=0, removed_tfs={}, tp_mismatch=0)
        for n9, k in enumerate(k9):
            if k not in idx10:
                continue
            n10 = idx10[k]
            res = {}
            for L, arr, nn, pre in (("A", a9, n9, "l1sa"), ("B", b9, n9, "l1sb"), ("C", c10, n10, "l1sb")):
                tp, trk, sa = ev_dict(arr, nn, pre)
                res[L] = analyse_event(tp, trk, sa)
                res[L]["sa"] = sa
                res[L]["tp"] = tp
            if not (np.array_equal(res["B"]["tp"]["tp_pt"], res["C"]["tp"]["tp_pt"])
                    and np.array_equal(res["B"]["tp"]["tp_eta"], res["C"]["tp"]["tp_eta"])):
                rem["tp_mismatch"] += 1
                continue  # FIXME: truth differs between v9 and v10 for this event; counted and skipped
            for L in LISTS:
                unm[L] += res[L]["n_unmatched"]
                nsa[L] += res[L]["nsa"]
                for m in res[L]["muons"]:
                    s = stats[L][m["region"]]
                    s["n"] += 1
                    s["n_trk"] += m["has_trk"]
                    s["n_r1"] += m["has_r1"]
                    s["f_r1"] += m["found_r1"] and m["has_trk"]
                    s["f_r2"] += m["found_r2"]
                    s["dup"] += m["dup"]
                    permuon.append(dict(sample=sample, run=k[0], lumi=k[1], evt=k[2], list=L, **m))
            for (x, y) in (("A", "B"), ("B", "C")):
                for mx, my in zip(res[x]["muons"], res[y]["muons"]):
                    assert mx["itp"] == my["itp"]
                    for rule in ("r1", "r2"):
                        fx, fy = mx["found_" + rule], my["found_" + rule]
                        pair[(x, y, rule, mx["region"])][0] += fx and not fy
                        pair[(x, y, rule, mx["region"])][1] += fy and not fx
                        if (x, y) == ("B", "C") and fx and not fy:
                            log.append(f"{sample} run {k[0]} lumi {k[1]} evt {k[2]} {rule.upper()} found by B not C:"
                                       f" truth eta {mx['eta']:.4f} pT {mx['pt']:.3f} region {mx['region']}"
                                       f" B R1 SA tf {mx['r1_tf']} dR {mx['r1_dr']:.4f}, C R1 SA tf {my['r1_tf'] or 'none'}")
                        if (x, y) == ("B", "C") and fy and not fx:
                            log.append(f"{sample} run {k[0]} lumi {k[1]} evt {k[2]} {rule.upper()} found by C not B:"
                                       f" truth eta {mx['eta']:.4f} pT {mx['pt']:.3f} region {mx['region']}")
            # item 5: SA removed from B in C (one-to-one exact float32 match on eta, phi, pt)
            sb, sc = res["B"]["sa"], res["C"]["sa"]
            used = set()
            dupmu = {m["itp"] for m in res["B"]["muons"] if m["dup"]}
            selmu = {m["itp"] for m in res["B"]["muons"]}
            for kb in res["B"]["sa_idx"]:
                hit = None
                for kc in res["C"]["sa_idx"]:
                    if kc in used:
                        continue
                    if sb["eta"][kb] == sc["eta"][kc] and sb["phi"][kb] == sc["phi"][kc] and sb["pt"][kb] == sc["pt"][kc]:
                        hit = kc
                        break
                if hit is not None:
                    used.add(hit)
                    continue
                rem["n_removed"] += 1
                tfb = res["B"]["tfn"][kb]
                rem["removed_tfs"][tfb] = rem["removed_tfs"].get(tfb, 0) + 1
                ntp = len(res["B"]["tp"]["tp_pt"])
                mt = [i for i in range(ntp) if res["B"]["dr"][(kb, i)] is not None and res["B"]["dr"][(kb, i)] < 0.1]
                r1any = len(mt) > 0
                r1sel = any(i in selmu for i in mt)
                isdup = any(i in dupmu for i in mt)
                rem["removed_r1any"] += r1any
                rem["removed_r1sel"] += r1sel
                rem["removed_dup"] += isdup
                removed_rows.append(dict(sample=sample, run=k[0], lumi=k[1], evt=k[2], sa_index_B=kb,
                                         pt=float(sb["pt"][kb]), eta=float(sb["eta"][kb]), phi=float(sb["phi"][kb]),
                                         tf=tfb, kind=int(sb["kind"][kb]), r1_any_truth=r1any,
                                         r1_selected_truth=r1sel, r1_duplicate_truth=isdup))
            rem["n_added"] += len(res["C"]["sa_idx"]) - len(used)
        print(f"   events used {nev - rem['tp_mismatch']} (truth mismatch v9/v10: {rem['tp_mismatch']})")
        for L in LISTS:
            for r in REGIONS:
                s = stats[L][r]
                lo1, hi1 = cp(s["f_r1"], s["n_trk"])
                lo2, hi2 = cp(s["f_r2"], s["n_trk"])
                table.append(dict(sample=sample, list=L, region=r, n_events=nev - rem["tp_mismatch"],
                                  n_truth=s["n"], n_with_trk=s["n_trk"], n_r1sa=s["n_r1"],
                                  found_r1=s["f_r1"], eff_r1=s["f_r1"] / s["n_trk"] if s["n_trk"] else float("nan"),
                                  eff_r1_lo=lo1, eff_r1_hi=hi1,
                                  found_r2=s["f_r2"], eff_r2=s["f_r2"] / s["n_trk"] if s["n_trk"] else float("nan"),
                                  eff_r2_lo=lo2, eff_r2_hi=hi2, n_dup=s["dup"],
                                  n_sa_all_regions=nsa[L], unmatched_sa_all_regions=unm[L],
                                  unmatched_per_event=unm[L] / (nev - rem["tp_mismatch"])))
        for (x, y, rule, r), (nx, ny) in pair.items():
            table.append(dict(sample=sample, list=f"{x}vs{y}", region=r, rule=rule,
                              found_first_not_second=nx, found_second_not_first=ny))
        table.append(dict(sample=sample, list="CvsB_removed", region="all", **{
            k: (v if k != "removed_tfs" else ";".join(f"{a}:{b}" for a, b in sorted(v.items()))) for k, v in rem.items()}))
    # write
    keys = []
    for row in table:
        for k in row:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(OUT, "table" + SUF + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(table)
    with open(os.path.join(OUT, "per_muon" + SUF + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(permuon[0].keys()))
        w.writeheader()
        w.writerows(permuon)
    with open(os.path.join(OUT, "removed_sa" + SUF + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(removed_rows[0].keys()) if removed_rows else ["none"])
        w.writeheader()
        w.writerows(removed_rows)
    # print
    print("\nsample,list,region,n_truth,n_with_trk,n_r1sa,found_r1,eff_r1[lo,hi],found_r2,eff_r2[lo,hi],n_dup,unmatched/ev")
    for r in table:
        if r["list"] in LISTS:
            print(f"{r['sample']},{r['list']},{r['region']},{r['n_truth']},{r['n_with_trk']},{r['n_r1sa']},"
                  f"{r['found_r1']},{r['eff_r1']:.4f}[{r['eff_r1_lo']:.4f},{r['eff_r1_hi']:.4f}],"
                  f"{r['found_r2']},{r['eff_r2']:.4f}[{r['eff_r2_lo']:.4f},{r['eff_r2_hi']:.4f}],{r['n_dup']},"
                  f"{r['unmatched_per_event']:.4f} ({r['unmatched_sa_all_regions']}/{r['n_events']})")
    print("\npaired: sample,pair,rule,region,first_not_second,second_not_first")
    for r in table:
        if "vs" in r["list"] and r["list"] != "CvsB_removed":
            print(f"{r['sample']},{r['list']},{r['rule']},{r['region']},{r['found_first_not_second']},{r['found_second_not_first']}")
    print("\nremoved (C vs B):")
    for r in table:
        if r["list"] == "CvsB_removed":
            print(r)
    print("\nper-muon B vs C differences:")
    for l in log:
        print(l)
    # truth-matched track cross-checks
    pm = [m for m in permuon if m["list"] == "A"]
    print(f"\ntruth muons (list A rows) {len(pm)}; with >1 truth-matched track {sum(m['ntrk'] > 1 for m in pm)};"
          f" tp_trk disagrees with trk_tp choice {sum(not m['tp_trk_agrees'] for m in pm)}")


if __name__ == "__main__":
    main()
