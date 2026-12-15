# l1-barrel-stub-test (muhlt, 14 Dec 2026). Rerun the GMT stub producer and the GMT tracker-muon producer from the stored
# inputs of a Phase-2 GEN-SIM-DIGI-RAW file (CMSSW_20_1_0_pre5, PU200, D128), twice in the same job on the same events.
#  (a) l1tStubsGmt + l1tTkMuonsGmt: release configuration (gmtStubs_cfi / gmtTkMuons_cfi as cloned in
#      L1Trigger/Configuration/python/SimL1Emulator_cff.py), barrelTpsEtaFromZ = False (released behaviour).
#  (b) l1tStubsGmtFix + l1tTkMuonsGmtFix: identical, except barrelTpsEtaFromZ = True (patch, see code/patch.diff):
#      barrel stubs of the "tps" collection carry eta (stub units) in eta1/eta2. The "kmtf" stubs are not used here.
# Inputs read from the file (HLT process): dtTriggerPhase2PrimitivePairDigis, dtTriggerPhase2PrimitiveDigis,
# simDtTriggerPrimitiveDigis, simCscTriggerPrimitiveDigis, simMuonRPCDigis, l1tTTTracksFromTrackletEmulation:Level1TTTracks.
# Process setup copied from studies/sa-match/2026-12-13-barrel-eta/clamp-test/rerun_l1mu_stubs_cfg.py, whose stub rerun
# reproduced the stored stubs exactly (era Phase2C26I13M9, D128 geometry, GT auto:phase2_realistic_T35).
# usage: cmsRun rerun_tkmu_cfg.py inputFiles=file:a.root maxEvents=N outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.parseArguments()

process = cms.Process('L1TEST', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 10
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
process.options.numberOfStreams = 1

from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
# (a) released
process.l1tStubsGmt = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(False))
process.l1tTkMuonsGmt = gmtTkMuons.clone(srcStubs=cms.InputTag('l1tStubsGmt', 'tps', 'L1TEST'))
# (b) patched stub eta
process.l1tStubsGmtFix = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True))
process.l1tTkMuonsGmtFix = gmtTkMuons.clone(srcStubs=cms.InputTag('l1tStubsGmtFix', 'tps', 'L1TEST'))

process.t = cms.Task(process.l1tStubsGmt, process.l1tTkMuonsGmt, process.l1tStubsGmtFix, process.l1tTkMuonsGmtFix)
process.p = cms.Path(process.l1tTkMuonsGmt + process.l1tTkMuonsGmtFix, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_L1TEST',
        'keep *_l1tTkMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT',
        'keep *_genParticles_*_*'))
process.e = cms.EndPath(process.out)
