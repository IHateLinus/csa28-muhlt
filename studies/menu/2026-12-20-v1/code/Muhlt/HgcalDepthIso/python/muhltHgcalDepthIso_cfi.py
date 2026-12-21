import FWCore.ParameterSet.Config as cms

# HGCAL isolation of muons per TOPCLUS depth (muhlt, 20 Dec 2026). Computes and stores values, no cut (A. Yagil: cone, veto, threshold and
# pileup correction are "a tuning step. not for now"). Placeholders: cone 0.3, no veto, no cluster threshold, no pileup correction, ET,
# muon direction at the vertex. Reads the TOPCLUS per-depth clusters under the labels they have in the menu. This file loads nothing else
# (the menu defines hltTopclusPFClusters and its tower map, and the depth meaning comes from that tower map).
# candidates: today's release muon candidates for the first integration, muhlt's own (muhltL3Muons) once they are in the menu.
muhltHgcalDepthIso = cms.EDProducer('MuhltHgcalDepthIso',
    candidates = cms.InputTag('hltPhase2L3MuonCandidates'),
    clusters = cms.VInputTag(cms.InputTag('hltTopclusPFClusters', 'EM1'), cms.InputTag('hltTopclusPFClusters', 'EM2'),
                             cms.InputTag('hltTopclusPFClusters', 'HAD1'), cms.InputTag('hltTopclusPFClusters', 'HAD2')),
    names = cms.vstring('em1', 'em2', 'had1', 'had2'),
    drVeto = cms.vdouble(0., 0., 0., 0.),
    drMax = cms.vdouble(0.3, 0.3, 0.3, 0.3),
    minEnergy = cms.vdouble(-1., -1., -1., -1.),
    useEt = cms.bool(True),
    # pileup subtraction (20 Dec 2026): label of a HgcalTowerRhoProducer module (HLTPileup/TowerRho), '' = off (default, as before).
    # When on, also writes '<name>Sub' and 'sumSub'. rhoNames: its depth instances, rhoScale: per-depth scale (see HLTPileup/TowerRho).
    rho = cms.string(''),
    rhoNames = cms.vstring('EM1', 'EM2', 'HAD1', 'HAD2'),
    rhoScale = cms.vdouble(1., 1., 1., 1.)
)
