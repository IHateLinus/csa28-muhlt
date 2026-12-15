"""Time the muon local reconstruction of the Phase-2 HLT menu HLT_75e33 (CMSSW_20_1_0_pre5), module by module.
A. Yagil 15 Dec 2026: "30ms was my thumb. I want to see what it is when we do it." Go 12:05 PT "yes to the 2-4 jobs proposed".
The 7 modules are taken unchanged from HLTrigger/Configuration/python/HLT_75e33/modules (HLTMuonlocalrecoSequence):
CSC rechits + segments, DT rechits + segments, GEM rechits + segments, RPC rechits. Input = simulated digis, as in the menu.
FastTimerService writes per-module times to a JSON file and the log.
usage: cmsRun time_muon_localreco_cfg.py inputFiles=file:a.root,... maxEvents=N jsonOut=out.json
"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('jsonOut', 'timing.json', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'FastTimer JSON')
opts.parseArguments()

process = cms.Process('MUTIME', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 50
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')

# EventSetup as the menu has it, the CSC indexer and channel mapper cfi files (all the local reco needs beyond the GlobalTag), from HLTrigger/Configuration/python/HLT_75e33/eventsetup (ES producers and sources).
import os, importlib, HLTrigger.Configuration.HLT_75e33.eventsetup as _es
for f in sorted(os.listdir(list(_es.__path__)[0])):
    if f.endswith('_cfi.py') and any(t in f for t in ('CSCChannelMapper', 'CSCIndexer')):
        m = importlib.import_module('HLTrigger.Configuration.HLT_75e33.eventsetup.' + f[:-3])
        for k, v in vars(m).items():
            if isinstance(v, (cms.ESProducer, cms.ESSource, cms.ESPrefer)) and not hasattr(process, k):
                setattr(process, k, v.clone() if hasattr(v, 'clone') else v)

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                            inputCommands=cms.untracked.vstring('keep *', 'drop *_hlt*_*_*'))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options = cms.untracked.PSet(numberOfThreads=cms.untracked.uint32(1), numberOfStreams=cms.untracked.uint32(1),
                                     wantSummary=cms.untracked.bool(True))

from HLTrigger.Configuration.HLT_75e33.modules.hltCsc2DRecHits_cfi import hltCsc2DRecHits
from HLTrigger.Configuration.HLT_75e33.modules.hltCscSegments_cfi import hltCscSegments
from HLTrigger.Configuration.HLT_75e33.modules.hltDt1DRecHits_cfi import hltDt1DRecHits
from HLTrigger.Configuration.HLT_75e33.modules.hltDt4DSegments_cfi import hltDt4DSegments
from HLTrigger.Configuration.HLT_75e33.modules.hltGemRecHits_cfi import hltGemRecHits
from HLTrigger.Configuration.HLT_75e33.modules.hltGemSegments_cfi import hltGemSegments
from HLTrigger.Configuration.HLT_75e33.modules.hltRpcRecHits_cfi import hltRpcRecHits
for n in ['hltCsc2DRecHits', 'hltCscSegments', 'hltDt1DRecHits', 'hltDt4DSegments', 'hltGemRecHits', 'hltGemSegments', 'hltRpcRecHits']:
    setattr(process, n, globals()[n].clone())
process.muLocal = cms.Path(process.hltCsc2DRecHits + process.hltCscSegments + process.hltDt1DRecHits + process.hltDt4DSegments
                           + process.hltGemRecHits + process.hltGemSegments + process.hltRpcRecHits)

process.load('HLTrigger.Timer.FastTimerService_cfi')
process.FastTimerService.writeJSONSummary = True
process.FastTimerService.jsonFileName = opts.jsonOut
process.FastTimerService.enableDQM = False
process.FastTimerService.printEventSummary = False
process.FastTimerService.printRunSummary = False
process.FastTimerService.printJobSummary = True
