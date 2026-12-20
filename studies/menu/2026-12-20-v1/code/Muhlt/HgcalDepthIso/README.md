# Muhlt/HgcalDepthIso, HGCAL isolation of muons per TOPCLUS depth (muhlt, 20 Dec 2026)
A. Yagil 20 Dec 12:44 PT, "add such a producer", after asking whether the release HGCAL isolation uses depths (it sums CE-E and CE-H
layer clusters and the filter cuts on the total).

To use: copy Muhlt/HgcalDepthIso into the src/ of a CMSSW_20_1_0_pre5 area and run scram b. It needs only release packages (FWCore,
DataFormats ParticleFlowReco, RecoCandidate, Common, Math), so any area based on CMSSW_20_1_0_pre5 builds it.
process.load('Muhlt.HgcalDepthIso.muhltHgcalDepthIso_cfi') and put process.muhltHgcalDepthIso after the muon candidates and after
hltTopclusPFClusters. The cfi loads nothing else.

## What it computes
For each muon candidate and each cluster collection d, the sum of cluster ET (energy if useEt is false) of clusters with energy above
minEnergy[d] and drVeto[d] <= dR < drMax[d]. dR is taken between the cluster (eta, phi) and the candidate (eta, phi) at the vertex,
with no propagation to the calorimeter (as the release MuonHLTHGCalLayerClusterIsolationProducer). No cut, no pileup correction.

## Products
edm::AssociationMap<edm::OneToValue<reco::RecoChargedCandidateCollection, float>>, the type the release calorimeter isolation
producers write and HLTMuonGenericFilter reads. One per collection, instance = names[d] ("em1", "em2", "had1", "had2"), and the sum
over the collections (no instance name).
Reading them in FWLite: iterating the map in python returns stale values across events. Use map(), as code/amap.py of
studies/menu/2026-12-20-v1 does.

## Inputs (cfi defaults)
- candidates: hltPhase2L3MuonCandidates (release muons, first integration). muhlt's own muhltL3Muons later.
- clusters: hltTopclusPFClusters EM1, EM2, HAD1, HAD2 (hgcal thread). The depth meaning is set by the tower map of the job. In the menu
  (A. Yagil, "ok w depth of 8. can fine tune later if needed"): EM1 = CE-E layers 1-10, EM2 = from 11, HAD1 = CE-H layers 1-7,
  HAD2 = from CE-H layer 8. muhlt's own tests used hgcal package v1-b17cfb1a28b, where HAD2 starts at CE-H layer 13.

## Placeholders, all to be tuned later
Cone 0.3 in every depth, no veto, no cluster threshold, no pileup correction, ET. His words: "that is a tuning step. not for now.
note as needed later."

## Checks (studies/menu/2026-12-20-v1/out), same code
- check_depthiso.txt: run on the release ECAL PF clusters (hltParticleFlowClusterECALUnseeded) with the release ECAL cone (0.3, no
  veto), candidates hltPhase2L3MuonCandidates, 20 ZMM PU200 events. Equal to the release ECAL isolation for 35 of 35 muons.
- check_topclus.txt: the four depth sums recomputed in python from the kept TOPCLUS clusters, 15 events with TOPCLUS, muhlt muons.
  120 of 120 muon-depth values equal (largest difference 1e-6 GeV).
Not checked independently.
