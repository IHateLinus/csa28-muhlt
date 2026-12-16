"""Where the displaced muons are lost in the release tracking. NOT CHECKED. usage: trk_steps.py <file> ... Two muons back to back, no pileup. A seed or track belongs to a muon if it lies within 0.5 rad in phi and 0.5 in eta of its direction, no pT asked.
pixel tracks, seeds (LST, all kinds), tracks before the selection, global tracks (after the neural network selection), muons of |eta| < 2.4, pT > 3"""
import sys,numpy as np,ROOT; ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events,Handle
hg=Handle('std::vector<reco::io_v1::GenParticle>'); ht=Handle('std::vector<reco::io_v1::Track>'); hs=Handle('std::vector<TrajectorySeed>'); w=lambda x:(x+np.pi)%(2*np.pi)-np.pi; R=[]
for fn in sys.argv[1:]:
    for e in Events(fn):
        e.getByLabel('genParticles',hg); T=[]
        for l in('hltPhase2PixelTracks','hltInitialStepTracks','hltGeneralTracks'): e.getByLabel(l,'','TRKSTEP',ht); T.append(np.array([(t.eta(),t.phi()) for t in ht.product()]).reshape(-1,2))
        for g in hg.product():
            if abs(g.pdgId())!=13 or g.status()!=1 or g.pt()<3 or abs(g.eta())>2.4: continue
            r=np.hypot(g.vx(),g.vy()); d=abs(-g.vx()*np.sin(g.phi())+g.vy()*np.cos(g.phi())); R.append([r,d,g.pt(),g.eta()]+[bool(((np.abs(t[:,0]-g.eta())<.5)&(np.abs(w(t[:,1]-g.phi()))<.5)).any()) for t in T])
R=np.array(R,float); np.save('/tmp/claude-31008/s/948601732577/scratchpad/trk_steps.npy',R)
for n,c in(('start r',0),('dxy',1)):
    for lo,hi in((0,1),(1,2),(2,5),(5,10),(10,20),(20,30),(30,50),(0,50)): h=(R[:,c]>=lo)&(R[:,c]<hi); print(n,lo,hi,'muons',int(h.sum()),'pixel tracks, before selection, global',R[h][:,4:].sum(0).astype(int))
