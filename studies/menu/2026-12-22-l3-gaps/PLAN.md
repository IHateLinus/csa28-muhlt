# L3 gaps, muhlt plan, 22 Dec 2026 21:2x PT

Answer to the master's message of 21:15 PT (his words "muhlt L3 gaps."), which relays ~/csa28/hltmenu/muhlt/l3-readers-v1.md (commit 76649b1, config reading, not checked).
Nothing here is run yet. Every step that runs jobs or changes the menu waits for his word, as marked.
Type numbers below are DESIGN.md's (1 L1 tracker muon, 2 L1 standalone, 3 no L1, 4 displaced).

## What the filters need
- Every L3 filter (HLTMuonTrkL1TkMuFilter) matches to an L1 tracker muon of its seed. So only type 1 can pass a muon filter.
- Types 2, 3 and 4 never pass a muon filter. They matter only where PF reads the muons (the 11 PF-only paths and the tau leg of IsoMu20).
- So the order is: the three missing muon paths need type 1 only, and type 2 matters for PF only.

## Gap 1. Mu50, TriMu_10_5_5_DZ, the IsoMu20 muon leg
- How. Clones of the release filters reading muhltL3Muons, as done for the three paths in menu_cfg.py. IsoMu20 leg gets our track isolation 0.25 and the HGCAL depth isolation, as IsoMu24.
- Things to check. Mu50: our chi2 < 2.04 cut is lifted above 200 GeV only, so 50-200 GeV muons keep it. TriMu: legs at 5 GeV and |eta| < 2.5 are inside our ptMin 3. IsoMu20: L1 seed pPuppiTauTkMuon42_18 is a different seed, the filter just names it.
- Check. Decisions per event against the release on ZMM 81 events and MinBias 100 events, the check-2 method. 2 one-thread jobs, about 10 minutes. We have no three-muon sample, so TriMu efficiency cannot be measured, only its rate on MinBias and its equality where the muons are equal.
- Who. muhlt adds the paths to menu_cfg.py and checks them. The menu session copies them into customiseMuhlt.py (its file).
- When. After the type 2 checks, or now if he prefers. About 1 hour of my work plus the 2 jobs. Needs his word on the order.

## Gap 2. IsoMu24 ECAL and HCAL isolation filters
- Not a gap of the code. Left out by his decision of 20 Dec ("agree", read 11:20 PT): first menu version with our track isolation only, release calorimeter isolation filters out.
- 21 Dec, his "agree (a) record check later": barrel stays track < 0.25, joint tuning with ECAL and HCAL PF later.
- When. Comes back with that joint tuning. Needs his word on when. Cost not estimated yet.

## Gap 3. Type 4 (displaced in DESIGN.md) not needed by any path
- Agreed by the config reading. His order of 12:4x PT stands: type 2, then the displaced type, in the menu code. Their use is PF and offline, not the muon filters.

## Gap 4. Does PF accept our muons
- Partly known. The helper read MuhltPromptMuons c4416d2, which has no fits and no arbitration. Since then MuhltGlobalFit V5 (code/Muhlt/GlobalFit) adds standalone and global fits and the release's chamber search and arbitration.
- [M, checked blind 18:12 PT, reviews/check-v5-pf-2026-12-22] PFMuonAlgo test on full ZMM, same muons, fixed L1. Barrel PF muon 701 = 701 of 845, endcap 745 = 745 of 747.
- Not known yet. (a) customiseMuhlt.py's switch does not include MuhltGlobalFit, so the menu as switched today feeds PF nothing of ours. (b) PF run end to end with our muons in its 6 input modules (PF block linking, PUPPI, jets, MET, taus) has never been run. (c) Type 2 muons through the PF test, planned after the type 2 checks.
- How. Step A: deliver MuhltPromptMuons V3 plus MuhltGlobalFit V5 to the menu session with a cfi, one commit. Step B: a test config where the 6 PF modules read the GlobalFit output, run on ZMM and one jet sample, compare per event PF muons, PF MET, AK4 PUPPI jets and HPS taus with the release on the same events.
- Cost. Step A about 1 hour, no jobs. Step B about 2 hours of my work plus about 4 one-thread jobs under 1 hour. The jet sample needs his choice (ttbar or QCD, whichever RelVal exists in pre5 D128 PU200, to be checked).
- When. After type 2. Step B is a new study and needs his word.

## Proposed order
1. Type 2 larger check (16 jobs, waits his word), 52259 rebuild (his word), type 2 PF test.
2. Gap 1 paths and Gap 4 step A (no jobs beyond 2 short ones).
3. Gap 4 step B, PF end to end.
4. Displaced type.
5. Gap 2 calorimeter isolation with the joint tuning.
