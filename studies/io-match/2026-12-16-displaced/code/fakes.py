"""Standalone candidates in MinBias, pileup 200, with an L1 standalone muon nearby. NOT CHECKED. usage: fakes.py <processes>
Candidates as SA of disp.py. L1 = an L1 standalone muon of the release (prompt or displaced kind, any pT) within dR of the candidate. Claimed = candidates remade from the segments left by our tracks (tracks with the decided rule, 12.5 ns).
Real = true muon of crossing 0 above 2 GeV within dR 0.2. Counts are events of MinBias with at least one, and candidates."""
import sys; from disp import *
import disp
def one(p):
    a=uproot.open(p)['probe/t'].arrays(BR+['pumu_bx']); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]
    S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); ok=~good|(np.abs(t)<12.5); base=S['ok']&ok
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3
    good_t=((ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((ns>=2)&hi); used=np.zeros(len(base),bool); used[q['m'][k&good_t[q['t']]]]=True; s1=C('l1sa'); kd=f(a.l1sa_kind,int); pu=C('pumu'); tp=C('tp'); real=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(f(a.pumu_bx)==0)]]; R=[]
    for fr in(0,1):
        c,_,_=sa.build(S,np.where(base&~(used&bool(fr)))[0],'support'); c=np.c_[c[:,0],c[:,4],c[:,5],1/np.abs(c[:,1])]; c=c[c[:,3]>3]
        if len(c): R.append(np.c_[c,np.full(len(c),fr),sa.nearest(c[:,:3],real[:,:3])[1]<.2,*[sa.nearest(c[:,:3],s1[g][:,:3])[1] if g.any() else np.full(len(c),9.) for g in(kd>=0,kd==0,kd==1)]])
    return n,np.concatenate(R) if R else np.zeros((0,9))
if __name__=='__main__':
    P_=[p for l,p in cc.paths() if l=='MinBias']
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,P_,chunksize=1)
    M=[]; o=0
    for n,r in Q: r=r.copy(); r[:,0]+=o; o+=n; M.append(r)
    M=np.concatenate(M); np.savez_compressed(H+'/../out/fakes.npz',M=M); print('MinBias events',o); w=csv.writer(open(H+'/../out/fakes.csv','w')); hd=['segments','L1','pT above','candidates','not real','events','events not real only']; w.writerow(hd); print(*hd,sep=' | ')
    for fr in(0,1):
        for nm,c,d in(('none',6,99),('any 0.3',6,.3),('any 0.5',6,.5),('prompt 0.3',7,.3),('displaced 0.3',8,.3)):
            for pt in(3,5,10,20):
                h=(M[:,4]==fr)&(M[:,3]>pt)&(M[:,c]<d); x=M[h]; row=[['all','left by tracks'][fr],nm,pt,len(x),int((x[:,5]==0).sum()),len(set(x[:,0])),len(set(x[x[:,5]==0][:,0]))]; w.writerow(row); print(*row,sep=' | ')
    print('END ok')
