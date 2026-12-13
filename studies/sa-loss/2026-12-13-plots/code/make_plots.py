#!/usr/bin/env python3
# Plots of the L1 muon emulator issues and of what the GMT bypass recovers (muhlt, 13 Dec 2026).
# Request of A. Yagil, 13 Dec 2026 12:46 PT: "no plots tio justify cuts. or failures. or dup cut."
# Inputs (all read only):
#   bypass SA muons per variant: studies/sa-loss/2026-12-13-v2-bypass/check2/data (dumped by the independent check)
#   truth: probe-v7 ntuples (signal-interaction muon TPs), same files the check used
#   EMTF++ tracks, GMT stubs, release SA muons of the 500 SingleMuPt10 events: studies/sa-loss/2026-12-13-v1/tables-v1
#   lost endcap muons with their nearest EMTF++ track: studies/sa-loss/2026-12-13-v1/check/lost_endcap_tracks.csv
#   KMTF tracks released vs fixed: studies/kmtf-aphi-wrap/2026-12-13-v1/{singlemu10,zmm}_tracks.csv
# The efficiency and unmatched definitions follow check2/code/analyse.py (the independent check) line by line.
# Usage: python3 make_plots.py <outdir>
import sys, os, math
from collections import defaultdict
import numpy as np, pandas as pd, uproot
from scipy.stats import beta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = sys.argv[1]
os.makedirs(OUT + "/data", exist_ok=True)
R = "/home/users/yagil/csa28/exchange/muhlt/studies"
C2 = R + "/sa-loss/2026-12-13-v2-bypass/check2/data"
V1 = R + "/sa-loss/2026-12-13-v1"
KM = R + "/kmtf-aphi-wrap/2026-12-13-v1"
P7 = "/ceph/users/yagil/muhlt/probe-v7"
SAMPLES = {
    "SingleMuPt10": dict(sa=["singlemu-500"], truth=[P7 + "/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root",
                                                     P7 + "/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root"]),
    "ZMM": dict(sa=["zmm-300"], truth=[P7 + "/zmm-pre5-pu200-d128-f1to3/probe_numEvent300.root"]),
    "TTbar": dict(sa=["ttbar-f2", "ttbar-f3"], truth=[P7 + "/ttbar-pre5-pu200-d128-f2/probe_numEvent100.root",
                                                     P7 + "/ttbar-pre5-pu200-d128-f3/probe_numEvent100.root"]),
}
REL = "CMSSW_20_1_0_pre5, PU200, D128"
VARLAB = {"rel": "Released", "r120": "Relevance >= 120", "r0": "No relevance cut",
          "bz": "Barrel stub eta from z", "om0": "No OMTF stub requirement", "r120bz": "Relevance >= 120 and stub eta from z"}
COL = {"rel": "#257de0", "r120": "#f47230", "r0": "#00b894", "bz": "#f47230", "om0": "#00b894", "r120bz": "#6a4ce2"}
MRK = {"rel": "o", "r120": "s", "r0": "^", "bz": "s", "om0": "^", "r120bz": "D"}
TFC = {"barrel": "#257de0", "overlap": "#f47230", "endcap": "#00b894"}
STATIONS_REF = ["csc2", "dt2", "csc1", "dt1"]  # as check2/analyse.py
TFNAME = {0: "barrel", 1: "overlap", 2: "overlap", 3: "endcap", 4: "endcap"}
LOWN = 20  # bins with fewer muons than this are drawn with open markers
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.6})


def cp(k, n, cl=0.6827):
    if n == 0:
        return (np.nan, np.nan)
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return lo, hi


def dphi(a, b):
    return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi


def region(aeta):
    return "barrel" if aeta < 0.83 else ("overlap" if aeta < 1.24 else ("endcap" if aeta < 2.4 else None))


def save(fig, name):
    fig.savefig(OUT + "/" + name + ".png", dpi=150)
    fig.savefig(OUT + "/" + name + ".pdf")
    plt.close(fig)


# ------------------------------------------------------------------ per-muon and per-SA tables from check2 data + truth
def load_sample(sname):
    S = SAMPLES[sname]
    ev, sa = [], []
    for p in S["sa"]:
        ev.append(pd.read_csv(f"{C2}/{p}-events.csv"))
        sa.append(pd.read_csv(f"{C2}/{p}-sa.csv"))
    ev = pd.concat(ev); sa = pd.concat(sa)
    sag = {k: g for k, g in sa.groupby(["run", "lumi", "evt"])}
    evkeys = [tuple(x) for x in ev[["run", "lumi", "evt"]].values]
    cols = ["run", "lumi", "evt", "tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy"] + \
           ["tp_%s_%s" % (s, c) for s in STATIONS_REF for c in ("eta", "phi")]
    truth = {}
    for fn in S["truth"]:
        a = uproot.open(fn)["probe/t"].arrays(cols, library="np")
        for i in range(len(a["run"])):
            truth[(int(a["run"][i]), int(a["lumi"][i]), int(a["evt"][i]))] = {c: np.asarray(a[c][i]) for c in cols[3:]}
    events = [k for k in evkeys if k in truth]
    mu, um = [], []
    for k in events:
        tr = truth[k]; g = sag.get(k)
        n = len(tr["tp_pt"])
        # muons
        for i in range(n):
            if not (math.hypot(tr["tp_vx"][i], tr["tp_vy"][i]) < 1.0 and tr["tp_pt"][i] > 2.0):
                continue
            aeta = abs(tr["tp_eta"][i]); reg = region(aeta)
            if reg is None:
                continue
            ref = None
            for s in STATIONS_REF:
                e, p = tr["tp_%s_eta" % s][i], tr["tp_%s_phi" % s][i]
                if e > -998 and p > -998:
                    ref = (e, p); break
            r = dict(run=k[0], lumi=k[1], evt=k[2], eta=float(tr["tp_eta"][i]), pt=float(tr["tp_pt"][i]), reg=reg,
                     hasref=ref is not None)
            for c in VARLAB:
                nm = 0
                if ref is not None and g is not None:
                    x = g[g.coll == c]
                    nm = int((np.hypot(x.eta.values - ref[0], dphi(x.phi.values, ref[1])) < 0.1).sum())
                r["n_" + c] = nm
            mu.append(r)
        # unmatched SA
        pos = []
        for i in range(n):
            if tr["tp_pt"][i] < 0.5:
                continue
            for s in STATIONS_REF:
                e, p = tr["tp_%s_eta" % s][i], tr["tp_%s_phi" % s][i]
                if e > -998 and p > -998:
                    pos.append((e, p))
        pos = np.array(pos).reshape(-1, 2)
        if g is not None:
            for m in g[g.coll.isin(list(VARLAB))].itertuples():
                matched = len(pos) > 0 and bool((np.hypot(m.eta - pos[:, 0], dphi(m.phi, pos[:, 1])) < 0.3).any())
                um.append(dict(run=k[0], lumi=k[1], evt=k[2], coll=m.coll, tf=TFNAME[m.tf], pt=m.pt, eta=m.eta,
                               matched=matched))
    return len(events), pd.DataFrame(mu), pd.DataFrame(um)


DATA = {s: load_sample(s) for s in SAMPLES}
for s, (nev, mu, um) in DATA.items():
    mu.to_csv(f"{OUT}/data/muons-{s}.csv", index=False)
    um.to_csv(f"{OUT}/data/sa-{s}.csv", index=False)
    print(f"== {s}: events {nev}, prompt muons {len(mu)}, without station position "
          f"{(~mu.hasref).groupby(mu.reg).sum().to_dict()}")


# ------------------------------------------------------------------ efficiency vs |eta| (plots 1 and 3)
def eff_table(mu, edges, colls):
    rows = []
    m = mu[mu.hasref]
    ae = m.eta.abs()
    for lo, hi in zip(edges[:-1], edges[1:]):
        b = m[(ae >= lo) & (ae < hi)]
        for c in colls:
            k = int((b["n_" + c] > 0).sum()); n = len(b); l, h = cp(k, n)
            rows.append(dict(lo=lo, hi=hi, variant=c, found=k, N=n, eff=k / n if n else np.nan, cp68_lo=l, cp68_hi=h))
    return pd.DataFrame(rows)


def eff_plot(name, edges, colls, title, xlab_region, legloc, samples=("SingleMuPt10", "ZMM")):
    fig, axs = plt.subplots(1, len(samples), figsize=(5.2 * len(samples), 4.6), sharey=True)
    alltab = []
    for ax, s in zip(axs, samples):
        nev, mu, _ = DATA[s]
        t = eff_table(mu, edges, colls); t.insert(0, "sample", s); alltab.append(t)
        nvar = len(colls)
        for j, c in enumerate(colls):
            d = t[t.variant == c]
            w = (d.hi - d.lo).values
            x = ((d.lo + d.hi) / 2).values + (j - (nvar - 1) / 2) * 0.12 * w
            yerr = [d.eff - d.cp68_lo, d.cp68_hi - d.eff]
            low = d.N.values < LOWN
            ax.errorbar(x, d.eff, yerr=yerr, fmt="none", ecolor=COL[c], elinewidth=1.4, capsize=0)
            ax.plot(x[~low], d.eff.values[~low], MRK[c], color=COL[c], ms=8, mec="white", mew=1.0,
                    label=f"{VARLAB[c]}  {int(d.found.sum())}/{int(d.N.sum())}")
            ax.plot(x[low], d.eff.values[low], MRK[c], color="white", ms=8, mec=COL[c], mew=1.5)
        d0 = t[t.variant == colls[0]]
        for lo, hi, n in zip(d0.lo, d0.hi, d0.N):
            ax.text((lo + hi) / 2, 0.015, f"N={n}" + (" (low)" if n < LOWN else ""), ha="center", fontsize=7.5,
                    color="#555555")
        for e in edges:
            ax.axvline(e, color="#bbbbbb", lw=0.6, zorder=0)
        ax.set_xlim(edges[0], edges[-1]); ax.set_ylim(0, 1.08)
        ax.set_xlabel(f"Simulated muon |eta| ({xlab_region})")
        ax.set_title(f"{s}, {nev} events, {REL}", fontsize=9)
        ax.legend(loc=legloc, bbox_to_anchor=(0.0, 0.07, 1.0, 0.9), fontsize=7.5, frameon=False,
                  title="found/N in region", title_fontsize=7.5)
    axs[0].set_ylabel("Fraction of muons with an L1 SA muon within dR 0.1")
    fig.suptitle(title, fontsize=10)
    fig.text(0.5, 0.005, "Prompt simulated muons (r_vtx < 1 cm, pT > 2 GeV) with a position in the muon stations. Found = "
             "SA prompt muon within dR 0.1 of the position at ME2 or MB2 (else ME1 or MB1).\nBars are 68% Clopper-Pearson "
             f"intervals. Open markers: bins with fewer than {LOWN} muons. Variants are the GMT bypass reruns on the same events.",
             ha="center", fontsize=7.5, color="#444444")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    save(fig, name)
    T = pd.concat(alltab); T.to_csv(f"{OUT}/data/{name}.csv", index=False)
    return T


EC6 = [1.24, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4]
T1 = eff_plot("plot1_endcap_eff_vs_eta", EC6, ["rel", "r120", "r0"],
              "Endcap SA efficiency. Release keeps EMTF++ tracks only at relevance 127", "endcap, 1.24 to 2.4", "lower left")
OV = [0.83, 0.9, 1.0, 1.1, 1.24]
T3 = eff_plot("plot3_overlap_eff_vs_eta", OV, ["rel", "bz", "om0"],
              "Overlap SA efficiency. Release attaches no DT stub to OMTF candidates (stub eta field holds z)",
              "overlap, 0.83 to 1.24", "lower right")

# ------------------------------------------------------------------ plot 2: relevance of the nearest EMTF++ track
tr = pd.read_csv(V1 + "/tables-v1/emtf_tracks.csv")
sa1 = pd.read_csv(V1 + "/tables-v1/sa_muons.csv")
lost = pd.read_csv(V1 + "/check/lost_endcap_tracks.csv")
# found endcap muons, with the definitions of check/recompute.py (reference csc2, csc1, dt2, dt1; stored sa_hlt within dR 0.1)
F1 = [P7 + "/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root", P7 + "/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root"]
br = ["run", "lumi", "evt", "tp_pt", "tp_eta", "tp_phi", "tp_vx", "tp_vy"] + [f"tp_{s}_{v}" for s in ["dt1", "dt2", "csc1", "csc2"] for v in ["eta", "phi"]]
rows = []
for f in F1:
    a = uproot.open(f)["probe/t"].arrays(br, library="np")
    for i in range(len(a["run"])):
        for j in range(len(a["tp_pt"][i])):
            r = {b: float(a[b][i][j]) for b in br[3:]}
            r.update(run=int(a["run"][i]), lumi=int(a["lumi"][i]), evt=int(a["evt"][i]))
            rows.append(r)
tp = pd.DataFrame(rows)
tp = tp[(np.hypot(tp.tp_vx, tp.tp_vy) < 1) & (tp.tp_pt > 2) & (tp.tp_eta.abs() >= 1.24) & (tp.tp_eta.abs() < 2.4)].copy()
ref = []
for r in tp.itertuples():
    for s in ["csc2", "csc1", "dt2", "dt1"]:
        if getattr(r, f"tp_{s}_eta") > -998:
            ref.append((getattr(r, f"tp_{s}_eta"), getattr(r, f"tp_{s}_phi"))); break
    else:
        ref.append((np.nan, np.nan))
tp["reta"], tp["rphi"] = [x[0] for x in ref], [x[1] for x in ref]
sag1 = {k: g[g.coll == "sa_hlt"] for k, g in sa1.groupby(["run", "lumi", "evt"])}
trg = {k: g[(g.valid == 1) & (g.bx == 0) & (g.unconstrained == 0)] for k, g in tr.groupby(["run", "lumi", "evt"])}
rec = []
for r in tp.itertuples():
    k = (r.run, r.lumi, r.evt)
    g = sag1.get(k)
    dsa = np.inf if g is None or len(g) == 0 else np.hypot(g.eta.values - r.reta, dphi(g.phi.values, r.rphi)).min()
    t = trg.get(k)
    if t is None or len(t) == 0:
        dt, rels, q = np.inf, np.nan, np.nan
    else:
        d = np.hypot(t.eta.values - r.reta, dphi(t.phi.values, r.rphi)); i = int(np.argmin(d))
        dt, rels, q = d[i], int(t.rels.values[i]), int(t.quality.values[i])
    rec.append(dict(run=r.run, lumi=r.lumi, evt=r.evt, eta=r.tp_eta, found=bool(dsa < 0.1), trk_dr=dt, rels=rels, quality=q))
E = pd.DataFrame(rec)
fnd = E[E.found]
print(f"== plot2: endcap muons {len(E)}, found {len(fnd)}, lost {(~E.found).sum()} (lost list from check: {len(lost)})")
# consistency: lost list of the check vs our not-found list
lk = set(zip(lost.run, lost.lumi, lost.evt, lost.eta.round(5)))
ek = set(zip(E[~E.found].run, E[~E.found].lumi, E[~E.found].evt, E[~E.found].eta.round(5)))
print(f"   lost list of the check equals our not-found list: {lk == ek}")
P2 = pd.concat([lost.assign(status="lost", trk_dr=lost.dr)[["run", "lumi", "evt", "eta", "status", "trk_dr", "rels", "quality"]],
                fnd.assign(status="found")[["run", "lumi", "evt", "eta", "status", "trk_dr", "rels", "quality"]]])
P2.to_csv(f"{OUT}/data/plot2_relevance_nearest_track.csv", index=False)


def relcats(d):
    d = d[d.trk_dr < 0.3]
    return dict(n=len(d), r127=int((d.rels == 127).sum()), r126=int((d.rels == 126).sum()),
                r120_125=int(((d.rels >= 120) & (d.rels <= 125)).sum()), r98_119=int(((d.rels >= 98) & (d.rels <= 119)).sum()),
                rlt98=int((d.rels < 98).sum()), qle3=int((d.quality <= 3).sum()))


cl, cf = relcats(P2[P2.status == "lost"]), relcats(P2[P2.status == "found"])
print("   lost (dR<0.3):", cl, " found (dR<0.3):", cf,
      " found without a track within 0.3:", int((P2[P2.status == "found"].trk_dr >= 0.3).sum()))
fig, axs = plt.subplots(2, 2, figsize=(12, 7.2), gridspec_kw=dict(width_ratios=[1.35, 1]))
for row, st, c in [(0, "lost", "#ec4647"), (1, "found", "#257de0")]:
    d = P2[(P2.status == st) & (P2.trk_dr < 0.3)]
    cc = cl if st == "lost" else cf
    for col, (lo, hi, w) in enumerate([(0, 128, 1), (100, 128, 1)]):
        ax = axs[row, col]
        bins = np.arange(lo, hi + w, w)
        h, _ = np.histogram(d.rels, bins=bins)  # last bin [127,128) holds score 127
        ax.bar(bins[:-1], h, width=w, align="edge", color=c, edgecolor="white", linewidth=0.8 if w > 1 else 0.4)
        if lo > 0:
            nbelow = int((d.rels < lo).sum())
            ax.text(0.02, 0.92, f"{nbelow} below {lo} (not shown here)", transform=ax.transAxes, fontsize=7.5, color="#444444")
        ax.axvline(127, color="#191919", lw=1.0, ls="-", zorder=0)
        ax.axvline(120, color="#191919", lw=1.0, ls="--", zorder=0)
        ymax = 1.45 * h.max(); ax.set_ylim(0, ymax)
        if col == 0:
            ax.text(119.0, ymax * 0.97, f"dashed 120, solid 127\nscore 127: {int((d.rels == 127).sum())}", fontsize=7, va="top", ha="right")
        else:
          ax.text(126.6, ymax * 0.97, f"release keeps\nonly 127\n(here {int((d.rels == 127).sum())})", fontsize=7, va="top", ha="right")
          ax.text(119.6, ymax * 0.97, "bypass keeps\n120 and above", fontsize=7, va="top", ha="right")
        ax.set_xlim(lo, hi)
        ax.set_xlabel("Relevance score of the nearest EMTF++ track" + (", zoom 100 to 127" if col else ", 0 to 127, bins of 1"))
        ax.set_ylabel("Muons")
        if col == 0:
            ttl = (f"{st.capitalize()} endcap muons, {cc['n']} with a track within dR 0.3. Score 127 {cc['r127']}, 126 {cc['r126']}, "
                   f"120-125 {cc['r120_125']}, 98-119 {cc['r98_119']}, below 98 {cc['rlt98']}. Quality <= 3: {cc['qle3']}")
            ax.set_title(ttl, fontsize=8, loc="left")
fig.suptitle("EMTF++ relevance score of the track nearest each simulated endcap muon, release GMT", fontsize=10)
fig.text(0.5, 0.005, f"RelValSingleMuPt10, 500 events, {REL}. Prompt muons (r_vtx < 1 cm, pT > 2 GeV), 1.24 < |eta| < 2.4, 444 muons.\n"
         "Lost = no release SA muon within dR 0.1 of the position at ME2 (else ME1). Nearest = valid, bunch crossing 0, "
         "vertex-constrained EMTF++ track nearest in dR, within dR 0.3.\nLost list and its scores from the independent check (check/lost_endcap_tracks.csv).",
         ha="center", fontsize=7.5, color="#444444")
fig.tight_layout(rect=(0, 0.08, 1, 0.95))
save(fig, "plot2_relevance_nearest_track")

# ------------------------------------------------------------------ plot 4: barrel stub eta field
st = pd.read_csv(V1 + "/tables-v1/gmt_stubs.csv")
dt = st[(st.type == 1) & (st.bx == 0)].copy()
tpall = pd.DataFrame(rows)
tpall = tpall[(np.hypot(tpall.tp_vx, tpall.tp_vy) < 1) & (tpall.tp_pt > 2)]
tpg = {k: g for k, g in tpall.groupby(["run", "lumi", "evt"])}
RST = {1: 445., 2: 526., 3: 635., 4: 730.}
out = []
for s in dt.itertuples():
    g = tpg.get((s.run, s.lumi, s.evt))
    if g is None:
        continue
    dp = np.abs(dphi(g.tp_phi.values, s.phi1)); i = int(np.argmin(dp))
    if dp[i] >= 0.3:
        continue
    out.append(dict(run=s.run, lumi=s.lumi, evt=s.evt, station=s.depth, etaQuality=s.etaQuality, phi1=s.phi1,
                    eta_field=s.eta1, eta_from_z=np.arcsinh(s.eta1 / RST[s.depth]) if s.depth in RST else np.nan,
                    mu_eta=g.tp_eta.values[i], mu_dphi=dp[i]))
D4 = pd.DataFrame(out)
D4.to_csv(f"{OUT}/data/plot4_dt_stub_eta_field.csv", index=False)
n_pass = int((np.abs(D4.eta_field - D4.mu_eta) < 0.3).sum())
n_pass_z = int((np.abs(D4.eta_from_z - D4.mu_eta) < 0.3).sum())
ovl = D4.mu_eta.abs() >= 0.83
n_ov, n_ov_pass = int(ovl.sum()), int((ovl & (np.abs(D4.eta_field - D4.mu_eta) < 0.3)).sum())
n_ov_pass_z = int((ovl & (np.abs(D4.eta_from_z - D4.mu_eta) < 0.3)).sum())
print(f"   paired with overlap muons (|eta| >= 0.83): {n_ov}, field passes {n_ov_pass}, asinh(z/R) passes {n_ov_pass_z}; "
      f"field values of the passing stubs {sorted(set(D4.eta_field[np.abs(D4.eta_field - D4.mu_eta) < 0.3].round(4)))}")
print(f"== plot4: DT stubs bx0 {len(dt)} (all bx {int((st.type == 1).sum())}), eta1 range {dt.eta1.min()} to {dt.eta1.max()}; "
      f"with a prompt muon within dphi 0.3: {len(D4)}; |field - mu eta| < 0.3: {n_pass}; |asinh(z/R) - mu eta| < 0.3: {n_pass_z}")
fig, axs = plt.subplots(1, 2, figsize=(12, 5.4))
for ax, yv, yl, npss, nov in [(axs[0], "eta_field", "Value in the stub eta field offline_eta1 (holds z in cm)", n_pass, n_ov_pass),
                              (axs[1], "eta_from_z", "asinh(z / R_station), as in the bypass", n_pass_z, n_ov_pass_z)]:
    for stn, c in zip([1, 2, 3, 4], ["#257de0", "#f47230", "#00b894", "#6a4ce2"]):
        d = D4[D4.station == stn]
        ax.scatter(d.mu_eta, d[yv], s=7, color=c, alpha=0.7, lw=0, label=f"MB{stn}, {len(d)} stubs")
    x = np.linspace(-1.3, 1.3, 2)
    ax.fill_between(x, x - 0.3, x + 0.3, color="#191919", alpha=0.18, lw=0, label="|field - muon eta| < 0.3 (association window)")
    ax.set_xlim(-1.3, 1.3)
    ax.set_xlabel("Simulated muon eta (prompt muon nearest in phi, |dphi| < 0.3)")
    ax.set_ylabel(yl)
    ax.set_title(f"Inside the window: {npss} of {len(D4)} stubs, {nov} of {n_ov} next to overlap muons (|eta| > 0.83)", fontsize=8.5)
    ax.legend(fontsize=7, frameon=False, loc="upper left", markerscale=2)
axs[0].set_ylim(-700, 700)
axs[1].set_ylim(-1.6, 1.6)
fig.suptitle("Barrel DT stubs as the GMT translator reads them. The eta field holds z in cm, so the |deta| < 0.3 test passes only by accident near z = 0", fontsize=10)
fig.text(0.5, 0.005, f"RelValSingleMuPt10, 500 events, {REL}. GMT stubs (l1tStubsGmt:tps, hybrid copies) of type DT in bunch crossing 0, "
         "each paired with the\nprompt simulated muon (r_vtx < 1 cm, pT > 2 GeV) nearest in phi. "
         "The translator compares the field with the OMTF candidate eta. Here the simulated muon eta stands in for it. Stubs from pileup muons may enter.\n"
         f"Left y range -700 to 700 cm covers all values. Horizontal bands are stubs without a theta segment (etaQuality 0, all MB4 and {int(((D4.etaQuality == 0) & (D4.station < 4)).sum())} in MB1 to MB3), which carry the chamber centre z.",
         ha="center", fontsize=7.5, color="#444444")
fig.tight_layout(rect=(0, 0.10, 1, 0.94))
save(fig, "plot4_dt_stub_eta_field")

# ------------------------------------------------------------------ plot 5: KMTF vertex phi released vs fixed
LSB = np.pi / 2 ** 17
fig, axs = plt.subplots(2, 2, figsize=(10.5, 6.8), sharex="row")
k5 = []
for j, (s, fn, nev) in enumerate([("SingleMuPt10", "singlemu10", 100), ("ZMM", "zmm", 84)]):
    t = pd.read_csv(f"{KM}/{fn}_tracks.csv")
    u = t[(t.coll == "prompt") & t.gen_pt.notna()].copy()
    for v in ["rel", "fix"]:
        u[f"qdphi_{v}"] = u.gen_q * (((u[f"{v}_phiAtVertex"] * LSB - u.gen_phi) + np.pi) % (2 * np.pi) - np.pi)
    k5.append(u[["run", "lumi", "event", "itrk", "gen_pt", "gen_eta", "gen_q", "qdphi_rel", "qdphi_fix"]].assign(sample=s))
    closer = int((u.qdphi_fix.abs() < u.qdphi_rel.abs()).sum())
    q95 = {v: np.quantile(u[f"qdphi_{v}"].abs(), 0.95) for v in ["rel", "fix"]}
    med = {v: np.median(u[f"qdphi_{v}"]) for v in ["rel", "fix"]}
    print(f"== plot5 {s}: prompt tracks {int((t.coll == 'prompt').sum())}, matched {len(u)}; median rel {med['rel']:+.3f} fix {med['fix']:+.3f}; "
          f"|.| q95 rel {q95['rel']:.3f} fix {q95['fix']:.3f}; fix closer {closer}/{len(u)}")
    for row, (lo, hi, w) in enumerate([(-np.pi, np.pi, 0.1), (-0.5, 0.5, 0.02)]):
        ax = axs[row, j]
        bins = np.arange(lo, hi + 1e-9, w) if row else np.linspace(-np.pi, np.pi, 64)
        for v, c, lab in [("rel", "#257de0", "Released (aPhi[0] wraps to 1.653)"), ("fix", "#f47230", "Fixed (5.653)")]:
            x = u[f"qdphi_{v}"]
            ax.hist(x, bins=bins, histtype="step", color=c, lw=1.8,
                    label=f"{lab}, median {med[v]:+.3f}, 95% of |.| below {q95[v]:.3f}")
            if row:
                nlo, nhi = int((x < lo).sum()), int((x >= hi).sum())
                ax.text(0.98, 0.80 - (0.07 if v == "fix" else 0), f"{lab.split(' (')[0]}: {nlo} below {lo}, {nhi} above {hi}",
                        transform=ax.transAxes, ha="right", fontsize=7, color=c)
        ax.axvline(0, color="#999999", lw=0.8)
        ax.set_ylim(0, ax.get_ylim()[1] * (1.45 if row == 0 else 1.15))
        ax.set_xlim(lo, hi)
        ax.set_xlabel("charge x (KMTF vertex phi - generator phi) [rad]" + ("  (zoom, bins of 0.02)" if row else "  (full range -pi to pi, 63 bins)"))
        ax.set_ylabel("Tracks")
        if row == 0:
            ax.set_title(f"{s}, {nev} events, {len(u)} matched prompt-list tracks. Fixed closer for {closer} of {len(u)}", fontsize=8.5)
            ax.legend(fontsize=7, frameon=False, loc="upper left")
pd.concat(k5).to_csv(f"{OUT}/data/plot5_kmtf_vertex_phi.csv", index=False)
fig.suptitle("KMTF phi at the vertex, released against aPhi[0] fixed. Only phiAtVertex changes, no SA muon changes", fontsize=10)
fig.text(0.5, 0.005, f"{REL}. KMTF rerun from the stored stubs, prompt list. Track matched to the generator muon nearest in eta among those within "
         "0.5 rad of its phi at the muon stations.\nSingleMuPt10 is one file (100 events), ZMM one file (84 events). Small samples, meant to "
         "show sign and size.", ha="center", fontsize=7.5, color="#444444")
fig.tight_layout(rect=(0, 0.06, 1, 0.95))
save(fig, "plot5_kmtf_vertex_phi")

# ------------------------------------------------------------------ plot 6: unmatched SA per event by track finder
VARS6 = ["rel", "r120", "r0", "bz", "om0", "r120bz"]
SHORT = {"rel": "Released", "r120": "Rel >= 120", "r0": "No rel cut", "bz": "Stub eta\nfrom z", "om0": "No OMTF\nstub req.",
         "r120bz": "Rel >= 120\n+ eta from z"}
rows6 = []
for s, (nev, mu, um) in DATA.items():
    for c in VARS6:
        for tf in ["barrel", "overlap", "endcap"]:
            d = um[(um.coll == c) & (um.tf == tf)]
            rows6.append(dict(sample=s, events=nev, variant=c, tf=tf, n_sa=len(d), n_unmatched=int((~d.matched).sum()),
                              per_event=(~d.matched).sum() / nev))
T6 = pd.DataFrame(rows6); T6.to_csv(f"{OUT}/data/plot6_unmatched_per_event.csv", index=False)
fig, axs = plt.subplots(1, 3, figsize=(13, 4.8), sharey=True)
TFL = {"barrel": "KMTF (barrel)", "overlap": "OMTF (overlap)", "endcap": "EMTF++ (endcap)"}
for ax, s in zip(axs, DATA):
    nev = DATA[s][0]
    x = np.arange(len(VARS6)); bottom = np.zeros(len(VARS6))
    for tf in ["barrel", "overlap", "endcap"]:
        y = np.array([T6[(T6["sample"] == s) & (T6.variant == c) & (T6.tf == tf)].per_event.iloc[0] for c in VARS6])
        ax.bar(x, y, bottom=bottom, width=0.62, color=TFC[tf], edgecolor="white", linewidth=1.5, label=TFL[tf])
        bottom += y
    for i, c in enumerate(VARS6):
        n = int(T6[(T6["sample"] == s) & (T6.variant == c)].n_unmatched.sum())
        ax.text(i, bottom[i] + 0.015, f"{bottom[i]:.3f}\n({n})", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels([SHORT[c] for c in VARS6], fontsize=7.5)
    ax.set_title(f"{s}, {nev} events, {REL}", fontsize=9)
    ax.grid(axis="x", visible=False)
axs[0].set_ylabel("Unmatched SA muons per event")
axs[0].set_ylim(0, 1.15)
axs[0].legend(fontsize=7.5, frameon=False, loc="upper right", title="Track finder of the SA muon", title_fontsize=7.5)
fig.suptitle("Cost of each bypass variant. Unmatched SA muons per event (total and count above each bar)", fontsize=10)
fig.text(0.5, 0.005, "Unmatched = SA prompt muon with no simulated muon (pT > 0.5 GeV, any vertex) whose position at ME1, ME2, MB1 or MB2 lies "
         "within dR 0.3.\nSimulated muons are those of the signal interaction only, so muons from the 200 pileup interactions count as unmatched. "
         "An upper bound on fakes. Trigger rates not measured.", ha="center", fontsize=7.5, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 0.95))
save(fig, "plot6_unmatched_per_event")

# ------------------------------------------------------------------ counts for comparison with the checked numbers
print("\n== region totals found/N (compare check2 results-*.txt)")
for s, (nev, mu, um) in DATA.items():
    m = mu[mu.hasref]
    for reg in ["barrel", "overlap", "endcap"]:
        d = m[m.reg == reg]
        print(f"  {s:13s} {reg:8s} " + "  ".join(f"{c}={int((d['n_' + c] > 0).sum())}/{len(d)}" for c in VARLAB)
              + "   dup: " + " ".join(f"{c}={int((d['n_' + c] > 1).sum())}" for c in VARLAB))
    for c in VARLAB:
        d = um[um.coll == c]
        print(f"  {s:13s} unmatched {c:7s} total {int((~d.matched).sum())} ({(~d.matched).sum() / nev:.3f}/ev) by tf "
              + str({tf: int((~d[d.tf == tf].matched).sum()) for tf in ['barrel', 'overlap', 'endcap']})
              + " all SA " + str({tf: int((d.tf == tf).sum()) for tf in ['barrel', 'overlap', 'endcap']}))
print("\n== check2 bins (endcap 1.24-1.6, 1.6-2.0, 2.0-2.2, 2.2-2.4; overlap bins as plot 3)")
for s in ["SingleMuPt10", "ZMM"]:
    print(eff_table(DATA[s][1], [1.24, 1.6, 2.0, 2.2, 2.4], ["rel", "r120", "r0"]).assign(sample=s)[["sample", "lo", "hi", "variant", "found", "N"]].to_string(index=False))
print("\n== plot 1 table"); print(T1[["sample", "lo", "hi", "variant", "found", "N"]].to_string(index=False))
print("\n== plot 3 table"); print(T3[["sample", "lo", "hi", "variant", "found", "N"]].to_string(index=False))
