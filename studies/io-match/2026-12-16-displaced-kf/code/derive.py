"""Windows of pass 2 from the displaced gun, EVEN events, pT > 3, |eta| < 2.4, start within 50 cm. Segments within dR 0.5 of one muon (two muons back to back, no pileup), most hits per station. Prints the fit quality of true pairs on ODD events. usage: derive.py"""
import glob,uproot; from gen import *
from scipy.stats import chi2 as X2
def rd(p,par):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('tp_q tp_vx tp_vy tp_vz'.split())),cut=f'evt%2=={par}'); S=geo(a,m.segments(a)); base=np.where(S['ok']&intime(a,S))[0]; n=len(a); ev=np.repeat(np.arange(n),m.num(a.tp_pt)); t=[f(a['tp_'+x]) for x in('pt','eta','phi','q','vx','vy')]; mu=np.where((t[0]>3)&(np.abs(t[1])<2.4)&(np.hypot(t[4],t[5])<50))[0]; own=np.full(len(S['ev']),-1)
    for u in mu: s=base[S['ev'][base]==ev[u]]; own[s[np.hypot(S['eta'][s]-t[1][u],m.wrap(S['phi'][s]-t[2][u]))<.5]]=u
    k=np.where(own>=0)[0]; o=np.lexsort((-S['nhit'][k],S['st'][k],own[k])); k=k[o]; k=k[np.unique(own[k]*9+S['st'][k],return_index=True)[1]]; i,j=pre(S,k); h=own[i]==own[j]; i,j=i[h],j[h]; u=own[i]; r=fit(S,i,j); dd=-t[4]*np.sin(t[2])+t[5]*np.cos(t[2])
    return np.c_[m.PID[S['st'][i],S['st'][j]],t[0][u],t[1][u],t[3][u],dd[u],r[0],r[1],r[2],r[3],r[4],r[5]]
F=sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')); A=np.concatenate([rd(p,0) for p in F]); B=np.concatenate([rd(p,1) for p in F]); nP=len(m.PAIRS); W=np.zeros((nP,4)); C=np.zeros(nP)
for p in range(nP):
    h=(A[:,0]==p)&(A[:,13]>0)
    if h.sum()>=40: W[p]=np.percentile(np.abs(A[h][:,9:13]),99.5,axis=0); C[p]=min(np.percentile(A[h][:,8],99),30)
    print('%-12s true pairs even %5d  windows z0 %.0f cm, theta %.2f %.2f, deta %.2f, chi2 %.1f'%('-'.join(m.ST[x] for x in m.PAIRS[p]),h.sum(),*W[p],C[p]))
np.savez(H+'/../out/pass2.npz',W=W,chi2=C)
h=(B[:,13]>0)&(np.abs(B[:,9:13])<=W[B[:,0].astype(int)]).all(1)&(B[:,8]<C[B[:,0].astype(int)]); print('odd true pairs',len(B),'pass',h.sum())
for p in range(nP):
    for lo,hi in((3,10),(10,30),(30,100)):
        g=h&(B[:,0]==p)&(B[:,1]>=lo)&(B[:,1]<hi)
        if g.sum()<40: continue
        v=B[g,5]*B[g,3]*B[g,1]; q=np.percentile(v,[16,50,84]); dd=np.percentile(B[g,7]-B[g,4],[16,50,84]); print('%-12s pT %d-%d n %4d q/pT ratio %.2f %.2f %.2f right charge %.2f | d minus true %.1f %.1f %.1f cm'%('-'.join(m.ST[x] for x in m.PAIRS[p]),lo,hi,g.sum(),*q,(v>0).mean(),*dd))
