# Blind recompute of the V5 PF muon table, 22 Dec 2026 18:11 PT
Input: studies/menu/2026-12-20-v1/out/blind-v5/muons_ABC.csv. Key (held back from the checker): A = muhlt with MuhltGlobalFit V5 (outlier cut 25), B = release HLT, C = muhlt V4.
Checker: fresh agent, Opus 5.5, skill loaded, own script count.py (here). Rerun by this session at 18:12 PT, same output.
Result: every number of out/globalfit_result_v5oc25_zmm15.md's same-muons table is reproduced (barrel N 845, A 701, B 701, C 680, 2/2 discordant, McNemar p = 1.0; endcap N 747, 745/745/744; loose 699/705 and 683/665; 2-chamber failures 134/134 and 2/2).
Its point 1 (isLoose = 1 with isMuon = 0 in the barrel) is not an inconsistency: PFMuonAlgo isMuon = GlobalTight or TrackerTight or Isolated, isLooseMuon = GlobalLoose or TrackerLoose (PFMuonAlgo.cc lines 104 and 108, pre5), separate tests. The task text "loose muon test" suggested a subset, my wording.
