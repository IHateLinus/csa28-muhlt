# Blind recomputation of the two muon paths, 15 Dec 2026

Started 17:51 PT, written 18:04 PT. Model claude-fable-5-2. Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 08:08.
Own code in code/, own tables in out/. Own numbers were saved (out/SAVED-BEFORE-COMPARISON.txt, 17:59 PT) before the README, the csv files and the slides were opened.

## Verdict
- Numbers. PASS. Every number I recomputed agrees exactly with the study (120 of 120 found cells, 61 of 61 MinBias cells, 12 of 12 event fractions, all time rows within 0.05 ms).
- Slides. PASS for every number. Two titles go further than the data, the time title (slides 2 and 7) and "the same number of muons" (slide 6). One bullet on slide 11 is stronger than its own data.

## Numbers, mine next to theirs [M, odd events, 45 BsToMuMu, 10 ZMM, 55 MinBias files]
| | A mine | A theirs | B1 mine | B1 theirs | B2 mine | B2 theirs |
|---|---|---|---|---|---|---|
| BsToMuMu found of 3720 | 2176 | 2176 | 3029 | 3029 | 2203 | 2203 |
| barrel of 1377 | 336 | 336 | 929 | 929 | 320 | 320 |
| overlap of 694 | 421 | 421 | 509 | 509 | 409 | 409 |
| endcap of 1649 | 1419 | 1419 | 1591 | 1591 | 1474 | 1474 |
| ZMM found of 649 | 446 | 446 | 634 | 634 | 446 | 446 |
| ZMM barrel 239, overlap 108, endcap 302 | 76, 80, 290 | same | 231, 102, 301 | same | 77, 79, 290 | same |
| MinBias fakes in 2750 events | 218 | 218 | 410 | 410 | 119 | 119 |
| fakes barrel, overlap, endcap | 20, 18, 180 | same | 53, 22, 335 | same | 7, 8, 104 | same |
| fakes per event | 0.079 +- 0.006 | 0.079 +- 0.006 | 0.149 +- 0.008 | 0.149 +- 0.007 | 0.043 +- 0.004 | 0.043 +- 0.004 |
| MinBias real objects | 145, 0.053 +- 0.005 | 145, 0.053 +- 0.004 | 257, 0.093 +- 0.006 | 257, 0.093 +- 0.006 | 193, 0.070 +- 0.005 | 193, 0.070 +- 0.005 |
| real barrel, overlap, endcap | 24, 31, 90 | not in README | 66, 51, 140 | cells agree | 25, 39, 129 | not in README |
| Position cut only, BsToMuMu found, fakes | | | 3068, 820 | 3068, 820 | | |
The pT bins 3-4, 4-5, 5-10, above 10 by region agree in all cells (out/my_found.csv against found.csv). My errors are sqrt(sum of squared counts per event), theirs differ in the last digit only.

Paired, BsToMuMu, the same true muons, A minus B2 (only A, only B2). Error from an event bootstrap.
| | only A | only B2 | A - B2 | theirs |
|---|---|---|---|---|
| all | 109 | 136 | -27 +- 16 | 109, 136 |
| barrel | 22 | 6 | +16 +- 5 | 22, 6 |
| overlap | 49 | 37 | +12 +- 9 | 49, 37 |
| endcap | 38 | 93 | -55 +- 12 | 38, 93 |
| endcap 3-4 GeV | 15 | 83 | -68 +- 9 | not given |
ZMM. Only A 5, only B2 5.

Time, CPU ms per event, mean of two repeats, first event left out, BsToMuMu / MinBias [M, 300 events, 1 thread]
| | A mine | A theirs | B mine | B theirs |
|---|---|---|---|---|
| unpacking | 9.38 / 9.09 | 9.38 / 9.09 | 9.44 / 8.94 | 9.44 / 8.95 |
| CSC DT RPC local | 13.32 / 11.78 | 13.32 / 11.78 | 13.38 / 11.39 | 13.38 / 11.39 |
| GEM local | 23.03 / 22.96 | 23.03 / 22.97 | 23.69 / 23.12 | 23.69 / 23.12 |
| standalone (L2) | 2.20 / 0.59 | 2.20 / 0.59 | none | none |
| tracking made for muons | 62.38 / 37.45 | 62.38 / 37.45 | none | none |
| matching, fits, muon ID | 8.31 / 1.66 | 8.31 / 1.66 | 0.08 / 0.07 | 0.08 / 0.07 |
| SUM without isolation | 118.64 / 83.54 | 118.64 / 83.54 | 46.59 / 43.52 | 46.59 / 43.52 |
| isolation tracking | 207.36 / 43.09 | 207.40 / 43.11 | none | none |
| tracker local reconstruction, in no sum | 140.1 / 140.8 | 140.1 / 140.8 | not run | not run |
- Both paths ran the same 300 events in the same order, in both samples and both repeats (event numbers read from the logs).
- Every module in the B job is in its sum. B reads global tracks and L1 tracker muons from the file.
- The B sum lacks, to be a complete chain. Global tracking with the tracker unpacking and local reconstruction it needs (the tracker local reconstruction alone is 140 ms in the A job). A standalone muon. A fit of the muon and its ID. Isolation. A trigger filter. An RPC unpacker (in neither path).
- Differences beyond the uncertainty between mine and theirs. None.

## match.py
- I found no error in the logic. No truth branch and no event parity enters match.py. My two own implementations (a plain loop and a vectorised one) agree with each other and reproduce every count.
- The constants come from derive.py, which reads even events only. The position cut file was derived on even events (DEFINITIONS.md of the cut study).
- No arbitration. One segment can make two tracks muons. It does not change "found". In MinBias it is 1 object (257 real objects, 256 distinct, README).
- The track is taken from (0, 0, dz). Fine for prompt muons, not tested for displaced ones.

## Slides
| slide | title or number | supported |
|---|---|---|
| 2 summary | 81%, 58%, 98%, 69%, 59%, fakes 0.08, 0.15, 0.04, 84 ms, 44 ms | yes, all |
| 2 summary | "We find 81% of the muons without L1. The release finds 58%" | yes for BsToMuMu |
| 2 summary | "For the trigger we match it with half the fakes" | yes in total. Fakes 119 against 218, ratio 0.55 +- 0.06. See weak point 2 |
| 2 summary | CPU row "84 ms, 44 ms, standalone not in" | numbers yes. The row does not say that global tracking is missing from the 44. Weak point 1 |
| 4 eff | "we find more muons. The gain is largest in the barrel" | yes. Barrel +593, overlap +88, endcap +172 |
| 4 eff | "half of them do not reach two stations" | yes, 214 of 402 barrel muons at 3-4 GeV have fewer than 2 DT or CSC stations in truth |
| 4 eff | plot counts | yes, all 24 cells |
| 5 fakes | "more fakes, mostly in the endcap at 3 to 4 GeV" | yes, 285 of 410 |
| 5 fakes | plot | counts yes. The endcap panel says 1.24 to 2.4, the B1 bars include 15 fakes beyond 2.4 |
| 6 trigger | 2176, 2203, 24/23, 61/59, 86/89, 69/69, 0.08/0.04 | yes, all |
| 6 trigger | "the same number of muons with half the fakes" | total yes (-27 +- 16). By region it is not the same. Weak point 2 |
| 6 trigger | "Both are limited by the L1 bug in the barrel" | not checked by me. B1 67% against B2 23% in the barrel shows the L1 match is what limits B2 |
| 7 time | 9/9, 12/11, 23/23, 0.6, 37/0, 1.7/0.1, 84/44 | yes, all |
| 7 time | "We take about half the time of the release" | goes further than the data. Weak point 1 |
| 7 time | "matching takes less than 0.1 ms", "GEM takes 23 ms, half of our time", "does not use GEM" | yes |
| 10 regions | all 36 counts | yes |
| 11 cuts | 3068, 820, 3029, 410, "halves our fakes and costs about 1%" | yes, 1.3% |
| 11 cuts | "Our own matching code gives the same result as the release code on the same tracks" | stronger than the data. README has 1111 against 1079 MinBias candidates and 3006 against 3010 muons, on even events. I did not recompute it |
| 11 cuts | "Cuts are set on even events and tested on odd events" | yes for the cuts and tables. The README says the form of the position formula was adjusted on odd BsToMuMu events earlier |
| 14 timing | all numbers, "agree within 4%" | yes, largest 3.7% |

## Weak points, ranked
1. Time. The 84 ms of A contain its own tracking (37 ms) and its fits. The 44 ms of B contain no tracking at all, B takes global tracks from the file. The whole difference, 40 ms, is tracking, L2 and fits that B does not do. Unpacking and local reconstruction cost the same in both. "Half the time" holds only if global tracking is free for the muons. Slide 7 says so in the small print, slide 2 does not. Also every A module runs on every event here, in the menu A stops at its L1 filter, which makes A look slower on MinBias than it is in the menu.
2. "Same number of muons" for the trigger is a sum of two opposite differences. A finds more in the barrel (+16 +- 5), B2 finds more in the endcap (+55 +- 12, of which +68 +- 9 at 3-4 GeV). At 4 GeV and above the totals are 1753 for A and 1736 for B2.
3. Both A and B2 sit on the L1 tracker muons as released. A finds 24% in the barrel. Every A against B2 statement is a statement with this L1. Jobs with the fixed L1 are running, I did not look at them.
4. Fakes are counted without an |eta| cut on the object, the true muons with |eta| < 2.4. It adds 15 of the 410 B1 fakes and none to A or B2. With the cut B1 has 395, 0.144 per event.
5. MinBias has 2 true muons above 3 GeV in the signal crossing. Real and fake are separated by a dR 0.05 match to muons above 2 GeV, decays in flight included as far as the pumu list holds them. I took the list as given.
6. Timing is 300 events of 3 files per sample, 2 repeats, on a shared machine at load 9 to 18. The same module differs by up to 3% between the A and B jobs (GEM 23.0 against 23.7).
7. q = 0.98 for the direction cut and the pull scale grid are inherited. The earlier scale 0.90 was chosen on odd events (README).

## Not checked
- That the CMSSW module gives the same muons as the python (out/compare_module.txt says so, I did not open the ROOT outputs).
- That the stored l3_* are the release as shipped, and the L1 bug.
- derive.py, only read for event parity. The tables and cuts were taken as given.
- The 5 other signal samples, the event-fraction rows beyond my recount (they agree), slides marked Running, design, standalone, definitions, l1bug.
- tp_nst_dt and tp_nst_csc were taken as the number of stations with true hits.
- The release-against-own matching comparison of slide 11.
