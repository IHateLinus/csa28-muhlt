# Track impact parameter for low-pT inside-out candidates seeded by L1 tracker muons (14 Dec 2026). NOT CHECKED, candidate

Request. A. Yagil 14 Dec 2026, approved ~15:08 PT, "do all as suggested". Decays in flight are background (~13:38 PT, "I would NOT add them as signal").
Question. Does the track |dxy| separate prompt low-pT muons from the MinBias candidates that reach the outer stations (outer >= 3)?
No operating point is chosen here.

## Bottom line [M, not checked]
- An upper |dxy| cut does not separate the BsToMuMu signal from the background. The BsToMuMu muons come from Bs decays (truth mother 531 for 488/499) and are more displaced than the background.
  Endcap 2-5 GeV, all events: median |dxy| BsToMuMu real 184 um (N=211), MinBias outer>=3 40 um (N=202), MinBias outer<=2 35 um (N=808).
- On odd events, endcap 2-5 GeV, |dxy| < 600 um keeps BsToMuMu 88/104 = 0.85 [0.80, 0.88] and leaves 1.85 [1.76, 1.93] MinBias candidates per event (no cut 1.96 [1.87, 2.05]).
  On top of >= 2 stations, |dxy| < 650 um gives 86/104 = 0.83 [0.78, 0.87] at 0.51 [0.47, 0.56] per event (>= 2 stations alone 99/104 at 0.56 [0.52, 0.60]).
- The MinBias outer>=3 candidates look prompt in dxy. Their |dxy| distribution is close to that of outer<=2 (median 40 vs 35 um, fraction above 100 um 0.20 [0.17, 0.24] vs 0.15 [0.14, 0.17]).
- MinBias candidates whose seed L1 track is truth-matched to a muon are more displaced (endcap 2-5 GeV median 86 um, above 100 um 38/80 = 0.47 [0.41, 0.54]) than hadron-seeded ones (median 33 um, 124/904 = 0.14 [0.13, 0.15]) [I: consistent with heavy-flavour muons in the muon-seeded part].
- Truly prompt muons exist only at 5-10 GeV here (SingleMuPt10, ZMM). SingleMuPt10 endcap 5-10 median 11 um, q90 27 um (N=203). There are no truly prompt real muons at 2-5 GeV in these samples, so the prompt dxy resolution at 2-5 GeV is not measured.
- Beam spot. No displacement. Truth production point of SingleMuPt10 muons median (-0.9, -0.2) um, std (11, 6) um, N=1000. Fit of dxy vs phi of SingleMuPt10 real candidates x0 = -1.1 +- 1.5 um, y0 = -1.9 +- 1.5 um (N=287). dxy w.r.t. (0,0) is therefore dxy w.r.t. the beam line in these samples.
- Truth diagnostic (labelled truth). |dz - z of the signal vertex| for non-real candidates in BsToMuMu events (pileup tracks in a signal event): endcap 2-5 median 4.0 cm, 1214/1240 = 0.98 [0.97, 0.98] above 1 mm. A dz cut to a hard-scatter vertex (or between the two muons of a pair) would act on pileup candidates [I, not tested with a reconstructed vertex].

## Where dxy and dz come from (code line)
MuhltProbeNtuple.cc (code/Muhlt/Probe/plugins, read only), lines 577-578:
`trkDxy_.push_back(t.dxy());` and `trkDz_.push_back(t.dz());` with t the reco::Track of the HLT general tracks.
TrackBase.h (CMSSW_20_1_0_pre5) line 608: `dxy() const { return (-vx() * py() + vy() * px()) / pt(); }` and line 622-624 dz = vz - (vx*px + vy*py)*pz/pt^2.
Both are w.r.t. (0,0,0), evaluated from the track reference point (TrackBase.h:211, "w.r.t. (0,0,0) ONLY if refPoint is close to (0,0,0)").
Limits. No beam spot is stored (checked above: it sits at the origin within a few um in these samples, so no correction is applied). No vertex is stored: dz can only be compared to a truth z here, and a dz cut to a reconstructed vertex is not testable. No dxy error is stored: no dxy significance, and no per-track resolution (2-5 GeV tracks with few hits cannot be weighted against 10 GeV ones).

## Samples and definitions
CMSSW_20_1_0_pre5, PU200, D128, probe-v11b. Candidates from studies/io-match/2026-12-14-lowpt-cuts-v1/out/candidates.csv.gz (read only; its README has every definition): general track 2 <= pT < 10 GeV, |eta| < 2.4, dR < 0.02 of an L1 tracker muon.
- Join. trk_dxy, trk_dz, trk_nhits (and trk_pt, trk_phi, trk_tp) read from the ntuple at (file, ev = entry index, trk = track index). trk_pt from the ntuple equals the table pt in all 6644 rows (asserted).
- Real. cls == 'real' (prompt signal muon, production r < 1 cm), per sample: BsToMuMu, SingleMuPt10, ZMM. Each sample is shown apart.
- MinBias split (a) by outermost passing station: outer <= 2 (0, 1, 2) and >= 3 (3, 4). (b) by seed L1 track truth pdg: |pdg| = 13 and |pdg| in 211, 321, 2212. Counts all bins: 211: 654, 321: 216, 2212: 148, 13: 103, 0: 25, 11: 3.
- Regions by track |eta|: endcap 1.24-2.4, barrel+overlap < 1.24. pT 2-5 and 5-10 GeV.
- Scan |dxy| < c, c from 10 um to 1 cm. Alone and on top of npass >= 2. Even events set c (smallest c with even BsToMuMu real efficiency >= 0.99, 0.95, 0.90, 0.80). Odd events show the result. Efficiency relative to all real candidates of the bin, 68% Clopper-Pearson. Background = MinBias candidates passing per odd MinBias event (250), 68% bootstrap (2000, seed 1).
- Truth diagnostics. z_sig = median tp_vz of the prompt signal TPs (r < 1 cm) of the event. MinBias has such TPs in very few events (1 of 202 outer>=3 endcap 2-5 candidates), so dz is shown for BsToMuMu non-real candidates in its place. No MinBias candidate track is matched to a signal-event TP (0 of 1149), so MinBias origin (decay in flight or heavy flavour) is not known from truth beyond the seed pdg.

## Main table [M], all events, |dxy| (out/dxy_table.csv; fractions with 68% CP)
| region, pT | group | N | median um | q90 um | > 100 um | > 500 um |
|---|---|---|---|---|---|---|
| endcap 2-5 | BsToMuMu real | 211 | 184 | 825 | 136 (0.64 [0.61,0.68]) | 47 (0.22 [0.19,0.26]) |
| endcap 2-5 | MinBias outer<=2 | 808 | 35 | 186 | 125 (0.15 [0.14,0.17]) | 51 (0.06 [0.05,0.07]) |
| endcap 2-5 | MinBias outer>=3 | 202 | 40 | 253 | 41 (0.20 [0.17,0.24]) | 18 (0.09 [0.07,0.11]) |
| endcap 2-5 | MinBias seed mu | 80 | 86 | 1297 | 38 (0.47 [0.41,0.54]) | 14 (0.17 [0.13,0.23]) |
| endcap 2-5 | MinBias seed hadron | 904 | 33 | 137 | 124 (0.14 [0.13,0.15]) | 51 (0.06 [0.05,0.07]) |
| endcap 5-10 | BsToMuMu real | 136 | 162 | 632 | 80 (0.59 [0.54,0.63]) | 26 (0.19 [0.16,0.23]) |
| endcap 5-10 | SingleMuPt10 real | 203 | 11 | 27 | 1 (0.00 [0.00,0.02]) | 1 |
| endcap 5-10 | MinBias outer>=3 | 4 | counts only | | 0 | 0 |
| barrel+overlap 2-5 | BsToMuMu real | 68 | 196 | 563 | 46 (0.68 [0.61,0.74]) | 11 |
| barrel+overlap 2-5 | MinBias outer<=2 | 96 | 17 | 79 | 8 | 4 |
| barrel+overlap 2-5 | MinBias outer>=3 | 5 | counts only | | 1 | 0 |
| barrel+overlap 5-10 | BsToMuMu real | 84 | 162 | 621 | 49 (0.58 [0.52,0.64]) | 12 |
| barrel+overlap 5-10 | SingleMuPt10 real | 85 | 10 | 24 | 0 (0.00 [0.00,0.02]) | 0 |
| barrel+overlap 5-10 | MinBias outer>=3 | 7 | counts only | | 4 | 0 |
Full table with ZMM, all groups and 200 um column: summary.txt. ZMM has 10 real candidates in total (counts only).
Efficiency vs background points for all bins: out/points_odd.csv and summary.txt. Outside endcap 2-5 GeV the MinBias background is 0-14 candidates in 250 odd events, and a dxy cut changes it by 0-1 candidate.

## Choices (mine, for him to confirm or change)
1. Signal for setting c is BsToMuMu real, as in lowpt-cuts-v1. BsToMuMu muons are displaced by the Bs flight (truth production radius median 475 um), so its efficiency is what a B-physics trigger would lose. SingleMuPt10 and ZMM efficiencies are listed on odd events (5-10 GeV only).
2. Barrel and overlap merged into one region (few real muons). Region and pT bin by track, as in lowpt-cuts-v1.
3. No beam-spot correction, since the measured offset is a few um.
4. MinBias "seed hadron" = |pdg| 211, 321, 2212 of the seed L1 track truth. A decay in flight of a pion has a pion L1 track, so it lands in "seed hadron".
5. c targets 0.99, 0.95, 0.90, 0.80. Where the base (>= 2 stations) already has even efficiency below a target, no point is given (barrel+overlap 2-5 GeV).
6. z_sig from the median vz of prompt signal TPs (truth). For BsToMuMu these TPs are the Bs decay points, so the BsToMuMu real |dz - z_sig| (median 0.3 to 1.7 mm by bin) is not a resolution.
7. Plots: unit area per series, log10|dxy| from 1 um to 1 cm (first and last bins are under/overflow), and a linear 0-500 um version.

## Files
- code/dxy.py (join, table, scan, plots), code/run.sh (detached, nice 19, 1 thread).
- out/candidates_dxy.csv.gz: the joined table, source of every number (lowpt-cuts-v1 columns plus dxy, dz, nhits, phi, z_sig, dz_sig, tp_r, tp_vz, tp_mother, dxy_true).
- out/dxy_table.csv, out/points_odd.csv (references and set points, odd), out/scan_odd.csv (full scan, odd), out/summary.txt.
- out/plots: dxy_log_outer.png, dxy_log_seedpdg.png, dxy_lin_outer.png, dxy_vs_phi_real.png (beam spot), dz_sig_truth.png (truth diagnostic), nhits_outer.png, eff_vs_bkg_dxy_odd.png.
- Logs: out/run.log; out/run-try1-plotarg.log (first run, crashed at the plots on a missing argument; numbers before the crash identical).

## Not checked, not done
- No independent recomputation. All numbers are candidates.
- No prompt real muons at 2-5 GeV, so the prompt dxy resolution there is unmeasured (MinBias hadron-seeded median 33 um is an upper bound for prompt-like tracks [I]).
- No dxy error, no vertex in the ntuple. dxy significance and dz to a reconstructed vertex need a new ntuple.
- A lower |dxy| cut (select displaced) was not scanned. It would favour BsToMuMu and reject prompt signal such as SingleMuPt10 [I].
- MinBias statistics: 250 odd events. Outside endcap 2-5 GeV the background rests on 0-14 candidates.
