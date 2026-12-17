"""M1 M2"""
import uproot,awkward as ak,numpy as np
from common import *
THR=[3,5,10,20,30]
def load():
    b=["lumi","evt","tp_pt","tp_eta","tp_phi","pumu_pt","pumu_eta","pumu_phi","pumu_bx","l1sa_pt","l1sa_eta","l1sa_phi","l1sa_kind"]
    T=[];L=[];E=[]
    for f in files("MinBias"):
        a=uproot.open(f+":probe/t").arrays(b); k=key(a.lumi,a.evt); E.append(k)
        fl=lambda c,m: ak.to_numpy(ak.flatten(a[c][m])).astype(float)
        for pre,m in (("tp",a.tp_pt>2),("pumu",(a.pumu_pt>2)&(a.pumu_bx==0))):
            T.append(np.stack([np.repeat(k,ak.to_numpy(ak.sum(m,axis=1))),fl(pre+"_eta",m),fl(pre+"_phi",m),fl(pre+"_pt",m),np.full(int(ak.sum(m)),pre=="pumu")]))
        m=a.l1sa_pt>-1
        L.append(np.stack([np.repeat(k,ak.to_numpy(ak.num(a.l1sa_pt))),fl("l1sa_eta",m),fl("l1sa_phi",m),fl("l1sa_pt",m),fl("l1sa_kind",m)]))
    d=lambda x:dict(key=x[0].astype(np.int64),eta=x[1],phi=x[2],pt=x[3],x=x[4])
    return np.concatenate(E),d(np.concatenate(T,1)),d(np.concatenate(L,1))
def cands():
    C=np.load(ROOT+"/inputs/candidates_minbias.npz")["C"]; C=C[np.isfinite(C[:,4])]
    return dict(key=key(C[:,0],C[:,1]),eta=C[:,2],phi=C[:,3],pt=1/abs(C[:,4]),p=C[:,5],st=C[:,6],form=C[:,7])
def vmask(c,v): return {"P":np.ones(len(c["pt"]),bool),"Q":(c["p"]==1)|(c["st"]>=3),"R":c["st"]>=3}[v]
if __name__=="__main__":
    ev,T,L=load(); c=cands(); N=len(np.unique(ev)); assert N==5500 and np.isin(c["key"],ev).all()
    l1=cone(c,L,.3)[0]; real=cone(c,T,.5)[0]
    cl={"any":np.ones(len(l1),bool),"with_l1sa":l1,"not_real":~real,"not_real_with_l1sa(extra)":~real&l1}
    M1=[];M2=[]
    for form in (0,1):
        for cn,cm in cl.items():
            for th in THR:
                s={}
                for v in "PQR":
                    m=vmask(c,v)&cm&(c["form"]==form)&(c["pt"]>th); s[v]=np.unique(c["key"][m]); n=len(s[v])
                    M1.append(dict(form=form,candidates=cn,pt_above=th,version=v,events=N,n=n,share=n/N,share_err=float(np.sqrt(n/N*(1-n/N)/N)),n_candidates=int(m.sum())))
                for a,b in (("Q","P"),("R","P"),("R","Q")):
                    g=len(np.setdiff1d(s[a],s[b]));l=len(np.setdiff1d(s[b],s[a]));D=g-l
                    M2.append(dict(form=form,candidates=cn,pt_above=th,diff=a+" - "+b,events=N,gained=g,lost=l,difference=D,err=float(np.sqrt(g+l-D*D/N)),n_before=len(s[b]),relative=D/len(s[b]) if len(s[b]) else float("nan")))
    write("M1.csv",M1);write("M2.csv",M2)
    print("cands",len(l1),"l1",l1.sum(),"real",real.sum())
