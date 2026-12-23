# Working point B in the menu: prepared config, build and checks (23 Dec 2026). Nothing built or run until the master says so.

Decisions: his 11:44 PT "good call" (WP B, release R03 tracks) and 11:51 PT "I'd go with .1 for both" (relayed by hltmenu).
Config: studies/menu/2026-12-20-v1/code/Muhlt/TrackIso/python/releaseR03.py, function workingPointB(process, cut=0.1, dropHgcal=True).
  Sets muhltIso025: releaseR03 = True, TrackExtractorPSet = MIsoTrackExtractorBlock on hltGeneralTracks / hltOnlineBeamSpot, cut 0.1 for all eta (hgcal, endcapCut, endcapEtaMin, hgcalCut removed).
  Both IsoMu24 and IsoMu20+tau filters read muhltIso025. muhltIso040 (Mu17_Mu8, 0.4) unchanged.
  Endcap HGCAL depth cut dropped (his 12:05 PT "y", track only everywhere). muhltHgcalIso is removed from the HLT_ paths (IsoMu24, IsoMu20+tau)
  and stays only in our diagnostic path muhltEveryEvent. Its inputs (HGCAL rechit towers, tower rho) are left in place, not checked.
  Call to add in customiseMuhlt.py (the master's file), e.g. behind HM_MUHLTR03=1:
    from Muhlt.TrackIso.releaseR03 import workingPointB; workingPointB(process)
Build (demo-dev, by the master): copy our Muhlt/TrackIso over demo-dev src/Muhlt/TrackIso. It differs today in plugins/MuhltTrackIso.cc,
  plugins/BuildFile.xml (adds PhysicsTools/IsolationAlgos) and the new python/ folder. Then scram b -j 8 in demo-dev (one package.
  The new python folder needs scram b to be linked). No jobs may run in demo-dev during the build.
Config check done (python only, no event processing): code/check_wpB.py on the 11:12 integration dump, out/check_wpB_t2off.txt.
  muhltIso025 changed as above, muhltIso040 unchanged, filter readers as listed, muhltHgcalIso left with no reader (rerun 12:0x PT).
Checks proposed after the build (each needs the master's go):
  1. Equality. 200 ZMM events, workingPointB on. Per muon, muhltIso025:value times track pT against muhltGlobalMuons isolationR03().sumPt
     for the same track. Expect equal to float precision. 1 job, 1 thread.
  2. The 7-sample integration test as today, with workingPointB on. Path counts of IsoMu24 and IsoMu20+tau against off, and prompt
     efficiency and background rejection against the ROC values for cut 0.1.
Note: the filter labels still say TrkIso0p25. Renaming them is cosmetic and not done.
