"""Muons and decisions of two legs.root files, event by event (26 Dec 2026). usage: same_all.py <sample> <old> <new>"""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
hM = Handle("std::vector<reco::io_v1::Muon>"); hI = Handle("std::vector<int>"); hT = Handle("edm::TriggerResults")
def rd(fn):
    r = {}
    for e in Events(fn):
        x = []
        for lab in ('muhltL3Muons', 'muhltL3MuonsS'):
            for inst in ('', 'l1Matched'):
                if e.getByLabel((lab, inst, 'LEG'), hM): x.append((lab, inst, [(m.pt(), m.eta(), m.phi(), m.innerTrack().key(), m.numberOfMatchedStations()) for m in hM.product()]))
            for i in ('type', 'l1'):
                if e.getByLabel((lab, i, 'LEG'), hI): x.append((lab, i, list(hI.product())))
        e.getByLabel(("TriggerResults", "", "LEG"), hT); t = hT.product()
        a = e.eventAuxiliary(); r[(a.run(), a.luminosityBlock(), a.event())] = (x, [bool(t.accept(i)) for i in range(t.size())])
    return r
a, b = rd(sys.argv[2]), rd(sys.argv[3]); assert set(a) == set(b), 'events differ'
print(sys.argv[1], 'events', len(a), 'muon collections per event', {len(v[0]) for v in b.values()}, 'muons old menu', sum(len(x[2]) for v in b.values() for x in v[0] if x[:2] == ('muhltL3Muons', '')), 'all rules', sum(len(x[2]) for v in b.values() for x in v[0] if x[:2] == ('muhltL3MuonsS', '')),
      '| events with different muons', sum(a[k][0] != b[k][0] for k in a), 'different decisions', sum(a[k][1] != b[k][1] for k in a))
