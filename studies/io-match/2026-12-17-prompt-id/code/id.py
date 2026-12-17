"""Prompt muon ID, track chi2 and SA against track momentum. usage: id.py
A. Yagil, 17 Dec, "carry chi2 / test both when we run this" and "sure for muon ID and a slide".
Muons = the tentative design (L1 tracker > 2 GeV, plus L1 standalone, wide search). pT > 3.
chi2 = fit chi2/ndof of the HLT track. pull = (|q/pT| SA - |q/pT| track) / error of the SA, > 0 when the muon system sees less momentum than the tracker.
For muons from L1 tracker muons the SA is built on all segments and the one that fits the track direction best is taken. A muon without the variable (no SA, or no track) passes.
Cuts are set on true muons of EVEN events (BsToMuMu and ZMM) to keep 99, 98, 95, 90%, tested on ODD. both = the same quantile in each, tuned so that the pair together keeps the stated share.
Found and fake as in 2026-12-17-sa-with-track. Errors = sqrt(number lost)."""
import sys,os,csv; H0=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','even']; sys.path.insert(0,H0+'/../../2026-12-17-sa-with-track/code')
import cone as N; from derive import *; W=2*N.W; KN=['no truth','muon','decay to muon','other']
def table(l,par):
    """one row per muon: event eta phi pt chi2 pull kind source(0 L1 tracker, 1 SA with track, 2 SA alone) cone"""
    c=N.LD(par)[l]; C=load(l,par); io=c['io']; s=C['sa|all']; p=C['pair|all']; pe=s[p[:,0].astype(int),0]; assert len(io)==len(C['io']) and np.allclose(io[:,:4],C['io'][:,:4])
    key={}
    for x in range(len(p)): key.setdefault((int(pe[x]),np.float32(p[x,5])),[]).append(x)
    pull=np.full(len(io),np.nan)
    for x in range(len(io)):
        g=np.array(key.get((int(io[x,0]),np.float32(io[x,3])),[]),int); g=g[np.abs(p[g,6]-io[x,1])<1e-4] if len(g) else g
        if len(g): q=s[p[g,0].astype(int)]; w=W[reg(q[:,4]),np.digitize(1/np.abs(q[:,1]),[5,10])]; b=((p[g,2:4]/w[:,:2])**2).sum(1).argmin(); pull[x]=(abs(q[b,1])-1/io[x,3])/q[b,2]
    R=[np.c_[io[:,:4],io[:,6],pull,io[:,4],np.zeros(len(io)),np.full(len(io),.05)]]
    ok,b=N.pick(c,'box',2); s,p=c['sa'],c['pair']; i=np.where(ok&(b>=0))[0]; t=p[b[i]]; R.append(np.c_[s[i,0],t[:,6],t[:,7],t[:,5],t[:,12],(np.abs(s[i,1])-1/t[:,5])/s[i,2],t[:,10],np.ones(len(i)),np.full(len(i),.05)])
    i=np.where(ok&(b<0))[0]; R.append(np.c_[s[i][:,[0,4,5]],1/np.abs(s[i,1]),np.full((len(i),2),np.nan),np.full(len(i),-1),np.full(len(i),2),np.full(len(i),.2)])
    R=np.concatenate(R); ref=c['mu'] if l!='MinBias' else c['real']; near_=np.zeros(len(R),bool)
    for d in(.05,.2): h=R[:,8]==d; near_[h]=near(R[h][:,:3],ref,d)[0]>=0
    return np.c_[R,near_],ref
def found(R,mu,h):
    r=np.zeros(len(mu),bool)
    for d in(.05,.2): x=R[h&(R[:,8]==d)]; r|=near(mu[:,:3],x[:,:3],d)[0]>=0 if len(x) else False
    return r
D_={(l,p):table(l,p) for l in('BsToMuMu','ZMM','MinBias') for p in(0,1)}
ev=np.concatenate([D_[l,0][0][D_[l,0][0][:,9]>0] for l in('BsToMuMu','ZMM')]); lo=lambda v,t:~(v>=t)   # nan passes
def thr(kind,keep):
    if kind=='chi2': return np.nanpercentile(ev[:,4],keep),np.inf
    if kind=='pull': return np.inf,np.nanpercentile(ev[:,5],keep)
    for q in np.arange(100,80,-.05):
        a=np.nanpercentile(ev[:,4],q),np.nanpercentile(ev[:,5],q)
        if (lo(ev[:,4],a[0])&lo(ev[:,5],a[1])).mean()*100<=keep: return a
w=csv.writer(open(H0+'/../out/id.csv','w')); hd='half cut keep_set chi2_below pull_below Bs_total Bs_found ZMM_total ZMM_found MB_events MB_fake MB_real fake_no_truth fake_decay fake_other fake_muon fake_SA_alone'.split(); w.writerow(hd); print(*hd,sep=' | ')
for par,pn in((1,'odd'),(0,'even')):
    for kind,keep in [('none',100)]+[(k,q) for k in('chi2','pull','both') for q in(99,98,95,90)]:
        a=(np.inf,np.inf) if kind=='none' else thr(kind,keep); r=[pn,kind,keep,'%.2f'%a[0],'%.2f'%a[1]]
        for l in('BsToMuMu','ZMM'): R,mu=D_[l,par]; r+=[len(mu),int(found(R,mu,lo(R[:,4],a[0])&lo(R[:,5],a[1])).sum())]
        R,_=D_['MinBias',par]; h=lo(R[:,4],a[0])&lo(R[:,5],a[1]); fk=h&(R[:,9]==0); r+=[int(N.LD(par)['MinBias']['n']),int(fk.sum()),int((h&~fk).sum())]+[int((fk&(R[:,6]==k)).sum()) for k in(0,2,3,1,-1)]; w.writerow(r); print(*r,sep=' | ')
pc=lambda v:np.nanpercentile(v,[5,16,50,84,95]).round(2) if len(v) else '-'
print('\nodd and even. 5 16 50 84 95%. then share of pairs fake > true muon, 0.5 = none')
g=np.concatenate([D_[l,p][0][D_[l,p][0][:,9]>0] for l in('BsToMuMu','ZMM') for p in(0,1)]); m=np.concatenate([D_['MinBias',p][0] for p in(0,1)]); f=m[m[:,9]==0]
au=lambda a,b:(np.searchsorted(np.sort(b),a,'left').mean()+np.searchsorted(np.sort(b),a,'right').mean())/2/len(b)
for nm,v in [('true muons',g),('true muons 3-5',g[g[:,3]<5]),('MinBias real',m[m[:,9]>0])]+[('fake '+KN[k],f[f[:,6]==k]) for k in range(4)]+[('fake all',f),('fake 5 up',f[f[:,3]>5])]:
    o=[]
    for j in(4,5): x=v[np.isfinite(v[:,j]),j]; y=g[np.isfinite(g[:,j]),j]; A=au(x,y) if len(x) else np.nan; n1,n2=len(x),len(y); se=np.sqrt((A*(1-A)+(n1-1)*(A/(2-A)-A*A)+(n2-1)*(2*A*A/(1+A)-A*A))/n1/n2) if n1 else 0; o.append(f'n {n1} {pc(x)} sep {A:.2f}+-{se:.2f}')
    print(nm,len(v),'| chi2',o[0],'| pull',o[1])
np.savez_compressed(H0+'/../out/muons.npz',**{f'{l}_{p}':D_[l,p][0] for l,p in D_}); print('END ok')
