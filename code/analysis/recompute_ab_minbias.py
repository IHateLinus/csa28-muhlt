# Independent recomputation of truth-muon finding by method A (l3_*) and method B (general tracks in L1 SA windows).
# Written from the definitions in the request only. 13 Dec 2026.
import glob, sys, csv
import numpy as np
import uproot
from scipy.stats import beta

BASE = "/ceph/users/yagil/muhlt/probe-v10"
SAMPLES = ["ttbar", "minbias"]  # copy for the MinBias extras, 13 Dec 19:00, otherwise unchanged
OUT = "/home/users/yagil/csa28/exchange/muhlt/studies/compare-ab/2026-12-13-v1-minbias/check-recompute"
MISSING = -100.0  # producer stores -999 for a surface position not propagated or failed; test phi < -100
DR = 0.05
DPHI_WIN = 0.08
DETA_WIN = {"bmtf": 0.5, "omtf": 0.1, "emtf": 0.1}
TRK_PT = 2.0

BR = ["tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy", "tp_motherId",
      "l3_pt", "l3_eta", "l3_phi",
      "trk_pt", "trk_eta", "trk_phi", "trk_mb1_phi", "trk_me2_phi",
      "l1sa_eta", "l1sa_phi", "l1sa_kind", "l1sa_tf",
      "l1sb_eta", "l1sb_phi", "l1sb_kind", "l1sb_tf"]


def wrap(d):
    return (d + np.pi) % (2 * np.pi) - np.pi


def cp(k, n, cl=0.68):
    if n == 0:
        return (float("nan"), float("nan"))
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def tfname(tf):
    # l1t::tftype { bmtf, omtf_neg, omtf_pos, emtf_neg, emtf_pos } (RegionalMuonCandFwd.h), stored as int(m.tfType())
    if tf == 0:
        return "bmtf"
    if tf == 1 or tf == 2:
        return "omtf"
    if tf == 3 or tf == 4:
        return "emtf"
    return None


def method_b(ev, pre):
    """indices of tracks with pT > 2 inside the window of >= 1 prompt SA of list pre ('l1sa' or 'l1sb')"""
    tpt = np.asarray(ev["trk_pt"]); teta = np.asarray(ev["trk_eta"]); tphi = np.asarray(ev["trk_phi"])
    mb1 = np.asarray(ev["trk_mb1_phi"]); me2 = np.asarray(ev["trk_me2_phi"])
    sel = np.zeros(len(tpt), dtype=bool)
    seta = np.asarray(ev[pre + "_eta"]); sphi = np.asarray(ev[pre + "_phi"])
    skind = np.asarray(ev[pre + "_kind"]); stf = np.asarray(ev[pre + "_tf"])
    for j in range(len(seta)):
        if skind[j] != 0:
            continue
        name = tfname(int(stf[j]))
        if name is None:
            print("WARNING unknown tf", stf[j], file=sys.stderr)
            continue
        if name == "bmtf":
            surf = mb1
        elif name == "emtf":
            surf = me2
        else:  # omtf: ME2, MB1 when no ME2
            surf = np.where(me2 > MISSING, me2, mb1)
        ok = surf > MISSING
        dphi = np.abs(wrap(sphi[j] - surf))
        deta = np.abs(seta[j] - teta)
        sel |= ok & (dphi < DPHI_WIN) & (deta < DETA_WIN[name])
    sel &= tpt > TRK_PT
    return teta[sel], tphi[sel]


def matched(eta1, phi1, eta2, phi2):
    """bool per object 1: any object 2 within dR < DR"""
    if len(eta1) == 0:
        return np.zeros(0, dtype=bool)
    if len(eta2) == 0:
        return np.zeros(len(eta1), dtype=bool)
    de = eta1[:, None] - eta2[None, :]
    dp = wrap(phi1[:, None] - phi2[None, :])
    return (de ** 2 + dp ** 2 < DR ** 2).any(axis=1)


def region(aeta):
    if aeta < 0.83:
        return "barrel"
    if aeta < 1.24:
        return "overlap"
    return "endcap"


def mother_class(mid):
    a = abs(int(mid))
    if a == 24 or a == 23 or a == 15:
        return "WZtau"
    if (a // 100) % 10 in (4, 5) or (a // 1000) % 10 in (4, 5):
        return "bc_hadron"
    return "other"


def main():
    rows = []  # per truth muon in denominator
    extras = {"A": [], "B1": [], "B2": []}
    exmb = {"A": [], "B1": [], "B2": []}
    nev = {}
    for s in SAMPLES:
        files = sorted(glob.glob(f"{BASE}/{s}-pre5-pu200-d128-*/probe.root"))
        print(s, "files:", files)
        n = 0
        for f in files:
            arr = uproot.open(f)["probe/t"].arrays(BR, library="np")
            nevf = len(arr["tp_pt"])
            for i in range(nevf):
                ev = {b: arr[b][i] for b in BR}
                n += 1
                tpe = np.asarray(ev["tp_eta"], dtype=float); tpp = np.asarray(ev["tp_phi"], dtype=float)
                objs = {"A": (np.asarray(ev["l3_eta"], dtype=float), np.asarray(ev["l3_phi"], dtype=float)),
                        "B1": method_b(ev, "l1sa"), "B2": method_b(ev, "l1sb")}
                objs["B1"] = tuple(np.asarray(x, dtype=float) for x in objs["B1"])
                objs["B2"] = tuple(np.asarray(x, dtype=float) for x in objs["B2"])
                found = {k: matched(tpe, tpp, *objs[k]) for k in objs}
                r = np.hypot(ev["tp_vx"], ev["tp_vy"])
                den = (r < 1.0) & (ev["tp_pt"] > 2.0) & (np.abs(tpe) < 2.4)
                for t in np.nonzero(den)[0]:
                    rows.append(dict(sample=s, file=f.split("/")[-2], event=i, tp=int(t),
                                     pt=float(ev["tp_pt"][t]), eta=float(tpe[t]), phi=float(tpp[t]),
                                     motherId=int(ev["tp_motherId"][t]), region=region(abs(tpe[t])),
                                     mclass=mother_class(ev["tp_motherId"][t]),
                                     A=int(found["A"][t]), B1=int(found["B1"][t]), B2=int(found["B2"][t])))
                if s == "ttbar" or s == "minbias":
                    for k in objs:
                        e2, p2 = objs[k]
                        (extras if s == "ttbar" else exmb)[k].append(int((~matched(e2, p2, tpe, tpp)).sum()))
        nev[s] = n
        print(s, "events:", n)

    with open(f"{OUT}/truth_muons.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    # table 1
    t1 = []
    print("\n== Table 1: found counts, 68% CP")
    for s in SAMPLES:
        for reg in ["barrel", "overlap", "endcap", "all"]:
            sub = [x for x in rows if x["sample"] == s and (reg == "all" or x["region"] == reg)]
            n = len(sub)
            line = dict(sample=s, region=reg, N=n)
            txt = f"{s:14s} {reg:8s} N={n:6d}"
            for k in ["A", "B1", "B2"]:
                c = sum(x[k] for x in sub)
                lo, hi = cp(c, n)
                line.update({k: c, k + "_eff": c / n if n else float("nan"), k + "_lo": lo, k + "_hi": hi})
                txt += f" | {k} {c:6d} {c/n if n else float('nan'):.4f} [{lo:.4f},{hi:.4f}]"
            # A only, B2 only
            line["A_only_vs_B2"] = sum(1 for x in sub if x["A"] and not x["B2"])
            line["B2_only_vs_A"] = sum(1 for x in sub if x["B2"] and not x["A"])
            txt += f" | Aonly {line['A_only_vs_B2']} B2only {line['B2_only_vs_A']}"
            t1.append(line); print(txt)
    with open(f"{OUT}/table_found.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(t1[0].keys()))
        w.writeheader(); w.writerows(t1)

    # table 2
    print("\n== Table 2: TTbar by mother class")
    t2 = []
    for mc in ["WZtau", "bc_hadron", "other"]:
        for reg in ["barrel", "overlap", "endcap", "all"]:
            sub = [x for x in rows if x["sample"] == "ttbar" and x["mclass"] == mc and (reg == "all" or x["region"] == reg)]
            n = len(sub)
            line = dict(mclass=mc, region=reg, N=n)
            txt = f"{mc:10s} {reg:8s} N={n:5d}"
            for k in ["A", "B1", "B2"]:
                c = sum(x[k] for x in sub)
                lo, hi = cp(c, n)
                line.update({k: c, k + "_lo": lo, k + "_hi": hi})
                txt += f" | {k} {c:5d} [{lo:.3f},{hi:.3f}]"
            t2.append(line); print(txt)
    with open(f"{OUT}/table_ttbar_mother.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(t2[0].keys()))
        w.writeheader(); w.writerows(t2)
    others = sorted(set(x["motherId"] for x in rows if x["sample"] == "ttbar" and x["mclass"] == "other"))
    print("ttbar 'other' motherIds:", others)

    # table 3
    print("\n== Table 3: TTbar extras per event, events =", nev["ttbar"])
    t3 = []
    for k in ["A", "B1", "B2"]:
        e = np.array(extras[k])
        line = dict(method=k, events=len(e), extras_total=int(e.sum()), per_event=e.mean(),
                    per_event_err=e.std(ddof=1) / np.sqrt(len(e)))
        t3.append(line)
        print(f"{k}: total {e.sum()} over {len(e)} events, mean {e.mean():.4f} +- {line['per_event_err']:.4f}")
    with open(f"{OUT}/table_ttbar_extras.csv", "w", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=list(t3[0].keys()))
        w.writeheader(); w.writerows(t3)
    print("events per sample:", nev)
    print("\n== MinBias extras per event, events =", nev["minbias"])
    for k in ["A", "B1", "B2"]:
        e = np.array(exmb[k])
        print(f"{k}: total {e.sum()} over {len(e)} events, mean {e.mean():.4f} +- {e.std(ddof=1) / np.sqrt(len(e)):.4f}")


if __name__ == "__main__":
    main()
