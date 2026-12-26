import math,ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
hT=Handle("std::vector<reco::io_v1::Track>"); hL=Handle("std::vector<l1t::io_v1::TrackerMuon>"); hG=Handle("std::vector<reco::io_v1::GenParticle>"); hM=Handle("std::vector<reco::io_v1::Muon>"); hI=Handle("std::vector<int>")
D=lambda a,b,c,d: math.hypot(a-c,(b-d+math.pi)%(2*math.pi)-math.pi)
ev=Events('/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/run/ours-fixL1_zmm/out.root')
for e in ev:
    if e.eventAuxiliary().event()!=7615: continue
    e.getByLabel("genParticles",hG); e.getByLabel(("hltGeneralTracks","","HLTX"),hT); T=hT.product(); e.getByLabel(("muhltTkMuonsGmtFix","","HLTX"),hL); L=hL.product()
    e.getByLabel(("muhltL3Muons","stations","HLTX"),hI); st=list(hI.product())
    for g in hG.product():
        if g.status()==1 and abs(g.pdgId())==13 and g.pt()>5:
            print('gen',g.pt(),g.eta(),g.phi())
            for i,t in enumerate(T):
                if D(t.eta(),t.phi(),g.eta(),g.phi())<.03 and t.pt()>2: print('  track',i,'pt %.1f eta %.4f hits %d chi2 %.2f dR %.4f stations mask %s'%(t.pt(),t.eta(),t.numberOfValidHits(),t.normalizedChi2(),D(t.eta(),t.phi(),g.eta(),g.phi()),bin(st[i])))
            for m in L:
                if D(m.phEta(),m.phPhi(),g.eta(),g.phi())<.1: print('  L1 pt %.1f eta %.4f dR %.4f'%(m.phPt(),m.phEta(),D(m.phEta(),m.phPhi(),g.eta(),g.phi())))
    break
