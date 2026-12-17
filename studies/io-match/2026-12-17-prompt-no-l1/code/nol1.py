"""Prompt design with muons without L1 added. PU200, pT > 3. usage: nol1.py <processes>
A. Yagil, 17 Dec, "1. agree" (muons without L1) and "3. agree" (no chi2 cut above 200 GeV).
L1 muons    = the prompt design, L1 tracker > 2 GeV or L1 standalone, chi2/ndof < 2.04 up to 200 GeV, duplicates removed (clean.py of 2026-12-17-prompt-duplicates).
no L1 muons = HLT track pT > 3 with segments in two stations everywhere (z table, scale 0.95, 12.5 ns), same chi2 rule, not already an L1 muon. A standalone muon without a track within 0.2 of one is dropped from the list of all muons.
Pairs = opposite charge, |dz1 - dz2| < Z, both with a track. 'L1 on both' = two L1 muons. 'L1 on one' = at least one. Z = 99.5% of true pairs, even events, as in 2026-12-16-dimuon-one-l1. A standalone muon without a track has no dz and is not used in pairs.
Signal pairs = BsToMuMu and ZMM events with exactly two true muons of opposite charge (prompt, pT > 3, |eta| < 2.4), each found within 0.05 by its own muon. MinBias = events with any such pair.
'release L1' = event has an L1 tracker muon >= 3.5 GeV, the condition of the release. Release numbers from the same earlier tables."""
import sys,os,csv,glob; from multiprocessing import Pool; H0=os.path.dirname(os.path.abspath(__file__)); NP=int(sys.argv[1]) if len(sys.argv)>1 else 1; sys.argv=['x','odd']; I=H0+'/../../'
sys.path.insert(0,I+'2026-12-17-sa-with-track/code'); sys.path.insert(0,I+'2026-12-16-standalone-redesign/code')
import cone as N; from derive import D,load,near,wrap; import sa; from sa import *
MU=np.load(I+'2026-12-17-prompt-id/out/muons.npz'); dr=lambda e,p,b:np.hypot(e-b[:,1],wrap(p-b[:,2])); BX='lumi trk_q trk_dz tp_q tp_vx tp_vy'.split()
def one(j):
    l,p,par=j; a=uproot.open(p)['probe/t'].arrays(sorted(set(BR)|set(BX)),cut=f'evt%2=={par}'); n=len(a); S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); ok=~good|(np.abs(tm-np.where(dt,OFF[1],OFF[0]))<WT); rp=lambda b:np.repeat(np.arange(n),m.num(a[b]))
    t=np.c_[rp('trk_pt'),f(a.trk_eta),f(a.trk_phi),f(a.trk_pt),f(a.trk_q),f(a.trk_dz)]; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=t[:,3]>3; F=np.load(f'{D}trackfit/{l}__{os.path.basename(p)[:-5]}.npz')['T']; by={(int(u[0]),int(u[1]),np.float32(u[2])):u[5]/max(u[6],1) for u in F}; L,E=np.asarray(a.lumi),np.asarray(a.evt)
    c=np.array([by.get((int(L[int(x[0])]),int(E[int(x[0])]),np.float32(x[3])),np.nan) for x in t[hi]]); tp=np.c_[rp('tp_pt'),f(a.tp_eta),f(a.tp_phi),f(a.tp_pt),f(a.tp_q)]; tp=tp[(tp[:,3]>3)&(np.abs(tp[:,1])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1)]
    return l,par,n,np.c_[t[hi],c,ns[hi]],tp
def clean(R,T2):
    """L1 muons after cleaning, then the list of all muons"""
    k=np.ones(len(R),bool); k2=np.ones(len(R),bool)
    for e in np.unique(R[R[:,7]>0,0]):
        i=np.where(R[:,0]==e)[0]; q=R[i]; s=q[q[:,7]==0]; v=T2[T2[:,0]==e]
        for x in i:
            if R[x,7]==2 and len(s) and dr(R[x,1],R[x,2],s).min()<.2: k[x]=False
            if R[x,7]==1 and any(y<x and R[y,7]==1 and (R[y,1:4]==R[x,1:4]).all() for y in i): k[x]=False
            if R[x,7]==2 and len(v) and dr(R[x,1],R[x,2],v).min()<.2: k2[x]=False
    return k,k&k2
if __name__=='__main__':
    P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}; J=[(l,P_[os.path.basename(q)[:-4].split('__')[2]],par) for l in('BsToMuMu','ZMM','MinBias') for par in(0,1) for q in sorted(glob.glob(f'{D}{l}__{par}__*.npz'))]
    with Pool(NP) as P: Q=P.map(one,J,chunksize=1)
    old=np.load(I+'2026-12-16-dimuon-one-l1/out/pairs.npz'); z=np.concatenate([x[(x[:,1]==3)&(x[:,2]<0),3] for x in(old['BsToMuMu_0'],old['ZMM_0'])]); Z=np.percentile(z,99.5); print('dz cut %.3f'%Z)
    w=csv.writer(open(H0+'/../out/nol1.csv','w')); hd='half sample what N release L1_muons with_no_L1 L1_muons_release_L1 with_no_L1_release_L1'.split(); w.writerow(hd); print(*hd,sep=' | ')
    BB=[]
    for par,pn in((1,'odd'),(0,'even')):
        for l in('BsToMuMu','ZMM','MinBias'):
            T=[];TP=[];n=0
            for q in Q:
                if q[:2]!=(l,par): continue
                for v,o in((q[3],T),(q[4],TP)): v=v.copy(); v[:,0]+=n; o.append(v)
                n+=q[2]
            T,TP=np.concatenate(T),np.concatenate(TP); R=MU[f'{l}_{par}']; c=N.LD(par)[l]; assert n==int(c['n']); lead=load(l,par)['lead']; good=lambda v,pt:~(v>=2.04)|(pt>200); R=R[good(R[:,4],R[:,3])]; key={(int(x[0]),np.float32(x[3])):i for i,x in enumerate(T)}
            V=T[(T[:,7]>=2)&good(T[:,6],T[:,3])]; isL={(int(x[0]),np.float32(x[3])) for x in R[R[:,7]<2]}; V=V[[(int(x[0]),np.float32(x[3])) not in isL for x in V]]; k,k2=clean(R,V); A=R[k]; B=R[k2]; up=lambda X:X[lead[X[:,0].astype(int)]>=3.5]
            miss=sum((int(x[0]),np.float32(x[3])) not in key for x in A[A[:,7]<2]); print('  ',pn,l,'L1 muons',len(A),'without L1 added',len(V),'L1 muons whose track is not in the ntuple list',miss,'no fit info',int(np.isnan(V[:,6]).sum()),'above 200 GeV',int((A[:,3]>200).sum()))
            col=lambda X:np.c_[X[:,:4],X[:,8]]; v5=np.c_[V[:,:4],np.full(len(V),.05)]; SI=[col(A),np.r_[col(B),v5],up(col(A)),up(np.r_[col(B),v5])]
            G=np.array([(*T[key[int(x[0]),np.float32(x[3])]][:6],1) for x in A[A[:,7]<2] if (int(x[0]),np.float32(x[3])) in key]); W2=np.r_[G,np.c_[V[:,:6],np.zeros(len(V))]]; PA=[(G,),(W2,),(up(G),),(up(W2),)]
            rel={(r['sample'],r['pT'],r['region']):int(r['release']) for r in csv.DictReader(open(I+f'2026-12-17-sa-with-track/out/bybin_odd.csv'))} if par else {}; x=old[f'{l}_{par}']; h=(x[:,1]==0)&(x[:,2]<0)&(x[:,3]<Z); rp_=(len(set(x[h,0])) if l=='MinBias' else int(h.sum())) if par else ''
            if l=='MinBias': single=[int((near(s[:,:3],c['real'],.05)[0]<0).sum()) for s in SI]; den=n; nm='fakes'
            else: single=[int(np.logical_or(*[(near(c['mu'][:,:3],s[s[:,4]==d][:,:3],d)[0]>=0) if (s[:,4]==d).any() else np.zeros(len(c['mu']),bool) for d in(.05,.2)]).sum()) for s in SI]; den=len(c['mu']); nm='muons found'
            if l=='MinBias':   # fakes of muons without a track use 0.2 as before
                single=[int(sum((near(s[s[:,4]==d][:,:3],c['real'],d)[0]<0).sum() for d in(.05,.2) if (s[:,4]==d).any())) for s in SI]
            r=[pn,l,nm,den,rel.get((l,'all','all'),''),*single]; w.writerow(r); print(*r,sep=' | ')
            # by pT, true pT for the muons found, HLT pT for the fakes. last column = muons with L1 minus the release is not paired, see README
            for b,lo,hi in(('3-4',3,4),('4-5',4,5),('5-10',5,10),('10-1e+09',10,1e9),('all',3,1e9)):
                if l=='MinBias': v=[sum(int(((near(s[s[:,4]==d][:,:3],c['real'],d)[0]<0)&(s[s[:,4]==d][:,3]>=lo)&(s[s[:,4]==d][:,3]<hi)).sum()) for d in(.05,.2) if (s[:,4]==d).any()) for s in SI]; nb=n
                else: h_=(c['mu'][:,3]>=lo)&(c['mu'][:,3]<hi); nb=int(h_.sum()); v=[int((h_&np.logical_or(*[(near(c['mu'][:,:3],s[s[:,4]==d][:,:3],d)[0]>=0) if (s[:,4]==d).any() else np.zeros(len(h_),bool) for d in(.05,.2)])).sum()) for s in SI]
                BB.append([pn,l,b,nb,rel.get((l,b,'all'),''),*v])
            pr=[]; ev=range(n)
            if l!='MinBias': ev=[e for e in np.unique(TP[:,0]) if (TP[:,0]==e).sum()==2 and np.prod(TP[TP[:,0]==e][:,4])<0]
            for (X,) in PA:
                by={}; c_=0
                for y in X: by.setdefault(int(y[0]),[]).append(y)
                for e in ev:
                    g=np.array(by.get(int(e),[])); hit=False
                    if len(g)<2: continue
                    ok2=lambda a,b:(a[6]+b[6]>0) and a[4]*b[4]<0 and abs(a[5]-b[5])<Z
                    if l=='MinBias': hit=any(ok2(g[a],g[b]) for a in range(len(g)) for b in range(a))
                    else:
                        t=TP[TP[:,0]==e]; d=[dr(y[1],y[2],g) for y in t]; i,j=d[0].argmin(),d[1].argmin(); hit=i!=j and d[0][i]<.05 and d[1][j]<.05 and ok2(g[i],g[j])
                    c_+=hit
                pr.append(c_)
            r=[pn,l,'pairs',len(ev),rp_,*pr]; w.writerow(r); print(*r,sep=' | ')
    x=csv.writer(open(H0+'/../out/bypt.csv','w')); x.writerow('half sample pT N release L1_muons with_no_L1 L1_muons_release_L1 with_no_L1_release_L1'.split()); x.writerows(BB); [print(*b,sep=' | ') for b in BB if b[0]=='odd']
    print('END ok')
