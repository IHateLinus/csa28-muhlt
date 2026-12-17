"""Our standalone candidates and their segments, for the Kalman fit. NOT CHECKED. usage: cands.py <outdir> <probe.root> ...
Candidates exactly as in 2026-12-16-displaced-kf/code/count.py: pass 1 (with the beam line windows) and pass 2 on the rest. Two lists per file:
  <name>-slots.txt  the one segment per station that our fit of all stations uses (allfit.slots, before its possible removal of one station)
  <name>-all.txt    every segment of the candidate
Start value k = our fit of all stations. <name>.npz keeps eta, phi and q/pT of our three fits, columns lumi evt cand pass eta phi k_beam k_pair k_all."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-displaced-kf/code')
import uproot; from allfit import *
TA=dict(np.load(TF)); W2=np.load(H+'/../../2026-12-16-displaced-kf/out/pass2.npz'); out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for p in sys.argv[2:]:
    nm=os.path.basename(os.path.dirname(p)); a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|{'lumi'})); S=geo(a,m.segments(a)); base=S['ok']&intime(a,S); c,sg,ci=sa.build(S,np.where(base)[0],'support'); Z=refit(S,sg,ci,len(c)); used=np.zeros(len(base),bool); used[sg]=True; g,gs,gc=find(S,np.where(base&~used)[0],W2)
    A1=fitall(S,sg,ci,len(c),Z,TA)[:,0]; A2=fitall(S,gs,gc,len(g),g[:,[1,2,7]],TA)[:,0] if len(g) else np.zeros(0); A1=np.where(np.isfinite(A1),A1,Z[:,0]); A2=np.where(np.isfinite(A2),A2,g[:,1]) if len(g) else A2
    L,E=np.asarray(a.lumi),np.asarray(a.evt); first=np.r_[0,np.cumsum(m.num(a.ms_id))[:-1]]; x=f(a.ms_x); n1=len(c)
    T_=np.r_[np.c_[L[c[:,0].astype(int)],E[c[:,0].astype(int)],np.arange(n1),np.ones(n1),c[:,4],c[:,5],c[:,1],Z[:,0],A1],np.c_[L[g[:,0].astype(int)],E[g[:,0].astype(int)],n1+np.arange(len(g)),np.full(len(g),2),g[:,4],g[:,5],np.full(len(g),np.nan),g[:,1],A2]]
    S2=dict(S); S2['z']=np.arange(len(base),dtype=float)   # slots() hands back S['z'] per station, so this gives the segment rows it chose
    sl=[]
    for s_,c_,n,z in((sg,ci,n1,Z),(gs,gc,len(g),g[:,[1,2,7]])):
        if n and len(s_): X=slots(S2,s_,c_,n,z,TA); sl+=[X['z'][q][X['on'][q]].astype(int) for q in range(n)]
        else: sl+=[np.zeros(0,int)]*n
    al=[sg[ci==q] for q in range(n1)]+[gs[gc==q] for q in range(len(g))]; ev=np.r_[c[:,0],g[:,0]].astype(int); k=np.r_[A1,A2]
    for lab,R in(('slots',sl),('all',al)):
        with open(f'{out}/{nm}-{lab}.txt','w') as o:
            for q,r in enumerate(R):
                if len(r) and np.isfinite(k[q]): o.write(f'{L[ev[q]]} {E[ev[q]]} {q} {k[q]:.6g} {len(r)} '+' '.join(f'{i-first[ev[q]]} {x[i]:.5f}' for i in r)+'\n')
    np.savez_compressed(f'{out}/{nm}.npz',T=T_); print(nm,'events',len(a),'candidates pass 1',n1,'pass 2',len(g),'without stations in the fit',sum(len(r)==0 for r in sl))
