"""Offline standalone tracks of offline_cfg.py to npz. usage: dump.py <in.root> <out.npz>. columns lumi evt kind pt eta phi q dxy nhits. kind 0 standAlone, 1 standAlone with beam spot, 2 displaced standAlone"""
import sys,numpy as np,ROOT; ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events,Handle
h=Handle('std::vector<reco::io_v1::Track>'); R=[]; n=[]
for e in Events(sys.argv[1]):
    i=e.eventAuxiliary(); n.append((i.luminosityBlock(),i.event()))
    for k,(l,s) in enumerate((('standAloneMuons',''),('standAloneMuons','UpdatedAtVtx'),('displacedStandAloneMuons',''))):
        e.getByLabel(l,s,'OFFSA',h)
        for t in h.product(): R.append((*n[-1],k,t.pt(),t.eta(),t.phi(),t.charge(),t.dxy(),t.numberOfValidHits()))
np.savez_compressed(sys.argv[2],T=np.array(R),ev=np.array(n)); print('events',len(n),'tracks by kind',np.bincount(np.array(R)[:,2].astype(int)))
