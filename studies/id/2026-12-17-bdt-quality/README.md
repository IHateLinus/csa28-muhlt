# Prompt-muon ID BDT from muon quality only, 17 Dec 2026. NOT CHECKED

Request (A. Yagil, 17 Dec 2026): "ID: a small BDT for prompt muons, isolation not among its inputs so ID and isolation stay two outputs and the path decides. Prompt (W, Z, DY) against non-prompt (b, c decays, fakes), trained on even, tested on odd. Small statistics are enough." Then: "add all the relavant mu quality defs. including the track chi2..."
Second pass of 2026-12-17-bdt. Inputs are muon quality only. No impact parameter, no isolation, nothing from other tracks, no pT, no |eta|. |dxy|/error is reported on its own.

## Bottom line (not checked)
- Muon quality separates real muons from fakes (hadrons that reach the muon system). It does not separate prompt muons from b-decay muons or pileup muons at the same pT.
- At the same pT the BDT has AUC 0.46 to 0.60 for prompt against b (0.5 = none), 0.50 to 0.64 against pileup muons, and 0.70 to 0.82 against fakes (out/ptcheck.csv, errors 0.03 to 0.07).
- At 98% of prompt W/Z (odd), the selected BDT keeps 85.8% of b, 77.9% of pileup muons and 33.2% of fakes. chi2/ndof < 2.04 keeps 98.7%, 97.9%, 90.1%.
- The b and pileup numbers come from pT. The BDT still learns pT through the quality inputs. b efficiency goes from 77.8% (3-5 GeV) to 100% (above 20 GeV). Prompt Upsilon at 3-5 GeV is kept at 82.6% (19/23), as low as the b decays in that bin.
- |dxy|/error < 3 keeps 86.5% of prompt W/Z, 97.7% of prompt Upsilon, 22.7% of b. It is the quantity that separates b, and it is kept as its own output.
- Training with or without Upsilon makes no difference beyond the errors.

## Open choices for A. Yagil (each can change the result)
1. Prompt Upsilon = Upsilon1S candidate with tp_motherId |id| 553 only (his words "mother Upsilon, |id| 553"). 300 Upsilon candidates with a muon mother (|id| 13, all within 1 cm) are left out. The W/Z rule includes muon mothers. Taking them would more than double the Upsilon class.
2. Class weights. Prompt class total 1/2, equal per candidate (so W/Z 909 and Upsilon 107 in even, Upsilon is 11% of the prompt weight). b 1/4, fakes and pileup 1/4.
3. Working-point thresholds set on the odd prompt W/Z (broad) candidates, and in a second set of rows on the strict W/Z-mother set. Upsilon efficiency is read at the W/Z threshold.
4. SA pT pull from muons.npz kind 1 only, as asked. muons.npz also carries a pull for kind 0 (L1 tracker muons, SA built on all segments, best direction match), for 3446 odd b candidates. Not used. The pull is missing for all WToMuNu and Upsilon1S candidates (no muons.npz table), so whether it is present tracks the sample. It was not selected.
5. Relative pT error (q/p error of the fit) is left out of the inputs. It carries pT the way the dxy error does.
6. DT stations and CSC stations, and segment hits (DT segments have up to 12 hits, CSC up to 6), carry the detector region, so they partly stand in for |eta|.
7. Selection on the odd half, the same half the results are given on (as the first pass). Metric weighted AUC, add if gain > 2 sigma of a paired bootstrap (200 resamples).
8. |dxy|/error cuts shown at 2, 3, 5. dxy and its error from the same HLT track fit, relative to (0,0) (the beam spot of this MC, first pass).
9. The 98%-point tables in pT and region use HLT track pT and |eta|.

## Definitions
- Samples PU200, CMSSW_20_1_0_pre5, probe-v15-prod-v1. WToMuNu 1000 events, ZMM 853, BsToMuMu 5089, MinBias 5500, Upsilon1S 309 (RelValUpsilon1SToMuMu_14, label Upsilon1S in sa.cc.paths()). Even events train, odd test.
- Candidates: HLT tracks pT > 3, |eta| < 2.4, matched to muon segments (z table scale 0.95, direction cut, segment time cut), stations >= 1 below |eta| 1.24, >= 2 above. Same calls as nol1.one. The 11755 candidates of the four first-pass samples are identical to the first pass (stations and chi2/ndof equal for all).
- Upsilon1S track-fit files were missing. Made with the unchanged trackfit.py one() in out/trackfit (code/trackfit_ups.py, 10 files).
- Classes. prompt = WToMuNu or ZMM candidate matched (trk_tp) to a muon with mother |id| 23, 24, or 13 with production radius < 1 cm. strict = mother 23, 24. prompt Upsilon = Upsilon1S candidate with mother 553. b = BsToMuMu candidate with a b-hadron mother. fakes and pileup = MinBias candidate with no signal-event particle, pileup muon if |trk_any_pdg| = 13, fake otherwise.
- Counts even/odd: prompt W/Z 909/965 (strict 441/464), prompt Upsilon 107/128, b 3218/3277, fakes and pileup 626/563 (odd: 289 pileup muons, 274 fakes).

### Inputs (per candidate)
Track fit (HLT hltGeneralTracks, trackfit files, joined by lumi, evt, float32 pT):
- chi2/ndof. hits = valid hits. pixel hits = valid pixel hits. strip hits = hits - pixel hits. lost hits. No other hit-pattern quantity is stored in the trackfit files.

Track to segment matching (match.py pairs and passes, the segments that pass the 99% windows and the time cut):
- muon stations = stations with a matched segment. DT stations, CSC stations.
- MB1 or ME1 matched = 1 if the innermost station has a matched segment.
- best segment = in each matched station the segment with the smallest px^2 + py^2 + ax^2 + ay^2. Each pull is measured minus predicted over the expected spread (scattering plus segment error). py and ay only for segments that measure y.
- matching chi2 = sum of the squared pulls of the best segments / number of pulls used (2 per segment, 4 if it measures y).
- largest pull = largest single pull of the best segments.
- segments in windows = number of segments of the event that pass this track's windows and time cut (more than one per station hints at a shower).
- segment hits = mean number of hits (ms_nhit) of the best segments. Found in the ntuple, added.
- segment time = largest |segment time - offset| (ns) of the best segments that have a time. Found in the ntuple, added.

L1 standalone muon with an HLT track (muons.npz of 2026-12-17-prompt-id, kind 1):
- SA pT pull = (|q/pT| SA - 1/pT track) / SA error. Joined by event index (rebuilt from the sorted sa-with-track-v1 file list) and float32 pT. Every joined row has the same eta. Present for 19 of 965 odd prompt W/Z, 96 of 3277 b, 19 of 563 fakes and pileup. Missing (NaN) elsewhere.

### Model
sklearn HistGradientBoosting, 100 trees, depth 3, learning rate 0.1, no early stopping. NaN handled by the trees. Errors 68% Clopper-Pearson.

## Files
- code/trackfit_ups.py, code/build.py (out/cands.csv, out/events_per_file.csv), code/lib.py (classes, pT pull join, counts), code/bdt.py [main|noups], code/dxy.py, code/ptcheck.py, code/dists.py.
- out/selection*.json, working_points*.csv, bins_98*.csv, bins_chi2cut*.csv, drop_one*.csv, test_scores*.csv, dxy_eff.csv, ptcheck.csv, dist_counts.csv. Logs out/*.log.
- Plots out/roc_{wz,ups}_{b,fakepu}[_zoom][_noups].png, out/dist_<input>.png.
- Commands: `source .../timing/2026-12-15-two-paths-consistent/code/env.sh; nice -n 19 python3 code/trackfit_ups.py 5; code/build.py 6; code/bdt.py main; code/bdt.py noups; code/dxy.py; code/ptcheck.py; code/dists.py`, each 1 thread per process.
