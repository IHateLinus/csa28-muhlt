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

# workingPointB (23 Dec 2026): his 11:44 PT "good call" (working point B, release R03 tracks, ROC roc_b1_5815a3c) and 11:51 PT
# "I'd go with .1 for both" (relayed by hltmenu): release R03 track sum / pT < 0.1 for IsoMu24 and IsoMu20+tau, barrel and endcap.
# Both legs read muhltIso025 (filters muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25, muhltL3crIsoL1TkSingleMu18f20TrkIso0p25).
# muhltIso040 (Mu17_Mu8, cut 0.4) is left as it is: not covered by the scan and not decided.
# The endcap HGCAL depth cut (hgcalCut 0.738 at |eta| >= 1.5) is kept as today unless dropHgcal=True: whether it stays is open for his word.
# FIXME: with dropHgcal=True muhltHgcalIso still runs on the paths with no reader left; remove it from the sequence in the same step.
def workingPointB(process, cut=0.1, dropHgcal=False):
    apply(process, names=('muhltIso025',))
    m = process.muhltIso025
    m.cut = cms.double(cut)
    if hasattr(m, 'hgcal'):
        if dropHgcal:
            for p in ('hgcal', 'endcapCut', 'endcapEtaMin', 'hgcalCut'): delattr(m, p)
        else:
            m.endcapCut = cms.double(cut)
    print("muhlt workingPointB: muhltIso025 releaseR03 cut %g, endcap %s" % (cut, "track only" if not hasattr(m, 'hgcal')
          else "track < %g and HGCAL depth < %g" % (m.endcapCut.value(), m.hgcalCut.value())))
    return process
