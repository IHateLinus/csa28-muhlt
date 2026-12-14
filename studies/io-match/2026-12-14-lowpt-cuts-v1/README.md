# First cut-based low-pT selection against fakes, inside-out seeded by L1 tracker muons (14 Dec 2026). NOT CHECKED, candidate

Request. A. Yagil 14 Dec 2026 ~14:50 PT, "do all in parallel" (item 3, first cut-based low-pT selection, a baseline for a later small BDT at equal efficiency).
Low-pT edge 10 GeV (~14:15 PT, "10 seemed reasonable if not lower. It also seems a pT dependense below that is not silly").
Decays in flight and pileup muons are background (~13:38 PT, "I would NOT add them as signal").
No operating point is chosen here. That is his decision.

## Question
For tracks of 2-10 GeV in the cone of an L1 tracker muon, which cuts on the muon-system and L1 quantities remove background
from MinBias while keeping prompt signal muons, and what does the efficiency against background per event look like by region and pT?

## Samples
CMSSW_20_1_0_pre5, PU200, D128, ntuple probe-v11b (|dx| window 50 cm).
- Real: BsToMuMu pilot /ceph/users/yagil/muhlt/probe-v11b-pilot/bstomumu_numEvent500.root, 500 events.
- Background: MinBias /ceph/users/yagil/muhlt/probe-v11b-minbias-v1/RelValMinBias_14TeV/*.root, 5 files, 500 events.
- Cross-checks only: SingleMuPt10 (500 events) and ZMM (435) in the same pilot folder (real muons at 5-10 GeV), and the non-real candidates of BsToMuMu (pileup in a signal sample).
Even/odd split by event number evt (as in the y-conditions study): BsToMuMu 254/246, MinBias 250/250, SingleMuPt10 250/250, ZMM 218/217.

## Definitions (code/build.py header)
- Candidate. General track with 2 <= pT < 10 GeV, |eta| < 2.4, within dR < 0.02 of an L1 tracker muon at the origin (seeded_io.A_DR, unchanged). Its seed is the nearest L1 tracker muon.
- Station. DT (MB1-4) or CSC (ME1-4) station. It passes when a segment passes the provisional cuts of seeded_io below 15 GeV (flat 99.5% |dx| and |dy| per station of y-conditions-v2), unchanged. Loaders y_conditions.load and seeded_io imported unchanged.
- Best segment of a station. The passing segment with the smallest |dx|. Its |dx|, |pull x| (io_seg_pullx), |dy| (only when the segment measures y) and hit count (io_seg_nhit).
- Segments in the window. All segments of the station in the 50 cm ntuple window (the shower proxy in v11b).
- Real. The track is the track of a prompt signal muon (tp_pt > 2, |tp_eta| < 2.4, r < 1 cm). Everything else is background. In MinBias every candidate is background.
- Region by track |eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4. pT bins by track pT: 2-5, 5-10 GeV.
- Efficiency is relative to candidates (the muon track is already in the cone). The seeding step itself is in out/seeding_eff.csv.

## Choices (mine, for him to confirm or change)
1. Cut grid (3600 points, code/analyze.py header): P = |pull x| bound per station (none, 6, 4, 3, 2); k = number of passing stations with |pull x| < P (0-4); o = outermost passing station >= (none, 2, 3, 4); n = seed l1tk_nst >= (1, 2, 3); D = largest best-segment |dx| < (none, 20, 10, 5 cm); h = smallest best-segment hit count >= (none, 5, 6).
   The dx and hit cuts act only on passing stations. A candidate with no passing station passes them (it can still fail k or o).
2. l1tk_qual is not in the grid. In these samples it is a function of l1tk_nst (studies/io-seed/2026-12-14-fakeseeds, qual_nst.csv). Its distribution is plotted. dy (beyond the provisional cut), inner station and segments in the window are plotted, not cut.
3. Cuts set separately in each of the 6 region x pT bins, on even events. This makes the cuts pT- and region-dependent by construction.
4. Operating points shown. Two references (no cut, and >= 2 passing stations, the present seeded inside-out definition), then for each target even efficiency 0.99 0.95 0.90 0.85 0.80 0.70 0.60 the grid point with the lowest even background (ties: higher efficiency, then fewer cuts), plus every point of the even Pareto front, all evaluated on odd events.
5. Intervals. Efficiency 68% Clopper-Pearson. Background per event 68% bootstrap over odd MinBias events (2000 resamples, seed 1).
6. Real efficiency from BsToMuMu only. SingleMuPt10 and ZMM are cross-check columns.
7. Station best segment = smallest |dx| among passing segments. A station's |pull x| is that segment's pull (no stored pull missing for any passing station).
8. Plots normalised to unit area per series. Distributions use all events (not only even).

## Results [M], odd events, NOT CHECKED (out/points_odd.csv, out/summary.txt)
Efficiency = BsToMuMu real candidates passing / real candidates. Background = MinBias candidates passing per MinBias event (250 odd events).

Endcap 2-5 GeV (104 real odd), the only bin with much background:
- no cut: 104/104, background 1.96 [1.87, 2.05] per event (490).
- >= 2 stations: 99/104 = 0.95 [0.92, 0.97], 0.56 [0.52, 0.60] (140).
- >= 2 st |pull x|<2, L1 nst>=2: 98/104 = 0.94 [0.91, 0.97], 0.33 [0.30, 0.37] (83).
- >= 2 st |pull x|<2, outer>=3, L1 nst>=2: 95/104 = 0.91 [0.88, 0.94], 0.27 [0.24, 0.31] (68).
- >= 3 st |pull x|<3, L1 nst>=2: 92/104 = 0.88 [0.84, 0.92], 0.23 [0.20, 0.26] (58).
- >= 3 st, L1 nst>=3: 83/104 = 0.80 [0.75, 0.84], 0.19 [0.16, 0.22] (48).
- Further down the front (odd): 0.50 (52/104) at 0.10 per event (26), 0.30 (31/104) at 0.044 (11), 0.13 (13/104) at 0.008 (2). Below about 0.9 efficiency the background falls roughly in step with the efficiency: the remaining MinBias candidates look like the real muons in every quantity here [I].
- The 0.70 and 0.60 targets give 77/104 and 80/104 on odd events (their even efficiencies are 77/107 and 66/107): even-odd fluctuations of this size are expected with about 100 muons per half.
Endcap 5-10 GeV (74 real odd): >= 3 stations keeps 74/74, background 0.008 [0.004, 0.012] (2). SingleMuPt10 114/115.
Overlap 2-5 GeV (20 real odd): no cut 20/20 at 0.084 [0.064, 0.104] (21); >= 1 station 17/20 = 0.85 [0.73, 0.93] at 0.012 (3); >= 2 stations 12/20 = 0.60 [0.46, 0.73] at 0.008 (2).
Overlap 5-10 GeV (22 real odd): no cut 22/22 at 0 of 250 events.
Barrel (reported apart, few real muons):
- 2-5 GeV: 19 real candidates in all of BsToMuMu (10 even, 9 odd). No cut 9/9 at 0.13 [0.11, 0.16] (33). >= 1 st with hits >= 5, chosen on 10 even muons, 8/9 at 0.012 (3). >= 2 st 8/9 at 0.008 (2). Counts only, not findings.
- 5-10 GeV: 36 real (16 even, 20 odd). outermost station >= 2 keeps 20/20 at 0.008 (2).
- Of the 19 barrel 2-5 GeV real candidates 18 have l1tk_nst = 1 (summary.txt). L1 station count cannot be used there.
- Seeding is the larger loss in the barrel. Only 19 of 202 BsToMuMu prompt muons with a 2-5 GeV barrel track are in an L1 tracker muon cone (0.094 [0.073, 0.119]); overlap 2-5 GeV 49/102; endcap 2-5 GeV 211/240 (seeding_eff.csv).

What separates (endcap 2-5 GeV, even events, single cuts, grid_even.csv.gz): L1 station count (nst >= 3 keeps 96/107 real, 80 of 520 MinBias), passing station count (>= 3: 93/107, 85), outermost station (>= 3: 99/107, 112), and |pull x| < 2 in combination with the station count.
What separates weakly: best-segment |dx| (< 10 cm keeps 61/107 real, 378/520 MinBias) and hits on the best segment (>= 6: 53/107, 332). Segments in the window: see var_nseg_window.png, not in the grid.

## Outside check
MinBias endcap 2-5 GeV with >= 2 passing stations: 140 odd + 170 even = 310 candidates in 500 events. studies/io-match/2026-12-14-lowpt-stations found 310 MinBias fakes there with >= 2 stations, and minbias-fakes IOa endcap 0.64/event (320 at all pT). Same definitions, partly the same code path, so it is a consistency check only.

## Files
- code/build.py (per-candidate table), code/analyze.py (grid, points, plots), code/run.sh (build | analyze, detached, nice 19, 1 thread).
- out/candidates.csv.gz: one row per candidate, every variable (per station pass, dx, apx, dy, nhit, nseg; npass, inner, outer, seed l1tk_pt, l1tk_qual, l1tk_nst, l1tk_tp_pdg, region, pT, parity). The source of every number.
- out/candidate_stations.csv.gz (one row per candidate and station), out/events.csv (all events, for per-event rates), out/prompt_muons_seeding.csv.
- out/grid_even.csv.gz (all grid points, even), out/points_odd.csv (references, targets, front, odd, with cross-checks), out/seeding_eff.csv, out/summary.txt.
- out/plots/eff_vs_bkg_odd.png (curves), var_<variable>.png (13 per-candidate variables, 3 regions x 2 pT bins), stations_pt2-5.png and stations_pt5-10.png (per-station |dx|, |pull x|, |dy|, hits, segments).
- Logs: run-build.log, run-analyze.log. Earlier tries kept: run-build-try1-noevents.log (no events table), run-analyze-try1-keyerror.log (crash on a column name), try2/try3 (plot titles cut off; numbers identical to the final log).

## Not checked, not done
- No independent recomputation. All numbers are candidates.
- Real-muon statistics are small outside the endcap 2-5 GeV bin (9-22 odd muons). The target-efficiency points there are chosen on 10-29 even muons and their odd efficiencies jump.
- MinBias has 250 odd events. Background below ~0.01 per event rests on 0-3 candidates.
- Pileup reuse between MinBias events is not checked (minbias-fakes README).
- Shower measures beyond the segment count in the window need the v12 ntuple (in progress elsewhere).
- No BDT yet. The curves here are the baseline it will be compared with at equal efficiency.
- The track pT, not the true pT, defines the bins.
