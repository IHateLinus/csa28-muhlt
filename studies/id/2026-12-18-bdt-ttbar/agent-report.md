23:55 PT, 17 Dec 2026. Model Opus 5.5 (claude-opus-5-5). The how-ayagil-works SKILL.md is 19932 bytes, dated Jan 1 1980 (the date the synced copy carries). I loaded how-ayagil-works, performance-comparison-method and code-and-jobs.

**NOT CHECKED.** Nobody has recomputed these numbers independently. Nothing was committed or pushed, and nothing was deleted. Everything is under ~/csa28/exchange/muhlt/studies/id/2026-12-18-bdt-ttbar/, and its README.md is marked NOT CHECKED. No jobs are still running. At most 6 processes ran at nice 19, each with 1 thread.

## Open choices for A. Yagil (each can change the result)
1. **Class weights.** The prompt side gets 1/2 of the total weight, the same for every candidate. That gives W/Z 0.35, Upsilon 0.10 and TTbar W 0.06. TTbar b plus c gets 1/4, the same per candidate (b 0.13, c 0.12). Fakes and pileup muons of MinBias plus TTbar get 1/4, the same per candidate (MinBias 0.13, TTbar 0.12).
2. **What counts as b and c.**
   - b means a b meson or b baryon, with Bc counted as b. c means a charm meson or charm baryon, with J/psi not counted.
   - These TTbar muons are left out and counted (even/odd): mother tau 52/53, J/psi 0/6, phi 0/1, and no generator mother 18/19 (for example a decay in flight).
   - TTbar muons with mother ±13 are left out: 125 even, 140 odd, all produced within 1 cm.
3. **TTbar fakes follow the MinBias rule.** 156 of the 384 odd TTbar fakes are hadrons from the ttbar collision itself. In MinBias this is 2 of 274.
4. **SA pT pull.** It stays a candidate input, as before. It is missing for every TTbar, WToMuNu and Upsilon candidate, because there is no muons.npz table for them, so whether it is present depends on the sample. The forward selection did not pick it. It is in the all-inputs BDT.
5. **Selection half.** Inputs are selected on the odd half, the same half the results come from, as in the second pass.
6. **Thresholds set on TTbar W.** There are only 154 odd TTbar W candidates. The 98% and 99% thresholds sit 3 and 1 candidates from the end.
7. **dxy origin.** dxy is measured from (0,0). The beam spot is 0.09 um from (0,0). The beam width is read for each event, and it is the same in every event.
8. **Plot text check.** I check text is at least 24 px with the plot shown 960 px wide. That is stricter than 24 px at 1920.

## Answer
- **TTbar b and c.** Muon quality does not reject them. At 98% of prompt W/Z the BDT keeps 92.5% of TTbar b to mu X and 90.6% of TTbar c to mu X.
- **Fakes.** It does reject fakes. It keeps 37% of the fakes, in MinBias and in TTbar alike.
- **Same pT.** Compared at the same pT, the AUC against TTbar b and c is 0.41 to 0.68, with errors of 0.04 to 0.09. Most values are within 1 to 2 sigma of 0.5, which means no separation. Against fakes the AUC is 0.74 to 0.87.
- **Low-pT prompt muons pay.** Prompt Upsilon is kept at 90.9% overall. At 3-5 GeV it is kept at 74% (36/49), the same as TTbar b at 3-5 GeV (16/22).
- **|dxy|/error with the beam width added.** A cut at 3 keeps 99.2% of prompt W/Z and 27% of TTbar b.
- **Beam spot.** TTbar has the same beam spot as all the other samples.

## Beam spot
I read offlineBeamSpot (HLT) in every event of all 165 raw files of the six samples. There is one value set per sample, the same in every sample, TTbar included:

| x0 | y0 | z0 | width x | width y | sigma z |
|---|---|---|---|---|---|
| 0.09 um | 0.00 um | 0.020 cm | 10.93 um | 5.37 um | 4.26 cm |

TTbar has 3000 of 3000 events at these values.

## Counts (candidates, even / odd)

| Class | Even | Odd |
|---|---|---|
| Prompt W/Z | 909 | 965 |
| of which mother W or Z | 441 | 464 |
| Prompt Upsilon | 250 | 285 |
| TTbar W | 147 | 154 |
| TTbar b to mu X | 255 | 227 |
| TTbar c to mu X | 234 | 224 |
| BsToMuMu b (not trained) | 3218 | 3277 |
| MinBias fakes and pileup muons | 626 | 563 |
| TTbar fakes and pileup muons | 576 | 570 |

- In the odd half, Upsilon is 128 with mother Upsilon and 157 with mother muon.
- In the odd half, MinBias splits into 289 pileup muons and 274 fakes, and TTbar into 186 pileup muons and 384 fakes.
- The 12394 candidates of the five earlier samples are identical to the second pass in every column. TTbar adds 2801.

## Selected inputs (forward rule, odd half, weighted AUC)
- **Order chosen:** muon stations 0.611, + chi2/ndof 0.640, + largest pull 0.662, + DT stations 0.703, + matching chi2 0.733, + pixel hits 0.740 (+0.008 ± 0.003).
- **Where it stopped:** at segment hits (−0.000 ± 0.003).
- **All 15 inputs:** AUC 0.742.
- **This set differs from the second pass,** which chose segment hits, matching chi2, largest pull, chi2/ndof, stations and pixel hits.
- **Drop-one:** largest pull (−0.039 ± 0.006) and matching chi2 (−0.039 ± 0.007) carry most of it. Then DT stations (−0.026) and chi2/ndof (−0.015).

## Working points
Odd half, BDT with the selected inputs, thresholds set on prompt W/Z. Errors are 68% Clopper-Pearson.

| Class | 95% | 98% | 99% | chi2/ndof < 2.04 |
|---|---|---|---|---|
| Prompt W/Z | 917/965 95.0% | 946/965 98.0% | 956/965 99.1% | 964/965 99.9% |
| Prompt Upsilon | 234/285 82.1% | 259/285 90.9 ± 1.9% | 271/285 95.1% | 281/285 98.6% |
| TTbar W | 150/154 97.4% | 153/154 99.4% | 154/154 | 154/154 |
| TTbar b to mu X | 194/227 85.5% | 210/227 92.5 ± 2.0% | 218/227 96.0% | 223/227 98.2% |
| TTbar c to mu X | 190/224 84.8% | 203/224 90.6 ± 2.2% | 213/224 95.1% | 221/224 98.7% |
| BsToMuMu b | 2524/3277 77.0% | 2850/3277 87.0 ± 0.6% | 3048/3277 93.0% | 3236/3277 98.7% |
| MinBias pileup muons | 178/289 61.6% | 220/289 76.1 ± 2.7% | 254/289 87.9% | 283/289 97.9% |
| MinBias fakes | 74/274 27.0% | 102/274 37.2 ± 3.0% | 133/274 48.5% | 247/274 90.1% |
| TTbar pileup muons | 130/186 69.9% | 149/186 80.1 ± 3.1% | 164/186 88.2% | 183/186 98.4% |
| TTbar fakes | 109/384 28.4% | 142/384 37.0 ± 2.5% | 185/384 48.2% | 357/384 93.0% |

**Thresholds set on TTbar W.** The BDT is stricter here.
- At 98% of TTbar W (151/154), prompt W/Z is kept at 95.0% and Upsilon at 82.1%.
- At the same point TTbar b is kept at 85.5%, TTbar c at 84.8%, MinBias pileup muons at 61.6% and fakes at 27 to 28%.

**Other rows.** out/working_points.csv also has:
- the all-inputs BDT, which is the same within the errors;
- chi2/ndof alone, which keeps TTbar b 96.0% and fakes 79 to 84% at 98% W/Z;
- every row with thresholds set on TTbar W.

## By pT at 98% W/Z (BDT selected)

| pT (GeV) | Upsilon | TTbar W | TTbar b | TTbar c | BsToMuMu b | MinBias pileup muons | MinBias fakes | TTbar pileup muons | TTbar fakes |
|---|---|---|---|---|---|---|---|---|---|
| 3-5 | 36/49 74% | 1/1 | 16/22 73% | 46/58 79% | 79% | 147/203 72% | 89/250 36% | 101/131 77% | 93/281 33% |
| 5-10 | 77/88 88% | 6/6 | 50/53 94% | 84/89 94% | 93% | 65/78 83% | 13/24 | 41/48 85% | 33/64 52% |
| 10-20 | 121/122 99% | 12/12 | 68/72 94% | 58/60 97% | 96% | 7/7 | 0/0 | 6/6 | 10/30 33% |
| >20 | 25/26 96% | 134/135 99% | 76/80 95% | 15/17 88% | 47/47 | 1/1 | 0/0 | 1/1 | 6/9 |

- **Prompt W/Z by pT:** 4/4, 24/26, 99/102 and 819/833 in the four bins.
- **Regions (prompt W/Z):** 98% barrel, 97% overlap, 99% endcap.
- **Upsilon in the overlap region** is kept at 52/62 = 84%.
- **Full tables:** per-region numbers, the TTbar W thresholds and the chi2 cut in the same bins are in out/bins_98.csv.

## |dxy|/error' with the beam width added
error' = sqrt(err² + (wx sin phi)² + (wy cos phi)²). Odd half, all pT. The full per-pT table, with the old track-fit-only error next to it, is in out/dxy_eff.csv.

| Cut | W/Z | Upsilon | TTbar W | TTbar b | TTbar c | BsToMuMu b | MinBias pileup muons | MinBias fakes | TTbar pileup muons | TTbar fakes |
|---|---|---|---|---|---|---|---|---|---|---|
| < 2 | 919/965 95.2% | 93.7% | 92.2% | 48/227 21.1% | 18.3% | 17.4% | 48.8% | 80.7% | 45.7% | 70.3% |
| < 3 | 957/965 99.2% | 280/285 98.2% | 154/154 100% | 62/227 27.3% | 56/224 25.0% | 835/3277 25.5% | 55.7% | 87.2% | 52.2% | 74.2% |
| < 5 | 99.8% | 99.3% | 100% | 39.6% | 39.7% | 36.3% | 67.1% | 90.1% | 62.4% | 78.1% |

- **Medians with the width added:** W/Z 0.67, Upsilon 0.69, TTbar W 0.69, TTbar b 9.5, TTbar c 7.4, BsToMuMu b 8.2.
- **Medians before:** 1.21, 0.92, 1.41, 13.8, 8.9 and 9.6.
- **Cut at 3 by pT, TTbar b:** 7/22, 16/53, 13/72 and 26/80 kept in the four bins.

## Same-pT AUC check (out/ptcheck.csv, odd half, ≥10 candidates per side)
- **Against b and c,** in TTbar or BsToMuMu, the AUC is 0.41 to 0.68. Most values are within 1 to 2 sigma of 0.5.
- **Against pileup muons** it is 0.47 to 0.66.
- **Against fakes** it is 0.74 to 0.87.
- **chi2/ndof alone** gives 0.39 to 0.62 against everything.

## Plots
All plot text is checked to be at least 24 px.
- **ROC curves:** out/roc_{wz,ttw}_{ttb,ttc,bs,mbpu,ttpu,mbfake,ttfake}.png and their _zoom versions.
  - wz has prompt W/Z efficiency on the x axis, ttw has TTbar W efficiency.
  - Each plot has the selected BDT, the all-inputs BDT and chi2/ndof alone, with a star at the chi2/ndof < 2.04 cut.
  - Pileup muons and fakes, MinBias and TTbar, each have their own plot.
- **Input distributions:** out/dist_<input>.png, including dist_sdxy_bs.png. Each shows the under- and overflow bins and their counts.

## Per-candidate table for a fresh agent
out/cands.csv has 15195 rows, both halves.
- It holds every input, the truth (sample, motherId, tp_r, any_pdg, any_evt, cls, strict, pumu) and the beam spot.
- It has dxyerr_bs and sdxy_bs, and both BDT scores.
- The scores of even candidates come from the training half.

## Commands and key raw output
`source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh`, then each of these at nice 19: `code/trackfit_tt.py 4`, `code/beamspot.py 2`, `code/build.py 4`, `code/bdt.py`, `code/dxy.py`, `code/ptcheck.py`, `code/dists.py`. A 1-file pilot of trackfit and beamspot and a 2-job build pilot ran first.

Key raw output:
- trackfit_tt.log: `files 29 tracks 1763548 END ok`. The pilot file had 62469 tracks.
- build.log: `candidates 15195 END ok`, with 0 WARN.
- beamspot.log: `TTbar events 3000 distinct (x0,y0,z0,wx,wy,sigmaz) 1 min ['9.235e-06', '-2.448e-07', '0.0196', '0.001093', '0.0005369', '4.257']`, and the same for the other five samples.
- bdt.log: `selected ['stations', 'chi2ndof', 'max_pull', 'dt_st', 'match_chi2', 'pixel']`, `AUC odd BDT selected 0.7401`, `AUC odd BDT all quality inputs 0.7424`.
- All logs end in `END ok`.

## Not done
- No independent check and no reviewer.
- No run of the BDT without Upsilon.
- The pilot files out/cands_pilot.csv and out/beamspot_pilot.csv are left in place.

This is a result he may rely on. A fresh agent can recompute the key numbers from out/cands.csv alone if he gives the word.