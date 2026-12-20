"""Check 1 of the menu plan (20 Dec 2026). MuhltPromptMuons against python, track by track. Copy of compare_module.py of 2026-12-16-module-v3, changes marked V1. NOT CHECKED.
V1: python muons also need track chi2/ndof < 2.04 when pT <= 200 (chi2 and ndof from sa-with-track-v1/trackfit, as nol1.py). V1: the candidate collection is checked to be aligned with the muons (same count, same pT, same track).
Old header: COPY for module version 3 (16 Dec 2026). Module against python, track by track. usage: compare_module.py <N|R> <bs|mb> <out.root> [events]
N: station mask of every track, matched segments of every muon, L1 label, pT. R: hltPhase2L3Muons made in the timing job against the stored l3_* of the ntuple."""
import sys,math; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/code')
from match import *
from DataFormats.FWLite import Events,Handle
P,S,fn=sys.argv[1:4]; D='BsToMuMu' if S=='bs' else 'MinBias'; paths=[p for l,p in files() if l==D][:3]
X=BR+'ms_time run lumi l3_pt l1tk_pt l1tk_eta l1tk_phi'.split(); py={}
if P=='N': z_=np.load(OUT+'tables-scale0.95.npz'); T={q:z_[q] for q in z_.files}; SC,DC=float(T['scale']),T['D']
CH={}   # V1
for p_ in paths:
    for u in np.load('/ceph/users/yagil/muhlt/sa-with-track-v1/trackfit/'+D+'__'+p_.split('/')[-1][:-5]+'.npz')['T']: CH[(int(u[0]),int(u[1]),np.float32(u[2]))]=u[5]/max(u[6],1)
for p_ in paths:
    a=uproot.open(p_.replace('probe-v14-prod-v1','probe-v15-prod-v1'))['probe/t'].arrays(X); ids=list(zip(ak.to_list(a.run),ak.to_list(a.lumi),ak.to_list(a.evt)))
    if P=='R':
        for i,k in enumerate(ids): py[k]=sorted(ak.to_list(a.l3_pt[i]))
        continue
    p=pairs(a,T); k=passes(p,SC,DC); dt=gs[np.searchsorted(gid,f(a.ms_id,np.int64))]<4; tm=f(a.ms_time); k&=((dt&((tm==0)|(tm<=-998)))|(np.abs(tm+np.where(dt,.014,.174))<=12.5))[p['m']]; M=mask(p,k); to=off(a.trk_pt); mo=off(a.ms_id); nt=ak.to_numpy(ak.num(a.trk_pt)); segs={}
    for t,m in zip(p['t'][k],p['m'][k]): segs.setdefault(int(t),set()).add(int(m))
    for i,key in enumerate(ids):
        ndt=int((((ak.to_numpy(a.ms_id[i])>>25)&7)==1).sum()); e,ph=ak.to_numpy(a.trk_eta[i]),ak.to_numpy(a.trk_phi[i]); z=ak.to_numpy(a.l1tk_pt[i])>2; le,lp=ak.to_numpy(a.l1tk_eta[i])[z],ak.to_numpy(a.l1tk_phi[i])[z]
        mm=M[to[i]:to[i]+nt[i]]; py[key]=(mm,{j:(frozenset(s-mo[i] for s in segs[to[i]+j]),bool((np.hypot(e[j]-le,wrap(ph[j].astype(float)-lp))<.025).any()),float(a.trk_pt[i][j])) for j in np.where((nst(mm)>=np.where(region(e)==2,2,1))&(ak.to_numpy(a.trk_pt[i])>3))[0]},ndt); py[key]=(mm,{j:v for j,v in py[key][1].items() if v[1] or nst(mm[j])>=2},ndt)
        py[key]=(mm,{j:v for j,v in py[key][1].items() if v[2]>200 or not CH.get((key[1],key[2],np.float32(v[2])),0.)>=2.04},ndt)   # V1 chi2, a track without fit info is kept as nol1.py
ev=Events(fn); n=tr=dm=0; nm=ns=nl=np_=0; miss=0; both=0; L1=0; objs=0; same=0
hm,hs,hl=Handle('std::vector<reco::io_v1::Muon>'),Handle('std::vector<int>'),Handle('std::vector<int>'); hc=Handle('std::vector<reco::io_v1::RecoChargedCandidate>'); bad_align=0   # V1
for e in ev:
    x=e.eventAuxiliary(); key=(x.run(),x.luminosityBlock(),x.event())
    if key not in py: miss+=1; continue
    n+=1
    if P=='R':
        e.getByLabel('hltPhase2L3Muons','','MUTODAY',hm); g=sorted(m.pt() for m in hm.product()); objs+=len(g); same+=len(g)==len(py[key]) and np.allclose(g,py[key],rtol=1e-5); continue
    e.getByLabel('muhltMuons','',hm); e.getByLabel('muhltMuons','stations',hs); e.getByLabel('muhltMuons','l1',hl); ms=np.array(hs.product(),int); mm,mu,ndt=py[key]; assert len(ms)==len(mm)
    e.getByLabel('muhltMuons','',hc); cs=hc.product(); mus=hm.product(); bad_align+=len(cs)!=len(mus) or any(abs(c.pt()-m.pt())>1e-6 or c.track().key()!=m.innerTrack().key() for c,m in zip(cs,mus))   # V1
    tr+=len(ms); dm+=int((ms!=mm).sum()); mod={}
    for i,m in enumerate(hm.product()):
        s=set()
        for c in m.matches():
            for g in c.segmentMatches: s.add(g.dtSegmentRef.key() if g.dtSegmentRef.isNonnull() else ndt+g.cscSegmentRef.key())
        mod[m.innerTrack().key()]=(frozenset(s),hl.product()[i]>=0,m.pt())
    objs+=len(mod); both+=len(set(mod)&set(mu)); nm+=len(set(mod)^set(mu)); L1+=sum(v[1] for v in mod.values())
    for j in set(mod)&set(mu): ns+=mod[j][0]!=mu[j][0]; nl+=mod[j][1]!=mu[j][1]; np_+=abs(mod[j][2]/mu[j][2]-1)>1e-5
if P=='R': print('R',S,'events',n,'not in ntuple',miss,'muons',objs,'events with the same pT list',same)
else: print('N',S,'events',n,'not in ntuple',miss,'tracks',tr,'different station mask',dm,'| muons in module',objs,'in both',both,'in one only',nm,'| of both: segments differ',ns,'L1 label differs',nl,'pT differs',np_,'| with L1',L1,'| events with candidates not aligned',bad_align)
