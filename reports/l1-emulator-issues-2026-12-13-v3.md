# Issues found in the Phase-2 L1 muon emulation in CMSSW_20_1_0_pre5

DRAFT v3 for A. Yagil only, 13 December 2026. Not sent, posted or shared.

For the developers of the Phase-2 L1 muon trigger emulation (GMT, EMTF++, KMTF).

## Labels

[M] means measured on our reruns of the emulator or counted by us.
[I] means inferred from reading the code or from the measurements.
[C] means a fact of the release code, read at the file and line cited.
"checked" after [M] means an independent recomputation by a fresh analyst, from our saved data and with its own code, gave the same numbers.
"bookkeeping checked" means a fresh analyst reproduced the number from our saved per-muon tables only, and could not recompute the matching to the simulated muons.
"from the check" means the number was produced by the independent check and not by our own analysis.
"not checked" means nobody but us has computed the number.

## Summary

We found these issues while matching L1 standalone (SA) muons to HLT tracks for the muhlt study.
All work uses CMSSW_20_1_0_pre5 RelVal samples with PU200 and geometry D128.
A muon counts as found when an SA muon lies within dR 0.1 of the muon's simulated position in the muon stations.

1. In the endcap, 169 of 444 muons of 10 GeV have no L1 SA muon. [M, checked] All 169 have a valid in-time EMTF++ track within dR 0.3, and for 165 of them the nearest such track fails only the relevance cut of the GMT translator, which keeps only tracks with the maximum relevance score of 127. [M, from the check] Our study, which counts a track as near only if its quality is above 3, finds such a track for 168 of the 169, and all 168 fail only the relevance cut. [M, not checked]
2. In the barrel to endcap overlap, 35 of 134 muons of 10 GeV have no L1 SA muon. [M, checked] Barrel DT stubs carry z in cm in the field the GMT reads as eta. No DT stub in the events of the lost overlap muons passes the eta test of stub attachment [M, checked], and none near the found overlap muons does [M, not checked]. For 33 of the 35 lost muons an OMTF candidate with fewer than two stubs lies within dR 0.1, and the cleaner removes it. [M, checked] We infer that these 33 are lost because their DT stubs are not attached. [I]
3. The barrel Kalman track finder (KMTF) holds the station 1 to vertex phi propagation constant 5.653 in a fixed-point type with range -2 to 2, where it wraps to 1.653. Only the vertex phi of the KMTF tracks changes. The L1 SA muons are not affected. [M, checked] Correcting the constant moves the median vertex phi bias of matched 10 GeV prompt-list tracks from -0.23 to +0.07 rad. [M, checked] The fix makes the tails worse in two places. In ZMM the 95% point of the prompt-list |vertex phi minus generator phi| grows from 0.136 to 0.230 rad. [M, checked] Matched displaced-list tracks do not clearly improve and get large tails, and their ZMM 95% point grows from 0.91 to 2.20 rad. [M, from the check]
4. Three smaller fixed-point overflows sit in the same propagation step. Two have no effect today. One changes the vertex phi of one track per sample. [M, checked]

We copied the GMT translator and cleaner with the cuts as parameters and reran them on the same events.
Loosening the relevance cut to 120 or more recovers 136 of the 169 lost endcap muons in SingleMuPt10, and 33 stay lost. [M, checked]
Computing the barrel stub eta from z takes the SingleMuPt10 overlap from 99 to 130 of 133 found. [M, checked] The 31 muons gained are 31 of the 33 lost to the stub requirement. [M, not checked]
The cost of both changes together, against the release, is more unmatched SA muons per event, 0.156 to 0.188 in SingleMuPt10, 0.177 to 0.223 in ZMM and 0.090 to 0.130 in TTbar. [M, checked]
Found muons with two or more SA muons rise in SingleMuPt10 from 17 to 27 in the barrel, 11 to 29 in the overlap and 45 to 66 in the endcap. [M, checked]
Trigger rates were not measured.

Three further observations are not understood and are listed at the end. None of them is established as an emulator issue.

## Issue 1. EMTF++ tracks are kept only at the maximum relevance score

### What is wrong

The GMT forward translator converts an EMTF++ track to an SA muon only if its relevance score is exactly 127, the maximum.

### Where

L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTFwdMuonTranslator.cc, lines 130 to 133 [C]

```
    // Short-Circuit: Only keep tracks with the max relevance score (127)
    if (track.emtfRels() != 127) {
      continue;
    }
```

The two cuts before it, at lines 121 and 126, keep only valid tracks in bunch crossing 0 and tracks with quality above 3. [C]
The score comes from a lookup table in the EMTF++ emulator, L1Trigger/L1TMuonEndCapPhase2/src/Data/ActivationLut.cc (rels_lut_). Only 30 of its 1024 entries are 127. [C, counted twice, by us and by an independent reader]

### Evidence

Sample RelValSingleMuPt10, 500 events in 5 files, prompt muons of 10 GeV with 1.24 < |eta| < 2.4.
The simulated position used for matching is in CSC station 2 for 423 of the 444 muons and in station 1 for the others.
We reran the L1 muon emulation from the stored inputs. The rerun gives the same 284 endcap SA muons as the stored collection, event by event. [M, checked]

The release finds 275 of the 444 muons and loses 169. [M, checked]

| \|eta\| | lost |
|---|---|
| 1.24 to 1.4 | 0 of 44 |
| 1.4 to 1.6 | 19 of 86 |
| 1.6 to 1.8 | 17 of 94 |
| 1.8 to 2.0 | 19 of 70 |
| 2.0 to 2.2 | 40 of 70 |
| 2.2 to 2.4 | 74 of 80 |

[M, checked]

Our study and the independent check define the track near a lost muon differently, so their breakdowns differ by up to three muons. Both are given below.
The check takes the nearest valid, in-time, vertex-constrained EMTF++ track in dR. The study takes valid, in-time, vertex-constrained tracks within |deta| < 0.3 and |dphi| < 0.3, prefers the track that passes the most translator cuts in order (valid, in time, quality above 3, relevance 127) and then the smallest dR. A lost muon counts as having a near track in the study only if that track has quality above 3.

| Lost endcap muons, SingleMuPt10 | Check | Study |
|---|---|---|
| Near track within dR 0.3 or the window | 169 of 169 | 168 of 169 |
| Near track within dR 0.1 | 167 | 166 |
| Near track scoring 127 | 0 | 0 |
| Near track fails only the relevance cut | 165 | 168 |
| Near track fails the quality cut too (quality 3 or less) | 4 | 1 (not counted as near) |
| Near track quality 14 or 15 | 162 | 165 |
| Relevance 126 / 120 to 125 / 98 to 119 / below 98 | 63 / 73 / 18 / 15 | 63 / 74 / 19 / 12 |
| Relevance 126 / 120 to 125 / 100 to 119 / 99 or below | not computed | 63 / 74 / 17 / 14 |

Check column [M, from the check], check/run1.log. Study column [M, not checked], recomputed by us from classified_v1.csv.
The 169th muon (event 8215, eta -1.47) has only one near track, valid and in time with quality 2 and relevance 0, so the study does not count it as near.
The last row uses the relevance bins of the study's code (code/details.py, line 11). The study's earlier quote of 63, 74, 18 and 13 could not be reproduced from classified_v1.csv with either set of bin edges and is dropped.

### Effect

The endcap SA efficiency for 10 GeV muons is 275 of 444 in this sample, and falls to 6 of 80 at 2.2 < |eta| < 2.4. [M, checked]
Muons lost here are missing from everything downstream that uses the L1 SA muons. [I]

### Suggested fix

Replace the equality with a lower threshold. Section "Measured effect of loosening the cuts" gives the gain and the cost for a threshold of 120.
We do not know why the cut is set at 127. If it is meant to stand in for a not yet tuned network output, the threshold should be revisited together with the relevance table. [I]

## Issue 2. Barrel stubs carry z in the eta field, so OMTF candidates get no DT stubs

### What is wrong

The GMT attaches a muon stub to an OMTF candidate when |dphi| < 0.3 and |deta| < 0.3. [C]
For barrel DT stubs the field read as eta holds z in cm, in both branches of the stub builder. [C]
A DT stub could pass the eta test only if its z in cm happened to lie within 0.3 of the muon's eta. [I]
In this sample the 1570 in-time DT stubs have values from -650 to 652. 120 of them have |value| < 1.5, and 117 of these are 0.503, the z of the wheel 0 centre used when the stub has no theta segment (22 x 1500 / 2^16 cm, L1TPhase2GMTBarrelStubProcessor.cc lines 121, 158 and 160). [M, from the check, check/run1.log and check/run2.log] [C for the 0.503]
We tested the eta test for two sets of DT stubs. The 182 in-time DT stubs in the events of the 35 lost overlap muons, counted once per lost muon, are compared with the muon's eta, and none passes. [M, from the check, check/run2.log] For the 99 found overlap muons, the DT stubs within |dphi| < 0.3 of the nearest translated candidate (present for 80 of the 99) are compared with the muon's eta, and none passes. [M, not checked, details_v1.txt]
The value 0.503 is within 0.3 of an eta only below 0.81, so it cannot pass for an overlap muon. [I]
OMTF candidates therefore keep only their endcap stubs. The cleaner removes candidates with fewer than two stubs, so an OMTF candidate with less than two endcap stubs is lost. [C for the cuts, M, checked, for the counts below]

### Where

L1Trigger/Phase2L1GMT/src/L1TPhase2GMTBarrelStubProcessor.cc, lines 177 to 183. The last two arguments of setOfflineQuantities are eta1 and eta2 (DataFormats/L1TMuonPhase2/interface/MuonStub.h, line 118), and zPhys = z * (1500. / (1 << 16)) at line 147. [C]

```
  if (pairs.thetaDigi().quality() >= 0) {
    stub.setEta(z, k, 3);
    stub.setOfflineQuantities(globalPhi, float(phiS.phiBend() * 0.49e-3), zPhys, kPhys);
  } else {
    stub.setEta(z_centerDigi, k_centerDigi, 0);
    stub.setOfflineQuantities(globalPhi, float(phiS.phiBend() * 0.49e-3), z_centerPhys, k_centerPhys);
  }
```

L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTStubProducer.cc, line 93. The hybrid copy of each barrel stub, which the translator reads, copies offline_eta1 unchanged, so it still holds z in cm. [C]

```
  hybrid.setOfflineQuantities(stub.offline_coord1(), stub.offline_coord2(), stub.offline_eta1(), stub.offline_eta2());
```

L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTFwdMuonTranslator.cc, lines 232 to 235. With etaQuality 3 or 0, both DT cases, offline_eta1 is used. [C]

```
      float deltaEta = (stub->etaQuality() == 0 || (stub->etaQuality() & 0x1))
                           ? fabs(stub->offline_eta1() - mu.p4().eta())
                           : fabs(stub->offline_eta2() - mu.p4().eta());
      if (deltaPhi < 0.3 && deltaEta < 0.3 && deltaPhi < dPhi) {
```

L1Trigger/Phase2L1GMT/src/SAMuonCleaner.cc, lines 48 and 49, applied to OMTF and EMTF candidates within each track finder (lines 143 to 150). [C]

```
    if (source.stubs().size() > 1)
      out.push_back(source);
```

The same requirement is applied a second time in interTFClean, at line 63 to OMTF candidates after their stubs shared with EMTF++ muons are removed, and at line 71 to KMTF candidates after their stubs shared with OMTF muons are removed. [C]

### Evidence

Same sample and rerun as issue 1, prompt muons of 10 GeV with 0.83 < |eta| < 1.24. The rerun gives the same 163 overlap SA muons as the stored collection, event by event. [M, checked]

The release finds 99 of the 134 muons and loses 35. [M, checked]
It loses 32 of 54 at 0.83 < |eta| < 1.0 and 3 of 80 at 1.0 < |eta| < 1.24. [M, checked]
For 33 of the 35 lost muons an OMTF candidate lies within dR 0.1 of the muon. In the translator output it has 0 stubs (15 muons) or 1 stub (18 muons), so the cleaner removes it. [M, checked]
That these 33 are lost because their DT stubs are not attached is our inference. [I] The eta fix tested below recovers 31 of them. [M, not checked, see "Gain"]
The two it does not recover are in events (1, 80, 7904) at eta -0.888 and (1, 40, 3962) at eta -0.894. In both the OMTF candidate has 0 stubs, and only one DT stub and no CSC stub lie within |dphi| < 0.3 of it. [M, from the check, check/run1.log, columns n_dt_dphi03 and n_csc_dphi03] So with the eta fix it can get at most one stub, and the cleaner still removes it. [I] Both are found when the stub requirement is dropped. [M, not checked, n_om0 in tables/singlemu-500-v2_truth.csv of the v2-bypass study]
Of the other two lost muons, one has an EMTF++ track with relevance 124 (issue 1), and one has no muon station hits to match to. [M, from the check]
The 134 muons include that muon with no station hits, which counts as lost here. The section "Measured effect of loosening the cuts" leaves it out and counts 133 for that reason.

### Effect

The overlap SA efficiency for 10 GeV muons is 99 of 134, and 22 of 54 at 0.83 < |eta| < 1.0. [M, checked]
The same eta test is applied to EMTF++ tracks. We have not checked whether DT stubs would be expected on EMTF++ tracks near |eta| 1.2.

### Suggested fix

Give barrel stubs an eta in the field the translator reads, for example eta = asinh(z / R_station) with the station radii already in the stub processor (445, 526, 635 and 730 cm), or have the translator convert z for barrel stubs. Section "Measured effect of loosening the cuts" shows that this recovers 31 of the 33 overlap muons lost to the stub requirement.
Another possible route, which we have not tested. The stub processor also holds buildStub (line 30) and buildStubNoEta (line 75), which put a coarse eta in offline_eta1 (line 113), but makeStubs calls only buildStubwithZandkSlope (line 216). [C] In buildStubwithZandkSlope offline_eta2 holds the slope k. Without a theta segment it is z / R of the station by construction (line 162) [C], and asinh(offline_eta2) would then be an eta [I]. With a theta segment k comes from the theta fit. In our sample the ratio of offline_eta2 to z / R_station for the 1082 DT stubs with a theta segment has a median of 0.98, but only 613 lie between 0.8 and 1.2, and 243 have the opposite sign. [M, not checked, from tables-v1/gmt_stubs.csv of the v1 sa-loss study] So asinh(offline_eta2) is not a ready eta for those stubs, and asinh(z / R_station) is the safer choice. [I]
Dropping the stub requirement for OMTF candidates in the cleaner gives about the same overlap gain. In SingleMuPt10 it finds 132 of 133 against 130 of 133 with the eta fix, and in ZMM the two changes each find 78 of 78. It leaves 107 unmatched OMTF muons in SingleMuPt10, 47 in ZMM and 41 in TTbar. That is 3 to 5 times the eta fix (32, 16 and 9) and 4 to 8 times the release (24, 8 and 5). [M, checked] So we consider the eta fix the better repair. [I, from these counts]

## Issue 3. The KMTF phi propagation to the vertex uses a wrapped constant

### What is wrong

The step from muon station 1 to the vertex multiplies the curvature K by aPhi[0] = 5.6533 (L1Trigger/Phase2L1GMT/python/gmtKMTFMuons_cfi.py, line 15). [C]
The code converts it to ap_fixed<BITSPARAM + 1, 2> = ap_fixed<15, 2> (BITSPARAM = 14 in interface/KMTFCore.h, line 142), whose range is -2 to 2. [C]
A test program compiled with the release HLS headers prints ap_fixed<15,2>(5.6533349391874275) = 1.65332031. [M, checked]
So the propagation uses 1.653 K where 5.653 K is configured.

Units used below. K is the KMTF curvature at the muon stations, an integer proportional to charge over pT. The function ptLUT converts it as pT = 2^15 / (1.25 |K|) GeV, with |K| clamped to the range 103 to 8191 (KMTFCore.cc, lines 1520 to 1537, clamp at lines 1524 to 1527, BITSCURV = 16 at KMTFCore.h line 137). [C] Phi is in hardware units of pi / 2^17 rad, so 2^18 units are 2 pi (KMTFCore.cc, line 1278, and BITSPHI = 18 at KMTFCore.h line 138). [C]
The measured size of the change is as follows. In SingleMuPt10 the median |vertex phi with the fix minus released vertex phi| over all 137 tracks is 0.347 rad, and in ZMM over all 113 tracks 0.116 rad. [M, not checked, check_4K.out] The median bias of matched prompt-list tracks at 10 GeV moves by 0.30 rad, from -0.23 to +0.07 rad. [M, checked]

### Where

L1Trigger/Phase2L1GMT/src/KMTFCore.cc, line 570 [C]

```
  ap_fixed<BITSCURV, BITSCURV> phi11 = ap_fixed<BITSPARAM + 1, 2>(aPhi_[step - 1]) * ap_fixed<BITSCURV, BITSCURV>(K);
```

### Evidence

We reran the KMTF from the stored stubs on one RelValSingleMuPt10 file (100 events) and one RelValZMM_14 file (84 events), once as released and once with the fix below. Nothing else differed.

The KMTF writes two lists of tracks. The prompt list is cleaned with the vertex-constrained ranking and the displaced list with the unconstrained ranking (KMTFCore.cc, lines 341 and 342), and they feed the prompt and displaced SA muons. [C]
Each track is matched to the generator muon nearest in eta among those within 0.5 rad of the track's phi at the muon stations. 64 of 64 SingleMuPt10 and 54 of 56 ZMM prompt-list tracks are matched. [M, checked]

Only phiAtVertex changes, for 137 of 137 and 113 of 113 KMTF tracks. Every other track field, and every field of every SA muon, is identical. [M, checked]
Modulo 2 pi, the change equals 4 K for all tracks but one per sample, 136 of 137 and 112 of 113. The exception in each sample is the overflow of issue 4. Without the modulo it equals 4 K for 129 of 137 and 109 of 113, because the vertex phi wraps around 2 pi in the other tracks. [M, checked, check/ana.out]

The table gives, for matched prompt-list tracks, the median of charge times (vertex phi minus generator phi) in rad, with its bootstrap 68% interval. The last column counts the tracks whose |vertex phi minus generator phi| is smaller with the fix than released, with its 68% Clopper-Pearson interval. [M, checked, intervals of the counts computed by us from the checked counts]

| Sample | Tracks | Released | Fixed | Fixed closer to generator phi |
|---|---|---|---|---|
| SingleMuPt10 | 64 | -0.23 (-0.24 to -0.23) | +0.07 (+0.06 to +0.08) | 52 of 64, 0.81 (0.75 to 0.86) |
| ZMM | 54 | -0.06 (-0.07 to -0.06) | +0.01 (+0.01 to +0.02) | 41 of 54, 0.76 (0.69 to 0.82) |

The bootstrap treats tracks as independent, also when two tracks share a generator muon.
In ZMM the 95% point of |vertex phi minus generator phi| grows from 0.136 to 0.230 rad with the fix. [M, checked]
Displaced-list tracks do not clearly improve. The displaced lists hold 73 tracks in SingleMuPt10 and 57 in ZMM, of which 72 and 56 are matched to a generator muon with the same rule. The fix brings the matched tracks closer for 39 of 72 in SingleMuPt10 and 33 of 56 in ZMM, and the ZMM 95% point of their |vertex phi minus generator phi| grows from 0.91 to 2.20 rad. [M, from the check, check/ana.out]
After the fix a bias of about +0.07 rad remains at 10 GeV. We have not understood it. One possibility is that the vertex constraint phi gain (KMTFCore.cc, lines 1213 to 1215) was tuned on the wrapped propagation. [I]
These are small samples, meant to show the size and sign of the effect.

### Effect

Only KMTFTrack::phiAtVertex is affected. It is set for every track at step 0 (KMTFCore.cc, lines 258 to 260), and overwritten by the vertex constraint (lines 268 and 269, gain applied at lines 1213 to 1215) only when the track has more than one stub. [C]
The SA muon phi is phiAtMuon / 32 for prompt and displaced muons (plugins/Phase2L1TGMTKMTFProducer.cc, lines 108 and 138), and the four-vector phi also uses phiAtMuon (KMTFCore.cc, line 1278). [C] So the L1 SA muons are not affected. [M, no SA muon changed]
In the whole release source (.cc, .h, .cpp, .C, .py and .xml files), phiAtVertex of the Phase-2 KMTF is read only in debug printouts of KMTFCore.cc and where KMTFCore.cc copies it unchanged into the track (lines 1269 and 1274), besides its getter in DataFormats/L1TMuonPhase2/interface/KMTFTrack.h. The other hits are the Phase-1 Kalman classes (L1TMuonBarrelKalmanAlgo.cc, L1MuKBMTrack) and an unrelated argument name in RecoTracker/TkTrackingRegions/src/OuterHitPhiPrediction.h. [C, searched by us and by an independent reader] Code outside the release was not searched.
The KMTF tracks are written out ("keep *_l1tKMTFMuonsGmt_*_*", L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py, line 175), so any analysis that reads phiAtVertex gets the wrapped value. [C for the keep statement, I for the consequence]

### Suggested fix

Give the constant two more integer bits and keep the product in the phi width, so that it wraps modulo 2 pi like phi itself. In KMTFCore.cc, line 570, and in the printout at line 575

```
  ap_fixed<BITSPHI, BITSPHI> phi11 = ap_fixed<BITSPARAM + 3, 4>(aPhi_[step - 1]) * ap_fixed<BITSCURV, BITSCURV>(K);
```

Steps 2 to 4 are bit for bit identical with this change. [I]
The fix removes the wrap but leaves the bias above, so the vertex constraint may need retuning.
If the firmware holds the constant with the same width, it should be checked there too. If the firmware is correct, the emulator does not match it for phiAtVertex. [I]

## Issue 4. Smaller fixed-point overflows in the same propagation step

All in L1Trigger/Phase2L1GMT/src/KMTFCore.cc. Values from the compiled test program with the release HLS headers. [M, checked]

| Line | Value | Type | Becomes | Effect |
|---|---|---|---|---|
| 582 | aPhiB[0] = -2.02 | ap_fixed<14,1> | -0.020 | none seen |
| 584 | bPhiB[0] = -1 | ap_ufixed<15,1> | +1.0 | none seen |
| 570 | product of 1.653 and K | ap_fixed<16,16> | wraps for \|K\| above 19820 | vertex phi of 1 track per sample |

```
  ap_fixed<BITSCURV, BITSCURV> phiB11 = ap_fixed<BITSPARAM, 1>(aPhiB_[step - 1]) * ap_fixed<BITSCURV, BITSCURV>(K);
  ap_fixed<BITSPHIB + 1, BITSPHIB + 1> phiB12 =
      ap_ufixed<BITSPARAM + 1, 1>(bPhiB_[step - 1]) * ap_fixed<BITSPHIB, BITSPHIB>(phiB);
```

The phiB from lines 582 and 584 is overwritten at step 1 by the second-order vertex block (lines 614 to 628), which uses ap_fixed<10, 4>(aPhiB_[step - 1]) = -2.03125. So we see no effect on any output. [I from the code, and M, no other field changed]
bPhiB[0] = -1 goes into an unsigned type. This is a sign or type error with no effect today. [I]
The 16-bit product phi11 wraps in 1 of 137 SingleMuPt10 tracks (|K| = 22082) and 1 of 113 ZMM tracks (|K| = 21385), both in the displaced list. [M, checked]
With the correct 5.653 the 16-bit product would overflow for |K| above 5796 (32767 / 5.6533). [I]
By the curvature to pT relation of ptLUT, pT = 2^15 / (1.25 |K|) GeV (KMTFCore.cc, lines 1520 to 1537) [C], |K| = 5796 corresponds to a pT of about 4.5 GeV at the muon stations [I].
22 SingleMuPt10 and 9 ZMM tracks are above that bound. [M, checked] So a fix of issue 3 must widen the product too, as the suggested fix does. [I]
All other configured KMTF constants we tested are in range and only quantised. [M, not checked]
We did not check the gain lookup tables in packedGainLUTs.root.

## Measured effect of loosening the cuts

We copied the GMT forward translator and the SA cleaner and made the cuts parameters. We then reran them on the same events as the release, in these variants.
"Released" reproduces the stored release SA muons event by event in all 960 events of the three samples. [M, checked]

Samples RelValSingleMuPt10 (500 events), RelValZMM_14 (260 events) and RelValTTbar (200 events), PU200, D128.
The muons counted as found or lost are the prompt simulated muons of the signal interaction, with a production vertex within 1 cm of the beam line in the transverse plane, pT above 2 GeV, |eta| < 2.4 and a simulated position in the muon stations. A muon is found when an SA muon lies within dR 0.1 of its mean simulated position in ME2 or MB2, or in ME1 or MB1 when the station 2 position is missing.
An SA muon is unmatched when no simulated muon has a station position (ME1, ME2, MB1 or MB2) within dR 0.3 of it. Our study counts for this every muon of the signal interaction with pT of at least 0.5 GeV from any vertex (code/eff_fake.py, line 5). The independent check uses every simulated muon with pT of at least 0.5 GeV from any vertex in the same simulated-muon ntuples (check2/code/analyse.py, line 176). These ntuples hold only the particles of the signal interaction, so pileup muons are not in them, and an SA muon from a real pileup muon counts as unmatched. The unmatched counts are therefore an upper bound on fake SA muons. [I]
The barrel is |eta| < 0.83, the overlap 0.83 < |eta| < 1.24 and the endcap 1.24 < |eta| < 2.4.
The SingleMuPt10 overlap count here is 133 (see issue 2).
"No OMTF stub requirement" sets the minimum number of stubs of OMTF candidates in the cleaner to 0.

| Variant | Endcap, SingleMu | Overlap, SingleMu | Overlap, ZMM | Unmatched SA per event, SingleMu / ZMM / TTbar |
|---|---|---|---|---|
| Released | 275/444 | 99/133 | 57/78 | 0.156 / 0.177 / 0.090 |
| Relevance at least 120 | 411/444 | 100/133 | 57/78 | 0.172 / 0.192 / 0.110 |
| No relevance cut | study 439/444, check 440/444 | 100/133 | 57/78 | 0.812 / 0.954 / 0.920 |
| Barrel stub eta from z | 275/444 | 130/133 | 78/78 | 0.172 / 0.208 / 0.110 |
| No OMTF stub requirement | 275/444 | 132/133 | 78/78 | 0.322 / 0.327 / 0.270 |
| Both, relevance at least 120 | 411/444 | 131/133 | 78/78 | 0.188 / 0.223 / 0.130 |

[M, checked] for every entry except the endcap count with no relevance cut, where the study and the check differ and both values are shown.

The independent check recomputed these counts from the output files of the reruns and the simulated muons, with its own code. It agrees on every count but one. With no relevance cut it finds 440 of 444 endcap muons in SingleMuPt10, against 439 in our study (1.6 < |eta| < 2.0, 164 against 163 of 164). The 440 equals 275 found plus the 165 lost muons whose nearest EMTF++ track fails only the relevance cut in the check of issue 1. [I, a coincidence of counts that we have not traced muon by muon] We have not looked into the difference.

### Gain

Relevance at least 120 takes the SingleMuPt10 endcap from 275 to 411 of 444. It recovers 136 of the 169 lost muons, and 33 stay lost. At 2.2 < |eta| < 2.4 it goes from 6 to 67 of 80. In ZMM the endcap goes from 159 to 170 of 175. [M, checked]
Barrel stub eta from z takes the overlap from 99 to 130 of 133 in SingleMuPt10. In ZMM it goes from 57 to 78 of 78 and in TTbar from 13 to 21 of 25. It also raises the barrel from 244 to 251 of 279 in SingleMuPt10 and from 110 to 114 of 131 in ZMM. [M, checked]
The 31 muons gained are 31 of the 33 lost to the stub requirement (issue 2). We found this by joining the per-muon table of the v1 study (classified_v1.csv, category G) with the per-muon table of the reruns (tables/singlemu-500-v2_truth.csv, column n_bz). No saved file shows the join, and the bookkeeping check did not test it. [M, not checked] Issue 2 describes the two that are not recovered.
No variant loses a muon that the released emulation finds. [M, bookkeeping checked]

### Cost in unmatched SA muons

Relevance at least 120 raises the unmatched EMTF++ muons from 3 to 12 in SingleMuPt10, 0 to 4 in ZMM and 1 to 7 in TTbar. Above an SA pT of 20 GeV it adds 6, 4 and 4. [M, checked]
Removing the relevance cut adds 0.66 to 0.83 unmatched SA muons per event, with 347 unmatched EMTF++ muons in SingleMuPt10, 208 in ZMM and 171 in TTbar. [M, checked]
The total grows less than the unmatched EMTF++ count, because unmatched OMTF muons fall when more EMTF++ muons are kept. In SingleMuPt10 they go from 24 to 23 with relevance at least 120 and from 24 to 8 with no relevance cut, in ZMM from 8 to 8 and 8 to 2, and in TTbar from 5 to 3 and 5 to 1. [M, checked] The total number of OMTF SA muons falls the same way, from 163 to 103 and 81 in SingleMuPt10. [M, checked] Our reading is that the inter-track-finder cleaning removes from each OMTF candidate the stubs it shares with a kept EMTF++ muon, and then drops it if fewer than two stubs remain (SAMuonCleaner.cc, lines 58 to 64). [I]
Barrel stub eta from z raises unmatched OMTF muons from 24 to 32 in SingleMuPt10, 8 to 16 in ZMM and 5 to 9 in TTbar. [M, checked] Above an SA pT of 10 GeV the number of unmatched OMTF muons is the same with and without this change, 0 in SingleMuPt10, 1 in ZMM and 0 in TTbar. [M, not checked]
No OMTF stub requirement leaves 107, 47 and 41 unmatched OMTF muons [M, checked], of which 17, 7 and 8 have an SA pT above 10 GeV [M, not checked].

### Cost in duplicates

A duplicate is a found muon with two or more SA muons within dR 0.1.
SingleMuPt10, released against both changes with relevance at least 120. Barrel 17 of 244 against 27 of 251, overlap 11 of 99 against 29 of 131, endcap 45 of 275 against 66 of 411. [M, checked]
ZMM, the same comparison. Barrel 3 of 110 against 13 of 114, overlap 4 of 57 against 7 of 78, endcap 32 of 159 against 34 of 170. [M, checked]
No OMTF stub requirement also raises the endcap duplicates, from 45 to 91 in SingleMuPt10 and 32 to 57 in ZMM. [M, checked]

Barrel and overlap muons found by both OMTF and KMTF are not cleaned against each other. Our reading of the code is as follows.
interTFClean (SAMuonCleaner.cc, line 69) calls overlapCleanTrackInter, which drops a KMTF stub only if it compares equal to a stub of an OMTF muon (line 29). [C]
The KMTF reads the barrel stubs from gmtStubs:kmtf (python/gmtKMTFMuons_cfi.py, line 5). The translator, which attaches stubs to OMTF candidates, reads gmtStubs:tps (python/gmtFwdMuons_cfi.py, line 5), which holds hybrid copies of the barrel stubs (Phase2L1TGMTStubProducer.cc, filled at lines 125 to 133). [C]
The hybrid copy divides coord1 and coord2 by 256 and sets quality to 3 (convertToHybrid, lines 84 to 88). MuonStub::operator== compares coord1, coord2 and quality among other fields (DataFormats/L1TMuonPhase2/src/MuonStub.cc, lines 52 to 77). [C]
So a KMTF stub and the hybrid copy of the same DT stub never compare equal. [I]

A separate duplicate study confirms this with data. [M, not checked] On top of both changes, all KMTF and OMTF SA pairs matched to the same muon share a stub in the same chamber at the same offline phi, and none has an exactly equal stub. There are 21 such pairs in SingleMuPt10, 17 in ZMM and 4 in TTbar.
It also tested a fix in which two stubs in the same chamber within 1 mrad in offline phi count as the same in the inter-track-finder cleaning. [M, not checked] This removes all those KMTF and OMTF duplicate pairs (logs/dup_types.txt, where the KMTF-OMTF pairs go from 21, 17 and 4 to none). KMTF SA muons fall from 342 to 282 in SingleMuPt10, unmatched SA muons per event from 0.188 to 0.118 in SingleMuPt10, 0.223 to 0.104 in ZMM and 0.130 to 0.095 in TTbar. No found muon is lost in SingleMuPt10 or TTbar, and one barrel muon is lost in ZMM (114 to 113 of 131). A window of 30 mrad gives identical SA muons, row for row in all three samples (logs/dup_types.txt). The fix was tested only on top of both changes.

### Caveats

Unmatched SA muons include real pileup muons, so they are an upper bound on fakes (see the definitions at the start of this section). [I]
Trigger rates were not measured.

## Observations not understood

Listed so they are not lost. None is established as an emulator issue, and none was studied further.

1. The endcap loss at 2.0 < |eta| < 2.2 differs between files of the same SingleMuPt10 sample, 1 of 10 lost in one file (lumi section 11) and 39 of 60 in the other four. Fisher's exact test gives p = 0.0015 for this table. A Cochran-Mantel-Haenszel test of the one file against the other four over all endcap muons, in |eta| bins of 0.1, gives p = 0.0017. [M, not checked, file_diff_v1.txt of the v2-bypass study, from code/file_diff.py] We reproduced the 1 of 10, the 39 of 60 and the Fisher p from classified_v1.csv. The independent checks reproduced the sample total, 40 of 70, but not the split by file.
2. Some EMTF++ tracks carry the full-scale pT. The EMTF++ pT is a 13-bit code (trk_pt_t is ap_uint<13>, L1Trigger/L1TMuonEndCapPhase2/interface/EMTFTypes.h, line 103) in units of 0.03125 GeV (LSBpt, DataFormats/L1TMuonPhase2/interface/Constants.h, line 92), so the largest code, 8191, is 255.97 GeV. 169 of the 1024 entries of the prompt pT lookup table (prompt_pt_lut_ in ActivationLut.cc) are 8191. [C]
   In SingleMuPt10 (500 events) two endcap muons of 10 GeV are found by an SA muon of 255.97 GeV, in events (1, 40, 3937) and (1, 83, 8300). Their EMTF++ tracks have quality 15 and relevance 127. [M, not checked, classified_v1.csv and tables-v1/sa_muons.csv of the v1 sa-loss study] Two more 10 GeV endcap muons have a nearest track of 255.97 GeV that the translator rejects, in events (1, 11, 1007) and (1, 80, 7916). [M, not checked, classified_v1.csv]
   In TTbar (200 events) three muons of 40, 73 and 86 GeV are matched to SA muons of 255.97 GeV. [M, not checked, sa-match/2026-12-13-v2/ttbar/per_muon.csv]
   Event (1, 11, 1082) of SingleMuPt10 also has a 255.97 GeV track, but it is an unconstrained track of quality 0 and relevance 64, 0.45 from the nearest muon, so its link to that muon is doubtful. [M, from the check, sa-loss v1 check/run2.log]
   We have not studied how often the EMTF++ pT is far from the true pT.
3. One 100 GeV barrel muon in RelValSingleMuPt100 (300 events) crosses near the gap between DT wheels 0 and 1. Its SA muon of 7.2 GeV is built from DT station 2 hits about 75 cm (0.145 rad) off its path. The hits are probably from a secondary particle credited to the muon in the simulation. [M for the positions, I for the reading, not checked]

## Where the data are

Issues 1 and 2. studies/sa-loss/2026-12-13-v1 in the muhlt record, with the independent check in check/. Observation 2 uses the same study and studies/sa-match/2026-12-13-v2/ttbar/per_muon.csv.
Issues 3 and 4. studies/kmtf-aphi-wrap/2026-12-13-v1, with the patch kmtffix.patch and the independent check in check/.
Loosening the cuts. studies/sa-loss/2026-12-13-v2-bypass, results-*-v2.txt and results-unmatched-pt-v2.txt, with the bookkeeping check in check/ and the independent recomputation from the rerun outputs in check2/ (TTbar split in results-ttbar-f2.txt and results-ttbar-f3.txt).
Duplicates and the stub comparison fix. studies/sa-loss/2026-12-13-v3-dedup, results-*.txt, dedup.diff, logs/stub_pairs.txt and logs/dup_types.txt.
Observation 1. studies/sa-loss/2026-12-13-v2-bypass/file_diff_v1.txt and code/file_diff.py there.
Observation 3. studies/sa-match/2026-12-13-v5/mb2-check, mb2_check.py, mb2_check.txt and s100_event36_muon0.txt.
