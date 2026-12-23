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
# The endcap HGCAL depth cut (hgcalCut 0.738 at |eta| >= 1.5) is dropped by default: his 12:05 PT "y" (relayed by hltmenu) to dropping it under
# track-only isolation (his 12:0x "track only for now, revisit calo later"; data studies/iso/2026-12-22-calo-iso-design/out/hgcal_keep_5815a3c.txt).
# muhltHgcalIso then has no reader in the menu and is removed from every HLT_ path. It stays in our diagnostic path muhltEveryEvent.
# FIXME: its inputs (HGCAL rechit towers, tower rho) are left in place; whether another module still needs them is not checked here.
def workingPointB(process, cut=0.1, dropHgcal=True):
    apply(process, names=('muhltIso025',))
    m = process.muhltIso025
    m.cut = cms.double(cut)
    if hasattr(m, 'hgcal'):
        if dropHgcal:
            for p in ('hgcal', 'endcapCut', 'endcapEtaMin', 'hgcalCut'): delattr(m, p)
            if hasattr(process, 'muhltHgcalIso'):
                for pn, pa in process.paths_().items():
                    if pn.startswith('HLT_') and 'muhltHgcalIso' in pa.moduleNames():
                        pa.remove(process.muhltHgcalIso)
                        print("muhlt workingPointB: muhltHgcalIso removed from", pn)
        else:
            m.endcapCut = cms.double(cut)
    print("muhlt workingPointB: muhltIso025 releaseR03 cut %g, endcap %s" % (cut, "track only" if not hasattr(m, 'hgcal')
          else "track < %g and HGCAL depth < %g" % (m.endcapCut.value(), m.hgcalCut.value())))
    return process
