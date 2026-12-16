"""Standalone pT with and without the beam line, same candidates, same segments. NOT CHECKED. usage: freept.py <processes>
Today's fit of a pair of segments (a inside, b outside) uses y = (b_a, b_b, phi_b - phi_a), b = angle between direction and position. All three depend on k = q/pT only, because the muon is assumed to come from the beam line.
A muon whose line passes the beam line at distance d shifts y by d (1/r_a, 1/r_b, 1/r_a - 1/r_b), r = radius of the segment, for d small against r. Fit 'free' has k and d as unknowns. Done by adding s^2 g g^T to the covariance with s = 1000 cm, which leaves d undetermined beforehand.
Tables a1-a3 and scattering C1 are those of today, set on EVEN prompt events. Nothing is fitted here.
Candidates: SA of 2026-12-16-displaced/code/disp.py (12.5 ns, windows and chi2 with the beam line, pair confirmed by most stations).
beam  = k of today.   free = among all pairs of the candidate's segments in different stations, the one with the smallest expected free error
free all = weighted mean of all these pairs, weight 1/error^2 (the pairs share segments, so its expected error is too small)
Prompt: ODD events, BsToMuMu, Upsilon, ZMM, WToMuNu, true muons pT > 3, |eta| < 2.4, r < 1, nearest candidate within dR 0.2.   Gun: start within 50 cm, within dR 0.5.
Printed per bin: q/pT measured over true, 16 50 84%, half width, share with the right charge."""
import sys,os,glob,csv,numpy as np,uproot,awkward as ak; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code'); import sa; from sa import m,T,OFF,cc,reg,SID
f=m.flat; BR=sorted(set(sa.BR)|{'tp_q'}); CORE=m.curvature
def curv(y,D,P,e,g=None,s=1000.):
    """as light_sa.curvature, with the extra covariance s^2 g g^T. returns k, error, chi2, d"""
    A,C1=T['A'][P,e],T['C1'][P,e]; C0=D[:,:,None]*np.eye(3)+(0 if g is None else s*s*g[:,:,None]*g[:,None,:]); k=np.zeros(len(y)); u=np.full(len(y),.15)
    for it in range(9):
        W=np.linalg.inv(C0+C1*(u*u)[:,None,None]); a=np.abs(k); F=A[:,:,0]*k[:,None]+A[:,:,1]*(k*a)[:,None]+A[:,:,2]*(k**3)[:,None]; J=A[:,:,0]+2*A[:,:,1]*a[:,None]+3*A[:,:,2]*(k*k)[:,None]; r=y-F; JW=np.einsum('ni,nij->nj',J,W); I=(JW*J).sum(1)
        if it<8: k=np.clip(k+(JW*r).sum(1)/I,-.5,.5); u=np.abs(k)
    d=np.zeros(len(y)) if g is None else np.einsum('ni,nij,nj->n',g,np.linalg.inv(D[:,:,None]*np.eye(3)+C1*(u*u)[:,None,None]),r)/np.einsum('ni,nij,nj->n',g,np.linalg.inv(D[:,:,None]*np.eye(3)+C1*(u*u)[:,None,None]),g)
    return k,1/np.sqrt(I),np.einsum('ni,nij,nj->n',r,W,r),d
def one(job):
    lab,p,gun=job; a=uproot.open(p)['probe/t'].arrays(BR,cut=None if gun else 'evt%2==1'); n=len(a); S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); base=S['ok']&(~good|(np.abs(t)<12.5)); R=f(a.ms_xerr)/np.maximum(S['ep'],1e-12)
    c,sg,ci=sa.build(S,np.where(base)[0],'support'); nc=len(c); Z=np.full((nc,8),np.nan)  # beam k, err | free k, err, d, chi2 | free all k | n pairs
    Z[:,0],Z[:,1]=c[:,1],c[:,2]
    # all pairs inside each candidate
    o=np.argsort(ci,kind='stable'); sg,ci=sg[o],ci[o]; first=np.searchsorted(ci,np.arange(nc)); cnt=np.bincount(ci,minlength=nc); I=[];J=[];K=[]
    for q in range(nc):
        x=sg[first[q]:first[q]+cnt[q]]; i,j=np.meshgrid(x,x,indexing='ij'); i,j=i.ravel(),j.ravel(); h=m.PID[S['st'][i],S['st'][j]]>=0; I.append(i[h]);J.append(j[h]);K.append(np.full(h.sum(),q))
    i,j,K=[np.concatenate(x).astype(int) for x in(I,J,K)]; P,e,eta,y,w,D=m.pair_values(S,i,j); h=np.isfinite(T['A'][P,e,0,0])&np.isfinite(T['C1'][P,e]).all((1,2)); i,j,K,P,e,y,D=[x[h] for x in(i,j,K,P,e,y,D)]
    g=np.c_[1/R[i],1/R[j],1/R[i]-1/R[j]]; k,sk,ch,d=curv(y,D,P,e,g); o=np.lexsort((sk,K)); u,x=np.unique(K[o],return_index=True); b=o[x]; Z[u,2],Z[u,3],Z[u,4],Z[u,5]=k[b],sk[b],d[b],ch[b]; W=1/sk**2; Z[:,6]=np.bincount(K,k*W,nc)/np.maximum(np.bincount(K,W,nc),1e-30); Z[:,7]=np.bincount(K,minlength=nc)
    ev=np.repeat(np.arange(n),m.num(a.tp_pt)); e0,p0,pt,q,vx,vy=[f(a['tp_'+z]) for z in('eta','phi','pt','q','vx','vy')]; r=np.hypot(vx,vy); dd=-vx*np.sin(p0)+vy*np.cos(p0); mu=np.where((pt>3)&(np.abs(e0)<2.4)&(r<(50 if gun else 1)))[0]; out=[]
    for x in mu:
        z=np.where(c[:,0]==ev[x])[0]; 
        if not len(z): continue
        dr=np.hypot(c[z,4]-e0[x],m.wrap(c[z,5]-p0[x])); b=dr.argmin()
        if dr[b]<(.5 if gun else .2): out.append(np.r_[pt[x],e0[x],q[x],dd[x],r[x],c[z[b],6],Z[z[b]]])
    return lab,np.array(out).reshape(-1,14),len(mu)
def table(nm,M,bins,col,lab,w):
    print(f'== {nm}. q/pT measured over true. fit | 16% 50% 84% | half width | right charge')
    for g in(-1,0,1,2):
        for pl,ph in((3,5),(5,10),(10,30),(30,100)):
            for lo,hi in bins:
                h=(M[:,0]>=pl)&(M[:,0]<ph)&((reg(M[:,1])==g)|(g<0))&(np.abs(M[:,col])>=lo)&(np.abs(M[:,col])<hi)&np.isfinite(M[:,8])
                if h.sum()<20: continue
                s=[]
                for fn,cc_ in(('beam',6),('free',8),('free all',12)): v=M[h,cc_]*M[h,2]*M[h,0]; q=np.percentile(v,[16,50,84]); s.append('%s %5.2f %5.2f %5.2f | %.2f | %.2f'%(fn,*q,(q[2]-q[0])/2,(v>0).mean())); w.writerow([nm,['all','barrel','overlap','endcap'][g+1],pl,ph,lab,lo,hi,h.sum(),fn,*q.round(3),round((q[2]-q[0])/2,3),round((v>0).mean(),3)])
                print('%-7s pT %3d-%-3d %s %g-%g n %5d || '%(['all','barrel','overlap','endcap'][g+1],pl,ph,lab,lo,hi,h.sum()),' || '.join(s))
if __name__=='__main__':
    G=[('gun',p,1) for p in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root'))]; J=[(l,p,0) for l,p in cc.paths() if l in('BsToMuMu','Upsilon1S','ZMM','WToMuNu')]+G
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    w=csv.writer(open(H+'/../out/freept.csv','w')); w.writerow('sample region ptlow pthigh var low high n fit q16 q50 q84 half_width right_charge'.split()); A=np.concatenate([q[1] for q in Q if q[0]!='gun']); print('prompt muons with candidate',len(A),'of',sum(q[2] for q in Q if q[0]!='gun')); table('prompt',A,[(0,99)],3,'|d|',w); np.savez_compressed(H+'/../out/prompt.npz',M=A)
    if G: B=np.concatenate([q[1] for q in Q if q[0]=='gun']); print('gun muons with candidate',len(B),'of',sum(q[2] for q in Q if q[0]=='gun')); table('gun',B,[(0,5),(5,10),(10,20),(20,30),(30,50)],3,'|d|',w); np.savez_compressed(H+'/../out/gun.npz',M=B)
    print('END ok')
