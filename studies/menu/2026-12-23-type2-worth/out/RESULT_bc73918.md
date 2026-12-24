# Are the type-2 muons with a failed global fit worth saving. Counts from stored outputs, 23 Dec 2026. NOT CHECKED

Made by code/ext_t2worth.py and code/ana_t2worth.py from t2worth_bc73918_r2_t2muons.csv and t2worth_bc73918_r2_genprompt.csv. Every number is [M] from these two files.

Question (A. Yagil, 23 Dec 18:29 PT): "first check if they are worth savibg". They are the type-2 muons of our menu whose global fit fails.
Nothing was run except FWLite on stored outputs. No conclusion is drawn here beyond the counts.

## The two sets of outputs, never added together
- Set A: /ceph/users/yagil/hltmenu/muint-2026-12-23/muint-c8ad906, the master's integration test of the menu. Build demo-dev (pre5 + 52259), menu code c8ad906, type 2 on, MuhltGlobalFit V7 with calo compatibility and isolation filled. 7 files: RelValZMM 2, RelValTTbar 3, QCD mu-enriched 50-80 and 80-120 one each (300 events each). PU200, D128. These are the files of dump_t2.py.
- Set B: /ceph/users/yagil/muhlt/menu-v1-52259/type2-pf-2b2558c-zmm15-fixL1-1, the type-2 PF test of 22 Dec. Build menu-v1-52259 (pre5 + 52259), code 2b2558c, pfprobe_cfg.py with fixL1=1 chamberSearch=1 outlierChi2=25 type2=1, MuhltGlobalFit V5. 15 RelValZMM files. Two of them are the ZMM files of set A: for those 163 events set A is used and set B is skipped.
- Set B is not the same menu configuration. On the 163 shared events (out/overlap_A_vs_B_bc73918.txt) set B has no muon at all for 22 of the 227 generator prompt muons that set A has (21 with a fit in A, most of them 12 to 20 GeV, and 1 of the 2 prompt failed type-2 muons of A, event 12921). So set B counts are a lower bound for the menu of set A. Why set B has fewer muons was not looked at.
- Not used: /ceph/users/yagil/muhlt/menu-v1-type2-pre5 (bs25, check8, check-type2). Plain pre5, BsToMuMu and MinBias, no muhltGlobalMuons stored, so no fit status. No W to mu nu sample exists in any stored output with type 2 on.

## Definitions
- Type-2 muon: an entry of muhltL3Muons whose value in the product muhltL3Muons:type is 2.
- Failed global fit: the muhltGlobalMuons entry with the same inner track (same track key, as dump_t2.py) is missing or has isGlobalMuon false. In these files every failed type-2 muon has an entry, with isStandAloneMuon false and isGlobalMuon false. So failed = no standalone fit = no global fit, the 26 of dump_t2.py.
- Generator muon: status 1, pT > 1 GeV. Match: nearest in dR, dR < 0.1 (ext_b1.py lines 77, 94-95).
- Class (ext_b1.py lines 48-59): prompt if the first-mother chain through muons and taus reaches a W or Z (so W or Z to tau to mu counts as prompt). Otherwise non-prompt b, c or light by the heaviest hadron among the ancestors (light includes pion and kaon decays in flight). No generator muon within 0.1: pileup if the track vz is more than 0.1 cm from the generator vertex, hadron if a generator charged hadron is within 0.05, else other (lines 96-98).
- Direction used for the match: the muon's p4. For all 50 type-2 muons of set A it equals the tracker track (checked, column trk_eq_mu). No standalone or segment direction is stored for a failed type-2 muon: the L3 muon has no outer track and the fit made none. Only the segments' local positions are stored. So the two matches asked for are one and the same here. In set B the tracker tracks are not stored and the muon p4 is used.
- Generator prompt muon status: every muhltL3Muons muon within dR < 0.1 is taken. Found with a global fit if any of them has isGlobalMuon. Only as a failed type-2 muon if none has a fit and at least one is a failed type 2. Only as a failed muon of type 1 or 4 if none has a fit and none is type 2.

## Inputs

| sample and set | files | events | muhltL3Muons muons | with global fit | type 2 | type 2 with failed fit |
|---|---|---|---|---|---|---|
| ZMM, set A | 2 | 163 | 265 | 261 | 4 | 3 |
| ZMM, set B (13 other files) | 9 | 1125 | 1761 | 1745 | 9 | 4 |
| TTbar, set A | 3 | 300 | 268 | 254 | 10 | 4 |
| QCD mu-enriched 50-80, set A | 1 | 300 | 367 | 353 | 15 | 6 |
| QCD mu-enriched 80-120, set A | 1 | 300 | 374 | 344 | 21 | 13 |

- SKIPPED in set B (events already in set A): 163
- global-fit entries found at a different index than the L3 muon: 0

## Generator prompt muons, |eta| < 2.4 and pT > 24 GeV

Fractions of the first column, with the Clopper-Pearson 68% interval in %.

| sample and set | N generator prompt muons | found with a global fit | only as a failed type-2 muon | only as a failed muon of type 1 or 4 | not found | hltPhase2L3Muons muon of the same job within 0.1 (this is not the release reference job) |
|---|---|---|---|---|---|---|
| ZMM, set A | 177 | 175 (98.9%, 97.4 to 99.6) | 2 (1.1%, 0.4 to 2.6) | 0 (0.0%, 0.0 to 1.0) | 0 (0.0%, 0.0 to 1.0) | 168 (94.9%, 92.7 to 96.6) |
| ZMM, set B (13 other files) | 1373 | 1350 (98.3%, 97.9 to 98.7) | 0 (0.0%, 0.0 to 0.1) | 2 (0.1%, 0.1 to 0.3) | 21 (1.5%, 1.2 to 1.9) | 1320 (97.1%, 96.6 to 97.6) |
| TTbar, set A | 60 | 58 (96.7%, 92.4 to 98.8) | 1 (1.7%, 0.3 to 5.4) | 0 (0.0%, 0.0 to 3.0) | 1 (1.7%, 0.3 to 5.4) | 56 (93.3%, 88.4 to 96.5) |
| QCD mu-enriched 50-80, set A | 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | not stored |
| QCD mu-enriched 80-120, set A | 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | not stored |

Generator prompt muons found only as a failed type-2 muon:

- TTbar, set A tt_013c3a1c 1:29:2828 generator pT 27.0 eta 0.04, via tau 0, our muon pT 26.875
- ZMM, set A zmm_1245615f 1:130:12921 generator pT 27.1 eta 0.55, via tau 0, our muon pT 26.953
- ZMM, set A zmm_1245615f 1:130:12992 generator pT 39.5 eta -0.74, via tau 0, our muon pT 40.061

## Generator prompt muons, |eta| < 2.4 and pT > 8 GeV

Fractions of the first column, with the Clopper-Pearson 68% interval in %.

| sample and set | N generator prompt muons | found with a global fit | only as a failed type-2 muon | only as a failed muon of type 1 or 4 | not found | hltPhase2L3Muons muon of the same job within 0.1 (this is not the release reference job) |
|---|---|---|---|---|---|---|
| ZMM, set A | 227 | 225 (99.1%, 98.0 to 99.7) | 2 (0.9%, 0.3 to 2.0) | 0 (0.0%, 0.0 to 0.8) | 0 (0.0%, 0.0 to 0.8) | 216 (95.2%, 93.3 to 96.6) |
| ZMM, set B (13 other files) | 1632 | 1529 (93.7%, 93.0 to 94.3) | 0 (0.0%, 0.0 to 0.1) | 2 (0.1%, 0.0 to 0.3) | 101 (6.2%, 5.6 to 6.8) | 1496 (97.1%, 96.7 to 97.6) |
| TTbar, set A | 71 | 69 (97.2%, 93.6 to 99.0) | 1 (1.4%, 0.2 to 4.6) | 0 (0.0%, 0.0 to 2.6) | 1 (1.4%, 0.2 to 4.6) | 67 (94.4%, 90.1 to 97.0) |
| QCD mu-enriched 50-80, set A | 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | not stored |
| QCD mu-enriched 80-120, set A | 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | not stored |

Generator prompt muons found only as a failed type-2 muon:

- TTbar, set A tt_013c3a1c 1:29:2828 generator pT 27.0 eta 0.04, via tau 0, our muon pT 26.875
- ZMM, set A zmm_1245615f 1:130:12921 generator pT 27.1 eta 0.55, via tau 0, our muon pT 26.953
- ZMM, set A zmm_1245615f 1:130:12992 generator pT 39.5 eta -0.74, via tau 0, our muon pT 40.061

## Type-2 muons with a failed global fit, by generator class

Class from the muon's direction (the tracker track's, see definitions). Fractions of the first column, Clopper-Pearson 68% interval in %.

| sample and set | N failed type 2 | prompt | non-prompt b | non-prompt c | non-prompt light | no generator muon | of the failed, no standalone fit either | type 2 with a fit (for reference) |
|---|---|---|---|---|---|---|---|---|
| ZMM, set A | 3 | 2 (66.7%, 25.2 to 94.4) | 0 (0.0%, 0.0 to 45.9) | 0 (0.0%, 0.0 to 45.9) | 0 (0.0%, 0.0 to 45.9) | 1 (33.3%, 5.6 to 74.8) | 3 | 1 |
| ZMM, set B (13 other files) | 4 | 0 (0.0%, 0.0 to 36.9) | 0 (0.0%, 0.0 to 36.9) | 0 (0.0%, 0.0 to 36.9) | 0 (0.0%, 0.0 to 36.9) | 4 (100.0%, 63.1 to 100.0) | 4 | 5 |
| TTbar, set A | 4 | 1 (25.0%, 4.2 to 61.8) | 1 (25.0%, 4.2 to 61.8) | 0 (0.0%, 0.0 to 36.9) | 0 (0.0%, 0.0 to 36.9) | 2 (50.0%, 18.5 to 81.5) | 4 | 6 |
| QCD mu-enriched 50-80, set A | 6 | 0 (0.0%, 0.0 to 26.4) | 0 (0.0%, 0.0 to 26.4) | 0 (0.0%, 0.0 to 26.4) | 3 (50.0%, 24.3 to 75.7) | 3 (50.0%, 24.3 to 75.7) | 6 | 9 |
| QCD mu-enriched 80-120, set A | 13 | 0 (0.0%, 0.0 to 13.2) | 1 (7.7%, 1.3 to 23.2) | 0 (0.0%, 0.0 to 13.2) | 9 (69.2%, 51.5 to 83.3) | 3 (23.1%, 10.8 to 40.5) | 13 | 8 |

Every failed type-2 muon (all classes have fewer than 20 per sample unless the table above says otherwise):

| sample | event | pT | eta | class | generator muon pT, dR | class from the tracker track | standalone direction stored | no-generator-muon kind | standalone fit |
|---|---|---|---|---|---|---|---|---|---|
| A qcd50_0326ba84 | 1:7:287377 | 10.5 | -0.27 | light | 7.4, 0.004 | light | no |  | no |
| A qcd50_0326ba84 | 1:7:288689 | 19.3 | -0.80 | light | 8.5, 0.027 | light | no |  | no |
| A qcd50_0326ba84 | 1:7:290819 | 5.4 | 0.11 | nogen | none within 0.1 (nearest light at 1.76) | nogen | no | pileup | no |
| A qcd50_0326ba84 | 1:7:291853 | 4.5 | 1.45 | nogen | none within 0.1 (nearest light at 0.16) | nogen | no | hadron | no |
| A qcd50_0326ba84 | 1:7:292233 | 10.6 | 0.09 | light | 5.3, 0.051 | light | no |  | no |
| A qcd50_0326ba84 | 1:7:296406 | 5.5 | 0.02 | nogen | none within 0.1 (nearest c at 2.22) | nogen | no | pileup | no |
| A qcd80_04b9fb46 | 1:13:308967 | 9.8 | -0.04 | light | 6.3, 0.003 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:309038 | 7.5 | 1.30 | light | 5.2, 0.005 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:309291 | 10.6 | -0.59 | light | 7.4, 0.030 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:311155 | 16.7 | -1.78 | b | 2.1, 0.085 | b | no |  | no |
| A qcd80_04b9fb46 | 1:13:311184 | 7.1 | -0.80 | light | 5.3, 0.006 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:315188 | 10.5 | -0.39 | light | 6.8, 0.034 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:315310 | 11.9 | -0.08 | light | 8.3, 0.003 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:315361 | 6.7 | 1.06 | light | 5.1, 0.006 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:315523 | 10.4 | -1.08 | light | 7.5, 0.004 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:315516 | 4.2 | -0.39 | nogen | none within 0.1 (nearest light at 1.05) | nogen | no | hadron | no |
| A qcd80_04b9fb46 | 1:13:315910 | 9.8 | 1.26 | light | 7.4, 0.004 | light | no |  | no |
| A qcd80_04b9fb46 | 1:13:316316 | 5.9 | -0.58 | nogen | none within 0.1 (nearest light at 1.05) | nogen | no | pileup | no |
| A qcd80_04b9fb46 | 1:13:316489 | 3.5 | -0.46 | nogen | none within 0.1 (nearest b at 0.45) | nogen | no | pileup | no |
| A tt_013c3a1c | 1:29:2828 | 26.9 | 0.04 | prompt | 27.0, 0.000 | prompt | no |  | no |
| A tt_07fe1bbd | 1:66:6524 | 6.2 | -0.99 | nogen | none within 0.1 (nearest none at 99.00) | nogen | no | pileup | no |
| A tt_07fe1bbd | 1:66:6546 | 6.9 | 0.17 | nogen | none within 0.1 (nearest c at 0.58) | nogen | no | hadron | no |
| A tt_07fe1bbd | 1:66:6566 | 20.6 | 0.14 | b | 20.5, 0.000 | b | no |  | no |
| A zmm_1245615f | 1:130:12921 | 27.0 | 0.55 | prompt | 27.1, 0.000 | prompt | no |  | no |
| A zmm_1245615f | 1:130:12966 | 6.2 | -0.39 | nogen | none within 0.1 (nearest prompt at 2.40) | nogen | no | pileup | no |
| A zmm_1245615f | 1:130:12992 | 40.1 | -0.74 | prompt | 39.5, 0.000 | prompt | no |  | no |
| B zmm15_job5 | 1:42:4108 | 7.2 | -1.41 | nogen | none within 0.1 (nearest prompt at 2.27) | track not stored | no | pileup | no |
| B zmm15_job5 | 1:77:7654 | 5.5 | 0.38 | nogen | none within 0.1 (nearest prompt at 2.12) | track not stored | no | pileup | no |
| B zmm15_job7 | 1:48:4734 | 12.0 | -0.27 | nogen | none within 0.1 (nearest prompt at 2.39) | track not stored | no | pileup | no |
| B zmm15_job7 | 1:48:4739 | 6.9 | -0.46 | nogen | none within 0.1 (nearest prompt at 1.79) | track not stored | no | hadron | no |

Failed type-2 muons whose class differs between the muon direction, the tracker track and the standalone direction (where stored): 0.

## Events needed

A fraction is known to 30% relative with about 11 counts (1/sqrt(11) = 0.30). Events needed = 11 / (counts per event seen).

| sample and set | events | prompt found only as failed type 2 (pT > 8) | events for 11 such muons | failed type 2 that are prompt | events for 11 |
|---|---|---|---|---|---|
| ZMM, set A | 163 | 2 | 896 | 2 | 896 |
| ZMM, set B (13 other files) | 1125 | 0 | more than 6726 (0 seen, upper edge of the 68% interval 1.84 per 1125 events) | 0 | more than 6726 (0 seen, upper edge of the 68% interval 1.84 per 1125 events) |
| TTbar, set A | 300 | 1 | 3300 | 1 | 3300 |
| QCD mu-enriched 50-80, set A | 300 | 0 | more than 1793 (0 seen, upper edge of the 68% interval 1.84 per 300 events) | 0 | more than 1793 (0 seen, upper edge of the 68% interval 1.84 per 300 events) |
| QCD mu-enriched 80-120, set A | 300 | 0 | more than 1793 (0 seen, upper edge of the 68% interval 1.84 per 300 events) | 0 | more than 1793 (0 seen, upper edge of the 68% interval 1.84 per 300 events) |

## What the counts say and do not say
- Set A, 763 events: 26 failed type-2 muons, 3 prompt, 14 non-prompt (2 b, 12 light), 9 with no generator muon. The 3 prompt ones are found by nothing else of ours.
- The counts of prompt muons are tiny (2 in ZMM, 1 in TTbar, 0 in QCD). The fractions are not measured to better than a factor of a few.
- ZMM in set A (2 of 177 above 24 GeV, both in one file, lumi block 130) and ZMM in set B (0 of 1373 in 13 other files) do not agree well, also after allowing that set B found only 1 of the 2 on the shared events. In the configuration of set B all 15 files together have 1 such muon in 1288 events.
- No W sample, and no ZMM beyond these files, exists in the configuration of set A.

## Choices that can change a count, for him to strike
1. Failed fit = isGlobalMuon false in muhltGlobalMuons (here the same as no standalone fit).
2. Generator match dR < 0.1, nearest, no pT requirement (ext_b1.py). Several failed type-2 muons called light have 1.3 to 2.3 times the generator muon pT (all 12 of set A).
3. Generator muons: status 1, pT > 1 GeV. Prompt includes W or Z to tau to mu (8 of the 1930 prompt muons above 8 GeV).
4. Acceptance |eta| < 2.4 with pT > 24 GeV or pT > 8 GeV, on generator quantities.
5. A generator prompt muon counts as found with a global fit when any muon of ours within 0.1 has one, of any type and any pT.
6. Set A and set B kept apart. Set A used for the 163 shared events.
7. Events needed are for 11 counts (30% relative), scaled from the counts seen, which are themselves 0 to 2.
8. All events used, no odd/even split (nothing is tuned).
9. QCD samples are muon-enriched (generator muon pT > 5 GeV), 300 events each. Their rates are not those of plain QCD.

