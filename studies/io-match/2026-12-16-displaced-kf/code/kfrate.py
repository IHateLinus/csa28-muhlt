"""Offline standalone in the same MinBias events as rate2.py. NOT CHECKED. usage: kfrate.py <processes>
Offline tracks are not built from what our tracks leave, so 'left by tracks' here = no track of ours (decided rule) within dR 0.3 of the offline muon. L1 as in rate2.py, an L1 standalone muon within dR 0.3. Counts = events with one above the cut."""
import uproot,csv; from gen import *; from multiprocessing import Pool; mn,TN,cc=sa.mn,sa.TN,sa.cc
def one(p):
    a=uproot.open(p)['probe/t'].arrays(sorted(set(sa.BR)|set('lumi l1sa_pt l1sa_eta l1sa_phi pumu_bx'.split()))); n=len(a); rp=lambda b:np.repeat(np.arange(n),m.num(a[b])); C=lambda q:np.c_[rp(q+'_pt'),f(a[q+'_eta']),f(a[q+'_phi']),f(a[q+'_pt'])]; S=geo(a,m.segments(a)); ok=intime(a,S)
    trk=C('trk'); l1=C('l1tkfix'); l1=l1[l1[:,3]>2]; L=sa.nearest(trk[:,:3],l1[:,:3])[1]<.025; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k)); hi=trk[:,3]>3; gt=((ns>=np.where(reg(trk[:,1])==2,2,1))&hi&L)|((ns>=2)&hi)
    s1=C('l1sa'); pu=C('pumu'); tp=C('tp'); real=np.r_[tp[tp[:,3]>2],pu[(pu[:,3]>2)&(f(a.pumu_bx)==0)]]; key={(int(l),int(e)):x for x,(l,e) in enumerate(zip(a.lumi,a.evt))}; O=T_[np.isin(T_[:,0]*1e7+T_[:,1],[l*1e7+e for l,e in key])]; ev=np.array([key[(int(l),int(e))] for l,e in O[:,:2]]); x=np.c_[ev,O[:,4],O[:,5],O[:,3],O[:,2]]
    nr=lambda y,c:sa.nearest(x[:,:3],y[:,:3])[1]<c
    return n,len(key),np.c_[x,nr(s1,.3),nr(trk[gt],.3),nr(real,.5)]
T_=np.load(H+'/../out/offline-minbias.npz')['T']
if __name__=='__main__':
    ne=len(np.load(H+'/../out/offline-minbias.npz')['ev'])
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,[p for l,p in cc.paths() if l=='MinBias'],chunksize=1)
    M=[];o=0
    for n,_,r in Q: r[:,0]+=o; o+=n; M.append(r)
    M=np.concatenate(M); print('events ntuple',o,'offline',ne,'offline tracks',len(T_),'joined',len(M)); w=csv.writer(open(H+'/../out/kfrate.csv','w')); w.writerow('kind segments L1 cut events events_not_real'.split()); print('kind | muons | L1 | cut | events | no real muon near')
    for kd in(1,0,2):
        for fr in(0,1):
            for l in(0,1):
                for c in(3,5,10,20): h=(M[:,4]==kd)&(M[:,3]>c)&(M[:,5]>=l)&((fr==0)|(M[:,6]==0)); v=[['kf','kf beam','kfd'][kd],['all','left by tracks'][fr],['no','yes'][l],c,len(set(M[h][:,0])),len(set(M[h&(M[:,7]==0)][:,0]))]; print(*v,sep=' | '); w.writerow(v)
