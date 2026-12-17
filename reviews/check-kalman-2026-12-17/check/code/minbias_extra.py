"""Repeated pileup, errors that respect it, what the real match means."""
from load import *
from collections import defaultdict
np.set_printoptions(suppress=True,linewidth=170,precision=4)
d=ntuple('MinBias'); Z=np.load(OUT+'minbias_flags.npz'); C,ev,tp,pu,l1=(Z[k] for k in('C','ev','tp','pu','l1')); real=tp|pu; n=len(d['ev'])
m=(d['pumu_pt']>2)&(d['pumu_bx']==0); I=d['pumu_i'][m].astype(int); P,E,F=(d['pumu_'+x][m] for x in('pt','eta','phi'))
print('bx0 pumu pT>2',m.sum(),'per event',m.sum()/n,'distinct',len(np.unique(np.c_[P,E,F],axis=0)))
st=np.searchsorted(I,np.arange(n+1)); by=lambda e:slice(st[e],st[e+1])
# nearest true muon of every candidate
mp=np.full(len(C),np.nan); key=[None]*len(C)
for j in range(len(C)):
    s=by(ev[j]); r=dR(C[j,3],C[j,4],E[s],F[s])
    if len(r) and r.min()<.5: q=np.argmin(r); mp[j]=P[s][q]; key[j]=(P[s][q],E[s][q],F[s][q])
f0=C[:,7]==0
for f in(0,1):
    w=(C[:,7]==f)&pu; k=[key[j] for j in np.where(w)[0]]; print('form',f,'cands matched to pumu',w.sum(),'distinct true muons',len(set(k)))
# chance match: same candidates against the pileup of another event
rng=np.random.default_rng(0); hit=0;N=0
for sh in range(1,21):
    for j in np.where(f0)[0]:
        s=by((ev[j]+sh*37)%n); hit+=bool((dR(C[j,3],C[j,4],E[s],F[s])<.5).any()); N+=1
print('chance real match, form0',hit/N)
# not real: near a true muon of any other bx, or a bx0 muon with 1<pT<2
for nm,sel in(('other bx pT>2',(d['pumu_bx']!=0)&(d['pumu_pt']>2)),('bx0 0.5-2',(d['pumu_bx']==0)&(d['pumu_pt']<=2))):
    I2=d['pumu_i'][sel].astype(int); s2=np.searchsorted(I2,np.arange(n+1)); e2,p2=d['pumu_eta'][sel],d['pumu_phi'][sel]
    def near(sh,W): return np.mean([bool((dR(C[j,3],C[j,4],e2[a:b],p2[a:b])<.5).any()) for j in W for a,b in[(s2[(ev[j]+sh)%n],s2[(ev[j]+sh)%n+1])]])
    W=np.where(f0&~real)[0]; print('not real form0 near',nm,round(near(0,W),3),'chance',round(np.mean([near(37*k,W) for k in range(1,6)]),3),len(W))
# true pT of muons behind candidates above threshold, form 0 real
for mth,c in(('A',5),('B',6)):
    for x in(10,20,30):
        for p in(1,2):
            w=f0&(C[:,8]==p)&pu&(1/abs(C[:,c])>x); print('form0 pass',p,mth,'>',x,'cands',w.sum(),'true pT 16/50/84',np.percentile(mp[w],[16,50,84]) if w.any() else '','true pT>%d:'%(x/2),(mp[w]>x/2).sum())
# event clusters: link events whose candidates look the same (same eta,phi within .01, kA within 20%) or share a matched true muon
par=list(range(n))
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
K=defaultdict(list)
for j in range(len(C)):
    if key[j]: K[key[j]].append(ev[j])
for v in K.values():
    for a in v[1:]: par[find(a)]=find(v[0])
c0=np.where(f0)[0]; pairs=0;pn=0
for a in range(len(c0)):
    i=c0[a]; b=c0[a+1:]; w=b[(abs(C[b,3]-C[i,3])<.01)&(abs((C[b,4]-C[i,4]+np.pi)%(2*np.pi)-np.pi)<.01)&(abs(C[b,5]-C[i,5])<.2*abs(C[i,5]))&(ev[b]!=ev[i])]
    for q in w: par[find(ev[q])]=find(ev[i]); pairs+=1; pn+=(not real[i])
# chance level of such pairs: phi shifted by 0.3
pc=sum(((abs(C[c0[a+1:],3]-C[c0[a],3])<.01)&(abs((C[c0[a+1:],4]-C[c0[a],4]+.3+np.pi)%(2*np.pi)-np.pi)<.01)&(abs(C[c0[a+1:],5]-C[c0[a],5])<.2*abs(C[c0[a],5]))&(ev[c0[a+1:]]!=ev[c0[a]])).sum() for a in range(len(c0)))
print('look-alike candidate pairs in different events',pairs,'of which not real',pn,'chance',pc)
g=np.array([find(i) for i in range(n)]); ug,gi=np.unique(g,return_inverse=True); print('clusters',len(ug),'largest',np.bincount(gi).max())
import csv
w_=csv.writer(open(OUT+'M2_cluster_errors.csv','w',newline='')); w_.writerow('form,pass,selection,pt_above,A,B,B_minus_A,paired_err,cluster_err,A_err,A_cluster_err,clusters_with_A,clusters_with_B'.split(','))
for f in(0,1):
    for p in(1,2,0):
        for sn,S in(('any',np.ones(len(C),bool)),('l1sa',l1),('notreal',~real)):
            for x in(3,5,10,20,30):
                a,b=[(np.bincount(ev[(C[:,7]==f)&((C[:,8]==p)|(p==0))&S&(1/abs(C[:,c])>x)],minlength=n)>0).astype(int) for c in(5,6)]
                cl=np.bincount(gi,b-a); ca=np.bincount(gi,a); cb=np.bincount(gi,b)
                r=[f,p or 'either',sn,x,a.sum(),b.sum(),b.sum()-a.sum(),round(np.sqrt(((b-a)**2).sum()),2),round(np.sqrt((cl**2).sum()),2),round(np.sqrt(a.sum()),2),round(np.sqrt((ca**2).sum()),2),(ca>0).sum(),(cb>0).sum()]
                w_.writerow(r)
                if sn!='l1sa': print(r)
h=defaultdict(list)
mm=d['pumu_bx']==0; II=d['pumu_i'][mm].astype(int); ss=np.searchsorted(II,np.arange(n+1)); PP=d['pumu_pt'][mm]
for i in range(n): h[tuple(np.sort(PP[ss[i]:ss[i+1]]))].append(i)
print('event pairs with the same bx0 list',[[tuple(d['ev'][i]) for i in v]+[len(k)] for k,v in h.items() if len(v)>1])
l=np.bincount(d['l1sa_i'],minlength=n); print('l1sa events',(l>0).sum(),'pT>10 cands l1sa eta'); print('l1sa per event',np.bincount(l)[:8])
# eta of B gains above 20 in pass 2
for f in(0,1):
    w=(C[:,7]==f)&(C[:,8]==2); a=1/abs(C[:,5])>20; b=1/abs(C[:,6])>20; q=w&b&~a; print('form',f,'pass2 B>20 & A<20: pT A pct',np.percentile(1/abs(C[q,5]),[0,16,50,84]),'|eta| pct',np.percentile(abs(C[q,3]),[0,16,50,84,100]),q.sum())
x=(C[:,5]*C[:,6]); q=~np.isnan(x); print('sign flips A to B: pass1',np.mean(x[q&f0&(C[:,8]==1)]<0),'pass2',np.mean(x[q&f0&(C[:,8]==2)]<0)); print('cap kA .5 form0',(f0&(abs(C[:,5])==.5)).sum(),'B>3 among',(f0&(abs(C[:,5])==.5)&(1/abs(C[:,6])>3)).sum())
