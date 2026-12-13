# Rerun the Phase-2 barrel KMTF from the stored GMT stubs (l1tStubsGmt:kmtf) of a RelVal GEN-SIM-DIGI-RAW file
# and save the KMTF tracks, the SA muons it makes, the stored GMT SA/KMTF muons and the gen particles.
# Run once with the release cmsRun (released code) and once in CMSSW_20_1_0_pre5-kmtffix (aPhi wrap fixed).
# usage: cmsRun kmtf_rerun_cfg.py inputFiles=file:... maxEvents=-1 outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
opts = VarParsing('analysis')
opts.parseArguments()
process = cms.Process('KMTFRERUN')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 10
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
from L1Trigger.Phase2L1GMT.gmtKMTFMuons_cfi import gmtKMTFMuons
process.kmtfRerun = gmtKMTFMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'kmtf'))
process.p = cms.Path(process.kmtfRerun)
process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring('drop *',
        'keep *_kmtfRerun_*_KMTFRERUN',
        'keep *_l1tSAMuonsGmt_*_*', 'keep *_l1tKMTFMuonsGmt_*_*',
        'keep recoGenParticles_genParticles_*_*'))
process.e = cms.EndPath(process.out)
