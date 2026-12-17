"""H1 H2 H3. usage guns.py"""
import uproot,awkward as ak,numpy as np
from common import *
CONE={"GUN1":1.0,"GUN2":0.5}; RMAX={"GUN1":50.,"GUN2":1.}
def truth(s):
    b=["lumi","evt","tp_pt","tp_eta","tp_phi","tp_vx","tp_vy"]
    a=ak.concatenate([uproot.open(f+":probe/t").arrays(b) for f in files(s)])
    n=ak.num(a.tp_pt); g=lambda x: ak.to_numpy(ak.flatten(a[x])).astype(float)
    t=dict(key=np.repeat(key(a.lumi,a.evt),ak.to_numpy(n)),pt=g("tp_pt"),eta=g("tp_eta"),phi=g("tp_phi"),vx=g("tp_vx"),vy=g("tp_vy"))
    m=(t["pt"]>3)&(abs(t["eta"])<2.4)&(np.hypot(t["vx"],t["vy"])<RMAX[s])
    t={k:v[m] for k,v in t.items()}
    t["dxy"]=abs(-t["vx"]*np.sin(t["phi"])+t["vy"]*np.cos(t["phi"]))
    t["odd"]=t["key"]%2==1
    ae=abs(t["eta"]); t["reg"]=np.where(ae<.83,"barrel",np.where(ae<=1.24,"overlap","endcap"))
    return t
def objs(s):
    z=np.load(ROOT+"/inputs/objects_"+s.lower()+".npz"); o={}
    for k in ["A1","D1a","D1b","D2"]:
        a=z[k]; o[k]=dict(key=key(a[:,0],a[:,1]),eta=a[:,2],phi=a[:,3],pt=a[:,4])
    a=z["A2"]; k=a[:,4]; ex=np.isfinite(k); st=a[:,6]; p=a[:,5]
    with np.errstate(divide="ignore"): pt=1/abs(k)
    for v,m in dict(P=ex,Q=ex&((p==1)|(st>=3)),R=ex&(st>=3)).items():
        o["A2_"+v]=dict(key=key(a[m,0],a[m,1]),eta=a[m,2],phi=a[m,3],pt=pt[m])
    return o
def match(t,o,dr):
    r={k:cone(t,v,dr) for k,v in o.items()}
    def first(x,y): return x[0]|y[0],np.where(x[0],x[1],y[1])
    for v in "PQR": r["A_all_"+v]=first(r["A1"],r["A2_"+v])
    d1=(r["D1a"][0]|r["D1b"][0],np.fmax(r["D1a"][1],r["D1b"][1]))
    r["D1"]=d1; r["D_all"]=first(d1,r["D2"]); return r
ORDER=["A1","A2_P","A2_Q","A2_R","A_all_Q","D1a","D1b","D2","D_all","A_all_P","A_all_R"]
DIFF=[("A2_Q","A2_P"),("A2_R","A2_P"),("A2_R","A2_Q"),("A_all_Q","D_all"),("A2_Q","D2"),("A_all_Q","A_all_P"),("A_all_R","A_all_P")]
REG=["all","barrel","overlap","endcap"]
DX={"GUN1":[(0,50),(0,1),(1,5),(5,20),(20,50)],"GUN2":[None]}
def cells(s,t):
    for par in ["odd","even"]:
        mp=t["odd"] if par=="odd" else ~t["odd"]
        for rg in REG:
            mr=mp&((t["reg"]==rg) if rg!="all" else True)
            for dx in DX[s]:
                md=mr if dx is None else mr&(t["dxy"]>=dx[0])&(t["dxy"]<dx[1])
                yield par,rg,"all" if dx is None else f"{dx[0]}-{dx[1]}",md
def meas(s):
    q=[("found",3,1e9)]+([("found",3,4),("found",4,5),("found",5,10),("found",10,100)] if s=="GUN2" else [])
    return q+[("pt>20",10,20),("pt>20",20,30),("pt>20",30,100)]
def flag(r,q): return r[0] if q=="found" else r[0]&(r[1]>20)
def width(x):
    a,b,c=np.percentile(x,[16,50,84]); return b,(c-a)/2
def h3(s,t,r):
    rows=[]; rng=np.random.default_rng(1)
    for par,rg,dx,m in cells(s,t):
        m=m&(t["pt"]>10)
        for ptl,(lo,hi) in {">10":(10,1e9),"10-20":(10,20),"20-30":(20,30),"30-100":(30,100)}.items():
            mm=m&(t["pt"]>=lo)&(t["pt"]<hi)
            for cl,mc in {"all":mm,"with_D1":mm&r["D1"][0],"without_D1":mm&~r["D1"][0]}.items():
                for o in ["A_all_Q","D_all"]:
                  for pop in ["own","both"]:
                    f=mc&r[o][0]
                    if pop=="both": f=mc&r["A_all_Q"][0]&r["D_all"][0]
                    x=r[o][1][f]/t["pt"][f]; n=len(x)
                    if n<10: md=w=em=ew=float("nan")
                    else:
                        md,w=width(x); b=np.percentile(x[rng.integers(0,n,(300,n))],[16,50,84],axis=1)
                        em=float(b[1].std()); ew=float(((b[2]-b[0])/2).std())
                    rows.append(dict(sample=s,events=par,region=rg,dxy=dx,tp_pt=ptl,muons=cl,object=o,population=pop,n=n,median=float(md),median_err=em,halfwidth=float(w),halfwidth_err=ew))
    return rows
if __name__=="__main__":
    H1=[];H2=[];H3=[]
    for s in ["GUN1","GUN2"]:
        t=truth(s); r=match(t,objs(s),CONE[s])
        for par,rg,dx,m in cells(s,t):
            for q,lo,hi in meas(s):
                c=m&(t["pt"]>=lo)&(t["pt"]<hi); N=int(c.sum()); pl=f"{lo}-{hi}" if hi<1e8 else f">{lo}"
                for o in ORDER:
                    n=int((c&flag(r[o],q)).sum()); p=n/N if N else float("nan")
                    H1.append(dict(sample=s,events=par,region=rg,dxy=dx,count=q,tp_pt=pl,object=o,muons=N,n=n,share=p,share_err=float(np.sqrt(p*(1-p)/N)) if N else float("nan")))
                for a,b in DIFF:
                    d=(flag(r[a],q).astype(int)-flag(r[b],q))[c]; g=int((d>0).sum()); l=int((d<0).sum()); D=g-l
                    e=float(np.sqrt(max(g+l-D*D/N,0))) if N else 0.
                    _,iv=np.unique(t["key"][c],return_inverse=True); w=np.bincount(iv,d) if N else np.zeros(1)
                    H2.append(dict(sample=s,events=par,region=rg,dxy=dx,count=q,tp_pt=pl,diff=a+" - "+b,muons=N,gained=g,lost=l,difference=D,err=e,err_by_event=float(np.sqrt(max((w**2).sum()-D*D/len(w),0)))))
        H3+=h3(s,t,r)
    write("H1.csv",H1);write("H2.csv",H2);write("H3.csv",H3); print(len(H1),len(H2),len(H3))
