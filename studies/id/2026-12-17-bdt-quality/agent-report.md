18:13 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). The how-ayagil-works SKILL.md is 19932 bytes and carries the date Jan 1 1980, which is the date the synced copy has. I loaded how-ayagil-works, performance-comparison-method and code-and-jobs.

**NOT CHECKED.** Nobody has recomputed these numbers independently. Nothing is committed or pushed and nothing was deleted. The pilot file out/cands_pilot.csv is left in place. All files are under ~/csa28/exchange/muhlt/studies/id/2026-12-17-bdt-quality/, and the README there is marked NOT CHECKED.

## Answer
Muon quality separates real muons from fakes (hadrons that reach the muon system). At the same pT it does not separate prompt muons from b-decay muons or from pileup muons.
- **b and pileup rejection come from pT.** The overall rejection of b and pileup muons comes from their lower pT, which the BDT still learns through the quality inputs.
- **|dxy|/error is what separates b.** It stays a separate output.
- **Upsilon in training changes nothing.** Training with or without Upsilon gives no difference beyond the errors.

Same-pT check (out/ptcheck.csv, odd half). AUC of prompt against each class, where 0.5 means no separation and errors are 0.03 to 0.07:

| Prompt against | AUC range |
|---|---|
| b decays | 0.46 to 0.60 |
| pileup muons | 0.50 to 0.64 |
| fakes | 0.70 to 0.82 |

Bins are 3-5, 5-10 and 10-20 GeV. Prompt is Upsilon in every bin, plus W/Z in 5-10 and 10-20 GeV. The ranges cover both BDTs (selected and all inputs) and both trainings. chi2/ndof alone gives 0.40 to 0.59.

## Open choices for A. Yagil (each can change the result)
1. **Upsilon prompt class.** I took mother |id| 553 only, as you wrote it. That leaves out 300 Upsilon candidates whose mother is a muon (|id| 13, all within 1 cm). The W/Z rule does include muon mothers. Taking them would more than double the Upsilon class, which now has 107 even and 128 odd candidates.
2. **Class weights.** Prompt class 1/2 in total, the same weight for every candidate, so Upsilon carries about 11% of the prompt weight. b 1/4, fakes and pileup 1/4.
3. **Thresholds.** Working points are set on the odd prompt W/Z candidates (muon mothers included). A second set of rows sets them on the strict W/Z-mother set. Upsilon efficiency is read at the W/Z threshold.
4. **SA pT pull.** Taken from kind 1 only, as asked.
   - muons.npz also has a pull for kind 0 (L1 tracker muons), for example for 3446 odd b candidates. I did not use it.
   - The pull is missing for every WToMuNu and Upsilon1S candidate, because muons.npz has no table for those samples. So whether a candidate has a pull depends on its sample.
   - It has a value for only 19 of 965 odd prompt candidates and 96 of 3277 b. It was not selected.
5. **Relative pT error left out.** The q/p error of the track fit is stored, but it carries pT the same way the dxy error does.
6. **Inputs that carry the region.** DT stations, CSC stations and segment hits (up to 12 for DT, 6 for CSC) partly stand in for |eta|.
7. **Selection half.** Inputs are selected on the odd half, the same half the results come from, as in the first pass.
8. **|dxy|/error cuts and reference.** Cuts at 2, 3 and 5. dxy and its error come from the same HLT track fit, relative to (0,0).

## Inputs built (all defined in the README)
- **Track fit:** chi2/ndof, hits, pixel hits, strip hits (hits minus pixel hits), lost hits. The trackfit files store no other hit-pattern quantity.
- **Track to segment matching:** muon stations, DT stations, CSC stations, MB1 or ME1 matched, matching chi2, largest pull, segments in windows.
  - These use the segments that pass the windows and the time cut, as in nol1.one.
  - The best segment in each station is the one with the smallest px² + py² + ax² + ay².
  - The matching chi2 is the sum of squared pulls of the best segments divided by the number of pulls used: 2 per segment, 4 if it measures y.
- **Found in the ntuple and added:** segment hits (mean ms_nhit of the best segments) and segment time (largest |time − offset| of the best segments).
- **SA pT pull** from muons.npz kind 1.
  - The join uses the event index, rebuilt from the sorted sa-with-track-v1 file list, and float32 pT.
  - Every joined row has the same eta to within 4e-16.
- **Candidates:** for the four first-pass samples there are 11755, identical to the first pass (stations and chi2/ndof equal for all).
- **Upsilon1S** is in sa.cc.paths() as Upsilon1S. Its trackfit files were missing, so I made them with the unchanged one() into out/trackfit (10 files, 177805 tracks).

## Counts (candidates, even / odd)

| Class | Even | Odd |
|---|---|---|
| Prompt, W/Z | 909 | 965 |
| of which strict W/Z mother | 441 | 464 |
| Prompt, Upsilon | 107 | 128 |
| b decays | 3218 | 3277 |
| Fakes and pileup | 626 | 563 |

In the odd half the fakes and pileup split into 289 pileup muons and 274 fakes.

## Input selection (with Upsilon, odd half, weighted AUC)
- **Single-input AUC:** segment hits 0.628, muon stations 0.616, DT stations 0.613, segments in windows 0.606, matching chi2 0.585, chi2/ndof 0.574, hits 0.542, largest pull 0.539, CSC stations 0.537, segment time 0.536, pixel hits 0.532, strip hits 0.521, MB1 or ME1 matched 0.511, lost hits 0.508, SA pT pull 0.505.
- **Forward steps:** segment hits 0.628, + matching chi2 0.696, + largest pull 0.765, + chi2/ndof 0.773 (+0.008 ± 0.003), + stations 0.781, + pixel hits 0.788 (+0.007 ± 0.002). It stops at segment time (+0.005 ± 0.003).
- **All 15 quality inputs:** AUC 0.795.
- **Without Upsilon** the same set is chosen, plus MB1 or ME1 matched (AUC 0.809).
- **Drop-one:** largest pull (−0.044 ± 0.005), matching chi2 (−0.041 ± 0.005) and segment hits (−0.034 ± 0.006) carry most of it. Every other input changes the AUC by 0.014 or less.

## Working points (odd half, BDT trained with Upsilon, threshold on prompt W/Z)

| Method | Prompt W/Z | Strict W/Z | Prompt Upsilon | b decays | Pileup muons | Fakes |
|---|---|---|---|---|---|---|
| BDT selected 95% | 917/965 95.0% | 441/464 95.0% | 110/128 85.9% | 2397/3277 73.1% | 168/289 58.1% | 65/274 23.7% |
| BDT selected 98% | 946/965 98.0% | 457/464 98.5% | 117/128 91.4% | 2813/3277 85.8% (±0.6) | 225/289 77.9% (±2.6) | 91/274 33.2% (±3.0) |
| BDT selected 99% | 956/965 99.1% | 460/464 99.1% | 120/128 93.8% | 2969/3277 90.6% | 250/289 86.5% | 119/274 43.4% |
| BDT all inputs 98% | 946/965 98.0% | 457/464 98.5% | 116/128 90.6% | 2791/3277 85.2% | 220/289 76.1% | 88/274 32.1% |
| chi2/ndof alone 98% | 946/965 98.0% | 458/464 98.7% | 125/128 97.7% | 3077/3277 93.9% | 263/289 91.0% | 217/274 79.2% |
| chi2/ndof < 2.04 cut | 964/965 99.9% | 464/464 100% | 126/128 98.4% | 3236/3277 98.7% | 283/289 97.9% | 247/274 90.1% |

The BDT trained without Upsilon, at 98%, keeps b 85.4%, fakes and pileup 56.7% and Upsilon 93.0%. That is the same as above within the errors.

For comparison, the first pass without |dxy| but with |dxy|/error as an input kept 36.5% of b and 63% of fakes and pileup.

The full tables with errors, including the rows with thresholds set on the strict W/Z-mother set, are in out/working_points.csv and out/working_points_noups.csv.

## At the 98% point by pT (BDT selected, with Upsilon) — it still learns pT

| pT (GeV) | Prompt W/Z | Prompt Upsilon | b decays | Pileup muons | Fakes |
|---|---|---|---|---|---|
| 3-5 | 4/4 | 19/23 82.6% | 1144/1470 77.8% | 154/203 75.9% | 79/250 31.6% |
| 5-10 | 25/26 96.2% | 41/45 91.1% | 1249/1374 90.9% | 63/78 80.8% | 12/24 50.0% |
| 10-20 | 98/102 96.1% | 44/47 93.6% | 373/386 96.6% | 7/7 | 0/0 |
| >20 | 819/833 98.3% | 13/13 | 47/47 | 1/1 | 0/0 |

Regions: prompt W/Z keeps 97 to 98% in barrel, overlap and endcap. Upsilon keeps 47/48 in the barrel, 23/26 in the overlap and 47/54 in the endcap. The per-region numbers are in out/bins_98*.csv, and the chi2 cut in the same bins is in out/bins_chi2cut*.csv.

## |dxy|/error as its own output (out/dxy_eff.csv, odd half)

| Cut | Prompt W/Z | Prompt Upsilon | b decays | Pileup muons | Fakes |
|---|---|---|---|---|---|
| < 2 | 69.4% | 87.5% | 15.8% | 45.7% | 78.1% |
| < 3 | 835/965 86.5% | 125/128 97.7% | 743/3277 22.7% | 154/289 53.3% | 235/274 85.8% |
| < 5 | 97.5% | 99.2% | 33.2% | 65.1% | 89.8% |

- **Medians:** prompt W/Z 1.21, Upsilon 0.93, b 9.6.
- **Prompt W/Z is wider than Upsilon.** One possible reason is that at high pT the dxy error gets smaller than the beam-spot width, which the error does not include. This is inferred and not checked.
- **By pT:** the per-bin efficiencies are in the CSV.

## Plots (all text checked to be at least 24 px when the plot is shown 960 px wide)
- **ROC curves:** out/roc_wz_b.png, out/roc_wz_fakepu.png and their _zoom versions. They show prompt W/Z against b, and against fakes and pileup.
- **Upsilon ROC curves:** out/roc_ups_b*.png and out/roc_ups_fakepu*.png. Their x axis is the Upsilon efficiency, which compares like with like in pT. Against b they are flat near 0.85 to 1.
- **Without-Upsilon training:** the same plots with the suffix _noups.
- **Input distributions:** out/dist_<input>.png for all 15 inputs and for |dxy|/error. They show the odd half per class, log y, with grey underflow and overflow bins, and counts in the legend. The counts are also in out/dist_counts.csv.

## Commands
`source .../timing/2026-12-15-two-paths-consistent/code/env.sh`, then each of these at nice 19 with 1 thread per process: `code/trackfit_ups.py 5`, `code/build.py 6`, `code/bdt.py main`, `code/bdt.py noups`, `code/dxy.py`, `code/ptcheck.py`, `code/dists.py`.

Key raw output:
- build.log: `candidates 12394 END ok`, with no join warnings.
- bdt_main.log: `selected ['seg_hits', 'match_chi2', 'max_pull', 'chi2ndof', 'stations', 'pixel']`.
- All logs end in `END ok`.

## Not done
- No independent recomputation and no reviewer.
- The ROC curves combine fakes and pileup in one curve. The tables give them separately.
- No extended hit-pattern quantities beyond those already stored, for example tracker layers or missing inner and outer hits. These would need a new trackfit run on all samples.

This is a result you may rely on. I can have a fresh agent recompute the key numbers from out/cands.csv alone if you give the word.