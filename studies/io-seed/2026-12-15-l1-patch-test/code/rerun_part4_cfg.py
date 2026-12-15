# l1-patch-test part 4 (muhlt, 15 Dec 2026, A. Yagil 09:18 "do all"). Copy of rerun_variants_cfg.py (unchanged, kept) with:
#   fix   fixed L1                                   = fix of part 3 (validation)
#   c1    fixed + coord2 scale                       = c1 of part 3 (validation, reference)
#   c1w   c1 + barrel coord2 sigma cap doubled       (+ trackMatching.barrelCoord2SigmaCap2x True)
#   c1b   c1 + keep both on equal-quality ties       (+ trackMatching.keepBothOnTie True)
#   c1wb  c1 + both
# usage: cmsRun rerun_part4_cfg.py inputFiles=file:a.root [maxEvents=N] outputFile=out.root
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


def tkmu(stublabel, wide=False, both=False):
    t = gmtTkMuons.clone(srcStubs=cms.InputTag(stublabel, 'tps', 'L1TEST'))
    t.trackMatching.barrelCoord2SigmaCap2x = cms.untracked.bool(wide)
    t.trackMatching.keepBothOnTie = cms.untracked.bool(both)
    return t


process.l1tStubsGmtFix = stubs(True, False, False)
process.l1tTkMuonsGmtFix = tkmu('l1tStubsGmtFix')
process.l1tStubsGmtC1 = stubs(True, True, False)
process.l1tTkMuonsGmtC1 = tkmu('l1tStubsGmtC1')
process.l1tTkMuonsGmtC1W = tkmu('l1tStubsGmtC1', wide=True)
process.l1tTkMuonsGmtC1B = tkmu('l1tStubsGmtC1', both=True)
process.l1tTkMuonsGmtC1WB = tkmu('l1tStubsGmtC1', wide=True, both=True)

process.t = cms.Task(process.l1tStubsGmtFix, process.l1tStubsGmtC1)
process.p = cms.Path(process.l1tTkMuonsGmtFix + process.l1tTkMuonsGmtC1 + process.l1tTkMuonsGmtC1W + process.l1tTkMuonsGmtC1B
                     + process.l1tTkMuonsGmtC1WB, process.t)

process.out = cms.OutputModule('PoolOutputModule',
    fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring(
        'drop *',
        'keep *_*_*_L1TEST'))
process.e = cms.EndPath(process.out)
