"""Baseline L1-independent standalone muon (SA), timed module by module (15 Dec 2026).
A. Yagil 15 Dec ~12:12 PT "make our own SA and time that"; option 1 = existing CMSSW pieces, no L1 seed:
offline muon local reco (muonlocalreco) -> segment seeds (ancientMuonSeed) -> standalone fit (standAloneMuons).
All definitions from the release (Configuration.StandardSequences.Reconstruction_cff), nothing changed.
usage: cmsRun time_sa_cfg.py inputFiles=file:a.root,... maxEvents=N jsonOut=out.json
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('jsonOut', 'timing.json', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'FastTimer JSON')
opts.parseArguments()

process = cms.Process('SATIME', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 50
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                            inputCommands=cms.untracked.vstring('keep *', 'drop *_hlt*_*_*'))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options = cms.untracked.PSet(numberOfThreads=cms.untracked.uint32(1), numberOfStreams=cms.untracked.uint32(1),
                                     wantSummary=cms.untracked.bool(True))

# Inputs: simulated digis, as the HLT menu reads them (the offline defaults read unpacked digis, not run here).
process.csc2DRecHits.wireDigiTag = 'simMuonCSCDigis:MuonCSCWireDigi'
process.csc2DRecHits.stripDigiTag = 'simMuonCSCDigis:MuonCSCStripDigi'
process.dt1DRecHits.dtDigiLabel = 'simMuonDTDigis'
process.rpcRecHits.rpcDigiLabel = 'simMuonRPCDigis'
process.gemRecHits.gemDigiLabel = 'simMuonGEMDigis'
process.saPath = cms.Path(process.muonlocalreco + process.ancientMuonSeed + process.standAloneMuons)

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string('sa_out.root'),
                               outputCommands=cms.untracked.vstring('drop *', 'keep *_standAloneMuons_*_SATIME',
                                                                    'keep *_ancientMuonSeed_*_SATIME', 'keep recoGenParticles_genParticles_*_*'))
process.outPath = cms.EndPath(process.out)

process.load('HLTrigger.Timer.FastTimerService_cfi')
process.FastTimerService.writeJSONSummary = True
process.FastTimerService.jsonFileName = opts.jsonOut
process.FastTimerService.enableDQM = False
process.FastTimerService.printEventSummary = False
process.FastTimerService.printRunSummary = False
process.FastTimerService.printJobSummary = True
