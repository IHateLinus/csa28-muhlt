import sys,itertools; from lib import *
from scipy.stats import beta
def cp(k,n,cl=.6827):
    if n==0: return (np.nan,np.nan)
    a=(1-cl)/2; return (0. if k==0 else beta.ppf(a,k,n-k+1), 1. if k==n else beta.ppf(1-a,k+1,n-k))
S=load('signal'); B=load('minbias')
def build(verbose=False,ptmin=3.0,**kw):
    s=S['segments']; seg=s[(s.own==1)&(s.is_true_muon_track==1)&s.even]
    lg={'M':[],'R':[],'T':[]}
    M=derive(seg,'u','v',.995,False,srclog=lg['M'],**kw); R=derive(seg,'u','v',.995,True,srclog=lg['R'],**kw)
    TC=[derive(seg,'s','t',q,True,srclog=lg['T'],**kw) for q in QG]
    F={'K':{d:found_K(r) for d,r in (('s',S),('b',B))}}
    for n,C in (('M',M),('R',R)): F[n]={'s':found(S,C,'u','v'),'b':found(B,C,'u','v')}
    fq=[found(S,C,'s','t') for C in TC]; info={}
    Ft={n:F[n] for n in 'KMR'}; Fa=dict(F)
    for tag,dst in ((False,Fa),(True,Ft)):
        qi,n,kR,kq=choose(S,F['R']['s'],fq,tag,ptmin); info[tag]=(qi,n,kR,kq)
        for f in FS:
            C=mix(TC,qi[f]); dst[f'T f={f}']={'s':found(S,C,'s','t'),'b':found(B,C,'s','t')}
            if f==.99: info[(tag,'C')]=C
    return Fa,Ft,info,M,R,TC,lg
m=S['muons']; odd=~m.even.to_numpy(); p3=(m.tp_pt>3).to_numpy(); bt=B['tracks']; bodd=~bt.even.to_numpy()
be=B['events']; be=be[be.evt%2==1].reset_index(drop=True); NE=len(be)
bei=bt[EV].join(pd.Series(be.index,index=pd.MultiIndex.from_frame(be[EV])).rename('i'),on=EV).i.fillna(-1).astype(int).to_numpy()
rng=np.random.default_rng(1); W=rng.multinomial(NE,np.ones(NE)/NE,size=5000).astype(np.float32)
def boot(sel):
    c=np.bincount(bei[sel],minlength=NE).astype(np.float32); return np.percentile(W@c/NE,[15.865,84.135])
def row(name,fs,fb,tag,msel,bsel):
    k=int((mu(S,fs,tag)&msel).sum()); n=int(msel.sum()); lo,hi=cp(k,n)
    g=fb&bodd&bsel
    if tag: g=g&(bt.in_tag.to_numpy()==1)
    bl,bh=boot(g)
    return dict(set=name,k=k,n=n,eff=k/n if n else np.nan,eff_lo=lo,eff_hi=hi,bkg=int(g.sum()),bkg_per_ev=g.sum()/NE,b_lo=bl,b_hi=bh)
def table1(Fa,Ft):
    bs=(m['sample']=='BsToMuMu').to_numpy()&odd&p3; al=np.ones(len(bt),bool)
    return pd.concat([pd.DataFrame([row(n,F[n]['s'],F[n]['b'],t,bs,al) for n in F]).assign(tagged=int(t)) for t,F in ((False,Fa),(True,Ft))])
if __name__=='__main__':
    pd.set_option('display.width',220,'display.max_columns',60,'display.max_rows',500)
    Fa,Ft,info,M,R,TC,lg=build()
    print('odd minbias events',NE); t1=table1(Fa,Ft); t1.to_csv(OUT+'table1.csv',index=False); print('TABLE 1\n',t1.round(5).to_string(index=False))
    cols=['ptbin','region','det','st','q','nx','src_x','Cx','ny','src_y','Cy']
    for n in 'MRT': pd.DataFrame(lg[n],columns=cols).to_csv(OUT+(f'cuts_{n}.csv' if n!='T' else 'cuts_T_allq.csv'),index=False)
    for tag in (False,True):
        nm='tagged' if tag else 'all'; qi,n,kR,kq=info[tag]; C=info[(tag,'C')]; rows=[]
        for p,r in itertools.product(range(5),range(3)):
            c=p*3+r; rows.append(dict(ptbin=PTB[p],region=REG[r],n_even=int(n[c]),k_R=int(kR[c]),**{f'q f={f}':QG[qi[f][p,r]] for f in FS},**{f'k f={f}':int(kq[qi[f][p,r],c]) for f in FS}))
        d=pd.DataFrame(rows); d.to_csv(OUT+f'chosen_q_{nm}.csv',index=False); print('CHOSEN q',nm,'\n',d.to_string(index=False))
        pd.DataFrame([dict(ptbin=PTB[p],region=REG[r],det=k//4+1,st=k%4+1,q=QG[qi[.99][p,r]],Cs=C[0][p,r,k],Ct=C[1][p,r,k]) for p in range(5) for r in range(3) for k in range(8)]).to_csv(OUT+f'cuts_T_f0.99_{nm}.csv',index=False)
    bs=(m['sample']=='BsToMuMu').to_numpy()&odd&p3
    rows=[]
    for p,r in itertools.product(range(5),range(3)):
        for n in Fa: rows.append(dict(ptbin=PTB[p],region=REG[r],**row(n,Fa[n]['s'],Fa[n]['b'],False,bs&((m.pb==p)&(m.rb==r)).to_numpy(),((bt.pb==p)&(bt.rb==r)).to_numpy())))
    for ax,L,col in (('pt',PTB,'pb'),('reg',REG,'rb')):
        for i,l in enumerate(L):
            for n in Fa: rows.append(dict(ptbin=l if ax=='pt' else 'all',region=l if ax=='reg' else 'all',**row(n,Fa[n]['s'],Fa[n]['b'],False,bs&(m[col]==i).to_numpy(),(bt[col]==i).to_numpy())))
    t2=pd.DataFrame(rows); t2.to_csv(OUT+'table2.csv',index=False); print('TABLE 2\n',t2.round(4).to_string(index=False))
    rows=[]
    for sm in sorted(set(m['sample'])-{'BsToMuMu'}):
        ms=(m['sample']==sm).to_numpy()&odd&p3
        for n in Fa:
            k=int((mu(S,Fa[n]['s'])&ms).sum()); N=int(ms.sum()); lo,hi=cp(k,N); rows.append(dict(sample=sm,set=n,k=k,n=N,eff=k/N,eff_lo=lo,eff_hi=hi))
    t3=pd.DataFrame(rows); t3.to_csv(OUT+'table3.csv',index=False); print('TABLE 3\n',t3.round(4).to_string(index=False))
    # 4
    s=S['segments']; g=s[(s.own==1)&(s.is_true_muon_track==1)&(s.det==2)&(s.trk_pt<5)&(s.trk_eta.abs()>=1.24)].sort_values('u',kind='stable').drop_duplicates(['ti','st'])
    mm=m[m.ti>=0].assign(p=lambda z:z.tp_pt*np.cosh(z.tp_eta)).set_index('ti').p; g=g.join(mm,on='ti'); print('item4 no muon row for track:',g.p.isna().sum(),'s undefined',g.s.isna().sum())
    g=g[g.p.notna()]; g['pbin']=pd.cut(g.p,[0,7,10,14,20,np.inf],right=False,labels=['0-7','7-10','10-14','14-20','>20'])
    f=lambda z:pd.Series(dict(entries=len(z),q995_u=z.u.quantile(.995),q99_s=z.s.quantile(.99)))
    a=g.groupby('pbin',observed=False)[['u','s']].apply(f).reset_index().assign(st='all'); b=g.groupby(['st','pbin'],observed=False)[['u','s']].apply(f).reset_index()
    t4=pd.concat([a,b]); t4.to_csv(OUT+'table4.csv',index=False); print('TABLE 4\n',t4.to_string(index=False))
    # background content
    tm=B['muons']; z=tm[(tm.evt%2==1)]; print('odd minbias prompt muons\n',z.to_string()); ti=z.ti[z.ti>=0].to_numpy()
    print('of these found:',{n:int(Fa[n]['b'][ti].sum()) for n in Fa})
    x=m[odd&p3]; print('muons tp_pt>3 odd, no trk / trk not in tracks file / trk_pt<=3\n',x.assign(a=x.trk<0,b=(x.trk>=0)&(x.ti<0),c=x.trk_pt<=3).groupby(['sample'])[['a','b','c']].sum())
    x=m[(m.trk>=0)&(m.ti<0)]; print('tracks not listed, region x ptbin\n',pd.crosstab(x.region,x.pb),'\nall muons\n',pd.crosstab(m.region,m.pb))
