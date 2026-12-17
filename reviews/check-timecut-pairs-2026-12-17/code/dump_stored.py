"""Stored final muons of the fixed-L1 production to npz for the blind check. columns run lumi evt pt eta phi q dz. dz from vertex and momentum at (0,0). usage: dump_stored.py <files.txt> <outdir>"""
import sys,numpy as np,ROOT; ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events,Handle
h=Handle('vector<reco::io_v1::Muon>'); R={}; N={}
for l in open(sys.argv[1]):
    s,p=l.split(); n=0
    for e in Events(p.replace('probe-v15-prod-v1','release-fixed-l1-v1/prod')):
        i=e.eventAuxiliary().id(); n+=1; e.getByLabel(('hltPhase2L3Muons','','MURELFIX'),h)
        for m in h.product(): R.setdefault(s,[]).append((i.run(),i.luminosityBlock(),i.event(),m.pt(),m.eta(),m.phi(),m.charge(),m.vz()-(m.vx()*m.px()+m.vy()*m.py())/m.pt()*m.pz()/m.pt()))
    N[s]=N.get(s,0)+n
for s in R: np.savez_compressed(f'{sys.argv[2]}/stored_muons_{s}.npz',M=np.array(R[s])); print(s,'events',N[s],'muons',len(R[s]))
