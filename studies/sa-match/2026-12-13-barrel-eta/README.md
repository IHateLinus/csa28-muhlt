sa-match 2026-12-13-barrel-eta. Why some barrel (KMTF) SA muons have the right phi and an eta off by 0.5 or more
=================================================================================================================

Made 13 Dec 2026 13:10 to 13:20 PT for the decision of A. Yagil, 13 Dec 13:07 PT, "agree", to "let an agent find out why
these 31 SA muons have eta off by 0.5 to 1.0, before the barrel eta window choice (0.5 or none)".
Not independently checked. CMSSW_20_1_0_pre5, PU200, D128. Same ntuples and events as sa-match 2026-12-13-v5/plots.

Bottom line
- The DT theta segment slope k does not fit the 16-bit field it is put into, and wraps to the opposite sign.
  The KMTF SA eta is computed from the fitted slope only, so it follows the wrapped k.
- The wrap starts where the local slope reaches 1, at truth |eta| about 0.85. It also hits some muons down to 0.8 because of
  the slope resolution.
- The 31 are the partial cases (some stubs wrapped, some not). Most of the effect lies beyond |deta| = 1.0.
  95 more barrel SA muons with the right phi have |deta| >= 1.0. For truth |eta| 0.9 to 1.1, 70 of 74 barrel SA muons have an
  eta of the opposite sign.
- This is an emulator issue (an overflow in the stub conversion), not a resolution effect. Code lines are below.
- A second, smaller cause is a theta slope that is simply mismeasured. It affects about 3 % of theta stubs at |eta| < 0.8.
  It accounts for 7 of the 31, but only 2 of those 7 are measured (stubs exist only for SingleMuPt10).

The code (release, read only)
- The DT emulator writes the theta slope as an int, k = round(slope * 2^15): DTTrigPhase2Prod.cc:1034 and 1055,
  KRES_CONV = 65536/2 at DTTriggerPhase2/interface/constants.h:368. The slope of the theta superlayer has no range cut.
  MuonPathSLFitter.cc:251 cuts |slope| only for sl != 1 (the phi superlayers). The sign is set at line 380.
- The GMT stub conversion casts it into 16 bits: L1TPhase2GMTBarrelStubProcessor.cc:146
  `ap_int<16> k = pairs.thetaDigi().k();`. A slope of 1.0 or more wraps, for example 1.03 becomes -0.97.
  The clamp at lines 165-173 (its comment notes that upstream k is a plain int) is applied only to the wheel-centre k used
  when there is no theta segment. It is not applied to the k of a real theta segment.
- KMTF uses stub eta2 (= this k) as a kSlope measurement in the Kalman update: KMTFCore.cc:995 and 1001, the gains at
  1097-1102. satKSlope (line 1449) cannot undo the wrap, because the value is already in range.
- The SA eta comes from kSlope alone: KMTFCore.cc:1249-1252 gives hwEta = round(0.03602 kSlope + 0.6684) and
  eta = hwEta pi/2^12 (line 1279). Phase2L1TGMTKMTFProducer.cc:107 sets the SA hwEta from it. The wheel-based
  coarse eta (calculateEta, line 1489) is computed but no longer used for the SA (comment at lines 1245-1247).
  So |eta(SA)| can never exceed 0.906 (kSlope = 32767). That limit is a separate, smaller effect, of 0.3 at most at |eta| 1.2.

Measured (SingleMuPt10, the only sample with stubs. GMT stubs from sa-loss 2026-12-13-v1 tables-v1/gmt_stubs.csv, the same
500 events 1001-8300. The k column there is offline_eta2 = k * 2/2^16, taken after the 16-bit cast)
- Theta stubs within 0.1 in phi of a truth muon, k against sinh(eta truth), by truth |eta| (summary.txt A). The columns are
  N, k of opposite sign, and k within 0.15 of the wrapped value.
  0-0.3: 289, 6, 275. 0.3-0.6: 267, 4, 256. 0.6-0.8: 107, 5, 101. 0.8-0.88: 68, 26, 37. 0.88-1.0: 59, 53, 51. 1.0-1.3: 56, 52, 47.
  Below the wrap, the median k / sinh(eta) is 1.01 to 1.05 (check_misc.txt). The local slope therefore reaches 1 at |eta| about 0.86.
- The theta stub z is fine (median |z - z truth| 2.7 cm at MB1 and MB2, 7 cm at MB3). Only the slope is broken.
- The SA level, SingleMuPt10 barrel SA associated by phi only (summary.txt C). The columns are N, then the number with a
  theta stub of flipped sign, then the number with a stub off by more than 0.3 that is not flipped.
  |deta| < 0.2: 263, 11, 5. 0.2-0.5: 6, 3, 0. 0.5-1.0: 4, 3, 1. >= 1.0: 28, 28, 0.
  Every SingleMuPt10 SA with |deta| >= 0.5 (32 of 32) has a bad theta stub. The 0.5 window association (P) finds 269 SA.
  Of these, 19 have a bad theta stub and the fit still lands within 0.5.
  The 3 remaining SA at 0.2-0.5 without a bad stub have a wheel 0 MB1 stub with no theta (k = 0), which pulls the eta to 0.
- The 4 SingleMuPt10 muons among the 31:
  evt 4141, eta +0.80: MB1 k = -1.00 (wrap), MB2 and MB3 k = 0.95 and 0.93. SA eta +0.07.
  evt 3942, eta -0.90: MB2 k = +0.90 (wrap of -1.03), MB1 k -0.41 with z 64 cm off. SA eta -0.24.
  evt 3961, eta -0.72: MB1 k = +0.42, against a truth slope of -0.78. This is mismeasured, not a wrap. SA eta +0.26.
  evt 1016, eta -0.12: MB2 and MB3 k = -0.83 and -0.74, against a truth slope of -0.12. This is mismeasured. SA eta -0.73.
- The mismeasured slopes at |eta| < 0.8: 21 of 663 theta stubs have |k - sinh(eta)| > 0.3. They spread over 10 of 121
  chambers, and no chamber flips always (sector from the stub phi, approximate). So it is not a fixed sign convention
  of one chamber. Its cause in the DT theta fit is not found.

Measured (all five samples, from the ntuples. barrel_sa_pw.csv, summary.txt B)
- Barrel SA associated by phi only (PX: nearest SA in phi within 0.05 of the truth at MB1, no eta bound, made here for this
  study), prompt truth pT > 2 GeV. The columns are N, |deta| < 0.2, 0.2-0.5, 0.5-1.0, >= 1.0.
  Truth |eta| < 0.8: 898, 859, 28, 10, 1. Truth |eta| >= 0.8: 173, 52, 6, 21, 94.
  Per sample, |eta| >= 0.8: SingleMuPt10 47, 16, 1, 2, 28. SingleMuPt100 57, 13, 3, 10, 31. ZMM 56, 16, 2, 8, 30.
  TTbar 6, 2, 0, 1, 3. BsToMuMu 7, 5, 0, 0, 2.
- Truth |eta| 0.9 to 1.1: SA eta of the opposite sign in 70 of 74.
- The phi of these SA is right. |dphi(SA, track at MB1)| is at most 0.069 for all 126 with |deta| >= 0.5.
  No other truth muon lies within 0.1 in phi and 0.3 in eta of their SA eta (0 of 126), so they belong to the muon.
- The 31 are reproduced exactly (4, 16, 9, 1, 1). All have SA quality 0 and no other barrel SA within 0.05 in phi.
  The KMTF rerun gives 2 stubs for 18, 3 for 11 and 4 for 2.

How many of the 31 are explained by each cause
- Theta slope wrap: 24, all with truth |eta| 0.78 to 0.97 (SingleMuPt10 2, SingleMuPt100 13, ZMM 8, TTbar 1).
  2 are measured with stubs (4141, 3942). 22 are inferred from their truth |eta|, using the stub table above, where 79 of
  127 theta stubs at |eta| 0.8 to 1.0 are flipped. In all 24 the SA |eta| lies below the truth |eta| or has the opposite sign,
  as a wrap predicts.
- Mismeasured theta slope: 2 measured (1016, 3961). It is the likely cause for 5 more at truth |eta| 0.26 to 0.65
  (SingleMuPt100 2857, 8837, 8843, ZMM 4900, BsToMuMu 267188), which have no stubs. Not shown, so open.
- The no-theta wheel-centre stubs and the coarse eta LUT explain none of the 31. The wheel-centre k gives at most a
  0.2 to 0.3 offset (wheel 0 MB1 gives eta 0). notheta_hweta.csv lists the eta per wheel and station.

Link to the duplicate-cleaning lead (coordinator 13:14 PT)
- The "no truth within dR 0.3, opposite eta sign" BMTF muons of the bypass check have truth |eta| 0.93 to 1.04 and SA
  eta -+0.6 to 0.8. These are the |deta| >= 1.0 group here, from the same wrap.
- Several events are the same muons as in the 31: SingleMuPt10 4141, ZMM 11334 and 11360, TTbar 7592.
  The answer to that lead is the same code line. It is not a sign error in the KMTF eta code.

What this means for the barrel window (for A. Yagil to decide)
- With a 0.5 window, 115 of the 173 barrel SA at truth |eta| >= 0.8 (|deta| >= 0.5, most of them from the wrap) are not matched to
  their track. A window of 1.0 recovers only the 21 partial cases. "No eta cut" recovers all of them, at the cost of
  the extra tracks shown in v5 plot 3.
- Clamping k in the stub conversion, in place of the wrap, would likely make most of them land near |eta| 0.9 (inferred, not tested).

Still open
- 5 of the 31 (|eta| < 0.78, no stubs) are not explained with data.
- The DT reason for the mismeasured slopes (3 % of theta stubs) is not found.
- Proposed cmsRun jobs, not run:
  (1) The smallest one. Run the sa-loss dump (code/rerun_l1mu_cfg.py with dump_objects.py) with eventsToProcess set to the
      about 30 events of the 27 non-SingleMuPt10 muons in SingleMuPt100, ZMM, TTbar and BsToMuMu. Add a line that writes the raw
      thetaDigi().k() (int, before the 16-bit cast). This turns the 22 inferred wraps and the 5 open cases into measured ones.
  (2) The causal test. Patch L1TPhase2GMTBarrelStubProcessor.cc:146 in a local checkout to saturate k at +-32767,
      rerun KMTF (kmtf-aphi-wrap kmtf_rerun_cfg.py) on the SingleMuPt10 500 events, and compare the SA eta.
- Firmware: whether the firmware stub word has the same 16-bit slope field (a design limit) or the issue is only in
  the emulator is not known.
- The edges of the wheel in z (134 and 401 cm) used for the wheel_mb1 and wheel_mb2 labels are nominal, not read from the geometry.

Files (all in this folder)
- barrel_eta.py: per barrel SA table barrel_sa_pw.csv (truth, SA eta, hwEta, kSlope read back from hwEta, KMTF rerun
  nstub, wheel crossed, the in_P, in_PW and in31 flags, and the stubs and bad-slope counts for SingleMuPt10).
  notheta_hweta.csv. Log run.log.
- stub_k.py: stub_k_singlemupt10.csv (each stub near a truth muon, with k, z, truth slope and wrapped slope). Log run_stub_k.log.
- check_misc.py: check_misc.txt (slope scale, other muons near).
- summary.py: summary.txt (every count in this README).
- plot_barrel_eta.py: barrel_eta_wrap.png and barrel_eta_wrap.pdf.
  Left, the stub k against the truth slope with the wrap line. Right, the SA eta against the truth eta, with the 31 circled.
  The colours are the same as in v5. The palette validator was not run.
Commands (cmsenv python, CPU, about 1 minute each). Run them in the order barrel_eta.py, stub_k.py, check_misc.py,
summary.py, plot_barrel_eta.py, each with this folder as the argument, under OMP/OPENBLAS/MKL_NUM_THREADS=1 and nice -n 19.
