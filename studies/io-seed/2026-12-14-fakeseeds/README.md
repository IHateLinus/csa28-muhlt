io-seed fake seeds, 14 Dec 2026. L1 tracker muons with no signal truth muon. NOT CHECKED (no independent recomputation).

## Question
What are the L1 tracker muons that match no signal muon ("fake seeds", 3.5 to 3.9 per event in studies/io-seed/2026-12-14-v1),
and which stored L1 quantities separate them from L1 tracker muons of real prompt muons?
This is for A. Yagil to decide how the L1-tracker-muon-seeded inside-out step rejects fakes at low pT.
Descriptive only. No cut and no operating point is chosen here.

## Inputs
/ceph/users/yagil/muhlt/probe-v11b-pilot/{singlemupt10,singlemupt100,zmm,bstomumu}_numEvent500.root, tree probe/t.
CMSSW_20_1_0_pre5, PU200, D128. Events 500, 500, 435 (ZMM), 500.
Branches read: evt, tp_ (pt, eta, phi, vx, vy, vz, trk), trk_ (pt, eta, phi, q, tp), l1tk_ (all stored), io_ch_ (trk, det, st), io_seg_ (ch, dx).

## Definitions
Classes of L1 tracker muon, by the ntuple's L1 track truth link l1tk_tp (index into the signal-muon list tp_).
- real. l1tk_tp >= 0 and that truth muon is a denominator muon, tp_pt > 2 GeV, |tp_eta| < 2.4, sqrt(vx^2 + vy^2) < 1 cm. Every L1 tracker muon pointing to it counts (only 2 real seeds in all samples share a truth muon).
- fake. l1tk_tp = -1. Split by l1tk_tp_pdg, the pdgId of the L1 track's truth particle (0 = no truth particle, "noTP"). A fake "muon" is a muon outside the stored signal list (pileup or not from the signal interaction, or a signal muon below 0.5 GeV).
- sigother. l1tk_tp >= 0 with a signal muon outside the denominator (2 to 7 per sample). Counted in counts.csv, left out of plots and scans.
Region by the seed's own |l1tk_eta|. barrel < 0.83, overlap 0.83 to 1.24, endcap 1.24 to 2.4, "beyond" > 2.4 (counted, not plotted).
L1 pT bins 2-5, 5-10, 10-20, > 20 GeV (l1tk_pt). A < 2 bin is kept, it is empty (l1tk_pt minimum is 2.0).
Cone. General tracks with trk_pt > 2 and dR(l1tk, trk) < 0.02 at the origin (his cone, 14 Dec).
L1 track among the general tracks. There is no stored link, so this is geometric [my choice]: a cone track with the same charge and 0.75 < trk_pt / l1tk_pt < 1.33, the nearest in dR. Checked on real seeds against the truth-matched own track tp_trk (found_check_real.csv). Of 2191 real seeds the found track is the own track for 2179, never another track, and in 2 cases the own track is in the cone but outside the pT-ratio window.
Stations per track. Distinct DT (det 1) and CSC (det 2) stations with at least one io_ segment, |io_seg_dx| < 50 cm (the ntuple window, no dy or pull cut), as in studies/io-match/2026-12-14-y-conditions load(). Columns found_st (the found L1 track) and cone_maxst (largest over the cone tracks). -1 means no track.
Near a real muon. dR at the origin from a fake seed to the nearest other real seed, to the nearest denominator truth muon, and to the nearest stored signal muon of any kind. Classes in that order with dR < 0.1, else isolated.
Diagnostic using truth. dz_sig = l1tk_z0 - tp_vz of the first stored signal muon (the signal vertex z). It shows what a primary-vertex constraint could give. HLT has no truth vertex.

## Choices made here (not his, to be confirmed)
1. The geometric definition of "L1 track among the general tracks" (same charge, pT ratio 0.75 to 1.33, in the cone).
2. Region and pT bin by the L1 seed, for both classes (fakes have no truth muon).
3. Plots normalised to unit area per series. Counts N, underflow U and overflow O per series are in each legend.
4. Plot series merge proton, electron and other into one fake series. Tables keep them apart.
5. Cut values of the scan (cut_scan.csv) are a grid I chose: qual >= 1,2,3,4,7,8,15, nst >= 1..5, pt >= 2..20, |z0| < 20..2 cm, |d0| <= 0. Two cone quantities (not L1) and the truth dz_sig are added and labelled.
6. eta, phi and charge are not scanned, eta being the region binning.
7. Samples are never pooled. Each plot is one sample.

## Files
code/fakeseeds.py (per-seed table), code/report.py (tables, plots), code/run.sh (run.sh builds then reports, "run.sh report" only reports). Detached at nice 19, 1 thread, 0.3 GB.
out/per_seed.csv.gz, one row per L1 tracker muon with every quantity used. All other numbers come from it.
out/summary.txt (all printed tables), counts.csv, found_check_real.csv, cut_scan.csv (68% Clopper-Pearson intervals), near_real.csv, near_real_by_pdg.csv, near_dup.csv, by_truth.csv, qual_nst.csv, events.csv.
out/plots/<sample>_<var>.png, 3 regions x 4 L1 pT bins, for qual, nst, pt, aeta, z0, d0, dz_sig, cone_ntrk, found, found_st, cone_maxst, near_ptr, log_dr_real, log_dr_prompt.
out/plots/<sample>_cutscan.png, real kept against fake kept per quantity, labels are cut values, 68% CP bars.
Logs out/run-build.log (13:21 PT), out/run-report.log (13:27 PT).

## Not checked, not done
No independent recomputation.
l1tk_d0 is 0 for every seed in all four samples, so d0 carries no information here.
l1tk_qual is a function of l1tk_nst in these samples (qual_nst.csv). qual 1 and 3 have nst 1, qual 7 has nst 2, qual 15 has nst 2 to 5.
Real seeds at L1 pT 2-5 GeV exist only in BsToMuMu (274). ZMM and the single-muon guns have none there, so the low-pT comparison rests on BsToMuMu.
Station counts use the 50 cm dx window. The tighter tentative dx cuts of the io-match studies are not applied.
No MinBias or TTbar. Fakes here come from PU200 in signal samples.
Fake "muons" (non-signal truth muons) are not studied further. Whether they should count as fakes is a definition for him.
