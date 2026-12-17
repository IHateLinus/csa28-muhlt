"""Full offline muons of offmu_cfg.py to npz. usage: dump.py <out.npz> <in.root> ...
columns lumi evt kind pt eta phi q dxy tracker global stations (dxy 999 = not stored, for muons)
kind 0 muons1stStep, 1 displacedMuons (tracker, global flags and number of matched stations from reco::Muon), 2 displacedStandAloneMuons track, 3 generalTracks with pt > 3, 4 displacedTracks with pt > 3 (flags 0)"""
import sys,numpy as np,ROOT; ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events,Handle
hm=Handle('std::vector<reco::io_v1::Muon>'); ht=Handle('std::vector<reco::io_v1::Track>'); R=[]; n=[]
for p in sys.argv[2:]:
    for e in Events(p):
        i=e.eventAuxiliary(); k=(i.luminosityBlock(),i.event()); n.append(k)
        for q,l in((0,'muons1stStep'),(1,'displacedMuons')):
            e.getByLabel(l,'','OFFMU',hm)
            for t in hm.product(): R.append((*k,q,t.pt(),t.eta(),t.phi(),t.charge(),999,t.isTrackerMuon(),t.isGlobalMuon(),t.numberOfMatchedStations()))
        for q,l in((2,'displacedStandAloneMuons'),(3,'generalTracks'),(4,'displacedTracks')):
            e.getByLabel(l,'','OFFMU',ht)
            for t in ht.product():
                if q==2 or t.pt()>3: R.append((*k,q,t.pt(),t.eta(),t.phi(),t.charge(),t.dxy(),0,0,0))
R=np.array(R,float); np.savez_compressed(sys.argv[1],T=R,ev=np.array(n)); print('events',len(n),'distinct',len(set(n)),'by kind',np.bincount(R[:,2].astype(int)))
