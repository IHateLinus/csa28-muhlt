# muhlt STATE

Last updated: 13 Dec 2026 14:05 PT (session on cgpu-1)

## Handoff for the next session (13 Dec 2026 14:05 PT)
Read this first. The "Open (needs his word)" list further down is from 12 Dec and mostly answered in Decisions; this section is current.

### Current focus (14:32 PT)
Path B outside-in: choices decided 15:09 (see Decisions). Summary slides and eta-sign dedup test next. Then inside-out. Do not mix the two (his words, see Decisions).

### Where things stand
- Path B outside-in: L1 SA muon -> HLT general track at the SA station surface (MB1 for barrel SA, ME2 for overlap/endcap), windows |dphi| < 0.08, |deta| < 0.5 barrel (his decision 13:20, "barrel 0.5 is ok"), 0.1 elsewhere, tracks pT > 2, prompt truth (r < 1 cm).
- Five L1 emulator issues (report draft reports/l1-emulator-issues-2026-12-13-v3.md; v4 must add issue 5 and the clamp result). Nothing sent outside; reported together later.
  1. EMTF++ relevance == 127 in Phase2L1TGMTFwdMuonTranslator.cc:131. CHECKED: 169/444 SingleMuPt10 endcap lost; >=120 finds 411/444; no cut 439 (study) / 440 (check), not reconciled.
  2. Barrel stub eta: zPhys into offline_eta1 (L1TPhase2GMTBarrelStubProcessor.cc 177-183). CHECKED: 35/134 overlap lost; bz fix 130/133, both fixes 131/133.
  3. KMTF aPhi wrap (KMTFCore.cc:570). CHECKED numbers in report v3.
  4. Smaller KMTF overflows. In report v3.
  5. DT theta slope wrap, ap_int<16> k at L1TPhase2GMTBarrelStubProcessor.cc:146. CHECKED: opposite-sign SA eta 63/66 at truth |eta| 0.9-1.0, 34/42 at 1.0-1.3. Clamp test CHECKED (clamp-test/check): clamp removes all wrong-sign barrel SA (truth |eta| 0.8-1.3) and loses 20 truth muons (0.852-1.063), gains none; 19/20 were wrong-sign in the release. Verbose KMTF (not checked): 8/8 lost muons rejected at KMTFCore.cc 1108-1111 "kSlope has saturated". A real fix needs headroom in KMTF too [P, not tested].
- GMT bypass (rels>=120 + bz) CHECKED in sa-loss v2-bypass. Duplicate cleaning (interStubDPhiMax) CHECKED in sa-loss v3-dedup; any tolerance 0..pi gives the same output.
- probe-v9 (bypass list l1sb_*) and probe-v10 (bypass + dedup 0.001), all 5 samples, ntuples /ceph/users/yagil/muhlt/probe-v9, probe-v10. Window studies studies/sa-match/2026-12-13-v6-bypass and v7-bypass-dedup. NOT CHECKED. Agent findings: bypass gives many more truth-matched SA (e.g. SingleMuPt10 overlap 99->130, endcap 268->392), true track inside stays complete, tracks inside unchanged; weak spot BsToMuMu barrel 120/129 with bypass (8 low-pT muons matched to OMTF SA with no ME2 position; OMTF surface choice is his); dedup drops KMTF-OMTF duplicate pairs 23->0 on SingleMuPt10 but loses a few barrel-edge muons (OMTF kept over KMTF, OMTF eta ~0.1 off): SingleMuPt100 1, ZMM 2, BsToMuMu 3 barrel + 2 overlap.

### Decks and pages (artifacts, owner-only)
- Overview deck v4 "muHLT overview 2026-12-13-v4 13:38 PT", 35 slides, numbers written in: https://claude.ai/artifact/HXLAbpjajiggJ1prGT4zhL (sources decks/muhlt-overview-2026-12-13-v4, generator in decks/.../generator). Slide 5 BsToMuMu wording is his decision 13:46.
- Issues deck v5, 18 slides: https://claude.ai/artifact/NFkcNcrtQvasGL4u9dcz5F (decks/l1-emulator-issues-2026-12-13-v5).
- All plots page "muhlt plots 2026-12-13 13:33 PT": https://claude.ai/artifact/KxobK1RcxCMjpmXg8t7RFr (pages/plots-2026-12-13).
- Fresh reader report on both decks: decks/reader-2026-12-13-overview-v4-issues-v5.md. All its points OPEN.

### Waiting for his word (asked 13:56 and 14:05)
1. Reader points 1, 2, 3, 4, 7 with my proposals: (1) barrel loss 35/279 and 21/131 into the bottom-line weak spots; (2) "1,676 of 1,678" title states its condition; (3) "0.5 keeps all" is true by construction since the phi-only association stops at 0.5; with the association at 1.0 the 0.5 window keeps 337/354 SingleMuPt100 and 234/243 ZMM: rewrite with those; (4) one name per association; (7) slide 33: any tolerance works, keep 0.001.
2. Reader point 10: the unchecked "34 of 46 TTbar barrel muons above 10 GeV have no L1 tracker muon" on overview slide 4: check it or move to notes.
3. Issue 5 wording with the clamp result, then into decks, plots page, report v4.
4. Mechanical reader fixes (number mismatches, notes, labels, unreadable plots, issue numbering) now or in the new session.
5. Independent check of probe-v9/v10 window results (v6-bypass, v7-bypass-dedup).
6. OMTF window surface: ME2 only, or MB1 when the track has no ME2 position.
7. Dedup adoption given the barrel-edge losses.
8. Held-out test of the windows (chosen and tested on the same events).

### Barrel-loss dig, finished 14:04 (NOT CHECKED; studies/sa-loss/2026-12-13-barrel-loss-v2/README.md)
Release loses 35/279 SingleMuPt10, 21/131 ZMM barrel muons (dR < 0.1 rule). C1 fewer than 2 in-time stubs, KMTF cannot build (9, 2): DT TP level, 3 full crossings unexplained. C2 2+ stubs but no KMTF prompt track (8, 1): prompt chi2 cut at KMTFCore.cc ~1402 fails for MB1+MB2 two-stub chains (67/234 vs 9/217 for MB2+MB4 in SingleMu); 6 of 8 have a displaced track; |eta| 0.15-0.22 cluster is MB3/MB4 in the wheel gap. C3 KMTF SA at right phi, eta off (18, 18): SA eta from kSlope only; missing theta or theta k inconsistent with z; eta from stub z within 0.1 of truth for 13/13 and 17/18 [I recovery]. 15/35 and 17/21 lost muons are inside the Path-B windows: lost only by the dR 0.1 rule. At |eta| 0.7-0.83 an OMTF SA near the muon exists for 9/11 and 5/6 but the release keeps the KMTF one. GMT cleaner removes none. 6 empty misnamed files in out/ left in place (a quoting slip).

### Running at 14:05 (dig finished 14:04, line kept for history)
- Barrel-loss dig agent (35/279 SingleMuPt10, 21/131 ZMM barrel muons not found by the release), started 13:47, up to about 2 hours, writes to studies/sa-loss/2026-12-13-barrel-loss-v2/ with README. If this session ends, its folder holds what it found; a new session reads it and checks the README is complete.

### First thing in the new session (A. Yagil, 13 Dec 14:06 PT: "will restart. then resume with summary and then therest.")
1. Give him a short summary of where things stand (this handoff), then wait.
2. Then the rest: the open questions above, plus: independent check of the barrel-loss categories (from out/all/*.csv); two candidate new emulator issues from the barrel-loss dig (KMTF prompt chi2 rejects MB1+MB2 two-stub chains; KMTF eta from slope k only), both not checked.

### Lessons today (for the skills; proposals not yet made to him)
- Slide numbers must be written into each slide; the CSS counter does not render in the Slides viewer. Check decks in the real viewer before pointing him to a slide; refer as link + visible number + title.
- Artifact titles carry date and time.
- Agents must not delete files from inside scripts either (Python file-removal calls count as deletes); state this in every brief.
- A per-bin table must say whether it counts SA muons or truth muons.


## What muhlt is about
An alternative path for muon reconstruction at HLT, in A. Yagil's words (12 Dec 2026, about 13:29 PT):
"start with all L1 muon accepts and L1 muon objects.
look in a 'narrow' (e.g. 0.1?) for an HLT general track, using this, look for muon hits in the muon syste(s) (in-out)
look backwords from L1 muon segment/track in the muon system for a track in the outer tracker (outside-in)
keep both kinds and we look for duplicates later"

So, per L1 muon in L1-muon-accepted events, two candidate kinds are built and both kept.
- Inside-out (IO). An HLT general track in a narrow cone (size proposed 0.1, not decided) around the L1 muon, propagated out to collect muon-system hits.
- Outside-in (OI). From the L1 muon-system segment or track, propagate back to find a track in the outer tracker.
- Duplicates between IO and OI are studied later.

## Found so far (not decided, for his choices)
- Release HLT muon reco (Phase-2 menu HLT_75e33 in CMSSW_20_1_0_pre5) is seeded only by L1 tracker muons, l1tTkMuonsGmt. Both its L2 seeds (hltL2MuonSeedsFromL1TkMuon) and its inside-out iterations (Phase2L3FromL1TkMuon) use them. Muon paths start from L1 filters hltSingleTkMuon22L1TkMuonFilter, hltDoubleTkMuon157L1TkMuonFilter, triple muon filters.
- DAS, PU200 D128 GEN-SIM-DIGI-RAW in both pre4 and pre5: ZMM_14, SingleMuPt1/10/100/1000, WToMuNu, TTbarToDilepton, TTbar, Upsilon1SToMuMu, BsToMuMu, B0ToKstarMuMu, MinBias, NuGun, QCD. Grid proxy is valid.
- Release area: /ceph/users/yagil/CMSSW_20_1_0_pre5 (Phase-2).
- Local samples: /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre4/ RelValTTbar_14TeV and RelValQCD_Pt15To7000_Flat_14, GEN-SIM-DIGI-RAW, PU200, D128. No dedicated muon sample (single muon, DY to mumu) found locally.

## Open (needs his word)
Questions put to him on 12 Dec, still open.
1. Conditions. Phase-2 with CMSSW_20_1_0_pre5, D128 and PU200, or Run 3?
2. Samples. DY to mumu or a single-muon gun with PU200 for efficiency, and QCD for fakes. Fetching one needs his go.
3. L1 objects. Standalone GMT muons, L1 tracker muons, or both. Which seeds count as an L1 muon accept, and with what quality.
4. Cone. ΔR between what, and its size. Proposal is to measure ΔR(L1, gen-matched track) against pT and η first.
6. Inside-out muon hits. Segment matching (like a tracker muon) or a refit with the muon rechits.
8. Path B outside-in starts from the L1 muon directly, or from an L2 standalone muon built from muon-system hits.

## Decisions
- 12 Dec, his message answered at 13:37 PT, "we set up 2 paths. one using what is in the release, anothe one is the one I described. No new track reco. just usage of general tracks."
  Answers. Path A is the Phase-2 HLT muon reconstruction as in the release. Path B is his path. It builds no new tracks and only uses the HLT general tracks, for both inside-out and outside-in.
- 12 Dec 13:25 PT, "lets resolve priorities btw the threads as needed" (thread resource sharing).

- 12 Dec, answered 13:39 PT, "the in-out starts from L1 muon (at origin) and the out-in from teh L2 standalone. Does this makes sense? any suggestions/corrections??"
  Path B inside-out starts from the L1 muon direction at the origin. Path B outside-in starts from the L2 standalone muon. Answers question 8 and the "between what" part of question 4. Suggestions were sent back for his review the same reply.

- 12 Dec, answered 13:47 PT, "1. all of these. yes. 2. not sure need to look. launch an agent?, can stat w ttbar 3. options we have and thoughts? 4. I'd like to see the distributions of these DeltaR btw the two, but to start w 0.1? 5. matching to start with"
  1. Phase-2, CMSSW_20_1_0_pre5, D128, PU200. He also accepted suggestions 1 to 6 of the 13:39 reply (loose cone as preselection, match at muon system, L2 matched on common surface with release matcher, build from release tracker-muon and global-muon code, measure general-track efficiency ceiling first, duplicates by shared track, timing in the comparison).
  2. Start with TTbar. Muon samples were looked up in DAS (13:46). Choice of muon sample still open.
  4. Start with cone 0.1, and show him the ΔR distributions.
  6. Inside-out uses segment matching to start.
  3. Still open, options sent 13:47.

- 12 Dec, answered 15:43 PT, "agree w 1 & 2. I want both to be chep and fast and no global fits. at trigger, if pT is high enough (e.g. 200 GeV, accept anyhow) samples. ok w proposals. L1 options. c I want c for displaced muons option. Sample to test on? agree w doing L1 tracker muons 1st. and test the other option separately, once we have displaced muon sample and/or see what/if it adds. Delta R distributions with truth matching. maybe start w wider window and show two plots. - for case a, at the origin - for case b, at the outer trackr surface"
  - Ntuple stores both L1 muon kinds and the L1 seed bits. Path B runs first from L1 tracker muons (l1tTkMuonsGmt).
  - Path B inside-out and outside-in are both cheap and fast. No global fits.
  - High-pT accept, e.g. 200 GeV, accepted anyhow. Answered 12 Dec (15:46 PT), "pT of the HLT muon. path A, whatever it is, path B, the track momentum matched to the L1 object". So the high-pT accept uses the HLT muon pT. Path A, its HLT muon as built in the release. Path B, the momentum of the general track matched to the L1 object.
  - Samples: ZMM, SingleMuPt10, SingleMuPt100, BsToMuMu, MinBias (pre5, PU200, D128). TTbar first.
  - L1 option c (both kinds), aimed at displaced muons. Tested separately once a displaced sample exists and/or we see what it adds. Candidate sample RelValDisplacedSUSY_14TeV pre5 PU200 D128, muon content not checked.
  - ΔR plots with truth matching, wider window. Plot 1 case a at the origin. Plot 2 case b at the outer tracker surface. Plot 2 proposed 15:43 with two curves, L1 standalone muon and L2 muon against the truth-matched general track, both at the outer tracker surface. No objection from him at 15:46.

- 12 Dec, answered 15:55 PT, "go for the pre5 and the analyzer". Read pre5 RelValTTbar_14TeV PU200 D128 GEN-SIM-DIGI-RAW over xrootd, use its stored HLT products as Path A (no HLT rerun), write an analyzer for the ntuple and ΔR plots. Local pre4 TTbar only for debugging.

- 12 Dec, answered 16:14 PT, "go for the 200 etvs". Two jobs started 16:14 (probe-v2, one per pre5 TTbar file).
- Found 16:15 (10 events, [M]). Path A HLT muons exist in events with no L1 muon seed fired. All of them point to an L1 tracker muon (dR < 0.03). Reason from the menu: muon reco (HLTMuonsSequence) also runs inside PF-based paths (jets, taus, MET, scouting, MC paths) without an L1 muon filter, and is seeded by all L1 tracker muons. So the L1 muon accept must be applied by us, to both paths alike.

- 12 Dec, answered 16:53 PT, "lets do both. we start by looking at a web page and if need to save, will copy". Output area: each study gets a private claude.ai web page for viewing (plots, counts, notes), and the files also go to the record repo under studies/<study>/<version>/ (pushed once GitHub credentials exist on cgpu-1).

- 12 Dec 17:0x PT, his words: "rebin truth matched plot and set upper bound at 0.1 indicate counts of overflow bin" (done). "for oy=utside in, I would take the L1 muon and match it to the outer tracker at the origin, rather than swim a poorly measured object out. or, I would use L2 muons, and compare these to the track at the outer tracker radius. all truth matched". Two outside-in options: (1) L1 muon vs track at the origin, (2) L2 vs track at the outer tracker surface. All objects truth-matched. L1 tk via L1 track truth, L2 via muon hits (MuonAssociatorByHits). Open: L1 standalone truth rule (proposed dR(SA, truth at vertex) < 0.5); whether outside-in option (1) also requires muon hits.
- Open candidate (not checked): only 78 of 151 truth muons (TTbar 200 ev) have a truth-matched L1 tracker muon, loss mostly in the central barrel, where L1 standalone muons often exist.
- 12 Dec, message read 19:47 PT, his words: "OK with larger DR, but also open plot x-axis range / obsolutely require muon hits and standalone quality cut(s) / check missing muons as a function of pT truth. Confirm if these have hits..".
  - [D] L1 standalone truth rule: dR(SA, truth muon at the vertex) < 0.5 (read as his answer to the 17:33 proposal; "OK with larger DR").
  - [D] Outside-in option (1) (L1 muon at the origin) requires muon hits and standalone quality cut(s). Which cuts: open, to be proposed.
  - Done: dR plots with right panel 0 to 1.0 (studies/dr-probe/2026-12-12-v5). Missing L1 tk muons vs truth pT with muon sim hits (same place).
  - Candidate (not checked), TTbar 200 ev: barrel |eta|<0.8 pT>10, 34 of 46 truth muons have no L1 tk muon. All 34 have DT sim hits in >=2 stations, 31 have a truth L1 track, 33 an L1 SA within 0.5, none any L1 tk muon or Path A HLT muon within 0.1, 2 a truth L2. 0.8<|eta|<2.4 pT>10: 8 of 45 missing.
- 13 Dec, message read 07:48 PT, his words: "lets add SA muons to our out-in path. we compare/match tracks in outer tracker to SA muons".
  - [D] The outside-in path of Path B also starts from SA muons, matched to general tracks in the outer tracker.
  - 13 Dec, read 07:53 PT, his words "i meant a". [D] SA muons are the L1 standalone muons (l1tSAMuonsGmt).
  - 13 Dec 07:51 PT his question "can you confirm the sa muons are at vertex? if so, we try to pick them up". Answer from the release code (CMSSW_20_1_0_pre5) [M, code]: no for the barrel. KMTF SA muons take phi from phiAtMuon, set at muon station 1 (L1Trigger/Phase2L1GMT/plugins/Phase2L1TGMTKMTFProducer.cc:108, src/KMTFCore.cc:196 and 1278). OMTF and EMTF++ SA muons: phi from the track finder (Phase2L1TGMTFwdMuonTranslator.cc:173, 248), reference surface not checked. Eta has no bending in r-z.
  - Consequence: our ntuple (probe-v6 and earlier) swam the SA muon from the vertex with a station-1 phi. l1sa_ots and dr_l1sa_ots are wrong. The SA truth rule (dR < 0.5 to truth at the vertex) compares a station-1 phi with a vertex phi.
  - 13 Dec, read 07:54 PT, his words "yes. both places" (answer to the 07:49 proposal of dR plots at the origin and at the outer tracker surface, sent before he saw the station-1 finding). Where "both places" are, given the finding, put back to him 07:55.
  - Open, proposed 07:54: match at muon station 1 by swimming the general track out from its outer state (the well-measured object is swum). Option: read KMTF phiAtVertex from l1tKMTFMuonsGmt if stored in the file. SA truth rule to be redone at station 1.
- 13 Dec, read 08:12 PT, his words "redo" (answer to the 07:53 proposal: match L1 SA at muon station 1 with the track swum out, and at the origin with the KMTF vertex phi, SA truth rule redone at station 1, rerun 200 TTbar events).
  - Found 08:12 [M, edmDumpEventContent]: KMTF tracks are not stored in the pre5 RelVal RAW; l1tStubsGmt:kmtf stubs are. Plan: rerun KMTF from the stored stubs in our job, check it reproduces the stored barrel SA muons exactly, read phiAtVertex from it.
- 13 Dec 08:13 PT his question "dont we have by now the single muon files?" Answer: none copied, only found in DAS. Proposed SingleMuPt10 (2 files) beside TTbar for the redo.
- 13 Dec, read 08:25 PT, his words "fetch the other samples", then "yes" to "copy 5 files each of SingleMuPt10, SingleMuPt100, ZMM and BsToMuMu (about 300 GB), with MinBias left for later". Go file messages/to-cc/go-samples-pre5-muon-v1.txt. File list code/samples/samples-pre5-muon-v1.txt. Copies to /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/<dataset>/, logs in .../logs/. Pilot (1 file) started 08:26 PT. Read as also yes to SingleMuPt10 in the redo (to be confirmed in the reply).
- 13 Dec, read 08:27 PT, his words "not the full samples." and "we need a 1000 evts most". The plan is 5 files (500 events) per sample. Asked 08:27 whether 1000 is per sample or in total; the rest of the copies wait for that answer.
- 13 Dec, read 08:34 PT, his words "what you have is OK. lets start with what we have" (answer to: 1000 events per sample or in total). Read as: start the redo now with the one SingleMuPt10 file copied (100 events) and the 200 TTbar events. The other 19 copies are not started, held until he asks.
- 13 Dec 09:26 PT: probe-v7 jobs started (the 09:13 launch failed, zsh did not split arguments; it left 3 empty misnamed folders in probe-v7, to be deleted only with his allow file) (SingleMuPt10 1 file 100 ev, local; TTbar f2, f3 100 ev each, xrootd), /ceph/users/yagil/muhlt/probe-v7/. Code commit e734070.
- Found 13 Dec, 10-event test [M, few muons, not checked]: KMTF rerun reproduces 9 of 9 stored barrel SA. SA phi at DT st1 (barrel), CSC st2 (EMTF), OMTF unclear. KMTF phiAtVertex stays within 0.04 of station-1 phi for 4 of 6 muons: not a vertex phi. KMTF "vertex" is the beam line (dxy = 0 constraint, LUT gains, KMTFCore.cc:1193), no measured vertex.
- 13 Dec, read about 09:22 PT, his words "a." (answer to "(a) matching at the muon station ... (b) the other track finders first ... (c) the other samples"). [D] Path B outside-in from L1 SA muons: match every SA (barrel, overlap, endcap) to the general track swum out to the SA's own station. The barrel origin is left aside.
- Found 13 Dec 09:35 PT, sa-match 2026-12-13-v1 [M, not checked; SingleMuPt10 100 ev 200 truth mu, TTbar 200 ev 164 truth mu]: KMTF rerun reproduces stored barrel SA 69/69 and 74/74. SA phi at DT st1 (barrel), CSC st2 (EMTF), OMTF unclear. Median dR(SA, truth-matched track at SA station) 0.018 to 0.029 in all regions. TTbar barrel tail: 3 of 62 above 1.0, not understood. KMTF phiAtVertex close to station-1 phi (TTbar median dR at origin 0.124 vs 0.133 stored phi).
- 13 Dec, read 09:38 PT, his words "do all your suggestions. check and then push if ok." (answer to the 09:36 reply). [D] SA truth rule: dR(SA, truth muon at the SA's own station) < 0.1 (deta against truth eta at the vertex). [D] Measure deta and dphi separately and set separate matching windows (values to be shown). To do: barrel tail cause, OMTF reference station, independent recomputation by a fresh agent, then push if it agrees.
- 13 Dec 09:46 PT: sa-match 2026-12-13-v2 done (truth rule dR<0.1 at the SA station, deta and dphi separately, v1 barrel tail explained as wrong loose association). Page updated. [P] matching windows |deta| < 0.1 and |dphi| < 0.08 in all regions to start, not decided. Independent recomputation by a fresh agent started 09:47 PT (from the probe-v7 ntuples and written definitions only). Push after it agrees.
- 13 Dec 09:49 PT: independent recomputation of sa-match v2 agrees on every number (studies/sa-match/2026-12-13-v2/check/). Push tried 09:49 PT and failed: no GitHub credentials on cgpu-1. All commits are local.
- 13 Dec, read about 09:52 PT, his words "go over all the issues the review identifid. do the proposals you made." [D] Matching windows to start: |deta| < 0.1 and |dphi| < 0.08 at the SA station, all regions (proposal of 09:47). To do: the checker's issues (no SA for many truth muons, TTbar f3 tracks missing, cross-region matches), deta tail with a looser truth rule. Sample copies stay on hold (his 08:34 words), not read as covered.
- 13 Dec 09:56 PT: sa-match 2026-12-13-v3 done and checked (independent agent agrees on every number, studies/sa-match/2026-12-13-v3/check/). Changes: barrel SA reference DT st2 when the muon has no DT st1 hits (wheel gaps, measured); prompt split (production r < 1 cm). Findings: TTbar f3 missing tracks are decays in flight (30 of 164 TTbar truth muons not prompt); cross-region matches correct; part of "no SA" is no hits or no SA in event. Open [P]: barrel |deta| < 0.2 (phi-only association shows barrel eta tail, 7/51 TTbar above 0.1), 0.1 elsewhere. Open [P]: truth muons = prompt only by default. Push still blocked (no GitHub credentials).
- 13 Dec, read about 09:58 PT, his words "1. widen deta cut 2. yes. copy the samples" (answers to the 09:56 proposals). [D] Matching windows: barrel |deta| < 0.2, overlap and endcap |deta| < 0.1, |dphi| < 0.08 all regions. [D] Truth muons are prompt only by default (production radius < 1 cm); decays in flight shown separately. [D] Copy the 19 remaining sample files (go file messages/to-cc/go-samples-pre5-muon-v1-rest.txt).
- 13 Dec 09:59 PT: 19 copies started, two workers (list lines 2-10 and 11-20), logs /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs/copy-2-10.log, copy-11-20.log. Expected about 75 min.
- 13 Dec 11:01 PT: push to GitHub works. A. Yagil set up a fine-grained token (credential.helper store) and pushed all commits up to 2f13368. From now on the session pushes after each commit.
- 13 Dec, read about 11:05 PT, his words "we can use what we have now" (copies still running). 11:08 PT: 5 probe-v7 ntuple jobs started on the copied files: SingleMuPt10 f2-5 (400 ev), SingleMuPt100 f1-3 (300), ZMM f1-3 (300) and f4-5 (200), BsToMuMu f1 (100). /ceph/users/yagil/muhlt/probe-v7/<sample>/ with inputs.txt. sa_match.py v4: windows and prompt default (step 5, 5b).
- 13 Dec 11:28 PT: sa-match v4 run on all 5 samples (studies/sa-match/2026-12-13-v4), independent check agrees on every number (check/). Open for his word: barrel deta window (0.2 misses about 4-5% of phi-associated barrel SA, all from SA eta error 0.2-0.45; 0.5 recovers them, more tracks inside). KMTF aPhi[0] ap_fixed wrap found (code-reading/). 11:28 PT: 5 probe-v8 jobs (MB2 surface) started, /ceph/users/yagil/muhlt/probe-v8/.
- 13 Dec 11:37 PT, his words: "get rid of the eta match for the barrel or make it consistent with the chamber's resolution/length. Bsmumu is challenging at low pT and will likely benefit mostly from in-out. do the two pending items as well (parallel)". Done: barrel |deta| window = 0.5 (about one DT wheel length seen from MB1), no-eta as sensitivity (studies/sa-match/2026-12-13-v5). BsToMuMu low pT: left to inside-out. Agents started 11:37 for (1) KMTF aPhi wrap: consumers, measured effect with a fixed build in /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-kmtffix, draft bug report (not posted); (2) why endcap and overlap muons lack an L1 SA.
- 13 Dec 11:52 PT: SA-loss study by agent (studies/sa-loss/2026-12-13-v1, not independently checked): endcap 168 of 169 lost SingleMu muons have a good EMTF++ track dropped by the GMT translator cut emtfRels != 127; overlap 33 of 35 lost removed by the SA ghost cleaner (needs > 1 stub) because barrel stubs carry z in cm in the eta field, so DT stubs never attach to OMTF. Rerun reproduces stored SA 284/284, 163/163, 342/342.
- 13 Dec 11:49 PT: KMTF aPhi[0] wrap study done by agent (studies/kmtf-aphi-wrap/2026-12-13-v1): only phiAtVertex changes, SA muons bit-identical; bug report drafted, not sent, needs his word; not independently checked.
- 13 Dec 11:48 PT, his words "go w all three, create fresh artifact w date/time in name". MB1 vs MB2 check done (MB1 stays, also without DT st1 hits; studies/sa-match/2026-12-13-v5/mb2-check). Page https://claude.ai/artifact/UbBb7qmzRbYBPUdLYGrGxZ (title "muhlt L1 SA to track windows 2026-12-13 11:48 PT"). v5 checked independently, all numbers agree (11:46 PT). Open: the one SingleMuPt100 barrel miss (truth DT st2 phi vs track MB1 phi differ 0.15 at 100 GeV).

- 13 Dec 12:04 PT: his words "record all issues found and put on one slide each. we will repeort all results together. try to see if can bypass GMT offending cuts." ISSUES.md and deck https://claude.ai/artifact/NFkcNcrtQvasGL4u9dcz5F made. SA-loss agent asked to build a bypass of the two GMT cuts and measure gain and fakes.

- 13 Dec 12:07 PT: his "go" (12:05) to the independent recomputations of the SA-loss study and the KMTF study: two fresh agents running. Issues deck v2 after fresh-reader objections.

- 13 Dec 12:10 PT: both recomputations agree (sa-loss/2026-12-13-v1/check, kmtf-aphi-wrap/2026-12-13-v1/check). Lost-track breakdown differs by 1-2 muons from the "near" definition; deck uses the check numbers. New: fix does not help KMTF displaced tracks. Deck v2 marked checked.

- 13 Dec 12:15 PT: GMT bypass study done by agent (studies/sa-loss/2026-12-13-v2-bypass, not checked); slide 6 of the issues deck. His rule 12:15 "whenever idle, report and state what is the status and what are the things you could be doing yourself or with agents". 12:12 PT: probe-v8 jobs singlemupt100 f4to5 and bstomumu f2 started.

- 13 Dec 12:17 PT, his words "run 1 w agent / run 2 w agent / do 3 w agent / 4 is odd but not important now": agents started for (1) independent recompute of the GMT bypass, (2) bypass SA list (relevance >= 120 + barrel stub eta from z) into the ntuple as l1sb (probe-v9) and window study v6 stored vs bypass, (3) duplicate cleaning by stub position in the bypass cleaner. (4) file-to-file loss difference: not now.

- 13 Dec 12:25 PT, his words "yes to both. agents. prepare a simple set of slides with one for each issue as part of a presentation of the muHLT overall. launch the real bypass test. agent. yes to both proposals. agent(s)". Read as: joint report draft, BsToMuMu with the last file, probe-v9 window check when ready, muHLT overview deck with one slide per issue, real bypass recomputation from the EDM outputs and truth ntuples. Agents started 12:26 for the bypass test, the report draft (reports/), the overview deck; the probe-v9 agent was told to add the last BsToMuMu file.

- 13 Dec 12:33 PT: duplicate-cleaning study done (agent, not checked, studies/sa-loss/2026-12-13-v3-dedup): cause confirmed (KMTF stubs vs their hybrid copies never equal); new option interStubDPhiMax removes all KMTF-OMTF duplicates, unmatched SA per event 0.188->0.118 SingleMu, 0.223->0.104 ZMM, 0.130->0.095 TTbar, 1 found muon lost in ZMM. Tolerance (0.001 rad recommended) and use in probe-v9 need his word.

- 13 Dec 12:34 PT: real bypass check done (studies/sa-loss/2026-12-13-v2-bypass/check2): agrees on all variants except r0 SingleMu endcap 440/444 vs 439/444. Issues deck bypass slide marked checked. Overview deck https://claude.ai/artifact/HXLAbpjajiggJ1prGT4zhL (agent draft), fresh reader running; report draft fresh reader running.

- 13 Dec 12:43 PT, his answers: "1. no" to "whether the status lines and the Running now box stay on slides" (check status moves to speaker notes, "not checked" stays next to unchecked numbers); "4. the last two" to the three wording choices in the report draft (kept "we do not know why the cut is set at 127" and "we consider the eta fix the better repair"; struck "a threshold chosen with the EMTF++ developers", now "Replace the equality with a lower threshold."). Issues deck now 2026-12-13-v3.

- 13 Dec 12:46 PT, his words "no plots tio justify cuts. or failures. or dup cut." Three plot agents started 12:47: windows (studies/sa-match/2026-12-13-v5/plots), failures and bypass (studies/sa-loss/2026-12-13-plots), dedup tolerance (studies/sa-loss/2026-12-13-v3-dedup/plots). Report v2 reader done 12:46, v3 being written.

- 13 Dec 13:08 PT, his answers to my 13:00 questions: "1. agree" (agent first finds why 31 barrel-edge SA muons have eta off by 0.5-1.0 before the barrel window choice 0.5 vs none), "2. try it but I want to see the plot justifying it" (duplicate cleaning at 0.001 rad into the ntuple bypass list; show him the tolerance plot), "3. yes" (independent check of the duplicate numbers and of the 31 barrel muons).

- 13 Dec 13:11 PT, his words "I want all plots in artifacts". All plots on one page https://claude.ai/artifact/KxobK1RcxCMjpmXg8t7RFr ("muhlt plots 2026-12-13 13:15 PT", source pages/plots-2026-12-13/index.html); new plots get added there.

- 13 Dec 13:16 PT: independent check of the duplicate cleaning agrees on every number (studies/sa-loss/2026-12-13-v3-dedup/check). New: removed unmatched BMTF SA are mostly wrong-eta (opposite sign) duplicates of overlap muons. Deck reader of overview v3 done 13:14, fixes going into overview v4 / issues v5.

- 13 Dec 13:19 PT: cause of the barrel SA eta errors found (agent, not checked, studies/sa-match/2026-12-13-barrel-eta): DT theta slope k cast to ap_int<16> at L1TPhase2GMTBarrelStubProcessor.cc:146 wraps for |k| >= 1 (truth |eta| above about 0.86); KMTF SA eta = 0.03602*kSlope+0.6684 follows it. At truth |eta| >= 0.8, 115 of 173 barrel SA are outside 0.5 in eta (94 beyond 1.0). New emulator issue 5. Independent check launched (his "3. yes" of 13:07).

- 13 Dec 13:20 PT, his words "barrel 0.5 is ok": barrel |deta| window stays 0.5 (answering keep 0.5 or no eta cut given the slope wrap). Also "I see no slide #s": CSS-counter page numbers do not show in the Slides viewer, being fixed.

- 13 Dec 13:24 PT: the barrel slope wrap is confirmed by an independent check (studies/sa-match/2026-12-13-barrel-eta/check): 63/66 opposite-sign SA eta at truth |eta| 0.9-1.0, 90 of 97 on the predicted wrap line.

- 13 Dec 13:25 PT, his words "can do 1": causal test of the slope wrap (clamp k at line 146, rerun GMT on 500 SingleMuPt10), agent started.

- 13 Dec 13:41 PT: overview deck v4 (35 slides, "muHLT overview 2026-12-13-v4 13:38 PT") and issues deck v5 (18 slides) published with written-in slide numbers, issue 5, per-region plots, dedup tolerance plots, reader fixes. Barrel loss 35/279 SingleMuPt10 looked at (studies/sa-loss/2026-12-13-barrel-loss, not checked, cause not understood). Plots page updated 13:33.

- 13 Dec 13:42 PT: clamp test (agent, not checked, studies/sa-match/2026-12-13-barrel-eta/clamp-test): clamping k removes all opposite-sign barrel SA at truth |eta| 0.8-1.3 (31 -> 0) but 20 prompt KMTF SA at truth |eta| 0.85-1.06 are lost (inferred: Kalman update rejected when kSlope leaves 16 bits, KMTFCore.cc 1108). Clamp alone is not a usable fix.

- 13 Dec 13:46 PT, A. Yagil, answering my 13:46 list (1 BsToMuMu wording, 2 fresh reader, 3 barrel loss, 4 clamp check + verbose rerun + add to decks): "yours on bsmumu / fresh reader / dig into barrel losses / yes and lets review results when done". Done: overview v4 slide 5 now reads "BsToMuMu at low pT is the weak spot. Below 5 GeV most muons have no SA muon (17 of 207 have one), and the window keeps 15 of those 17." Launched: fresh reader of overview v4 + issues v5; barrel-loss dig (35/279 SingleMuPt10); independent check of the clamp test; verbose KMTF rerun of 2 lost events. Clamp result goes into decks, plots page and report after the check, then reviewed with him.

- 13 Dec 13:49 PT, A. Yagil, answering "is it a good time to restart?" (my answer: not now, 5 agents running; let reader, clamp check, clamp rerun and bypass ntuple finish, report them, write the handoff, then restart; barrel-loss dig may outlive the session and leaves its results in studies/sa-loss/2026-12-13-barrel-loss-v2/): "we do as you suggested".

- 13 Dec 13:53 PT: clamp test CHECKED by independent recomputation (clamp-test/check/): rows above 0.9, 307 vs 287 truth muons, 20 lost (truth |eta| 0.852-1.063, 19 of 20 wrong-sign in the release), 173 stubs differ only in eta2, forward SA identical. Study per-bin table counted SA muons (331), check counts truth muons (307); per-truth table added (per_truth_table.txt) and equals the check. Verbose KMTF (not checked): all 8 lost muons in 4 events rejected at KMTFCore.cc 1108-1111 ("kSlope has saturated"). Clamp alone trades wrong-sign SA for lost SA. To review with him before it goes into decks/report.
- 13 Dec, read 14:32 PT, his words "lets resolve and finalize in-out" then "then we swich to out-in. dont mix" (answer to my 14:32 question, outside-in or inside-out). I first read this as inside-out first (wrong). Corrected by his next words, 14:33 PT, "ok. so out-in first". [D] Finalize Path B outside-in first, then switch to inside-out. The two are kept apart (separate studies, notes and slides).
- 13 Dec, read 14:36 PT, his words "do 1 and list criteria for this. check also dup removel. for both of the above, show the key plot that defines the choivce. 3. agree. 4. yes for the proposed test. summarize results. 5. agree. both" (answer to my 14:33 outside-in issue list). [D]
  1. Independent check of the SA-list window results (release l1sa, bypass l1sb in probe-v9, bypass + dedup l1sb in probe-v10), with criteria for the choice listed to him, and a key plot that defines the choice.
  2. Same for duplicate removal: independent check and a key plot.
  3. OMTF window surface: ME2, with MB1 when the track has no ME2 position (my proposal, agreed), measured.
  4. Held-out test of the windows (chosen on part of the events, tested on the rest), results summarized.
  5. Truth rule for the barrel: report both, dR < 0.1 and "true track inside the windows".
  14:38 PT: two agents started. Check agent (blind, lists as A/B/C) writes studies/sa-match/2026-12-13-check-lists/. Work agent (key plots, OMTF MB1 fallback, held-out test, both truth rules) writes studies/sa-match/2026-12-13-v8-choice/.
- 13 Dec 14:50 PT: blind check of the SA lists done (studies/sa-match/2026-12-13-check-lists, prompt-only run: run-prompt.log, table-prompt.csv). First run counted displaced SA too (my brief omitted kind == 0), kept as run.log. Prompt-only run agrees with v6-bypass and v7-bypass-dedup on every count compared (truth muons with an R1 SA, found R1, per sample, region, list), including dedup losses SingleMuPt100 1, ZMM 2, BsToMuMu barrel 4 + overlap 2 (the handoff line "3 barrel" was wrong; the v7 table says 120->116). CHECKED for R1. R2 numbers are new (checker only) until the v8 worker gives them.
- 13 Dec, read 14:47 PT, his words "extend a bit the cut beyond the edge for dups? BSmumu are indeed the weakest here. then checker" (answer to my 14:46 check report). My reading, told to him: protect the barrel edge from dedup, keep the bmtf SA for |eta| > X_lo and remove its omtf partner instead, scan X_lo 0.5-0.8, offline emulation on the ntuples; sent to the v8 worker as an addition to item 2. Then a blind checker on the v8 results.
- 13 Dec 14:56 PT: v8 choice study done (agent; studies/sa-match/2026-12-13-v8-choice, pushed). Item 1 found counts R1 and R2 agree with the blind check on all 90 cells (CHECKED). Dedup lost muons agree with the check (CHECKED). Item 2b (edge band scan): no X keeps the lost muons and removes the duplicates; keeping KMTF instead loses many overlap muons. Item 3 OMTF MB1 fallback: +6 BsToMuMu barrel, +3 overlap (bypass), loses none. Item 4: windows hold on held-out events. Items 2b, 3, 4 NOT CHECKED; blind check started 14:57, writes studies/sa-match/2026-12-13-check-v8. Page "muhlt outside-in choices 2026-12-13 14:58 PT" https://claude.ai/artifact/VCxKQ1yuUZArkq41cEtWDB (sources ~/csa28/muhlt/pages/outside-in-choice-2026-12-13). Note: the v8 worker used pkill -f on its own wait loop; agent briefs now forbid kill/pkill.
- 13 Dec 15:04 PT: blind check of v8 items 2b, 3, 4 done (studies/sa-match/2026-12-13-check-v8). Agrees with v8 on every number compared: ekeep and eswap lost and duplicates at every X, OMTF fallback gains (10 muons, all BsToMuMu, none lost), held-out counts. Items 1-4 of the outside-in choice are now CHECKED. The checker tried to read a file outside its brief (denied by permissions, nothing read) and reported it. Page updated. Waiting for his word: bypass list, plain dedup with 9 losses, OMTF MB1 fallback, windows kept; eta-sign dedup idea untested.
- 13 Dec, read 15:09 PT, his words "1. use bypass 2. plain dedup 3. 3. keep but check stay w current windows. post blind test agree summarize issues, decisions, results in a few slides. NOT verbose. not drwoning in weeds. simple bulet points no fluff graphics can do the proosed test" (answer to my 15:05 proposals). [D] Outside-in: bypass list (assumes the L1 fixes, release list stays the reference); plain dedup (9 barrel-edge muons lost accepted); OMTF window ME2 with MB1 fallback kept ("keep but check": blind check already agrees, 15:04); windows unchanged. Do: a few plain bullet slides (issues, decisions, results), and the eta-sign dedup test (agent).
- 13 Dec 15:11 PT: summary deck "muHLT outside-in summary 2026-12-13-v1", 6 plain bullet slides (cover, path, L1 issues, decisions, results, open): https://claude.ai/artifact/8YUgEBxNiU4hHewtmtH2Pf (sources decks/muhlt-outside-in-summary-2026-12-13-v1; published from a copy in ~/csa28/muhlt/decks because the publish tool reads only the working folder). Eta-sign dedup test agent started 15:09, writes studies/sa-loss/2026-12-13-v4-dedup-etasign. Fresh reader on the deck started 15:11.
- 13 Dec 15:17 PT: eta-sign dedup test done (agent, NOT CHECKED; studies/sa-loss/2026-12-13-v4-dedup-etasign). No sign rule works: all 9 lost pairs and all 107 duplicate pairs have the same eta sign; keep-KMTF-on-same-sign recovers the 9 but loses 55; keep-both recovers the 9 but leaves all 109 duplicates. Plain dedup (his 15:09 decision) stands. My brief had a cut-off rule text; the agent filled in rules b-d itself and says so. Deck slide 6 updated.
- 13 Dec 15:29 PT: his words "slides are good for this part. next show what we did with the two paths, performance comparisons etc." Answered: Path A vs Path B never compared. Proposed design for the comparison (per prompt truth muon found by A, by B outside-in with release L1 list and with fixed list, both; Path A truth match dR < 0.05 at vertex after looking at the distribution; denominator all prompt truth muons pT > 2, |eta| < 2.4; no trigger threshold, no L1 accept yet; fakes from TTbar only; resolution and timing later). WAITING for his word on choices 1-5.
- 13 Dec 16:57 PT (read), his words "ok for proposed comparison, clarify that one is the choisen on / 1. ok / 2. yes for denom / 3. ok w 3. we can show turn on curves at some points... add minbias / 4. yes for fakes. / 5. ok to add later / no cavweat as path B will not either / go ahead..". Decided: Path A match dR < 0.05 after looking at the distribution. Denominator all prompt truth muons pT > 2, |eta| < 2.4. No threshold and no L1 accept for either path, no caveat needed. Turn-on curves at a few thresholds (proposed 5, 10, 20 GeV). Extra objects from TTbar, and MinBias to be added (copy size goes to him first). Resolution and timing later. Path B shown with both lists, the fixed list with dedup and OMTF fallback labelled as the chosen setup. Design note studies/compare-ab/2026-12-13-v1/DESIGN.md, going to a fresh agent for checking before the run. Quick look at 16:58: hltPhase2L3Muons empty in 25-30% of muon events, all with only 2-5 GeV L1 tracker muons, read as no seed [I] (WRONG, corrected 17:02: the true muons are barrel, release barrel L1 tracker muon efficiency 25-35% vs 96-97% endcap, an anomaly to dig into, not checked).
- 13 Dec 17:13 PT (read), his words "1-5 OK." to the 17:02 choices: (1) prompt = radius < 1 cm in the denominator, TTbar split by mother W/Z/tau vs b/c hadron; (2) one found rule for both paths, dR < 0.05 at the vertex to the HLT muon or the Path B track, track truth link shown too; (3) main like-for-like is Path A vs Path B with the release L1 list, chosen setup also shown, labelled as carrying the L1 fixes; (4) Path B prompt L1 SA only, each track once; (5) second HLT muon on the same truth muon = duplicate, separate from extras. Then "get drafting a proper set of summary slides": comparison run launched, deck setup slides drafted, result slides only from checked numbers. MinBias copy not yet answered.
- 13 Dec 17:17 PT (read), his words "yes to copy." to "copy 5 MinBias files (about 75 GB) ... and then run 5 probe ntuple jobs". Copy started 17:18 (code/samples/samples-pre5-minbias-v1.txt, log /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs/copy-minbias-v1.log, go file messages/to-cc/go-samples-pre5-minbias-v1.txt). The ntuple jobs are not yet answered. Draft deck "muHLT paths comparison 2026-12-13-v1" https://claude.ai/artifact/G5XMaSiQfJd7zPvdpYcAsH (setup slides only).
- 13 Dec 17:21 PT: comparison done, studies/compare-ab/2026-12-13-v1 (README.md, per_muon_*.csv, plots), code code/analysis/compare_ab_v1*.py. Reproduction of v8 passed. NOT CHECKED. Headline candidates: barrel A 20-35% vs B ~90%+; endcap A ahead of B release list (SingleMuPt10 425/444 vs 274/444); BsToMuMu endcap A 365/479 vs B chosen 155/479 (B loses below ~10 GeV, ceiling 99.6%); TTbar extras per event A 0.76 vs B 0.22-0.24. Independent recomputation offered.
- 13 Dec 17:30 PT (read), his words "do all of those" to: independent recomputation of the comparison counts, the 5 probe ntuple jobs on MinBias after the copy (machine load checked first), and redrawing the comparison plots for the deck.

## Where files are
- L1 SA matching: studies/sa-match/2026-12-13-v3 (latest; v1, v2 earlier) (per_muon.csv per sample), page https://claude.ai/artifact/3QvHyMxZdwa8BUmRHxB3KE , ntuples /ceph/users/yagil/muhlt/probe-v7/, code commit f886e65. Page files copied to ~/csa28/muhlt/pages/ for publishing.
- dR probe and missing L1, latest 2026-12-12-v5 (studies/dr-probe/2026-12-12-v5, ntuples /ceph/users/yagil/muhlt/probe-v6/, adds muon sim hits and L1 track truth per truth muon). Earlier 2026-12-12-v4 (ntuples probe-v5). Page https://claude.ai/artifact/MCEt1zyAmArM5Z7MiHM5ma ; files studies/dr-probe/2026-12-12-v1/ ; ntuples /ceph/users/yagil/muhlt/probe-v3/
- muhlt release area: /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5
- Record repo: ~/csa28/exchange/muhlt (IHateLinus/csa28-muhlt)
- Work area: ~/csa28/muhlt
