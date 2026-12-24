# Independent check of muon-default-test-plan-v2.md

The plan was written by a Fable agent (claude-fable-5-2), 23 Dec 2026 18:34 PT. A separate Fable agent (claude-fable-5-2) checked it at 18:37 PT. Its findings are given below as it wrote them. The "verified, agree" part is shortened by the coordinating session, keeping every point.

Abbreviations of the checker: H = ~/csa28/hltmenu, C1 = /ceph/users/yagil/hltmenu, X = H/out/muon-default-design-2026-12-23.

## Check 1, 18:37 PT, on the plan as first written (292 lines)

### Findings, most serious first

1. ERROR. Line 173, gate 0. "The ours-stored-L1 dump differs from ours only in the L1 tracker muon input tags." False. With HM_FIXL1=1 the dump also holds two extra modules and an extra path. `grep -n GmtFix X/dump_cand-v1.py` gives `36620 process.muhltStubsGmtFix`, `36687 process.muhltTkMuonsGmtFix`, `82150 process.muhltFixL1 = cms.Path(process.muhltStubsGmtFix+process.muhltTkMuonsGmtFix)`. The gate as written fails on a correct config. Fix: known answer = the 6 repointed tags printed by the fix ("repointed 6 : l1tGTProducer.GMTTkMuons ... muhltL3Muons.l1TkMuons", C1/zee-hgg-s7-allcoll-2026-12-23-v1/zee/cmsrun.log line 2) plus the two clone modules and the path muhltFixL1, nothing else.

2. ERROR. Lines 75, 82 to 88, IsoMu20 + tau muon leg treated as a single-muon path with an L1 factor. Its seed is the cross seed hltPuppiTauTkMuon4218L1TkFilter (HLTP2GTDoubleObjectFilter, X/dump_cand-v1.py:74923), which needs an L1 tau of 42 GeV. On Z and W events "L1 efficiency given acceptance" then measures the tau requirement, and the muon filter runs only in events where that seed passed. The factors for this row are not a muon measurement. Fix: either move the muon leg to "not covered" (section 10), or define its denominator as muons in events where the cross seed passed and say the count will be small.

3. ERROR. Lines 89 to 95 and table 1. Double-muon paths have no "total, counted directly" (k_dir is defined for single paths only), and "the per-leg efficiency, with the other leg matched" cannot be coded without asking (which leg, which filter, which denominator). Also not said: whether the L1 DZ filter hltDoubleMuon7DZ1p0, which sits after hltDoubleTkMuon157L1TkMuonFilter in both double paths (dump_cand-v1.py:82138), counts as L1 or as HLT. Fix: define k_dir for events, define the per-leg line or drop it, name the step of the DZ filter.

4. WEAK. Lines 85 to 88, 126 to 132, conditioning differs between the sides. "HLT efficiency given L1" has the corrected-L1 population as denominator in ours and the stored-L1 population in the release, so the two HLT columns of table 1 are not like for like. Only table 4 (Z to mumu, ours-stored-L1) is. Fix: say this under table 1, and state that no L1-or-HLT attribution is read from table 1.

5. WEAK. A free known answer is missing. Release and ours-stored-L1 read the same stored L1 and the same seed filters, so k_L1 and the seed objects must be identical muon by muon on the 1288 Z events. Add it as a gate in step 3. Without it the "HLT part" of table 4 rests on an unchecked assumption.

6. WEAK. Line 220, memory. "16-thread jobs at 7.6 to 12.9 GB" disagrees with the files it names. `grep "Maximum resident" C1/paths-v1/*/time_all.txt`: A_minbias 5.9 GB, S7_zpmm 13.9 GB (13907900 kB). "8-thread 5.1 to 9.9" also misses S7_qcdem_170to300 at 10.07 GB. With 13.9 GB, 8 jobs take about 111 GB, not 104. The conclusion (pilot fixes the number of jobs) stands.

7. WEAK. Lines 216 to 219, wall time. The lower bound of 7 thread-seconds per event is the best case (8 threads). The 16-thread stored runs give 15 (A_ttbar 31:37 for 2000) and 17 (A_zmm 23:15 for 1288). "32 threads free" does not hold now: at 18:37 PT 11 yagil cmsRun were running (zee, hgg, gun at 8 threads, 8 single-thread jobs), load 45, 68 GB resident for all yagil processes. The plan should say the test queues behind these or wait for his priority call.

8. WEAK. Lines 32, 221, output 630 GB. Arithmetic agrees (23552 x 26.8 MB = 631 GB). But 26.8 MB comes from 20 events of Z to ee in S7, not said in the plan, and no smaller option is offered. About 122 GB of it is the pilot, the ours-stored-L1 job and the two dropped-modules jobs (4476 events), whose gates need only decisions, trigger summary, PF candidates and L1 objects. The biggest kept items are digis and SoA copies (hltHgcalDigis EE 3.9 MB, pixel rec hits SoA 3.1 MB, pixel digis SoA 2.4 MB, top of eventsize.txt), while step 7 needs hltGeneralTracks only (0.93 MB). His rule "keeo all colelctions is true always" covers the default. A choice 15 should offer (a) all as planned, (b) slim content for the 3 check jobs, with (a) recommended only if he wants the rule without exception.

9. WEAK. Line 25 and 28. Only the efficiency pass rule is named as removed. v1's fake rule (3) and MET rule (4) are gone too without a word. Choice 9 covers goals in general, so it is put to him, but the removal list should name all three. The removal itself is sound under his 07:07 words.

10. WEAK. Step 7 (lines 189 to 192) tunes the Mu17_Mu8 isolation on the test data and reads efficiency from the same events. The half-and-half rule (derive on one half, test on the other) is not stated there. Line 261 says "tested afterwards" without saying on what.

11. WEAK. Fakes, table 5. Release and ours sit at different signal efficiency, so their fake fractions are not a like-for-like pair. Add one line that each fake number is read beside the efficiency of the same path and no ratio is quoted.

12. WEAK. Line 75. "L1 objects stored by the seed filter in the trigger summary" cites labels that are TriggerFilterObjectWithRefs products of the filter (eventsize.txt: triggerTriggerFilterObjectWithRefs_hltSingleTkMuon22L1TkMuonFilter__HLTX), a different product from hltTriggerSummaryAOD. Name one. Both are kept (saveTags True at dump_cand-v1.py:71948).

13. WEAK. Line 79. The eta flaw is given as the reason for the row "seed passed, no L1 muon within 0.3". The record says the flawed stubs leave no L1 tracker muon at all (muhlt STATE.md:293, "23 of 25 have no stored L1 within deta 0.1"), so that row mostly counts events fired by the other muon. The row is sound and properly put to him (choice 4). Its stated reason is [I] and should be labelled so.

14. WORDING or label. Line 225, "[D 22 Dec 06:57 PT]". H/STATE.md:1035 sits after the 00:28 and 05:43 entries of the morning, so it is 23 Dec. Line 291, "Only the 18:14 words are in a state file" is out of date: H/STATE.md:1168 and 1172 hold the 17:53 and 18:14 words, muhlt STATE.md holds 18:24 to 18:32. Line 29, v1 did not name C1/paths-fixl1-v1 as the known answer in words, it said "corrected L1 from the pset, as the stored release runs". The reading is fair, label it [I]. That folder has no A_ttbar.

15. WEAK. "Release as released" rests on gate 2, reproduction of C1/paths-v1/A_*, which itself ran in demo-dev (branch hltmenu-muhlt c41440d6626) on a config check only (check_release_menu-v1.txt, 507 modules, 0 different parameters). The plan lists the area head as a difference. It should say that the C++ of the area against the clean release is not tested by this gate.

### Verified, agree (shortened)
- The stored-L1 release known answer is C1/paths-v1/A_* (HM_FIXL1 not set there, set in paths-fixl1-v1/run_job.sh:14).
- pset_paths_fixl1.py:6 asserts HM_FIXL1 == "1", so a new job configuration is needed.
- 26.8 MB per event for the kept products (sum of the eventsize.txt rows of the Z to ee pilot), against v1's 11 MB.
- 23 jobs, 9538 events per side, 23552 in all, 1.4 to 10.2 hours as arithmetic (see findings 6 and 7).
- The 32-thread cap (H/STATE.md:715 and 1126).
- Event counts of the stored runs, file counts, the eta ranges and plateau values, the prompt-muon chain, the L1 match settings, the four HLT_TC paths, the sample list.
- His words at 17:53, 18:14, 18:24, 18:27, 18:28, 18:32 and the earlier ones are quoted exactly as relayed and as in the two STATE files.
- Single-muon factors multiply to the direct total. Acceptance is generator only and common to both sides.
- Fairness: same events, same area, same threads, release kept as released, differences listed, release column in every table, no headline, no expected result, no physics pass number.
- Gates in sound order, pilot before the run, his go asked after the pilot numbers. Choices 1 to 14 each have options and a recommendation. Missing as choices: the output content (finding 8) and the cross-seed muon leg (finding 2).
- Writing: no semicolon, no "rather than", "instead of" or "X, not Y".

### Cannot verify
The remote muon-enriched files and their 20_0_0_patch2 origin. Whether hltGeneralTracks is made in every release event, and the vertex label of muhltIso040. The 17:53 to 18:32 words beyond the STATE files.

### Verdict
Not ready for him yet. Findings 1, 2 and 3 are needed before the plan can be coded or gated, 4 and 5 before table 1 and table 4 can be read safely. The rest are one-line corrections. No expected result and no silent physics decision found. After these fixes it is ready, with the pilot as the next step on his word.

## Check 2, 18:42 PT, on the revision (319 lines), shortened by the coordinating session, every point kept

Findings 2 to 15 resolved. Finding 1 partly: gate 0 named the two clone modules, the path and the six tags, but the schedule also names the path (dump line 82242), so the gate would still fail on a correct config.

New material:
- L1 step. Facts agree (Mu37_Mu27 has only hltDoubleMuon7DZ1p0 as its L1 filter, dump 82135, Mu17_Mu8 has both). "Every filter before HLTRawToDigiSequence" also covers hltTriggerType inside HLTBeginSequence, say "after HLTBeginSequence". Choice 16 option (b) is no real option for Mu37_Mu27.
- Gate 3d is sound and in the right order.
- L1 objects from hltTriggerSummaryAOD agree (saveTags True), labelled [I], checked by gate 1a.
- The 18:33 [D] is quoted exactly and not overread. Types 1 and 2 on, type 3 absent agree with the dump. Type 4: hltmenu STATE.md:765 says "the menu code had types 1 and 4 only", add it, and let the pilot answer whether a type-4 muon reaches a path filter.
- Choices 14 to 16 have options and a recommendation, 17 is the go. Choice 13 has a recommendation and no options.
- Small slips: "the path's L1 seed filter" for the fakes and the table 1 row should be "the last filter of the L1 step". A stale label line. "six muon paths" where four get factors. Two repeated lines. 630 GB given twice.
- No expected result, no new physics decision, his quotes exact.

Verdict of check 2: ready for him after the schedule entry in gate 0 and the type-4 sentence. The rest are one-line wording corrections.

## After check 2, 18:43 PT

The writer made all seven edits (schedule entry, type-4 sentence and pilot question P1, L1 step wording, choice 16 note, "last filter of the L1 step", the stale and repeated lines, options for choice 13). These last edits were confirmed by grep by the coordinating session and were not re-read by the checker.
