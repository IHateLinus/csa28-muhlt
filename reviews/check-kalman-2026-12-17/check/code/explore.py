from load import *
np.set_printoptions(suppress=True,linewidth=170,precision=4)
for s in ('GUN1','GUN2','MinBias'):
    d=ntuple(s); ev=d['ev']; print('==',s,'events',len(ev),'unique keys',len({tuple(x) for x in ev}))
    n=np.bincount(d['tp_i'],minlength=len(ev)); print('tp per event',np.bincount(n)[:10])
    for k in d:
        if k!='ev' and len(d[k]): print(k,len(d[k]),np.percentile(d[k],[0,1,16,50,84,99,100]),'nan',np.isnan(d[k]).sum())
    print('mother',np.unique(d['tp_motherId'],return_counts=True)); print('l1sa kind/tf',np.unique(np.c_[d['l1sa_kind'],d['l1sa_tf']],axis=0,return_counts=True)); print('bx',np.unique(d['pumu_bx'],return_counts=True))
    C=np.load(IN+'candidates_%s.npz'%s.lower())['C']; i=index(ev,C[:,:2]); print('cands',len(C),'unjoined',(i<0).sum(),'lumis',np.unique(ev[:,0]))
    if s!='MinBias':
        T=np.load(IN+'stored_tracks_%s.npz'%s.lower()); e=T['ev'];T=T['T'];
        j=index(ev,T[:,:2]);print('ev events',len({tuple(x) for x in e}),'not in ntuple',(index(ev,e)<0).sum(),'T unjoined',(j<0).sum())
        for k in (0,1,2):
            t=T[T[:,2]==k];print('kind',k,len(t),'per event',np.bincount(np.bincount(j[T[:,2]==k],minlength=len(ev))));print(np.percentile(t,[0,1,16,50,84,99,100],axis=0)[:,3:])
        print('cands per event',np.bincount(np.bincount(i,minlength=len(ev))))
        print('cands by lumi',np.unique(C[:,0],return_counts=True),'cand id gaps')
    else:
        for f in (0,1):
            for p in (1,2):
                m=(C[:,7]==f)&(C[:,8]==p);print('form',f,'pass',p,m.sum(),'nan B',np.isnan(C[m,6]).sum(),'|eta|>1.24',(abs(C[m,3])>1.24).sum())
            m=C[:,7]==f;print(' duplicates',m.sum()-len(np.unique(C[m][:,:3],axis=0)))
    print('kA at cap',(abs(C[:,5])==.5).sum(),'near .5',(abs(C[:,5])>.499).sum()); print('NaN B rows');print(C[np.isnan(C[:,6])][:15])
    print('odd cands',(C[:,1]%2==1).sum())
