"""Check 1b of the menu plan (20 Dec 2026): MuhltPromptMuons and MuhltTrackIso (cut 0.25) on stored events. Copy of check1_cfg.py with the isolation added.
Old header: Check 1 of the menu plan (20 Dec 2026): module MuhltPromptMuons alone on stored events. Copy of studies/timing/2026-12-16-module-v3/code/n_cfg.py with the module of version 1.
Old header: COPY of two-paths-consistent/code/n_cfg.py with the module version 3 (16 Dec 2026). Path N as one chain: muon unpacking, hits and segments of the release, our own matching with the direction cut. Nothing filtered, no L1 needed to run.
The L1 match for the trigger decision is a label on the muon, made in the same module. Job setup of studies/timing/2026-12-15-two-chains/code/common.py.
Global tracks (hltGeneralTracks) and L1 tracker muons are read from the file. The unpackers are the three modules of the menu path. Their output is not used, the menu's
hit reconstruction reads the simulated digis, the same in path R. They are run because real data need them.
usage: cmsRun n_cfg.py inputFiles=... maxEvents=N jsonOut=out.json rootOut=out.root"""
import sys, importlib
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/code')
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
import common
opts = common.options()
process = cms.Process('MUN', Phase2C26I13M9)
common.setup(process, opts, ['keep *', 'drop *_hlt*_*_*', 'keep *_hltGeneralTracks_*_*', 'keep *_hltSiPixelClusters_*_*', 'keep *_hltSiPhase2Clusters_*_*'])
process.load('Configuration.StandardSequences.Accelerators_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')
M = 'HLTrigger.Configuration.HLT_75e33.modules.'
seq = None
for n in ['hltMuonCSCDigis', 'hltMuonDTDigis', 'hltMuonGEMDigis', 'hltCsc2DRecHits', 'hltCscSegments', 'hltDt1DRecHits', 'hltDt4DSegments', 'hltGemRecHits', 'hltGemSegments', 'hltRpcRecHits']:
    setattr(process, n, getattr(importlib.import_module(M + n + '_cfi'), n).clone()); seq = getattr(process, n) if seq is None else seq + getattr(process, n)
process.muhltMuons = cms.EDProducer('MuhltPromptMuons', maxChi2=cms.double(2.04), chi2PtMax=cms.double(200.), tracks=cms.InputTag('hltGeneralTracks'), dtSegments=cms.InputTag('hltDt4DSegments'), cscSegments=cms.InputTag('hltCscSegments'),
    l1TkMuons=cms.InputTag('l1tTkMuonsGmt'), ptMin=cms.double(3.0), l1PtMin=cms.double(2.0), l1DR=cms.double(0.025), timeWindow=cms.double(12.5), timeOffsetDT=cms.double(-0.014), timeOffsetCSC=cms.double(-0.174),
    tables=cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/out/tables-scale0.95.txt'))
process.muhltIso = cms.EDProducer('MuhltTrackIso', candidates=cms.InputTag('muhltMuons'), tracks=cms.InputTag('hltGeneralTracks'), coneDR=cms.double(0.3), trackPtMin=cms.double(0.8), maxDz=cms.double(0.05), cut=cms.double(0.25))
process.pathN = cms.Path(seq + process.muhltMuons + process.muhltIso)
process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.rootOut), outputCommands=cms.untracked.vstring('drop *', 'keep *_muhltMuons_*_MUN', 'keep *_muhltIso_*_MUN'))
process.outPath = cms.EndPath(process.out)
process.schedule = cms.Schedule(process.pathN, process.outPath)
common.timer(process, opts)
process.prune()
