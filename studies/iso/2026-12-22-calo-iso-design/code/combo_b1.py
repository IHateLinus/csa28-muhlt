"""combo_b1.py (23 Dec 2026): a real combination of track and calorimeter isolation, his "we need to combine calo & trk iso" and
"not just pile them on" (relayed by hltmenu). usage: combo_b1.py <ext_b1 json dir> <out prefix>      NOT CHECKED until a blind recompute.
Definitions (legs, regions, classes, even/odd) from ana_b1.py, executed from its head.
Track = release R03 sum (his working point B). Calorimeter: barrel B1 = ECAL + HCAL PF cluster pT in dR < 0.3, no veto, no threshold, no rho
  subtraction (the B1 setting the scan picked at every target); endcap = the menu's HGCAL depth sumSub (rho-subtracted).
(a) S_w = (track + w x calo) / pT. w on a grid 0..3 (step 0.05), chosen on EVEN events: highest background rejection at 97 % prompt efficiency.
    ROC of S_w (that w) on ODD events against track alone; the stacked two-cut case (ana_b1 method, set on even) as a reference line.
(b) The track/pT vs calo/pT plane, prompt and background muons, all events, with the line S_w = cut (97 % on even) and track/pT = 0.1.
"""
import sys
src = open(__file__.replace("combo_b1.py", "ana_b1.py")).read(); _out = sys.argv[2]; sys.argv = sys.argv[:2]
exec(src.split('print("# B1')[0])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def cpi(k, n):
    return (beta.ppf(0.16, k, n - k + 1) if k > 0 else 0., beta.ppf(0.84, k + 1, n - k) if k < n else 1.)
trk = lambda m: m["r03"] / m["pt"]
def calo(region):
    if region == "barrel": return lambda m: b1(m, 0., 0, 0)
    return lambda m: (m["hgsub"] if m["hgsub"] is not None else 0.) / m["pt"]
def roc(sv, bv):
    sv = np.asarray(sv); bv = np.asarray(bv); cuts = np.unique(np.concatenate([sv, bv, [sv.max() + 1, sv.min() - 1]]))
    E = np.array([(sv < c + 1e-12).mean() for c in cuts]); kb = np.array([(bv >= c + 1e-12).sum() for c in cuts])
    o = np.argsort(E, kind="stable"); return E[o], kb[o] / len(bv), kb[o]
W = np.round(np.arange(0, 3.0001, 0.05), 2)
plt.rcParams.update({"font.size": 22})
fa, axa = plt.subplots(2, 2, figsize=(24, 22)); fb, axb = plt.subplots(2, 2, figsize=(24, 30)); fw, axw = plt.subplots(2, 2, figsize=(24, 18))
tab = open(_out + ".txt", "w")
for k, (leg, region) in enumerate(itertools.product(("IsoMu24", "IsoMu20"), ("barrel", "endcap"))):
    R = [m for m in M if (leg, region) in legs(m)]; cf = calo(region)
    sig = {p: [m for m in R if m["cls"] == "prompt" and m["par"] == p] for p in (0, 1)}
    bkg = {p: [m for m in R if m["cls"] in BKG and m["par"] == p] for p in (0, 1)}
    ns, nb = len(sig[1]), len(bkg[1])
    etxt = "|eta| < 1.5" if region == "barrel" else ("1.5 < |eta| < 2.4" if leg == "IsoMu24" else "1.5 < |eta| < 2.1")
    ptxt = "L3 pT > 24 GeV" if leg == "IsoMu24" else "L3 pT > 20 GeV, L1 TkMu > 18 GeV"
    cname = "ECAL+HCAL PF clusters, dR<0.3" if region == "barrel" else "HGCAL depth, rho-subtracted"
    # (a) choose w on even
    rej_w = []
    for w in W:
        se = np.array([trk(m) + w * cf(m) for m in sig[0]]); c = best1(se, None, 0.97)
        rej_w.append(np.mean([trk(m) + w * cf(m) >= c for m in bkg[0]]))
    rej_w = np.array(rej_w); wb = W[int(np.argmax(rej_w))]   # first w at the maximum (smallest w on ties)
    c97 = best1(np.array([trk(m) + wb * cf(m) for m in sig[0]]), None, 0.97)
    tab.write("%s %s even rejection at 97%% vs w: %s\n" % (leg, region, " ".join("%.2f:%d/%d" % (w, round(r * len(bkg[0])), len(bkg[0])) for w, r in zip(W, rej_w))))
    tab.write("%s %s chosen w %.2f cut %.4f\n" % (leg, region, wb, c97))
    ax = axw.flat[k]; ax.plot(W, rej_w, "o-", lw=3, ms=8); ax.axvline(wb, color="r", ls="--", lw=2, label="chosen w = %.2f" % wb)
    ax.set_xlabel("weight w of the calorimeter sum"); ax.set_ylabel("background rejection at 97 %% (even, %d bkg)" % len(bkg[0]), fontsize=21)
    ax.set_title("%s leg, %s, %s" % (leg, region, etxt), fontsize=24); ax.set_ylim(0, 1); ax.grid(alpha=.4); ax.legend(loc="lower right")
    # ROCs on odd
    ax = axa.flat[k]
    for name, f, col in (("track R03 alone", trk, "tab:blue"), ("(track + w x calo) / pT, w set on even (value in title)", lambda m: trk(m) + wb * cf(m), "tab:red")):
        E, Rj, kb = roc([f(m) for m in sig[1]], [f(m) for m in bkg[1]])
        lo, hi = zip(*[cpi(x, nb) for x in kb])
        ax.step(E, Rj, where="post", color=col, lw=3, label=name); ax.fill_between(E, lo, hi, step="post", color=col, alpha=.15)
    sv = np.array([trk(m) + wb * cf(m) for m in sig[1]]); bv = np.array([trk(m) + wb * cf(m) for m in bkg[1]])
    ks, kbb = int((sv < c97).sum()), int((bv >= c97).sum())
    ax.plot(ks / ns, kbb / nb, "*", ms=30, color="tab:red", mec="k", label="weighted sum, cut set at 97 % on even")
    tab.write("%s %s weighted sum at 97%%-even cut: prompt %d/%d bkg rejected %d/%d\n" % (leg, region, ks, ns, kbb, nb))
    ks1 = sum(trk(m) < 0.1 for m in sig[1]); kb1 = sum(trk(m) >= 0.1 for m in bkg[1])
    ax.plot(ks1 / ns, kb1 / nb, "D", ms=18, color="tab:blue", mec="k", label="track R03 < 0.1 (his 11:51 choice)")
    tab.write("%s %s track R03 < 0.1: prompt %d/%d bkg rejected %d/%d\n" % (leg, region, ks1, ns, kb1, nb))
    # stacked reference: ana_b1 method with this calo variable, targets
    pts = []
    for tgt in (0.9, 0.93, 0.95, 0.96, 0.97, 0.98, 0.99):
        se = [(trk(m), cf(m)) for m in sig[0]]; be = [(trk(m), cf(m)) for m in bkg[0]]; best = None
        for a in np.unique(np.quantile([x[0] for x in se], np.linspace(tgt, 1, 21), method="higher")):
            rest = [x[1] for x in se if x[0] < a + 1e-9]; need = tgt * len(se) / max(1, len(rest))
            if need > 1: continue
            bb = np.quantile(rest, need, method="higher") + 1e-9
            rj = sum(not (x[0] < a + 1e-9 and x[1] < bb) for x in be) / len(be)
            if best is None or rj > best[0]: best = (rj, a + 1e-9, bb)
        ps = lambda m: trk(m) < best[1] and cf(m) < best[2]
        pts.append((sum(ps(m) for m in sig[1]) / ns, sum(not ps(m) for m in bkg[1]) / nb))
    pts = np.array(sorted(pts)); ax.plot(pts[:, 0], pts[:, 1], ":", color="grey", lw=3, marker="s", ms=8, label="reference: two stacked cuts (set on even)")
    ax.set_xlim(0.85, 1); ax.set_ylim(0.4, 1); ax.grid(alpha=.4)
    ax.set_xlabel("prompt muon efficiency"); ax.set_ylabel("background muon rejection")
    ax.set_title("%s leg, %s, %s, %s\ncalo: %s, w = %.2f" % (leg, region, etxt, ptxt, cname, wb), fontsize=22)
    ax.text(0.02, 0.03, "odd events: %d prompt, %d background" % (ns, nb), transform=ax.transAxes, fontsize=21)
    # (b) plane, all events
    ax = axb.flat[k]; XM, YL, YM = 0.5, (-0.3 if region == "endcap" else 0.), 1.5
    for lab, grp, sty in (("prompt", [m for m in R if m["cls"] == "prompt"], dict(s=10, c="tab:green", alpha=.35)),
                          ("background (b, c, other)", [m for m in R if m["cls"] in BKG], dict(s=70, c="tab:red", marker="x", lw=2))):
        x = np.array([trk(m) for m in grp]); y = np.array([cf(m) for m in grp])
        ov = (x > XM) | (y > YM) | (y < YL)
        ax.scatter(np.clip(x, 0, XM), np.clip(y, YL, YM), label="%s: %d muons, %d outside the axes (drawn on the edge)" % (lab, len(x), ov.sum()), **sty)
    xx = np.linspace(0, XM, 50)
    if wb > 0: ax.plot(xx, (c97 - xx) / wb, "r--", lw=3, label="(track + %.2f calo)/pT = %.3f (97 %% on even)" % (wb, c97))
    else: ax.axvline(c97, color="r", ls="--", lw=3, label="w = 0: track/pT = %.3f (97 %% on even)" % c97)
    ax.axvline(0.1, color="tab:blue", lw=3, label="track/pT = 0.1")
    ax.set_xlim(-0.01, XM + 0.01); ax.set_ylim(YL - 0.02, YM + 0.02); ax.grid(alpha=.4)
    ax.set_xlabel("track R03 sum / pT"); ax.set_ylabel("calorimeter sum / pT")
    ax.set_title("%s leg, %s, %s\ncalo: %s" % (leg, region, etxt, cname), fontsize=22); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), fontsize=19, ncol=1)
h, l = axa.flat[0].get_legend_handles_labels(); fa.legend(h, [x.replace(" x calo", " x calo") for x in l], loc="lower center", ncol=2, fontsize=20, frameon=False)
for f, t in ((fa, "Track + calorimeter combined isolation: weighted sum ROC"), (fb, "Track vs calorimeter isolation plane, all events (even and odd)"), (fw, "Choice of the calorimeter weight on even events")):
    f.suptitle("%s. qcd50+qcd80+tt+W+ZMM, PU200, D128, CMSSW_20_1_0_pre5.%s NOT CHECKED.\nBarrel calo sum has no pileup correction. Endcap HGCAL depth sum is rho-subtracted." % (t, " Bands 68 %% CP." if f is fa else ""), fontsize=21)
fa.tight_layout(rect=(0, 0.06, 1, 0.95)); fb.tight_layout(rect=(0, 0, 1, 0.95)); fw.tight_layout(rect=(0, 0, 1, 0.93))
fa.savefig(_out + "_roc.png", dpi=60); fb.savefig(_out + "_plane.png", dpi=60); fw.savefig(_out + "_w.png", dpi=60)
print("wrote", _out + "_roc.png", _out + "_plane.png", _out + "_w.png", _out + ".txt")
