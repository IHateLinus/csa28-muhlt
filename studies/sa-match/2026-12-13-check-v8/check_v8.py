#!/usr/bin/env python3
"""Independent check of edge-protected dedup (item 1), OMTF surface fallback (item 2) and
held-out windows (item 3), 13 Dec 2026.
Definitions follow ../2026-12-13-check-lists/check_lists.py --prompt (code reused from there).
Reads ntuples and only the columns run, lumi, evt, used_u1, used_u2 of v8-choice events.csv.
Writes CSVs in this folder. Deletes nothing."""
import glob
import math
import os
import csv

import numpy as np
import uproot
import awkward as ak
from scipy.stats import beta

OUT = os.path.dirname(os.path.abspath(__file__))
V9 = "/ceph/users/yagil/muhlt/probe-v9"
V10 = "/ceph/users/yagil/muhlt/probe-v10"
EVCSV = os.path.expanduser("~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v8-choice/data/{}/events.csv")
SAMPLES = ["singlemupt10", "singlemupt100", "zmm", "ttbar", "bstomumu"]
REGIONS = ["barrel", "overlap", "endcap"]
WETA = {"bmtf": 0.5, "omtf": 0.1, "emtf": 0.1}
WPHI = 0.08
XS = [0.5, 0.6, 0.65, 0.7, 0.75, 0.8]

TP_BR = ["tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy"] + [
    f"tp_{s}_{c}" for s in ("dt1", "dt2", "csc1", "csc2") for c in ("eta", "phi")]
TRK_BR = ["trk_pt", "trk_eta", "trk_tp", "trk_mb1_phi", "trk_me2_phi"]
SA_F = ["pt", "eta", "phi", "tf", "kind"]


def tfname(tf):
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
    deta = sa_eta - tp["tp_eta"][i]

    def st(s):
        p = tp[f"tp_{s}_phi"][i]
        if p < -900:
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


def window(s_eta, s_phi, tfn, trk, j, fallback):
    """fallback=True: omtf SA uses MB1 position when the track has no ME2 position (-999)."""
    deta = s_eta - trk["trk_eta"][j]
    if tfn == "bmtf":
        p = trk["trk_mb1_phi"][j]
    elif tfn == "omtf":
        p = trk["trk_me2_phi"][j]
        if fallback and p < -900:
            p = trk["trk_mb1_phi"][j]
    elif tfn == "emtf":
        p = trk["trk_me2_phi"][j]
    if p < -900:
        return False
    return abs(deta) < WETA[tfn] and abs(dphi(s_phi, p)) < WPHI


def analyse(tp, trk, sa, fallback=False):
    """sa: list of dicts with eta, phi, pt, tfn (already prompt and pt > 0)."""
    ntp = len(tp["tp_pt"])
    dr = [[r1_dr(s["eta"], s["phi"], s["tfn"], tp, i) for i in range(ntp)] for s in sa]
    n_unm = sum(1 for k in range(len(sa)) if not any(d is not None and d < 0.1 for d in dr[k]))
    muons = []
    for i in range(ntp):
        pt, eta = tp["tp_pt"][i], tp["tp_eta"][i]
        rho = math.hypot(tp["tp_vx"][i], tp["tp_vy"][i])
        if not (pt > 2 and rho < 1 and abs(eta) < 2.4):
            continue
        trks = [j for j in range(len(trk["trk_pt"])) if trk["trk_tp"][j] == i and trk["trk_pt"][j] > 2]
        matched = [(dr[k][i], k) for k in range(len(sa)) if dr[k][i] is not None and dr[k][i] < 0.1]
        best = min(matched)[1] if matched else None
        tfs = {sa[k]["tfn"] for _, k in matched}
        f1 = best is not None and any(window(sa[best]["eta"], sa[best]["phi"], sa[best]["tfn"], trk, j, fallback)
                                      for j in trks)
        f2 = any(window(s["eta"], s["phi"], s["tfn"], trk, j, fallback) for s in sa for j in trks)
        muons.append(dict(itp=i, pt=float(pt), eta=float(eta), region=region(abs(eta)), has_trk=len(trks) > 0,
                          has_r1=best is not None, r1_tf=sa[best]["tfn"] if best is not None else "",
                          found_r1=bool(f1 and trks), found_r2=bool(f2), dup=len(tfs) >= 2))
    return dict(nsa=len(sa), n_unm=n_unm, muons=muons)


def load(path, prefix):
    t = uproot.open(path)["probe/t"]
    br = ["run", "lumi", "evt"] + TP_BR + TRK_BR + [f"{prefix}_{f}" for f in SA_F]
    return t.arrays(br, library="ak")


def files(base, sample):
    fs = sorted(glob.glob(f"{base}/{sample}-*/probe*.root"))
    return [f for f in fs if "/validation" not in f]


def ev(arr, i, prefix):
    e = arr[i]
    tp = {k: np.asarray(e[k]) for k in TP_BR}
    trk = {k: np.asarray(e[k]) for k in TRK_BR}
    s = {f: np.asarray(e[f"{prefix}_{f}"]) for f in SA_F}
    sa = [dict(eta=s["eta"][k], phi=s["phi"][k], pt=s["pt"][k], tfn=tfname(int(s["tf"][k])))
          for k in range(len(s["pt"])) if s["pt"][k] > 0 and s["kind"][k] == 0]
    return tp, trk, sa


def read_flags(sample):
    flags = {}
    with open(EVCSV.format(sample)) as f:
        for row in csv.DictReader(f):
            # only these five columns are read
            flags[(int(row["run"]), int(row["lumi"]), int(row["evt"]))] = (int(row["used_u1"]), int(row["used_u2"]))
    return flags


def main():
    partners = []
    rows1, lost1, rows2, gained2, rows3_raw, removed_info = [], [], [], [], [], []
    for sample in SAMPLES:
        f9, f10 = files(V9, sample), files(V10, sample)
        print(f"== {sample}: v9 {f9}\n   v10 {f10}", flush=True)
        a9 = ak.concatenate([load(f, "l1sa") for f in f9])
        b9 = ak.concatenate([load(f, "l1sb") for f in f9])
        c10 = ak.concatenate([load(f, "l1sb") for f in f10])
        key = lambda arr: list(zip(ak.to_list(arr.run), ak.to_list(arr.lumi), ak.to_list(arr.evt)))
        k9, k10 = key(a9), key(c10)
        idx10 = {k: n for n, k in enumerate(k10)}
        flags = read_flags(sample)
        nflag_missing = sum(1 for k in k9 if k not in flags)
        print(f"   events v9 {len(k9)} v10 {len(k10)} same order {k9 == k10}; events.csv rows {len(flags)},"
              f" v9 events missing in events.csv {nflag_missing}", flush=True)
        configs = ["B", "C"] + [f"ekeep{x}" for x in XS] + [f"eswap{x}" for x in XS]
        st = {c: {r: dict(n=0, n_trk=0, f1=0, f2=0, dup=0, lost1=0, gain1=0, lost2=0, gain2=0) for r in REGIONS}
              for c in configs}
        unm = {c: 0 for c in configs}
        nsa_tot = {c: 0 for c in configs}
        st2 = {(L, fb): {r: dict(n_trk=0, f1=0, f2=0) for r in REGIONS} for L in "ABC" for fb in (0, 1)}
        pair2 = {(L, rule, r): [0, 0] for L in "ABC" for rule in ("r1", "r2") for r in REGIONS}
        nev = 0
        nrem_tf = {}
        ntrkdiff = [0]
        for n9, k in enumerate(k9):
            n10 = idx10[k]
            tpA, trkA, saA = ev(a9, n9, "l1sa")
            tpB, trkB, saB = ev(b9, n9, "l1sb")
            tpC, trkC, saC = ev(c10, n10, "l1sb")
            if not (np.array_equal(tpB["tp_pt"], tpC["tp_pt"]) and np.array_equal(tpB["tp_eta"], tpC["tp_eta"])):
                print(f"   FIXME truth differs v9/v10 in {k}, skipped", flush=True)
                continue
            nev += 1
            # removed set: SA of B with no identical (eta, phi, pt) SA in C, one-to-one
            used, removed = set(), []
            for sb in saB:
                hit = None
                for kc, sc in enumerate(saC):
                    if kc not in used and sb["eta"] == sc["eta"] and sb["phi"] == sc["phi"] and sb["pt"] == sc["pt"]:
                        hit = kc
                        break
                if hit is None:
                    removed.append(sb)
                    nrem_tf[sb["tfn"]] = nrem_tf.get(sb["tfn"], 0) + 1
                    removed_info.append(dict(sample=sample, run=k[0], lumi=k[1], evt=k[2], tf=sb["tfn"],
                                             pt=float(sb["pt"]), eta=float(sb["eta"]), phi=float(sb["phi"])))
                else:
                    used.add(hit)
            lists = {"B": saB, "C": saC}
            for x in XS:
                back = [s for s in removed if s["tfn"] == "bmtf" and abs(s["eta"]) > x]
                lists[f"ekeep{x}"] = saC + back
                drop = set()
                omtf = [kc for kc, sc in enumerate(saC) if sc["tfn"] == "omtf"]
                for s in back:
                    if omtf:
                        kbest = min(omtf, key=lambda kc: abs(dphi(saC[kc]["phi"], s["phi"])))
                        drop.add(kbest)
                    # diagnostic: put-back SA and its OMTF partner (|dphi|, |deta|), or none
                    partners.append(dict(sample=sample, X=x, run=k[0], lumi=k[1], evt=k[2],
                                         back_eta=float(s["eta"]), back_phi=float(s["phi"]), back_pt=float(s["pt"]),
                                         partner=int(bool(omtf)),
                                         partner_eta=float(saC[kbest]["eta"]) if omtf else -999.,
                                         partner_phi=float(saC[kbest]["phi"]) if omtf else -999.,
                                         partner_pt=float(saC[kbest]["pt"]) if omtf else -999.,
                                         abs_dphi=abs(dphi(saC[kbest]["phi"], s["phi"])) if omtf else -999.))
                lists[f"eswap{x}"] = [sc for kc, sc in enumerate(saC) if kc not in drop] + back
            # B uses v9 truth and tracks, C and the emulations use v10 truth and tracks
            res = {c: (analyse(tpB, trkB, lists[c]) if c == "B" else analyse(tpC, trkC, lists[c])) for c in configs}
            if not all(np.array_equal(trkB[b], trkC[b]) for b in TRK_BR):
                ntrkdiff[0] += 1
            for c in configs:
                unm[c] += res[c]["n_unm"]
                nsa_tot[c] += res[c]["nsa"]
                for m, mb in zip(res[c]["muons"], res["B"]["muons"]):
                    assert m["itp"] == mb["itp"]
                    s = st[c][m["region"]]
                    s["n"] += 1
                    s["n_trk"] += m["has_trk"]
                    s["f1"] += m["found_r1"]
                    s["f2"] += m["found_r2"]
                    s["dup"] += m["dup"]
                    for rule in ("r1", "r2"):
                        fb_, fc = mb["found_" + rule], m["found_" + rule]
                        if fb_ and not fc:
                            s["lost" + rule[1]] += 1
                            lost1.append(dict(sample=sample, config=c, rule=rule, region=m["region"], run=k[0],
                                              lumi=k[1], evt=k[2], tp_pt=m["pt"], tp_eta=m["eta"]))
                        if fc and not fb_:
                            s["gain" + rule[1]] += 1
            # item 2 and item 3
            for L, tp, trk, sa in (("A", tpA, trkA, saA), ("B", tpB, trkB, saB), ("C", tpC, trkC, saC)):
                r0 = analyse(tp, trk, sa, fallback=False)
                r1 = analyse(tp, trk, sa, fallback=True)
                for m0, m1 in zip(r0["muons"], r1["muons"]):
                    for fb, m in ((0, m0), (1, m1)):
                        s = st2[(L, fb)][m["region"]]
                        s["n_trk"] += m["has_trk"]
                        s["f1"] += m["found_r1"]
                        s["f2"] += m["found_r2"]
                    for rule in ("r1", "r2"):
                        a, b = m0["found_" + rule], m1["found_" + rule]
                        p = pair2[(L, rule, m0["region"])]
                        if b and not a:
                            p[0] += 1
                            gained2.append(dict(sample=sample, list=L, rule=rule, region=m0["region"], run=k[0],
                                                lumi=k[1], evt=k[2], tp_pt=m0["pt"], tp_eta=m0["eta"],
                                                r1_tf=m0["r1_tf"]))
                        if a and not b:
                            p[1] += 1
                if L == "A":
                    u1, u2 = flags.get(k, (None, None))
                    for m in r0["muons"]:
                        if m["has_r1"] and m["has_trk"]:
                            rows3_raw.append(dict(sample=sample, region=m["region"], u1=u1, u2=u2,
                                                  inside=int(m["found_r1"])))
        print(f"   events used {nev}; removed SA by finder {nrem_tf}; events with v9/v10 track branches differing {ntrkdiff[0]}", flush=True)
        for c in configs:
            for r in REGIONS:
                s = st[c][r]
                lo1, hi1 = cp(s["f1"], s["n_trk"])
                lo2, hi2 = cp(s["f2"], s["n_trk"])
                rows1.append(dict(sample=sample, config=c, region=r, n_events=nev, n_truth=s["n"], n_with_trk=s["n_trk"],
                                  found_r1=s["f1"], eff_r1=s["f1"] / s["n_trk"], eff_r1_lo=lo1, eff_r1_hi=hi1,
                                  lost_r1_vs_B=s["lost1"], gained_r1_vs_B=s["gain1"],
                                  found_r2=s["f2"], eff_r2=s["f2"] / s["n_trk"], eff_r2_lo=lo2, eff_r2_hi=hi2,
                                  lost_r2_vs_B=s["lost2"], gained_r2_vs_B=s["gain2"], n_dup=s["dup"],
                                  n_sa=nsa_tot[c], n_unmatched_sa=unm[c], unmatched_per_event=unm[c] / nev))
        for L in "ABC":
            for r in REGIONS:
                s0, s1 = st2[(L, 0)][r], st2[(L, 1)][r]
                rows2.append(dict(sample=sample, list=L, region=r, n_with_trk=s0["n_trk"],
                                  found_r1_nofb=s0["f1"], found_r1_fb=s1["f1"],
                                  gained_r1=pair2[(L, "r1", r)][0], lost_r1=pair2[(L, "r1", r)][1],
                                  found_r2_nofb=s0["f2"], found_r2_fb=s1["f2"],
                                  gained_r2=pair2[(L, "r2", r)][0], lost_r2=pair2[(L, "r2", r)][1]))
    # item 3 tables
    rows3 = []
    for flag in ("u1", "u2"):
        for val in (1, 0):
            for samp in ["pooled"] + SAMPLES:
                for r in REGIONS:
                    sel = [x for x in rows3_raw if x[flag] == val and x["region"] == r and (samp == "pooled" or x["sample"] == samp)]
                    n = len(sel)
                    kk = sum(x["inside"] for x in sel)
                    lo, hi = cp(kk, n)
                    rows3.append(dict(flag=flag, value=val, sample=samp, region=r, n=n, inside=kk,
                                      frac=kk / n if n else float("nan"), lo=lo, hi=hi))
    nnone = sum(1 for x in rows3_raw if x["u1"] is None)
    print(f"item 3: muons with R1 SA and track (A) {len(rows3_raw)}, without event flags {nnone}")

    def wcsv(name, rows):
        with open(os.path.join(OUT, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["none"])
            w.writeheader()
            w.writerows(rows)
    wcsv("item1_dedup.csv", rows1)
    wcsv("item1_lost_muons.csv", lost1)
    wcsv("item1_removed_sa.csv", removed_info)
    wcsv("item1_partners.csv", partners)
    wcsv("item2_fallback.csv", rows2)
    wcsv("item2_gained_muons.csv", gained2)
    wcsv("item3_windows.csv", rows3)
    wcsv("item3_per_muon.csv", rows3_raw)

    print("\n# ITEM 1: sample,config,region,n_trk,found_r1,lost_r1,gained_r1,found_r2,lost_r2,gained_r2,n_dup,unm/ev")
    for x in rows1:
        print(f"{x['sample']},{x['config']},{x['region']},{x['n_with_trk']},{x['found_r1']},{x['lost_r1_vs_B']},"
              f"{x['gained_r1_vs_B']},{x['found_r2']},{x['lost_r2_vs_B']},{x['gained_r2_vs_B']},{x['n_dup']},"
              f"{x['unmatched_per_event']:.4f} ({x['n_unmatched_sa']}/{x['n_events']})")
    print("\n# ITEM 1 put-back SA and OMTF partners: sample,X,n_back,n_with_partner,n_partner_dphi<0.1,n_partner_dphi<0.3,n_distinct_partners_dropped")
    for sample in SAMPLES:
        for x in XS:
            ps = [p for p in partners if p["sample"] == sample and p["X"] == x]
            wp = [p for p in ps if p["partner"]]
            ndist = len({(p["run"], p["lumi"], p["evt"], p["partner_phi"], p["partner_eta"]) for p in wp})
            print(f"{sample},{x},{len(ps)},{len(wp)},{sum(p['abs_dphi'] < 0.1 for p in wp)},"
                  f"{sum(p['abs_dphi'] < 0.3 for p in wp)},{ndist}")
    print("\n# ITEM 1 lost muons: sample,config,rule,region,run:lumi:event,tp_pt,tp_eta")
    for x in lost1:
        print(f"{x['sample']},{x['config']},{x['rule']},{x['region']},{x['run']}:{x['lumi']}:{x['evt']},"
              f"{x['tp_pt']:.3f},{x['tp_eta']:.4f}")
    print("\n# ITEM 2: sample,list,region,n_trk,r1 nofb,r1 fb,gained,lost,r2 nofb,r2 fb,gained,lost")
    for x in rows2:
        print(",".join(str(v) for v in x.values()))
    print("\n# ITEM 2 gained muons: sample,list,rule,region,run:lumi:event,tp_pt,tp_eta,r1_tf")
    for x in gained2:
        print(f"{x['sample']},{x['list']},{x['rule']},{x['region']},{x['run']}:{x['lumi']}:{x['evt']},"
              f"{x['tp_pt']:.3f},{x['tp_eta']:.4f},{x['r1_tf']}")
    print("\n# ITEM 3: flag,value,sample,region,n,inside,frac[lo,hi]")
    for x in rows3:
        print(f"{x['flag']},{x['value']},{x['sample']},{x['region']},{x['n']},{x['inside']},"
              f"{x['frac']:.4f}[{x['lo']:.4f},{x['hi']:.4f}]")


if __name__ == "__main__":
    main()
