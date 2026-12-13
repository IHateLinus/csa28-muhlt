# L1 muon emulator issues found by muhlt (CMSSW_20_1_0_pre5)

Recorded 13 Dec 2026 on A. Yagil's word ("record all issues found and put on one slide each. we will repeort all results together", 11:53 PT). Not reported to anyone yet. Deck: https://claude.ai/artifact/NFkcNcrtQvasGL4u9dcz5F (sources in decks/l1-emulator-issues-2026-12-13-v2, after a fresh-reader check).

1. EMTF relevance cut. Phase2L1TGMTFwdMuonTranslator.cc:131 keeps EMTF++ tracks only with emtfRels == 127. 168 of 169 lost endcap muons (SingleMuPt10, 500 ev) had a good EMTF++ track dropped there. Study: studies/sa-loss/2026-12-13-v1. Independently checked (check/ in the study).
2. Barrel stub eta field holds z in cm (L1TPhase2GMTBarrelStubProcessor.cc:179), so the |deta| < 0.3 stub association in the translator (233-235) never attaches DT stubs to OMTF candidates, and SAMuonCleaner.cc:48 (stubs > 1) removes them. 33 of 35 lost overlap muons. Study: studies/sa-loss/2026-12-13-v1. Independently checked (check/ in the study).
3. KMTF aPhi[0] = 5.653 wraps to 1.653 in ap_fixed<15,2> (KMTFCore.cc:570). Only KMTFTrack::phiAtVertex changes. Study: studies/kmtf-aphi-wrap/2026-12-13-v1, draft report there. Independently checked (check/ in the study).
4. Smaller wraps in the same step: aPhiB[0] at KMTFCore.cc:582, bPhiB[0] at 584 (overwritten, no effect), 16-bit product phi11 for |K| > 19820 (1 track per sample). Same study.
Open observations (not established as issues): endcap loss at |eta| 2.0-2.2 differs between files; EMTF++ pT often far off; one 100 GeV barrel muon with a 7.2 GeV SA built from DT st2 hits 75 cm off its path (explained, studies/sa-match/2026-12-13-v5/mb2-check/s100_event36_muon0.txt).

Bypass (13 Dec 12:13 PT, agent, studies/sa-loss/2026-12-13-v2-bypass, not independently checked): copy of the GMT translator and cleaner
with the cuts as parameters, in /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5-gmtbypass. Relevance >= 120 takes SingleMu endcap from
275/444 to 411/444 at little extra unmatched SA; no relevance cut 439/444 but about 0.8-0.95 unmatched SA per event. Barrel stub
eta from z and station radius takes SingleMu overlap 99/133 -> 130/133, ZMM 57/78 -> 78/78. Duplicates grow (OMTF and KMTF of the
same muon are not cleaned because hybrid and KMTF stubs never compare equal).
