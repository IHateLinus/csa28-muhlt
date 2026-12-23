import FWCore.ParameterSet.Config as cms
from HLTrigger.Configuration.HLT_75e33.modules.hltPhase2L3MuonsNoID_cfi import hltPhase2L3MuonsNoID as _rel
from RecoMuon.MuonIsolationProducers.trackExtractorBlocks_cff import MIsoTrackExtractorBlock as _isoTrk
from TrackingTools.TrackAssociator.default_cfi import TrackAssociatorParameterBlock as _tad

# muhlt global fit (MuhltGlobalFit V5), for the HLT menu. 22 Dec 2026, step A of studies/menu/2026-12-22-l3-gaps/PLAN.md.
# Reads muhltL3Muons, adds standalone and global fits, the release's chamber search and arbitration (V4, chamberSearch) and the release
# standalone filter's segment outlier cut 25 (V5, his "fix outliyers."). The p4 stays the tracker track (his "tracker track and revisit later").
# Settings as pfprobe_cfg.py with chamberSearch=1 outlierChi2=25, the version of the full-ZMM PF test: barrel PF muon 701 = 701 of 845 against
# the release, endcap 745 = 745 of 747, checked by a blind recompute 22 Dec 18:12 PT (reviews/check-v5-pf-2026-12-22). Fit 3.1 ms per event.
# This collection is the one PF should read (study B). Its effect on PF downstream (jets, MET, taus) is not measured yet.
muhltGlobalMuons = cms.EDProducer('MuhltGlobalFit',
    muons = cms.InputTag('muhltL3Muons'),
    fitter = cms.string('hltESPL3MuKFTrajectoryFitter'),
    trackerRecHitBuilder = cms.string('hltESPTTRHBuilderWithTrackAngle'),
    muonRecHitBuilder = cms.string('hltESPMuonTransientTrackingRecHitBuilder'),
    propagator = cms.string('hltESPSmartPropagatorAny'),
    rescaleError = cms.double(100.),
    minMuonHits = cms.int32(3),
    debug = cms.bool(False),
    ServiceParameters = cms.PSet(Propagators = cms.untracked.vstring('hltESPSmartPropagatorAny', 'SteppingHelixPropagatorAny',
                                                                     'hltESPSmartPropagator', 'hltESPSteppingHelixPropagatorOpposite'),
                                 RPCLayers = cms.bool(True), UseMuonNavigation = cms.untracked.bool(True)),
    TrackLoaderParameters = cms.PSet(
        DoSmoothing = cms.bool(True), PutTrajectoryIntoEvent = cms.untracked.bool(False),
        MuonUpdatorAtVertexParameters = cms.PSet(BeamSpotPositionErrors = cms.vdouble(0.1, 0.1, 5.3), MaxChi2 = cms.double(1000000.0),
                                                 Propagator = cms.string('hltESPSteppingHelixPropagatorOpposite')),
        PutTkTrackIntoEvent = cms.untracked.bool(False), SmoothTkTrack = cms.untracked.bool(False),
        Smoother = cms.string('hltESPKFTrajectorySmootherForMuonTrackLoader'), TTRHBuilder = cms.string('hltESPTTRHBuilderWithTrackAngle'),
        VertexConstraint = cms.bool(False), beamSpot = cms.InputTag('hltOnlineBeamSpot')),
    chamberSearch = cms.bool(True),
    outlierChi2 = cms.double(25.),
    TrackAssociatorParameters = _rel.TrackAssociatorParameters.clone(
        # the release module gets these four from TrackAssociatorParameters::fillPSetDescription defaults (not written in its cfi)
        preselectMuonTracks = cms.bool(False), RPCHitCollectionLabel = cms.InputTag('rpcRecHits'),
        GEMHitCollectionLabel = cms.InputTag('gemRecHits'), ME0HitCollectionLabel = cms.InputTag('me0RecHits')),
    maxAbsDx = cms.double(_rel.maxAbsDx.value()),
    maxAbsPullX = cms.double(_rel.maxAbsPullX.value()),
    maxAbsDy = cms.double(_rel.maxAbsDy.value()),
    maxAbsPullY = cms.double(_rel.maxAbsPullY.value()),
    # V6 (23 Dec 2026, his "yes, release isolation, no cut on pileup muons." 06:45 PT): isolationR03/R05 track sums for PF's isolated route.
    # The release offline definition (MuonIdProducer TrackExtractorPSet = MIsoTrackExtractorBlock: |dz| < 0.2 cm, |dxy(beam spot)| < 0.1 cm,
    # no pT minimum, veto dR < 0.01), on the HLT tracks and beam spot. Off until his go on the PF test.
    fillIsolation = cms.bool(False),
    TrackExtractorPSet = _isoTrk.clone(inputTrackCollection = cms.InputTag('hltGeneralTracks'), BeamSpotLabel = cms.InputTag('hltOnlineBeamSpot')),
    # V7 (23 Dec 2026, his "yes, fill calo compatibility and add it upstream. note to report" 07:59 PT): calEnergy and caloCompatibility,
    # so muon::TM2DCompatibilityTight can pass below |eta| 1.52. The associator settings are the release offline ones (muons1stStep, the
    # TrackAssociatorParameterBlock default) with the muon part off and the HLT calorimeter rechits. The templates are the ones the release
    # HLT muon config names (hltPhase2L3MuonsNoID MuonCaloCompatibility). Off until his look at the 7-job test.
    fillCaloCompatibility = cms.bool(False),
    CaloAssociatorParameters = _tad.TrackAssociatorParameters.clone(
        useMuon = cms.bool(False), useEcal = cms.bool(True), useHcal = cms.bool(True), useHO = cms.bool(True), useCalo = cms.bool(False),
        EBRecHitCollectionLabel = cms.InputTag('hltEcalRecHit', 'EcalRecHitsEB'), EERecHitCollectionLabel = cms.InputTag('hltEcalRecHit', 'EcalRecHitsEE'),
        HBHERecHitCollectionLabel = cms.InputTag('hltHbhereco'), HORecHitCollectionLabel = cms.InputTag('hltHoreco'),
        CaloTowerCollectionLabel = cms.InputTag('Notused'),
        DTRecSegment4DCollectionLabel = cms.InputTag('hltDt4DSegments'), CSCSegmentCollectionLabel = cms.InputTag('hltCscSegments')),
    MuonCaloCompatibility = _rel.MuonCaloCompatibility.clone(),
)
