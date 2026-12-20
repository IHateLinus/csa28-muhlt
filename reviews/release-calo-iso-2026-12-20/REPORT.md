# Why the release calorimeter isolation rejects the backgrounds so strongly
Review of studies/iso/2026-12-19-pf-calo-iso, 20 Dec 2026, 09:15 PT (clock read). Model Opus 5.5. how-ayagil-works SKILL.md 19932 bytes, dated 1 Jan 1980 (the synced copy carries no real date). NOT CHECKED by an independent recomputation.

## Bottom line
- The release decision is read correctly. It is the release modules, run on the same release muon, with the release cut formula. No missing values, no event-level decision, no defaults leaking in.
- Its strong rejection is a muon pT effect. The release sums have no pileup subtraction, no energy threshold and include the muon's own deposit and charged-hadron energy. The cut is a fixed fraction of the muon pT. So a muon below about 10 GeV fails almost always, signal or background.
- The backgrounds in the table are soft (median pT 4 to 8 GeV, ttbar b 14 GeV). The W/Z muons are hard (median 37 GeV). That difference makes the release look strong.
- In the same pT bins the release has no clear advantage. Above 20 GeV the release keeps 31 of 90 background muons and ours keeps 25 of 90. Those are small counts.
- In the real menu these filters only see muons above 24 GeV (hltL3fL1TkSingleMu22L3Filtered24Q). For muons of 3 to 10 GeV the "release decision" is the release formula used outside the range the path applies it to.
- The equal-efficiency matching is inclusive in pT. The two cuts shape the W/Z efficiency differently. The release loses soft W/Z muons, 7 of 20 kept at 5-10 GeV. Ours loses hard ones, 402 of 454 kept above 30 GeV, where the release keeps 446.

## 1. The release calorimeter isolation in HLT_75e33 (HLT_IsoMu24_FromL1TkMuon)
Release CMSSW_20_1_0_pre5 at /cvmfs/cms.cern.ch/el10_amd64_gcc15/cms/cmssw/CMSSW_20_1_0_pre5/src, called REL below.

Path (REL/HLTrigger/Configuration/python/HLT_75e33/paths/HLT_IsoMu24_FromL1TkMuon_cfi.py) [M]
- hltL3fL1TkSingleMu22L3Filtered24Q, then the ECAL, HCAL, HGCAL iso producers, then filters ECAL 0.41, HCAL 0.40, HGCAL 4.70 chained on each other, then track isolation (cut 0.07, dz 0.25).
- The first iso filter takes candTag hltL3fL1TkSingleMu22L3Filtered24Q (modules/hltL3crIsoL1TkSingleMu22L3f24QL3pfecalIsoFiltered0p41_cfi.py). So in the release only muons above 24 GeV are ever tested.

ECAL, modules/hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000_cfi.py [M]
- MuonHLTEcalPFClusterIsolationProducer. Input hltParticleFlowClusterECALUnseeded (all ECAL PF clusters of the event, ECAL barrel only in Phase 2).
- drMax 0.3, drVetoBarrel 0, drVetoEndcap 0, etaStrip 0, energyBarrel 0, energyEndcap 0, doRhoCorrection False.
- C++ REL/RecoEgamma/EgammaIsolationAlgos/src/EcalPFClusterIsolation.cc lines 58-64 and 79-97. For a RecoChargedCandidate the veto is only dR2 < drVeto2 = 0, so nothing is vetoed. Sum of cluster pT (Et) in dR < 0.3. The muon's own MIP cluster and charged-hadron clusters are included.

HCAL, modules/hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000_cfi.py [M]
- MuonHLTHcalPFClusterIsolationProducer. Input hltParticleFlowClusterHCAL (HB in Phase 2), useHF False, useEt True.
- drMax 0.3, no veto, no threshold, doRhoCorrection False.
- C++ REL/RecoEgamma/EgammaIsolationAlgos/src/HcalPFClusterIsolation.cc lines 47-71. Sum of cluster pT in dR < 0.3.

HGCAL, modules/hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00_cfi.py [M]
- MuonHLTHGCalLayerClusterIsolationProducer. Input hltMergeLayerClusters (HGCAL layer clusters).
- drMax 0.2, drVetoEM 0, drVetoHad 0.02, minEnergy and minEt 0, useEt False, doRhoCorrection False.
- C++ REL/RecoEgamma/EgammaHLTProducers/plugins/HLTHGCalLayerClusterIsolationProducer.cc lines 156-181 and REL/RecoEgamma/EgammaTools/src/HGCalClusterTools.cc lines 21-53. Sum of layer-cluster ENERGY (not Et), EM part plus hadronic part. The muon's own EM-section layer clusters are inside the cone.

Rho. The producers name hltFixedGridRhoFastjetAllCaloForEGamma but read it only when doRhoCorrection is True. It is False in all three producers and all three filters. No pileup subtraction anywhere [M].

Cut, REL/HLTrigger/Egamma/plugins/HLTGenericFilter.cc lines 197-232 (HLTMuonGenericFilter) [M]
- useEt True, so energy = candidate pT (line 126). thrRegular -1, thrOverE2 -1, thrOverE 0.41 / 0.40 / 4.70, same in barrel and endcap, one energy bin.
- Pass if sum <= -1, or sum/pT <= thrOverE, or sum/pT^2 <= -1. In effect sum/pT <= 0.41 (ECAL), 0.40 (HCAL), 4.70 (HGCAL energy).
- Written as absolute sums: at pT 5 GeV, ECAL < 2.0, HCAL < 2.0, HGCAL energy < 23.5 GeV. At pT 30 GeV, ECAL < 12.3, HCAL < 12.0, HGCAL < 141 GeV.

## 2. How the study reads the release decision
- pf_cfg.py lines 105-110 and 123 run the three release producers (cloned from the release cfi, unchanged) on hltPhase2L3MuonCandidates of process HLT, for every candidate of every event. MuhltIsoMapTable (/ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5/src/Muhlt/IsoTable/plugins/MuhltIsoMapTable.cc) writes each map value per candidate, -1 if missing with a FIXME warning [M].
- Inputs. ECAL clusters come from the stored HLT product (the rerun does not remake hltParticleFlowClusterECALUnseeded, out/check_rerun.log "MUHLTPF missing"). HCAL clusters come from the rerun, identical in count and energy to the stored ones in 5 events (check_rerun.log). HGCAL layer clusters come from the stored HLT product [M]. The jobs ran in /ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5 (the .sh files), not /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5 [M].
- Decision check. check_reliso*.log compares 27 + 21 + 57 + 74 = 179 filter decisions with the stored release filter objects, 0 differ, 5 of them are failures [M]. All are muons above 24 GeV, as the release only tests those. No test exists below 24 GeV, where the background muons are. The same code computes them, so I expect no difference [I].
- Missing values. 0 of the 150 job logs contain the "without a value" warning. 0 matched muons have any release value of -1 (look.log A, "neg 0") [M]. All 150 jobs end with rc=0 [M].
- Matching. build.py takes the nearest release L3 muon within dR 0.1 of our muon. For matched muons the median dR is 0.00 and release pT over our pT is 1.00 in every class (16-84 % 0.97-1.02 for ttbar fakes, 1.00-1.00 elsewhere) [M, look.log A]. Unmatched muons get rel_dr -1 and are left out of every column of the release tables (ana.py "m=h&(o.rel_dr>=0)") [M].
- Per-muon decision. ana.py computes rel_pass per muon from its own three values over its own release pT. No event-level filter result is used [M].
- Small differences from the release. ana.py uses strict < where the filter uses <= [M]. Effect not measured, expected negligible for floats [I].
- Even and odd. The release cuts are fixed. Our cuts are set on even events and applied to odd events [M].

## 3. Stored values of the backgrounds the release fails (odd events, matched muons)
Medians, look.log B and C [M]

| class | N | our pT | release ECAL | release HCAL | release HGCAL energy | our PF neutral > 0.5 | > 3 GeV |
|---|---|---|---|---|---|---|---|
| W/Z | 670 | 36.6 | 2.4 | 0.0 | 12.2 | 5.8 | 0.0 |
| ttbar c to mu X | 141 | 8.0 | 9.1 | 2.0 | 0.5 | 17.0 | 7.5 |
| ttbar fakes | 106 | 4.1 | 0.9 | 0.0 | 50.8 | 14.7 | 3.6 |
| MinBias fakes | 71 | 4.0 | 0.9 | 0.0 | 36.0 | 7.7 | 0.0 |
| ttbar pileup muons | 111 | 4.0 | 0.7 | 0.0 | 50.0 | 8.4 | 0.0 |
| MinBias pileup muons | 136 | 4.2 | 1.5 | 0.0 | 37.8 | 6.9 | 0.0 |
| BsToMuMu b decay | 2122 | 5.5 | 2.2 | 0.0 | 15.8 | 6.5 | 0.0 |

Sums in GeV. ECAL and HCAL medians mix barrel and endcap muons. In the endcap the ECAL and HCAL sums are 0 and the HGCAL sum carries everything.

- Pileup level [M, look.log E]. Median release sums over all matched muons, barrel, in the lowest and highest rho tercile: ECAL 4.5 to 6.0 GeV, HCAL 2.0 to 2.7 GeV. Endcap HGCAL energy 75 to 94 GeV. Pileup alone exceeds 0.41 x pT for a 5 GeV muon in the barrel (2.0 GeV) and 4.70 x pT in the endcap (23.5 GeV).
- Release pass in bins of our muon pT, look.log D [M]. Barrel, pT 0-5, 5-10, 10-20, 20-30, >30. W/Z 0/0, 5/12, 32/44, 52/54, 234/235. MinBias pileup muons 0/38, 0/23, 0/0, 0/1, 0/0. BsToMuMu 11/401, 54/507, 66/135, 6/7, 4/4. The endcap behaves the same.
- Release against ours in pT bins, all background rows of the table together, bins.log [M]. Release means track < 0.25 and release calo. Ours means 3 GeV, rho, cut 0.1688 from ana.py.

| our pT (GeV) | background N | release keeps | ours keeps | W/Z N | release keeps | ours keeps |
|---|---|---|---|---|---|---|
| 0-5 | 1229 | 22 | 618 | 3 | 0 | 0 |
| 5-10 | 1156 | 83 | 679 | 20 | 7 | 14 |
| 10-20 | 346 | 97 | 201 | 73 | 44 | 59 |
| 20-30 | 54 | 20 | 16 | 120 | 104 | 102 |
| > 30 | 36 | 11 | 9 | 454 | 446 | 402 |

- Physical or artefact. The values are real outputs of the release modules [M]. The rejection comes from the module design. Pileup energy is not subtracted, there is no threshold or veto, charged-hadron energy is included, and the HGCAL sum is energy, so it grows as cosh(eta) [M for the settings, I for the attribution]. Compared with a cut proportional to pT, that is a pT threshold of roughly 10-20 GeV [I from the table above]. It is real behaviour of the formula. It is not calorimeter isolation picking out non-isolated muons, and the path never applies it below 24 GeV.
- Our side. PF neutral only (charged removed, pileup charged handled by the dz cut of the track isolation), thresholds 2 or 3 GeV, EA x rho subtracted (EA 0.0205 for 3 GeV, so about 2.3 GeV at the median rho of 110). Most soft muons have 0 GeV of neutral above 3 GeV (median 0 for every class except ttbar b, c and fakes) [M]. So ours keeps about half the soft backgrounds.

## 4. Like with like? Everything that differs between the two sides
Same: the same muons (both sides on our muons with a release match), the same events (odd), the same W/Z count on the even half (551 of 643 kept), and the same release pT as our pT for matched muons [M].

Differs [M unless marked]
1. Inputs. Release has ECAL and HCAL PF clusters and HGCAL layer clusters, all of them, including charged-hadron energy and the muon's own deposit. Ours has PF photons and neutral hadrons only.
2. Cone. Release 0.3 for ECAL and HCAL, 0.2 for HGCAL. Ours 0.3 everywhere.
3. Veto. Release none, except 0.02 for HGCAL hadronic. Ours none in these columns (veto 0.0).
4. Threshold. Release none. Ours 2 or 3 GeV per PF candidate.
5. Pileup. Release none. Ours EA x rho for the "rho" columns, and none for "3.0, none" (a 3 GeV threshold only).
6. Quantity. Release Et for ECAL and HCAL, energy for HGCAL. Ours pT.
7. Combination. Release has three separate cuts, each a fixed fraction of pT, ANDed with our track isolation < 0.25. Ours is one sum, track + neutral, over pT. The "release" column uses OUR track isolation (cut 0.25), not the release track isolation (0.07, dz 0.25).
8. Cut setting. The release cuts are fixed menu values. Ours is tuned on the even half to the same inclusive W/Z count.
9. Operating range. The release cuts were set for muons above 24 GeV. Here they are applied to 3-10 GeV muons.
10. W/Z efficiency on the odd half. Release 601/670 (89.7 %), ours (3, rho) 577/670 (86.1 %). These are not equal on the odd half. Uncertainty not computed.
11. pT shape of the W/Z efficiency. Matched only inclusively. The release kills soft W/Z, ours loses hard W/Z (table above).
12. Acceptance. Only 670 of 965 W/Z and 106 of 384 ttbar fakes have a release match (ana.log). The matched subset is the same for both sides, but it is not all our muons [M]. ana.py notes the release misses most barrel muons (barrel L1 bug) [M, comment].

## What was not done
- No test of the release decision below 24 GeV (the release itself never takes one there).
- No uncertainties on the bin counts and no bootstrap.
- No independent recomputation. All numbers here come from my own two scripts on the stored CSVs.
- I did not look into why ours loses 52 of 454 W/Z muons above 30 GeV.
- Which pT range the comparison should be made in is a choice for A. Yagil. Either the real trigger range (above 24 GeV) or pT bins. Not decided here.

## Files
- Scripts: /home/users/yagil/csa28/muhlt/reviews/release-calo-iso-2026-12-20/code/look.py and bins.py (CMSSW python, cmsenv from /ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5).
- Output: /home/users/yagil/csa28/muhlt/reviews/release-calo-iso-2026-12-20/look.log and bins.log.
