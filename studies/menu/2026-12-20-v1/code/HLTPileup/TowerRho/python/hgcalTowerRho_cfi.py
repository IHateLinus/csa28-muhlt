import FWCore.ParameterSet.Config as cms

# HGCAL pileup density from towers of all TOPCLUS depths summed (HgcalTowerRhoProducer, 20 Dec 2026). General producer, not muon code.
# Values measured on ZMM and WToMuNu, CMSSW_20_1_0_pre5 PU200 D128, TOPCLUS hadronic 2 from CE-H layer 8, even events
# (csa28-muhlt studies/iso/2026-12-20-hgcal-depth-iso/out/rho_check.txt, NOT CHECKED independently):
#   shares: mean density of each depth over mean tower density, per band (band-major, depth order of 'names').
# Tile size 0.2 x 2pi/12 (area 0.105) and the exclusion of tiles within 0.4 of the trigger objects are the prototype's choices.
# 'exclude' lists the candidates whose tiles are left out; set it in the job (for muhlt: muhltL3Muons).
hgcalTowerRho = cms.EDProducer('HgcalTowerRhoProducer',
    clusters = cms.VInputTag(cms.InputTag('hltTopclusPFClusters', 'EM1'), cms.InputTag('hltTopclusPFClusters', 'EM2'),
                             cms.InputTag('hltTopclusPFClusters', 'HAD1'), cms.InputTag('hltTopclusPFClusters', 'HAD2')),
    names = cms.vstring('EM1', 'EM2', 'HAD1', 'HAD2'),
    etaEdges = cms.vdouble(1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 2.7, 2.9),
    nPhi = cms.uint32(12),
    shares = cms.vdouble(0.2457, 0.1593, 0.3943, 0.2007, 0.2212, 0.1596, 0.5070, 0.1122, 0.1885, 0.1487, 0.5193, 0.1435,
                         0.1427, 0.1194, 0.5686, 0.1693, 0.0916, 0.0793, 0.6267, 0.2023, 0.0668, 0.0621, 0.6086, 0.2625,
                         0.0412, 0.0406, 0.5884, 0.3299),
    exclude = cms.VInputTag(),
    excludeDR = cms.double(0.4)
)
