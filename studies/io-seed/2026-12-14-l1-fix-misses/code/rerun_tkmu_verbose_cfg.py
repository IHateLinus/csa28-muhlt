# l1-fix-misses (muhlt, 14 Dec 2026). Copy of studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/code/rerun_tkmu_cfg.py
# (the tested config: (a) released GMT stubs + tracker muons, (b) barrelTpsEtaFromZ = True, same job, same events).
# Changes, and only these:
#  1. option events = comma list run:lumi:event, passed to source.eventsToProcess (only the chosen events are run).
#  2. TPSAlgorithm (trackMatching.verbose = 1) and TPS (verbose = 1) print every propagation and every stub match,
#     and the cleaning decisions, for both (a) and (b), into the MessageLogger file <outputFile>.tps.log
#     (printing only, the algorithm is unchanged; checked by comparing the outputs with the stored and the ntuple values).
#  3. The L1 tracks (l1tTTTracksFromTrackletEmulation Level1TTTracks, HLT) are kept in the output for the dump.
# usage: cmsRun rerun_tkmu_verbose_cfg.py inputFiles=file:a.root,file:b.root events=1:2:3,1:2:4 outputFile=out.root
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('events', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event list')
opts.parseArguments()

process = cms.Process('L1TEST', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1
process.MessageLogger.files.tps = cms.untracked.PSet(
    threshold=cms.untracked.string('INFO'),
    noTimeStamps=cms.untracked.bool(True),
    default=cms.untracked.PSet(limit=cms.untracked.int32(0)),
    INFO=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    TPSAlgo=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    TPS=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    PreTrackMatchedMuon=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    MuonStub=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    ConvertedTTTrack=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    FwkReport=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
)
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                            eventsToProcess=cms.untracked.VEventRange(opts.events.split(',')))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(-1))
process.options.numberOfThreads = 1
process.options.numberOfStreams = 1

from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
# (a) released
process.l1tStubsGmt = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(False))
process.l1tTkMuonsGmt = gmtTkMuons.clone(srcStubs=cms.InputTag('l1tStubsGmt', 'tps', 'L1TEST'))
# (b) patched stub eta
process.l1tStubsGmtFix = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(True))
process.l1tTkMuonsGmtFix = gmtTkMuons.clone(srcStubs=cms.InputTag('l1tStubsGmtFix', 'tps', 'L1TEST'))
for m in (process.l1tTkMuonsGmt, process.l1tTkMuonsGmtFix):
    m.verbose = 1
    m.trackMatching.verbose = 1

process.t = cms.Task(process.l1tStubsGmt, process.l1tTkMuonsGmt, process.l1tStubsGmtFix, process.l1tTkMuonsGmtFix)
process.p = cms.Path(process.l1tTkMuonsGmt + process.l1tTkMuonsGmtFix, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_L1TEST',
        'keep *_l1tTkMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT',
        'keep *_l1tTTTracksFromTrackletEmulation_Level1TTTracks_HLT',
        'keep *_genParticles_*_*'))
process.e = cms.EndPath(process.out)
