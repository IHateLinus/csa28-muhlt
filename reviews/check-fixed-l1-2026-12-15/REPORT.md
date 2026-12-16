# Blind check of the five muon sets with the fixed L1, 15 Dec 2026

Model Fable 5.2 (claude-fable-5-2). Skill file how-ayagil-works SKILL.md, 19932 bytes, dated 15 Dec 08:08.
Started 18:21 PT. Part 1 (blind) ended 18:26 PT, when out/*.csv were saved. Part 2 started after that.

## Verdict
- The numbers stand. All 612 cells of studies/io-match/2026-12-15-final-table/out (found.csv, minbias.csv, minbias_cells.csv, paired.csv and the two paired fake differences in run.log) equal my blind numbers. No difference.
- The A2 job is sound. Four input tags are the only change. No module reads the released L1. 110 of 110 jobs ended with rc 0. The event lists equal the odd events. fix equals l1tkfix_* exactly. The pilot with the L1 as released gives the stored l3_* exactly.
- Every number on slides 2, 4, 5, 6, 10 and 13 agrees with the data. Slide 12 has one count that I get as 3549 where the slide says 3547.
- Three statements say more than the data. They are listed under "Slide points".
- Limit of this check. My B0 reuses the matching code of the earlier blind check, as allowed. That code reads the same tables and cut files as the study. So B0 is checked for bookkeeping, and the matching itself is not checked again here.

## My numbers (mine equal theirs in every cell)
Sets: A1 release with L1 as released, A2 release with L1 fixed, B0 new with no L1, B1 new with L1 as released, B2 new with L1 fixed.
Odd events. BsToMuMu 45 files, 2542 events, 3720 true muons. ZMM 10 files, 442 events, 649 true muons. MinBias 55 files, 2750 events.

| found | muons | A1 | A2 | B0 | B1 | B2 |
|---|---|---|---|---|---|---|
| BsToMuMu all | 3720 | 2176 (58.5%) | 2927 (78.7%) | 3029 (81.4%) | 2203 (59.2%) | 2810 (75.5%) |
| BsToMuMu barrel | 1377 | 336 | 1000 | 929 | 320 | 876 |
| BsToMuMu overlap | 694 | 421 | 495 | 509 | 409 | 461 |
| BsToMuMu endcap | 1649 | 1419 | 1432 | 1591 | 1474 | 1473 |
| BsToMuMu 3-4 GeV | 1106 | 423 | 531 | 608 | 467 | 513 |
| BsToMuMu 4-5 GeV | 762 | 490 | 654 | 652 | 476 | 600 |
| BsToMuMu 5-10 GeV | 1415 | 988 | 1329 | 1346 | 983 | 1293 |
| BsToMuMu above 10 | 437 | 275 | 413 | 423 | 277 | 404 |
| ZMM all | 649 | 446 (68.7%) | 620 (95.5%) | 634 (97.7%) | 446 (68.7%) | 612 (94.3%) |
| ZMM barrel | 239 | 76 | 227 | 231 | 77 | 223 |
| ZMM overlap | 108 | 80 | 102 | 102 | 79 | 99 |
| ZMM endcap | 302 | 290 | 291 | 301 | 290 | 290 |

Binomial errors are in out/eff_by_region.csv. They are 0.6 to 0.8 points for BsToMuMu all, 1.2 to 1.9 points per BsToMuMu region, 1 to 4 points per ZMM region.
ZMM has 15 muons below 10 GeV, so its pT bins below 10 are counts only (out/eff_by_ptbin.csv).

| MinBias, 2750 events | A1 | A2 | B0 | B1 | B2 |
|---|---|---|---|---|---|
| fakes all | 218 | 259 | 410 | 119 | 129 |
| fakes per event | 0.0793 +- 0.0060 | 0.0942 +- 0.0064 | 0.1491 +- 0.0074 | 0.0433 +- 0.0040 | 0.0469 +- 0.0042 |
| fakes barrel | 20 | 43 | 53 | 7 | 17 |
| fakes overlap | 18 | 27 | 22 | 8 | 8 |
| fakes endcap | 180 | 189 | 335 | 104 | 104 |
| real all | 145 | 199 | 257 | 193 | 235 |
| real barrel, overlap, endcap | 24, 31, 90 | 71, 36, 92 | 66, 51, 140 | 25, 39, 129 | 64, 42, 129 |

Per-region errors per event are in out/fakes_minbias.csv.

Paired differences on the same true muons (other minus A2, as a fraction of the muons, error from the discordant counts).

| | B0 minus A2 | only A2, only B0 | B2 minus A2 | only A2, only B2 |
|---|---|---|---|---|
| BsToMuMu all | +0.027 +- 0.006 | 220, 322 | -0.031 +- 0.005 | 225, 108 |
| BsToMuMu barrel | -0.052 +- 0.010 | 128, 57 | -0.090 +- 0.008 | 128, 4 |
| BsToMuMu overlap | +0.020 +- 0.016 | 56, 70 | -0.049 +- 0.013 | 56, 22 |
| BsToMuMu endcap | +0.096 +- 0.009 | 36, 195 | +0.025 +- 0.007 | 41, 82 |
| ZMM all | +0.022 +- 0.009 | 11, 25 | -0.012 +- 0.006 | 11, 3 |
| ZMM barrel | +0.017 +- 0.017 | 6, 10 | -0.017 +- 0.012 | 6, 2 |
| ZMM overlap | 0.000 +- 0.026 | 4, 4 | -0.028 +- 0.021 | 4, 1 |
| ZMM endcap | +0.033 +- 0.011 | 1, 11 | -0.003 +- 0.003 | 1, 0 |

Paired fakes per MinBias event (other minus A2, per-event error, count difference in brackets).

| | B0 minus A2 | B2 minus A2 |
|---|---|---|
| all | +0.0549 +- 0.0085 (+151) | -0.0473 +- 0.0061 (-130) |
| barrel | +0.0036 +- 0.0030 (+10) | -0.0095 +- 0.0021 (-26) |
| overlap | -0.0018 +- 0.0022 (-5) | -0.0069 +- 0.0017 (-19) |
| endcap | +0.0531 +- 0.0077 (+146) | -0.0309 +- 0.0054 (-85) |

Theirs, from run.log: "R fix - N trigger fix 0.0473 +- 0.0061" and "R fix - N all -0.0549 +- 0.0085". Same.

## The job check
1. Only change. I built the job configuration with fixL1=0, with fixL1=1 and the untouched menu, and compared all 290 process objects (out/cfgcmp.txt). Between fixL1=0 and 1 exactly four objects differ, each in one InputTag that goes from l1tTkMuonsGmt to muhltTkMuonsGmtFix. They are hltL2MuonSeedsFromL1TkMuon.inputObjects, hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions.RegionPSet.input, hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered.L1TkMu and hltPhase2L3MuonFilter.l1TkMuons. Against the untouched menu, fixL1=0 differs only in MessageLogger, options (cpu, 1 stream), maxEvents, the two added L1 modules and the output module. The 62 modules are the menu path HLT_IsoMu24_FromL1TkMuon up to hltPhase2L3Muons in menu order, with its two filters left out (hltTriggerType, hltSingleTkMuon22L1TkMuonFilter). No chain module names either filter.
2. No module reads the released L1. With fixL1=1 no object of the whole process names l1tTkMuonsGmt. All 110 logs print "muhlt modules still reading l1tTkMuonsGmt: []" and the four repoint lines.
3. The fixed L1 modules. muhltStubsGmtFix is gmtStubs plus barrelTpsEtaFromZ = True, nothing else. muhltTkMuonsGmtFix is gmtTkMuons with srcStubs pointed to it, nothing else.
4. Jobs. 110 logs, 110 with "RUN START ... fixL1=1", 110 with "RUN END rc=0", 110 with "Exit status: 0", no exception or fatal message. production.log ends "PRODUCTION END ok 110 failed 0". The sum of events is 5734, equal to the sum of the "odd events" lines (5734 of 11442). release_cfg.py and run_one.sh carry the time 17:42:12, before the production start at 17:47.
5. Event lists. In all 110 files the npz ev array equals the odd (run, lumi, event) of the ntuple, in the same order, with no duplicates (out/jobcheck_perfile.csv).
6. fix against l1tkfix_*. 20167 objects in the ntuples, 20167 rows in the npz files, equal event by event, largest absolute difference 0.0.
7. Pilot. With the L1 as released the job gives the stored l3_* exactly. BsToMuMu file: 54 events, 91 of 91 muons. MinBias file: 50 events, 19 of 19 muons. Largest difference 0.0. The pilot with the fix equals the production npz of the same two files. pilot.log starts with a shell syntax error from a first try. The four pilot jobs that count ended with rc 0.
8. Control that I added (one 1-thread job, 54 events, about 1 minute, code/control_cfg.py). The L1 remade with the same code and barrelTpsEtaFromZ False equals the stored l1tTkMuonsGmt in 54 of 54 events. So the flag is the only L1 change. The same job shows that the flag changes the L1 outside the barrel too. L1 muons above 2 GeV in barrel, overlap and endcap go from 31, 18, 189 to 42, 24, 176 in this file. Over all BsToMuMu odd events the endcap has 8963 released and 8243 fixed (out/pilot.log).

## Slide points
Slide 2 "Main results". Title "With the L1 bug fixed, both find about 80% of the muons. We need no L1 and no private tracking."
- All table numbers agree. 58%, 79%, 81%. 69%, 96%, 98%. 0.08, 0.09, 0.15. For the trigger 58%, 79%, 76% and 0.08, 0.09, 0.05. The CPU times were not checked.
- "About 80%" is the BsToMuMu average. Inside it the two differ. Barrel 73% against 67%, endcap 87% against 96%.
- "We need no L1" leaves out its price. 0.149 against 0.094 fakes per event, +0.055 +- 0.009. The gain in muons and the extra fakes sit in the same cell, endcap 3 to 4 GeV: 449 against 335 of 480 muons found, 285 against 125 fakes. The two are not compared at equal fakes.
- The "for the trigger" row of New uses the fixed L1. The title's "no L1" holds for the first block only.

Slide 4 "Muons for everybody, found". Title "With the L1 fixed, the release finds more in the barrel, we in the endcap."
- Figure eff_all.png. All 48 counts under the panels agree. The points sit at the right fractions.
- The title holds for BsToMuMu. Barrel -0.052 +- 0.010, endcap +0.096 +- 0.009. The barrel deficit is all below 5 GeV (111 against 76, and 229 against 202). ZMM shows no barrel difference (+0.017 +- 0.017, 6 against 10 muons).
- Footnote "Half of the barrel muons below 4 GeV do not reach two stations". 188 of 402 have hits in two or more DT stations (tp_nst_dt), so 53% do not. Agrees.

Slide 5 "Muons for everybody, fakes". Title "The price is more fakes, mostly in the endcap at 3 to 4 GeV."
- Figure fakes_all.png. All 36 counts agree. The title holds. The excess is +151 and the endcap 3 to 4 GeV cell alone is +160.
- The endcap panel is labelled 1.24 to 2.4. The objects have no upper eta cut. 15 of the 335 New endcap fakes are at |eta| above 2.4 (up to 2.47). The release has none there.
- The error bars are sqrt(count)/2750. The per-event errors are the same to the second digit.

Slide 6 "Muons for the trigger decision". Title "For the trigger, we have half the fakes and find slightly fewer muons."
- All numbers agree. 2927 and 2810 of 3720, barrel 73% and 64%, overlap 71% and 66%, endcap 87% and 89%, Z 96% and 94%, fakes 0.09 and 0.05.
- "Half the fakes" holds. 129 against 259, -0.047 +- 0.006.
- "Slightly fewer" holds for the total (-0.031 +- 0.005). In the barrel the loss is 9 points (-0.090 +- 0.008, 128 muons lost, 4 gained), and 7 points at 4 to 5 GeV (-0.071 +- 0.010). The bullet names the barrel loss without its size.

Slide 10 "Muons found and fakes by region". All 52 numbers agree.

Slide 12 "The L1 tracker muon has a bug in the barrel."
- "2927 of 3720" and "2176" agree.
- "L1 then finds 2083 of 3547 barrel muons. Before it found 742." With all events (odd and even), true muons above 2 GeV, |eta| below 0.83, vertex within 1 cm, and the L1 muon linked by its tp index, I get 2083 and 742 found, of 3549 muons. The slide says 3547. I do not know its exact definition, so 2 muons are unexplained. These counts use all events and the rest of the deck uses odd events. The slide does not say so.
- "The barrel stubs carry z and slope. The L1 muon code reads them as eta." Not checked. I did not read the L1 code.

Slide 13 "With the L1 as released, both chains lose most barrel muons."
- All numbers agree. 2176 (58%) and 2203 (59%), barrel 24% and 23%, overlap 61% and 59%, endcap 86% and 89%, Z 69% and 69%, fakes 0.08 and 0.04.
- "Nothing else in it was changed or retuned" is supported by job checks 1 and 8.
- "L1 barrel bug fixed". The fix also changes the endcap L1 (8% fewer L1 muons above 2 GeV in BsToMuMu). In the endcap the release goes from 1419 to 1432 found (14 gained, 1 lost) and from 180 to 189 fakes.

All seven slides still carry "Not checked".

## Weak points, ranked
1. Slide 2 title. No L1 costs 58% more fakes, and the gain and the cost are in the same cell (endcap 3 to 4 GeV). The comparison is not at equal fakes.
2. Slide 6 "slightly fewer". The barrel loss is 9 points.
3. The B0 matching is not rebuilt independently here. It uses the same tables and cut files as the study.
4. Small samples. MinBias has 2750 events, and barrel and overlap fakes are 7 to 53 objects. ZMM has 649 muons, and no ZMM region difference reaches 3 sigma.
5. The fix changes the endcap L1 too. The slides call it a barrel fix.
6. 15 New fakes beyond |eta| 2.4 are counted in a panel labelled "to 2.4".
7. Slide 12. The denominator 3547 against my 3549, and its use of all events.
8. The reproduction of the stored release (pilot, L1 as released) rests on 2 files, 104 events, 110 muons.

## Not checked
- CPU times (84 ms, 44 ms) and all slides not named in the request.
- The L1 code change itself and the statement of what the bug is.
- The derivation of the match cuts and tables. Even events.
- The rendered slide images. I read the slide html and the two figures.
- The exact definition behind 3547 on slide 12.

## Choices I made that the request did not fix
- Errors on fractions are binomial. Paired errors use the discordant counts. Fake errors are the spread of the per-event counts over sqrt(2750), with ddof 1 (theirs ddof 0, same to 4 digits).
- A2 objects are joined to the ntuple events by (run, lumi, event).
- One extra control job beyond the request (job check 8).
- No commit, no push, no delete.

## Files
- Code: code/perfile.py, summarize.py, compare.py, pilot.py, cfgdump.py, slidechecks.py, control_cfg.py, control_read.py, raw_output.sh, env.sh
- Tables: out/events.csv, eff_by_region.csv, eff_by_ptbin.csv, eff_paired.csv, fakes_minbias.csv, fakes_paired.csv, jobcheck_perfile.csv, compare_cells.csv
- Per-file tables: /ceph/users/yagil/muhlt/check-fixed-l1/perfile (110 npz). Logs in /ceph/users/yagil/muhlt/check-fixed-l1/logs. Control in /ceph/users/yagil/muhlt/check-fixed-l1/control.

## Commands and raw output
All run after source code/env.sh (CMSSW_20_1_0_pre5, 1 thread, no GPU), with nice 19.

### 4 processes of: python3 perfile.py i 4 (first 2 lines of each log)
```
RelValBsToMuMu_14TeV 00916ac8-620f-4370-8ab7-ce7fa6aae2a3 {'nev': 100, 'nodd': 54, 'nzev': 54, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 246, 'nfixnpz': 246, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 75 347
RelValBsToMuMu_14TeV 0bbc0a64-ddcf-4f04-a787-f61ab6cde008 {'nev': 124, 'nodd': 59, 'nzev': 59, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 224, 'nfixnpz': 224, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 88 311
RelValBsToMuMu_14TeV 01be2cce-a64f-4fb8-b8a8-2afccad24c73 {'nev': 115, 'nodd': 58, 'nzev': 58, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 266, 'nfixnpz': 266, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 85 412
RelValBsToMuMu_14TeV 1016be8b-8f5d-47f5-9754-1112012546cb {'nev': 126, 'nodd': 60, 'nzev': 60, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 264, 'nfixnpz': 264, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 86 422
RelValBsToMuMu_14TeV 04ab7075-1035-46b1-8cc6-9ef4d90d2ec1 {'nev': 135, 'nodd': 72, 'nzev': 72, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 335, 'nfixnpz': 335, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 114 516
RelValBsToMuMu_14TeV 1320d35c-349f-4f51-a18d-7d056a0684f3 {'nev': 103, 'nodd': 55, 'nzev': 55, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 224, 'nfixnpz': 224, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 78 332
RelValBsToMuMu_14TeV 0b990667-3cfc-45b3-a008-50b4614962ff {'nev': 112, 'nodd': 48, 'nzev': 48, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 241, 'nfixnpz': 241, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 76 372
RelValBsToMuMu_14TeV 137ceb36-9620-4e07-aad1-a282555294d4 {'nev': 116, 'nodd': 50, 'nzev': 50, 'same_order': True, 'same_set': True, 'ndup': 0, 'nfixobj': 227, 'nfixnpz': 227, 'nfixbad': 0, 'nfixev_bad': 0, 'fixmaxd': 0.0, 'l3idx_ok': True} 74 299
```

### python3 summarize.py
```

== events.csv
dataset,files,odd_events,true_muons,A1_obj,A2_obj,B0_obj,B1_obj,B2_obj
RelValBsToMuMu_14TeV,45,2542,3720,2819,3709,3905,2594,3243
RelValZMM_14,10,442,649,556,755,765,502,673
RelValMinBias_14TeV,55,2750,2,363,458,667,312,364

== eff_by_region.csv
dataset,region,set,true_muons,found,eff,binom_err
RelValBsToMuMu_14TeV,all,A1,3720,2176,0.58495,0.00808
RelValBsToMuMu_14TeV,all,A2,3720,2927,0.78683,0.00671
RelValBsToMuMu_14TeV,all,B0,3720,3029,0.81425,0.00638
RelValBsToMuMu_14TeV,all,B1,3720,2203,0.59220,0.00806
RelValBsToMuMu_14TeV,all,B2,3720,2810,0.75538,0.00705
RelValBsToMuMu_14TeV,barrel,A1,1377,336,0.24401,0.01157
RelValBsToMuMu_14TeV,barrel,A2,1377,1000,0.72622,0.01202
RelValBsToMuMu_14TeV,barrel,B0,1377,929,0.67466,0.01263
RelValBsToMuMu_14TeV,barrel,B1,1377,320,0.23239,0.01138
RelValBsToMuMu_14TeV,barrel,B2,1377,876,0.63617,0.01296
RelValBsToMuMu_14TeV,overlap,A1,694,421,0.60663,0.01854
RelValBsToMuMu_14TeV,overlap,A2,694,495,0.71326,0.01717
RelValBsToMuMu_14TeV,overlap,B0,694,509,0.73343,0.01678
RelValBsToMuMu_14TeV,overlap,B1,694,409,0.58934,0.01867
RelValBsToMuMu_14TeV,overlap,B2,694,461,0.66427,0.01793
RelValBsToMuMu_14TeV,endcap,A1,1649,1419,0.86052,0.00853
RelValBsToMuMu_14TeV,endcap,A2,1649,1432,0.86841,0.00832
RelValBsToMuMu_14TeV,endcap,B0,1649,1591,0.96483,0.00454
RelValBsToMuMu_14TeV,endcap,B1,1649,1474,0.89388,0.00758
RelValBsToMuMu_14TeV,endcap,B2,1649,1473,0.89327,0.00760
RelValZMM_14,all,A1,649,446,0.68721,0.01820
RelValZMM_14,all,A2,649,620,0.95532,0.00811
RelValZMM_14,all,B0,649,634,0.97689,0.00590
RelValZMM_14,all,B1,649,446,0.68721,0.01820
RelValZMM_14,all,B2,649,612,0.94299,0.00910
RelValZMM_14,barrel,A1,239,76,0.31799,0.03012
RelValZMM_14,barrel,A2,239,227,0.94979,0.01413
RelValZMM_14,barrel,B0,239,231,0.96653,0.01163
RelValZMM_14,barrel,B1,239,77,0.32218,0.03023
RelValZMM_14,barrel,B2,239,223,0.93305,0.01617
RelValZMM_14,overlap,A1,108,80,0.74074,0.04217
RelValZMM_14,overlap,A2,108,102,0.94444,0.02204
RelValZMM_14,overlap,B0,108,102,0.94444,0.02204
RelValZMM_14,overlap,B1,108,79,0.73148,0.04265
RelValZMM_14,overlap,B2,108,99,0.91667,0.02660
RelValZMM_14,endcap,A1,302,290,0.96026,0.01124
RelValZMM_14,endcap,A2,302,291,0.96358,0.01078
RelValZMM_14,endcap,B0,302,301,0.99669,0.00331
RelValZMM_14,endcap,B1,302,290,0.96026,0.01124
RelValZMM_14,endcap,B2,302,290,0.96026,0.01124

== eff_by_ptbin.csv
dataset,ptbin,set,true_muons,found,eff,binom_err
RelValBsToMuMu_14TeV,3-4,A1,1106,423,0.38246,0.01461
RelValBsToMuMu_14TeV,3-4,A2,1106,531,0.48011,0.01502
RelValBsToMuMu_14TeV,3-4,B0,1106,608,0.54973,0.01496
RelValBsToMuMu_14TeV,3-4,B1,1106,467,0.42224,0.01485
RelValBsToMuMu_14TeV,3-4,B2,1106,513,0.46383,0.01500
RelValBsToMuMu_14TeV,4-5,A1,762,490,0.64304,0.01736
RelValBsToMuMu_14TeV,4-5,A2,762,654,0.85827,0.01263
RelValBsToMuMu_14TeV,4-5,B0,762,652,0.85564,0.01273
RelValBsToMuMu_14TeV,4-5,B1,762,476,0.62467,0.01754
RelValBsToMuMu_14TeV,4-5,B2,762,600,0.78740,0.01482
RelValBsToMuMu_14TeV,5-10,A1,1415,988,0.69823,0.01220
RelValBsToMuMu_14TeV,5-10,A2,1415,1329,0.93922,0.00635
RelValBsToMuMu_14TeV,5-10,B0,1415,1346,0.95124,0.00573
RelValBsToMuMu_14TeV,5-10,B1,1415,983,0.69470,0.01224
RelValBsToMuMu_14TeV,5-10,B2,1415,1293,0.91378,0.00746
RelValBsToMuMu_14TeV,>10,A1,437,275,0.62929,0.02310
RelValBsToMuMu_14TeV,>10,A2,437,413,0.94508,0.01090
RelValBsToMuMu_14TeV,>10,B0,437,423,0.96796,0.00842
RelValBsToMuMu_14TeV,>10,B1,437,277,0.63387,0.02305
RelValBsToMuMu_14TeV,>10,B2,437,404,0.92449,0.01264
RelValZMM_14,3-4,A1,4,2,0.50000,0.25000
RelValZMM_14,3-4,A2,4,3,0.75000,0.21651
RelValZMM_14,3-4,B0,4,3,0.75000,0.21651
RelValZMM_14,3-4,B1,4,2,0.50000,0.25000
RelValZMM_14,3-4,B2,4,3,0.75000,0.21651
RelValZMM_14,4-5,A1,1,1,1.00000,0.00000
RelValZMM_14,4-5,A2,1,1,1.00000,0.00000
RelValZMM_14,4-5,B0,1,1,1.00000,0.00000
RelValZMM_14,4-5,B1,1,1,1.00000,0.00000
RelValZMM_14,4-5,B2,1,1,1.00000,0.00000
RelValZMM_14,5-10,A1,10,7,0.70000,0.14491
RelValZMM_14,5-10,A2,10,9,0.90000,0.09487
RelValZMM_14,5-10,B0,10,10,1.00000,0.00000
RelValZMM_14,5-10,B1,10,7,0.70000,0.14491
RelValZMM_14,5-10,B2,10,9,0.90000,0.09487
RelValZMM_14,>10,A1,634,436,0.68770,0.01841
RelValZMM_14,>10,A2,634,607,0.95741,0.00802
RelValZMM_14,>10,B0,634,620,0.97792,0.00584
RelValZMM_14,>10,B1,634,436,0.68770,0.01841
RelValZMM_14,>10,B2,634,599,0.94479,0.00907

== eff_paired.csv
dataset,region,difference,true_muons,both,only_A2,only_other,diff,paired_err,paired_err_by_event
RelValBsToMuMu_14TeV,all,B0 minus A2,3720,2707,220,322,0.02742,0.00624,0.00626
RelValBsToMuMu_14TeV,all,B2 minus A2,3720,2702,225,108,-0.03145,0.00488,0.00492
RelValBsToMuMu_14TeV,all,B1 minus A2,3720,2091,836,112,-0.19462,0.00764,0.00868
RelValBsToMuMu_14TeV,all,A1 minus A2,3720,2166,761,10,-0.20188,0.00669,0.00785
RelValBsToMuMu_14TeV,barrel,B0 minus A2,1377,872,128,57,-0.05156,0.00978,0.00972
RelValBsToMuMu_14TeV,barrel,B2 minus A2,1377,872,128,4,-0.09005,0.00798,0.00815
RelValBsToMuMu_14TeV,barrel,B1 minus A2,1377,313,687,7,-0.49383,0.01374,0.02005
RelValBsToMuMu_14TeV,barrel,A1 minus A2,1377,329,671,7,-0.48221,0.01374,0.01984
RelValBsToMuMu_14TeV,overlap,B0 minus A2,694,439,56,70,0.02017,0.01616,0.01642
RelValBsToMuMu_14TeV,overlap,B2 minus A2,694,439,56,22,-0.04899,0.01259,0.01269
RelValBsToMuMu_14TeV,overlap,B1 minus A2,694,387,108,22,-0.12392,0.01574,0.01650
RelValBsToMuMu_14TeV,overlap,A1 minus A2,694,419,76,2,-0.10663,0.01207,0.01288
RelValBsToMuMu_14TeV,endcap,B0 minus A2,1649,1396,36,195,0.09642,0.00891,0.00906
RelValBsToMuMu_14TeV,endcap,B2 minus A2,1649,1391,41,82,0.02486,0.00670,0.00676
RelValBsToMuMu_14TeV,endcap,B1 minus A2,1649,1391,41,83,0.02547,0.00672,0.00679
RelValBsToMuMu_14TeV,endcap,A1 minus A2,1649,1418,14,1,-0.00788,0.00234,0.00234
RelValBsToMuMu_14TeV,pt 3-4,B0 minus A2,1106,431,100,177,0.06962,0.01490,
RelValBsToMuMu_14TeV,pt 3-4,B2 minus A2,1106,429,102,84,-0.01627,0.01232,
RelValBsToMuMu_14TeV,pt 4-5,B0 minus A2,762,596,58,56,-0.00262,0.01401,
RelValBsToMuMu_14TeV,pt 4-5,B2 minus A2,762,594,60,6,-0.07087,0.01035,
RelValBsToMuMu_14TeV,pt 5-10,B0 minus A2,1415,1277,52,69,0.01201,0.00777,
RelValBsToMuMu_14TeV,pt 5-10,B2 minus A2,1415,1277,52,16,-0.02544,0.00579,
RelValBsToMuMu_14TeV,pt >10,B0 minus A2,437,403,10,20,0.02288,0.01249,
RelValBsToMuMu_14TeV,pt >10,B2 minus A2,437,402,11,2,-0.02059,0.00819,
RelValZMM_14,all,B0 minus A2,649,609,11,25,0.02157,0.00921,0.00866
RelValZMM_14,all,B2 minus A2,649,609,11,3,-0.01233,0.00574,0.00531
RelValZMM_14,all,B1 minus A2,649,444,176,2,-0.26810,0.01766,0.01921
RelValZMM_14,all,A1 minus A2,649,446,174,0,-0.26810,0.01739,0.01921
RelValZMM_14,barrel,B0 minus A2,239,221,6,10,0.01674,0.01670,0.01672
RelValZMM_14,barrel,B2 minus A2,239,221,6,2,-0.01674,0.01178,0.01181
RelValZMM_14,barrel,B1 minus A2,239,76,151,1,-0.62762,0.03183,0.04935
RelValZMM_14,barrel,A1 minus A2,239,76,151,0,-0.63180,0.03120,0.04905
RelValZMM_14,overlap,B0 minus A2,108,98,4,4,0.00000,0.02619,0.02619
RelValZMM_14,overlap,B2 minus A2,108,98,4,1,-0.02778,0.02053,0.02066
RelValZMM_14,overlap,B1 minus A2,108,78,24,1,-0.21296,0.04151,0.04703
RelValZMM_14,overlap,A1 minus A2,108,80,22,0,-0.20370,0.03875,0.04431
RelValZMM_14,endcap,B0 minus A2,302,290,1,11,0.03311,0.01131,0.01136
RelValZMM_14,endcap,B2 minus A2,302,290,1,0,-0.00331,0.00331,0.00331
RelValZMM_14,endcap,B1 minus A2,302,290,1,0,-0.00331,0.00331,0.00331
RelValZMM_14,endcap,A1 minus A2,302,290,1,0,-0.00331,0.00331,0.00331
RelValZMM_14,pt 3-4,B0 minus A2,4,3,0,0,0.00000,0.00000,
RelValZMM_14,pt 3-4,B2 minus A2,4,3,0,0,0.00000,0.00000,
RelValZMM_14,pt 4-5,B0 minus A2,1,1,0,0,0.00000,0.00000,
RelValZMM_14,pt 4-5,B2 minus A2,1,1,0,0,0.00000,0.00000,
RelValZMM_14,pt 5-10,B0 minus A2,10,9,0,1,0.10000,0.09487,
RelValZMM_14,pt 5-10,B2 minus A2,10,9,0,0,0.00000,0.00000,
RelValZMM_14,pt >10,B0 minus A2,634,596,11,24,0.02050,0.00930,
RelValZMM_14,pt >10,B2 minus A2,634,596,11,3,-0.01262,0.00588,

== fakes_minbias.csv
dataset,region,set,odd_events,fakes,real,fakes_per_event,err,real_per_event,err_real,events_with_fake
RelValMinBias_14TeV,all,A1,2750,218,145,0.07927,0.00601,0.05273,0.00444,187
RelValMinBias_14TeV,all,A2,2750,259,199,0.09418,0.00643,0.07236,0.00510,225
RelValMinBias_14TeV,all,B0,2750,410,257,0.14909,0.00743,0.09345,0.00583,376
RelValMinBias_14TeV,all,B1,2750,119,193,0.04327,0.00401,0.07018,0.00508,115
RelValMinBias_14TeV,all,B2,2750,129,235,0.04691,0.00416,0.08545,0.00555,125
RelValMinBias_14TeV,barrel,A1,2750,20,24,0.00727,0.00178,0.00873,0.00177,18
RelValMinBias_14TeV,barrel,A2,2750,43,71,0.01564,0.00248,0.02582,0.00302,41
RelValMinBias_14TeV,barrel,B0,2750,53,66,0.01927,0.00267,0.02400,0.00292,52
RelValMinBias_14TeV,barrel,B1,2750,7,25,0.00255,0.00096,0.00909,0.00181,7
RelValMinBias_14TeV,barrel,B2,2750,17,64,0.00618,0.00149,0.02327,0.00288,17
RelValMinBias_14TeV,overlap,A1,2750,18,31,0.00655,0.00154,0.01127,0.00208,18
RelValMinBias_14TeV,overlap,A2,2750,27,36,0.00982,0.00188,0.01309,0.00217,27
RelValMinBias_14TeV,overlap,B0,2750,22,51,0.00800,0.00170,0.01855,0.00257,22
RelValMinBias_14TeV,overlap,B1,2750,8,39,0.00291,0.00103,0.01418,0.00226,8
RelValMinBias_14TeV,overlap,B2,2750,8,42,0.00291,0.00103,0.01527,0.00234,8
RelValMinBias_14TeV,endcap,A1,2750,180,90,0.06545,0.00540,0.03273,0.00358,157
RelValMinBias_14TeV,endcap,A2,2750,189,92,0.06873,0.00549,0.03345,0.00362,166
RelValMinBias_14TeV,endcap,B0,2750,335,140,0.12182,0.00675,0.05091,0.00438,310
RelValMinBias_14TeV,endcap,B1,2750,104,129,0.03782,0.00378,0.04691,0.00423,100
RelValMinBias_14TeV,endcap,B2,2750,104,129,0.03782,0.00378,0.04691,0.00423,100

== fakes_paired.csv
dataset,region,difference,odd_events,fakes_A2,fakes_other,diff_count,diff_per_event,paired_err
RelValMinBias_14TeV,all,B0 minus A2,2750,259,410,151,0.05491,0.00855
RelValMinBias_14TeV,all,B2 minus A2,2750,259,129,-130,-0.04727,0.00613
RelValMinBias_14TeV,all,B1 minus A2,2750,259,119,-140,-0.05091,0.00620
RelValMinBias_14TeV,all,A1 minus A2,2750,259,218,-41,-0.01491,0.00242
RelValMinBias_14TeV,barrel,B0 minus A2,2750,43,53,10,0.00364,0.00304
RelValMinBias_14TeV,barrel,B2 minus A2,2750,43,17,-26,-0.00945,0.00211
RelValMinBias_14TeV,barrel,B1 minus A2,2750,43,7,-36,-0.01309,0.00234
RelValMinBias_14TeV,barrel,A1 minus A2,2750,43,20,-23,-0.00836,0.00181
RelValMinBias_14TeV,overlap,B0 minus A2,2750,27,22,-5,-0.00182,0.00215
RelValMinBias_14TeV,overlap,B2 minus A2,2750,27,8,-19,-0.00691,0.00166
RelValMinBias_14TeV,overlap,B1 minus A2,2750,27,8,-19,-0.00691,0.00166
RelValMinBias_14TeV,overlap,A1 minus A2,2750,27,18,-9,-0.00327,0.00109
RelValMinBias_14TeV,endcap,B0 minus A2,2750,189,335,146,0.05309,0.00773
RelValMinBias_14TeV,endcap,B2 minus A2,2750,189,104,-85,-0.03091,0.00535
RelValMinBias_14TeV,endcap,B1 minus A2,2750,189,104,-85,-0.03091,0.00535
RelValMinBias_14TeV,endcap,A1 minus A2,2750,189,180,-9,-0.00327,0.00109

job check over 110 files: events 11442 odd 5734 npz events 5734 files same order 110 same set 110 dup 0 l1tkfix objects ntuple 20167 npz fix rows 20167 bad 0 events bad 0 max abs diff 0.0 l3 index ok 110
```

### python3 compare.py (prints only the cells that differ, then the total)
```
cells compared 612 different 0
```

### python3 cfgdump.py 0, then 1, then menu, then cmp
```
modules in path fix0 64 fix1 64 same order True
all process objects fix0 290 fix1 290 same keys True
objects that differ between fix0 and fix1: ['producers_hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered', 'producers_hltL2MuonSeedsFromL1TkMuon', 'producers_hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions', 'producers_hltPhase2L3MuonFilter']
    --- 
    +++ 
    @@ -2 +2 @@
    -    L1TkMu = cms.InputTag("l1tTkMuonsGmt"),
    +    L1TkMu = cms.InputTag("muhltTkMuonsGmtFix","","MURELFIX"),
    --- 
    +++ 
    @@ -7 +7 @@
    -    inputObjects = cms.InputTag("l1tTkMuonsGmt"),
    +    inputObjects = cms.InputTag("muhltTkMuonsGmtFix","","MURELFIX"),
    --- 
    +++ 
    @@ -6 +6 @@
    -        input = cms.InputTag("l1tTkMuonsGmt"),
    +        input = cms.InputTag("muhltTkMuonsGmtFix","","MURELFIX"),
    --- 
    +++ 
    @@ -10 +10 @@
    -    l1TkMuons = cms.InputTag("l1tTkMuonsGmt"),
    +    l1TkMuons = cms.InputTag("muhltTkMuonsGmtFix","","MURELFIX"),
source same True
objects of fix0 that differ from the untouched menu: ['services_MessageLogger', 'psets_options', 'psets_maxEvents']
objects of fix0 not in the untouched menu: ['producers_muhltStubsGmtFix', 'producers_muhltTkMuonsGmtFix', 'outputModules_out']
    --- 
    +++ 
    @@ -5 +5 @@
    -            reportEvery = cms.untracked.int32(1)
    +            reportEvery = cms.untracked.int32(10)
    @@ -87,0 +88 @@
    +    useContext = cms.untracked.bool(True),
    --- 
    +++ 
    @@ -5 +5 @@
    -    accelerators = cms.untracked.vstring('*'),
    +    accelerators = cms.untracked.vstring('cpu'),
    @@ -25 +25 @@
    -    numberOfStreams = cms.untracked.uint32(0),
    +    numberOfStreams = cms.untracked.uint32(1),
    --- 
    +++ 
    @@ -2 +2 @@
    -    input = cms.optional.untracked.int32,
    +    input = cms.untracked.int32(-1),
menu path up to hltPhase2L3Muons: 64 modules, filters left out: ['hltTriggerType', 'hltSingleTkMuon22L1TkMuonFilter']
kept equals job order: True 62
after hltPhase2L3Muons in the menu path (not run): ['hltPhase2L3MuonCandidates', 'hltL3fL1TkSingleMu22L3Filtered24Q', 'hltBunchSpacingProducer', 'hltEcalDetIdToBeRecovered', 'hltEcalMultiFitUncalibRecHit', 'hltEcalRecHit', 'hltEcalDetailedTimeRecHit', 'hltHbhereco', 'hltHoreco', 'hltHfprereco', 'hltHfreco', 'hltParticleFlowRecHitECALUnseeded', 'hltParticleFlowRecHitHBHE', 'hltHGCalUncalibRecHit', 'hltHGCalRecHit', 'hltHgcalLayerClustersEE', 'hltHgcalLayerClustersHSci', 'hltHgcalLayerClustersHSi', 'hltMergeLayerClusters', 'hltFixedGridRhoFastjetAllCaloForEGamma', 'hltParticleFlowClusterHBHE', 'hltParticleFlowClusterHCAL', 'hltParticleFlowRecHitHF', 'hltParticleFlowClusterHF', 'hltParticleFlowClusterECALUncorrectedUnseeded', 'hltParticleFlowClusterECALUnseeded', 'hltParticleFlowSuperClusterECALUnseeded', 'hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000', 'hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000', 'hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00', 'hltL3crIsoL1TkSingleMu22L3f24QL3pfecalIsoFiltered0p41', 'hltL3crIsoL1TkSingleMu22L3f24QL3pfhcalIsoFiltered0p40', 'hltL3crIsoL1TkSingleMu22L3f24QL3pfhgcalIsoFiltered4p70', 'hltTrackerClusterCheck', 'hltPhase2L3MuonPixelTracksAndHighPtTripletTrackingRegions', 'hltPhase2L3MuonPixelTracksSeedLayers', 'hltPhase2L3MuonPixelTracksHitDoublets', 'hltPhase2L3MuonPixelTracksHitQuadruplets', 'hltPhase2L3MuonPixelTracks', 'hltPhase2L3MuonPixelVertices', 'hltPhase2L3MuonInitialStepSeeds', 'hltPhase2L3MuonInitialStepTrackCandid
fix0 objects whose text names l1tTkMuonsGmt: ['producers_hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered', 'producers_hltL2MuonSeedsFromL1TkMuon', 'producers_hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions', 'producers_hltPhase2L3MuonFilter']
fix0 objects whose text names muhltTkMuonsGmtFix: ['outputModules_out']
fix0 objects naming l1tStubsGmt / gmtStubs / muhltStubsGmtFix: ['producers_muhltTkMuonsGmtFix']
fix1 objects whose text names l1tTkMuonsGmt: []
fix1 objects whose text names muhltTkMuonsGmtFix: ['producers_hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered', 'producers_hltL2MuonSeedsFromL1TkMuon', 'producers_hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions', 'producers_hltPhase2L3MuonFilter', 'outputModules_out']
fix1 objects naming l1tStubsGmt / gmtStubs / muhltStubsGmtFix: ['producers_muhltTkMuonsGmtFix']
--- muhltStubsGmtFix
cms.EDProducer("Phase2L1TGMTStubProducer",
    Barrel = cms.PSet(
        coarseEta_1 = cms.vint32(0, 23, 41),
        coarseEta_2 = cms.vint32(0, 20, 36),
        coarseEta_3 = cms.vint32(0, 17, 31),
        coarseEta_4 = cms.vint32(0, 14, 27),
        etaLSB = cms.double(0.024586688),
        eta_1 = cms.vint32(
            -46, -45, -43, -41, -39,
            -37, -35, -30, -28, -26,
            -23, -20, -18, -15, -9,
            -6, -3, -1, 1, 3,
            6, 9, 15, 18, 20,
            23, 26, 28, 30, 35,
            37, 39, 41, 43, 45,
            1503
        ),
        eta_2 = cms.vint32(
            -41, -39, -38, -36, -34,
            -32, -30, -26, -24, -22,
            -20, -18, -15, -13, -8,
            -5, -3, -1, 1, 3,
            5, 8, 13, 15, 18,
            20, 22, 24, 26, 30,
            32, 34, 36, 38, 39,
            1334
        ),
        eta_3 = cms.vint32(
            -35, -34, -32, -31, -29,
            -27, -26, -22, -20, -19,
            -17, -15, -13, -11, -6,
            -4, -2, -1, 1, 2,
            4, 6, 11, 13, 15,
            17, 19, 20, 22, 26,
            27, 29, 31, 32, 34,
            1148
        ),
        maxBX = cms.int32(0),
        minBX = cms.int32(0),
        minPhiQuality = cms.int32(0),
        minThetaQuality = cms.int32(0),
        phiBDivider = cms.int32(1),
        phiLSB = cms.double(2.396845e-05),
        phiOffset = cms.vint32(0, 0, 0, 0),
        verbose = cms.int32(0)
    ),
    Endcap = cms.PSet(
        coord1LSB = cms.double(0.00613281248),
        coord2LSB = cms.double(0.00613281248),
        eta1LSB = cms.double(0.024586688),
        eta2LSB = cms.double(0.024586688),
        etaMatch = cms.double(0.1),
        maxBX = cms.int32(0),
        minBX = cms.int32(0),
        phiMatch = cms.double(0.05),
        verbose = cms.uint32(0)
    ),
    barrelTpsEtaFromZ = cms.bool(True),
    srcCSC = cms.InputTag("simCscTriggerPrimitiveDigis"),
    srcDT = cms.InputTag("dtTriggerPhase2PrimitiveDigis"),
    srcDTPairs = cms.InputTag("dtTriggerPhase2PrimitivePairDigis"),
    srcDTTheta = cms.InputTag("simDtTriggerPrimitiveDigis"),
    srcRPC = cms.InputTag("simMuonRPCDigis"),
    verbose = cms.int32(0)
)

--- muhltTkMuonsGmtFix
cms.EDProducer("Phase2L1TGMTTkMuonProducer",
    isolation = cms.PSet(
        AbsIsoThresholdL = cms.int32(160),
        AbsIsoThresholdM = cms.int32(120),
        AbsIsoThresholdT = cms.int32(80),
        IsodumpForHLS = cms.int32(0),
        RelIsoThresholdL = cms.double(0.1),
        RelIsoThresholdM = cms.double(0.05),
        RelIsoThresholdT = cms.double(0.01),
        verbose = cms.int32(0)
    ),
    minTrackStubs = cms.int32(4),
    muonBXMax = cms.int32(0),
    muonBXMin = cms.int32(0),
    srcStubs = cms.InputTag("muhltStubsGmtFix","tps","MURELFIX"),
    srcTracks = cms.InputTag("l1tTTTracksFromTrackletEmulation","Level1TTTracks"),
    tauto3mu = cms.PSet(

    ),
    trackConverter = cms.PSet(
        verbose = cms.int32(0)
    ),
    trackMatching = cms.PSet(
        verbose = cms.int32(0)
    ),
    verbose = cms.int32(0)
)

gmtStubs default vs fix:
    --- 
    +++ 
    @@ -57,0 +58 @@
    +    barrelTpsEtaFromZ = cms.bool(True),
gmtTkMuons default vs fix:
    --- 
    +++ 
    @@ -15 +15 @@
    -    srcStubs = cms.InputTag("gmtStubs","tps"),
    +    srcStubs = cms.InputTag("muhltStubsGmtFix","tps","MURELFIX"),
menu has l1tStubsGmt / l1tTkMuonsGmt module: {'l1tStubsGmt': False, 'l1tTkMuonsGmt': False}
```

### chain inputs and order
```
path as scheduled equals fix modules + chain: False cms.Schedule(*[ process.muonChain, process.outPath ])

labels read by the chain that are not made in the chain (from the input file, or never used):
   Notused <- ['hltPhase2L3GlbMuon', 'hltPhase2L3MuonsNoID', 'hltPhase2L3OIMuonTrackCutClassifier']
   dt2DSegments <- ['hltDt4DSegments']
   dtTriggerPhase2PrimitiveDigis <- ['muhltStubsGmtFix']
   dtTriggerPhase2PrimitivePairDigis <- ['muhltStubsGmtFix']
   hltESPMeasurementTracker <- ['hltPhase2L3GlbMuon']
   hltESPPhase2StripCPE <- ['hltSiPhase2RecHits']
   hltMe0Segments <- ['hltPhase2L3MuonsNoID']
   l1tTTTracksFromTrackletEmulation <- ['muhltTkMuonsGmtFix']
   listfeds <- ['hltEcalDigis']
   mix <- ['hltSiPhase2Clusters']
   notUsed <- ['hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions']
   rawDataCollector <- ['hltEcalDigis', 'hltHcalDigis', 'hltMuonCSCDigis', 'hltMuonDTDigis']
   simCscTriggerPrimitiveDigis <- ['muhltStubsGmtFix']
   simDtTriggerPrimitiveDigis <- ['muhltStubsGmtFix']
   simHGCalUnsuppressedDigis <- ['hltHgcalDigis']
   simMuonCSCDigis <- ['hltCsc2DRecHits']
   simMuonDTDigis <- ['hltDt1DRecHits']
   simMuonGEMDigis <- ['hltGemRecHits']
   simMuonRPCDigis <- ['hltRpcRecHits', 'muhltStubsGmtFix']
filters named anywhere in chain text: []
```

### production and pilot logs (grep counts over /ceph/users/yagil/muhlt/release-fixed-l1-v1/prod/*/*.log)
```
logs: 110  with RUN START and fixL1=1: 110  with RUN END rc=0: 110
    110 muhlt modules still reading l1tTkMuonsGmt: []
    110 muhlt chain of 62 modules, fixL1 1
    110 muhlt repointed hltIter2Phase2L3FromL1TkMuonPixelSeedsFiltered.L1TkMu
    110 muhlt repointed hltL2MuonSeedsFromL1TkMuon.inputObjects
    110 muhlt repointed hltPhase2L3FromL1TkMuonPixelTracksTrackingRegions.RegionPSet.input
    110 muhlt repointed hltPhase2L3MuonFilter.l1TkMuons
    110 	Exit status: 0
sum events 5734 HLT muons 7647 fixed L1 20167
odd 5734 of 11442
logs with exception, segmentation, fatal or killed: 0
Tue Dec 15 18:16:47 PST 2026 PRODUCTION END ok 110 failed 0
pilot.log and pilot-fix1.log:
pilot.sh: line 8: syntax error near unexpected token `done'
pilot.sh: line 8: `done'
Tue Dec 15 17:43:09 PST 2026 PILOT END
fix0-RelValBsToMuMu_14TeV.log: events 54 HLT muons 91 fixed L1 muons 246 Tue Dec 15 17:40:57 PST 2026 RUN END rc=0 
fix0-RelValMinBias_14TeV.log: events 50 HLT muons 19 fixed L1 muons 125 Tue Dec 15 17:40:53 PST 2026 RUN END rc=0 
fix1-RelValBsToMuMu_14TeV.log: events 54 HLT muons 119 fixed L1 muons 246 Tue Dec 15 17:43:09 PST 2026 RUN END rc=0 
fix1-RelValMinBias_14TeV.log: events 50 HLT muons 19 fixed L1 muons 125 Tue Dec 15 17:43:05 PST 2026 RUN END rc=0 
```

### python3 pilot.py
```
RelValBsToMuMu_14TeV 00916ac8-620f-4370-8ab7-ce7fa6aae2a3 events npz 54 odd ntuple 54 same list True
   fix0 L3 muons: ntuple 91 job 91 events that differ 0 max abs diff in events with equal count 0.0
   pilot fix1 equals production npz: True L3 muons fix1 119 fix0 91
   fix0 job fix array equals fix1 job fix array: True
RelValMinBias_14TeV 001505d3-c952-49ad-821a-d7f30aced04c events npz 50 odd ntuple 50 same list True
   fix0 L3 muons: ntuple 19 job 19 events that differ 0 max abs diff in events with equal count 0.0
   pilot fix1 equals production npz: True L3 muons fix1 19 fix0 19
   fix0 job fix array equals fix1 job fix array: True
RelValBsToMuMu_14TeV barrel L1 tracker muons pt>2: released 1298 fixed 1604 released also in fixed (identical) 510 fixed also in released 510
RelValBsToMuMu_14TeV overlap L1 tracker muons pt>2: released 1206 fixed 1169 released also in fixed (identical) 910 fixed also in released 910
RelValBsToMuMu_14TeV endcap L1 tracker muons pt>2: released 8963 fixed 8243 released also in fixed (identical) 8162 fixed also in released 8162
RelValZMM_14 barrel L1 tracker muons pt>2: released 260 fixed 323 released also in fixed (identical) 94 fixed also in released 94
RelValZMM_14 overlap L1 tracker muons pt>2: released 201 fixed 189 released also in fixed (identical) 129 fixed also in released 129
RelValZMM_14 endcap L1 tracker muons pt>2: released 1551 fixed 1382 released also in fixed (identical) 1369 fixed also in released 1369
RelValMinBias_14TeV barrel L1 tracker muons pt>2: released 398 fixed 454 released also in fixed (identical) 120 fixed also in released 120
RelValMinBias_14TeV overlap L1 tracker muons pt>2: released 404 fixed 531 released also in fixed (identical) 341 fixed also in released 341
RelValMinBias_14TeV endcap L1 tracker muons pt>2: released 6046 fixed 5917 released also in fixed (identical) 5844 fixed also in released 5844
```

### control job (control_cfg.py, 1 thread, 54 events), then python3 control_read.py
```
events 54 events where the remake without the fix equals the stored L1 exactly: 54 | where the remake with the fix equals the stored: 23
stored L1 tracker muons pt>2 in barrel, overlap, endcap: [31, 18, 189]
off L1 tracker muons pt>2 in barrel, overlap, endcap: [31, 18, 189]
on L1 tracker muons pt>2 in barrel, overlap, endcap: [42, 24, 176]
```

### python3 slidechecks.py
```
A1 MinBias objects 363 with |eta|>2.4: 4 of them fakes 0 max |eta| 2.41255259513855
A2 MinBias objects 458 with |eta|>2.4: 4 of them fakes 0 max |eta| 2.41255259513855
B0 MinBias objects 667 with |eta|>2.4: 20 of them fakes 15 max |eta| 2.4720237255096436
B1 MinBias objects 312 with |eta|>2.4: 5 of them fakes 0 max |eta| 2.4100492000579834
B2 MinBias objects 364 with |eta|>2.4: 5 of them fakes 0 max |eta| 2.4100492000579834
('b34', 'even') 440
('b34', 'odd') 402
('b34_2dt', 'even') 211
('b34_2dt', 'odd') 188
('b34_2st', 'even') 211
('b34_2st', 'odd') 188
('l1tk', 'any vertex', 'even', 'by tp index') 393
('l1tk', 'any vertex', 'even', 0.0, 0.05) 392
('l1tk', 'any vertex', 'even', 0.0, 0.1) 396
('l1tk', 'any vertex', 'even', 0.0, 0.2) 402
('l1tk', 'any vertex', 'even', 2.0, 0.05) 392
('l1tk', 'any vertex', 'even', 2.0, 0.1) 396
('l1tk', 'any vertex', 'even', 2.0, 0.2) 402
('l1tk', 'any vertex', 'odd', 'by tp index') 350
('l1tk', 'any vertex', 'odd', 0.0, 0.05) 351
('l1tk', 'any vertex', 'odd', 0.0, 0.1) 352
('l1tk', 'any vertex', 'odd', 0.0, 0.2) 357
('l1tk', 'any vertex', 'odd', 2.0, 0.05) 351
('l1tk', 'any vertex', 'odd', 2.0, 0.1) 352
('l1tk', 'any vertex', 'odd', 2.0, 0.2) 357
('l1tk', 'prompt', 'even', 'by tp index') 392
('l1tk', 'prompt', 'even', 0.0, 0.05) 392
('l1tk', 'prompt', 'even', 0.0, 0.1) 396
('l1tk', 'prompt', 'even', 0.0, 0.2) 401
('l1tk', 'prompt', 'even', 2.0, 0.05) 392
('l1tk', 'prompt', 'even', 2.0, 0.1) 396
('l1tk', 'prompt', 'even', 2.0, 0.2) 401
('l1tk', 'prompt', 'odd', 'by tp index') 350
('l1tk', 'prompt', 'odd', 0.0, 0.05) 351
('l1tk', 'prompt', 'odd', 0.0, 0.1) 352
('l1tk', 'prompt', 'odd', 0.0, 0.2) 357
('l1tk', 'prompt', 'odd', 2.0, 0.05) 351
('l1tk', 'prompt', 'odd', 2.0, 0.1) 352
('l1tk', 'prompt', 'odd', 2.0, 0.2) 357
('l1tkfix', 'any vertex', 'even', 'by tp index') 1050
('l1tkfix', 'any vertex', 'even', 0.0, 0.05) 1050
('l1tkfix', 'any vertex', 'even', 0.0, 0.1) 1053
('l1tkfix', 'any vertex', 'even', 0.0, 0.2) 1063
('l1tkfix', 'any vertex', 'even', 2.0, 0.05) 1050
('l1tkfix', 'any vertex', 'even', 2.0, 0.1) 1053
('l1tkfix', 'any vertex', 'even', 2.0, 0.2) 1063
('l1tkfix', 'any vertex', 'odd', 'by tp index') 1034
('l1tkfix', 'any vertex', 'odd', 0.0, 0.05) 1034
('l1tkfix', 'any vertex', 'odd', 0.0, 0.1) 1037
('l1tkfix', 'any vertex', 'odd', 0.0, 0.2) 1047
('l1tkfix', 'any vertex', 'odd', 2.0, 0.05) 1034
('l1tkfix', 'any vertex', 'odd', 2.0, 0.1) 1037
('l1tkfix', 'any vertex', 'odd', 2.0, 0.2) 1047
('l1tkfix', 'prompt', 'even', 'by tp index') 1050
('l1tkfix', 'prompt', 'even', 0.0, 0.05) 1050
('l1tkfix', 'prompt', 'even', 0.0, 0.1) 1053
('l1tkfix', 'prompt', 'even', 0.0, 0.2) 1061
('l1tkfix', 'prompt', 'even', 2.0, 0.05) 1050
('l1tkfix', 'prompt', 'even', 2.0, 0.1) 1053
('l1tkfix', 'prompt', 'even', 2.0, 0.2) 1061
('l1tkfix', 'prompt', 'odd', 'by tp index') 1033
('l1tkfix', 'prompt', 'odd', 0.0, 0.05) 1034
('l1tkfix', 'prompt', 'odd', 0.0, 0.1) 1036
('l1tkfix', 'prompt', 'odd', 0.0, 0.2) 1045
('l1tkfix', 'prompt', 'odd', 2.0, 0.05) 1034
('l1tkfix', 'prompt', 'odd', 2.0, 0.1) 1036
('l1tkfix', 'prompt', 'odd', 2.0, 0.2) 1045
('n', 'any vertex', 'even') 1811
('n', 'any vertex', 'odd') 1764
('n', 'prompt', 'even') 1798
('n', 'prompt', 'odd') 1751
```
