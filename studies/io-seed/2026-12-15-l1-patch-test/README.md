# L1 tracker-muon patch test on the 20 studied events (15 Dec 2026). Candidate, NOT CHECKED

Asked by A. Yagil, 14 Dec 18:37 PT, "yes run the patch test". It follows the misses study
(studies/io-seed/2026-12-14-l1-fix-misses). Each change is applied alone on top of the fixed L1, then all three together.
Every number here is [M], candidate and not checked by an independent recomputation.

## Variants (plain names used in tables and plot)
- released L1. Barrel tps stub eta = DT theta z and k digis.
- fixed L1. Barrel tps stub eta1 from z and the station radius, eta2 from the slope k (barrelTpsEtaFromZ, stub-test-v2 patch). The reference for every delta.
- fixed L1 + coord2 scale (c1). Barrel tps stub coord2 = offline bend (phiBend x 0.49e-3 rad) in the unit of the propagated coord2, 2 pi/1024 rad. Released coord2 is phiBend/256, about 20 times smaller than the propagated value.
- fixed L1 + ties keep first (c2). In the cleaning, two different premuons of equal quality are handled like identical ones. The first (lower index) keeps its stubs, the later one loses the shared layers. Released, both lose the shared layers, so both can vanish.
  I chose "keep first" because it is what the same code already does for identical premuons ("only the first duplicate survives", TPSAlgorithm.cc cleanAll). The other option, "keep both" (`>=` in cleanMuon for every pair), is not run.
- fixed L1 + k unwrap (c3). The DT theta slope k is taken from the int k() of the theta digi, before the ap_int<16> cast that wraps it at |k| = 1. Only offline_eta2 changes, which the fixed L1 turns into the tps stub eta2.
- fixed L1 + all three (c4).

## Code lines changed (area /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch, a fresh copy beside the stub-test area)
Every new switch defaults to the released behaviour. Diff in code/patches/c1c2c3_flags_on_top_of_fixed.diff, the fixed-L1 patch in code/patches/b_fixed_stub_eta_from_stubtest_v2.diff.
- c1, plugins/Phase2L1TGMTStubProducer.cc. Member at line 56, read at 71, convertToHybrid lines 109-112 and 119 (coord2 = lround(offline_coord2 / (2 pi/1024)) in place of coord2/256), fillDescriptions line 186 (barrelTpsCoord2PropScale, default false).
- c2, src/TPSAlgorithm.cc. Constructor line 7 (untracked trackMatching.keepFirstOnTie, default false), cleanAll lines 84-86 (`equality = (muons_equal || tie) && i < j`, tie = same quality). Member in interface/TPSAlgorithm.h line 83.
- c3, src/L1TPhase2GMTBarrelStubProcessor.cc. Constructors lines 10 and 28 (Barrel.unwrapThetaK, default false), buildStubwithZandkSlope lines 151-152 (kPhys from the int k). Member in the header line 49. Description in the stub producer line 204.
- Build `scram b -j 4` at nice 19, out/build.log, no warning or error.

## Events and jobs
- BsToMuMu. The 20 events of the misses study (9 with the lost muons, 11 with the miss2st muons), same input lists.
- MinBias. The first 20 events of RelValMinBias_14TeV file 001505d3-c952-49ad-821a-d7f30aced04c (stub-test-v2 file f1).
- One cmsRun job per group runs all six variants on the same events (code/rerun_variants_cfg.py). 3 jobs, 1 thread each, about 1.5 GB each, 1 minute.
- EDM outputs in /ceph/users/yagil/muhlt/l1test/out-patch/{lost,miss,minbias}/. cmsRun logs in out/.

## Validation (out/validate.log), all OK
- BsToMuMu. Released, fixed and stored tk muons and the released and fixed tps stubs equal, event by event and row by row, the earlier (a), (b) and stored dumps of the misses study (89 released, 81 fixed and 89 stored tk muons, 263 stubs per variant).
- MinBias. The same against stub-test-v2 MinBias-f1-100, first 20 events (39 / 41 / 39 tk muons, 149 stubs).
- Found flags of the released and fixed L1 recomputed here equal the signal-samples study for all 70 BsToMuMu truth muons of the 20 events, differing 0.
- Each switch changes only what it should (out/check_stub_changes.log). c1 changes coord2 of 82 of 412 tps stubs and nothing else, median new/old 23 (10% 21, 90% 33). c3 changes eta2 and offline_eta2 of 9 stubs, all in etaRegion +-2, and each new k is the old k plus or minus 2. c2 changes no stub.

## Definitions
- Truth = probe v13 ntuple tracking-particle muons (tp_). Prompt = production radius < 1 cm. Barrel = |eta| < 0.83.
- Found = an L1 tracker muon (phEta, phPhi) within dR < 0.025 of the truth direction (as the signal-samples study).
- Unmatched = an L1 tracker muon with no truth muon of any pT and eta within dR < 0.025. Region by |phEta|, barrel < 0.83, overlap 0.83-1.24, endcap above. In MinBias this includes real muons from decays in flight if they are not tps, so it is a count of tk muons with no truth muon, not a count of fakes.
- Same tk muon in two variants = same event, hwPt, hwEta, hwPhi.

## Results [M, candidate, NOT CHECKED]
These events were picked because the fixed L1 misses a muon in them. Found fractions here are not efficiencies. They show whether a change recovers the studied misses and whether it loses anything the fixed L1 finds.

Found prompt BsToMuMu muons, k/n (tables/found.csv). Deltas vs fixed L1, gained and lost muon by muon.

| selection | released | fixed | + coord2 scale | + ties keep first | + k unwrap | + all three |
|---|---|---|---|---|---|---|
| barrel 3 < pT <= 5 GeV | 5/18 | 2/18 | 5/18 (+3, gained 3, lost 0) | 4/18 (+2, 2, 0) | 2/18 (0) | 5/18 (+3, 3, 0) |
| barrel, all pT | 9/31 | 7/31 | 11/31 (+4, 4, 0) | 9/31 (+2, 2, 0) | 7/31 (0) | 11/31 (+4, 4, 0) |
| all eta, all pT | 18/45 | 13/45 | 19/45 (+6, 6, 0) | 15/45 (+2, 2, 0) | 13/45 (0) | 19/45 (+6, 6, 0) |

Studied muons (tables/studied_muons_found.csv). Lost group 10, released finds all.
fixed 0/10, + coord2 scale 3/10, + ties keep first 0/10, + k unwrap 0/10, + all three 3/10.
Miss2st group 13 (2 of them also in the lost group). released 2/13, fixed 0/13, + coord2 scale 3/13, + ties keep first 2/13, + k unwrap 0/13, + all three 3/13.

Unmatched L1 tracker muons (tables/unmatched.csv), 20 events each.

| sample | released | fixed | + coord2 scale | + ties keep first | + k unwrap | + all three |
|---|---|---|---|---|---|---|
| BsToMuMu, all | 71 | 68 | 66 (-2) | 76 (+8) | 69 (+1) | 74 (+6) |
| BsToMuMu barrel / overlap / endcap | 7/5/59 | 12/8/48 | 11/7/48 | 13/9/54 | 12/9/48 | 12/8/54 |
| MinBias, all | 39 | 41 | 41 (0) | 43 (+2) | 41 (0) | 43 (+2) |
| MinBias barrel / overlap / endcap | 1/0/38 | 2/1/38 | 2/1/38 | 2/1/40 | 2/1/38 | 2/1/40 |

What changed muon by muon (tables/truth_muon_changes.csv, tables/tkmu_changes_vs_fixed.csv, causes from the misses study)
- + coord2 scale gains 6 truth muons and loses none. 268666 and 180306 (the two cleaning ties), 180671 itp1, 174720 itp1, 26698 itp1 and 251701 (cleaning lost to a higher quality premuon). With the bend on the right scale the own track now has the higher quality. In 3 of the 4 higher-quality cases the old winner had no truth muon within 0.05, and the tie partners had none either. 251701 comes back as a 1-station tk muon next to the real 9 GeV muon that won before.
  Unmatched change -2 net. 3 unmatched tk muons gone (121708, 174720, 180671, the last two were the old cleaning winners), 1 new unmatched (166484, barrel, 4.36 GeV, 2 stations), and 26698's old winner drops from 3 stations to 1.
- + ties keep first gains exactly the two tie cases (268666, 180306) and loses none. It adds 8 unmatched tk muons in BsToMuMu (6 endcap, 1 overlap, 1 barrel) and 2 in MinBias (endcap). 7 of the 8 are 1-station tk muons of output quality 1 at 2.0-3.0 GeV. Most likely they lost their only stub in a tie in the fixed L1 (not checked in the verbose log).
- + k unwrap changes no found muon. It adds 1 unmatched tk muon (268178, overlap, 2.36 GeV). Only 9 stubs change in these events, none on a studied muon.
- + all three is c1 plus c2. Found 19/45 like c1, unmatched +6 in BsToMuMu and +2 in MinBias, from c2.
- No change touches the coord1-window misses (166484, 103403, 268178, 250803, 251788, 252842), the no-stub cases, or the muon without an L1 track.

## Is 20 events enough? (counts)
- Gains with no loss are paired counts. + coord2 scale 6 gained, 0 lost over 45 prompt muons, two-sided sign test p = 0.03. In the barrel 3-5 GeV bin 3 vs 0, p = 0.25. + ties keep first 2 vs 0, p = 0.5.
- The events were chosen for misses, so they can show recoveries but say little about losses. Only 13 prompt muons found by the fixed L1 are in them (none lost by any change).
- Unmatched. + ties keep first adds 8 of 68 in BsToMuMu, all one way (sign p = 0.008), and 2 of 41 in MinBias. + coord2 scale -2 and + k unwrap +1 are within what a few tk muons can do. MinBias 20 events has 41 unmatched tk muons and only 3 in the barrel, which cannot show a barrel fake change.
- To tell the gain and the fake cost, run the same six variants on unselected events, e.g. the stub-test-v2 BsToMuMu f1/f2 (200 events) and MinBias f1 (100 events). Not done.

## Odd things
- c1 also raises the quality of tk muons that were already found (250803 1 to 3, 252842 7 to 15). Output qualities shift, which matters if a quality cut is used downstream.
- c1 coord2 values reach -125 to 90 units (old range a few units). The propagated coord2 and the sigma window were built for this scale, but the delta still saturates at 31, so large-bend stubs still fail coord2 where the window is narrow.
- c3. After the unwrap 6 of the 9 changed stubs still have eta2 more than 3 units from eta1. The slope k of a segment is a coarse eta measure even without the wrap.
- c3 also changes offline_eta2 of the kmtf barrel stubs of the same module (shared stub builder). The hardware k and eta are unchanged, so KMTF is not affected, but Phase2L1TGMTFwdMuonTranslator reads offline_eta2 of stubs. Not rerun here.
- c2. The added tk muons are mostly endcap 1-station ones, so premuons of equal quality sharing a stub seem common there. The released rule throws all of them away, which works as a fake suppression.

## Not done
- No unselected sample, so no efficiency or fake rate per variant with useful counts.
- "keep both" ties (the other c2 option) not run.
- No independent recomputation of the numbers (offer to A. Yagil, to be launched only on his word).
- GMT output qualities and downstream (tk muon isolation, displaced) not looked at.

## Files
- code/rerun_variants_cfg.py, run_job.sh, launch.sh (cmsRun, detached, nice 19), run_py.sh (python env, log).
- code/dump_variants.py (EDM to CSV), validate.py, analyze.py (tables and plot), check_stub_changes.py.
- code/patches/*.diff.
- out/<job>/<job>_{tkmu,stubs}.csv (dumps), out/*.log.
- tables/found.csv, studied_muons_found.csv, studied_muons_per_variant.csv, unmatched.csv, truth_muon_changes.csv, tkmu_changes_vs_fixed.csv, truth_muons_all.csv, tkmu_all.csv, analyze_log.txt.
- plots/found_prompt_barrel_pt_per_variant.{png,pdf}. NOT CHECKED.

# Part 2. Unselected run (14 Dec 18:50 PT, same request) [M, candidate, NOT CHECKED]
The same six variants on the stub-test-v2 inputs. That is the first 100 events of BsToMuMu f1 (00916ac8) and f2 (01be2cce), and of MinBias f1 (001505d3).
3 jobs, 1 thread, about 1.6 GB each (code/run_job_unsel.sh, launch_unsel.sh). EDM in /ceph/users/yagil/muhlt/l1test/out-patch/unselected/<tag>/.
Dumps and logs in out-unselected/, tables in tables-unselected/, plot plots/found_prompt_barrel_pt_per_variant_unselected.{png,pdf}.
Code code/validate_unsel.py and analyze_unsel.py, with the same definitions as Part 1. Region for truth by |tp_eta|, for tk muons by |phEta|.

## Validation (out-unselected/validate.log), all OK
- Released, fixed and stored tk muons and released and fixed tps stubs equal the stub-test-v2 dumps, event by event and row by row, for all 300 events. That is 469/469/465 tk muons in f1, 450/450/417 in f2 and 254/254/253 in MinBias, with 1614, 1429 and 970 stubs.
- Released and fixed found flags equal the signal-samples study for all 739 BsToMuMu truth muons, differing 0.

## Found prompt BsToMuMu muons, 200 events (tables-unselected/found.csv)
Cell = k/n, then gained and lost vs fixed L1 and the two-sided sign-test p.

| barrel, truth pT | released | fixed | + coord2 scale | + ties keep first | + k unwrap | + all three |
|---|---|---|---|---|---|---|
| 2-3 | 0/39 | 0/39 | 0/39 | 0/39 | 0/39 | 0/39 |
| 3-4 | 0/22 | 4/22 | 8/22 (+4 -0, p 0.12) | 6/22 (+2 -0, p 0.5) | 5/22 (+1 -0, p 1) | 8/22 (+4 -0, p 0.12) |
| 4-5 | 5/19 | 18/19 | 18/19 | 18/19 | 18/19 | 18/19 |
| 5-10 | 13/40 | 39/40 | 39/40 | 39/40 | 39/40 | 39/40 |
| above 10 | 4/14 | 12/14 | 12/14 | 12/14 | 12/14 | 12/14 |
| all pT | 22/145 | 73/145 | 77/145 (+4 -0) | 75/145 (+2 -0) | 74/145 (+1 -0) | 77/145 (+4 -0) |

| all pT | released | fixed | + coord2 scale | + ties keep first | + k unwrap | + all three |
|---|---|---|---|---|---|---|
| overlap | 40/66 | 43/66 | 45/66 (+2 -0) | 43/66 | 43/66 | 45/66 (+2 -0) |
| endcap | 162/186 | 162/186 | 162/186 | 163/186 (+1 -0) | 162/186 | 163/186 (+1 -0) |
| all \|eta\|<2.4, 3-5 GeV | 77/128 | 95/128 | 100/128 (+5 -0, p 0.06) | 97/128 (+2 -0) | 96/128 (+1 -0) | 100/128 (+5 -0, p 0.06) |
| all \|eta\|<2.4 | 224/397 | 278/397 | 284/397 (+6 -0, p 0.03) | 281/397 (+3 -0, p 0.25) | 279/397 (+1 -0) | 285/397 (+7 -0, p 0.016) |

No variant loses a single muon that the fixed L1 finds, in any region or pT bin.

Gained muons (tables-unselected/truth_muon_changes.csv)
- + coord2 scale gains 6. These are 268666, 180306 and 180671 itp1, which are also among the 20 selected events of Part 1, and 3 new ones: 179026 itp1 (barrel 3.7 GeV), 265984 (overlap 7.2 GeV) and 268134 (overlap 4.8 GeV).
- + ties keep first gains 3. These are 268666 and 180306 (the same tie cases as in Part 1) and 179689 itp1 (endcap 6.3 GeV).
- + k unwrap gains 1, 179026 itp1, which + coord2 scale also gains.
- + all three gains 7, the union of these.
- 3 of the 4 barrel 3-4 GeV gains of + coord2 scale come from events that are also in Part 1, so Parts 1 and 2 are not independent.

## Unmatched L1 tracker muons (tables-unselected/unmatched.csv)
Count, then the change vs fixed L1, and new / gone tk muons paired with the fixed L1 with the sign-test p.

| sample | released | fixed | + coord2 scale | + ties keep first | + k unwrap | + all three |
|---|---|---|---|---|---|---|
| BsToMuMu 200 ev, all | 693 | 602 | 600 (-2, 1 new / 3 gone) | 625 (+23, 23 / 0, p 2e-7) | 600 (-2, 2 / 4) | 618 (+16, 23 / 7, p 0.005) |
| barrel | 77 | 51 | 49 | 56 (+5) | 50 | 51 (0, 5 / 5) |
| overlap | 52 | 44 | 44 | 47 (+3) | 43 | 44 |
| endcap | 556 | 501 | 501 | 516 (+15) | 501 | 517 (+16) |
| MinBias 100 ev, all | 254 | 253 | 254 (+1, 1 / 0) | 271 (+18, 18 / 0, p 8e-6) | 253 (0) | 271 (+18, 18 / 0) |
| barrel | 11 | 12 | 12 | 12 | 12 | 12 |
| overlap | 8 | 12 | 12 | 14 (+2) | 12 | 14 (+2) |
| endcap | 230 | 224 | 225 (+1) | 239 (+15) | 224 | 239 (+15) |

Per event, MinBias unmatched goes from 2.53 (fixed) to 2.71 with ties keep first (+7%). With coord2 scale it is 2.54, and with k unwrap 2.53.
Unmatched tk muons above 5 GeV L1 pT do not change in any variant (BsToMuMu 27, MinBias 13).

## Reading (candidate)
- + coord2 scale. 6 gained and 0 lost (p 0.03 over all prompt muons). Unmatched -2 in BsToMuMu and +1 in MinBias. It is the only change that gains muons with no visible fake cost at this size.
  In barrel 3-4 GeV it moves the fixed L1 from 4/22 to 8/22. That is 4 muons, p 0.12 alone.
- + ties keep first. 3 gained, but unmatched +23 in BsToMuMu and +18 in MinBias (all new, none gone), mostly in the endcap. The fake cost is clear. The released rule of dropping tied premuons works as an endcap fake filter.
- + k unwrap. 1 gained, unmatched -2 and 0. No measurable effect here.
- + all three equals coord2 scale plus the ties cost.
- Counts are small. 22 barrel 3-4 GeV muons and 100 MinBias events. A gain of 4 muons and a fake change of 1 or 2 cannot be told apart from zero at the 5% level. The ties cost is the exception.

## Not done (Part 2)
- No larger sample. Running on all copied BsToMuMu and MinBias files would need his go if above 10 jobs.
- The keep-both ties option and the downstream quality effects of coord2 scale were not studied.
- No independent recomputation (to be offered).

# Part 4. Two tweaks on top of fixed L1 + coord2 scale (15 Dec 2026, A. Yagil 09:18 "do all") [M, candidate, NOT CHECKED]
Question: do a wider barrel coord2 window or "keep both" on equal-quality ties keep the coord2 gains without the 14 muons that
coord2 scale (c1) loses (studies/io-seed/2026-12-15-coord2-losses), and at what fake cost?

## Variants (one job per sample, same events, all paired)
- fix, c1: as part 3 (references).
- c1w: c1 + barrel coord2 window cap doubled. The cap is SIGMAMAX = ~ap_uint<BITSSIGMACOORD>(0) = 15 (interface/TPSAlgorithm.h 36),
  applied in TPSAlgorithm::propagate (`if (s2k >= SIGMAMAX) out.sigma_coord2 = SIGMAMAX;`, src/TPSAlgorithm.cc 402-403 before the
  change). With trackMatching.barrelCoord2SigmaCap2x the barrel cap is 2*SIGMAMAX = 30 (sigma_coord2 one bit wider to hold it).
  The resolution formula below the cap and the endcap are unchanged.
- c1b: c1 + keep both on equal quality in cleanAll (trackMatching.keepBothOnTie: an equal-quality pair is compared with >=, so
  neither loses the shared stubs). clean() and cleanNeighbor() are unchanged. cleanAll is where the 14 losses happen.
- c1wb: both.
Patch code/patches/part4_c1w_c1b_on_top_of_c1c2c3.diff (both switches default false = released). Build out/build log
/ceph/users/yagil/muhlt/l1test/build-part4.log, no error. Config code/rerun_part4_cfg.py, dumper code/dump_part4.py,
job code/run_part4.sh (2 jobs, 1 thread, files one after the other), validation code/validate_part4.py, analysis
code/analyze_part4.py (copy of analyze_all.py with the reference as 4th argument). Same definitions as part 3.
Outputs /ceph/users/yagil/muhlt/l1test/out-patch/part4/<sample>/, logs .../part4/logs/.

## Validation (tables-part4/validate_*.log), OK
- fix and c1 tracker muons and tps stubs equal the part-3 dumps row by row in all 45 BsToMuMu and 55 MinBias files
  (BsToMuMu 22408 / 22460 tracker muons, 77797 stubs; MinBias 14442 / 14466, 49507). fix found flags equal the signal-samples
  study for 17752 of 17752 BsToMuMu truth muons.
- Same caveat as part 3: events with no stub and no tracker muon are missing from the event lists (1 BsToMuMu event with 2 muons).

## Found prompt BsToMuMu muons, pT > 2, 5087 events (tables-part4/vs_c1/found.csv). k/n, gained/lost vs c1, sign p
| region | fix | c1 | c1w | c1b | c1wb |
|---|---|---|---|---|---|
| barrel | 2083/3547 | 2138/3547 | 2139 (+6 -5, p 1) | 2158 (+20 -0, p 2e-6) | 2160 (+26 -4, p 6e-5) |
| barrel 3-5 GeV | 764/1401 | 807/1401 | 808 (+6 -5) | 816 (+9 -0, p 0.004) | 818 (+15 -4, p 0.02) |
| overlap | 1114/1697 | 1139/1697 | 1140 (+2 -1) | 1155 (+16 -0, p 3e-5) | 1156 (+18 -1) |
| endcap | 3720/4109 | 3720/4109 | 3720 (0) | 3773 (+53 -0, p 2e-16) | 3773 (+53 -0) |
| all | 6917/9353 | 6997/9353 | 6999 (+8 -6, p 0.79) | 7086 (+89 -0, p 3e-27) | 7089 (+97 -5, p 4e-23) |

The 14 muons c1 loses (tables-part4/vs_c1/part3_c1_losses_per_variant.csv): c1w recovers 1 (36339), c1b 2 (the two tie cases
232546 and 230140), c1wb 3. The 11 class-A losses (a higher-quality premuon wins) are recovered by neither tweak.

## Unmatched L1 tracker muons (tables-part4/vs_c1/unmatched.csv), vs c1 (new / gone, sign p)
| sample | c1 | c1w | c1b | c1wb |
|---|---|---|---|---|
| BsToMuMu all | 15395 | 15399 (27 / 23, p 0.67) | 17236 (1821 / 13) | 17225 (1831 / 34) |
| BsToMuMu barrel | 1134 | 1129 (12 / 17) | 1328 (189 / 1) | 1319 (195 / 16) |
| MinBias all | 14459 | 14466 (25 / 18, p 0.36) | 16121 (1626 / 2) | 16112 (1635 / 20) |
| MinBias barrel | 871 | 870 (7 / 8) | 997 (118 / 0) | 989 (118 / 8) |

## Meaning
- Doubling the barrel coord2 window changes nothing measurable: +8 -6 muons, unmatched +4 and +7. It recovers 1 of the 14.
- Keep both on ties gains 89 muons and loses none, half of them in the endcap. It costs about 12% more unmatched tracker muons
  in both BsToMuMu (+1841) and MinBias (+1662), 20 times the muons it gains. It recovers only the 2 tie cases of the 14.
- Neither tweak removes the 11 losses where a different, higher-quality premuon wins the cleaning. Those are the price of the
  coord2 quality term as it is.
- Plot plots/found_prompt_barrel_pt_per_variant_part4.{png,pdf}. NOT CHECKED.
