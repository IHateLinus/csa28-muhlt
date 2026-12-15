"""Chain "new" (stand-ins for A. Yagil's design), nothing filtered, no L1.
  a. the 7 muon local reconstruction modules of the menu, unchanged
  b. muhltIoMuons: all hltGeneralTracks (read from the file) matched to the segments, the release tracker-muon builder
     with the settings of code/Muhlt/Probe/test/probe_cfg.py (|dx| < 3 cm, no pull cut, track pT > 2 as in the release)
     muhltIoMuonsPt3: the same with track pT > 3 (the design value). Extra line, NOT in the sum. Runs last.
  c. ancientMuonSeed + standAloneMuons of the release (offline standalone muon), reading the hits and segments of a.
  d. cone sums: not timed.
usage: cmsRun new_cfg.py inputFiles=file:a.root,... maxEvents=N jsonOut=out.json rootOut=out.root
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import FWCore.ParameterSet.Config as cms
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
import common

opts = common.options()
process = cms.Process('MUNEW', Phase2C26I13M9)
# Keep the stored global tracks and the clusters they point to, drop every other HLT product (so no stored segment is read).
common.setup(process, opts, ['keep *', 'drop *_hlt*_*_*', 'keep *_hltGeneralTracks_*_*', 'keep *_hltSiPixelClusters_*_*',
                             'keep *_hltSiPhase2Clusters_*_*'])
process.load('Configuration.StandardSequences.Accelerators_cff')  # resolves the @alpaka modules to CPU
process.load('Configuration.StandardSequences.Reconstruction_cff')
process.load('TrackPropagation.SteppingHelixPropagator.SteppingHelixPropagatorAny_cfi')
process.load('TrackingTools.TrackAssociator.DetIdAssociatorESProducer_cff')

M = 'HLTrigger.Configuration.HLT_75e33.modules.'
localreco = ['hltCsc2DRecHits', 'hltCscSegments', 'hltDt1DRecHits', 'hltDt4DSegments', 'hltGemRecHits', 'hltGemSegments', 'hltRpcRecHits']
for n in localreco:
    setattr(process, n, getattr(importlib.import_module(M + n + '_cfi'), n).clone())

from HLTrigger.Configuration.HLT_75e33.modules.hltPhase2L3MuonsNoID_cfi import hltPhase2L3MuonsNoID
process.muhltIoMuons = hltPhase2L3MuonsNoID.clone(
    inputCollectionLabels=cms.VInputTag('hltGeneralTracks'),
    inputCollectionTypes=cms.vstring('inner tracks'),
    maxAbsPullX=cms.double(0.0),
    maxAbsDx=cms.double(3.0))
process.muhltIoMuons.TrackExtractorPSet.inputTrackCollection = cms.InputTag('hltGeneralTracks')  # not used, fillIsolation False
process.muhltIoMuonsPt3 = process.muhltIoMuons.clone(minPt=cms.double(3.0))

process.ancientMuonSeed.CSCRecSegmentLabel = 'hltCscSegments'
process.ancientMuonSeed.DTRecSegmentLabel = 'hltDt4DSegments'
for p in (process.standAloneMuons.STATrajBuilderParameters.FilterParameters, process.standAloneMuons.STATrajBuilderParameters.BWFilterParameters):
    p.CSCRecSegmentLabel = 'hltCscSegments'
    p.DTRecSegmentLabel = 'hltDt4DSegments'
    p.GEMRecSegmentLabel = 'hltGemRecHits'
    p.RPCRecSegmentLabel = 'hltRpcRecHits'

seq = None
order = localreco + ['muhltIoMuons', 'ancientMuonSeed', 'standAloneMuons', 'muhltIoMuonsPt3']
if os.environ.get('MUHLT_PT3_FIRST') == '1':  # pilot only: is the pT > 3 copy cheaper because it runs second?
    order = localreco + ['muhltIoMuonsPt3', 'ancientMuonSeed', 'standAloneMuons', 'muhltIoMuons']
for n in order:
    m = getattr(process, n)
    seq = m if seq is None else seq + m
process.newChain = cms.Path(seq)

process.out = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.rootOut),
    outputCommands=cms.untracked.vstring('drop *', 'keep *_muhltIoMuons_*_MUNEW', 'keep *_muhltIoMuonsPt3_*_MUNEW',
                                         'keep *_standAloneMuons_*_MUNEW', 'keep *_ancientMuonSeed_*_MUNEW'))
process.outPath = cms.EndPath(process.out)
process.schedule = cms.Schedule(process.newChain, process.outPath)
common.timer(process, opts)
process.prune()
