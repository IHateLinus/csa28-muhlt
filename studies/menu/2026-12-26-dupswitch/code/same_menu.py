"""Two outputs of the full menu, event by event (26 Dec 2026). usage: same_menu.py <name> <a out.root> <b out.root>
Our muons (pT, eta, phi, track key) and tracks (pT), and every HLT_ path decision."""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
hM = Handle("std::vector<reco::io_v1::Muon>"); hK = Handle("std::vector<reco::io_v1::Track>"); hT = Handle("edm::TriggerResults")
def rd(fn):
    r = {}
    for e in Events(fn):
        m = [(x.pt(), x.eta(), x.phi(), x.innerTrack().key()) for x in hM.product()] if e.getByLabel(("muhltL3Muons", "", "HLTX"), hM) else None
        k = [x.pt() for x in hK.product()] if e.getByLabel(("hltGeneralTracks", "", "HLTX"), hK) else None
        e.getByLabel(("TriggerResults", "", "HLTX"), hT); t = hT.product(); nm = e.object().triggerNames(t); a = e.eventAuxiliary()
        r[(a.run(), a.luminosityBlock(), a.event())] = (m, k, {str(nm.triggerName(i)): bool(t.accept(i)) for i in range(t.size()) if str(nm.triggerName(i)).startswith('HLT_')})
    return r
a, b = rd(sys.argv[2]), rd(sys.argv[3]); assert set(a) == set(b), 'events differ %d %d' % (len(a), len(b))
dm = [e for e in sorted(a) if a[e][0] != b[e][0]]; ch = [(e[2], p, a[e][2][p], b[e][2].get(p)) for e in sorted(a) for p in a[e][2] if a[e][2][p] != b[e][2].get(p)]
print(sys.argv[1], 'events', len(a), 'paths', len(a[min(a)][2]), len(b[min(b)][2]), '| muons', sum(len(v[0] or []) for v in a.values()), sum(len(v[0] or []) for v in b.values()), '| events with different muons', len(dm),
      '| different tracks', sum(a[e][1] != b[e][1] for e in a), '| path decisions that differ', len(ch), '| accepts', sum(sum(v[2].values()) for v in a.values()), sum(sum(v[2].values()) for v in b.values()))
for e in dm[:10]: print('   event', e[2], 'a', [tuple(round(x, 3) for x in m) for m in a[e][0] or []], 'b', [tuple(round(x, 3) for x in m) for m in b[e][0] or []])
for c in ch[:20]: print('   ', c)
