# Why the release loses barrel muons, step by step through the L1 chain (13 Dec 2026, v2)

Status: agent result, NOT independently checked. Numbers marked [M] measured (file given) or [I] inferred.

## Question
A. Yagil, 13 Dec 13:46 PT, "dig into barrel losses". Why do the released L1 SA muons (l1tSAMuonsGmt:prompt) miss 35 of 279
prompt barrel truth muons (|eta| < 0.83) in SingleMuPt10 and 21 of 131 in ZMM (CMSSW_20_1_0_pre5, D128, PU200)?

## Inherited choices (from the first look, studies/sa-loss/2026-12-13-barrel-loss, kept unchanged here)
- Truth muons: prompt (production r < 1 cm), pT > 2, |eta| < 0.83, with a DT or CSC station position (probe-v7 ntuples).
- "Found": a released SA within dR < 0.1 of the truth position at MB2 (else MB1). This is tighter than the decided path-B
  window (barrel |deta| < 0.5, |dphi| < 0.08). See category D below.
- Samples: SingleMuPt10 5 files (500 events), ZMM 3 files (260 events). The SingleMuPt10 gun makes two muons per event at
  +eta and -eta, so the two muons of one event are not independent (several "pairs" below are one event).

## What was run
- code/rerun_l1mu_verbose_cfg.py: copy of the clamp-test config (reruns GMT stubs, KMTF, forward translator, SA cleaner from
  the stored DT/CSC/RPC TPs, released code, plain CMSSW_20_1_0_pre5 area) with KMTF verbose and barrel stub verbose on, and
  DT sim hits, DT phase-2 TPs kept. Jobs: code/run_job.sh (lost events only: 28 SingleMu, 21 ZMM, 1 min each) and
  code/run_job_all.sh (all events, 3 and 5 min, about 1.9 GB each). Outputs /ceph/users/yagil/muhlt/barrel-loss-v2/
  (EDM files and the full verbose logs, 120 MB and 63 MB).
- Rerun reproduces the stored SA prompt exactly: 294/294 SingleMu, 218/218 ZMM (pt, eta, phi) [M, out/all/summary.txt].
- code/dump_chain.py: per event, DT sim hits of the truth muon (SimTrack matched by momentum), phase-2 phi and theta TPs,
  phi-theta pairs, GMT barrel stubs, KMTF prompt/displaced, final SA (rerun and stored) -> out/<sample>_*.csv, out/all/.
- code/analyse.py: walk per muon and per chamber crossed (sim hits -> phi TP at BX 0 -> theta TP -> pair -> stub -> KMTF ->
  SA). Walks of every lost muon: out/walk-singlemu.txt, out/walk-zmm.txt. Per-muon table out/all/<sample>_permuon.csv.
- code/summary.py (categories with denominators, out/all/summary.txt), wrong_eta.py (out/wrong_eta.txt), eta_from_z.py,
  theta_k_vs_z.py, fwd_near.py, window_check.py, sa_eta_vs_inner_k.py. Per-event verbose KMTF logs out/verbose-*-<lumi>-<evt>.txt.

## Categories (each lost muon is in exactly one)
SingleMuPt10 35 lost [M]: C1 9, C2 8, C3 18. ZMM 21 lost [M]: C1 2, C2 1, C3 18. (out/all/summary.txt)
No found muon falls in C1 or C2, so these two are full losses at L1 [M].

### C1. Fewer than two chambers with an in-time GMT stub (no KMTF track possible). SingleMu 9, ZMM 2
KMTF needs at least two stubs (masks combos2-4 in gmtKMTFMuons_cfi.py, and KMTF.cc:367, 387, 407 keep tracks with > 1 stub).
Per muon (out/walk-*.txt) [M]:
- DT sim hits in one station only: 1 (1:11:1067, |eta| 0.19, MB1 only).
- Chamber crossed in all three superlayers but no phase-2 phi TP, or only out of time: 3. 1:11:1068 W+1 MB1, 12 sim hits in
  SL1-3, no phi TP at any BX. 1:42:4138 W0 MB2, 4+4 hits in SL1/SL3, only one SL1 quality-3 TP at BX 19 (needs 20).
  1:80:7918 W-1 MB3, only one SL1 quality-1 TP at BX 24.
- Chamber crossed in only one phi superlayer (or SL2 only), no TP or out-of-time TP: 5 (1:42:4118 both muons, 1:42:4141 mu0,
  1:80:7970, 1:83:8216). ZMM: 1:114:11311 (MB1 TP at BX 21, MB3 SL1 only), 1:116:11589 (MB2 SL2 only, MB4 SL1 only).
Cause: missing or mistimed phase-2 DT phi TPs. For the 3 full crossings the cause below the TP is not found (DT digis not
inspected). The partial crossings are a detector/acceptance effect [I: chamber edge]. Emulator (DT TP) or detector, not GMT.

### C2. Two or more stubs, but KMTF makes no prompt track with them. SingleMu 8, ZMM 1
From the verbose KMTF logs (out/verbose-singlemu-*.txt, out/verbose-zmm-116-11505.txt) [M]:
- 8 of 9: the chain is built, then fails the prompt chi2 test (KMTFCore.cc:271 estimateChiSquare, cut at KMTFCore.cc:1406
  chi > chiErr). Examples: 1:11:1094 both muons, MB1+MB2 only, chi 36 and 35 vs cut 29, the vertex-constrained curvature
  gives pT 5.7-5.8 GeV for a 10 GeV muon. ZMM 1:116:11505 (pT 45.6), MB1+MB2, chi 258 vs 67, vertex pT about 3 GeV.
  1:40:3901 (both), 1:40:3983 (MB2+MB3, chi 144), 1:80:7903 (MB2 and MB4 in neighbouring sectors, chi 268),
  1:80:7973 mu0 (MB2 quality 3 + MB3, chi 130). 6 of these 8 get a
  KMTF displaced track instead (the displaced SA, l1tSAMuonsGmt:displaced, is not in the "found" test). 1:40:3901 mu1 has a
  displaced SA with eta 0.202 and phi 1.541 for truth eta 0.2005.
- 1 of 9: 1:83:8255, MB2 seed of quality 1 (phiB set to 0 for seeds of quality < 6, KMTFCore.cc:114) followed by the MB1
  update: curvature saturates (K = 47219, KMTFCore.cc:1065, "K has saturated") and the chain is dropped.
Over all events, two-stub chains MB1+MB2 (mask 3) fail the prompt chi2 in 67 of 234 (SingleMu) and 32 of 129 (ZMM), against
9 of 217 and 6 of 105 for MB2+MB4 (mask 10) [M, all chains in the verbose logs, not truth matched, includes PU stubs].
Cause: KMTF prompt rejection of two-stub inner-station tracks. Emulator issue. Why the vertex-constrained curvature is so far
off for these is not found.

### C3. A KMTF prompt track and a released SA are built from the muon's stubs at the right phi, but eta is off. SingleMu 18, ZMM 18
The SA eta is computed from the track slope kSlope only (KMTFCore.cc:1250-1252, eta = 0.03602*kSlope + 0.6684 in units of
pi/4096; SA eta = track.eta(), Phase2L1TGMTKMTFProducer.cc:107). The slope k of each stub is the theta TP slope, or, when no
theta digi was paired, a wheel-centre default pointing to the origin (L1TPhase2GMTBarrelStubProcessor.cc:150-183, eta about 0
in wheel 0, 0.33-0.55 in wheels +-1 and 0.66-0.91 in wheels +-2 depending on station, out/wrong_eta.txt). Per lost muon (out/wrong_eta.txt) [M]:
- No stub of the SA has a theta digi: SingleMu 5, ZMM 0. SA eta = wheel-centre default (e.g. 1:11:1070 truth 0.252, SA 0.018,
  stubs W+1 MB4 and W0 MB1 without theta). Design limitation of the eta assignment.
- The innermost stub has no theta digi, others do: SingleMu 8, ZMM 5. The SA eta is pulled towards the default of that stub.
  Typical at |eta| 0.7-0.83: MB1 in wheel +-1 (no theta, default eta 0.57) and MB2-3 in wheel +-2 (e.g. 1:83:8278 truth
  +-0.796, SA 0.663 and -0.597).
- A theta stub's slope k disagrees with its own position z by more than 0.1 in eta: SingleMu 5, ZMM 12 (e.g. 1:11:1016 MB2
  and MB3 z give eta -0.11, k gives -0.75 and -0.67, SA eta -0.733; 1:42:4198 MB1 k has the wrong sign).
- Other: ZMM 1 (1:116:11514, deta -0.108).
How often the theta k disagrees with z (all 2345 paired theta digis, 500 SingleMu events, stored TPs, code/theta_k_vs_z.py)
[M, out/theta_k_vs_z.txt]: wheels -1, 0, +1, |k - z/R| > 0.2: MB1 13/344 (quality 3), 8/44 (quality 1); MB2 24/328, 8/46;
MB3 6/250, 6/32. MB1 in wheels +-2: 827 of 1038, this is the known slope wrap above |eta| 0.86 (issue 5).
The position z of the theta stubs gives the right eta: for all 13 SingleMu and 17 of 18 ZMM wrong-eta muons that have a
theta stub, asinh(z/R) of the innermost theta stub is within 0.1 of the truth eta (max 0.047 SingleMu, 0.129 ZMM)
[M, out/eta_from_z.txt]. So an eta from z in place of k would recover these [I, not run through the emulator].
Cause: KMTF eta assignment from the slope k (emulator choice), with unreliable TP slopes and wheel-centre defaults when the
theta digi is missing (emulator plus detector coverage of the theta superlayer).

### D. Our definition
15 of 35 SingleMu and 17 of 21 ZMM lost muons have their nearest released SA inside the decided path-B window (barrel
|deta| < 0.5, |dphi| < 0.08) [M, out/window_check.txt, nearest SA by dR as in the first look]. They are "lost" only under the
dR < 0.1 truth rule. All of them are C3.

## The questions asked
- |eta| 0.16-0.21 cluster (SingleMu bin 0.15-0.22: 28 muons, 9 lost, C1 3 and C2 6) [M]. 8 of the 28 have no DT sim hits in
  MB3 or MB4 [M], against 1 of 251 elsewhere in SingleMu [M, out/all/summary.txt]. Inferred: MB3 and MB4 fall in the gap
  between wheel 0 and wheel +-1 at these angles, so the muon is left with MB1+MB2, the two-stub pattern that fails the prompt
  chi2 (C2). The 9 lost come from 6 events (gun pairs at +-eta). KMTF wheel matching is not the cause here: wheel-0 seeds
  take wheel-0 stubs, wheel +-1 seeds take wheel 0 as inner wheel (KMTFCore.cc:457-487). ZMM has 6 muons in this bin, 1 lost.
- |eta| 0.7-0.83 (SingleMu 11 of 24 lost, ZMM 6 of 29) [M]. KMTF does build tracks: 7 of the 11 SingleMu are C3 (MB1 in
  wheel +-1 without theta, or MB1 slope wrong), 3 C1, 1 C2. The overlap track finder also sees them: a forward-translator
  (OMTF) SA with the same-sign eta within 0.05 in phi of the muon's DT TPs exists for 9 of the 11 SingleMu and 5 of the 6 ZMM
  lost muons, and none of them reaches the final SA [M, out/fwd_near_counts.txt]. This matches the known overlap issue (OMTF
  SA removed by the cleaner, studies/sa-loss/2026-12-13-v1). Which finder should take these: both produce one; the release
  keeps only the KMTF one, with its wrong eta.
- "Right phi, wrong eta" group: this is C3, explained above.
- Events with no SA at all (3 SingleMu events, 6 muons; 1 ZMM event): 1:11:1094 and 1:40:3901 are C2 (prompt chi2), 1:42:4118
  is C1 (TPs missing, partial crossings), ZMM 1:116:11505 is C2 [M].
- GMT cleaner or duplicates: no lost muon is removed by the GMT SA cleaner. In all 279 and 131 muons, whenever a KMTF prompt
  track carries the muon's stubs a final SA carries them too [M, summary.txt]. Inside KMTF, the choice between chains of one
  seed (KMTFCore::clean, by rank) sometimes keeps a pattern whose stubs lack theta while the theta stub goes to the displaced
  track (1:11:1070: prompt MB4+MB1 without theta, eta 0.018, displaced MB3 with theta + MB1) [M for that event; its weight
  not measured].

## Caveats and not done
- Not independently checked. Truth matching of sim hits by momentum direction of the SimTrack (|deta|, |dphi| < 0.01).
- Counts are small; no rates are claimed beyond the counts.
- Theta TPs are paired with phi TPs regardless of the theta TP's BX (e.g. 1:11:1016 MB2 theta TP at BX 15, quality 1, used).
  Seen, its weight not measured.
- 6 empty files with spaces in their names in out/ ("verbose-1-11 1094-.txt" and 5 more) were made by a zsh quoting slip.
  They are kept (no deletion without his allow file). out/verbose-1-11-1094.txt is an earlier cut of the same log.
- Logs logs/run-singlemu.log and logs/run-zmm.log are 12 MB and 9 MB (verbose).
