# l1-patch-test (muhlt, 15 Dec 2026). Rerun the GMT stubs and tracker muons in one job, same events, for:
#   rel  released L1            (barrelTpsEtaFromZ False)                         = (a) of the stub tests
#   fix  fixed L1               (barrelTpsEtaFromZ True)                          = (b) of the stub tests
#   c1   fixed + coord2 scale   (+ barrelTpsCoord2PropScale True)                 stub producer change
#   c2   fixed + tie keep-first (+ trackMatching.keepFirstOnTie True)             TPSAlgorithm cleanAll change, fixed stubs
#   c3   fixed + k unwrap       (+ Barrel.unwrapThetaK True)                      barrel stub processor change
#   c4   all three
# Built in /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch (code/patches/*.diff). Every new flag defaults to the
# released behaviour, so rel and fix must reproduce the earlier stub-test outputs exactly (checked by code/validate.py).
# Process setup copied from studies/io-seed/2026-12-14-l1-barrel-stub-test-v2/code/rerun_tkmu_cfg.py.
# usage: cmsRun rerun_variants_cfg.py inputFiles=file:a.root[,file:b.root] [events=1:2:3,...] [maxEvents=N] outputFile=out.root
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


# labels: rel and fix keep the stub-test names so that dump and validation match the earlier outputs
process.l1tStubsGmt = stubs(False, False, False)
process.l1tTkMuonsGmt = tkmu('l1tStubsGmt', False)
process.l1tStubsGmtFix = stubs(True, False, False)
process.l1tTkMuonsGmtFix = tkmu('l1tStubsGmtFix', False)
process.l1tStubsGmtC1 = stubs(True, True, False)
process.l1tTkMuonsGmtC1 = tkmu('l1tStubsGmtC1', False)
process.l1tTkMuonsGmtC2 = tkmu('l1tStubsGmtFix', True)
process.l1tStubsGmtC3 = stubs(True, False, True)
process.l1tTkMuonsGmtC3 = tkmu('l1tStubsGmtC3', False)
process.l1tStubsGmtC4 = stubs(True, True, True)
process.l1tTkMuonsGmtC4 = tkmu('l1tStubsGmtC4', True)

process.t = cms.Task(process.l1tStubsGmt, process.l1tStubsGmtFix, process.l1tStubsGmtC1, process.l1tStubsGmtC3, process.l1tStubsGmtC4)
process.p = cms.Path(process.l1tTkMuonsGmt + process.l1tTkMuonsGmtFix + process.l1tTkMuonsGmtC1 + process.l1tTkMuonsGmtC2
                     + process.l1tTkMuonsGmtC3 + process.l1tTkMuonsGmtC4, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_L1TEST',
        'keep *_l1tTkMuonsGmt_*_HLT', 'keep *_l1tStubsGmt_*_HLT',
        'keep *_genParticles_*_*'))
process.e = cms.EndPath(process.out)
