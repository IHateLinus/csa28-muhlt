"""COPY for module version 3 (16 Dec 2026). Module against python, track by track. NOT CHECKED. usage: compare_module.py <N|R> <bs|mb> <out.root> [events]
N: station mask of every track, matched segments of every muon, L1 label, pT. R: hltPhase2L3Muons made in the timing job against the stored l3_* of the ntuple."""
import sys,math; sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-z-table/code')
from match import *
from DataFormats.FWLite import Events,Handle
P,S,fn=sys.argv[1:4]; D='BsToMuMu' if S=='bs' else 'MinBias'; paths=[p for l,p in files() if l==D][:3]
X=BR+'ms_time run lumi l3_pt l1tk_pt l1tk_eta l1tk_phi'.split(); py={}
if P=='N': z_=np.load(OUT+'tables-scale0.95.npz'); T={q:z_[q] for q in z_.files}; SC,DC=float(T['scale']),T['D']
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
ev=Events(fn); n=tr=dm=0; nm=ns=nl=np_=0; miss=0; both=0; L1=0; objs=0; same=0
hm,hs,hl=Handle('std::vector<reco::io_v1::Muon>'),Handle('std::vector<int>'),Handle('std::vector<int>')
for e in ev:
    x=e.eventAuxiliary(); key=(x.run(),x.luminosityBlock(),x.event())
    if key not in py: miss+=1; continue
    n+=1
    if P=='R':
        e.getByLabel('hltPhase2L3Muons','','MUTODAY',hm); g=sorted(m.pt() for m in hm.product()); objs+=len(g); same+=len(g)==len(py[key]) and np.allclose(g,py[key],rtol=1e-5); continue
    e.getByLabel('muhltMuons','',hm); e.getByLabel('muhltMuons','stations',hs); e.getByLabel('muhltMuons','l1',hl); ms=np.array(hs.product(),int); mm,mu,ndt=py[key]; assert len(ms)==len(mm)
    tr+=len(ms); dm+=int((ms!=mm).sum()); mod={}
    for i,m in enumerate(hm.product()):
        s=set()
        for c in m.matches():
            for g in c.segmentMatches: s.add(g.dtSegmentRef.key() if g.dtSegmentRef.isNonnull() else ndt+g.cscSegmentRef.key())
        mod[m.innerTrack().key()]=(frozenset(s),hl.product()[i]>=0,m.pt())
    objs+=len(mod); both+=len(set(mod)&set(mu)); nm+=len(set(mod)^set(mu)); L1+=sum(v[1] for v in mod.values())
    for j in set(mod)&set(mu): ns+=mod[j][0]!=mu[j][0]; nl+=mod[j][1]!=mu[j][1]; np_+=abs(mod[j][2]/mu[j][2]-1)>1e-5
if P=='R': print('R',S,'events',n,'not in ntuple',miss,'muons',objs,'events with the same pT list',same)
else: print('N',S,'events',n,'not in ntuple',miss,'tracks',tr,'different station mask',dm,'| muons in module',objs,'in both',both,'in one only',nm,'| of both: segments differ',ns,'L1 label differs',nl,'pT differs',np_,'| with L1',L1)
