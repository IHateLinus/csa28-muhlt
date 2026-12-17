"""Our displaced candidates in MinBias with their segments, for the Kalman fit. NOT CHECKED. usage: mb_cands.py <processes> <outdir> <number of lists>
Candidates exactly as 2026-12-16-displaced-kf/code/rate_all.py (chi2 cap 30). form 0 = all segments, 1 = segments left by our tracks. One segment per station, as our fit of all stations uses, start k = our fit. Candidate number = row in the event, both forms together.
Writes minbias-<i>.txt (candidates) and minbias-<i>-files.txt (GEN-SIM-DIGI-RAW files), and minbias.npz with columns lumi evt cand form pass stations eta phi k_ours L1(0.3) real(0.5), and the event list."""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0+'/../../2026-12-16-displaced-kf/code')
import uproot; from allfit import *; from multiprocessing import Pool; mn,TN,cc=sa.mn,sa.TN,sa.cc; TA=dict(np.load(TF)); z=np.load(H0+'/../../2026-12-16-displaced-kf/out/pass2.npz'); W2=dict(W=z['W'],chi2=np.minimum(z['chi2'],30.))
RAW={os.path.basename(x):x for x in open('/ceph/users/yagil/muhlt/displaced-kf/minbias.txt').read().split()}
def one(p):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('lumi l1sa_pt l1sa_eta l1sa_phi pumu_bx'.split()))); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; S=geo(a,m.segments(a)); ok=intime(a,S); base=S['ok']&ok
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((ns>=2)&hi); cl=np.zeros(len(base),bool); cl[q['m'][k&gt[q['t']]]]=True
    s1=C('l1sa'); pu=C('pumu'); tp=C('tp'); real=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(f(a.pumu_bx)==0)]]; S2=dict(S); S2['z']=np.arange(len(base),dtype=float); first=np.r_[0,np.cumsum(m.num(a.ms_id))[:-1]]; x_=f(a.ms_x); lu,ev=np.asarray(a.lumi),np.asarray(a.evt); cnt=np.zeros(n,int); rows=[]; lines=[]
    for fr in(0,1):
        b=base&~(cl&bool(fr)); c,sg,ci=sa.build(S,np.where(b)[0],'support'); Z=refit(S,sg,ci,len(c)); u=np.zeros(len(base),bool); u[sg]=True; g,gs,gc=find(S,np.where(b&~u)[0],W2)
        for ps,(c_,s_,i_,z_) in((1,(c,sg,ci,Z)),(2,(g,gs,gc,g[:,[1,2,7]] if len(g) else np.zeros((0,3))))):
            if not len(c_): continue
            A=fitall(S,s_,i_,len(c_),z_,TA)[:,0]; A=np.where(np.isfinite(A),A,z_[:,0]); X=slots(S2,s_,i_,len(c_),z_,TA); P=np.c_[c_[:,0],c_[:,4],c_[:,5]]; nl,nr=sa.nearest(P,s1[:,:3])[1]<.3,sa.nearest(P,real[:,:3])[1]<.5
            for y in np.where(np.isfinite(A))[0]:
                e=int(c_[y,0]); r=X['z'][y][X['on'][y]].astype(int); rows.append((lu[e],ev[e],cnt[e],fr,ps,c_[y,6],c_[y,4],c_[y,5],A[y],nl[y],nr[y]))
                if len(r): lines.append(f'{lu[e]} {ev[e]} {cnt[e]} {A[y]:.6g} {len(r)} '+' '.join(f'{i-first[e]} {x_[i]:.5f}' for i in r))
                cnt[e]+=1
    return os.path.basename(p),np.array(rows,float),lines,np.c_[lu,ev]
if __name__=='__main__':
    out,NL=sys.argv[2],int(sys.argv[3]); os.makedirs(out,exist_ok=True)
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,[p for l,p in cc.paths() if l=='MinBias'],chunksize=1)
    np.savez_compressed(out+'/minbias.npz',T=np.concatenate([q[1] for q in Q]),ev=np.concatenate([q[3] for q in Q]))
    for i in range(NL): open(f'{out}/minbias-{i}.txt','w').write('\n'.join(l for q in Q[i::NL] for l in q[2])+'\n'); open(f'{out}/minbias-{i}-files.txt','w').write('\n'.join(RAW[q[0]] for q in Q[i::NL])+'\n')
    T_=np.concatenate([q[1] for q in Q]); print('files',len(Q),'events',sum(len(q[3]) for q in Q),'candidates',len(T_),'without a station list',len(T_)-sum(len(q[2]) for q in Q))
    for fr in(0,1): print('form',fr,[(c,len({(a,b) for a,b in T_[(T_[:,3]==fr)&(np.abs(T_[:,8])<1/c)][:,:2].tolist()})) for c in(3,5,10,20)])
