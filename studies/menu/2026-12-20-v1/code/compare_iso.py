"""Check 1b: MuhltTrackIso against the python definition (studies/iso/2026-12-18-track-iso-ttbar/code/cands.py) computed here from the ntuple tracks
of the same events, for every muon of MuhltPromptMuons. NOT CHECKED. usage: compare_iso.py <bs|mb> <out.root> [events]"""
import sys; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/code')
from match import *
from DataFormats.FWLite import Events,Handle
S,fn=sys.argv[1:3]; D='BsToMuMu' if S=='bs' else 'MinBias'; paths=[p for l,p in files() if l==D][:3]; T={}
for p_ in paths:
    a=uproot.open(p_.replace('probe-v14-prod-v1','probe-v15-prod-v1'))['probe/t'].arrays('run lumi evt trk_pt trk_eta trk_phi trk_dz'.split())
    for i in range(len(a)): T[(int(a.run[i]),int(a.lumi[i]),int(a.evt[i]))]=[np.asarray(a[b][i],float) for b in ('trk_pt','trk_eta','trk_phi','trk_dz')]
hm,hd,hv=Handle('std::vector<reco::io_v1::Muon>'),Handle('edm::ValueMap<bool>'),Handle('edm::ValueMap<float>'); n=nm=bad=dbad=0; mx=0.; npass=0
for e in Events(fn):
    x=e.eventAuxiliary(); k=(x.run(),x.luminosityBlock(),x.event())
    if k not in T: continue
    n+=1; pt,eta,phi,dz=T[k]; e.getByLabel('muhltMuons','',hm); e.getByLabel('muhltIso','',hd); e.getByLabel('muhltIso','value',hv)
    for i,m in enumerate(hm.product()):
        j=m.innerTrack().key(); d=np.hypot(eta-eta[j],np.mod(phi-phi[j]+np.pi,2*np.pi)-np.pi); c=(d<.3)&(pt>.8); c[j]=False
        r=pt[c&(np.abs(dz-dz[j])<.05)].sum()/pt[j]; v=hv.product().get(i); b=hd.product().get(i); nm+=1; npass+=b
        mx=max(mx,abs(v-r)); bad+=abs(v-r)>1e-4*max(1,r); dbad+=b!=(r<.25)
print(S,'events',n,'muons',nm,'isolated',npass,'| value differs (1e-4)',bad,'largest difference',mx,'| decision differs',dbad)
