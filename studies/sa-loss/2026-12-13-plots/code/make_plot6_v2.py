#!/usr/bin/env python3
# plot6 v2 (13 Dec 2026). Redraw of plot6_unmatched_per_event from its saved table data/plot6_unmatched_per_event.csv
# (written by make_plots.py, numbers unchanged). Why: in v1 the white 1.5 pt segment edges hid the smallest segments
# (EMTF++ 0.006 per event in SingleMuPt10 Released and Stub eta from z), so the bar tops sat below the printed totals.
# v2 draws the segments without edges, prints the total above each bar, and uses larger fonts for slides.
# Usage: python3 make_plot6_v2.py <dir with data/ and where the png goes>
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = sys.argv[1]
plt.rcParams.update({"font.size": 14, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#dddddd", "axes.axisbelow": True})
T6 = pd.read_csv(f"{OUT}/data/plot6_unmatched_per_event.csv")
VARS6 = ["rel", "r120", "r0", "bz", "om0", "r120bz"]
SHORT = {"rel": "Released", "r120": "Rel. 120", "r0": "No rel.\ncut", "bz": "Stub eta\nfrom z", "om0": "No OMTF\nstub req.",
         "r120bz": "Both\nchanges"}
TFC = {"barrel": "#257de0", "overlap": "#f47230", "endcap": "#00b894"}
TFL = {"barrel": "KMTF", "overlap": "OMTF", "endcap": "EMTF++"}
REL = "CMSSW_20_1_0_pre5, PU200, D128"
fig, axs = plt.subplots(1, 3, figsize=(16, 6.4), sharey=True)
for ax, s in zip(axs, ["SingleMuPt10", "ZMM", "TTbar"]):
    d = T6[T6["sample"] == s]; nev = int(d.events.iloc[0])
    x = np.arange(len(VARS6)); bottom = np.zeros(len(VARS6))
    for tf in ["barrel", "overlap", "endcap"]:
        y = np.array([d[(d.variant == c) & (d.tf == tf)].per_event.iloc[0] for c in VARS6])
        ax.bar(x, y, bottom=bottom, width=0.66, color=TFC[tf], linewidth=0, label=TFL[tf])
        bottom += y
    for i, c in enumerate(VARS6):
        n = int(d[d.variant == c].n_unmatched.sum())
        ax.text(i, bottom[i] + 0.015, f"{bottom[i]:.2f}", ha="center", va="bottom", fontsize=13)
    ax.set_xticks(x); ax.set_xticklabels([SHORT[c] for c in VARS6], fontsize=12)
    ax.set_title(f"{s}, {nev} events", fontsize=15)
    ax.grid(axis="x", visible=False)
axs[0].set_ylabel("Unmatched SA muons per event")
axs[0].set_ylim(0, 1.1)
axs[0].legend(fontsize=13, frameon=False, loc="upper right", title="Track finder", title_fontsize=13)
fig.suptitle("Unmatched SA muons per event for each bypass variant, stacked by track finder, total above each bar. " + REL, fontsize=13.5)
fig.text(0.5, 0.005, "Unmatched means no simulated muon of the signal interaction (pT > 0.5 GeV) within dR 0.3 at ME1, ME2, MB1 or MB2. "
         "Pileup muons count as unmatched,\nso this is an upper bound on fakes. Rel. 120 is relevance at least 120. Both changes is relevance at least 120 "
         "and barrel stub eta from z. Trigger rates not measured.", ha="center", fontsize=11.5, color="#444444")
fig.tight_layout(rect=(0, 0.07, 1, 0.95))
fig.savefig(f"{OUT}/plot6_unmatched_per_event_v2.png", dpi=110); fig.savefig(f"{OUT}/plot6_unmatched_per_event_v2.pdf")
# totals for the comparison with v1 (printed labels) and the gmt-bypass table
for s in ["SingleMuPt10", "ZMM", "TTbar"]:
    d = T6[T6["sample"] == s]
    print(s, " ".join(f"{c}={d[d.variant == c].per_event.sum():.3f}({int(d[d.variant == c].n_unmatched.sum())})" for c in VARS6))
