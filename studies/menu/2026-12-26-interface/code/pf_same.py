"""Full menu with PF on, unpatched against patched customiseMuhlt.py (26 Dec 2026). usage: pf_same.py <sample> <base out.root> <patched out.root>"""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
hT = Handle("edm::TriggerResults"); C = {'muhltL3Muons': "std::vector<reco::io_v1::Muon>", 'muhltGlobalMuons': "std::vector<reco::io_v1::Muon>", 'hltParticleFlowTmp': "std::vector<reco::io_v1::PFCandidate>", 'hltAK4PFPuppiJets': "std::vector<reco::io_v1::PFJet>"}
H = {k: Handle(v) for k, v in C.items()}
def rd(fn):
    r = {}
    for e in Events(fn):
        d = {}
        for k in C: d[k] = [(x.pt(), x.eta(), x.phi()) for x in H[k].product()] if e.getByLabel((k, "", "HLTX"), H[k]) else None
        e.getByLabel(("TriggerResults", "", "HLTX"), hT); t = hT.product(); nm = e.object().triggerNames(t)
        a = e.eventAuxiliary(); r[(a.run(), a.luminosityBlock(), a.event())] = (d, {str(nm.triggerName(i)): bool(t.accept(i)) for i in range(t.size())})
    return r
a, b = rd(sys.argv[2]), rd(sys.argv[3]); both = set(a) & set(b); print(sys.argv[1], 'events', len(a), len(b), 'common', len(both))
for k in C:
    print('  %-20s made base %d patched %d | objects patched %d | different where both made it %d | only base %d only patched %d' % (k, sum(a[e][0][k] is not None for e in both), sum(b[e][0][k] is not None for e in both),
          sum(len(b[e][0][k] or []) for e in both), sum(a[e][0][k] != b[e][0][k] for e in both if a[e][0][k] is not None and b[e][0][k] is not None),
          sum(a[e][0][k] is not None and b[e][0][k] is None for e in both), sum(a[e][0][k] is None and b[e][0][k] is not None for e in both)))
ch = [(e[2], p) for e in sorted(both) for p in a[e][1] if p.startswith('HLT_') and a[e][1][p] != b[e][1].get(p)]
print('  HLT path decisions that differ', len(ch), ch[:10], '| accepts summed over paths', sum(v for e in both for p, v in b[e][1].items() if p.startswith('HLT_')))
