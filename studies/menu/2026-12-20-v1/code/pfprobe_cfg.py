"""PF muon-ID probe (22 Dec 2026, PF reads muhlt muons, his "agree 100% go w b"; hltmenu go 08:51 PT, his word "ok").
The reference job (ref_keep_cfg.py: menu_cfg.py with fixL1=0, lostFixes=1 default, rho=1) plus one analyzer in an EndPath that calls
PFMuonAlgo's tests on hltPhase2L3Muons and muhltL3Muons for every prompt generator muon above 20 GeV, |eta| < 2.4, dR < 0.01.
No other change. Runs in menu-v1-52259 (pre5 + cms-sw#52259), the menu base.
usage: cmsRun pfprobe_cfg.py inputFiles=file:<file> maxEvents=81 [fixL1=1] [chamberSearch=1] [outlierChi2=25] [type2=1]"""
import sys
_fix = [a for a in sys.argv[1:] if a.startswith('fixL1=')] or ['fixL1=0']   # default fixL1=0 (the menu), fixL1=1 on request
_cs = [a.split('=')[1] == '1' for a in sys.argv[1:] if a.startswith('chamberSearch=')] or [False]   # chamberSearch=1: MuhltGlobalFit V4 chamber search
_oc = [float(a.split('=')[1]) for a in sys.argv[1:] if a.startswith('outlierChi2=')] or [0.]   # outlierChi2=25: MuhltGlobalFit V5 segment filter (0 = off)
sys.argv = ['menu_cfg.py', _fix[-1], 'rootOut=out.root'] + [a for a in sys.argv[1:] if a.startswith(('inputFiles=', 'maxEvents=', 'type2='))]   # type2=1 (22 Dec 22:2x): type 2 muons on, menu_cfg option
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from menu_cfg import *   # noqa: F401,F403
import FWCore.ParameterSet.Config as cms
# MuhltGlobalFit (22 Dec, his "1. yes / tracker track and revisit ;later"): muhltL3Muons with standalone and global fits, read by the probe
process.muhltGlobalMuons = cms.EDProducer('MuhltGlobalFit',
    muons=cms.InputTag('muhltL3Muons'),
    fitter=cms.string('hltESPL3MuKFTrajectoryFitter'),                 # the release global refit's fitter (hltPhase2L3GlbMuon)
    trackerRecHitBuilder=cms.string('hltESPTTRHBuilderWithTrackAngle'),
    muonRecHitBuilder=cms.string('hltESPMuonTransientTrackingRecHitBuilder'),
    propagator=cms.string('hltESPSmartPropagatorAny'),
    rescaleError=cms.double(100.),                                      # seed errors x100, as the release seed transformer
    minMuonHits=cms.int32(3),                                           # the fitter's own minHits
    debug=cms.bool(__import__('os').environ.get('GFDEBUG', '0') == '1'),  # GFDEBUG=1: one GFDEBUG line per muon in the log
    ServiceParameters=cms.PSet(Propagators=cms.untracked.vstring('hltESPSmartPropagatorAny', 'SteppingHelixPropagatorAny',
                                                                  'hltESPSmartPropagator', 'hltESPSteppingHelixPropagatorOpposite'),
                               RPCLayers=cms.bool(True), UseMuonNavigation=cms.untracked.bool(True)),
    TrackLoaderParameters=cms.PSet(   # as hltPhase2L3GlbMuon, without the L2-seeded instance and without trajectories in the event
        DoSmoothing=cms.bool(True), PutTrajectoryIntoEvent=cms.untracked.bool(False),
        MuonUpdatorAtVertexParameters=cms.PSet(BeamSpotPositionErrors=cms.vdouble(0.1, 0.1, 5.3), MaxChi2=cms.double(1000000.0),
                                               Propagator=cms.string('hltESPSteppingHelixPropagatorOpposite')),
        PutTkTrackIntoEvent=cms.untracked.bool(False), SmoothTkTrack=cms.untracked.bool(False),
        Smoother=cms.string('hltESPKFTrajectorySmootherForMuonTrackLoader'), TTRHBuilder=cms.string('hltESPTTRHBuilderWithTrackAngle'),
        VertexConstraint=cms.bool(False), beamSpot=cms.InputTag('hltOnlineBeamSpot')))
# V4 chamber search (22 Dec, his "yes, chamber search first"): the release's TrackAssociatorParameters and segment cuts of hltPhase2L3MuonsNoID
_rel = process.hltPhase2L3MuonsNoID
process.muhltGlobalMuons.chamberSearch = cms.bool(_cs[-1])
process.muhltGlobalMuons.outlierChi2 = cms.double(_oc[-1])   # V5 (his "fix outliyers."): the release standalone filter's MaxChi2 is 25
process.muhltGlobalMuons.TrackAssociatorParameters = _rel.TrackAssociatorParameters.clone()
# the release module gets these four from TrackAssociatorParameters::fillPSetDescription defaults (not written in its cfi)
process.muhltGlobalMuons.TrackAssociatorParameters.preselectMuonTracks = cms.bool(False)
process.muhltGlobalMuons.TrackAssociatorParameters.RPCHitCollectionLabel = cms.InputTag('rpcRecHits')
process.muhltGlobalMuons.TrackAssociatorParameters.GEMHitCollectionLabel = cms.InputTag('gemRecHits')
process.muhltGlobalMuons.TrackAssociatorParameters.ME0HitCollectionLabel = cms.InputTag('me0RecHits')
for _k in ('maxAbsDx', 'maxAbsPullX', 'maxAbsDy', 'maxAbsPullY'):
    setattr(process.muhltGlobalMuons, _k, cms.double(getattr(_rel, _k).value()))
process.pfProbe = cms.EDAnalyzer('MuhltPFMuonIdProbe', gen=cms.InputTag('genParticles'),
                                 muonLabels=cms.vstring('hltPhase2L3Muons', 'muhltL3Muons', 'muhltGlobalMuons'))
process.pfProbeEnd = cms.EndPath(process.pfProbe, cms.Task(process.muhltGlobalMuons))
process.out.outputCommands += ['keep *_muhltGlobalMuons_*_*']
process.schedule.append(process.pfProbeEnd)
