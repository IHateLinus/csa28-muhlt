"""Muon pt, eta, phi per event from the small EDM file. l3 = hltPhase2L3Muons, fix = fixed L1 tracker muons. usage: to_npz.py <in.root> <out.npz>"""
import sys, numpy as np, ROOT
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
hm = Handle('vector<reco::io_v1::Muon>'); hl = Handle('vector<l1t::io_v1::TrackerMuon>')
ev, l3, fix = [], [], []
for e in Events(sys.argv[1]):
    i = e.eventAuxiliary().id(); n = len(ev); ev.append((i.run(), i.luminosityBlock(), i.event()))
    e.getByLabel(('hltPhase2L3Muons', '', 'MURELFIX'), hm); e.getByLabel(('muhltTkMuonsGmtFix', '', 'MURELFIX'), hl)
    l3 += [(n, m.pt(), m.eta(), m.phi()) for m in hm.product()]
    fix += [(n, m.phPt(), m.phEta(), m.phPhi()) for m in hl.product()]
np.savez_compressed(sys.argv[2], ev=np.array(ev, 'i8').reshape(-1, 3), l3=np.array(l3, 'f8').reshape(-1, 4), fix=np.array(fix, 'f8').reshape(-1, 4))
print('events', len(ev), 'HLT muons', len(l3), 'fixed L1 muons', len(fix))
