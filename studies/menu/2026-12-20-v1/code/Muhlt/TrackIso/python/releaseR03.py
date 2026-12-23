import FWCore.ParameterSet.Config as cms
from RecoMuon.MuonIsolationProducers.trackExtractorBlocks_cff import MIsoTrackExtractorBlock as _isoTrk

# releaseR03 (23 Dec 2026, his "yes, prepare it, working point after rates" 08:55 PT): switch the IsoMu paths' track isolation
# (MuhltTrackIso modules, default muhltIso025 and muhltIso040) from our definition (pT > 0.8, |dz| < 0.05 cm) to the release offline muon
# track isolation R03 (MIsoTrackExtractorBlock on the HLT tracks and beam spot), the sum PF now reads from the muon (MuhltGlobalFit V6).
# The cuts are not changed here: the working point is set after the shared rate method gives rates. Not applied by default.
def apply(process, names=('muhltIso025', 'muhltIso040')):
    for n in names:
        m = getattr(process, n)
        m.releaseR03 = cms.bool(True)
        m.TrackExtractorPSet = _isoTrk.clone(inputTrackCollection=cms.InputTag('hltGeneralTracks'), BeamSpotLabel=cms.InputTag('hltOnlineBeamSpot'))
    return process
