"""roc_b1.py (23 Dec 2026): ROC curves for the IsoMu isolation working point, his 11:3x PT "we will need to look at the ROC curve" (relayed).
usage: roc_b1.py <dir of ext_b1 json files> <out prefix>            NOT CHECKED until a blind recompute.
Definitions, legs, regions, classes, variables and the even/odd split are those of ana_b1.py, executed from it (its head, before the scan).
Curves on ODD events, the same denominators as b1_scan_5815a3c.md (muons that reached the isolation step, prompt = signal,
b/c/light/pileup/hadron/other = background):
  track only (R03, MuhltTrackIso): every cut value scanned on odd events (no cut is derived, so no split needed).
  track + calorimeter: for target prompt efficiencies 0.50..0.995, the (track, calo) pair and the calorimeter variable are derived on even
    events exactly as ana_b1.py does, and evaluated on odd events (one point per target, joined).
Bands: 68 % Clopper-Pearson on the background rejection, drawn at each point. Markers: today's menu cut (muhltIso025) and the 0.97 target point.
"""
import sys, math
src = open(__file__.replace("roc_b1.py", "ana_b1.py")).read()
head = src.split('print("# B1')[0]
_out = sys.argv[2]; sys.argv = [sys.argv[0], sys.argv[1]]
exec(head)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
def cpi(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return lo, hi
def combo(tf, cf, sig0, bkg0, tgt):
    se = [(tf(m), cf(m)) for m in sig0]; be = [(tf(m), cf(m)) for m in bkg0]; best = None
    for a in np.unique(np.quantile([x[0] for x in se], np.linspace(tgt, 1, 21), method="higher")):
        rest = [x[1] for x in se if x[0] < a + 1e-9]
        need = tgt * len(se) / max(1, len(rest))
        if need > 1: continue
        b = np.quantile(rest, need, method="higher") + 1e-9
        rej = sum(not (x[0] < a + 1e-9 and x[1] < b) for x in be) / len(be)
        if best is None or rej > best[0]: best = (rej, a + 1e-9, b)
    return best
plt.rcParams.update({"font.size": 22})
fig, axs = plt.subplots(2, 2, figsize=(24, 23))
COL = {"track R03": "tab:blue", "track MuhltTrackIso": "tab:orange"}
TG = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.93, 0.95, 0.96, 0.97, 0.98, 0.99, 0.995]
tab = open(_out + ".txt", "w")
for ax, (leg, region) in zip(axs.flat, itertools.product(("IsoMu24", "IsoMu20"), ("barrel", "endcap"))):
    R = [m for m in M if (leg, region) in legs(m)]
    sig = {p: [m for m in R if m["cls"] == "prompt" and m["par"] == p] for p in (0, 1)}
    bkg = {p: [m for m in R if m["cls"] in BKG and m["par"] == p] for p in (0, 1)}
    ns, nb = len(sig[1]), len(bkg[1])
    calo = calo_vars(region)
    for tname, tf in TRK.items():
        s = np.array([tf(m) for m in sig[1]]); b = np.array([tf(m) for m in bkg[1]])
        cuts = np.unique(np.concatenate([s, b, [s.max() + 1, -1.]]))
        E, Rj, lo, hi = [], [], [], []
        for c in cuts:
            ks = int((s < c + 1e-12).sum()); kb = int((b >= c + 1e-12).sum())
            E.append(ks / ns); Rj.append(kb / nb); l, h = cpi(kb, nb); lo.append(l); hi.append(h)
        o = np.argsort(E, kind="stable"); E, Rj, lo, hi = (np.array(x)[o] for x in (E, Rj, lo, hi))
        ax.step(E, Rj, where="post", color=COL[tname], lw=3, label="%s only" % tname[6:])
        ax.fill_between(E, lo, hi, step="post", color=COL[tname], alpha=0.15)
        # combined with the calorimeter
        pts = []
        for tgt in TG:
            if len(sig[0]) < 20 or len(bkg[0]) < 5: break
            cands = []
            for cname, cf in calo.items():
                c = best1(np.array([cf(m) for m in sig[0]]), None, tgt)
                cands.append((sum(cf(m) >= c for m in bkg[0]) / len(bkg[0]), cname, cf))
            _, cname, cf = max(cands, key=lambda y: y[0])
            bst = combo(tf, cf, sig[0], bkg[0], tgt)
            if not bst: continue
            ps = lambda m: tf(m) < bst[1] and cf(m) < bst[2]
            ks = sum(ps(m) for m in sig[1]); kb = sum(not ps(m) for m in bkg[1])
            pts.append((ks / ns, kb / nb) + cpi(kb, nb) + (tgt, cname))
            tab.write("%s %s %s+calo target %.3f calo '%s' cuts %.4f %.4f prompt %d/%d bkg rejected %d/%d\n" % (leg, region, tname, tgt, cname, bst[1], bst[2], ks, ns, kb, nb))
        if pts:
            P = np.array([p[:4] for p in pts], dtype=float)
            ax.errorbar(P[:, 0], P[:, 1], yerr=[P[:, 1] - P[:, 2], P[:, 3] - P[:, 1]], color=COL[tname], ls="--", marker="s", ms=10, lw=2.5, capsize=5,
                        label="%s + calorimeter (%s)" % (tname[6:], "B1 ECAL+HCAL" if region == "barrel" else "HGCAL depth"))
        # 0.97 point, track only, derived on even
        c97 = best1(np.array([tf(m) for m in sig[0]]), None, 0.97)
        ks = int((s < c97).sum()); kb = int((b >= c97).sum())
        ax.plot(ks / ns, kb / nb, marker="*", ms=30, color=COL[tname], mec="k", ls="none")
        tab.write("%s %s %s only 0.97-even cut %.4f prompt %d/%d bkg rejected %d/%d\n" % (leg, region, tname, c97, ks, ns, kb, nb))
    ks = sum(bool(m["iso025"]) for m in sig[1]); kb = sum(not m["iso025"] for m in bkg[1])
    ax.plot(ks / ns, kb / nb, marker="o", ms=20, color="k", ls="none", label="today's menu cut (barrel: MuhltTrackIso < 0.25,\nendcap: MuhltTrackIso < 0.15 and HGCAL depth < 0.738)")
    tab.write("%s %s menu today prompt %d/%d bkg rejected %d/%d\n" % (leg, region, ks, ns, kb, nb))
    ax.plot([], [], marker="*", ms=26, color="grey", mec="k", ls="none", label="cut set at 97 % on even events")
    etxt = "|eta| < 1.5" if region == "barrel" else ("1.5 < |eta| < 2.4" if leg == "IsoMu24" else "1.5 < |eta| < 2.1")
    ptxt = "L3 pT > 24 GeV, L1 TkMu22 fired + matched" if leg == "IsoMu24" else "L3 pT > 20 GeV, L1 TkMu > 18 GeV matched"
    ax.set_title("%s leg, %s, %s\n%s" % (leg, region, etxt, ptxt), fontsize=24)
    ax.text(0.02, 0.03, "odd events: %d prompt, %d background muons\n(background: b %d, c %d, other %d)" % (ns, nb,
            sum(m["cls"] == "b" for m in bkg[1]), sum(m["cls"] == "c" for m in bkg[1]), sum(m["cls"] not in ("b", "c") for m in bkg[1])),
            transform=ax.transAxes, fontsize=22, va="bottom")
    ax.set_xlim(0, 1.0); ax.set_ylim(0, 1.0); ax.grid(alpha=0.4)
    ax.set_xlabel("prompt muon efficiency", fontsize=24); ax.set_ylabel("background muon rejection", fontsize=24)
fig.suptitle("Muon isolation ROC, muons that reached the isolation step. qcd50+qcd80+tt+W+ZMM, PU200, D128, CMSSW_20_1_0_pre5, ours with release isolation filled.\n"
             "Bands: 68 % Clopper-Pearson on the rejection. Isolation / muon pT. NOT CHECKED.", fontsize=22)
h, l = axs.flat[0].get_legend_handles_labels(); h2, l2 = axs.flat[1].get_legend_handles_labels()
fig.legend(h + h2[-2:], [x.replace("(B1 ECAL+HCAL)", "(barrel, B1 ECAL+HCAL)") for x in l] + [x.replace("(HGCAL depth)", "(endcap, HGCAL depth)") for x in l2[-2:]], loc="lower center", ncol=2, fontsize=21, frameon=False)
fig.tight_layout(rect=(0, 0.12, 1, 0.95)); fig.savefig(_out + ".png", dpi=60)
# zoom panel set: the working region
for ax in axs.flat: ax.set_xlim(0.85, 1.0); ax.set_ylim(0.4, 1.0)
fig.savefig(_out + "_zoom.png", dpi=60)
print("wrote", _out + ".png", _out + "_zoom.png", _out + ".txt")
