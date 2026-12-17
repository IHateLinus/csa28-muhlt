"""Tables G1, G2, G3 for the guns, odd events (test), even events (extra), all events (extra)."""
from load import *
import csv
TH=(10,20,30)
REG=('all','barrel','overlap','endcap'); PT=((2,1e9),(5,10),(10,20),(20,30),(30,100))
def reg(e): e=abs(e); return np.where(e<.83,1,np.where(e<=1.24,2,3))
def objects(s,ev):
    C=np.load(IN+'candidates_%s.npz'%s.lower())['C']; T=np.load(IN+'stored_tracks_%s.npz'%s.lower())['T']; T=T[T[:,2]==2]
    o={}
    for m,c in (('A',5),('B',6)):
        x=C[~np.isnan(C[:,c])]; o[m]=dict(i=index(ev,x[:,:2]),eta=x[:,3],phi=x[:,4],k=x[:,c],pt=1/abs(x[:,c]))
    o['D']=dict(i=index(ev,T[:,:2]),eta=T[:,4],phi=T[:,5],k=T[:,6]/T[:,3],pt=T[:,3])
    return o
def match(tp,o,nev,cone=.5):
    """per muon: n objects in cone, highest pT, q/pT of nearest object, pT of nearest"""
    n=len(tp['i']); N=np.zeros(n,int); hi=np.full(n,np.nan); k=hi.copy(); near=hi.copy(); dmin=hi.copy()
    order=np.argsort(o['i'],kind='stable'); st=np.searchsorted(o['i'][order],np.arange(nev+1))
    for j in range(n):
        a=order[st[tp['i'][j]]:st[tp['i'][j]+1]]
        if not len(a): continue
        r=dR(tp['eta'][j],tp['phi'][j],o['eta'][a],o['phi'][a]); w=r<cone
        if not w.any(): continue
        N[j]=w.sum(); hi[j]=o['pt'][a][w].max(); b=a[np.argmin(r)]; k[j]=o['k'][b]; near[j]=o['pt'][b]; dmin[j]=r.min()
    return dict(n=N,hi=hi,k=k,near=near,dr=dmin)
def muons(s):
    d=ntuple(s); v=np.hypot(d['tp_vx'],d['tp_vy'])
    m=(d['tp_pt']>2)&(abs(d['tp_eta'])<2.4)&(v<(50 if s=='GUN1' else 1))
    t={k:d['tp_'+k][m] for k in('i','pt','eta','phi','q','vx','vy','vz')}
    t['sd']=-t['vx']*np.sin(t['phi'])+t['vy']*np.cos(t['phi']); t['dxy']=abs(t['sd']); t['reg']=reg(t['eta']); t['evt']=d['ev'][t['i'],1]; t['lumi']=d['ev'][t['i'],0]
    o=objects(s,d['ev'])
    return t,{m:match(t,o[m],len(d['ev'])) for m in 'ABD'}
def bins(s,t):
    dx=[('all',0,1e9)]+([('0-5',0,5),('5-20',5,20),('20-50',20,50)] if s=='GUN1' else [])
    for dn,a,b in dx:
        for p,q in PT:
            for r in range(4):
                yield dn,('all>2' if q>1e8 else '%d-%d'%(p,q)),REG[r],(t['dxy']>=a)&(t['dxy']<b)&(t['pt']>=p)&(t['pt']<q)&((t['reg']==r)|(r==0))
def be(k,n): return np.sqrt(k*(n-k)/n)/n if n else np.nan
def pe(g,l,n): return np.sqrt(max(g+l-(g-l)**2/n,0)) if n else np.nan
def q3(x): return np.percentile(x,[16,50,84]) if len(x) else [np.nan]*3
def main():
    g1=[];g2=[];g3=[]
    for s in('GUN1','GUN2'):
        t,M=muons(s)
        np.savez_compressed(OUT+'muons_%s.npz'%s,**t,**{m+'_'+k:v for m in M for k,v in M[m].items()})
        for half in('odd','even'):
            H=t['evt']%2==(half=='odd')
            for dn,pn,rn,w in bins(s,t):
                w=w&H; n=w.sum(); key=[s,half,dn,pn,rn,n]
                pas={m:[(M[m]['n']>0)&w]+[(np.nan_to_num(M[m]['hi'])>x)&w for x in TH] for m in M}
                for m in 'ABD': g1.append(key+[m]+[v for p in pas[m] for v in(p.sum(),round(be(p.sum(),n),5))])
                for x,y in('BA','DA','DB'):
                    for it,tn in((2,'>20'),(0,'found'),(1,'>10'),(3,'>30')):
                        a,b=pas[x][it],pas[y][it]; gg=(a&~b).sum(); ll=(b&~a).sum(); e=pe(gg,ll,n)
                        g2.append(key+[x+'-'+y,tn,a.sum(),b.sum(),gg,ll,gg-ll,round(e,2),round(100*(gg-ll)/n,3) if n else '',round(100*e/n,3) if n else ''])
                for m in 'ABD':
                    f=(M[m]['n']>0)&w; x=(M[m]['k']*t['q']*t['pt'])[f]; a,c,b=q3(x); nf=len(x); pos=(x>0).sum()
                    r=np.random.default_rng(1); bs=np.array([(lambda z:(z[1],(z[2]-z[0])/2))(q3(x[r.integers(0,nf,nf)])) for _ in range(200)]) if nf>1 else np.full((2,2),np.nan)
                    g3.append(key+[m,nf,round(c,4),round(bs[:,0].std(),4),round((b-a)/2,4),round(bs[:,1].std(),4),pos,round(pos/nf,4) if nf else '',round(be(pos,nf),4)])
    K=['sample','half','dxy','tp_pt','region','muons']
    for n,h,r in(('G1',['method']+[a for x in('found','gt10','gt20','gt30') for a in(x,x+'_share_err')],g1),('G2',['difference','pass','n_first','n_second','gained','lost','diff','paired_err','diff_pct','err_pct'],g2),('G3',['method','found','median','median_err','halfwidth','halfwidth_err','n_above0','share_above0','share_err'],g3)):
        with open(OUT+n+'.csv','w',newline='') as f: w=csv.writer(f); w.writerow(K+h); w.writerows(r)
if __name__=='__main__': main()
