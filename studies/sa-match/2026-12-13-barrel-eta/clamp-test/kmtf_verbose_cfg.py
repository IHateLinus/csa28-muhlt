# clamp-test: verbose KMTF on a few events, to see why the SA of these muons are lost with the k clamp.
# Reruns only the GMT stub producer (release gmtStubs_cfi, as in rerun_l1mu_stubs_cfg.py) and KMTF (verbose on, LogInfo printed)
# from the stored TPs of the RelValSingleMuPt10 RAW. Run in the ktheta area (clamped) and in the plain release area (released).
# Approved by A. Yagil 13 Dec 2026 13:46 PT (via the coordinator).
# usage: cmsRun kmtf_verbose_cfg.py inputFiles=... eventsToProcess=1:11:1083,... outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
opts = VarParsing('analysis')
opts.register('eventsToProcess', '', VarParsing.multiplicity.list, VarParsing.varType.string, 'run:lumi:evt list')
opts.parseArguments()
process = cms.Process('KVERB', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.threshold = 'INFO'
process.MessageLogger.cerr.INFO = cms.untracked.PSet(limit=cms.untracked.int32(0))
process.MessageLogger.cerr.KMTFCore = cms.untracked.PSet(limit=cms.untracked.int32(-1))
process.MessageLogger.cerr.KMTF = cms.untracked.PSet(limit=cms.untracked.int32(-1))
process.MessageLogger.cerr.FwkReport.reportEvery = 1
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                            eventsToProcess=cms.untracked.VEventRange(*opts.eventsToProcess))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))
process.options.numberOfThreads = 1
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtKMTFMuons
process.l1tStubsGmt = gmtStubs.clone()
process.l1tKMTFMuonsGmt = gmtKMTFMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'kmtf', 'KVERB'), verbose=1)
process.l1tKMTFMuonsGmt.algo.verbose = True
process.p = cms.Path(process.l1tStubsGmt * process.l1tKMTFMuonsGmt)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_KVERB'))
process.e = cms.EndPath(process.out)
