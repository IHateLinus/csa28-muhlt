# muhlt probe: ntuple from stored objects of Phase-2 RelVal GEN-SIM-DIGI-RAW (no HLT rerun).
# usage: probe_cfg.py inputFiles=<file1>,<file2> maxEvents=10 outputFile=probe.root nThreads=1
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('nThreads', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'threads')
opts.parseArguments()

process = cms.Process('MUHLTPROBE', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 10
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
process.load('TrackPropagation.SteppingHelixPropagator.SteppingHelixPropagatorAlong_cfi')
process.load('TrackPropagation.SteppingHelixPropagator.SteppingHelixPropagatorOpposite_cfi')

process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))
process.maxEvents = cms.untracked.PSet(input=cms.untracked.int32(opts.maxEvents))
process.options.numberOfThreads = opts.nThreads
process.TFileService = cms.Service('TFileService', fileName=cms.string(opts.outputFile))

# hit-based truth association for HLT tracks, as in Validation/RecoTrack associators_cff (Phase-2 clusters)
from Validation.RecoTrack.associators_cff import hltTPClusterProducer, hltTrackAssociatorByHits
process.hltTPClusterProducer = hltTPClusterProducer.clone()
process.hltTrackAssociatorByHits = hltTrackAssociatorByHits.clone()

process.probe = cms.EDAnalyzer('MuhltProbeNtuple',
    generalTracks=cms.InputTag('hltGeneralTracks'),
    l2Muons=cms.InputTag('hltL2MuonsFromL1TkMuon'),
    hltMuons=cms.InputTag('hltPhase2L3Muons'),
    l1TkMuons=cms.InputTag('l1tTkMuonsGmt'),
    l1SaMuonsPrompt=cms.InputTag('l1tSAMuonsGmt', 'prompt'),
    l1SaMuonsDisplaced=cms.InputTag('l1tSAMuonsGmt', 'displaced'),
    gtAlgoBlocks=cms.InputTag('l1tGTAlgoBlockProducer'),
    trackingParticles=cms.InputTag('mix', 'MergedTrackTruth'),
    trackAssociator=cms.InputTag('hltTrackAssociatorByHits'),
    l1TrackAssociator=cms.InputTag('TTTrackAssociatorFromPixelDigis', 'Level1TTTracks'),  # truth of l1tTTTracksFromTrackletEmulation, the GMT input
    propagatorAlong=cms.string('SteppingHelixPropagatorAlong'),
    propagatorOpposite=cms.string('SteppingHelixPropagatorOpposite'),
    # outer tracker surface: cylinder r = 110 cm closed by planes at |z| = 270 cm (choice, to be checked vs D128)
    otsR=cms.double(110.),
    otsZ=cms.double(270.),
    trkPtMinOTS=cms.double(2.0),  # general tracks below this pT are not propagated (cost)
    tpPtMin=cms.double(0.5),
)
process.p = cms.Path(process.hltTPClusterProducer + process.hltTrackAssociatorByHits + process.probe)
