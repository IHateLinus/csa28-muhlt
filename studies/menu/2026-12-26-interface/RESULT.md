# Interface fixes from the check of the full menu, 26 Dec 2026

Answers the hltmenu master's message of 16:18 PT (items H6, H1, M6, L7 of iface-check-2026-12-26/report-v1.md). NOT CHECKED by a second reader.
Nothing here is in the menu or in demo-dev.

## H6, TriMu with PF on
- Unpatched S7 with HM_MUHLTPF=1 does not start. cmsRun stops at begin job, before any event, with "Unrunnable schedule": muhltL3Muons needs hltGeneralTracks, missing from the TriMu path.
- Fix: both muhlt modules go to the front of HLTParticleFlowSequence. The global fit then runs on the 12 paths that run PF and on no other path.
- Config check, 7 switch sets. Before: 6 problems in each of the 4 sets with PF on and the release TriMu, 0 in the other 3. After: 0 in all 7.
- Full menu on events, patched, PF on: 200 tt-bar and 200 Z to mumu events finish.
- Old against new order with HM_MUHLTM1=1, where the unpatched menu can run. Same 200 + 200 events: our muons, global-fit muons, PF candidates and PUPPI jets
  (number, pT, eta, phi) equal in every event, no HLT path decision differs. PF ran in 146 tt-bar and 20 Z to mumu events.

## H1, the tau path guard
customiseMuhlt in switch mode stops with an error when a path it replaces holds tauhltL1SeededPFJets. Tested with a stand-in module of that name.

## M6, unknown options
- MuhltPromptMuons and MuhltL1SeedMuFilter have fillDescriptions. An unknown parameter stops the job. Tested on MuhltPromptMuons with a misspelled option.
- Inputs, cuts and tables have no default, so a missing one stops the job. Tested on MuhltPromptMuons without gapScale.
- The on/off options (type2, oneMuonPerL1, l1Matched, debug, one-station rule) default to off. The end line of the job names type2, oneMuonPerL1 and l1Matched as used.
- The library now in demo-dev still ignores both new options without a message, until the merge.
- Not done: the other Muhlt plugins (TrackIso, GlobalFit, HgcalDepthIso) have no descriptions.
- menu_cfg.py names the V1 cuts for lostFixes=0, because the module no longer has defaults for them. That setting was not rerun.

## L7, the tables
- Muhlt/PromptMuons/data/tables-scale0.95.txt, and type2_tables.txt for type 2. Byte copies of the files used until now.
- An absolute path still works. After the merge, line 22 of customiseMuhlt.py becomes TABLES = 'Muhlt/PromptMuons/data/tables-scale0.95.txt'.

## The muons are unchanged
New library against today's earlier library, 7534 events in 7 files. All muon collections, types, L1 links and path decisions are equal, with all rules off and with all rules on.
The muons with all rules on took their tables from the package, the others from the absolute path.

## Files
code/customiseMuhlt_iface.patch (against hltmenu ddff99e), code/check_cfg.py, iface_cfg.py, same_all.py, pf_cfg.py, pf_same.py and runners. out/cfg_*, same_*, pfsame_*, merge_list.txt (sha256).
Build and job output: /ceph/users/yagil/muhlt/iface-2026-12-26. The logs pf_*.log of these runs print "rc 0" wrongly at the end, the line "Exit status" is right.
