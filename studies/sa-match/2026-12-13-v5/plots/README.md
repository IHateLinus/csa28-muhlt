sa-match 2026-12-13-v5 plots. Why the L1 SA muon to general track matching windows
====================================================================================

Made 13 Dec 2026 12:57 PT for the request of A. Yagil, 13 Dec 12:46 PT, "no plots tio justify cuts. or failures. or dup cut."
This folder covers the matching windows only. Not independently checked.

Windows (decided, code/analysis/sa_match.py, unchanged): |dphi| < 0.08 at the SA surface (barrel BMTF SA: MB1 cylinder,
overlap OMTF and endcap EMTF SA: ME2 plane), |deta| < 0.5 barrel and < 0.1 overlap and endcap, deta = eta(SA) - eta(track at
the vertex), tracks pT > 2 GeV, prompt truth muons (production radius < 1 cm), truth pT > 2 GeV. Region = SA track finder.
CMSSW_20_1_0_pre5, PU200, D128, every figure says so.

Samples and ntuples (the same as v5 and v5-more, read in the same order; check.txt lists the files)
- SingleMuPt10 500 ev, probe-v7 f1 and f2to5 (reference v5/singlemupt10)
- SingleMuPt100 500 ev, probe-v8 f1to3 and f4to5 (reference v5-more/singlemupt100)
- ZMM 435 ev, probe-v7 f1to3 and f4to5 (reference v5/zmm)
- TTbar 200 ev, probe-v7 f2 and f3 (reference v5/ttbar)
- BsToMuMu 200 ev, probe-v8 f1 and f2 (reference v5-more/bstomumu)

Three ways to tie an SA muon to a truth muon, all copied from sa_match.py (line numbers in the code)
- T, the decided truth match: dR(SA, truth at the SA station) < 0.1. It bounds |deta| and |dphi| to the truth below 0.1, so it
  cannot show tails. Used for the neighbour tracks and the step 5 numbers.
- D, loose in phi (step 2): nearest SA in eta within 0.3 with |dphi| < 1 to the truth. Used to see the dphi tail.
- P, loose in eta (step 5b): nearest SA in phi within 0.05 of the truth at the station, |deta| < 0.5. Used to see the deta tail.
- PW, made for these plots only (not a decided definition): P with |deta| < 1.0, to see the barrel beyond 0.5.

Check against the v5 summaries
- Per truth muon, the associations and window results recomputed here agree with the committed per_muon.csv for every truth
  muon of all five samples (1000, 1000, 884, 164, 422 muons, 0 differing values in event, sa, t_sa, t_nsa, w_true_in, w_ntrk,
  p_true_in, tp_pt).
- The step 5 numbers (true inside k/N, mean tracks inside, max, more than 1) and the step 5b numbers agree with every
  summary.txt line, region by region (check.txt). No disagreement found.

Plots
1. p1_dphi_true_vs_other.png and p1_deta_true_vs_other.png (5 samples x 3 regions, log y, N-1: every entry passes the other cut)
   Message. The true track sits in a narrow peak well inside the cut, and the other tracks are flat at about 0 to 5 per bin, so
   the windows keep the true track and let few neighbours in.
   Numbers. Truth-matched SA with the true track inside: barrel 251/251, 295/296, 205/205, 45/45, 40/40; overlap
   125/125, 83/83, 83/83, 10/10, 49/51 (the 3 misses are in dphi, |dphi| 0.081 to 0.116); endcap 231/231, 311/311, 247/247, 25/25, 18/18 (SingleMuPt10,
   SingleMuPt100, ZMM, TTbar, BsToMuMu). Loose-association signal and neighbour counts with under- and overflow are in each legend.
   Table p1_hist.csv (bin contents, under- and overflow).
2. p2_scan_eff_ntrk.png (top, N-1 efficiency versus the cut, loose association; bottom, mean tracks inside per truth-matched SA)
   Message. The efficiency reaches its plateau before the chosen value in every region and sample, and the track count keeps
   rising slowly past it, so a looser cut adds tracks without adding true tracks.
   Numbers at the chosen cut. dphi 0.08, D association: barrel 269/269, 333/334, 229/230, 53/56, 52/54; overlap 125/125, 83/83,
   83/83, 10/10, 48/54; endcap 238/238, 322/322, 262/262, 26/26, 19/20. Mean tracks inside (T): barrel 1.16, 1.22, 1.16, 1.29,
   1.15; overlap 1.11, 1.05, 1.01, 1.20, 1.08; endcap 1.16, 1.15, 1.21, 1.40, 1.22 (equal to step 5 of the summaries).
   deta, overlap and endcap 0.1, P association: overlap 125/125, 83/83, 82/82, 10/11, 49/56; endcap 231/231, 311/311, 247/247,
   25/25, 18/20. Barrel deta uses PW, see plot 3.
   The plateaus below 1 (dphi at 0.2: TTbar barrel 53/56, BsToMuMu barrel 52/54, overlap 51/54, endcap 19/20) are muons whose
   loosely associated SA lies above 0.2 in phi. Between 0.08 and 0.2 only BsToMuMu overlap gains (48 to 51 of 54). Whether these
   are wrong loose associations or real SA phi errors is not checked.
   Table p2_scan.csv (k, N, Clopper-Pearson 68%, mean tracks, muons left out of N).
3. p3_barrel_deta.png (barrel deta: |deta| distribution, and efficiency against tracks inside for 0.2, 0.5, no eta cut)
   Message. Within the decided association (P), 0.2 loses 2 to 6% and 0.5 loses nothing. With the association widened to
   |deta| < 1.0, a further group of barrel SA muons appears with the right phi (|dphi| < 0.025 to the true track) and an eta off by
   0.5 to 1.0. 0.5 does not recover them, no eta cut does.
   Numbers, P (|deta| < 0.2, < 0.5, none): SingleMuPt10 263/269, 269/269, 269/269; SingleMuPt100 323/338, 337/338, 337/338;
   ZMM 224/234, 234/234, 234/234; TTbar 52/53, 53/53, 53/53; BsToMuMu 48/51, 51/51, 51/51.
   Numbers, PW: SingleMuPt10 263/273, 269/273, 273/273; SingleMuPt100 323/354, 337/354, 353/354; ZMM 224/243, 234/243, 243/243;
   TTbar 52/54, 53/54, 54/54; BsToMuMu 48/52, 51/52, 52/52. Mean tracks inside per SA at 0.5 and with no eta cut: 1.16 and 1.32,
   1.17 and 1.41, 1.10 and 1.86, 1.26 and 2.24, 1.21 and 2.00.
   The 31 muons with 0.5 <= |deta| < 1.0 (4, 16, 9, 1, 1): 30 of them have no SA in T, P or D, so they are absent from every
   v5 number. 24 of the 31 have truth |eta| 0.78 to 0.97, at the barrel edge (check.txt lists them). "No eta cut" is bounded here by the
   PW association at |deta| < 1.0.
   Table p3_barrel_deta.csv.
4. p4_bstomumu_dphi_vs_pt.png (BsToMuMu, |dphi| versus truth pT, and shares per truth pT bin)
   Message. At low pT the weak spot is the SA muon itself, not the dphi window. The truth-matched SA muons that exist pass the
   window, except 2 overlap muons at pT 3 to 4 GeV.
   Numbers, prompt truth muons |eta| < 2.4: pT 2-5 GeV, 17/207 have a truth-matched SA and 15/207 the true track inside; 5-10,
   66/123 and 66/123; 10-20, 22/32 and 22/32; 20-50, 4/6 and 4/6; above 50, no muons.
   Table p4_bstomumu.csv.

Files
- sa_window_plots.py (code, imports the constants and dphi from code/analysis/sa_match.py), run.log, check.txt
- per_muon_assoc.csv (per truth muon, the four associations and the true track deta, dphi), tracks_near_sa.csv (every track
  pT > 2 within |dphi| < 0.5 of the T, P and PW SA, true track flagged)
- PNG and PDF of each plot, one CSV behind each plot

Command (cmsenv python, CPU, about 1 minute)
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
P=~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v5/plots; cd $P
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 19 python3 sa_window_plots.py $P > $P/run.log 2>&1

Caveats
- Choices made for these plots: the loose associations D and P as the signal for the efficiency curves, the new PW association,
  N-1 denominators, the histogram ranges (dphi +-0.4, deta +-1.0 barrel and +-0.4 elsewhere, edge bins hold the rest).
- The wheel band 0.38 to 0.58 is from nominal wheel z edges (sa_match.py comment), not read from the geometry.
- Counts are small for TTbar overlap (10 to 11) and BsToMuMu endcap (18 to 20). Open markers or faded bars mark fewer than 5.
- Colours are slots 1, 2, 3, 6, 7 of the dataviz reference palette. Each sample also has its own marker. The palette validator
  could not run (old node on cgpu-1).
