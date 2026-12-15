"""Common part of the two timing configurations (15 Dec 2026). One thread, CPU only, FastTimerService per module."""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing


def options():
    o = VarParsing('analysis')
    o.register('jsonOut', 'timing.json', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'FastTimer JSON')
    o.register('rootOut', 'out.root', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'small ROOT output')
    o.parseArguments()
    return o


def setup(process, opts, inputCommands):
    process.load('Configuration.StandardSequences.Services_cff')
    process.load('FWCore.MessageService.MessageLogger_cfi')
    process.MessageLogger.cerr.FwkReport.reportEvery = 50
    process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
    process.load('Configuration.StandardSequences.MagneticField_cff')
    process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
    from Configuration.AlCa.GlobalTag import GlobalTag
    process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
    process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles),
                                dropDescendantsOfDroppedBranches=cms.untracked.bool(False),  # else hltGeneralTracks goes with its dropped parents
                                inputCommands=cms.untracked.vstring(*inputCommands))
    process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
    process.options.numberOfThreads = 1
    process.options.numberOfStreams = 1
    process.options.wantSummary = True
    process.options.accelerators = ['cpu']


def timer(process, opts):
    process.load('HLTrigger.Timer.FastTimerService_cfi')
    t = process.FastTimerService
    t.writeJSONSummary = True
    t.jsonFileName = opts.jsonOut
    t.enableDQM = False
    t.printEventSummary = True
    t.printRunSummary = False
    t.printJobSummary = True
    # per-event, per-module times go to the log (0.1 ms steps), the job sums go to the JSON (full precision).
    # Set here, after the menu is loaded, because the menu brings its own message logger.
    process.load('FWCore.MessageService.MessageLogger_cfi')
    process.MessageLogger.cerr.FwkReport.reportEvery = 1
    process.MessageLogger.cerr.FastReport = cms.untracked.PSet(limit=cms.untracked.int32(100000000))
