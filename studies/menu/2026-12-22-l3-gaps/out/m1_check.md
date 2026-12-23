# M1 check: Mu50, TriMu_10_5_5_DZ, IsoMu20 on our muons against the release, 22 Dec 2026, NOT CHECKED
menu_cfg morePaths=1 (commit acf01ba), build menu-v1-type2-pre5, fixL1=1, lostFixes=1 (menu default), type2 off. One ZMM file (040171cf, 82 events), one MinBias file (001505d3, 100 events). Jobs /ceph/users/yagil/muhlt/menu-v1-type2-pre5/morepaths-acf01ba-fixL1-1, rc 0, 21:34-21:39 PT.

| sample | path | events | release | ours | both | release only | ours only |
|---|---|---|---|---|---|---|---|
| zmm | IsoMu24_FromL1TkMuon | 82 | 45 | 46 | 45 | 0 | 1 |
| zmm | Mu37_Mu27_FromL1TkMuon | 82 | 18 | 18 | 18 | 0 | 0 |
| zmm | Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon | 82 | 37 | 37 | 37 | 0 | 0 |
| zmm | Mu50_FromL1TkMuon | 82 | 8 | 8 | 8 | 0 | 0 |
| zmm | TriMu_10_5_5_DZ_FromL1TkMuon | 82 | 0 | 0 | 0 | 0 | 0 |
| zmm | IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1 | 82 | 0 | 1 | 0 | 0 | 1 |
| zmm | LEG_IsoMu20 | 82 | 0 | 1 | 0 | 0 | 1 |
| mb | IsoMu24_FromL1TkMuon | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | Mu37_Mu27_FromL1TkMuon | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | Mu50_FromL1TkMuon | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | TriMu_10_5_5_DZ_FromL1TkMuon | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1 | 100 | 0 | 0 | 0 | 0 | 0 |
| mb | LEG_IsoMu20 | 100 | 0 | 0 | 0 | 0 | 0 |

IsoMu20: 1 ZMM event has the L1 seed pPuppiTauTkMuon42_18. The release muon leg passes pT 20 and fails the ECAL isolation 0.41 (TrigReport, zmm.log). Ours has no calorimeter isolation (his 20 Dec decision) and passes; the tau leg passes too.
TriMu: no event fires in either sample (no three-muon sample). Mu50 8 = 8 on ZMM. The three paths of v1 are unchanged (45/46, 18/18, 37/37).
Code: studies/menu/2026-12-20-v1/code/menu_cfg.py (morePaths), ana_morepaths.py.
