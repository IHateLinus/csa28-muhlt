"""Chain "today": HLT_IsoMu24_FromL1TkMuon of the menu HLT_75e33 (CMSSW_20_1_0_pre5), modules unchanged.
Two paths in one job. A module runs once per event whichever path asks first.
  HLT_IsoMu24_FromL1TkMuon  the menu path with its filters. Its trigger result gives, event by event, how far the path goes.
  noFilter                  the same modules in the same order without the filters, so every module runs on every event.
The time of the path WITH filters is then the sum of the modules up to the filter that stopped it (analysis step).
No muon module reads a filter output (checked in the menu), so running without filters does not change a module.
Stored HLT products are dropped on input, everything named hlt* is made again.
usage: cmsRun today_cfg.py inputFiles=file:a.root,... maxEvents=N jsonOut=out.json rootOut=out.root
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.SequenceVisitors import ModuleNodeVisitor
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
import common

opts = common.options()
process = cms.Process('MUTODAY', Phase2C26I13M9)
common.setup(process, opts, ['keep *', 'drop *_hlt*_*_*'])
process.load('HLTrigger.Configuration.HLT_75e33_cff')

nodes = []
process.HLT_IsoMu24_FromL1TkMuon.visit(ModuleNodeVisitor(nodes))
seq, seen = None, set()
for m in nodes:
    if m.label_() in seen or isinstance(m, cms.EDFilter):
        continue
    seen.add(m.label_())
    seq = m if seq is None else seq + m
process.noFilter = cms.Path(seq)

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.rootOut),
    outputCommands=cms.untracked.vstring('drop *', 'keep *_hltPhase2L3Muons_*_MUTODAY', 'keep *_hltPhase2L3MuonsNoID_*_MUTODAY',
        'keep *_hltPhase2L3MuonCandidates_*_MUTODAY', 'keep *_hltL2MuonsFromL1TkMuon_*_MUTODAY', 'keep *_TriggerResults_*_MUTODAY'))
process.outPath = cms.EndPath(process.out)
process.schedule = cms.Schedule(process.HLT_IsoMu24_FromL1TkMuon, process.noFilter, process.outPath)
common.timer(process, opts)
process.prune()
