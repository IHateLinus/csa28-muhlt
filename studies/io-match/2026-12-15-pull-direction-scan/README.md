# Inside-out matching without L1: pull cut scan, and why the endcap windows are wide (15 Dec 2026). Totals and cell counts CHECKED, rest not

Request. A. Yagil 15 Dec about 13:16 PT, go for "an efficiency-against-objects curve per bin x region, scanning a pull cut and a direction cut on the stored ntuples, with the cut derived on even events and tested on odd".
Then "be good to understand the endcap in particular at low pT" and "as p is gonna be huge".
Started by an agent 13:16. The agent died with its session at the 13:31 restart. The new session finished the endcap part, the plots and this file.

## Bottom line
- A pull cut gives 2.7 times fewer MinBias objects at the same efficiency. 1.22 to 0.45 per event, BsToMuMu 3080 and 3071 of 3720 (pT > 3).
- Giving up about 1% of the muons brings it to 0.34 to 0.37 per event (pull 3054, chi2 3046).
- It is still about 2.5 times the L1-seeded objects (0.15 per event, but with 2857 of 3720 muons).
- The endcap windows were wide because one window per pT bin mixes p of 5 and 25 GeV. The pull has the same width everywhere.
- The direction cut was not done. The ntuple stores no segment direction.

## Totals, track pT > 3, all regions, odd events (2750 MinBias events)
Working point f = smallest cut whose even-event efficiency is at least f times the one of the bins x region windows, chosen cell by cell.

| cut, >= 2 stations, no L1 | BsToMuMu of 3720 | MinBias objects | per event (68%) |
|---|---|---|---|
| bins x region windows (reference) | 3080 | 3366 | 1.224 |
| pull, f = 1 | 3071 | 1232 | 0.448 (0.435-0.461) |
| pull, f = 0.99 | 3054 | 1015 | 0.369 (0.357-0.380) |
| pull, f = 0.98 | 3039 | 937 | 0.341 (0.330-0.351) |
| windows and chi2/ndf, f = 0.99 | 3046 | 941 | 0.342 (0.331-0.353) |
| pull, >= 3 stations, f = 1 (target not reached) | 2640 | 877 | 0.319 (0.308-0.330) |
| seeded by L1 (fixed + coord2), windows | 2876 | 576 | 0.209 |
| seeded by L1, pull f = 0.99 | 2857 | 412 | 0.150 (0.143-0.157) |

Source: out/run-20261215-1320/ana/totals_wp.csv, curves.csv.gz. Three stations lose 14% of the muons (2640 against 3071) and reach no lower than two stations at f = 0.98.

## Endcap at 3-5 GeV
- 99.5% of |dx| in ME1 by true p (GeV). 0-7 34 cm, 7-10 24, 10-14 12, 14-20 6.4, above 20 3.6. ME4 goes from 48 (at the 50 cm storage limit) to 14.
- The 99% |pull x| over the same bins stays between 1.6 and 2.6 in all four stations (part1_true_dx_by_p.csv).
- The old window was set by |eta| 1.24-1.6 (p about 7 GeV) and applied up to 2.4 (p about 14 GeV). 1621 of the 2552 odd-event objects at 3-4 GeV sit at 2.0-2.4.

| endcap, f = 1, odd events | 3-4 GeV: muons of 480, MinBias objects | 4-5 GeV: muons of 349, MinBias objects |
|---|---|---|
| one window per pT bin (reference) | 457, 2552 | 342, 398 |
| window per |eta| slice | 456, 1392 | 341, 238 |
| window per p bin | 454, 1330 | 342, 139 |
| pull | 455, 850 | 343, 112 |

- Inside one narrow |eta| slice all five cuts follow about the same curve (part3_curves.png). So the gain of the pull is the right window size for each track. It adds little beyond that.
- MinBias objects have median |pull x| 1.3 to 2.1 and true muons 0.5. Wide pulls are what random track-segment pairs would give [I]. 1 of 5939 endcap 3-5 GeV objects is linked to a muon of the signal interaction. Pileup truth is not stored, so real pileup muons cannot be counted.

## What was run
- code/extract_pd.py (150 files of ptbinned-windows, adds pull, hits, GE0), validate_pd.py, scan_pd.py, endcap_lowpt.py, plots_pd.py. Run folder out/run-20261215-1320.
- Validation passed (ana/validation.txt). All segment rows equal to ptbinned-windows, 3080 of 3720 and 3366 objects reproduced.
- pull = dx / hypot(segment error, propagated track error), MuhltProbeNtuple.cc 804-806. The propagated error includes the scattering. y the same.
- Cut per cell and station = quantile q of the true muons on even events, q scanned 0.5 to 0.999.

## Bug found and fixed at 13:35
seg_thr in pdlib.py caches the cell labels by column name. In endcap_lowpt.py part 3 the schemes bxr_pt3, eta and p therefore ran with the labels of the first scheme and returned the reference. Seen because their result did not change with q. Fixed by dropping the cache at each scheme. bxr and pull were not affected. scan_pd.py uses one fixed column, so its tables are not affected. The wrong tables are in ana/endcap/earlier/.

## Choices for A. Yagil
1. Pull cut or p-binned windows. Pull needs one number per station. p-binned windows are simpler to explain and lose some of the gain.
2. Working point, f = 1 or 0.99.
3. Thin cells (< 200 muons) of the |eta| and p schemes are merged with the neighbour first, then with the whole 3-5 GeV endcap pool. My choice.
4. Tracks of 2-3 GeV are in the 3-4 derivation, inherited from ptbinned-windows. Leaving them out changes little (bxr_pt3).
5. The y pull cut in ME1 is loose (8.5 at 3-4 GeV), the tail is not understood.

## Not done
- Direction cut, random-match control (no chamber id) and pileup truth. All three need a new ntuple version.
- Segments beyond 50 cm are not stored. This touches ME3 and ME4 below p 10 GeV.
- The extracted segment and track tables (signal/ and minbias/, 79 MB) stay on cgpu-1, not in the repository. extract_pd.py remakes them in about 1 minute.

## Independent check (15 Dec 13:55 PT, fresh agent, blind, recompute-blind/REPORT.md)
- Cut sets K, M, R, T = this morning's flat windows, windows per pT bin, windows per pT bin and region, pull cut.
- Windows identical (2995, 3091, 3080 of 3720, objects 3135, 4461, 3366). Pull f = 0.99 identical, all (3054, 1015) and seeded (2857, 412).
- Pull at the other points differs by at most 2 muons and 1 object, from the order of ties in the derivation.
- Endcap |dx| and pull quantiles by p agree. The |eta| and p window schemes, the chi2 cut and the 3 station cut were not part of the check.
