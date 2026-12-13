# clamp-test (sa-match 2026-12-13-barrel-eta): copy of sa-loss code/rerun_l1mu_cfg.py, changed to also rerun the GMT stub
# producer (l1tStubsGmt, release gmtStubs_cfi, same parameters as the stored HLT module) from the stored DT/CSC/RPC TPs,
# and to feed KMTF and the forward translator from the rerun stubs. Process name KTHETA. Run once in the plain release area
# (released code) and once in CMSSW_20_1_0_pre5-ktheta (k clamp at L1TPhase2GMTBarrelStubProcessor.cc:146).
# Original header:
# sa-loss: rerun the Phase-2 endcap/overlap L1 muon chain from the stored digis of the RelVal GEN-SIM-DIGI-RAW,
# with the release (CMSSW_20_1_0_pre5) module configurations from L1Trigger/Configuration/python/SimL1Emulator_cff.py.
# Chain: CSC LCTs for EMTF (from simMuonCSCDigis) + RPC rechits + GE0 pseudo stubs -> simEmtfDigisPhase2 (EMTF++),
#        simOmtfPhase2Digis (from stored DT/CSC TPs and RPC digis), l1tKMTFMuonsGmt (from stored l1tStubsGmt:kmtf),
#        l1tFwdMuonsGmt (translator, stored l1tStubsGmt:tps), l1tSAMuonsGmt (ghost cleaner).
# (sa-loss original: stored l1tStubsGmt were used. Here they are rerun, see the top.) Output: EDM file with the rerun products and the stored ones needed for comparison.
# usage: cmsRun rerun_l1mu_cfg.py inputFiles=file:a.root,file:b.root maxEvents=N outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('eventsToProcess', '', VarParsing.multiplicity.list, VarParsing.varType.string, 'run:lumi:evt list')
opts.parseArguments()

process = cms.Process('KTHETA', Phase2C26I13M9)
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
# GMT, as in SimL1Emulator_cff, from the rerun l1tStubsGmt (process KTHETA)
from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtKMTFMuons, gmtFwdMuons, gmtSAMuons
process.l1tStubsGmt = gmtStubs.clone()
process.l1tKMTFMuonsGmt = gmtKMTFMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'kmtf', 'KTHETA'))
process.l1tFwdMuonsGmt = gmtFwdMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'tps', 'KTHETA'))
process.l1tSAMuonsGmt = gmtSAMuons.clone(
    barrelPrompt=cms.InputTag('l1tKMTFMuonsGmt', 'prompt', 'KTHETA'),
    barrelDisp=cms.InputTag('l1tKMTFMuonsGmt', 'displaced', 'KTHETA'),
    forwardPrompt=cms.InputTag('l1tFwdMuonsGmt', 'prompt', 'KTHETA'),
    forwardDisp=cms.InputTag('l1tFwdMuonsGmt', 'displaced', 'KTHETA'))
process.l1tFwdMuonsGmt.emtfTracks = cms.InputTag('simEmtfDigisPhase2', '', 'KTHETA')
process.l1tFwdMuonsGmt.omtfConstrSAMs = cms.InputTag('simOmtfPhase2Digis', 'constrCands', 'KTHETA')
process.l1tFwdMuonsGmt.omtfUnconstrSAMs = cms.InputTag('simOmtfPhase2Digis', 'unconstrCands', 'KTHETA')
print('gemRecHits digi label:', process.gemRecHits.gemDigiLabel, ' GE0Enabled', process.simEmtfDigisPhase2.GE0Enabled, 'ME0Enabled', process.simEmtfDigisPhase2.ME0Enabled)

process.t = cms.Task(process.l1tStubsGmt, process.simCscTriggerPrimitiveDigisForEMTF, process.rpcRecHitsForEMTF, process.gemRecHits,
                     process.gemSegments, process.ge0TriggerConvertedPseudoDigis, process.simEmtfDigisPhase2,
                     process.simOmtfPhase2Digis, process.l1tKMTFMuonsGmt, process.l1tFwdMuonsGmt, process.l1tSAMuonsGmt)
process.p = cms.Path(process.l1tSAMuonsGmt, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_KTHETA',
        'drop *_gemRecHits_*_KTHETA', 'drop *_gemSegments_*_KTHETA', 'drop *_rpcRecHitsForEMTF_*_KTHETA',
        'keep *_l1tSAMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT', 'keep *_l1tKMTFMuonsGmt_*_HLT', 'keep *_l1tFwdMuonsGmt_*_HLT',
        'keep *_dtTriggerPhase2PrimitivePairDigis_*_HLT',
        'keep *_simCscTriggerPrimitiveDigis_MPCSORTED_HLT',
        'keep *_simEmtfDigis_*_HLT', 'keep *_simOmtfDigis_*_HLT',
        'keep *_genParticles_*_*', 'keep *_g4SimHits_MuonCSCHits_*'))
process.e = cms.EndPath(process.out)

# ---- barrel-loss-v2 additions (13 Dec 2026) ----
# Same chain as the clamp-test config, released code (plain CMSSW_20_1_0_pre5 area), run only on the events with a lost
# barrel muon. Adds: KMTF verbose (producer verbose=1, algo verbose=True) and barrel stub verbose=1, printed via LogInfo;
# keeps the DT sim hits, the DT phase-2 phi/theta TPs and the KMTF tracks for the per-muon dump (dump_chain.py).
opts_verbose = True
process.l1tKMTFMuonsGmt.verbose = cms.int32(1)
process.l1tKMTFMuonsGmt.algo.verbose = cms.bool(True)
process.l1tStubsGmt.Barrel.verbose = cms.int32(1)
process.l1tStubsGmt.verbose = cms.int32(1)
process.MessageLogger.cerr.threshold = 'INFO'
process.MessageLogger.cerr.INFO = cms.untracked.PSet(limit=cms.untracked.int32(-1))
process.MessageLogger.cerr.FwkReport.reportEvery = 1
process.out.outputCommands += ['keep *_g4SimHits_MuonDTHits_*', 'keep *_dtTriggerPhase2PrimitiveDigis_*_HLT',
                               'keep *_simDtTriggerPrimitiveDigis_*_HLT', 'keep SimTracks_g4SimHits_*_*']
