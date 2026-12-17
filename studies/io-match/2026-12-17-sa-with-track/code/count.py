"""SA-only muons with and without their tracker track. usage: count.py <odd|even>    tables of objects.py, windows of derive.py (even events)
Start.  L1 SA = an l1sa_* muon within |dphi| < 0.1 and |deta| < 0.3 of the first segment of the SA. any = no L1 asked of the SA, for reference.
keep    SA kept as it is, pT of the SA.        track   the SA counts only if a track is found, pT and direction of the track.        track+keep   track if found, else the SA.
Track search: HLT tracks > 2 GeV that are not in-out muons, inside the 98% windows in dphi, deta, dk, smallest sum of squares. One track counts once. All pT > 3.
Found: track 0.05, SA 0.2. Fake: no true muon of crossing 0 above 2 GeV within the same distance. SA and tracks add a muon only if in-out does not find it. Errors: sqrt of the events or muons that differ."""
import sys,csv; from derive import *
half=sys.argv[1]; par={'even':0,'odd':1}[half]; W=np.load(H+'/../out/windows.npz')['W']; C={l:load(l,par) for l in('BsToMuMu','ZMM','MinBias')}; RG=['barrel','overlap','endcap']; w=csv.writer(open(H+f'/../out/count_{half}.csv','w')); w.writerow('half start option region pT_cut Bs_muons Bs_inout Bs_added ZMM_muons ZMM_inout ZMM_added MinBias_inout_fake added_fake added_real err_fake'.split())
def objs(c,start):
    s=c['sa|free']; p=c['pair|free']; ok=np.ones(len(s),bool) if start=='any' else (np.abs(s[:,10])<.3)&(np.abs(s[:,11])<.1); r=reg(s[:,4]); pt=1/np.abs(s[:,1]); b=np.digitize(pt,[5,10]); i=p[:,0].astype(int); q=(np.abs(p[:,2:5])/W[r[i],b[i]]); h=(q<1).all(1)&ok[i]; p,q,i=p[h],q[h],i[h]; o=np.lexsort(((q**2).sum(1),i)); u,x=np.unique(i[o],return_index=True); best=o[x]; _,y=np.unique(p[best,1]+1e7*s[i[best],0],return_index=True); best=best[y]
    t=np.c_[s[i[best],0],p[best,6],p[best,7],p[best,5]]; t=t[t[:,3]>3]; has=np.zeros(len(s),bool); has[i]=True; S=np.c_[s[:,[0,4,5]],pt]
    return {'keep':(S[ok],None),'track':(None,t),'track+keep':(S[ok&~has],t)}
def fnd(mu,o,cut):
    r=np.zeros(len(mu),bool)
    for x,d in zip(o,(.2,.05)):
        if x is not None and len(x): r|=near(mu[:,:3],x[x[:,3]>cut],d)[0]>=0
    return r
res={}
for start in('L1 SA','any'):
    O={l:objs(C[l],start) for l in C}
    for op in('keep','track','track+keep'):
        for cut in(3,5,10,20):
            F={}; A={}
            for l in('BsToMuMu','ZMM'): mu=C[l]['mu']; io=C[l]['io']; F[l]=near(mu[:,:3],io[io[:,3]>cut],.05)[0]>=0; A[l]=fnd(mu,O[l][op],cut)&~F[l]; res[start,op,cut,l]=A[l]
            M=C['MinBias']; io=M['io'][M['io'][:,3]>cut]; fio=near(io[:,:3],M['real'],.05)[0]<0; fa=[];ra=[]
            for x,d in zip(O['MinBias'][op],(.2,.05)):
                if x is not None and len(x): x=x[x[:,3]>cut]; g=near(x[:,:3],M['real'],d)[0]>=0; fa.append(x[~g]); ra.append(x[g])
            fa=np.concatenate(fa) if fa else np.zeros((0,4)); ra=np.concatenate(ra) if ra else np.zeros((0,4))
            for g in range(-1,3):
                z=lambda e:(reg(e)==g)|(g<0); B,Z=C['BsToMuMu']['mu'],C['ZMM']['mu']; row=[half,start,op,RG[g] if g>=0 else 'all',cut]+[int(v) for v in(z(B[:,1]).sum(),(F['BsToMuMu']&z(B[:,1])).sum(),(A['BsToMuMu']&z(B[:,1])).sum(),z(Z[:,1]).sum(),(F['ZMM']&z(Z[:,1])).sum(),(A['ZMM']&z(Z[:,1])).sum(),(fio&z(io[:,1])).sum(),z(fa[:,1]).sum(),z(ra[:,1]).sum())]; row.append('%.1f'%np.sqrt((np.bincount(fa[z(fa[:,1]),0].astype(int),minlength=1)**2).sum())); w.writerow(row)
                if g<0 or cut==3: print(*row[1:],sep=' | ')
print('\nmuons that only the SA start finds (keep, pT > 3), what the tracker has and what the search does')
for start in('L1 SA','any'):
    for l in('BsToMuMu','ZMM'):
        mu=C[l]['mu']; k=res[start,'keep',3,l]; t=res[start,'track',3,l]; tr=mu[:,5]>0; print(start,l,'SA only',k.sum(),'| has an HLT track',(k&tr).sum(),'found by the search',(k&t).sum(),'| no HLT track',(k&~tr).sum(),'| no L1 tracker muon',(k&(mu[:,6]==0)).sum(),'| true pT 3-4 4-5 5-10 >10',[int((k&(mu[:,3]>=a)&(mu[:,3]<b)).sum()) for a,b in((3,4),(4,5),(5,10),(10,1e9))]); s=C[l]['sa|free']; i=near(mu[:,:3],s[:,[0,4,5]],.2)[0]; v=1/np.abs(s[i[k],1])/mu[k,3]; q=np.percentile(v,[16,50,84]); print('   SA pT over true, median %.2f half width %.2f'%(q[1],(q[2]-q[0])/2)); T=objs(C[l],start)['track'][1]; j=near(mu[:,:3],T,.05)[0]; v=T[j[t],3]/mu[t,3]; q=np.percentile(v,[16,50,84]) if t.sum() else [0]*3; print('   track pT over true, median %.3f half width %.3f'%(q[1],(q[2]-q[0])/2))
        miss=~(near(mu[:,:3],C[l]['io'],.05)[0]>=0)&~k&~t; print('   still missed',miss.sum(),'of',len(mu),'with HLT track',(miss&tr).sum())
M=C['MinBias']; R=M['real']; s=M['sa|all']; i=near(R[:,:3],s[:,[0,4,5]],.2)[0]
for lo,hi in((2,3),(3,5),(5,10),(10,1e9)):
    h=(R[:,3]>=lo)&(R[:,3]<hi)&(np.abs(R[:,1])<2.4); a=h&(i>=0); l1=a.copy(); l1[a]=(np.abs(s[i[a],10])<.3)&(np.abs(s[i[a],11])<.1); print('MinBias true muons',lo,hi,h.sum(),'with our SA',a.sum(),'of these with L1 SA',l1.sum(),'by region',[(int((a&(reg(R[:,1])==g)).sum()),int((l1&(reg(R[:,1])==g)).sum())) for g in range(3)])
print('END ok')
