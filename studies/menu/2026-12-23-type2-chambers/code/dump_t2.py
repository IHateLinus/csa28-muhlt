# Dump every type-2 muon of muhltL3Muons in the muint-c8ad906 outputs (type 2 on): its segments from muhltL3Muons (the standalone's),
# the chamber search result in muhltGlobalMuons, the standalone/global fit, the tracker track and the nearest gen muon.
# For the question "why do the type-2 prompt muons get no chamber match" (his 12:07 PT "agree", relayed). Python, no jobs. NOT CHECKED.
import sys, glob, math, ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
ROOT.gInterpreter.Declare('#include "DataFormats/MuonReco/interface/MuonSelectors.h"')
from DataFormats.FWLite import Events, Handle
B = "/ceph/users/yagil/hltmenu/muint-2026-12-23/muint-c8ad906"
def dR(a, b, c, d):
    p = abs(b - d); p = 2 * math.pi - p if p > math.pi else p; return math.hypot(a - c, p)
hL3, hTy, hG, hGen = Handle("std::vector<reco::io_v1::Muon>"), Handle("std::vector<int>"), Handle("std::vector<reco::io_v1::Muon>"), Handle("std::vector<reco::io_v1::GenParticle>")
def segs(mu):
    out = []
    for ch in mu.matches():
        det = "DT" if ch.detector() == 1 else "CSC" if ch.detector() == 2 else str(ch.detector())
        n = ch.segmentMatches.size()
        arb = sum(1 for s in ch.segmentMatches if s.isMask(ROOT.reco.MuonSegmentMatch.Arbitrated))
        out.append("%s%d(n%d,arb%d,dx%s)" % (det, ch.station(), n, arb, ",".join("%.1f" % (s.x - ch.x) for s in ch.segmentMatches)))
    return " ".join(out) if out else "none"
for d in sorted(glob.glob(B + "/*/M/out*.root")) if len(sys.argv) < 2 else sys.argv[1:]:
    s = d.split("/")[-3]
    for ev in Events(d):
        ev.getByLabel(("muhltL3Muons", "type", "HLTX"), hTy)
        if not hTy.isValid() or 2 not in list(hTy.product()): continue
        ev.getByLabel(("muhltL3Muons", "", "HLTX"), hL3); ev.getByLabel(("muhltGlobalMuons", "", "HLTX"), hG); ev.getByLabel(("genParticles", "", "HLTX"), hGen)
        a = ev.eventAuxiliary(); gens = [g for g in hGen.product() if abs(g.pdgId()) == 13 and g.status() == 1]
        G = list(hG.product()) if hG.isValid() else []
        for i, (m, t) in enumerate(zip(hL3.product(), hTy.product())):
            if t != 2: continue
            g = min(gens, key=lambda x: dR(m.eta(), m.phi(), x.eta(), x.phi()), default=None)
            gtxt = "gen pt %.1f dR %.3f mother %d" % (g.pt(), dR(m.eta(), m.phi(), g.eta(), g.phi()), g.mother(0).pdgId() if g.numberOfMothers() else 0) if g else "no gen"
            tk = m.innerTrack()
            gm = [x for x in G if x.innerTrack().key() == tk.key()]
            print("%s %d:%d:%d pt %.1f eta %.2f phi %.2f q %d | %s | trk hits %d chi2/ndf %.2f pterr %.3f" % (s, a.run(), a.luminosityBlock(), a.event(), m.pt(), m.eta(), m.phi(), m.charge(),
                  gtxt, tk.numberOfValidHits(), tk.normalizedChi2(), tk.ptError() / tk.pt()))
            print("   L3 (standalone) segments: %s" % segs(m))
            if gm:
                x = gm[0]
                print("   global: isSA %d isGlb %d sa hits %s glb hits %s | search: %s | arbitrated matches %d | segComp %.3f caloComp %.3f em %.2f had %.2f" % (
                      x.isStandAloneMuon(), x.isGlobalMuon(), x.outerTrack().numberOfValidHits() if x.outerTrack().isNonnull() else "-",
                      x.globalTrack().hitPattern().numberOfValidMuonHits() if x.globalTrack().isNonnull() else "-", segs(x),
                      x.numberOfMatches(ROOT.reco.Muon.SegmentAndTrackArbitration), ROOT.muon.segmentCompatibility(x), x.caloCompatibility(), x.calEnergy().em, x.calEnergy().had))
            else: print("   no muhltGlobalMuons entry")
            if gm:  # residual: standalone segment position minus the search's track prediction in the same chamber (local x, cm), and direction
                pred = {ch.id.rawId(): ch for ch in gm[0].matches()}
                res = []
                for ch in m.matches():
                    p = pred.get(ch.id.rawId())
                    if p is None: res.append("%s%d:not crossed" % ("DT" if ch.detector() == 1 else "CSC", ch.station())); continue
                    res.append("%s%d:dx %.1f+-%.1f ddxdz %.2f" % ("DT" if ch.detector() == 1 else "CSC", ch.station(), ch.x - p.x, p.xErr, ch.dXdZ - p.dXdZ))
                print("   segment - track prediction: " + " ".join(res))
