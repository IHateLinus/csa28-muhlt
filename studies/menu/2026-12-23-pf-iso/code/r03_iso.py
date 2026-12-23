# r03_iso.py (23 Dec 2026). Offline estimate for the master's question of 23 Dec: if the muons PF reads (muhltGlobalMuons) carried
# isolationR03().sumPt, how many would pass PFMuonAlgo::isIsolatedMuon (pre5 PFMuonAlgo.cc 285-327)?
# Reads the existing study B files (side M), no job. One row per muhltGlobalMuons muon, in file order.
# Two candidate R03 sums, both from hltGeneralTracks (the only stored general track product in the M files):
#   rel: as the release MuonIdProducer fills isolationR03().sumPt (TrackExtractor with MIsoTrackExtractorBlock, CMSSW_20_1_0_pre5):
#        |track vz - muon vz| < 0.2 cm, |track dxy(beam spot)| < 0.1 cm, no pT minimum, dR(track, muon) < 0.3, veto dR < 0.01.
#        FIXME: the release uses offlineBeamSpot; here hltOnlineBeamSpot, the only beam spot in the files.
#   our: as MuhltTrackIso (our IsoMu paths): pT > 0.8, |dz0 - dz0_mu| < 0.05 cm, dR < 0.3, own track excluded (same key).
# For each: the isolated route = isIsolationValid (assumed set) and isGlobalMuon and (isTrackerMuon or DT/CSC hits on the standalone track)
#   and sumPt / min(global pT, standalone pT, tracker pT if tracker muon) < 0.1.
import sys, glob, json, math
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
from DataFormats.FWLite import Events, Handle
d, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob("%s/M/*.root" % d))
hm = Handle("std::vector<reco::io_v1::Muon>"); ht = Handle("std::vector<reco::io_v1::Track>"); hb = Handle("reco::io_v1::BeamSpot")
def dR(e1, p1, e2, p2):
    dp = abs(p1 - p2)
    if dp > math.pi: dp = 2 * math.pi - dp
    return math.hypot(e1 - e2, dp)
rows = []
for f in files:
    for e in Events(f):
        e.getByLabel(("muhltGlobalMuons", "", "HLTX"), hm); e.getByLabel(("hltGeneralTracks", "", "HLTX"), ht); e.getByLabel(("hltOnlineBeamSpot", "", "HLTX"), hb)
        bp = hb.product().position()
        tks = [(t.pt(), t.eta(), t.phi(), t.vz(), abs(t.dxy(bp)), t.dz()) for t in ht.product()]
        for idx, m in enumerate(hm.product()):
            it = m.innerTrack(); mk = it.key(); mtk = it.get()
            mvz, mdz = m.vz(), mtk.dz()
            rel = our = 0.
            for k, (pt, eta, phi, vz, dxy, dz) in enumerate(tks):
                r = dR(m.eta(), m.phi(), eta, phi)
                if r < 0.3 and r >= 0.01 and abs(vz - mvz) < 0.2 and dxy < 0.1: rel += pt
                r0 = dR(mtk.eta(), mtk.phi(), eta, phi)
                if k != mk and r0 < 0.3 and pt > 0.8 and abs(dz - mdz) < 0.05: our += pt
            pts = []
            if m.isGlobalMuon(): pts.append(m.globalTrack().get().pt())
            if m.isStandAloneMuon(): pts.append(m.outerTrack().get().pt())
            if m.isTrackerMuon(): pts.append(mtk.pt())
            smallest = min(pts)
            dtcsc = None
            if m.isStandAloneMuon():
                h = m.outerTrack().get().hitPattern(); dtcsc = h.numberOfValidMuonDTHits() + h.numberOfValidMuonCSCHits()
            base = m.isGlobalMuon() and (m.isTrackerMuon() or (dtcsc or 0) > 0)
            rows.append(dict(event=e.eventAuxiliary().event(), idx=idx, pt=m.pt(), eta=m.eta(), smallest=smallest, G=m.isGlobalMuon(), T=m.isTrackerMuon(),
                             sum_rel=rel, sum_our=our, iso_rel=bool(base and rel / smallest < 0.1), iso_our=bool(base and our / smallest < 0.1)))
json.dump(dict(dir=d, rows=rows), open(out, "w"))
print("done", d, len(rows), "muons")
