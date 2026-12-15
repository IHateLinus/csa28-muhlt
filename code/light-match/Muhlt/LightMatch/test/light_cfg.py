"""Time the light matching on the stored global tracks, after the release DT and CSC local reconstruction. Job setup of studies/timing/2026-12-15-two-chains.
usage: cmsRun light_cfg.py inputFiles=... maxEvents=N jsonOut=out.json"""
import sys, importlib
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/code')
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
import common
opts = common.options()
process = cms.Process('MULIGHT', Phase2C26I13M9)
common.setup(process, opts, ['keep *', 'drop *_hlt*_*_*', 'keep *_hltGeneralTracks_*_*', 'keep *_hltSiPixelClusters_*_*', 'keep *_hltSiPhase2Clusters_*_*'])
process.load('Configuration.StandardSequences.Accelerators_cff')
process.load('Configuration.StandardSequences.Reconstruction_cff')
M = 'HLTrigger.Configuration.HLT_75e33.modules.'
seq = None
for n in ['hltCsc2DRecHits', 'hltCscSegments', 'hltDt1DRecHits', 'hltDt4DSegments']:
    setattr(process, n, getattr(importlib.import_module(M + n + '_cfi'), n).clone()); seq = getattr(process, n) if seq is None else seq + getattr(process, n)
process.muhltLightMatch = cms.EDProducer('MuhltLightMatch', tracks=cms.InputTag('hltGeneralTracks'), dtSegments=cms.InputTag('hltDt4DSegments'), cscSegments=cms.InputTag('hltCscSegments'),
    ptMin=cms.double(3.0), tables=cms.string('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-match/out/tables-pilot3.txt'))
process.p = cms.Path(seq + process.muhltLightMatch); process.schedule = cms.Schedule(process.p)
common.timer(process, opts)
process.prune()
