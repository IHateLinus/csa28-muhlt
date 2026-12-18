17 Dec 2026, 23:59 PST. Model Opus 5.5 (claude-opus-5-5). how-ayagil-works SKILL.md is 19932 bytes, dated 1 Jan 1980 (the synced-file timestamp). I loaded how-ayagil-works and performance-comparison-method.

I read only DEFINITIONS.md and the three tables. I opened no study code, no numbers, no STATE, DESIGN, SUMMARY or deck files, and nothing from btag or hgcal. I sourced env.sh and did not read it. Everything ran as one Python process at nice 19 with OMP, OPENBLAS and MKL set to 1. All errors below are binomial, sqrt(p(1-p)/N). At 0 or 100% that error is 0, so use the counts there.

**Bottom line**
- Everything in DEFINITIONS.md was recomputed. The tables are clean: no NaN or negative isolation, no duplicates, no candidate in two classes, and even and odd events are not mixed.
- Cut A is not stable. It is the 99% quantile of only 147 even ttbar W muons, which makes it the second-highest value (rank 146 of 147). The top values are 0.136, 0.152, 0.201, **0.701**, 1.191. Under resampling its 16-84% range is [0.152, 1.191].
- The ID table and the iso table disagree on pileup muon versus fake for 59 matched candidates (23 MinBias, 36 TTbar). Details are under "What looked wrong".

## Isolation

Cut A = 0.70126 [M]. It comes from 147 even ttbar W muons, and 75.5% of them have reliso = 0.
- With <= it passes 146/147 (99.3%). With the < used for passing it passes 145/147 (98.6%).
- Bootstrap, 5000 resamples with replacement: median 0.70126, 16-84% [0.15211, 1.19078], 2.5-97.5% [0.13483, 1.19078].
- Cut A takes only 10 distinct values under resampling.

Cut B = 0.22637 [M]. It comes from 909 even prompt W/Z muons, at rank 900. It passes 990/1000 with <= and 98.9% with <.
- Bootstrap: 16-84% [0.18996, 0.31586], 2.5-97.5% [0.16326, 0.36141].

No odd row lies exactly at either cut.

Odd half, number passing reliso_dz005 < cut:

| Class | N | Cut A (0.701) | Cut B (0.226) | 0.1 | 0.15 | 0.2 | 0.3 |
|---|---|---|---|---|---|---|---|
| prompt W/Z (WToMuNu+ZMM prompt) | 965 | 964, 99.90±0.10% | 958, 99.27±0.27% | 940, 97.41±0.51% | 951, 98.55±0.38% | 956, 99.07±0.31% | 959, 99.38±0.25% |
| ttbar W | 154 | 153, 99.35±0.65% | 149, 96.75±1.43% | 143, 92.86±2.08% | 144, 93.51±1.99% | 148, 96.10±1.56% | 150, 97.40±1.28% |
| ttbar b | 227 | 143, 63.00±3.20% | 96, 42.29±3.28% | 77, 33.92±3.14% | 87, 38.33±3.23% | 93, 40.97±3.26% | 103, 45.37±3.30% |
| ttbar c | 230 | 108, 46.96±3.29% | 68, 29.57±3.01% | 60, 26.09±2.90% | 64, 27.83±2.95% | 67, 29.13±3.00% | 77, 33.48±3.11% |
| ttbar tau | 53 | 45, 84.91±4.92% | 37, 69.81±6.31% | 36, 67.92±6.41% | 36, 67.92±6.41% | 37, 69.81±6.31% | 40, 75.47±5.91% |
| ttbar pileup | 187 | 159, 85.03±2.61% | 125, 66.84±3.44% | 116, 62.03±3.55% | 117, 62.57±3.54% | 122, 65.24±3.48% | 137, 73.26±3.24% |
| ttbar fake | 383 | 218, 56.92±2.53% | 156, 40.73±2.51% | 152, 39.69±2.50% | 152, 39.69±2.50% | 155, 40.47±2.51% | 169, 44.13±2.54% |
| MinBias pileup | 278 | 236, 84.89±2.15% | 191, 68.71±2.78% | 176, 63.31±2.89% | 176, 63.31±2.89% | 182, 65.47±2.85% | 198, 71.22±2.72% |
| MinBias fake | 285 | 216, 75.79±2.54% | 172, 60.35±2.90% | 169, 59.30±2.91% | 169, 59.30±2.91% | 170, 59.65±2.91% | 176, 61.75±2.88% |
| BsToMuMu bdecay | 3277 | 3224, 98.38±0.22% | 2979, 90.91±0.50% | 2793, 85.23±0.62% | 2854, 87.09±0.59% | 2930, 89.41±0.54% | 3081, 94.02±0.41% |

Odd half, cut A, by muon pT (no muon has pT < 3 GeV):

| Class | 3-5 GeV | 5-10 GeV | 10-20 GeV | >20 GeV |
|---|---|---|---|---|
| ttbar W | 1/1 | 6/6 | 12/12 | 134/135 (99.3±0.7%) |
| ttbar b | 13/22 (59±10%) | 33/53 (62±7%) | 39/72 (54±6%) | 58/80 (72.5±5.0%) |

## ID (odd half)

Working points: the largest t such that the fraction with score >= t is at least x.
- P95, reference prompt: t = −0.617576. Prompt passes 917/965. With > it would be 916.
- P98, reference prompt: t = −1.111672. Prompt passes 946/965.
- P99, reference prompt: t = −1.689026. Prompt passes 956/965.
- P98, reference ttW: t = −0.617898. ttW passes 151/154.
- P98 with the ttW reference is almost the same cut as P95 with the prompt reference, so those two columns are nearly identical. The only difference is one b candidate.

Number passing per class:

| Class | N | P95 prompt | P98 prompt | P99 prompt | P98 ttW | chi2ndof < 2.04 |
|---|---|---|---|---|---|---|
| prompt | 965 | 917, 95.03±0.70% | 946, 98.03±0.45% | 956, 99.07±0.31% | 917, 95.03±0.70% | 964, 99.90±0.10% |
| ups | 285 | 234, 82.11±2.27% | 259, 90.88±1.71% | 271, 95.09±1.28% | 234, 82.11±2.27% | 281, 98.60±0.70% |
| ttW | 154 | 150, 97.40±1.28% | 153, 99.35±0.65% | 154, 100% | 151, 98.05±1.11% | 154, 100% |
| ttb | 227 | 194, 85.46±2.34% | 210, 92.51±1.75% | 218, 96.04±1.30% | 194, 85.46±2.34% | 223, 98.24±0.87% |
| ttc | 224 | 190, 84.82±2.40% | 203, 90.62±1.95% | 213, 95.09±1.44% | 190, 84.82±2.40% | 221, 98.66±0.77% |
| b (Bs, shown only) | 3277 | 2524, 77.02±0.73% | 2850, 86.97±0.59% | 3048, 93.01±0.45% | 2525, 77.05±0.73% | 3236, 98.75±0.19% |
| fakepu | 563 | 252, 44.76±2.10% | 322, 57.19±2.09% | 387, 68.74±1.95% | 252, 44.76±2.10% | 530, 94.14±0.99% |
| fakepu, pileup muon | 289 | 178, 61.59±2.86% | 220, 76.12±2.51% | 254, 87.89±1.92% | 178, 61.59±2.86% | 283, 97.92±0.84% |
| fakepu, fake | 274 | 74, 27.01±2.68% | 102, 37.23±2.92% | 133, 48.54±3.02% | 74, 27.01±2.68% | 247, 90.15±1.80% |
| ttfakepu | 570 | 239, 41.93±2.07% | 291, 51.05±2.09% | 349, 61.23±2.04% | 239, 41.93±2.07% | 540, 94.74±0.94% |
| ttfakepu, pileup muon | 186 | 130, 69.89±3.36% | 149, 80.11±2.93% | 164, 88.17±2.37% | 130, 69.89±3.36% | 183, 98.39±0.92% |
| ttfakepu, fake | 384 | 109, 28.39±2.30% | 142, 36.98±2.46% | 185, 48.18±2.55% | 109, 28.39±2.30% | 357, 92.97±1.30% |

Impact parameter significance, |fit_dxy| / sqrt(fit_dxyerr² + (wx sinφ)² + (wy cosφ)²):

| Class | N | Below 2 | Below 3 | Below 5 | Median significance | Median of \|fit_dxy\|/fit_dxyerr |
|---|---|---|---|---|---|---|
| prompt | 965 | 919, 95.2% | 957, 99.2% | 963, 99.8% | 0.667 | 1.211 |
| ups | 285 | 267, 93.7% | 280, 98.2% | 283, 99.3% | 0.687 | 0.916 |
| ttW | 154 | 142, 92.2% | 154, 100% | 154, 100% | 0.689 | 1.408 |
| ttb | 227 | 48, 21.1% | 62, 27.3% | 90, 39.6% | 9.541 | 13.838 |
| ttc | 224 | 41, 18.3% | 56, 25.0% | 89, 39.7% | 7.395 | 8.899 |
| b | 3277 | 570, 17.4% | 835, 25.5% | 1189, 36.3% | 8.231 | 9.601 |
| fakepu | 563 | 362, 64.3% | 400, 71.0% | 441, 78.3% | 1.272 | 1.386 |
| fakepu, pileup muon | 289 | 141, 48.8% | 161, 55.7% | 194, 67.1% | 2.160 | 2.470 |
| fakepu, fake | 274 | 221, 80.7% | 239, 87.2% | 247, 90.1% | 0.812 | 0.870 |
| ttfakepu | 570 | 355, 62.3% | 382, 67.0% | 416, 73.0% | 1.274 | 1.449 |
| ttfakepu, pileup muon | 186 | 85, 45.7% | 97, 52.2% | 116, 62.4% | 2.427 | 2.589 |
| ttfakepu, fake | 384 | 270, 70.3% | 285, 74.2% | 300, 78.1% | 1.016 | 1.139 |

Comparison with the given columns, after computing my own:
- My error agrees with dxyerr_bs to within 1e-16, and my significance with sdxy_bs to within 3e-14.
- The column sdxy equals |fit_dxy|/fit_dxyerr.
- I used fit_dxy as given, with no beam spot shift. x0 and y0 are about 1e-5 cm, so that does not matter.

At P98 with reference prompt, passing / N by pT (no candidate below 3 GeV):

| Class | 3-5 GeV | 5-10 GeV | 10-20 GeV | >20 GeV |
|---|---|---|---|---|
| prompt | 4/4 | 24/26 | 99/102 | 819/833 |
| ups | 36/49 | 77/88 | 121/122 | 25/26 |
| ttW | 1/1 | 6/6 | 12/12 | 134/135 |
| ttb | 16/22 | 50/53 | 68/72 | 76/80 |
| ttc | 46/58 | 84/89 | 58/60 | 15/17 |
| b | 1158/1470 | 1273/1374 | 372/386 | 47/47 |
| fakepu | 236/453 | 78/102 | 7/7 | 1/1 |
| fakepu, pileup muon | 147/203 | 65/78 | 7/7 | 1/1 |
| fakepu, fake | 89/250 | 13/24 | 0/0 | 0/0 |
| ttfakepu | 194/412 | 74/112 | 16/36 | 7/10 |
| ttfakepu, pileup muon | 101/131 | 41/48 | 6/6 | 1/1 |
| ttfakepu, fake | 93/281 | 33/64 | 10/30 | 6/9 |

Beam spot columns each take one value in all 15195 rows: wx_cm = 0.00109274, wy_cm = 0.00053692, x0_cm = 9.23526e-06, y0_cm = −2.44781e-07.

## What looked wrong

1. **The two tables label pileup muons and fakes differently for 59 candidates.** I matched every iso row to an ID row by sample, file, evt and pT rounded to 1e-4. All 9906 iso rows matched.
   - Most of the 59 are matched to a muon (pdg ±13) from a pileup event (any_evt > 0). The ID table calls them pileup muons (pumu True) and the iso table calls them fake. That is 17 in MinBias and 19 in TTbar.
   - The others are matched to pdg 0, ±211, 321 or 11. The ID table calls them fakes and the iso table calls them pileup. That is 6 in MinBias and 17 in TTbar.
   - The odd half holds 44 of the 59 (23 MinBias, 21 TTbar).
   - This is why the odd MinBias split is 289 pileup muons / 274 fakes in the ID table and 278 / 285 in the iso table. TTbar is 186 / 384 against 187 / 383.
   - Muons from pileup events labelled fake look like a labelling error in the iso table. Which definition is right is for the study owner to say.
2. **Six TTbar candidates are c in the iso table and ttother in the ID table.** So odd iso ttbar c has N = 230 and ID ttc has N = 224. ID ttother (149, both halves) maps to iso tau 105, other 38 and c 6.
3. **Cut A is not stable** (see Isolation above). Cut B is reasonably stable.
4. **Cut A is defined with <= but applied with <.** On the even ttbar W muons it defines, cut A passes 98.6% with <. No odd row lies exactly at A or B, so the odd numbers do not change.
5. Clean checks, all with zero problems:
   - No full-row or candidate-key duplicates in any table, including near-duplicates rounded to 1e-3. No candidate has two classes.
   - No NaN or negative isolation (maximum 51.5). No NaN in score_selected, chi2ndof, fit_dxy or fit_dxyerr. fit_dxyerr is always above 0.
   - pT ≥ 3 GeV and |η| < 2.4 everywhere. ntrk_pt08 is constant within each event.
6. **Even and odd are not mixed.**
   - In the ID table, parity equals evt mod 2 in every row (7545 even, 7650 odd).
   - iso_even has only even evt and iso_odd only odd. No event appears in both halves.
7. The 2301 ID rows with no cls are the iso "none" rows plus 104 Upsilon1S and 4 MinBias candidates. None of them is used.
8. Odd tails worth a look, single candidates:
   - One TTbar candidate at 318.9 GeV is labelled fake in iso and ttfakepu in the ID table.
   - One even TTbar candidate at 63.5 GeV is pileup in iso and a ttfakepu fake in the ID table. It is among the 59 above.
   - The class pT spectra otherwise look reasonable. The even and odd counts per class agree within statistics.

## Commands
- I sourced env.sh, then ran `nice -n 19 python3 <script>` with the three thread variables set to 1, once for each of explore.py, check.py and anomalies.py.
- Each script's raw output is in its .log file in the same folder.

Not done: I did not compare with the study's numbers, since I have not seen them. I made no plots. I committed and deleted nothing.

Files are in /home/users/yagil/csa28/exchange/muhlt/reviews/check-id-iso-2026-12-18/check/:
- check.py
- anomalies.py
- explore.py
- check.log
- anomalies.log
- explore.log
- results.csv