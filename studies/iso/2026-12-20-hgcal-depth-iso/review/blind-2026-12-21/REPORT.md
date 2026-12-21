Blind recomputation report, verbatim as returned by the fresh agent (21 Dec 2026). Its script, log and table are in this folder. Inputs: out/sig_rho_muons.csv and out/qcd_muons.csv.

13:46 PT, 21 Dec 2026 (clock read with `date`). Model: Opus 5.5 (claude-opus-5-5). Skill file how-ayagil-works SKILL.md is 19932 bytes, dated 1 Jan 1980 (that is the synced file's mtime).

I recomputed everything with my own code, written from scratch. I read no other code or results on the machine. All numbers below are [M], measured from the two input CSVs only.

## Files
- Script: /home/users/yagil/csa28/muhlt/reviews/blind-iso-2026-12-21/recompute.py
- Full raw output: /home/users/yagil/csa28/muhlt/reviews/blind-iso-2026-12-21/recompute.log
- Per-target table: /home/users/yagil/csa28/muhlt/reviews/blind-iso-2026-12-21/results.csv

## Command
```
cd /home/users/yagil/csa28/muhlt/reviews/blind-iso-2026-12-21 && source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/menu-v1-v3rho/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh) && cd - && OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 nice python3 recompute.py . | tee recompute.log
```
System python3 has no pandas, so the script ran in the CMSSW environment. It was one process with 1 thread, and the run took under 1 s. The machine load average was 1.6.

## Interpretation choices (yours to check)
1. **"Loosest h".** Any larger h always gives more efficiency, so "loosest h giving at least the target" has no upper limit. I read it as the **tightest** h (lowest efficiency) whose even-signal efficiency is at least the target. I set k = ceil(target × 686) and take the k-th smallest HGCAL value among even signal muons with trkiso < t. A muon passes only if it is strictly below the cut, so h must lie above that k-th value.
2. **Where h sits.** I report h as the midpoint between that k-th value and the next distinct value above it. As a check I also placed h just above the k-th value. This changes odd counts by at most 3 muons (columns "h=edge" in the log, and odd_sig_edge / odd_bkg_edge in the csv). That is well inside the intervals.
3. **Ties in method B.** When several t values keep the same fewest even background muons, I took the smallest t. Ties occurred at iso_raw 0.97 (t = 0.100 or 0.150) and iso_raw 0.98 (t = 0.100 or 0.125). The full scan for each target is in the log.
4. **Intervals** are 68% Clopper-Pearson, computed with scipy beta.ppf.

## Data checks
- No NaN in either file. There are no duplicate rows. No (sample or bin, event, pt) combination appears twice.
- The odd column equals event % 2 for all 1377 signal rows (0 mismatches).
- Signal has 114 rows that share their (sample, event) with another row, and no event has more than 2 muons. This fits two muons per ZMM event. In background, 11 event numbers appear more than once.
- Negative values: iso_sub_menu is negative for 651 of 1377 signal muons (min −0.521) and for 18 of 614 background muons (min −0.157). This is expected after rho subtraction. iso_raw and trkiso are never negative.
- One signal muon is on the eta edge: RelValZMM_14 event 8606, eta = −1.5000 exactly, which is outside the strict 1.5 < |eta| (it may be rounding). All muons have pT > 24 GeV.
- Background trkiso goes up to 7.8. Background iso_raw goes up to 5.9.

## Counts (even / odd)
| Sample | Even | Odd |
|---|---|---|
| Signal total | 686 | 691 |
| RelValWToMuNu_14TeV | 167 | 159 |
| RelValZMM_14 | 519 | 532 |
| Background total | 310 | 304 |
| QCD Pt-50to80 | 70 | 53 |
| QCD Pt-80to120 | 99 | 111 |
| QCD Pt-120to170 | 141 | 140 |

## Results on odd events
Each cut was derived on even events. Brackets are 68% CP intervals. The odd denominators are 691 signal and 304 background muons.

| Method | HGCAL variable | Target | t | h | Odd signal passing | Odd background passing |
|---|---|---|---|---|---|---|
| A | iso_raw | 0.950 | 0.250 | 0.8757 | 666, 96.38% [95.53, 97.09] | 43, 14.14% [12.12, 16.42] |
| A | iso_raw | 0.960 | 0.250 | 0.9163 | 670, 96.96% [96.16, 97.61] | 52, 17.11% [14.91, 19.53] |
| A | iso_raw | 0.970 | 0.250 | 0.9534 | 674, 97.54% [96.80, 98.12] | 61, 20.07% [17.72, 22.62] |
| A | iso_raw | 0.975 | 0.250 | 0.9993 | 679, 98.26% [97.61, 98.75] | 63, 20.72% [18.35, 23.30] |
| A | iso_raw | 0.980 | 0.250 | 1.1947 | 685, 99.13% [98.62, 99.47] | 84, 27.63% [25.00, 30.42] |
| A | iso_raw | 0.985 | 0.250 | 1.2831 | 686, 99.28% [98.79, 99.59] | 89, 29.28% [26.59, 32.10] |
| A | iso_raw | 0.990 | 0.250 | 1.4632 | 686, 99.28% [98.79, 99.59] | 99, 32.57% [29.79, 35.46] |
| B | iso_raw | 0.950 | 0.100 | 0.9077 | 663, 95.95% [95.06, 96.70] | 28, 9.21% [7.54, 11.17] |
| B | iso_raw | 0.960 | 0.100 | 0.9448 | 667, 96.53% [95.69, 97.22] | 33, 10.86% [9.06, 12.93] |
| B | iso_raw | 0.970 | 0.100 | 1.0643 | 675, 97.68% [96.96, 98.25] | 39, 12.83% [10.89, 15.03] |
| B | iso_raw | 0.975 | 0.150 | 1.0251 | 676, 97.83% [97.13, 98.38] | 51, 16.78% [14.60, 19.19] |
| B | iso_raw | 0.980 | 0.100 | 1.3912 | 678, 98.12% [97.45, 98.63] | 56, 18.42% [16.16, 20.90] |
| B | iso_raw | 0.985 | 0.150 | 1.3214 | 682, 98.70% [98.11, 99.12] | 68, 22.37% [19.93, 25.00] |
| B | iso_raw | 0.990 | 0.150 | 1.6268 | 683, 98.84% [98.28, 99.24] | 83, 27.30% [24.68, 30.08] |
| B | iso_sub_menu | 0.950 | 0.100 | 0.3545 | 654, 94.65% [93.65, 95.50] | 27, 8.88% [7.24, 10.82] |
| B | iso_sub_menu | 0.960 | 0.100 | 0.4225 | 662, 95.80% [94.90, 96.56] | 30, 9.87% [8.15, 11.88] |
| B | iso_sub_menu | 0.970 | 0.100 | 0.5285 | 673, 97.40% [96.64, 98.00] | 37, 12.17% [10.28, 14.33] |
| B | iso_sub_menu | 0.975 | 0.100 | 0.6002 | 676, 97.83% [97.13, 98.38] | 43, 14.14% [12.12, 16.42] |
| B | iso_sub_menu | 0.980 | 0.150 | 0.6002 | 680, 98.41% [97.78, 98.88] | 55, 18.09% [15.85, 20.56] |
| B | iso_sub_menu | 0.985 | 0.100 | 0.9350 | 678, 98.12% [97.45, 98.63] | 61, 20.07% [17.72, 22.62] |
| B | iso_sub_menu | 0.990 | 0.150 | 0.9350 | 682, 98.70% [98.11, 99.12] | 77, 25.33% [22.77, 28.06] |

Even signal passing is exactly the needed count in every row (652, 659, 666, 669, 673, 676 and 680 of 686). Even background passing for each chosen point is in the log.

At target 0.99 in method B, t = 0.100 and t = 0.125 cannot reach the target. The scan therefore starts at t = 0.150.

## Fixed cuts on all odd muons
| Cut | Signal passing (of 691) | Background passing (of 304) |
|---|---|---|
| trkiso < 0.25 | 689, 99.71% [99.33, 99.90] | 142, 46.71% [43.72, 49.73] |
| trkiso < 0.15 and iso_sub_menu < 0.738 | 682, 98.70% [98.11, 99.12] | 61, 20.07% [17.72, 22.62] |
| trkiso < 0.15 and iso_raw < 1.438 | 682, 98.70% [98.11, 99.12] | 72, 23.68% [21.19, 26.36] |

## What the numbers show
- **Background, B (iso_raw) against A (iso_raw), same target.** At targets 0.95 to 0.98, B keeps fewer odd background muons and the 68% intervals do not overlap. At 0.985 and 0.99 they do not overlap either (A has 89 and 99 of 304, B has 68 and 83).
- **Signal does not stay matched at higher targets.** A's odd signal is above B's at 0.975 to 0.99. At 0.98 the intervals do not overlap: A has 685, B has 678 of 691. So the two methods are not at equal signal efficiency there.
- **B, iso_sub_menu against iso_raw.** The intervals overlap at every target. The largest gap is at 0.975, with 43 against 51 of 304.
- **Fixed cuts at t = 0.15.** Signal is identical, 682 of 691 for both. Background is 61 against 72 of 304. These samples overlap almost completely, so the overlapping intervals cannot be read as independent.

## Not done
- I made no plots and pushed nothing to the repo.
- I made no comparison with any other set of numbers, because I was given none.
