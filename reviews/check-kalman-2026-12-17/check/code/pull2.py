from guns import *
for s in('GUN1','GUN2'):
    t,M=muons(s); H=t['evt']%2==1; ok=H&(M['A']['n']>0)&(M['B']['n']>0)&(M['D']['n']>0)
    R={m:M[m]['k']*t['q']*t['pt']-1 for m in 'ABD'}; g=np.random.default_rng(5)
    for r in range(4):
        w=ok&((t['reg']==r)|(r==0))&np.all([abs(R[m])<1 for m in 'ABD'],axis=0); a,b,d=[R[m][w] for m in 'ABD']; n=len(a)
        def f(i):
            A,B_,D_=a[i],b[i],d[i]; c=np.corrcoef([A,B_,D_]); v=np.cov([A,B_,D_])
            p=(c[0,1]-c[0,2]*c[1,2])/np.sqrt((1-c[0,2]**2)*(1-c[1,2]**2)); return np.array([c[0,1],c[0,2],c[1,2],v[0,1]/v[0,0],v[0,2]/v[0,0],p])
        v=f(np.arange(n)); e=np.std([f(g.integers(0,n,n)) for _ in range(200)],axis=0); print(s,REG[r],n,'corr AB,AD,BD, slope B|A, D|A, partial AB given D:',v.round(3),'+-',e.round(3))
    q=ok&(R['A']<-1); print(s,'A wrong sign',q.sum(),'B wrong sign too',(q&(R['B']<-1)).sum(),'D wrong sign too',(q&(R['D']<-1)).sum(),'| A right sign',(ok&~q).sum(),'B wrong',(ok&~q&(R['B']<-1)).sum(),'D wrong',(ok&~q&(R['D']<-1)).sum())
    for x,y in('BA','DA','DB'):
        h={m:np.nan_to_num(M[m]['hi'])>20 for m in 'ABD'}; dd=(h[x].astype(int)-h[y].astype(int))[H]; print(s,x,y,'>20 diff',dd.sum(),'per-muon err',np.sqrt((dd**2).sum()).round(1),'per-event err',np.sqrt((np.bincount(t['i'][H],dd)**2).sum()).round(1))
