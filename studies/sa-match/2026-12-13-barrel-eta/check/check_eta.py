# Independent check, 13 Dec 2026: barrel (KMTF) L1 SA muon eta vs truth eta, and DT theta slope k vs sinh(truth eta).
# Usage: python3 check_eta.py <outdir>
import sys, os, csv
import numpy as np
import uproot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1]
V7 = "/ceph/users/yagil/muhlt/probe-v7/"
V8 = "/ceph/users/yagil/muhlt/probe-v8/"
SAMPLES = {
    "SingleMuPt10": [V7 + "singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root",
                     V7 + "singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root"],
    "Zmm": [V7 + "zmm-pre5-pu200-d128-f1to3/probe_numEvent300.root",
            V7 + "zmm-pre5-pu200-d128-f4to5/probe_numEvent200.root"],
    "TTbar": [V7 + "ttbar-pre5-pu200-d128-f2/probe_numEvent100.root",
              V7 + "ttbar-pre5-pu200-d128-f3/probe_numEvent100.root"],
    "SingleMuPt100": [V8 + "singlemupt100-pre5-pu200-d128-f1to3/probe_numEvent300.root",
                      V8 + "singlemupt100-pre5-pu200-d128-f4to5/probe_numEvent200.root"],
    "BsToMuMu": [V8 + "bstomumu-pre5-pu200-d128-f1/probe_numEvent100.root",
                 V8 + "bstomumu-pre5-pu200-d128-f2/probe_numEvent100.root"],
}
BR = ["run", "lumi", "evt", "tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy", "tp_dt1_phi", "tp_dt2_phi",
      "tp_dt1_z", "tp_dt1_r", "tp_dt2_z", "tp_dt2_r",
      "l1sa_eta", "l1sa_phi", "l1sa_pt", "l1sa_tf", "l1sa_kind", "l1sa_hweta"]
EBINS = [0.0, 0.3, 0.6, 0.8, 0.9, 1.0, 1.3, 99.]
ELAB = ["0-0.3", "0.3-0.6", "0.6-0.8", "0.8-0.9", "0.9-1.0", "1.0-1.3", ">=1.3"]
DPHI_A = 0.05   # (a) SA phi within this of the truth muon's mean DT st1 or st2 sim-hit phi
DPHI_B = 0.10   # (b) stub phi within this of the truth muon's sim-hit phi at that station


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def load(files):
    evs = []
    for f in files:
        evs.append(uproot.open(f)["probe/t"].arrays(BR, library="np"))
    out = {k: np.concatenate([e[k] for e in evs]) for k in BR}
    return out


def part_a():
    rows = []  # per matched SA muon
    summary = []
    for s, files in SAMPLES.items():
        d = load(files)
        nev = len(d["evt"])
        n_sa_kmtf = 0
        n_sa_matched = 0
        n_truth = 0
        for i in range(nev):
            pt, eta, vx, vy = d["tp_pt"][i], d["tp_eta"][i], d["tp_vx"][i], d["tp_vy"][i]
            p1, p2 = d["tp_dt1_phi"][i], d["tp_dt2_phi"][i]
            good = (pt > 2) & (np.hypot(vx, vy) < 1.0) & ((p1 > -900) | (p2 > -900))
            n_truth += int(good.sum())
            sel = (d["l1sa_tf"][i] == 0) & (d["l1sa_kind"][i] == 0)
            for j in np.nonzero(sel)[0]:
                n_sa_kmtf += 1
                sphi = d["l1sa_phi"][i][j]
                best, bk = 9., -1
                for k in np.nonzero(good)[0]:
                    for ref in (p1[k], p2[k]):
                        if ref > -900:
                            dd = abs(dphi(sphi, ref))
                            if dd < best:
                                best, bk = dd, k
                if bk >= 0 and best < DPHI_A:
                    n_sa_matched += 1
                    rows.append((s, int(d["run"][i]), int(d["lumi"][i]), int(d["evt"][i]), j, bk,
                                 float(d["l1sa_eta"][i][j]), int(d["l1sa_hweta"][i][j]), float(d["l1sa_phi"][i][j]),
                                 float(d["l1sa_pt"][i][j]), float(eta[bk]), float(pt[bk]), best))
        summary.append((s, nev, n_truth, n_sa_kmtf, n_sa_matched))
    with open(os.path.join(OUT, "a_matched_sa.csv"), "w") as f:
        w = csv.writer(f)
        w.writerow(["sample", "run", "lumi", "evt", "sa_idx", "tp_idx", "sa_eta", "sa_hweta", "sa_phi", "sa_pt",
                    "tp_eta", "tp_pt", "dphi"])
        w.writerows(rows)
    print("(a) KMTF prompt SA (l1sa_tf==0, l1sa_kind==0); truth: |tp| muon, pT>2, r_vtx<1cm, has DT st1 or st2 sim hits")
    print("(a) match: min over truth and over {dt1_phi, dt2_phi} of |dphi| < %.2f" % DPHI_A)
    print("%-14s %6s %8s %8s %8s" % ("sample", "events", "truthmu", "KMTF_SA", "matched"))
    for r in summary:
        print("%-14s %6d %8d %8d %8d" % r)
    arr = np.array([(r[6], r[10]) for r in rows]) if rows else np.zeros((0, 2))
    samples = np.array([r[0] for r in rows])
    print()
    print("(a) deta = SA eta - truth eta; columns: N, |deta|<0.2, 0.2-0.5, 0.5-1.0, >=1.0, opposite sign (SA eta*truth eta<0), SA eta==0")
    for s in list(SAMPLES) + ["ALL"]:
        m = np.ones(len(rows), bool) if s == "ALL" else (samples == s)
        print("--", s)
        for b in range(len(EBINS) - 1):
            mm = m & (np.abs(arr[:, 1]) >= EBINS[b]) & (np.abs(arr[:, 1]) < EBINS[b + 1])
            de = arr[mm, 0] - arr[mm, 1]
            ad = np.abs(de)
            opp = int(((arr[mm, 0] * arr[mm, 1]) < 0).sum())
            zero = int((arr[mm, 0] == 0).sum())
            n = len(de)
            print("  |eta| %-8s N=%5d  <0.2:%5d  0.2-0.5:%4d  0.5-1:%4d  >=1:%4d  opp:%4d (%5.1f%%)  saeta0:%d" % (
                ELAB[b], n, (ad < 0.2).sum(), ((ad >= 0.2) & (ad < 0.5)).sum(), ((ad >= 0.5) & (ad < 1.0)).sum(),
                (ad >= 1.0).sum(), opp, 100. * opp / n if n else float("nan"), zero))
    # wrap-line test: KMTF eta = round(0.03602*kSlope + 0.6684)*pi/4096, kSlope = slope*2^15 -> eta_SA ~ 0.9054*slope
    C = 0.03602 * 2**15 * np.pi / 4096
    sh = np.sinh(arr[:, 1])
    pred_ok = C * sh
    pred_wrap = C * (sh - 2 * np.sign(sh))
    print()
    print("(a) wrap-line test, C=0.03602*2^15*pi/4096=%.4f; counts of opposite-sign SA with |SA eta - C*(sinh(eta)-2sign)|<0.15, and all with |SA eta - C*sinh(eta)|<0.15" % C)
    for b in range(len(EBINS) - 1):
        mm = (np.abs(arr[:, 1]) >= EBINS[b]) & (np.abs(arr[:, 1]) < EBINS[b + 1])
        opp = mm & (arr[:, 0] * arr[:, 1] < 0)
        print("  |eta| %-8s N=%4d opp=%4d opp_on_wrapline=%4d  on_C*sinh_line=%4d" % (
            ELAB[b], mm.sum(), opp.sum(), (opp & (np.abs(arr[:, 0] - pred_wrap) < 0.15)).sum(),
            (mm & (np.abs(arr[:, 0] - pred_ok) < 0.15)).sum()))
    # plot
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.5))
    mk = {"SingleMuPt10": "o", "Zmm": "s", "TTbar": "^", "SingleMuPt100": "D", "BsToMuMu": "v"}
    for s in SAMPLES:
        m = samples == s
        axs[0].scatter(arr[m, 1], arr[m, 0], s=6, marker=mk[s], alpha=0.5, label="%s (N=%d)" % (s, m.sum()))
    xx = np.linspace(-1.5, 1.5, 3)
    axs[0].plot(xx, xx, "k-", lw=0.7, label="SA eta = truth eta")
    xw = np.linspace(-1.5, 1.5, 601)
    shw = np.sinh(xw)
    mw = np.abs(shw) >= 1
    axs[0].plot(xw[mw & (xw > 0)], (C * (shw - 2 * np.sign(shw)))[mw & (xw > 0)], "r--", lw=0.8,
                label="0.905*(sinh(eta)-2 sign)")
    axs[0].plot(xw[mw & (xw < 0)], (C * (shw - 2 * np.sign(shw)))[mw & (xw < 0)], "r--", lw=0.8)
    axs[0].set_xlabel("truth muon eta (vertex)")
    axs[0].set_ylabel("KMTF SA eta (l1sa_eta)")
    axs[0].set_xlim(-1.6, 1.6); axs[0].set_ylim(-1.6, 1.6)
    axs[0].legend(fontsize=7, markerscale=2)
    axs[0].set_title("KMTF prompt SA matched by phi only (|dphi|<0.05 to DT st1/st2 sim hit)\n"
                     "truth pT>2, r<1 cm, PU200 D128 pre5", fontsize=8)
    axs[0].grid(alpha=0.3)
    for s in SAMPLES:
        m = samples == s
        axs[1].hist(np.clip(arr[m, 0] - arr[m, 1], -2.99, 2.99), bins=np.linspace(-3, 3, 121), histtype="step",
                    label=s)
    axs[1].set_yscale("log")
    axs[1].set_xlabel("SA eta - truth eta (clipped to +-3)")
    axs[1].set_ylabel("SA muons / 0.05")
    axs[1].legend(fontsize=7)
    axs[1].set_title("all matched KMTF prompt SA, all truth |eta|", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "a_sa_eta_vs_truth.png"), dpi=130)
    # per-bin deta histos
    fig, axs = plt.subplots(2, 4, figsize=(15, 7), sharex=True)
    for b in range(len(EBINS) - 1):
        ax = axs.flat[b]
        for s in SAMPLES:
            m = (samples == s) & (np.abs(arr[:, 1]) >= EBINS[b]) & (np.abs(arr[:, 1]) < EBINS[b + 1])
            ax.hist(np.clip(arr[m, 0] - arr[m, 1], -2.99, 2.99), bins=np.linspace(-3, 3, 61), histtype="step",
                    label="%s %d" % (s, m.sum()))
        ax.set_title("truth |eta| " + ELAB[b], fontsize=9)
        ax.set_yscale("log")
        ax.legend(fontsize=6)
    axs.flat[-1].axis("off")
    for ax in axs[1]:
        ax.set_xlabel("SA eta - truth eta (clipped +-3)")
    fig.suptitle("KMTF prompt SA, phi-only match to prompt truth muon (pT>2, r<1 cm), PU200 D128 pre5", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "a_deta_per_bin.png"), dpi=130)
    return rows


def part_b():
    st = "/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v1/tables-v1/gmt_stubs.csv"
    stubs = {}
    nst = 0
    with open(st) as f:
        for r in csv.DictReader(f):
            if r["type"] == "1" and r["etaQuality"] == "3":
                nst += 1
                stubs.setdefault((int(r["run"]), int(r["lumi"]), int(r["evt"])), []).append(r)
    d = load(SAMPLES["SingleMuPt10"])
    idx = {(int(d["run"][i]), int(d["lumi"][i]), int(d["evt"][i])): i for i in range(len(d["evt"]))}
    rows = []
    nfound = 0
    for key, lst in stubs.items():
        if key not in idx:
            continue
        nfound += 1
        i = idx[key]
        for r in lst:
            station = int(r["depth"])
            phi = float(r["phi1"])
            if station == 1:
                ref, rz, rr = d["tp_dt1_phi"][i], d["tp_dt1_z"][i], d["tp_dt1_r"][i]
            else:  # stations 2 and 3: DT station 2 sim hit (no station-3 sim-hit position in the ntuple)
                ref, rz, rr = d["tp_dt2_phi"][i], d["tp_dt2_z"][i], d["tp_dt2_r"][i]
            best, bk = 9., -1
            for k in range(len(ref)):
                if ref[k] > -900 and np.hypot(d["tp_vx"][i][k], d["tp_vy"][i][k]) < 1.0 and d["tp_pt"][i][k] > 2:
                    dd = abs(dphi(phi, ref[k]))
                    if dd < best:
                        best, bk = dd, k
            if bk >= 0 and best < DPHI_B:
                rows.append((key[0], key[1], key[2], station, int(r["eta_region"]), float(r["eta1"]), float(r["eta2"]),
                             float(d["tp_eta"][i][bk]), float(rz[bk]), float(rr[bk]), best))
    with open(os.path.join(OUT, "b_matched_stubs.csv"), "w") as f:
        w = csv.writer(f)
        w.writerow(["run", "lumi", "evt", "station", "wheel", "z_offline", "k_offline", "tp_eta", "simhit_z",
                    "simhit_r", "dphi"])
        w.writerows(rows)
    a = np.array([r[3:] for r in rows], float)
    stn, whl, z, k, teta, sz, sr = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5], a[:, 6]
    sh = np.sinh(teta)
    print()
    print("(b) barrel theta stubs (type==1, etaQuality==3) in gmt_stubs.csv: %d in %d events, %d events found in probe-v7 SingleMuPt10"
          % (nst, len(stubs), nfound))
    print("(b) matched to prompt truth muon (pT>2, r<1cm) within |dphi|<%.2f of its DT sim-hit phi (st1->dt1, st2,st3->dt2): %d stubs"
          % (DPHI_B, len(rows)))
    wrap = sh - 2 * np.sign(sh)
    on_true = np.abs(k - sh) < 0.15
    on_wrap = np.abs(k - wrap) < 0.15
    print("(b) per truth |eta| bin: N, opposite sign (k*sinh(eta)<0), of these |k-(sinh-2sign)|<0.15, |k-sinh|<0.15 overall, median(k-sinh) of same-sign")
    for b in range(len(EBINS) - 1):
        m = (np.abs(teta) >= EBINS[b]) & (np.abs(teta) < EBINS[b + 1])
        opp = m & (k * sh < 0)
        ss = m & (k * sh > 0)
        print("  |eta| %-8s N=%4d  opp=%4d (%5.1f%%)  opp_on_wrapline=%4d  on_k=sinh line=%4d  med(k-sinh|same sign)=%s" % (
            ELAB[b], m.sum(), opp.sum(), 100. * opp.sum() / m.sum() if m.sum() else float("nan"), (opp & on_wrap).sum(),
            (m & on_true).sum(), ("%.3f" % np.median(k[ss] - sh[ss])) if ss.sum() else "-"))
    for s in (1, 2, 3):
        m = stn == s
        opp = m & (k * sh < 0)
        print("  station %d: N=%4d opp=%4d opp_on_wrapline=%4d  |sinh(eta)|>=1: %d" % (
            s, m.sum(), opp.sum(), (opp & on_wrap).sum(), (m & (np.abs(sh) >= 1)).sum()))
    # sim-hit slope z/r as an alternative reference
    zr = sz / sr
    opp2 = k * zr < 0
    print("(b) with simhit z/r as reference: opp sign %d of %d; opp & |k-(z/r-2sign)|<0.15: %d; |z/r|>=1: %d; opp among |z/r|>=1: %d; opp among |z/r|<1: %d" % (
        opp2.sum(), len(k), (opp2 & (np.abs(k - (zr - 2 * np.sign(zr))) < 0.15)).sum(), (np.abs(zr) >= 1).sum(),
        (opp2 & (np.abs(zr) >= 1)).sum(), (opp2 & (np.abs(zr) < 1)).sum()))
    print("(b) k range: min %.4f max %.4f ; z_offline vs simhit z: median |dz| %.1f cm" % (k.min(), k.max(), np.median(np.abs(z - sz))))
    # opposite-sign stubs with |sinh|<1: list
    odd = (k * sh < 0) & (np.abs(sh) < 0.95)
    print("(b) opposite-sign stubs with |sinh(eta)|<0.95 (not explained by wrap): %d" % odd.sum())
    for r, o in zip(rows, odd):
        if o:
            print("   ", r)
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.5))
    for s, c in ((1, "C0"), (2, "C1"), (3, "C2")):
        m = stn == s
        axs[0].scatter(sh[m], k[m], s=8, c=c, label="station %d (N=%d)" % (s, m.sum()))
    x = np.linspace(-2, 2, 401)
    axs[0].plot(x, x, "k-", lw=0.7, label="k = sinh(eta)")
    xp = x[np.abs(x) >= 1]
    for half in (xp[xp > 0], xp[xp < 0]):
        axs[0].plot(half, half - 2 * np.sign(half), "r--", lw=0.8, label="k = sinh(eta) - 2 sign" if half[0] > 0 else None)
    axs[0].set_xlabel("sinh(truth eta)")
    axs[0].set_ylabel("stub k (offline_eta2)")
    axs[0].set_xlim(-2, 2); axs[0].set_ylim(-1.1, 1.1)
    axs[0].grid(alpha=0.3)
    axs[0].legend(fontsize=7)
    axs[0].set_title("SingleMuPt10 PU200 D128 pre5, 500 events, DT theta stubs (etaQuality 3)\n"
                     "|dphi|<0.1 to prompt truth muon DT sim hit (st3 uses st2 sim hit)", fontsize=8)
    for s, c in ((1, "C0"), (2, "C1"), (3, "C2")):
        m = stn == s
        axs[1].scatter(zr[m], k[m], s=8, c=c, label="station %d" % s)
    axs[1].plot(x, x, "k-", lw=0.7)
    for half in (xp[xp > 0], xp[xp < 0]):
        axs[1].plot(half, half - 2 * np.sign(half), "r--", lw=0.8)
    axs[1].set_xlabel("truth sim-hit z/r at the station")
    axs[1].set_ylabel("stub k (offline_eta2)")
    axs[1].set_xlim(-2, 2); axs[1].set_ylim(-1.1, 1.1)
    axs[1].grid(alpha=0.3)
    axs[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "b_k_vs_sinh_eta.png"), dpi=130)


if __name__ == "__main__":
    part_a()
    part_b()
