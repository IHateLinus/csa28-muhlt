"""tables.py <main|alt_deta> <suffix> : T1 to T6 from the per-file candidate files"""
import numpy as np, glob, sys, csv, math
K='/ceph/users/yagil/muhlt/blind-2026-12-17-displaced/check/'; IN=K+'../inputs/'
src,suf=sys.argv[1:3]
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
REG=['barrel','overlap','endcap']; reg=lambda e: np.where(np.abs(e)<.83,0,np.where(np.abs(e)<=1.24,1,2))
def load(s):
    D={};n=0
    for f in sorted(glob.glob(K+f'work/{src}/{s}_*.npz'),key=lambda f:int(f.split('_')[-1][:-4])):
        z=np.load(f); m=len(z['evt'])
        for k in z.files:
            v=z[k]
            if v.ndim==2 and k!='trkinfo': v=v.copy(); v[:,0]+=n
            D.setdefault(k,[]).append(v)
        n+=m
    D={k:np.concatenate(v) for k,v in D.items()}; D['n']=n
    key={(a,b):i for i,(a,b) in enumerate(zip(D['lumi'].tolist(),D['evt'].tolist()))}; assert len(key)==n
    T=np.load(IN+f'stored_tracks_{s.lower()}.npz')['T']; ev=np.array([key[int(a),int(b)] for a,b in T[:,:2]])
    for j in range(3):
        m=T[:,2]==j; D[f'S{j}']=np.stack([ev[m],T[m,3],T[m,4],T[m,5],T[m,6]/T[m,3]],1)   # ev pt eta phi qpt
    o=lambda a: np.stack([a[:,0],a[:,1],a[:,2],a[:,3],a[:,4]/a[:,1]],1)
    D['L1SA']=o(D['l1sa'])
    for t in ('cand','cand_unclaimed'):
        if t not in D: continue
        c=D[t]
        with np.errstate(all='ignore'): f=lambda q,m: np.stack([c[m,0],1/np.abs(c[m,q]),c[m,5],c[m,6],c[m,q]],1)
        p1=c[:,1]==1; p2=~p1; ok=np.isfinite(c[:,3])
        x='' if t=='cand' else 'u'
        D['B1'+x]=f(2,p1); D['B2'+x]=f(3,ok); D['B3'+x]=f(4,ok); D['2nd'+x]=f(3,p2); D['2nd_k3'+x]=f(4,p2)
        for q,nm in ((3,'B2'),(4,'B3')): D[nm+x+'_first']=f(q,ok&p1); D[nm+x+'_second']=f(q,ok&p2)
    return D
def groups(T,n): 
    o=np.argsort(T[:,0],kind='stable'); T=T[o]; return T,np.searchsorted(T[:,0],np.arange(n+1))
def near(Q,T,n,dr,strict=True):
    """for every row (ev,eta,phi) of Q: any, max pt, nearest q/pt among T within dr, and nearest distance"""
    T,l=groups(T,n); r=np.full((len(Q),4),np.nan); r[:,0]=0
    for i,(e,eta,phi) in enumerate(Q):
        s=T[l[int(e)]:l[int(e)+1]]
        if not len(s): continue
        d=np.hypot(s[:,2]-eta,wrap(s[:,3]-phi)); m=d<dr; j=np.argmin(d); r[i,3]=d[j]
        if m.any(): r[i,:3]=1,s[m,1].max(),s[j,4] 
    return r
def w(name,head,rows):
    with open(K+f'out/{name}{suf}.csv','w',newline='') as f: c=csv.writer(f); c.writerow(head); c.writerows(rows)
def eff(k,n): p=k/n if n else float('nan'); return [int(k),int(n),round(p,5),round(math.sqrt(p*(1-p)/n),5) if n else 'nan']
METH=['B1','B2','B3','2nd','S0','S1','S2','L1SA']
if __name__=='__main__':
    t1=[];t2=[];t3=[];t4=[]
    for s in ('GUN1','GUN2'):
        D=load(s); n=D['n']; tp=D['tp']; rr=np.hypot(tp[:,5],tp[:,6])
        tp=tp[(tp[:,1]>2)&(np.abs(tp[:,2])<2.4)&(rr<(50 if s=='GUN1' else 1))]
        dxy=np.abs(-tp[:,5]*np.sin(tp[:,3])+tp[:,6]*np.cos(tp[:,3])); pt=tp[:,1]; R=reg(tp[:,2]); odd=D['evt'][tp[:,0].astype(int)]%2==1
        Q=tp[:,[0,2,3]]; N={m:near(Q,D[m],n,.5) for m in METH+['2nd_k3']}
        b3=D['B1'][D['B1'][:,1]>3]; N4={'l3':near(Q,np.c_[D['l3'],0*D['l3'][:,0]][D['l3'][:,1]>3],n,.5),'trk':near(Q,D['trk'],n,.5),'B1':near(Q,b3,n,.5)}
        N4['B1_L1']=near(Q,b3[near(b3[:,[0,2,3]],D['L1SA'],n,.3)[:,0]>0],n,.5)
        regs=[('all',np.ones(len(tp),bool))]+[(g,R==i) for i,g in enumerate(REG)]
        h=[('0-5',0,5),('5-10',5,10),('10-20',10,20),('20-30',20,30),('30-50',30,50),('20-50',20,50),('all',0,1e9)] if s=='GUN1' else [('all',0,1e9)]
        for half,hm in (('odd',odd),('even',~odd)):
            for g,gm in regs:
                for dn,a,b in h:
                    m=hm&gm&(pt>3)&(dxy>=a)&(dxy<b)
                    for me in METH: t1.append([s,half,g,dn,me]+eff(N[me][m,0].sum(),m.sum()))
                for dn,a,b in ([('0-5',0,5),('5-20',5,20),('20-50',20,50),('all',0,1e9)] if s=='GUN1' else [('all',0,1e9)]):
                    for c,d in ((2,5),(5,10),(10,15),(15,20),(10,20),(20,30),(30,40),(30,100)):
                        m=hm&gm&(pt>=c)&(pt<d)&(dxy>=a)&(dxy<b)
                        for me in METH+['2nd_k3']:
                            for th in (10,20): t2.append([s,half,g,dn,f'{c}-{d}',me,th]+eff((N[me][m,1]>th).sum(),m.sum()))
                    for c,d in ((3,10),(10,30),(30,100)):
                        m=hm&gm&(pt>=c)&(pt<d)&(dxy>=a)&(dxy<b)
                        for me in ['B1','B2','B3','S0','S1','S2']:
                            f=m&(N[me][:,0]>0); v=N[me][f,2]*tp[f,4]*pt[f]; k=len(v)
                            if k==0: t3.append([s,half,g,dn,f'{c}-{d}',me,int(m.sum()),0]+['nan']*6); continue
                            q=np.percentile(v,[16,50,84]); rng=np.random.default_rng(1); bs=np.percentile(v[rng.integers(0,k,(300,k))],[16,50,84],axis=1); p=(v>0).mean()
                            t3.append([s,half,g,dn,f'{c}-{d}',me,int(m.sum()),k,round(q[1],4),round(bs[1].std(),4),round((q[2]-q[0])/2,4),round(((bs[2]-bs[0])/2).std(),4),round(p,4),round(math.sqrt(p*(1-p)/k),4)])
        if s=='GUN1':
            for g,gm in regs:
                for dn,a,b in (('0-1',0,1),('1-5',1,5),('5-10',5,10),('10-20',10,20),('20-50',20,50),('all',0,1e9)):
                    m=gm&(pt>3)&(dxy>=a)&(dxy<b)
                    for me in N4: t4.append([g,dn,me]+eff(N4[me][m,0].sum(),m.sum()))
        np.savez(K+f'work/muons_{s}{suf}.npz',tp=tp,dxy=dxy,odd=odd,**{'N_'+k:v for k,v in N.items()})
    E=['found','muons','eff','err']
    w('T1',['sample','half','region','dxy','method']+E,t1); w('T2',['sample','half','region','dxy','tp_pt','method','above']+['passing','muons','share','err'],t2)
    w('T3',['sample','half','region','dxy','tp_pt','method','muons','found','median','median_err','halfwidth','halfwidth_err','share_pos','share_err'],t3); w('T4',['region','dxy','object']+E,t4)
    D=load('MinBias'); n=D['n']; tp=D['tp'][D['tp'][:,1]>2]; tru=np.r_[tp[:,[0,1,2,3,4]],D['pumu'][:,[0,1,2,3,4]]]
    ti=D['trkinfo'].astype(bool)
    gt=D['trk'][ti[:,4]]; gt=gt[:,:5]
    print('events',n,'good tracks',len(gt),'events with',len(np.unique(gt[:,0])),'true muons',len(tru),'nclaimed',D['nclaimed'].reshape(-1,4).sum(0),'U',ti[:,2].sum(),'V',ti[:,3].sum())
    t5=[];t6=[];TH=(3,5,10,20)
    def count(O):
        q=O[:,[0,2,3]]; l1=near(q,D['L1SA'],n,.3)[:,0]>0; real=near(q,tru,n,.5)[:,0]>0; ng=near(q,gt,n,.3)[:,0]==0; return l1,real,ng
    nu=lambda O,m: len(np.unique(O[m,0]))
    er=lambda k: round(math.sqrt(k*(1-k/n)),1)
    for me in ('B2','B3'):
        for seg,x in (('all',''),('unclaimed','u')):
            for pas,y in (('first','_first'),('second','_second'),('either','')):
                O=D[me+x+y]; l1,real,ng=count(O)
                for th in TH:
                    a=O[:,1]>th
                    for c,m in (('any',a),('L1',a&l1)): k=nu(O,m); t5.append([me,seg,pas,c,th,k,er(k),nu(O,m&~real),n])
    for me in ('S0','S1','S2'):
        O=D[me]; l1,real,ng=count(O)
        for th in TH:
            a=O[:,1]>th
            for c,m in (('any',a),('no_good_track',a&ng),('L1',a&l1),('no_good_track_and_L1',a&ng&l1)): k=nu(O,m); t6.append([me,c,th,k,er(k),nu(O,m&~real),n])
    w('T5',['method','segments','pass','L1','above','events','err','events_with_not_real','events_total'],t5); w('T6',['method','condition','above','events','err','events_with_not_real','events_total'],t6)
