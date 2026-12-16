"""Looks behind the objections. Reads the per-file tables only. Run after summarize.py."""
import glob, numpy as np
D='/ceph/users/yagil/muhlt/check-time-cut/perfile/'; ODT,OCSC=-0.014,-0.174
def wrap(x): return (x+np.pi)%(2*np.pi)-np.pi
tails=[]; ndt=0; ndtbad=0; nseg1=0; ncal=0; mb=[]; dup={}
for lab in('BsToMuMu','ZMM','MinBias'):
    for fi,f in enumerate(sorted(glob.glob(D+lab+'_*.npz'))):
        z=np.load(f); c=z['cand']; s=z['segs']; t=z['tru']; par=z['evt']%2
        if lab=='MinBias':
            for a in t[(t[:,1]==0)&(t[:,2]>2)]: dup.setdefault((round(float(a[2]),3),round(float(a[3]),3),round(float(a[4]),3)),[]).append((fi,int(a[0]),int(a[6]),int(par[int(a[0])])))
        ci=s[:,0].astype(int)
        for n in np.where((c[:,2]==0)&(np.abs(c[:,3])<0.2))[0]:
            tr=t[(t[:,0]==c[n,0])&(t[:,2]>2)]; d=np.hypot(tr[:,3]-c[n,4],wrap(tr[:,4]-c[n,5])); tr=tr[d<0.2]
            if len(tr)==0 or (tr[:,6]!=0).any(): continue
            r=s[ci==n]; dt=r[:,1]<4; use=~dt|((r[:,2]!=-999)&(r[:,2]!=0)); ndt+=dt.sum(); ndtbad+=(dt&~use).sum(); ncal+=1; nseg1+=use.sum()==1
            v=(r[:,2]-np.where(dt,ODT,OCSC))[use]; tm=np.median(v)
            if abs(tm)>6.8: tails.append((lab,int(par[int(c[n,0])]),round(float(tm),1),len(v),round(float(v.max()-v.min()),1),round(float(1/abs(c[n,3])),1),round(float(c[n,4]),2),round(float(tr[:,2].max()),1),round(float(tr[:,5].min()),1)))
print('candidates of the calibration kind, even and odd:',ncal,'| DT segments in them',int(ndt),'of which without usable time',int(ndtbad),'| candidates with one usable segment',int(nseg1))
print('candidates of the calibration kind outside +-6.8 ns: %d. columns: sample, parity, time, usable segments, spread of the segment times, cand pT, eta, largest true pT in cone, smallest true r'%len(tails))
for x in sorted(tails,key=lambda a:a[2]): print('  ',x)
tt=np.array([x[2] for x in tails]); print('their times, counts in edges -100,-62.5,-37.5,-12.5,-6.8,6.8,12.5,37.5,62.5,100:',np.histogram(tt,[-100,-62.5,-37.5,-12.5,-6.8,6.8,12.5,37.5,62.5,100])[0].tolist())
# the same pileup muon in more than one MinBias event
n1=len(dup); rep={k:v for k,v in dup.items() if len(set((a,b) for a,b,_,_ in v))>1}
print('MinBias true pileup muons pT>2 (distinct pt,eta,phi): %d. seen in more than one event: %d. of these seen in an even and in an odd event: %d'%(n1,len(rep),sum(1 for v in rep.values() if len(set(p for *_,p in v))==2)))
nrow=sum(len(v) for v in dup.values()); print('rows %d, rows that belong to a repeated muon %d'%(nrow,sum(len(v) for v in rep.values())))
for k in list(rep)[:5]: print('   example',k,rep[k])
