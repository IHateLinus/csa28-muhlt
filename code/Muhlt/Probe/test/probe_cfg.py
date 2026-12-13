# muhlt probe: ntuple from stored objects of Phase-2 RelVal GEN-SIM-DIGI-RAW (no HLT rerun).
# usage: probe_cfg.py inputFiles=<file1>,<file2> maxEvents=10 outputFile=probe.root nThreads=1
# v9 (13 Dec 2026): GMT bypass (Muhlt/GmtBypass) as second SA list l1sb_*, switch saBypass=1 (default on).
#   Bypass settings default to the variant A. Yagil adopted 13 Dec 2026 12:17 PT ("both"): EMTF++ rels >= 120,
#   barrel stub eta from z on, OMTF min stubs 2 (release). Release settings: bypassRelsMin=127 bypassEtaFromZ=0.
# v10 (13 Dec 2026): the bypass cleaner also treats two stubs of different track finders as the same stub if they are in
#   the same chamber and |dphi| <= bypassInterStubDPhiMax (default 0.001 rad, A. Yagil 13 Dec 13:07 PT, "try it but I want
#   to see the plot justifying it"); -1 = release behaviour (exact stub equality), which gives probe-v9.
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9

opts = VarParsing('analysis')
opts.register('nThreads', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'threads')
opts.register('saBypass', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'v9: 1 = rerun L1 muon inputs and GMT bypass, write l1sb_*')
opts.register('bypassRelsMin', 120, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'v9: EMTF++ emtfRels minimum (release 127)')
opts.register('bypassEtaFromZ', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'v9: barrel stub eta from z (release 0)')
opts.register('bypassOmtfMinStubs', 2, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'v9: OMTF min stubs in the cleaner (release 2)')
opts.register('bypassInterStubDPhiMax', 0.001, VarParsing.multiplicity.singleton, VarParsing.varType.float, 'v10: inter-TF stub dphi tolerance (rad) in the cleaner, -1 = release')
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

# muon-hit truth association for L2 muons, as in Validation/RecoMuon associators_cff (Phase2tpToL2MuonAssociation),
# against the full TP collection. DT 1D rechits are not stored in the RAW: remade from the stored HLT DT digis
# with the HLT menu's own module.
from HLTrigger.Configuration.HLT_75e33.modules.hltDt1DRecHits_cfi import hltDt1DRecHits
process.hltDt1DRecHits = hltDt1DRecHits.clone()
from Validation.RecoMuon.associators_cff import MABHhlt
process.l2MuonAssociatorByHits = MABHhlt.clone(
    tracksTag='hltL2MuonsFromL1TkMuon',
    UseTracker=False,
    UseMuon=True,
    tpTag='mix:MergedTrackTruth',
    tpRefVector=False,
    DTrechitTag='hltDt1DRecHits',
    inputDTRecSegment4DCollection='hltDt4DSegments',
    inputCSCSegmentCollection='hltCscSegments',
)

# v7: KMTF rerun from the stored GMT stubs, release settings, to read the KMTF phi at the vertex
# (KMTF tracks are not stored in the RelVal RAW). Checked in the analysis against the stored barrel SA muons.
from L1Trigger.Phase2L1GMT.gmtKMTFMuons_cfi import gmtKMTFMuons
process.muhltKMTF = gmtKMTFMuons.clone(stubs=cms.InputTag('l1tStubsGmt', 'kmtf'))

# v9: GMT bypass. The L1 muon inputs not stored in the RelVal RAW are rerun with the release module configurations,
# as in studies/sa-loss/2026-12-13-v2-bypass (rerun_l1mu_cfg.py): CSC TPs for EMTF, RPC rechits, GE0 pseudo stubs,
# EMTF++ (simEmtfDigisPhase2), OMTF Phase-2 (simOmtfPhase2Digis). Then the bypass translator (copy of
# Phase2L1TGMTFwdMuonTranslator with cuts as parameters) from the stored l1tStubsGmt:tps, and the bypass ghost cleaner
# with the KMTF rerun above (muhltKMTF) as barrel input.
bypassTask = cms.Task()
if opts.saBypass == 1:
    process.load('CalibMuon.CSCCalibration.CSCL1TPLookupTableEP_cff')
    from L1Trigger.L1TMuonEndCapPhase2.simCscTriggerPrimitiveDigisForEMTF_cfi import simCscTriggerPrimitiveDigisForEMTF
    from L1Trigger.L1TMuonEndCapPhase2.rpcRecHitsForEMTF_cfi import rpcRecHitsForEMTF
    from L1Trigger.L1TMuonEndCapPhase2.simEmtfDigisPhase2_cfi import simEmtfDigisPhase2
    from L1Trigger.L1TGEM.me0TriggerPseudoDigis_cff import gemRecHits, gemSegments
    from L1Trigger.L1TGEM.me0TriggerConvertedPseudoDigis_cfi import ge0TriggerConvertedPseudoDigis
    from L1Trigger.L1TMuonOverlapPhase2.simOmtfPhase2Digis_cfi import simOmtfPhase2Digis
    process.simCscTriggerPrimitiveDigisForEMTF = simCscTriggerPrimitiveDigisForEMTF.clone()
    process.rpcRecHitsForEMTF = rpcRecHitsForEMTF.clone()
    process.simEmtfDigisPhase2 = simEmtfDigisPhase2.clone(Verbosity=0)
    process.gemRecHits = gemRecHits.clone()
    process.gemSegments = gemSegments.clone()
    process.ge0TriggerConvertedPseudoDigis = ge0TriggerConvertedPseudoDigis.clone()
    process.simOmtfPhase2Digis = simOmtfPhase2Digis.clone()
    process.muhltFwdBypass = cms.EDProducer('MuhltBypassFwdMuonTranslator',
        stubs=cms.InputTag('l1tStubsGmt', 'tps'),
        emtfTracks=cms.InputTag('simEmtfDigisPhase2', '', 'MUHLTPROBE'),
        omtfConstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'constrCands', 'MUHLTPROBE'),
        omtfUnconstrSAMs=cms.InputTag('simOmtfPhase2Digis', 'unconstrCands', 'MUHLTPROBE'),
        emtfRelsMin=cms.int32(opts.bypassRelsMin), emtfQualityMin=cms.int32(4),
        barrelStubEtaFromZ=cms.bool(opts.bypassEtaFromZ == 1))
    process.muhltSaBypass = cms.EDProducer('MuhltBypassSAMuonGhostCleaner',
        barrelPrompt=cms.InputTag('muhltKMTF', 'prompt'),
        barrelDisp=cms.InputTag('muhltKMTF', 'displaced'),
        forwardPrompt=cms.InputTag('muhltFwdBypass', 'prompt'),
        forwardDisp=cms.InputTag('muhltFwdBypass', 'displaced'),
        omtfMinStubs=cms.uint32(opts.bypassOmtfMinStubs),
        interStubDPhiMax=cms.double(opts.bypassInterStubDPhiMax), interStubDEtaMax=cms.double(-1.), interStubDZMax=cms.double(-1.))
    for m in ('simCscTriggerPrimitiveDigisForEMTF', 'rpcRecHitsForEMTF', 'gemRecHits', 'gemSegments',
              'ge0TriggerConvertedPseudoDigis', 'simEmtfDigisPhase2', 'simOmtfPhase2Digis', 'muhltFwdBypass', 'muhltSaBypass'):
        bypassTask.add(getattr(process, m))
    print('muhlt v9 GMT bypass on: emtfRelsMin', opts.bypassRelsMin, 'barrelStubEtaFromZ', opts.bypassEtaFromZ == 1,
          'omtfMinStubs', opts.bypassOmtfMinStubs, 'interStubDPhiMax', opts.bypassInterStubDPhiMax)
else:
    print('muhlt v9 GMT bypass off: l1sb_* empty')

process.probe = cms.EDAnalyzer('MuhltProbeNtuple',
    generalTracks=cms.InputTag('hltGeneralTracks'),
    l2Muons=cms.InputTag('hltL2MuonsFromL1TkMuon'),
    l2Associator=cms.InputTag('l2MuonAssociatorByHits'),
    hltMuons=cms.InputTag('hltPhase2L3Muons'),
    l1TkMuons=cms.InputTag('l1tTkMuonsGmt'),
    l1SaMuonsPrompt=cms.InputTag('l1tSAMuonsGmt', 'prompt'),
    l1SaMuonsDisplaced=cms.InputTag('l1tSAMuonsGmt', 'displaced'),
    l1SbMuonsPrompt=cms.InputTag('muhltSaBypass', 'prompt') if opts.saBypass == 1 else cms.InputTag(''),  # v9
    l1SbMuonsDisplaced=cms.InputTag('muhltSaBypass', 'displaced') if opts.saBypass == 1 else cms.InputTag(''),
    kmtfRerunPrompt=cms.InputTag('muhltKMTF', 'prompt'),
    kmtfRerunTracks=cms.InputTag('muhltKMTF', 'kmtfTracks'),
    muPreselDEta=cms.double(0.5),  # tracks propagated to the muon surfaces only within this |deta| of a prompt L1 SA or truth muon (cost)
    gtAlgoBlocks=cms.InputTag('l1tGTAlgoBlockProducer'),
    trackingParticles=cms.InputTag('mix', 'MergedTrackTruth'),
    trackAssociator=cms.InputTag('hltTrackAssociatorByHits'),
    l1TrackAssociator=cms.InputTag('TTTrackAssociatorFromPixelDigis', 'Level1TTTracks'),  # truth of l1tTTTracksFromTrackletEmulation, the GMT input
    l1Tracks=cms.InputTag('l1tTTTracksFromTrackletEmulation', 'Level1TTTracks'),
    muonSimHits=cms.VInputTag(*[cms.InputTag('g4SimHits', c) for c in ('MuonDTHits', 'MuonCSCHits', 'MuonRPCHits', 'MuonGEMHits')]),  # order DT CSC RPC GEM used by the analyzer. FIXME: MuonME0Hits branch listed in the file but product absent (12 Dec), so tp_nme0 is always 0
    propagatorAlong=cms.string('SteppingHelixPropagatorAlong'),
    propagatorOpposite=cms.string('SteppingHelixPropagatorOpposite'),
    # outer tracker surface: cylinder r = 110 cm closed by planes at |z| = 270 cm (choice, to be checked vs D128)
    otsR=cms.double(110.),
    otsZ=cms.double(270.),
    trkPtMinOTS=cms.double(2.0),  # general tracks below this pT are not propagated (cost)
    tpPtMin=cms.double(0.5),
)
process.p = cms.Path(process.hltTPClusterProducer + process.hltTrackAssociatorByHits
                     + process.hltDt1DRecHits + process.l2MuonAssociatorByHits + process.muhltKMTF + process.probe, bypassTask)
