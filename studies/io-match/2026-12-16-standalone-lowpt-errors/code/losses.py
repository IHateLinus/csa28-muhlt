"""Why muons found with barrel 20 are lost with the corrected errors, even BsToMuMu, all segments. NOT CHECKED. usage: losses.py <processes> <candidate>
For each lost muon the candidates near it without the last selections: nearest candidate in dR with any pT and time, under both setups; the pair that sets pT; sk."""
import sys; from count_corr import *; import uproot
def f1(job):
    lab,p,cand=job; a=uproot.open(p)['probe/t'].arrays(cc.BR,cut='evt%2==0'); tt,pr=cc.truth(a); tt=tt[pr]; out=[]
    for c in('stored',cand):
        setup(c); S=m.segments(a); tm=m.flat(a.ms_time); dt=S['st']<4; good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,cc.OFF[1],cc.OFF[0]); g0=m.curvature
        if c=='stored':
            def curv(y,D,T_,P,e): k,sk,x=g0(y,D,T_,P,e); return k,sk,x*10/np.where((np.abs(k)>.1)&(e<8),20,10.)
            m.curvature=curv
        x,seg,ci=cc.tc.candidates(S,np.where(S['ok'])[0]); gg=good[seg]; ct=cc.tc.ctime(dict(x=np.zeros(len(x)),seg=np.c_[ci,dt[seg],t[seg]][gg]),(0.,0.)); setup('stored'); sel=(np.abs(x[:,1])<1/3)&cc.tin(ct)
        d=cc.nearest(tt[:,:3],x[:,[0,4,5]])[1]; i=cc.nearest(tt[:,:3],x[:,[0,4,5]])[0]; ds=cc.nearest(tt[:,:3],x[sel][:,[0,4,5]])[1]; # wide: nearest in eta within 0.2, phi within 0.6
        j=[]
        for q in tt[:,:3]: h=np.where((x[:,0]==q[0])&(np.abs(x[:,4]-q[1])<.2)&(np.abs(m.wrap(x[:,5]-q[2]))<.8))[0]; j.append(h[np.argmin(np.abs(m.wrap(x[h,5]-q[2])))] if len(h) else -1)
        j=np.array(j,int) if len(j) else np.zeros(0,int); X=np.c_[x,np.nan_to_num(ct,nan=0)]; X=np.r_[X,np.full((1,X.shape[1]),np.nan)]; out.append((ds<cc.CONE,d,X[j]))
    return tt[:,3],tt[:,1],tt[:,2],out
if __name__=='__main__':
    NP,cand=int(sys.argv[1]),sys.argv[2]
    with Pool(NP) as P: Q=P.map(f1,[(l,p,cand) for l,p in cc.paths() if l=='BsToMuMu'],chunksize=1)
    pt,eta,phi=[np.concatenate([q[n] for q in Q]) for n in range(3)]; A,B=[[np.concatenate([q[3][s][n] for q in Q]) for n in range(3)] for s in(0,1)]; r=reg(eta)
    print('found barrel 20',A[0].sum(),cand,B[0].sum())
    for nm,h,X in(('lost',A[0]&~B[0],B),('gained',B[0]&~A[0],A)):
        x=X[2][h]; none=np.isnan(x[:,0]); low=~none&(np.abs(x[:,1])>=1/3); tb=~none&~low&~((x[:,10]>cc.tin.__globals__['WIN'][0])&(x[:,10]<cc.tin.__globals__['WIN'][1])); far=~none&~low&~tb
        print(nm,h.sum(),'| in the setup that misses it: no candidate',none.sum(),'reco pT below 3',low.sum(),'outside time',tb.sum(),'candidate more than 0.2 away in dR',far.sum(),'| by region',np.bincount(r[h],minlength=3),'true pT 3-4, 4-5, 5-10, >10',np.histogram(pt[h],[3,4,5,10,1e9])[0])
    h=A[0]&~B[0]; print('lost: true pT eta | barrel 20: pT pair sk phi0-phi nseg | corrected: same')
    for i in np.where(h)[0][:60]: f=lambda x:'none' if np.isnan(x[0]) else '%.1f %s-%s %.4f %+.2f %d t%.0f'%(1/abs(x[1]),m.ST[int(x[8])],m.ST[int(x[9])],x[2],m.wrap(x[5]-phi[i]),x[7],x[10]); print('%.2f %.2f'%(pt[i],eta[i]),'|',f(A[2][i]),'|',f(B[2][i]))
    c=lambda X,h:(lambda v:'n %d width %.3f bias %+.3f tails>50%% %d'%(len(v),(np.percentile(v,84)-np.percentile(v,16))/2,np.median(v)-1,(np.abs(v-1)>.5).sum()))(np.abs(X[2][h,1])*pt[h]); both=A[0]&B[0]
    for g in range(3):
        for lo,hi in((3,5),(5,10),(10,1e9)): q=both&(r==g)&(pt>lo)&(pt<hi); print('pT of candidates found by both',RG[g],lo,hi,'| barrel 20',c(A,q),'| corrected',c(B,q))
