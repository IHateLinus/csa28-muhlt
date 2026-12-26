"""Which track to keep in a pair on one L1 tracker muon sharing a segment (26 Dec 2026). NOT CHECKED. usage: dup_choice.py <sample> <dup.root>
Per member of each removed pair: pT, valid hits, chi2/ndof, dR to the L1 muon, L1 pT, matched segments, chi2 per segment of the segment to track match in x
(stored MuonChamberMatch, uncertainties as our matching used them), nearest generator muon. Closer = nearer to 1 in pT ratio and near in dR, read by eye."""
import sys, math, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco"); ROOT.gSystem.Load("libDataFormatsL1TMuonPhase2")
hM = Handle("std::vector<reco::io_v1::Muon>"); hI = Handle("std::vector<int>"); hG = Handle("std::vector<reco::io_v1::GenParticle>"); hL = Handle("std::vector<l1t::io_v1::TrackerMuon>")
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
for e in Events(sys.argv[2]):
    e.getByLabel(("dupOff", "", "DUP"), hM); a = hM.product(); e.getByLabel(("dupOn", "", "DUP"), hM); on = {m.innerTrack().key() for m in hM.product()}
    if len(on) == a.size(): continue
    e.getByLabel(("dupOff", "l1", "DUP"), hI); l1 = list(hI.product()); e.getByLabel("genParticles", hG); g = [x for x in hG.product() if x.status() == 1 and abs(x.pdgId()) == 13]
    e.getByLabel("muhltTkMuonsGmtFix", hL); L = hL.product()
    for j in sorted({l1[i] for i, m in enumerate(a) if m.innerTrack().key() not in on}):
        print(sys.argv[1], 'event', e.eventAuxiliary().event(), 'L1 pT %.1f' % L[j].phPt())
        for i, m in enumerate(a):
            if l1[i] != j: continue
            c = [((s.x - k.x) / k.xErr) ** 2 for k in m.matches() for s in k.segmentMatches]
            q = min(g, key=lambda x: D(x.eta(), x.phi(), m.eta(), m.phi()), default=None); t = m.innerTrack()
            print('   %-4s pT %6.1f hits %2d chi2 %.2f dR(L1) %.4f segments %d x match %.2f | gen pT %s dR %s' % ('keep' if t.key() in on else 'drop', m.pt(), t.numberOfValidHits(), t.normalizedChi2(),
                  D(m.eta(), m.phi(), L[j].phEta(), L[j].phPhi()), len(c), sum(c) / max(len(c), 1), '%.1f' % q.pt() if q else '-', '%.4f' % D(q.eta(), q.phi(), m.eta(), m.phi()) if q else '-'))
