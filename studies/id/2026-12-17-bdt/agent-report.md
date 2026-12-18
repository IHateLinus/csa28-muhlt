17:17 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated Jan 1 1980 (the date the synced copy carries). I loaded how-ayagil-works, performance-comparison-method and code-and-jobs.

**NOT CHECKED.** Nobody has recomputed these numbers independently yet. Nothing is committed or pushed, and nothing was deleted.

## Answer
The usable result is a 5-input BDT with flat efficiency in pT (it leaves out |dxy|). At 98% prompt efficiency it keeps 36.5% of b decays and 63% of fakes and pileup muons. The current chi2/ndof < 2.04 cut keeps 98.8% and 94.1%.

The forward selection, run with no restriction, picks a BDT that partly learns pT from the samples. That is the weak spot of this study:
- Prompt W/Z muons have a median pT of 35 GeV. In the odd half only 9 of 464 are below 10 GeV.
- b muons have a median of 5.3 GeV, and MinBias fakes and pileup muons 3.7 GeV.
- The selection chooses |dxy|, |dxy|/error and muon stations. |dxy| divided by |dxy|/error is the dxy error, which goes as 1/pT.
- That BDT keeps 8.1% of b and 7.8% of fakes and pileup at 98% prompt. But its b efficiency rises from 1.6% at 3-5 GeV to 32% above 20 GeV, and it keeps only 4 of 8 prompt muons at 5-10 GeV.

## Open choices for A. Yagil (each can change the result)
1. **Prompt muons.** I took only tp_motherId |id| 23 or 24, the literal reading. About half of the matched W/Z muons have motherId ±13, the muon after radiation. Their production vertex is under 1 cm in all cases. They are left out of training and shown as a second prompt test, "prompt, muon mother".
2. **b class.** Only BsToMuMu candidates with a b-hadron mother (|id| 5xx or 5xxx). Left out of BsToMuMu are:
   - 579 pileup muons and 1055 fakes,
   - 22 candidates with charm, J/psi, tau or id 0 mothers.
   Adding the BsToMuMu, WToMuNu and ZMM pileup muons and fakes would roughly triple the fakes and pileup class.
3. **MinBias class** = candidates with no signal-event muon. Pileup muon means |trk_any_pdg| = 13 (hit association), fake means anything else. 569 of the 601 pileup muons also have a pileup muon from the pumu list within ΔR 0.05. 4 MinBias candidates with a hard-event muon are left out.
4. **Class weights in training.** Prompt 1/2, b 1/4, fakes and pileup 1/4, with equal weight per candidate inside a class.
5. **|dxy| as an input.** Whether it is allowed, given the pT mismatch: the main BDT uses it, the noadxy BDT does not. There is no pT reweighting, because there are too few prompt muons below 10 GeV for it.
6. **Thresholds.** The working-point thresholds are set on the odd-half prompt muons themselves.
7. **dxy.** Unsigned, from the HLT track, relative to (0,0). A fit of prompt dxy against phi shows the beam spot of this MC at (0,0).
8. **Selection rule.** Weighted AUC on the odd half. A variable is added if its gain is above 2 sigma of a paired bootstrap (200 resamples).

## Class definitions
These are the tp_motherId values found among the candidates (both halves).
- **WToMuNu:** 24: 198, −13: 180, 13: 136, −24: 129, charm: 3.
- **ZMM:** 23: 578, 13: 332, −13: 321, b and charm: 4.
- **BsToMuMu:** ±531: 6423, ±521 and ±511: 70, 5232 and 5122: 2, charm: 18, 443: 2, 15: 1, 0: 3.
- **MinBias:** 4 candidates with a signal-event muon. The other 1189 have trk_any_pdg ±13: 601, ±211: 303, ±321: 138, 0: 99, protons: 44, 11: 2.

Candidates are HLT tracks with pT > 3 and |eta| < 2.4 matched to muon segments, with stations ≥ 1 below |eta| 1.24 and ≥ 2 above, from nol1.one. No chi2 cut is applied. The join to the ntuple track by event and float32 pT had no failures.

The WToMuNu track-fit file was missing. I made it with the unchanged one() of trackfit.py, 10 files, about 1 minute.

Candidates (even / odd):

| Class | Even | Odd |
|---|---|---|
| Prompt, W/Z mother | 441 | 464 |
| Prompt, muon mother | 468 | 501 |
| b decays | 3218 | 3277 |
| Fakes and pileup | 626 | 563 |

In the odd half the fakes and pileup split into 289 pileup muons and 274 fakes.

## Model and input selection
sklearn HistGradientBoosting, 100 trees, depth 3, learning rate 0.1, no early stopping, so it is deterministic.

Single-input AUC (odd half): |dxy| 0.892, |dxy|/error 0.723, stations 0.632, chi2/ndof 0.568, hits 0.519, pixel hits 0.516, lost hits 0.503.

- **Main selection:** |dxy|, then +|dxy|/error (AUC 0.9854, +0.093 ± 0.007), then +stations (0.9882, +0.0028 ± 0.0009). It stops at pixel hits (+0.0003 ± 0.0007).
- **noadxy selection** (|dxy| not offered): |dxy|/error 0.723, +stations 0.808, +hits 0.833, +chi2/ndof 0.845, +pixel hits 0.852. It stops at lost hits (+0.0000).

## Results on the odd half
Rates are counts with 68% Clopper-Pearson errors.

| Method | Prompt efficiency | b decays | Fakes and pileup |
|---|---|---|---|
| chi2/ndof < 2.04 cut | 464/464 = 100% (−0.39) | 3236/3277 = 98.75% | 530/563 = 94.1% |
| chi2/ndof alone | 95% | 88.5% | 80.1% |
| chi2/ndof alone | 98% | 93.0% | 84.6% |
| chi2/ndof alone | 99% | 94.1% | 85.8% |
| BDT main | 95% | 127/3277 = 3.9% ±0.4 | 16/563 = 2.8% (+0.9 −0.7) |
| BDT main | 98% | 264/3277 = 8.1% ±0.5 | 44/563 = 7.8% (+1.3 −1.1) |
| BDT main | 99% | 363/3277 = 11.1% ±0.6 | 91/563 = 16.2% ±1.6 |
| BDT main | same as cut (100%) | 2693/3277 = 82.2% | 478/563 = 84.9% |
| BDT noadxy | 95% | 992/3277 = 30.3% ±0.8 | 277/563 = 49.2% ±2.2 |
| BDT noadxy | 98% | 1197/3277 = 36.5% ±0.9 | 357/563 = 63.4% ±2.1 |
| BDT noadxy | 99% | 1416/3277 = 43.2% ±0.9 | 429/563 = 76.2% ±1.9 |
| BDT noadxy | same as cut | 2057/3277 = 62.8% | 484/563 = 86.0% |
| BDT main + pT, \|eta\| | 98% | 133/3277 = 4.1% | 7/563 = 1.2% |
| BDT noadxy + pT, \|eta\| | 98% | 144/3277 = 4.4% | 10/563 = 1.8% |

- **Prompt, muon mother, at 98%:** main 488/501 = 97.4%, noadxy 490/501 = 97.8%. With pT and |eta| added it drops to 91.0% at the 95% point, so the pT input does not carry over well to these muons.
- **At 98%, split by type:** main keeps 26/289 = 9.0% of pileup muons and 18/274 = 6.6% of fakes. noadxy keeps 184/289 = 63.7% and 173/274 = 63.1%.

### Prompt and b both above 10 GeV (where the pT spectra overlap), threshold set at 98% prompt (446/455)

| Method | b decays |
|---|---|
| chi2/ndof alone | 413/433 = 95.4% |
| BDT noadxy | 144/433 = 33.3% ±2.4 |
| BDT main | 92/433 = 21.2% ±2.1 |
| BDT main + pT, \|eta\| | 57/433 = 13.2% |

The chi2/ndof < 2.04 cut keeps 433/433 of these b muons. So |dxy| carries real information beyond pT. Fakes and pileup above 10 GeV are 8 candidates, too few to tell.

### By pT and region at the 98% point (prompt W/Z mother / b decays / fakes and pileup)

| Bin | Main | noadxy |
|---|---|---|
| 3-5 GeV | 0/1, 23/1470 = 1.6%, 18/453 = 4.0% | 1/1, 584/1470 = 39.7%, 292/453 = 64.5% |
| 5-10 GeV | 4/8, 137/1374 = 10.0%, 22/102 = 21.6% | 8/8, 469/1374 = 34.1%, 60/102 = 58.8% |
| 10-20 GeV | 46/48, 89/386 = 23.1%, 3/7 | 47/48, 127/386 = 32.9%, 4/7 |
| >20 GeV | 405/407, 15/47 = 31.9%, 1/1 | 399/407, 17/47 = 36.2%, 1/1 |
| Barrel <0.83 | 157/157, 11.1%, 11.9% | 155/157, 29.8%, 53.1% |
| Overlap 0.83-1.24 | 77/80, 8.0%, 6.2% | 77/80, 36.9%, 53.1% |
| Endcap 1.24-2.4 | 221/227, 6.0%, 5.9% | 223/227, 41.0%, 75.8% |

Prompt efficiency below 10 GeV cannot be measured: 9 muons in the odd half (18 more with muon mother). Fakes and pileup above 10 GeV (8) are too few to tell.

## Drop-one test (AUC change ± bootstrap sigma; b efficiency at 98% without the input / with all)
- **Main:** drop |dxy| −0.180 ± 0.009 (b 1195/264). Drop |dxy|/error −0.062 ± 0.005 (392/264). Drop stations −0.0028 ± 0.0009 (288/264).
- **noadxy:** drop |dxy|/error −0.165 (b 2974/1197). Drop stations −0.076 (fakes and pileup 404/357). Drop chi2/ndof −0.018 ± 0.005. Drop hits −0.008 ± 0.002. Drop pixel hits −0.006 ± 0.003.
- **With pT and |eta| added,** dropping pT costs −0.009 (main) and −0.133 (noadxy), and |eta| changes nothing.

## Files (under /home/users/yagil/csa28/exchange/muhlt/studies/id/2026-12-17-bdt/)
- README.md, marked NOT CHECKED.
- Code:
  - code/trackfit_w.py makes the WToMuNu fit file and links the existing ones into out/trackfit.
  - code/build.py writes out/cands.csv, one row per candidate with all truth columns. This is the table for an independent recomputation.
  - code/bdt.py takes main or noadxy.
  - code/pt10.py, code/classes.py, code/look.py, code/peek.py.
- Tables: out/working_points{,_noadxy}.csv, out/bins_98{,_noadxy}.csv, out/drop_one{,_noadxy}.csv, out/selection{,_noadxy}.json, out/test_scores{,_noadxy}.csv.
- Logs: out/bdt_main.log, out/bdt_noadxy.log, out/pt10.log, out/classes.log, out/look.log, out/build.log.
- Plots (text checked in code to be at least 24 px when the plot is shown 960 px wide; the input list is on each title):
  - out/roc_b.png and out/roc_b_zoom.png
  - out/roc_fakepu.png and out/roc_fakepu_zoom.png
  - out/roc_b_pt10.png
  - the same five with the suffix _noadxy

Commands: `bash -c "source .../timing/2026-12-15-two-paths-consistent/code/env.sh; nice -n 19 python3 code/build.py 6"`, then `code/bdt.py main`, `code/bdt.py noadxy` and `code/pt10.py`, each at nice 19 with 1 thread. bdt_main.log is identical to the first run, apart from the plot paths.

## Not done
- No independent recomputation.
- No pT reweighting.
- No score or input histograms.
- I widened the request with two small additions: the noadxy variant and the b efficiency above 10 GeV. I made them because the pT mismatch makes the headline numbers misleading without them.
- Small fix during the work: the first build had the eta, phi and pT column headers out of order. Caught and rebuilt before any result.
- The ROC curve in the zoom plots ends at the edge, so the chi2 < 2.04 star at prompt 100% sits on the frame.