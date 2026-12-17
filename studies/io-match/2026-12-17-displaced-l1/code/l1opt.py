"""What an L1 requirement costs for displaced muons. usage: l1opt.py
A. Yagil, 17 Dec, "I do not understand point 2. what does it mean L1 condition? what are the options?"
Our displaced standalone (three stations in step 2, Kalman pT exists), displaced gun without pileup, odd events, true pT > 3, |eta| < 2.4, start < 50 cm. Cone 1.0 to the true muon, as in 2026-12-17-three-stations.
L1 objects of the ntuple: l1tkfix (L1 tracker muon, > 2 GeV) and l1sa (L1 standalone, kind 0 prompt and kind 1 displaced, any pT).
found            our muon is there, no L1 asked
L1 within d      our muon has an l1sa within d. The earlier numbers use 0.3
L1 on this side  an l1sa within 1.0 of the true muon, whether or not we match it        any L1 = an l1sa anywhere in the event, the gun has two muons back to back
MinBias, PU200, 5500 events, odd and even, segments left by our tracks. Events with a candidate above the pT cut, and the same with the L1 asked."""
import sys,os,glob,csv,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); W='/ceph/users/yagil/muhlt/kfseg-v1/runs/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
def lines(p): return {(int(l[0]),int(l[1]),int(l[2])):int(l[4]) for l in (x.split() for x in open(p)) if l}
def kal(p): return {(int(r[0]),int(r[1]),int(r[2])):(1/max(abs(r[4]),1e-4) if r[3]==0 else 0.) for r in np.loadtxt(p)}
BR='evt lumi l1sa_pt l1sa_eta l1sa_phi l1sa_kind l1tkfix_pt l1tkfix_eta l1tkfix_phi'.split(); K=kal(W+'gun50/v2/slots-kf1.txt'); R=[]; DS=(.3,.6,1.); DR=[]
def ob(a,e,q,k=None): z=np.c_[[np.asarray(a[q+v][e],float) for v in('_eta','_phi','_pt')]].T.reshape(-1,3); return z if k is None else z[np.asarray(a['l1sa_kind'][e])==k]
for p in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')):
    nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}gun50/{nm}.npz')['T']; N=lines(f'{W}gun50/{nm}-slots.txt'); k3=[tuple(int(v) for v in r[:3]) for r in T]; ns=np.array([N.get(q,0) for q in k3]); pt=np.array([K.get(q,0.) for q in k3]); good=(pt>0)&((T[:,3]==1)|(ns>=3)); by={}
    for x,r in enumerate(k3):
        if good[x]: by.setdefault(r[:2],[]).append(x)
    a=uproot.open(p)['probe/t'].arrays(BR+['tp_'+v for v in('pt','eta','phi','vx','vy')])
    for e in np.where(np.asarray(a.evt)%2==1)[0]:
        i=np.array(by.get((int(a.lumi[e]),int(a.evt[e])),[]),int); C=T[i][:,4:6]; l=ob(a,e,'l1sa'); l0,l1=ob(a,e,'l1sa',0),ob(a,e,'l1sa',1); tk=ob(a,e,'l1tkfix'); tk=tk[tk[:,2]>2]
        for q,et,ph,x,y in zip(*[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','vx','vy')]):
            if not(q>3 and abs(et)<2.4 and np.hypot(x,y)<50): continue
            near=lambda Z,E,F,d:bool(len(Z)) and bool((np.hypot(Z[:,0]-E,wrap(Z[:,1]-F))<d).any()); h=[c for c in C if np.hypot(c[0]-et,wrap(c[1]-ph))<1]; f=bool(h)
            if h and len(l): DR.append(min(np.hypot(l[:,0]-c[0],wrap(l[:,1]-c[1])).min() for c in h))
            R.append([q,et,abs(-x*np.sin(ph)+y*np.cos(ph)),f]+[any(near(l,*c,d) for c in h) for d in DS]+[f and near(l,et,ph,1.),f and near(l0,et,ph,1.),f and near(l1,et,ph,1.),f and len(l)>0,f and near(tk,et,ph,1.),f and len(l[l[:,2]>5])>0 and near(l[l[:,2]>5],et,ph,1.)])
R=np.array(R,float); NM=['found','L1 SA 0.3','L1 SA 0.6','L1 SA 1.0','L1 SA this side','prompt kind this side','displaced kind this side','L1 SA anywhere','L1 tracker this side','L1 SA > 5 GeV this side']; w=csv.writer(open(H+'/../out/gun.csv','w')); w.writerow(['region','dxy','pT','N']+NM); rg=np.where(abs(R[:,1])<.83,0,np.where(abs(R[:,1])<1.24,1,2))
for g in(-1,0,1,2):
    for lo,hi in((0,50),(0,5),(5,20),(20,50)):
        for a,b in((3,1e9),(3,10),(10,30),(30,1e9)):
            h=((g<0)|(rg==g))&(R[:,2]>=lo)&(R[:,2]<hi)&(R[:,0]>=a)&(R[:,0]<b); r=[['all','barrel','overlap','endcap'][g+1],f'{lo}-{hi}',f'{a}-{b:g}',int(h.sum())]+[int(v) for v in R[h,3:].sum(0)]; w.writerow(r)
            if (g<0 and (lo,hi)==(0,50)) or a==3 and b>1e8: print(*r[:4],' | '.join(f'{n} {v} {100*v/r[3]:.1f}%' for n,v in zip(NM,r[4:])))
print('dR of our muon to the nearest l1sa of the event, 16 50 84 90 95%',np.percentile(DR,[16,50,84,90,95]).round(2),len(DR))
np.savez_compressed(H+'/../out/gun.npz',R=R,names=NM)
# MinBias
Tm=np.load(W+'minbias/minbias.npz')['T']; K={}; N={}
for i in range(5): K.update(kal(f'{W}minbias/minbias-{i}-kf1.txt')); N.update(lines(f'{W}minbias/minbias-{i}.txt'))
k3=[tuple(int(v) for v in r[:3]) for r in Tm]; ns=np.array([N.get(q,0) for q in k3]); pt=np.array([K.get(q,0.) for q in k3]); sel=(Tm[:,3]==1)&((Tm[:,4]==1)|(ns>=3))&(pt>3); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa; L1={}
for lab,p in sa.cc.paths():
    if lab=='MinBias':
        a=uproot.open(p)['probe/t'].arrays(BR)
        for e in range(len(a)): L1[int(a.lumi[e]),int(a.evt[e])]=ob(a,e,'l1sa')
print('MinBias events',len(L1),'with an l1sa',sum(len(v)>0 for v in L1.values())); w=csv.writer(open(H+'/../out/minbias.csv','w')); w.writerow('pT_above events no_L1 within0.3 within0.6 within1.0 anywhere'.split())
for c in(3,5,10,20):
    S=[set() for _ in range(5)]
    for x in np.where(sel&(pt>c))[0]:
        k=k3[x][:2]; l=L1[k]; S[0].add(k); d=np.hypot(l[:,0]-Tm[x,6],wrap(l[:,1]-Tm[x,7])).min() if len(l) else 99
        for y,t in enumerate((.3,.6,1.,50)): d<t and S[1+y].add(k)
    r=[c,len(L1)]+[len(s) for s in S]; w.writerow(r); print('MinBias above',*r)
print('END ok')
