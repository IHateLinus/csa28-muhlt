"""Which track of a duplicate pair has the better link to the muon segments (his 26 Dec 15:58 PT, "which one has the better link to the muon hits/segments").
NOT CHECKED. usage: link_choice.py <sample> <dup.root>. Reads dupOff (all muons) and the pairs that oneMuonPerL1 found (dupOn), whichever track it kept.
Pull of one measurement = (segment - track prediction in the chamber) / sqrt(segment uncertainty^2 + prediction uncertainty^2), the numbers the matching cuts on.
Measurements per segment: position x and direction dx/dz, and y and dy/dz when the segment measures them. Link = sum of pull^2 / number of measurements.
 all = over all matched segments, shared = only segments matched to both tracks, xonly = position x only.
Clear pair (master's definition): exactly one track within dR 0.01 and 15 % in pT of a generator muon (status 1)."""
import sys, math, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco"); ROOT.gSystem.Load("libDataFormatsL1TMuonPhase2")
hM = Handle("std::vector<reco::io_v1::Muon>"); hI = Handle("std::vector<int>"); hG = Handle("std::vector<reco::io_v1::GenParticle>"); hL = Handle("std::vector<l1t::io_v1::TrackerMuon>")
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
def segs(m):
    r = {}
    for k in m.matches():
        for s in k.segmentMatches:
            p = lambda a, b, ea, eb: (a - b) / math.hypot(ea, eb)
            r[(k.id.rawId(), round(s.x, 4), round(s.y, 4), round(s.dXdZ, 5))] = (p(s.x, k.x, s.xErr, k.xErr), p(s.dXdZ, k.dXdZ, s.dXdZErr, k.dXdZErr)) + ((p(s.y, k.y, s.yErr, k.yErr), p(s.dYdZ, k.dYdZ, s.dYdZErr, k.dYdZErr)) if s.hasZed_ else ())
    return r
mean = lambda v: sum(x * x for x in v) / len(v) if v else float('nan')
for e in Events(sys.argv[2]):
    e.getByLabel(("dupOff", "", "DUP"), hM); a = hM.product(); e.getByLabel(("dupOn", "", "DUP"), hM); on = {m.innerTrack().key() for m in hM.product()}
    if len(on) == a.size(): continue
    e.getByLabel(("dupOff", "l1", "DUP"), hI); l1 = list(hI.product()); e.getByLabel("genParticles", hG); g = [x for x in hG.product() if x.status() == 1 and abs(x.pdgId()) == 13]
    e.getByLabel("muhltTkMuonsGmtFix", hL); L = hL.product()
    for j in sorted({l1[i] for i, m in enumerate(a) if m.innerTrack().key() not in on}):
        ii = [i for i in range(a.size()) if l1[i] == j]; S = {i: segs(a[i]) for i in ii}; sh = set.intersection(*[set(S[i]) for i in ii]); T = []
        for i in ii:
            m = a[i]; t = m.innerTrack(); q = min(g, key=lambda x: D(x.eta(), x.phi(), m.eta(), m.phi()), default=None); dr = D(q.eta(), q.phi(), m.eta(), m.phi()) if q else 9
            good = any(D(x.eta(), x.phi(), m.eta(), m.phi()) < .01 and abs(m.pt() / x.pt() - 1) < .15 for x in g)
            T.append(dict(pt=m.pt(), hits=t.numberOfValidHits(), chi2=t.normalizedChi2(), nseg=len(S[i]), nmeas=sum(map(len, S[i].values())), all=mean([p for v in S[i].values() for p in v]),
                          shared=mean([p for k in sh for p in S[i][k]]), xonly=mean([v[0] for v in S[i].values()]), dl1=D(m.eta(), m.phi(), L[j].phEta(), L[j].phPhi()), good=good, gen=q.pt() if q else 0, dr=dr,
                          by=' '.join('%.1f' % mean([v[c] for v in S[i].values() if len(v) > c]) for c in range(4))))
        clear = sum(t['good'] for t in T) == 1 and len(T) == 2
        best = {k: min(range(len(T)), key=lambda i: T[i][k] * s) for k, s in (('all', 1), ('shared', 1), ('xonly', 1), ('hits', -1), ('dl1', 1))}
        print('%s event %d L1 pT %.1f shared segments %d %s %s' % (sys.argv[1], e.eventAuxiliary().event(), L[j].phPt(), len(sh), 'CLEAR' if clear else 'unclear', ' '.join('%s:%s' % (k, 'right' if T[v]['good'] else 'WRONG') for k, v in best.items()) if clear else ''))
        for i, t in enumerate(T):
            print('   pT %6.1f hits %2d chi2 %.2f segments %d measurements %2d link all %6.2f shared %6.2f xonly %6.2f (x, dx, y, dy: %s) dR(L1) %.4f | gen pT %.1f dR %.4f %s' % (t['pt'], t['hits'], t['chi2'], t['nseg'], t['nmeas'], t['all'], t['shared'], t['xonly'], t['by'], t['dl1'], t['gen'], t['dr'], 'GOOD' if t['good'] else ''))
