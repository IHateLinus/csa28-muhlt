"""MinBias, pileup 200. Events with a displaced candidate above a pT cut, with pass 2. NOT CHECKED. usage: rate2.py <processes> [chi2 cap of pass 2]
Segments left by our tracks (decided rule, 12.5 ns) unless 'all'. pass 1 = today's standalone with the free pT of all stations (allfit.py). pass 2 = gen.find on what pass 1 left. L1 = an L1 standalone muon of the release, either kind, within dR 0.3. Real = true muon of crossing 0 above 2 GeV within 0.5."""
import uproot; from allfit import *; from multiprocessing import Pool; import csv; mn,TN,cc=sa.mn,sa.TN,sa.cc; TA=dict(np.load(TF))
CAP=float(sys.argv[2]) if len(sys.argv)>2 else 30.
def one(p):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('lumi l1sa_pt l1sa_eta l1sa_phi pumu_bx'.split()))); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; S=geo(a,m.segments(a)); ok=intime(a,S); base=S['ok']&ok; z=np.load(H+'/../out/pass2.npz'); W2=dict(W=z['W'],chi2=np.minimum(z['chi2'],CAP))
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((ns>=2)&hi); cl=np.zeros(len(base),bool); cl[q['m'][k&gt[q['t']]]]=True
    s1=C('l1sa'); pu=C('pumu'); tp=C('tp'); real=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(f(a.pumu_bx)==0)]]; R=[]
    for fr in(0,1):
        b=base&~(cl&bool(fr)); c,sg,ci=sa.build(S,np.where(b)[0],'support'); Z=refit(S,sg,ci,len(c)); u=np.zeros(len(base),bool); u[sg]=True; g,gs,gc=find(S,np.where(b&~u)[0],W2); A1=fitall(S,sg,ci,len(c),Z,TA)[:,0]; A1=np.where(np.isfinite(A1),A1,Z[:,0]); A2=fitall(S,gs,gc,len(g),g[:,[1,2,7]],TA)[:,0] if len(g) else np.zeros(0); A2=np.where(np.isfinite(A2),A2,g[:,1]) if len(g) else A2
        for ps,x in((1,np.c_[c[:,0],c[:,4],c[:,5],np.abs(A1),np.abs(c[:,1]),c[:,6]]),(2,np.c_[g[:,[0,4,5]],np.abs(A2),np.abs(g[:,1]),g[:,6]])):
            x=x[np.isfinite(x[:,3])]
            if len(x): R.append(np.c_[x,np.full(len(x),fr),np.full(len(x),ps),sa.nearest(x[:,:3],s1[:,:3])[1]<.3,sa.nearest(x[:,:3],real[:,:3])[1]<.5])
    return n,np.concatenate(R) if R else np.zeros((0,10)),p
if __name__=='__main__':
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,[p for l,p in cc.paths() if l=='MinBias'],chunksize=1)
    M=[];o=0
    for n,r,_ in Q: r[:,0]+=o; o+=n; M.append(r)
    M=np.concatenate(M); np.savez_compressed(f'{H}/../out/rate-all-cap{CAP:g}.npz',M=M,n=o); print('MinBias events',o,'chi2 cap',CAP); print('segments | L1 | stations | cut | pass 1 free pT | pass 2 | either | either, no real muon near'); w=csv.writer(open(f'{H}/../out/rate-all-cap{CAP:g}.csv','w')); w.writerow('segments L1 min_stations cut pass1 pass2 either either_not_real'.split())
    for fr in(0,1):
        for l in(0,1):
            for st in(2,3):
                for c in(3,5,10,20):
                    h=(M[:,6]==fr)&(M[:,8]>=l)&(M[:,5]>=st)&(M[:,3]<1/c); e=lambda g:len(set(M[g][:,0])); v=[['all','left by tracks'][fr],['no','yes'][l],st,c,e(h&(M[:,7]==1)),e(h&(M[:,7]==2)),e(h),e(h&(M[:,9]==0))]; print(*v,sep=' | '); w.writerow(v)
