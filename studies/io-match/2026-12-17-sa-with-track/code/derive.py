"""Windows of the track step and of the L1 SA match, EVEN events only, true muons > 3 GeV. usage: derive.py
Pairs: SA on all segments nearest to the true muon (0.2) with the track nearest to it (0.05). 98% of |dphi|, |deta|, |dk|, by region and SA pT."""
import glob,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); D='/ceph/users/yagil/muhlt/sa-with-track-v1/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi; reg=lambda e:np.where(abs(e)<.83,0,np.where(abs(e)<1.24,1,2)); PB=[(3,5),(5,10),(10,1e9)]
def load(l,par):
    C={}; n=0
    for p in sorted(glob.glob(f'{D}{l}__{par}__*.npz')):
        z=dict(np.load(p)); ne=int(z.pop('n')); ns={k:len(C[k]) and sum(len(x) for x in C[k]) for k in C}
        for k,v in z.items():
            v=v.copy()
            if k.startswith('pair'): v[:,0]+=sum(len(x) for x in C.get('sa|'+k[5:],[])[:]) - (len(z['sa|'+k[5:]]) if len(C.get('sa|'+k[5:],[]))>len(C.get(k,[])) else 0)
            elif k!='lead': v[:,0]+=n
            C.setdefault(k,[]).append(v)
        n+=ne
    C={k:np.concatenate(v) for k,v in C.items()}; C['n']=n; return C
def near(a,b,d):
    i=np.full(len(a),-1); r=np.full(len(a),9.)
    for e in np.unique(a[:,0]):
        x=np.where(a[:,0]==e)[0]; y=np.where(b[:,0]==e)[0]
        if len(y): q=np.hypot(a[x,None,1]-b[None,y,1],wrap(a[x,None,2]-b[None,y,2])); i[x]=y[q.argmin(1)]; r[x]=q.min(1)
    return np.where(r<d,i,-1),r
if __name__=='__main__':
    P=[];Q=[]
    for l in('BsToMuMu','ZMM','WToMuNu','Upsilon1S'):
        C=load(l,0); mu=C['mu']; s=C['sa|all']; i,_=near(mu,s[:,[0,4,5]],.2); p=C['pair|all']
        for x in np.where(i>=0)[0]:
            g=p[p[:,0]==i[x]]; h=g[np.hypot(g[:,6]-mu[x,1],wrap(g[:,7]-mu[x,2]))<.05]; pt=1/abs(s[i[x],1]); r=int(reg(s[i[x],4]))
            if len(h): b=h[np.hypot(h[:,6]-mu[x,1],wrap(h[:,7]-mu[x,2])).argmin()]; P.append((r,pt,*b[2:5]))
            Q.append((r,pt,*s[i[x],10:13]))
    P,Q=np.array(P),np.array(Q); print('pairs',len(P),'SA of true muons',len(Q)); W=np.zeros((3,3,3))
    for r in range(3):
        for b,(lo,hi) in enumerate(PB):
            h=(P[:,0]==r)&(P[:,1]>=lo)&(P[:,1]<hi); W[r,b]=np.percentile(np.abs(P[h,2:]),98,axis=0); q=Q[(Q[:,0]==r)&(Q[:,1]>=lo)&(Q[:,1]<hi)]; v=q[np.isfinite(q[:,3])]
            print(['barrel','overlap','endcap'][r],lo,hi,h.sum(),'98%% dphi %.4f deta %.4f dk %.2f sigma'%tuple(W[r,b]),'median',np.median(np.abs(P[h,2:]),axis=0).round(4),'| L1 SA in |deta|<0.6:',len(v),'of',len(q),'|dphi| 50 90 95 98',np.percentile(np.abs(v[:,3]),[50,90,95,98]).round(3),'|deta|',np.percentile(np.abs(v[:,2]),[50,90,98]).round(3))
    np.savez(H+'/../out/windows.npz',W=W)
