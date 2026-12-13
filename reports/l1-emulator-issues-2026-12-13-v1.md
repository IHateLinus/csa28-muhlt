# Issues found in the Phase-2 L1 muon emulation in CMSSW_20_1_0_pre5

DRAFT for A. Yagil only, 13 December 2026. Not sent, posted or shared.

For the developers of the Phase-2 L1 muon trigger emulation (GMT, EMTF++, KMTF).

Labels used below.
[M] means measured on our reruns of the emulator.
[I] means inferred from reading the code or from the measurements.
"Checked" means an independent recomputation by a fresh analyst, from our saved tables only and with its own code, gave the same numbers.

## Summary

We found these issues while matching L1 standalone (SA) muons to HLT tracks for the muhlt study.
All work uses CMSSW_20_1_0_pre5 RelVal samples with PU200 and geometry D128.

1. In the endcap, 169 of 444 muons of 10 GeV have no L1 SA muon. Nearly all of them have a good EMTF++ track, which the GMT drops because it keeps only tracks with the maximum relevance score of 127. [M, checked]
2. In the barrel to endcap overlap, 35 of 134 muons of 10 GeV have no L1 SA muon. Barrel DT stubs carry z in cm in the field the GMT reads as eta, so no DT stub is ever attached to an OMTF candidate, and the cleaner then removes OMTF candidates with fewer than two stubs. This explains 33 of the 35. [M, checked]
3. The barrel Kalman track finder (KMTF) holds the station 1 to vertex phi propagation constant 5.653 in a fixed-point type with range -2 to 2, where it wraps to 1.653. Only the vertex phi of the KMTF tracks changes. The L1 SA muons are not affected. [M, checked]
4. Three smaller fixed-point overflows sit in the same propagation step. Two have no effect today. One changes the vertex phi of one track per sample. [M, checked]

With a copy of the GMT translator and cleaner in which the cuts are parameters, loosening the relevance cut to 120 or more and computing the barrel stub eta from z recover nearly all lost muons, at a small cost in unmatched SA muons and with more duplicates. This measurement is not yet independently checked, and trigger rates were not measured.

Three further observations are not understood and are listed at the end. None of them is established as an emulator issue.

## Issue 1. EMTF++ tracks are kept only at the maximum relevance score

### What is wrong

The GMT forward translator converts an EMTF++ track to an SA muon only if its relevance score is exactly 127, the maximum.

### Where

L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTFwdMuonTranslator.cc, lines 130 to 133

```
    // Short-Circuit: Only keep tracks with the max relevance score (127)
    if (track.emtfRels() != 127) {
      continue;
    }
```

The score comes from a lookup table in the EMTF++ emulator, L1Trigger/L1TMuonEndCapPhase2/src/Data/ActivationLut.cc (rels_lut_). Only 30 of its 1024 entries are 127. [M, counted by us from the release file, not checked]

### Evidence

Sample RelValSingleMuPt10, 500 events in 5 files, prompt muons of 10 GeV with 1.24 < |eta| < 2.4.
A muon counts as found when a stored SA muon lies within dR 0.1 of the muon's simulated position in the muon stations (CSC station 2 for 423 of the 444 muons, station 1 for the others).
We reran the L1 muon emulation from the stored inputs. The rerun gives the same 284 endcap SA muons as the stored collection, event by event. [M, checked]

Found 275 of 444, lost 169. [M, checked]

| \|eta\| | lost |
|---|---|
| 1.24 to 1.4 | 0 of 44 |
| 1.4 to 1.6 | 19 of 86 |
| 1.6 to 1.8 | 17 of 94 |
| 1.8 to 2.0 | 19 of 70 |
| 2.0 to 2.2 | 40 of 70 |
| 2.2 to 2.4 | 74 of 80 |

[M, checked]

All 169 lost muons have a valid in-time EMTF++ track within dR 0.3, and 167 within dR 0.1. None of these tracks scores 127. [M, checked]
For 165 of the 169 the relevance cut is the only cut the nearest track fails. The other 4 also fail the quality cut (quality 3 or less). [M, checked]
The nearest tracks score 126 for 63 muons, 120 to 125 for 73, 98 to 119 for 18 and below 98 for 15. Their quality is 14 or 15 for 162. [M, checked]

Our own analysis and the independent check define "the nearest track" slightly differently, and their breakdowns differ by one or two muons. Our analysis finds a track within |deta| and |dphi| < 0.3 for 168 of 169, with scores 63, 74, 18 and 13 in the same four ranges. The numbers above are those of the independent check.

### Effect

The endcap SA efficiency for 10 GeV muons is 275 of 444 in this sample, and falls to 6 of 80 at 2.2 < |eta| < 2.4. [M, checked]
Muons lost here are missing from everything downstream that uses the L1 SA muons. [I]

### Suggested fix

Lower the required relevance score, or replace the equality with a threshold chosen with the EMTF++ developers. Section "Measured effect of loosening the cuts" gives the gain and the cost for a threshold of 120.
We do not know why the cut is set at 127. If it is meant to stand in for a not yet tuned network output, the threshold should be revisited together with the relevance table. [I]

## Issue 2. Barrel stubs carry z in the eta field, so OMTF candidates get no DT stubs

### What is wrong

The GMT attaches a muon stub to an OMTF candidate when |dphi| < 0.3 and |deta| < 0.3.
For barrel DT stubs the field read as eta holds z in cm, in both branches of the stub builder. [I, from the code below]
In this sample those values run from -650 to 652, and no DT stub passes the eta test. [M, checked]
OMTF candidates then carry one endcap stub or none, and the cleaner keeps only candidates with more than one stub. [I, from the code below]

### Where

L1Trigger/Phase2L1GMT/src/L1TPhase2GMTBarrelStubProcessor.cc, lines 177 to 183. The last two arguments of setOfflineQuantities are eta1 and eta2 (DataFormats/L1TMuonPhase2/interface/MuonStub.h, line 118), and zPhys = z * (1500. / (1 << 16)) at line 147.

```
  if (pairs.thetaDigi().quality() >= 0) {
    stub.setEta(z, k, 3);
    stub.setOfflineQuantities(globalPhi, float(phiS.phiBend() * 0.49e-3), zPhys, kPhys);
  } else {
    stub.setEta(z_centerDigi, k_centerDigi, 0);
    stub.setOfflineQuantities(globalPhi, float(phiS.phiBend() * 0.49e-3), z_centerPhys, k_centerPhys);
  }
```

L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTFwdMuonTranslator.cc, lines 232 to 235. With etaQuality 3 or 0, both DT cases, offline_eta1 is used.

```
      float deltaEta = (stub->etaQuality() == 0 || (stub->etaQuality() & 0x1))
                           ? fabs(stub->offline_eta1() - mu.p4().eta())
                           : fabs(stub->offline_eta2() - mu.p4().eta());
      if (deltaPhi < 0.3 && deltaEta < 0.3 && deltaPhi < dPhi) {
```

L1Trigger/Phase2L1GMT/src/SAMuonCleaner.cc, lines 48 and 49, applied to OMTF and EMTF candidates (lines 143 to 149).

```
    if (source.stubs().size() > 1)
      out.push_back(source);
```

### Evidence

Same sample and rerun as issue 1, prompt muons of 10 GeV with 0.83 < |eta| < 1.24. The rerun gives the same 163 overlap SA muons as the stored collection, event by event. [M, checked]

Found 99 of 134, lost 35. [M, checked]
Lost 32 of 54 at 0.83 < |eta| < 1.0 and 3 of 80 at 1.0 < |eta| < 1.24. [M, checked]
For 33 of the 35 lost muons an OMTF candidate lies within dR 0.1 of the muon. In the translator output it has 0 stubs (15 muons) or 1 stub (18 muons), so the cleaner removes it. [M, checked]
Of the other two lost muons, one has an EMTF++ track with relevance 124 (issue 1), and one has no muon station hits to match to. [M, from the check's printout]

### Effect

The overlap SA efficiency for 10 GeV muons is 99 of 134, and about 4 in 10 at 0.83 < |eta| < 1.0 (22 of 54). [M, checked]
The same eta test is applied to EMTF++ tracks. We have not checked whether DT stubs would be expected on EMTF++ tracks near |eta| 1.2. [I]

### Suggested fix

Give barrel stubs an eta in the field the translator reads, for example eta = asinh(z / R_station) with the station radii already in the stub processor (445, 526, 635 and 730 cm), or have the translator convert z for barrel stubs. Section "Measured effect of loosening the cuts" shows that this recovers the lost overlap muons.
Dropping the stub requirement in the cleaner gives the same overlap gain with 3 to 5 times more unmatched OMTF muons (107 against 32 in SingleMu, 47 against 16 in ZMM, 41 against 9 in TTbar, same section). So we consider the eta fix the better repair. [I, from the measurement below]

## Issue 3. The KMTF phi propagation to the vertex uses a wrapped constant

### What is wrong

The step from muon station 1 to the vertex multiplies the curvature K by aPhi[0] = 5.6533 (L1Trigger/Phase2L1GMT/python/gmtKMTFMuons_cfi.py, line 15).
The code converts it to ap_fixed<BITSPARAM + 1, 2> = ap_fixed<15, 2> (BITSPARAM = 14 in interface/KMTFCore.h, line 142), whose range is -2 to 2.
A test program compiled with the release HLS headers prints ap_fixed<15,2>(5.6533349391874275) = 1.65332031. [M, checked]
So the propagation uses 1.653 K where 5.653 K is configured.

### Where

L1Trigger/Phase2L1GMT/src/KMTFCore.cc, line 570

```
  ap_fixed<BITSCURV, BITSCURV> phi11 = ap_fixed<BITSPARAM + 1, 2>(aPhi_[step - 1]) * ap_fixed<BITSCURV, BITSCURV>(K);
```

### Evidence

We reran the KMTF from the stored stubs on one RelValSingleMuPt10 file (100 events) and one RelValZMM_14 file (84 events), once as released and once with the fix below. Nothing else differed.

Only phiAtVertex changes, for 137 of 137 and 113 of 113 KMTF tracks. Every other track field, and every field of every SA muon, is identical. [M, checked]
The change equals 4 K for all tracks but one per sample (issue 4). [M, checked]

Prompt-list KMTF tracks matched to a generator muon, charge times (vertex phi minus generator phi), median in rad. [M, checked]

| Sample | Tracks | Released | Fixed | Fixed closer to generator phi |
|---|---|---|---|---|
| SingleMuPt10 | 64 | -0.229 | +0.066 | 52 of 64 |
| ZMM | 54 | -0.065 | +0.014 | 41 of 54 |

Bootstrap 68% intervals of the SingleMuPt10 medians are -0.237 to -0.227 released and +0.061 to +0.076 fixed. [M, checked]
In ZMM the 95% point of |vertex phi minus generator phi| grows from 0.136 to 0.230 rad with the fix. [M, checked]
Displaced-list tracks do not clearly improve, closer for 39 of 72 and 33 of 56, and get large tails (ZMM 95% point 2.20 rad after the fix). [M, found by the independent check]
After the fix a bias of about +0.07 rad remains at 10 GeV. We have not understood it. One possibility is that the vertex constraint phi gain (KMTFCore.cc, lines 1212 to 1214) was tuned on the wrapped propagation. [I]
These are small samples, meant to show the size and sign of the effect.

### Effect

Only KMTFTrack::phiAtVertex is affected. It is set by the vertex constraint (KMTFCore.cc, lines 1213 to 1215) or directly for one-stub tracks (lines 258 to 260).
The SA muon phi is phiAtMuon / 32 for prompt and displaced muons (plugins/Phase2L1TGMTKMTFProducer.cc, lines 108 and 138), and the four-vector phi also uses phiAtMuon (KMTFCore.cc, line 1278). So the L1 SA muons are not affected. [I from the code, and M, no SA muon changed]
Our search of the release found no reader of phiAtVertex apart from debug printouts. [I, not checked]
The KMTF tracks are written out ("keep *_l1tKMTFMuonsGmt_*_*", L1Trigger/Configuration/python/L1Trigger_EventContent_cff.py, line 175), so any analysis that reads phiAtVertex gets the wrapped value. [I]

### Suggested fix

Give the constant two more integer bits and keep the product in the phi width, so that it wraps modulo 2 pi like phi itself. In KMTFCore.cc, line 570, and in the printout at line 575

```
  ap_fixed<BITSPHI, BITSPHI> phi11 = ap_fixed<BITSPARAM + 3, 4>(aPhi_[step - 1]) * ap_fixed<BITSCURV, BITSCURV>(K);
```

Steps 2 to 4 are bit for bit identical with this change. [I]
The fix removes the wrap but leaves the bias above, so the vertex constraint may need retuning.
If the firmware holds the constant with the same width, it should be checked there too. If the firmware is correct, the emulator does not match it for phiAtVertex.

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
With the correct 5.653 the 16-bit product would overflow for |K| above 5796, pT below about 4.5 GeV. 22 SingleMuPt10 and 9 ZMM tracks are above that bound. So a fix of issue 3 must widen the product too, as the suggested fix does. [I, the counts M, checked]
All other configured KMTF constants we tested are in range and only quantised. [M]
We did not check the gain lookup tables in packedGainLUTs.root.

## Measured effect of loosening the cuts

We copied the GMT forward translator and the SA cleaner and made the cuts parameters. We then reran them on the same events as the release, in these variants.
"Released" reproduces the stored release SA muons event by event in all three samples. [M, confirmed by the independent check of the bookkeeping]

Samples RelValSingleMuPt10 (500 events), RelValZMM_14 (260 events) and RelValTTbar (200 events), PU200, D128.
Found means a SA muon within dR 0.1 of the muon at the muon stations. Unmatched means a SA muon with no signal muon within dR 0.3, which counts pileup muons too.
The SingleMu overlap count here is 133. One of the 134 muons of issue 2 has no station position and is left out.

| Variant | Endcap, SingleMu | Overlap, SingleMu | Overlap, ZMM | Unmatched SA per event, SingleMu / ZMM / TTbar |
|---|---|---|---|---|
| Released | 275/444 | 99/133 | 57/78 | 0.156 / 0.177 / 0.090 |
| Relevance at least 120 | 411/444 | 100/133 | 57/78 | 0.172 / 0.192 / 0.110 |
| No relevance cut | 439/444 | 100/133 | 57/78 | 0.812 / 0.954 / 0.920 |
| Barrel stub eta from z | 275/444 | 130/133 | 78/78 | 0.172 / 0.208 / 0.110 |
| Both, relevance at least 120 | 411/444 | 131/133 | 78/78 | 0.188 / 0.223 / 0.130 |

[M, not checked]

Gain.
Relevance at least 120 takes the SingleMu endcap from 275 to 411 of 444, and at 2.2 < |eta| < 2.4 from 6 to 67 of 80. In ZMM the endcap goes from 159 to 170 of 175. [M, not checked]
Barrel stub eta from z takes the overlap from 99 to 130 of 133 in SingleMu, 57 to 78 of 78 in ZMM and 13 to 21 of 25 in TTbar. It also raises the barrel from 244 to 251 of 279 in SingleMu and 110 to 114 of 131 in ZMM. [M, not checked]
No variant loses a muon that the released emulation finds. [M, checked]

Cost in unmatched SA muons.
Relevance at least 120 adds unmatched EMTF++ muons, 3 to 12 in SingleMu, 0 to 4 in ZMM and 1 to 7 in TTbar. Above 20 GeV it adds 6, 4 and 4. [M, not checked]
Removing the relevance cut adds 0.66 to 0.83 unmatched SA muons per event, 347 unmatched EMTF++ muons in SingleMu, 208 in ZMM and 171 in TTbar. [M, not checked]
Barrel stub eta from z raises unmatched OMTF muons from 24 to 32 in SingleMu, 8 to 16 in ZMM and 5 to 9 in TTbar. Above 10 GeV it adds none (0, 1 and 0 in both). [M, not checked]
Dropping the stub requirement in the cleaner gives the same overlap gain with 107, 47 and 41 unmatched OMTF muons, of which 17, 7 and 8 above 10 GeV. [M, not checked]

Cost in duplicates (found muons with two or more SA muons).
SingleMu, released against both fixes with relevance at least 120. Barrel 17 of 244 against 27 of 251, overlap 11 of 99 against 29 of 131, endcap 45 of 275 against 66 of 411. [M, not checked]
ZMM, the same comparison. Barrel 3 of 110 against 13 of 114, overlap 4 of 57 against 7 of 78, endcap 32 of 159 against 34 of 170. [M, not checked]
Our reading is that barrel and overlap muons found by both OMTF and KMTF are not cleaned against each other, because the stubs of the two never compare equal in SAMuonCleaner.cc (line 13, (*s1) == (*s2)). [I, not checked]

Caveats.
Unmatched SA muons include real pileup muons, so they are an upper bound on fakes. [I]
Trigger rates were not measured.
The independent check so far covers the bookkeeping only. The saved tables hold no truth or station positions, so it could not recompute found, duplicate and unmatched from positions. A full independent recomputation of the matching is still running.

## Observations not understood

Listed so they are not lost. None is established as an emulator issue, and none was studied further.

1. The endcap loss at 2.0 < |eta| < 2.2 differs between files of the same SingleMuPt10 sample, 1 of 10 in one file and 39 of 60 in the other four. [M, not checked]
2. The EMTF++ pT is often far from the true pT. One 10 GeV muon was given 256 GeV (255.97). [M, single example, not checked]
3. One 100 GeV barrel muon in RelValSingleMuPt100 (300 events) crosses near the gap between DT wheels 0 and 1. Its SA muon of 7.2 GeV is built from DT station 2 hits about 75 cm (0.145 rad) off its path. The hits are probably from a secondary particle credited to the muon in the simulation. [M for the positions, I for the reading, not checked]

## Where the data are

Issues 1 and 2. studies/sa-loss/2026-12-13-v1 in the muhlt record, with the independent check in check/.
Issues 3 and 4. studies/kmtf-aphi-wrap/2026-12-13-v1, with the patch kmtffix.patch and the independent check in check/.
Loosening the cuts. studies/sa-loss/2026-12-13-v2-bypass, results-*-v2.txt, with the bookkeeping check in check/.
