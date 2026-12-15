"""Blind recomputation, all definitions from DEFINITIONS.md. Cut tables are arrays [ptbin 5][region 3][station 8]."""
import pandas as pd, numpy as np
D='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/'; OUT=D+'check/out/'
EV=['sample','file','ev']; KT=EV+['trk']
PTB=['3-4','4-5','5-10','10-200','>200']; REG=['barrel','overlap','endcap']
QG=[.5,.6,.7,.8,.85,.9,.92,.94,.95,.96,.97,.975,.98,.985,.99,.9925,.995,.9965,.998,.999]
FS=[1,.99,.98,.95]
def ptbin(p): return np.digitize(p,[4,5,10,200])          # lower edges inclusive
def regbin(e): return np.digitize(np.abs(e),[.83,1.24])
def load(d):
    r={n:pd.read_csv(f'{D}{d}/{n}.csv.gz') for n in ('events','muons','segments','tracks')}
    t=r['tracks']; t['ti']=np.arange(len(t)); ix=t.set_index(KT).ti
    s=r['segments']; s['ti']=s[KT].join(ix,on=KT).ti.astype(int)
    m=r['muons']; m['ti']=m[KT].join(ix,on=KT).ti.fillna(-1).astype(int)   # -1: no track, or track not listed (no segments)
    t['pb']=ptbin(t.pt); t['rb']=regbin(t.eta); t['even']=t.evt%2==0
    s['pb']=ptbin(s.trk_pt); s['rb']=regbin(s.trk_eta); s['sb']=(s.det-1)*4+s.st-1; s['even']=s.evt%2==0
    m['pb']=ptbin(m.tp_pt); m['rb']=m.region.map({k:i for i,k in enumerate(REG)}); m['even']=m.evt%2==0
    return r
def flat(a): return np.broadcast_to(a,(5,3,8)).copy()
def derive(seg,x,y,q,byreg,tie='file',cycx='cell',hvsel='reselect',need=200,srclog=None):
    """seg = even own segments of true muon tracks. Returns Cx,Cy [5,3,8]."""
    g=seg[seg[x].notna()]
    if tie=='miny': g=g.sort_values([x,y],kind='stable')
    elif tie=='maxy': g=g.sort_values([x,y],ascending=[True,False],kind='stable')
    else: g=g.sort_values(x,kind='stable')
    b=g.drop_duplicates(['ti','sb'])
    h=(g[g.has_v==1].drop_duplicates(['ti','sb']) if hvsel=='reselect' else b[b.has_v==1])
    # x<Cx keeps the smallest-x measuring segment whenever any measuring segment passes
    h=h[h[y].notna()]
    ba=[b[c].to_numpy() for c in ('pb','rb','sb',x)]; ha=[h[c].to_numpy() for c in ('pb','rb','sb',x,y)]
    Cx=np.full((5,3,8),np.inf); Cy=Cx.copy()
    for p in range(5):
        for r in range(3):
            for k in range(8):
                nb={0:[0,1],2:[2,1],1:[1,0] if k<4 else [1,2]}[r]
                regs=[[r],nb,[0,1,2]] if byreg else [[0,1,2]]
                src=[(pp,rr) for pp in ([p] if p<4 else [4,3]) for rr in regs]
                for i,(pp,rr) in enumerate(src):
                    v=ba[3][(ba[0]==pp)&np.isin(ba[1],rr)&(ba[2]==k)]
                    if len(v)>=need: break
                if len(v): Cx[p,r,k]=np.quantile(v,q)
                nx,ix=len(v),i
                for i,(pp,rr) in enumerate(src):
                    c=(ha[0]==pp)&np.isin(ha[1],rr)&(ha[2]==k)
                    lim=Cx[p,r,k]
                    if cycx=='source':
                        vv=ba[3][(ba[0]==pp)&np.isin(ba[1],rr)&(ba[2]==k)]; lim=np.quantile(vv,q) if len(vv) else np.inf
                    w=ha[4][c&(ha[3]<lim)]
                    if len(w)>=need: break
                if len(w): Cy[p,r,k]=np.quantile(w,q)
                if srclog is not None: srclog.append((PTB[p],REG[r],k//4+1,k%4+1,q,nx,ix,Cx[p,r,k],len(w),i,Cy[p,r,k]))
    return Cx,Cy
def nstat(r,C,x,y):
    s=r['segments']; i=(s.pb.to_numpy(),s.rb.to_numpy(),s.sb.to_numpy())
    X=s[x].to_numpy(); Y=s[y].to_numpy()
    ok=(X<C[0][i])&((s.has_v.to_numpy()==0)|(Y<C[1][i]))     # NaN compares False
    M=np.zeros((len(r['tracks']),8),bool); M[s.ti.to_numpy()[ok],i[2][ok]]=True
    return M.sum(1)
def found(r,C,x,y): return (nstat(r,C,x,y)>=2)&(r['tracks'].pt.to_numpy()>3)
def found_K(r):
    k=pd.read_csv(D+'cut_K.csv'); s=r['segments']; T={}
    for tb,g in k.groupby('table'):
        a=np.full((2,8),np.nan); j=((g.det-1)*4+g.station-1).to_numpy(); a[0,j]=g.u_cut; a[1,j]=g.v_cut; T[tb]=a
    hi=s.trk_pt.to_numpy()>15; j=s.sb.to_numpy()
    cu=np.where(hi,T['pT>15'][0,j],T['pT<=15'][0,j]); cv=np.where(hi,T['pT>15'][1,j],T['pT<=15'][1,j])
    ok=(s.u.to_numpy()<cu)&((s.has_v.to_numpy()==0)|(s.v.to_numpy()<cv))
    M=np.zeros((len(r['tracks']),8),bool); M[s.ti.to_numpy()[ok],j[ok]]=True
    return (M.sum(1)>=2)&(r['tracks'].pt.to_numpy()>3)
def mu(r,f,tag=False):
    t=r['tracks']; g=f&(t.in_tag.to_numpy()==1) if tag else f
    return np.append(g,False)[r['muons'].ti.to_numpy()]      # ti=-1 -> False
def choose(r,fR,fq,tag,ptmin=3.0,FS=FS):
    """chosen q index [f][5,3], and even k,n table"""
    m=r['muons']; ref=np.where(m.pb<3,'BsToMuMu',np.where(m.pb==3,'ZMM','SingleMuPt1000'))
    base=(m.even&(m['sample']==ref)&(m.tp_pt>ptmin)).to_numpy()
    cell=(m.pb*3+m.rb).to_numpy(); cnt=lambda z:np.bincount(cell[base],weights=z[base].astype(float),minlength=15)
    n=cnt(np.ones(len(m))); kR=cnt(mu(r,fR,tag)); kq=np.array([cnt(mu(r,f,tag)) for f in fq])
    out={}
    for f in FS:
        ok=kq>=f*kR-1e-9; out[f]=np.where(ok.any(0),ok.argmax(0),len(QG)-1).reshape(5,3)
    return out,n,kR,kq
def mix(TC,qi):
    A=np.array([c[0] for c in TC]); B=np.array([c[1] for c in TC]); p,g=np.indices((5,3))
    return A[qi,p,g],B[qi,p,g]
