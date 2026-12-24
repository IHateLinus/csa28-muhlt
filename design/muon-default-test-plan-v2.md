# Muon default menu, test plan v2, 23 Dec 2026

Written 18:34 PT, 23 Dec 2026 (clock read), by a Fable helper of the muhlt session (Claude Fable 5.2).
Revised 18:41 PT (clock read) after the independent check in muon-default-test-plan-v2-checks.md (15 findings, all taken) and his 18:33 PT words. Second revision 18:43 PT (clock read), 7 last edits from the checker's second reading.
A plan only. Nothing was built, run or submitted. No event file was opened. Nothing is committed.
It replaces section 6 of the master's design, ~/csa28/hltmenu/design/muon-default-design-fable-2026-12-23-v1.md, called "v1" below.
Labels. [M] measured, with file and line. [I] inferred. [P] proposal. [D] his decision, with his words and time.
Short names.
- H = ~/csa28/hltmenu. C1 = /ceph/users/yagil/hltmenu.
- X = H/out/muon-default-design-2026-12-23 (the master's config dumps).
- eta note = H/design/path-eta-ranges-2026-12-23-v1.md.
- Release = the release menu, MENU=release, H/switch/base_switch.py as it is, with the L1 tracker muons stored in the input file.
- Ours = the candidate of v1 section 1 with the 7-line isolation hook, corrected L1 tracker muons on (HM_FIXL1=1).
- Ours-stored-L1 = the same config with HM_FIXL1 unset, so it reads the stored L1 tracker muons.
- L1 tracker muon = the L1 muon object built from an L1 track and muon stubs. The six muon paths start from it.
Muon types in the tested menu. Prompt types only [D 18:33 PT, "yes, flip now with the prompt types."].
- Type 1, an L1 tracker muon matched to an HLT tracker track. Always on in the module MuhltPromptMuons (muhltL3Muons, X/dump_cand-v1.py:36596).
- Type 2, the recovery pass from L1 standalone muons. On, type2 = True (X/dump_cand-v1.py:36615).
- Type 3, displaced muons. Absent. The module has no such parameter (dump lines 36596-36617) and v1 section 4 says "Not in the code".
- Type 4, muons with no L1 (kept for offline comparison, H/STATE.md:765). The same line says "the menu code had types 1 and 4 only", so type 4 is in the module. Whether it is filled in this config is not known. The dump shows no switch for it.
- Question P1 for the pilot. Does muhltL3Muons hold type-4 muons, and can one reach a path filter? It is answered from the stored per-muon type (muhltL3Muons "type") and the objects of the path filters.

## 1. Target and claim
Target. Measure, on the same events and against the generator, the acceptance, the L1 efficiency, the HLT efficiency and the fakes of the muon paths in our menu and in the release menu, before the muon defaults are flipped.
Four paths get the efficiency factors (IsoMu24, Mu50, Mu37_Mu27, Mu17_Mu8). TriMu and IsoMu20 + tau get accepted events only (section 10). All six get fakes.
The claim it must allow. "For path P on sample S, our menu accepts k of N generator muons in acceptance, with this interval, and the release accepts k' of the same N. Of the difference on Z to mumu, this part is L1 and this part is HLT."
Link to his goal. "switch all muon paths to ours" (11:18 PT) and "measure absoluet eff and not just rely on release eff" (07:07 PT, H/STATE.md:1038).

## 2. What changed from v1
1. The IsoMu24 path keeps its HGCAL modules. Only the hook is added. [D 17:53 PT, "keeping them is cleaner"]. The tested config is X/dump_cand-v1.py. The lean variant (X/dump_cand2-v1.py) is dropped.
2. Our menu runs the corrected L1, locked. The release runs with the stored L1. [D 18:14 PT, "flaw fixed of course and locked on our menu. release is relase"]. v1 ran the corrected L1 on both sides.
3. One extra Z to mumu job, ours-stored-L1, splits the difference into an L1 part and an HLT part [P of the master, under the same 18:14 words].
4. Absolute numbers against the generator on both sides. [D 18:24 PT, "I want to also see absolute nmbets"]. Three rules of v1 that judged ours against the release are removed, see point 7. They are rule 2 (efficiency, candidate minus release above minus 1 point), rule 3 (fakes, candidate accepts no more than the release) and rule 4 (MET resolution no worse than the release). Rule 1 (technical) and rule 5 (alarms) stay.
5. Acceptance, L1 efficiency and HLT efficiency are separate factors, each with N, k and an interval. [D 18:27 PT, "seperating eff from acceptans"].
6. The reference is the release menu rerun on the same events with all collections kept. [D 18:28 PT, "yes, rerun the release with all collections"].
7. The release decides nothing. It is a reference column. [D 07:07 PT, H/STATE.md:1038]. So no physics pass or fail number is in this plan. The gates are technical. The verdict on the numbers is his.
8. The known answer for the release changes. v1 said "corrected L1 from the pset, as the stored release runs", which I read as the 22 Dec runs with HM_FIXL1=1 [I for the reading, M H/paths-fixl1-v1/run_job.sh:14 for the setting]. A release run with the stored L1 must reproduce the earlier run C1/paths-v1/A_* (HM_FIXL1 unset [M H/paths-v1/run_job.sh:10-13]).
9. Fakes are counted per QCD generator jet, by origin, with the L1 step and the HLT step apart. v1 counted accepted events only. Those counts stay as a second table.
10. A pilot of 2 jobs comes first and carries the equality check. v1 had one equality job on our side only.
11. Output size. "Keep every product of our process" measured 26.8 MB per event on 20 Z to ee events in the stored S7 menu [M, sum of the HLTX rows of C1/zee-hgg-s7-allcoll-2026-12-23-v1/pilot20/zee/eventsize.txt]. v1 used 11 MB per event (NOT CHECKED). The total grows from 210 GB to about 630 GB [I].
12. Mu17_Mu8 keeps muhltIso040 at 0.4 in this test. [D 18:32 PT, "yes, keep 0.4 for the test. we stay loose and tune on data."]. v1 had this as its open choice 2. The tuning is a later step outside the gates (section 6, step 7).
13. Type-2 muons stay as they are in this test. v1 had this as its open choice 1. A separate python-only check of the type-2 muons that lose their fit is running on his words of 18:28 to 18:31 PT ("can we have our own fit for these and save them? if they are real WRT gen", "first check if they are worth savibg", "we add them to same collection w a type flag. same format as other fit"). This plan does not wait for it.
14. The default flips now with the prompt muon types. Displaced muons are not waited for. [D 18:33 PT, "yes, flip now with the prompt types."]. v1 had this as its open choice 3. A separate displaced-muon design is being written by the master on his 18:34 PT words ("launch a fable agent with the instructions and let it present us a design"), H/design/displaced-muon-design-fable-2026-12-23-v1.md.

## 3. Everything that differs between the two sides
The comparison measures our whole chain against the release. It isolates no single change.
- L1 tracker muons. Corrected in ours, stored in the release.
- Muon reconstruction. muhlt chain with type 2 on, against today's L3 chain.
- Isolation. R03 track sum over pT below 0.1 in the IsoMu paths of ours and muhltIso040 at 0.4 in Mu17_Mu8. The release has its own ECAL, HCAL, HGCAL and track isolation.
- PF reads our global-fit muons in ours.
- Non-muon switches on in ours and off in the release, the vertex switch, emSplit, R2, the fast e/gamma digis (on by default in MENU=switch, H/switch/menu_switch_cfg.py:70-71), the four TC paths.
- The 39 unread modules of today's L3 chain are off the paths in ours.
The ours-stored-L1 job changes one thing against ours, the L1 tracker muons. Against the release it changes everything else in this list.

## 4. Definitions
Each line is coded as written. Lines marked [P] are choices for him (section 11).

### 4.1 Generator prompt muon
- A generator particle with abs(pdgId) 13 and status 1.
- Its first-mother chain, followed through muons and taus only, reaches a W or a Z (H/muint-2026-12-23/dump.py:27-35) [P, inherited].
- In the Z' sample the chain may also end on the Z' (pdgId 32) [P, new]. Without this line the Z' sample has no prompt muon under the definition above [I].
- Every other status-1 generator muon is "non-prompt".

### 4.2 Acceptance, per path
Acceptance is generator only. It is the same number for both menus.
The eta limit is the tighter of the L1 seed limit and the last HLT filter limit [D 11:42 PT, "each path its own range", H/STATE.md:1085].
The plateau pT is the path threshold plus 10 GeV on generator pT, per leg [P, inherited from v1 section 6]. The turn-on against generator pT is shown beside every number.

| path | abs(eta) below | source line in the eta note | plateau pT, GeV [P] |
|---|---|---|---|
| IsoMu24 | 2.4 | 43 | 34 |
| Mu50 | 2.4 | 31 | 60 |
| Mu37_Mu27 | 2.4 both legs | 44 | 47 and 37 |
| Mu17_Mu8 (with isolation and DZ) | 2.4 both legs | 45 | 27 and 18 |
| TriMu_10_5_5_DZ | 2.4 all legs | 38 | 20, 15, 15 |
| IsoMu20 + tau, muon leg (no efficiency here, see below) | 2.1 | 29 | 30 |

- The eta note is a config read of S7 as stored and is not checked. In all six rows the limit comes from the L1 seed, which is the same in both menus.
- Whether the new muhlt filters of Mu50, TriMu and IsoMu20 carry an eta cut is not known. Step 0 reads it from X/dump_cand-v1.py.
- The muon leg of IsoMu20 + tau sits behind a cross seed, hltPuppiTauTkMuon4218L1TkFilter (X/dump_cand-v1.py:74923, path at 82147), which also asks for an L1 tau. Its muon filters run only in events where that seed passed. On Z and W events an "L1 efficiency" of this leg would measure the tau requirement. So no efficiency factor is given for it here [P, choice 14]. Its accepted events are counted in table 6.
- Regions. Barrel abs(eta) below 1.5, endcap 1.5 to the path limit [P, the split of the muhlt isolation study]. Every table is given for all, barrel and endcap.

### 4.3 Matching
- dR is the distance in eta and phi, sqrt(deta^2 + dphi^2), with directions at the vertex.
- The L1 step of a path is every filter that stands after HLTBeginSequence and before HLTRawToDigiSequence in the path [P, choice 16]. HLTBeginSequence itself holds hltTriggerType (X/dump_cand-v1.py:81883), which is no part of the L1 step. For IsoMu24 and Mu50 that is hltSingleTkMuon22L1TkMuonFilter. For Mu37_Mu27 it is hltDoubleMuon7DZ1p0. For Mu17_Mu8 it is hltDoubleTkMuon157L1TkMuonFilter and then hltDoubleMuon7DZ1p0 (X/dump_cand-v1.py:82132-82141). hltDoubleMuon7DZ1p0 reads the L1 algorithm pDoubleTkMuon15_7 and asks the two L1 muons to lie within 1.0 cm in z (dump lines 71869-71880). It works on L1 objects only, so it counts as L1.
- Generator to L1. The L1 objects are those of the last filter of the L1 step, read from hltTriggerSummaryAOD of our process. These filters have saveTags True (dump lines 71869-71880 and 71937-71950), so their objects are in the summary [I]. Gate 1a checks it. A generator muon is L1 matched when that filter passed and one of its muon objects lies within dR 0.3 [P, inherited from H/design/path-tests-mu-fable-2026-12-23-v1.md section 2 point 5]. No pT condition, the seed applied its own.
- Generator to HLT. The HLT objects are those of the path's last muon filter in hltTriggerSummaryAOD of our process. A generator muon is HLT matched when that filter passed and one of its objects lies within dR 0.1 [P, inherited from v1]. No pT condition.
- One object serves one generator muon. With two candidates the nearer pair is taken first.
- The release and ours use their own last filter labels. The labels are read from the two config dumps and written into the output table.
- "Last filter of the L1 step passed and no L1 object within 0.3" is counted in its own row and is never folded into another number. It holds muons in events that another muon fired. The stored L1 has a barrel flaw that leaves some muons with no L1 tracker muon nearby (muhlt STATE.md:293, NOT CHECKED), so this row may differ between the menus [I].

### 4.4 Units and factors
Single-muon paths (IsoMu24, Mu50). The unit is one generator prompt muon.
- N_gen = all generator prompt muons of the sample.
- Acceptance = N_acc / N_gen, with N_acc those inside the eta limit and above the plateau pT.
- L1 efficiency = k_L1 / N_acc, with k_L1 those that are L1 matched.
- HLT efficiency given L1 = k_HLT / k_L1, with k_HLT those that are L1 matched and HLT matched.
- Total, counted directly = k_dir / N_gen, with k_dir those in acceptance that are HLT matched, with or without an L1 match.
- Check. k_dir minus k_HLT is the number HLT matched without an L1 match. It is printed. When it is zero the product of the three factors equals the direct total exactly.
Double-muon paths (Mu37_Mu27, Mu17_Mu8). The unit is one event.
- N_gen = events with at least two generator prompt muons.
- N_acc = events whose two leading prompt muons are inside the eta limit, the leading above the high-leg plateau and the second above the low-leg plateau.
- k_L1 = events of N_acc where the last filter of the L1 step passed and both muons are L1 matched to different objects of it.
- k_HLT = events of k_L1 where the path accepted and both muons are HLT matched to different objects of the path's last filter.
- Total, counted directly = k_dir / N_gen, with k_dir the events of N_acc where the path accepted and both muons are HLT matched to different objects of the last filter, with or without the L1 match.
- k_dir minus k_HLT is printed, as for the single-muon paths.
- No separate per-leg efficiency is defined. Table 2 gives the loss at each leg filter, at the isolation filter and at the HLT DZ 0.2 filter of Mu17_Mu8, in path order.
TriMu and IsoMu20 + tau have no denominator in these samples (section 10).

### 4.5 Fakes per QCD generator jet
- Generator jet. ak4GenJetsNoNu of the input file (anti-kt 0.4, neutrinos left out, present in the files [M same eventsize.txt]), pT above 20 GeV [P], abs(eta) below the path limit.
- Jets within dR 0.4 of a generator prompt muon are left out. This matters on tt-bar only.
- N = generator jets of the sample. Each sample is its own table. Nothing is merged or weighted.
- L1 step. k_L1 = jets with an object of the last filter of the path's L1 step (section 4.3) within dR 0.4 of the jet axis [P].
- HLT step. k_HLT = jets with an object of the path's last muon filter within dR 0.4. For the double paths the objects of each leg filter are counted per leg.
- HLT given L1 = k_HLT over k_L1, shown beside the two.
- L1 and HLT objects with no generator jet within 0.4 are counted per event in a row "no generator jet".
- Origin of the L1 or HLT object, by the nearest status-1 generator muon within dR 0.1, classes as in H/design/path-tests-mu-fable-2026-12-23-v1.md section 2 point 11.
  1. Prompt (section 4.1).
  2. Muon from a b hadron, from a c hadron, from a tau, from a light hadron. The class is set by the first ancestor that is no muon.
  3. No generator muon, and a generator charged hadron above 3 GeV within dR 0.05 [P for the 3 GeV].
  4. Neither. Pileup or unmatched.
- Limit, said plainly. Decays in flight inside the detector simulation and all pileup particles are absent from the generator record. They fall into class 3 or 4.
- Accepted events per path and sample, with the class of each firing object, are kept from v1 as the event-level table.

### 4.6 Intervals
Clopper-Pearson (the exact binomial interval) at 68 % [P, as H/design/menu-eff-note-2026-12-23-v1.md section 1]. Every percentage carries N and k.
A cell with N below 100 is given as counts with "too few" [P, inherited].
The interval of the total is that of the direct count. The product carries no interval of its own.
The same muons enter both menus, so a 2 by 2 count (both, release only, ours only, neither) is given at the L1 step and at the HLT step.

## 5. Result tables, empty
One set per path, per sample and per region (all, barrel, endcap). No cell is filled before the run.

Table 1, efficiency factors. Z to mumu also gets the three ours-stored-L1 columns.

| factor | N release | k release | % release [68 % interval] | N ours | k ours | % ours [68 % interval] |
|---|---|---|---|---|---|---|
| acceptance (generator only, one number) | | | | | | |
| L1 efficiency, given acceptance | | | | | | |
| last filter of the L1 step passed, no L1 muon within 0.3 (count) | | | | | | |
| HLT efficiency, given L1 | | | | | | |
| product of the three | | | | | | |
| total, counted directly | | | | | | |
| HLT matched without L1 match (count) | | | | | | |

How to read table 1. "HLT efficiency given L1" has a different denominator on the two sides, the muons matched to the stored L1 in the release and those matched to the corrected L1 in ours. The two HLT columns are therefore no like-for-like pair. No statement about "the L1 part" or "the HLT part" is read from table 1. Only table 4 gives that split.

Table 2, HLT losses by first failing filter, in muons (or events) that are L1 matched.

| first failing filter | N release | k release | % release | N ours | k ours | % ours |
|---|---|---|---|---|---|---|
| (one row per filter of the path, in path order) | | | | | | |

Table 3, same muons in both menus, at the L1 step and at the HLT step.

| step | N in acceptance | both | release only | ours only | neither |
|---|---|---|---|---|---|

Table 4, the split on Z to mumu.

| quantity | N | k release | % release | k ours-stored-L1 | % | k ours | % |
|---|---|---|---|---|---|---|---|
| L1 efficiency | | | | | | | |
| HLT efficiency given L1 | | | | | | | |
| total | | | | | | | |

HLT part = release against ours-stored-L1. L1 part = ours-stored-L1 against ours. Each is read with its 2 by 2 counts.
The HLT part rests on gate 3d, which shows that the release and ours-stored-L1 start from the same L1 matched muons.

Table 5, fakes per generator jet, one per QCD sample and one for tt-bar.

| step | N jets | k release | % release [interval] | k ours | % ours [interval] | origin, release (prompt / b / c / tau / light / hadron / neither) | origin, ours |
|---|---|---|---|---|---|---|---|
| L1 muon in the jet | | | | | | | |
| HLT muon in the jet | | | | | | | |
| HLT given L1 | | | | | | | |
| no generator jet (objects per event) | | | | | | | |

How to read table 5. The two menus sit at different signal efficiency. Each fake number is read beside the efficiency of the same path in table 1. No ratio of fakes between the menus is quoted.

Table 6, accepted events. N events, then k and % for the release and for ours, per path and sample, with the origin of each firing object.
Table 7, PF muons by origin and MET on QCD, as v1 section 6 step 3, with a release column.
Before the tables, the alarms. Every class of generator prompt muons in acceptance that loses more than 5 % at one step in either menu, ranked by size [P, inherited from v1].

## 6. Steps, gates and known answers
Each gate stops the plan when it fails. Nothing moves to the next step before the gate is read.
Step 0, python only, no event. The master's work.
- The hook goes into customiseMuhlt.py. The dump with our environment equals X/dump_cand-v1.py character for character.
- One job pset serves all three menus. It takes the L1 setting from the environment and writes the keep list of section 8. The existing pset stops when HM_FIXL1 is unset [M H/paths-fixl1-v1/pset_paths_fixl1.py:6], so it cannot run the release with the stored L1.
- Gate 0. The release dump of the new pset equals the release menu, as C1/paths-v1/check_release_menu-v1.txt showed for the old one (507 modules, 0 different parameters [M lines 1-8]).
- Gate 0, second part. The ours dump differs from the ours-stored-L1 dump in exactly three things. The two clone modules muhltStubsGmtFix and muhltTkMuonsGmtFix (X/dump_cand-v1.py:36620, 36687). The path muhltFixL1 (line 82150) and its entry in the schedule (line 82242). The input tags that the fix repoints to muhltTkMuonsGmtFix, as printed by the fix itself in the job log ("repointed N" with the list). In the candidate dump these tags are at lines 28079, 28188, 31207, 31396, 35213 and 36606 [M grep GmtFix]. Anything else stops the plan.
Step 1, pilot, 2 jobs. The first 200 Z to mumu events of H/paths-v1/inputs/zmm.txt, release and ours.
- Gate 1a, technical. Both end with return code 0. Question P1 (muon types, top of this file) is answered and reported. Every collection of section 8 is in the output. Size per event, seconds per event and peak memory are read and replace the [I] numbers of section 7.
- Gate 1b, equality, ours. Per muon above 3 GeV, the muhltIso025 value times the track pT equals isolationR03().sumPt of muhltGlobalMuons for the same track, to float precision. Each isolation filter decision equals "value below 0.1" recomputed in python. One failing muon stops the plan.
- Gate 1c, early release reproduction. The 200 release events give the same decision in every one of the 25 release paths as the same events in C1/paths-v1/A_zmm.
Step 2, the release side, 9 jobs.
- Gate 2, release reproduction. Every path decision of every event equals the stored run for Z to mumu (1288 events), W to munu (1000), Z' (250) and the first 2000 tt-bar events (C1/paths-v1/A_zmm, A_wmunu, A_zpmm, A_ttbar, event counts [M their cmsrun_all.log TrigReport lines]).
- Limit of this gate. The stored run was itself made in demo-dev, and its link to the clean release is a config comparison only. So gate 2 shows that the release menu still gives the same decisions in our area. The C++ of the area against a clean release build stays untested.
- What differs from the stored run. The area head (then hltmenu-muhlt c41440d6626 [M H/paths-v1/run_all-v1.log], now hltmenu-muhltA-v6v7 9514e16c0f8), 4 threads against 16, the pset, the keep list. A mismatch is diagnosed before anything else runs.
- The two inclusive QCD files and the two muon-enriched QCD files have no stored release run with the stored L1. No known answer exists for them.
Step 3, our side, 12 jobs. 9 of ours, 1 ours-stored-L1 on Z to mumu, 2 of the dropped-modules check.
- Gate 3a. All return codes 0.
- Gate 3b, dropped modules. Ours with HM_MUHLTDROPOLD=0 gives the same path decisions and PF candidates as ours, event by event, on Z to mumu and on the first tt-bar job.
- Gate 3c. The equality of gate 1b holds on all of Z to mumu.
- Gate 3d, same L1 on both stored-L1 runs. The release and ours-stored-L1 read the same stored L1 and the same L1 filters. So on the 1288 Z to mumu events the L1 filter decisions, their objects and k_L1 must be identical muon by muon. A difference stops table 4.
Step 4, tables. One python script, saved with its outputs. Every number carries "not checked" until step 5.
Step 5, blind recompute, on his word. A fresh Fable agent gets the output files named A, B and C, the definitions of section 4, no code and no numbers. Its report goes to him unfiltered.
Step 6, the flip of the defaults, on his word, as v1 section 6 step 5, with HM_FIXL1 on by default and locked.
Step 7, later, outside the gates. Tuning of the Mu17_Mu8 isolation on the test data [D 18:32 PT, "we stay loose and tune on data"].
- Python only, on the outputs of step 3. No new job.
- Per muon of muhltL3Muons, the R03 relative isolation is recomputed from the kept tracks (section 8). The definition and the cut are then chosen from the absolute efficiency on Z to mumu and the fakes by origin.
- The definition and the cut are derived on odd event numbers. The efficiency and the fakes of the chosen point are read on even event numbers.
- The choice is his. It changes no gate and no table of this plan.

## 7. Job list and cost
All jobs. 4 threads, CPU only, nice 19, detached with a log, in demo-dev at head 9514e16c0f8 [M C1/zee-hgg-s7-allcoll-2026-12-23-v1/run_zee.log], no build while a job runs.
Limits. 32 threads for all yagil jobs together [D 22 Dec 09:55 PT, "can you set our max usage of cgpu1 threads to 32", H/STATE.md:715]. 120 GB for all together. At most 8 of these jobs at a time.
Before each step all running yagil processes are counted for threads and memory, and the count is written into the log.

| step | menu | sample | input list | files | events | jobs |
|---|---|---|---|---|---|---|
| 1 | release, ours | Z to mumu | H/paths-v1/inputs/zmm.txt | first 3 | 200 each | 2 |
| 2, 3 | release, ours | Z to mumu | same | 15 | 1288 [M C1/paths-v1/events_per_file-v1.txt] | 2 |
| 2, 3 | release, ours | W to munu | H/paths-v1/inputs/wmunu.txt | 10 | 1000 [M same] | 2 |
| 2, 3 | release, ours | tt-bar, part 1 | H/paths-v1/inputs/ttbar.txt, files 1 to 15 | 15 | 1500 [M same, 100 a file] | 2 |
| 2, 3 | release, ours | tt-bar, part 2 | files 16 to 20 of that list, then the 10 other files on disk | 15 | 1500 [M same] | 2 |
| 2, 3 | release, ours | QCD 30 to 50, inclusive | H/pathcmp2/inputs/qcd30to50.txt | 1 | 1000 [M C1/pathcmp2-full-v1 logs] | 2 |
| 2, 3 | release, ours | QCD 50 to 80, inclusive | H/pathcmp2/inputs/qcd50to80.txt | 1 | 1000 [M same] | 2 |
| 2, 3 | release, ours | QCD 50 to 80, muon enriched, remote | file 0326ba84 of H/muint-2026-12-23/samples.txt | 1 | 1000 [P], events in the file not known | 2 |
| 2, 3 | release, ours | QCD 80 to 120, muon enriched, remote | file 04b9fb46 of the same list | 1 | 1000 [P], events in the file not known | 2 |
| 2, 3 | release, ours | Z' to mumu 6 TeV | H/paths-v1/inputs/zpmm.txt | 5 | 250 [M] | 2 |
| 3 | ours-stored-L1 | Z to mumu | zmm.txt | 15 | 1288 | 1 |
| 3 | ours, HM_MUHLTDROPOLD=0 | Z to mumu, tt-bar part 1 | as above | 15, 15 | 1288, 1500 | 2 |

Count. 23 jobs. 9538 events per side, 23552 in all [I, sums of the table]. Above 10 jobs, so the run needs his go in his words.
Time per event.
- Slim output, 8 threads. tt-bar 2000 events in 29 to 30 minutes in both menus [M C1/pathcmp2-full-v1/A_ttbar/time.txt and S7_ttbar/time.txt]. That is about 7 thread-seconds per event [I].
- Slim output, 16 threads. Release tt-bar 2000 events in 31:37 and Z to mumu 1288 events in 23:15 [M C1/paths-v1/A_ttbar/time_all.txt, A_zmm/time_all.txt]. That is 15 and 17 thread-seconds per event [I]. The machine was shared in all these runs.
- Output with every collection and the input kept ("keep *", 163 MB per event), 8 threads. 279 events in 29 minutes [M C1/zee-hgg-s7-allcoll-2026-12-23-v1/zee/cmsrun.log, file time 18:28 PT, two more such jobs running]. That is about 50 thread-seconds per event [I].
- The time with the keep list of section 8 is not known. The pilot measures it.
Wall time. About 1.4 hours at 7 thread-seconds, 3.5 hours at 17 and 10 hours at 50, each with all 32 threads for this test [I, 23552 events]. The pilot replaces this range with one number before his go is asked.
The 32 threads are in use now. The checker counted 11 yagil jobs of this kind at 18:37 PT (three 8-thread jobs and 8 one-thread jobs), load 45, 68 GB resident. I did not count them myself. The test queues behind them through the thread gate, or he sets the priority.
Memory. 8-thread stored jobs peaked at 5.1 to 10.1 GB [M C1/pathcmp2-full-v1/*/time.txt], 16-thread jobs at 5.9 to 13.9 GB [M C1/paths-v1/*/time_all.txt], the 8-thread keep-all pilot at 12.7 GB [M pilot20/zee/time.txt]. Memory at 4 threads with the new keep list is not known. With 13.9 GB a job, 8 jobs take about 111 GB [I], which leaves no room for other threads' jobs. The pilot fixes the number of jobs at a time.
Output size. 26.8 MB per event for our process, from 20 Z to ee events in S7 [M, point 11 of section 2]. Of the total, about 109 GB are the ours-stored-L1 job and the two dropped-modules jobs (4076 events) [I], whose gates read only decisions, trigger summary, L1 objects and PF candidates (choice 15). The size for the release menu and for the other samples is not known. At 26.8 MB the run writes about 630 GB [I]. /ceph had 5.0 PB free [M v1 section 6].
Remote files. The two muon-enriched files are read over xrootd. They were made with 20_0_0_patch2 (H/design/path-tests-mu-fable-2026-12-23-v1.md section 4). That caveat goes on every number from them.

## 8. What is kept and where
Keep list [D 23 Dec 06:57 PT, "keeo all colelctions is true always", H/STATE.md:1035, and 18:28 PT for the release].
- Every product of our process (keep *_*_*_HLTX), with the dictionary drops of H/zee-hgg-s7-2026-12-23/zee_hgg_s7_cfg.py:15-18.
- From the input file, genParticles, ak4GenJetsNoNu, ak4GenJets, genMetTrue, l1tTkMuonsGmt, l1tSAMuonsGmt and the stored L1 algorithm block. All are in the input files [M the eventsize.txt of point 11].
- The raw data and the simulation truth of the input stay in the input files [P]. Keeping them costs 163 MB per event [M].
Collections that the later isolation tuning (step 7) needs. Gate 1a checks each one by name in the pilot output.
- Tracks. hltGeneralTracks, the collection the R03 sum runs over (v1 section 2). It is in the S7 output [M same eventsize.txt].
- Beam spot. hltOnlineBeamSpot, the reference of the R03 dz and dxy windows (v1 section 2).
- Vertices. The vertex collection that muhltIso040 reads for its own dz window. Its label is not known to me. Step 0 reads it from X/dump_cand-v1.py. hltSeededPrimaryVertex and the pixel vertices are named in H/design/path-tests-mu-fable-2026-12-23-v1.md section 7.
- Muons and the present isolation. muhltL3Muons, muhltGlobalMuons, the muhltIso040 and muhltIso025 value maps [M same eventsize.txt for all but muhltGlobalMuons, which is new in the candidate].
- All of these are products of our process, so the keep list above holds them. Whether hltGeneralTracks is made in every event of the release menu is not known. The pilot shows it.
Output directory, named by code version and configuration [P].
C1/mudefault-v2-<demo-dev head>-<hltmenu head>/<menu>_<sample>/, with menu one of release-storedL1, ours-fixL1, ours-storedL1, ours-fixL1-dropold0.
Each job folder holds the output file, the cmsRun log, time.txt, the config dump and a line with both git heads.
Tables, script and the per-muon and per-jet data tables go to H/mudefault-2026-12-23/ and, for the muhlt record, to ~/csa28/exchange/muhlt/studies/menu/. Which session runs the jobs is the master's call.
All outputs are kept until he decides. Nothing is deleted.

## 9. Inherited choices, for him to strike
1. Prompt means a W or Z in the mother chain through muons and taus (v1). His 13 Dec word used a production radius below 1 cm (muhlt STATE.md:149).
2. Plateau at threshold plus 10 GeV, taken from the e/gamma rows of the scoreboard (v1).
3. dR 0.1 for the HLT match (v1). dR 0.3 for the L1 match (path tests note).
4. Barrel and endcap split at 1.5 (muhlt isolation study).
5. Samples. Z to mumu, W to munu, tt-bar, two inclusive QCD files, two muon-enriched QCD files, Z' (v1). No sample was sized from a target precision.
6. The 5 % alarm line (v1).
7. The dropped-modules check on about 2800 events (v1).
8. 4 threads a job (v1).
9. S7 as the base of our menu, with the vertex switch, emSplit and R2 on (v1 section 7).
10. muhlt's muon settings, pT above 3 GeV and L1 match 0.025 [M H/muhlt/customiseMuhlt.py:43].
11. The isolation cut 0.1 rests on a scan that has no blind check yet (v1 section 7).
12. Type 2 reads the stored L1 standalone muons in every menu here (v1 section 3).
13. MET and PF muon tables carried from v1 unchanged.

## 10. Not covered
- TriMu_10_5_5_DZ. No local sample has three plateau muons. Only accepted-event counts are given.
- Mu50 on Z and W. The number of prompt muons above 60 GeV in these files is not known. A generator-only count on the stored files establishes it in minutes.
- The plateau of the 8 GeV leg. Z muons seldom fall below 18 GeV. The turn-on there rests on few muons.
- IsoMu20 + tau, as a path and as a muon leg efficiency. The muon leg sits behind a cross seed with an L1 tau (section 4.2). Accepted events only. The path needs the tau samples of the separate plan.
- The final Mu17_Mu8 isolation. The test runs it at 0.4 [D 18:32 PT]. The tuned definition and cut come in step 7, derived on odd events and read on even events of this test. A test on new events is not planned here.
- Type-2 muons that lose their fit. They stay as they are. Whether they are worth saving with a fit of our own is a separate python check (his words of 18:28 to 18:31 PT, section 2 point 13). Its result is no input to this plan.
- Rates in Hz. Timing and CPU (v1 step 6, parked).
- Displaced muons (type 3). They are absent from the tested menu. The default flips with the prompt types [D 18:33 PT], and the displaced design is a separate document of the master.
- Calorimeter isolation.
- QCD fakes will be small counts on 4000 events a side. The plan gives counts with intervals and draws no conclusion from them in advance.
- The release with the corrected L1. It is not rerun. The stored runs C1/paths-fixl1-v1/A_* exist with slim content.
- This plan was read once by an independent Fable agent (muon-default-test-plan-v2-checks.md). The revision was not read again.

## 11. Choices for A. Yagil
Each one changes a number or the cost. None is fixed by his words.
1. Prompt definition. (a) W or Z chain through muons and taus. (b) Through muons only, with tau daughters as their own row. (c) Production radius below 1 cm. Recommendation (a), with the tau daughters counted in a separate line.
2. Z' as a prompt source in the Z' sample. Yes or no. Recommendation yes.
3. Plateau. (a) Threshold plus 10 GeV. (b) The 99 % point of a turn-on fitted on odd events, efficiency on even events, which halves the sample. Recommendation (a), with the turn-on shown.
4. L1 match. (a) The last filter of the L1 step passed and an L1 muon of it within dR 0.3. (b) The same with 0.1. (c) That filter passed in the event, no object match. Recommendation (a), with the row "passed, no L1 muon within 0.3" always shown.
5. HLT match dR 0.1. Keep or change. Recommendation keep.
6. Regions. (a) Split at 1.5. (b) 0.83 and 1.24, the muon system regions. Recommendation (a) for this sample size.
7. Generator jet for fakes. ak4GenJetsNoNu, pT above 20 GeV, match dR 0.4, hadron class above 3 GeV. Options for the jet pT are 15, 20, 30. Recommendation 20.
8. Interval level. 68 % or 95 %. Recommendation 68 % shown, with N and k always beside it.
9. Goals. (a) No absolute goal before the run, he reads the tables. (b) He sets goals per path now. Recommendation (a) for this first measurement.
10. The Z' sample (2 jobs). Keep or drop. Recommendation keep, it is the only source of muons far above 60 GeV.
11. The dropped-modules check (2 jobs). Keep or drop. Recommendation keep.
12. Muon-enriched QCD. 1000 events of one file per bin, or more files. Recommendation 1000 each now, and more files only after the first tables.
13. What "locked" means in the code for HM_FIXL1. (a) On by default, and one named diagnostic value turns it off with a printed warning line. The ours-stored-L1 job uses that value. (b) On always, no way to turn it off in our menu. The ours-stored-L1 job then runs before the lock is coded. (c) On by default and off with HM_FIXL1=0 like the other switches, with no warning. Recommendation (a).
14. The muon leg of IsoMu20 + tau. (a) No efficiency in this test, accepted events only. (b) Efficiency per muon in events where the cross seed passed, which will be a small count on Z and W. Recommendation (a), and the leg is measured with the tau samples.
15. Output content of the three check jobs (ours-stored-L1 and the two dropped-modules jobs). (a) All collections, as his rule says. (b) Slim content, which saves about 109 GB and write time. Recommendation (a), his rule has no exception so far and the disk is free.
16. The L1 DZ filter hltDoubleMuon7DZ1p0 of the double paths. (a) Part of the L1 step. (b) Part of the HLT step. Recommendation (a), it reads L1 objects only. For Mu37_Mu27 (b) is no real option, since this filter is the only L1 filter of that path (X/dump_cand-v1.py:82135).
17. The go for the run. Pilot first (2 jobs, inside the test once he approves the plan). Then 21 jobs, with the measured time, memory and size in front of him.

## 12. Not done, and assumptions
- No job, no build, no event file. Every [I] cost number waits for the pilot.
- The L1 filter labels of section 4.3 were read from X/dump_cand-v1.py. The release labels are read from the release dump in step 0.
- I did not read the muhlt or release C++.
- The folder H/design/reviews holds no review of the muon design. None was read.
- His words of 17:53 to 18:34 PT are as relayed by the master and the coordinator. The 17:53 and 18:14 words are in H/STATE.md:1168 and 1172, the 18:14 to 18:34 words in muhlt STATE.md:398-403.
- CLAUDE.md of this thread still says 128 threads. This plan uses 32, his later words.
