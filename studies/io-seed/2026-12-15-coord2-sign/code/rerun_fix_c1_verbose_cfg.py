# coord2-sign (15 Dec 2026): copied unchanged from studies/io-seed/2026-12-15-coord2-losses/code/.
# coord2-losses (muhlt, 15 Dec 2026). Copy of l1-patch-test/code/rerun_variants_cfg.py with only fix and c1 kept, and
# TPS + trackMatching verbose = 1 for both, printed into the MessageLogger file tps.log in the job folder (printing only, as in
# l1-fix-misses rerun_tkmu_verbose_cfg.py). fix runs before c1 in each event; the parser separates them by module order.
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('events', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'run:lumi:event list (optional)')
opts.parseArguments()

process = cms.Process('L1TEST', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 1
process.MessageLogger.files.tps = cms.untracked.PSet(
    threshold=cms.untracked.string('INFO'), noTimeStamps=cms.untracked.bool(True),
    default=cms.untracked.PSet(limit=cms.untracked.int32(0)), INFO=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    TPSAlgo=cms.untracked.PSet(limit=cms.untracked.int32(-1)), TPS=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    PreTrackMatchedMuon=cms.untracked.PSet(limit=cms.untracked.int32(-1)), MuonStub=cms.untracked.PSet(limit=cms.untracked.int32(-1)),
    ConvertedTTTrack=cms.untracked.PSet(limit=cms.untracked.int32(-1)), FwkReport=cms.untracked.PSet(limit=cms.untracked.int32(-1)))
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')

src = dict(fileNames=cms.untracked.vstring(opts.inputFiles))
if opts.events:
    src['eventsToProcess'] = cms.untracked.VEventRange(opts.events.split(','))
process.source = cms.Source('PoolSource', **src)
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = 1
process.options.numberOfStreams = 1

from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons


def stubs(etaFromZ, coord2, unwrap):
    s = gmtStubs.clone(barrelTpsEtaFromZ=cms.bool(etaFromZ), barrelTpsCoord2PropScale=cms.bool(coord2))
    s.Barrel.unwrapThetaK = cms.bool(unwrap)
    return s


def tkmu(stublabel, tie):
    t = gmtTkMuons.clone(srcStubs=cms.InputTag(stublabel, 'tps', 'L1TEST'))
    t.trackMatching.keepFirstOnTie = cms.untracked.bool(tie)
    return t


process.l1tStubsGmtFix = stubs(True, False, False)
process.l1tTkMuonsGmtFix = tkmu('l1tStubsGmtFix', False)
process.l1tStubsGmtC1 = stubs(True, True, False)
process.l1tTkMuonsGmtC1 = tkmu('l1tStubsGmtC1', False)
for m in (process.l1tTkMuonsGmtFix, process.l1tTkMuonsGmtC1):
    m.verbose = 1
    m.trackMatching.verbose = 1
process.t = cms.Task(process.l1tStubsGmtFix, process.l1tStubsGmtC1)
process.p = cms.Path(process.l1tTkMuonsGmtFix + process.l1tTkMuonsGmtC1, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_L1TEST',
        'keep *_l1tTkMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT',
        'keep *_genParticles_*_*'))
process.e = cms.EndPath(process.out)
