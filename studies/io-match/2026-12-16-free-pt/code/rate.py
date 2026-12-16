"""What a pT cut keeps with the two pT values. NOT CHECKED. usage: rate.py <processes>
MinBias, pileup 200, all 5500 events. Candidates as freept.py, with an L1 standalone muon (any kind, any pT) within dR 0.3 or without asking, on all segments or on the segments left by our tracks (as 2026-12-16-displaced/code/fakes.py). Counts = events with a candidate above the cut.
Muons: share of found candidates above the cut, from out/prompt.npz and out/gun.npz of freept.py."""
import sys; from freept import *; mn,TN=sa.mn,sa.TN
def free(S,sg,ci,nc,R):
    k_=np.full(nc,np.nan); e_=np.full(nc,np.inf); I=[];J=[];K=[]; o=np.argsort(ci,kind='stable'); sg,ci=sg[o],ci[o]; first=np.searchsorted(ci,np.arange(nc)); cnt=np.bincount(ci,minlength=nc)
    for q in range(nc):
        x=sg[first[q]:first[q]+cnt[q]]; i,j=np.meshgrid(x,x,indexing='ij'); i,j=i.ravel(),j.ravel(); h=m.PID[S['st'][i],S['st'][j]]>=0; I.append(i[h]);J.append(j[h]);K.append(np.full(h.sum(),q))
    if not I: return k_
    i,j,K=[np.concatenate(x).astype(int) for x in(I,J,K)]; P,e,eta,y,w,D=m.pair_values(S,i,j); h=np.isfinite(T['A'][P,e,0,0])&np.isfinite(T['C1'][P,e]).all((1,2)); i,j,K,P,e,y,D=[x[h] for x in(i,j,K,P,e,y,D)]
    k,sk,_,_=curv(y,D,P,e,np.c_[1/R[i],1/R[j],1/R[i]-1/R[j]]); o=np.lexsort((sk,K)); u,x=np.unique(K[o],return_index=True); k_[u]=k[o[x]]; return k_
def mb(p):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(BR)|set('l1sa_pt l1sa_eta l1sa_phi'.split()))); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]
    S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); t=tm-np.where(dt,OFF[1],OFF[0]); ok=~good|(np.abs(t)<12.5); base=S['ok']&ok; R=f(a.ms_xerr)/np.maximum(S['ep'],1e-12)
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((ns>=2)&hi); used=np.zeros(len(base),bool); used[q['m'][k&gt[q['t']]]]=True; s1=C('l1sa'); out=[]
    for fr in(0,1):
        c,sg,ci=sa.build(S,np.where(base&~(used&bool(fr)))[0],'support')
        if len(c): out.append(np.c_[c[:,0],np.full(len(c),fr),np.abs(c[:,1]),np.abs(free(S,sg,ci,len(c),R)),sa.nearest(np.c_[c[:,0],c[:,4],c[:,5]],s1[:,:3])[1]<.3])
    return n,np.concatenate(out) if out else np.zeros((0,5))
if __name__=='__main__':
    with Pool(int(sys.argv[1])) as P: Q=P.map(mb,[p for l,p in cc.paths() if l=='MinBias'],chunksize=1)
    M=[]; o=0
    for n,r in Q: r=r.copy(); r[:,0]+=o; o+=n; M.append(r)
    M=np.concatenate(M); print('MinBias events',o,'| segments | L1 match | cut | events beam pT | events free pT'); w=csv.writer(open(H+'/../out/rate.csv','w')); w.writerow('what selection cut n beam free'.split())
    for fr in(0,1):
        for l in(0,1):
            for c in(3,5,10,20):
                h=(M[:,1]==fr)&(M[:,4]>=l); v=[len(set(M[h&(M[:,x]<1/c)][:,0])) for x in(2,3)]; print(['all segments','left by tracks'][fr],'|',['not asked','L1 standalone'][l],'|',c,'|',*v); w.writerow(['MinBias events',f'{["all","left"][fr]} {["no L1","L1"][l]}',c,o,*v])
    A=np.load(H+'/../out/prompt.npz')['M']; B=np.load(H+'/../out/gun.npz')['M']
    print('found muons above the cut, beam, free')
    for nm,Z,bins in(('prompt',A,[(0,99)]),('gun',B,[(0,10),(10,20),(20,50)])):
        for lo,hi in bins:
            for pl,ph in((3,5),(5,10),(10,30),(30,100)):
                h=(Z[:,0]>=pl)&(Z[:,0]<ph)&(np.abs(Z[:,3])>=lo)&(np.abs(Z[:,3])<hi)
                for c in(5,10,20): v=[int((np.abs(Z[h,x])<1/c).sum()) for x in(6,8)]; print(nm,'d',lo,hi,'true pT',pl,ph,'cut',c,'n',h.sum(),*v); w.writerow([nm,f'd {lo}-{hi} pT {pl}-{ph}',c,h.sum(),*v])
    print('END ok')
