# sa-loss: rerun the Phase-2 endcap/overlap L1 muon chain from the stored digis of the RelVal GEN-SIM-DIGI-RAW,
# with the release (CMSSW_20_1_0_pre5) module configurations from L1Trigger/Configuration/python/SimL1Emulator_cff.py.
# Chain: CSC LCTs for EMTF (from simMuonCSCDigis) + RPC rechits + GE0 pseudo stubs -> simEmtfDigisPhase2 (EMTF++),
#        simOmtfPhase2Digis (from stored DT/CSC TPs and RPC digis), l1tKMTFMuonsGmt (from stored l1tStubsGmt:kmtf),
#        l1tFwdMuonsGmt (translator, stored l1tStubsGmt:tps), l1tSAMuonsGmt (ghost cleaner).
# Stored l1tStubsGmt are used (not rerun). Output: EDM file with the rerun products and the stored ones needed for comparison.
# usage: cmsRun rerun_l1mu_cfg.py inputFiles=file:a.root,file:b.root maxEvents=N outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('eventsToProcess', '', VarParsing.multiplicity.list, VarParsing.varType.string, 'run:lumi:evt list')
opts.parseArguments()

process = cms.Process('SALOSS', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 10
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')  # same GT as the muhlt probe ntuples

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
if opts.eventsToProcess:
    process.source.eventsToProcess = cms.untracked.VEventRange(*opts.eventsToProcess)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1

# Release module configurations (same cfis as L1Trigger/Configuration/python/SimL1Emulator_cff.py). Loading the whole
# SimL1Emulator_cff fails under cmsRun here (needs HGCAL_noise_fC from the digi configuration), so the modules are taken one by one.
process.load('CalibMuon.CSCCalibration.CSCL1TPLookupTableEP_cff')  # CSC TP LUTs, as loaded by L1Trigger/L1TMuon/simDigis_cff
from L1Trigger.L1TMuonEndCapPhase2.simCscTriggerPrimitiveDigisForEMTF_cfi import simCscTriggerPrimitiveDigisForEMTF
from L1Trigger.L1TMuonEndCapPhase2.rpcRecHitsForEMTF_cfi import rpcRecHitsForEMTF
from L1Trigger.L1TMuonEndCapPhase2.simEmtfDigisPhase2_cfi import simEmtfDigisPhase2
process.simCscTriggerPrimitiveDigisForEMTF = simCscTriggerPrimitiveDigisForEMTF.clone()
process.rpcRecHitsForEMTF = rpcRecHitsForEMTF.clone()
process.simEmtfDigisPhase2 = simEmtfDigisPhase2.clone(Verbosity=0)
# GE0 pseudo trigger stubs (era has phase2_GE0, so EMTF++ reads ge0TriggerConvertedPseudoDigis), as in L1TGEM me0TriggerPseudoDigis_cff
from L1Trigger.L1TGEM.me0TriggerPseudoDigis_cff import gemRecHits, gemSegments
from L1Trigger.L1TGEM.me0TriggerConvertedPseudoDigis_cfi import ge0TriggerConvertedPseudoDigis
process.gemRecHits = gemRecHits.clone()
process.gemSegments = gemSegments.clone()
process.ge0TriggerConvertedPseudoDigis = ge0TriggerConvertedPseudoDigis.clone()
# OMTF phase 2 (inputs stored in the RAW)
from L1Trigger.L1TMuonOverlapPhase2.simOmtfPhase2Digis_cfi import simOmtfPhase2Digis
process.simOmtfPhase2Digis = simOmtfPhase2Digis.clone()
# GMT, as in SimL1Emulator_cff, from the stored l1tStubsGmt (process HLT)
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtKMTFMuons, gmtFwdMuons, gmtSAMuons
process.l1tKMTFMuonsGmt = gmtKMTFMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'kmtf', 'HLT'))
process.l1tFwdMuonsGmt = gmtFwdMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'tps', 'HLT'))
process.l1tSAMuonsGmt = gmtSAMuons.clone(
    barrelPrompt=cms.InputTag('l1tKMTFMuonsGmt', 'prompt', 'SALOSS'),
    barrelDisp=cms.InputTag('l1tKMTFMuonsGmt', 'displaced', 'SALOSS'),
    forwardPrompt=cms.InputTag('l1tFwdMuonsGmt', 'prompt', 'SALOSS'),
    forwardDisp=cms.InputTag('l1tFwdMuonsGmt', 'displaced', 'SALOSS'))
process.l1tFwdMuonsGmt.emtfTracks = cms.InputTag('simEmtfDigisPhase2', '', 'SALOSS')
process.l1tFwdMuonsGmt.omtfConstrSAMs = cms.InputTag('simOmtfPhase2Digis', 'constrCands', 'SALOSS')
process.l1tFwdMuonsGmt.omtfUnconstrSAMs = cms.InputTag('simOmtfPhase2Digis', 'unconstrCands', 'SALOSS')
print('gemRecHits digi label:', process.gemRecHits.gemDigiLabel, ' GE0Enabled', process.simEmtfDigisPhase2.GE0Enabled, 'ME0Enabled', process.simEmtfDigisPhase2.ME0Enabled)

process.t = cms.Task(process.simCscTriggerPrimitiveDigisForEMTF, process.rpcRecHitsForEMTF, process.gemRecHits,
                     process.gemSegments, process.ge0TriggerConvertedPseudoDigis, process.simEmtfDigisPhase2,
                     process.simOmtfPhase2Digis, process.l1tKMTFMuonsGmt, process.l1tFwdMuonsGmt, process.l1tSAMuonsGmt)
process.p = cms.Path(process.l1tSAMuonsGmt, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_SALOSS',
        'drop *_gemRecHits_*_SALOSS', 'drop *_gemSegments_*_SALOSS', 'drop *_rpcRecHitsForEMTF_*_SALOSS',
        'keep *_l1tSAMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT',
        'keep *_simCscTriggerPrimitiveDigis_MPCSORTED_HLT',
        'keep *_simEmtfDigis_*_HLT', 'keep *_simOmtfDigis_*_HLT',
        'keep *_genParticles_*_*', 'keep *_g4SimHits_MuonCSCHits_*'))
process.e = cms.EndPath(process.out)
