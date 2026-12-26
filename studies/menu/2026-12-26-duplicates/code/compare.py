"""Duplicate fix test, muon by muon (26 Dec 2026). NOT CHECKED by a second reader.
usage: compare.py <sample> <dup.root> <process of the stored muons>
(a) dupOff against the stored muhltL3Muons: pT, eta, phi, type, l1, track key, in order.
(b-d) dupOn against dupOff: every muon removed, with the one kept, the nearest generator muon of each, and how many L1 and generator muons are close.
(e) path decisions off and on from the DUP trigger results. FIXME: the module-only paths are Mu50, Mu37_Mu27 and TriMu; no isolated path is remade."""
import sys, math, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
name, fn, X = sys.argv[1:4]
hM = Handle("std::vector<reco::io_v1::Muon>"); hI = Handle("std::vector<int>"); hG = Handle("std::vector<reco::io_v1::GenParticle>"); hT = Handle("edm::TriggerResults")
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
def mu(e, lab, proc):
    if not e.getByLabel((lab, "", proc), hM): return None
    m = hM.product(); e.getByLabel((lab, "type", proc), hI); t = list(hI.product()); e.getByLabel((lab, "l1", proc), hI); l = list(hI.product())
    if not (len(t) == len(l) == m.size()): raise SystemExit('type and l1 not aligned with the muons')
    return [(x.pt(), x.eta(), x.phi(), t[i], l[i], x.innerTrack().key(), x.innerTrack().numberOfValidHits(), x.innerTrack().normalizedChi2()) for i, x in enumerate(m)]
n = nsto = ndiff = noff = non = nrem = 0; dec = {}
for e in Events(fn):
    n += 1; ev = e.eventAuxiliary().event(); s, a, b = mu(e, 'muhltL3Muons', X), mu(e, 'dupOff', 'DUP'), mu(e, 'dupOn', 'DUP')
    if a is None or b is None: raise SystemExit('no remade muons in event %d' % ev)
    noff += len(a); non += len(b)
    if s is not None: nsto += 1; ndiff += [x[:6] for x in s] != [x[:6] for x in a]
    if [x for x in a if x in b] != b: raise SystemExit('dupOn is not an ordered subset of dupOff in event %d' % ev)
    e.getByLabel(("genParticles", "", ""), hG); g = [(x.pt(), x.eta(), x.phi()) for x in hG.product() if x.status() == 1 and abs(x.pdgId()) == 13]
    for r in [x for x in a if x not in b]:
        nrem += 1; k = [x for x in b if x[4] == r[4] and r[4] >= 0]
        near = lambda x: min([(D(q[1], q[2], x[1], x[2]), q[0]) for q in g], default=(9, 0))
        print('  %s event %d removed pT %.1f hits %d chi2 %.2f genmu dR %.4f pT %.1f | kept %s | generator muons within 0.05: %d' % (name, ev, r[0], r[6], r[7], *near(r),
              ' ; '.join('pT %.1f hits %d chi2 %.2f genmu dR %.4f pT %.1f dR to removed %.3f' % (x[0], x[6], x[7], *near(x), D(x[1], x[2], r[1], r[2])) for x in k), sum(D(q[1], q[2], r[1], r[2]) < .05 for q in g)))
    e.getByLabel(("TriggerResults", "", "DUP"), hT); tr = hT.product(); nm = e.object().triggerNames(tr); acc = {str(nm.triggerName(i)): bool(tr.accept(i)) for i in range(tr.size())}
    for p in ('mu50', 'mu37', 'trimu'):
        d = dec.setdefault(p, [0, 0, []]); d[0] += acc[p + 'Off']; d[1] += acc[p + 'On']
        if acc[p + 'Off'] != acc[p + 'On']: d[2].append(ev)
print('%s events with inputs %d | with stored muons %d, not identical to option off %d | muons off %d on %d removed %d' % (name, n, nsto, ndiff, noff, non, nrem))
print('  accepts off -> on: ' + ', '.join('%s %d -> %d changed %s' % (p, *d) for p, d in dec.items()))
