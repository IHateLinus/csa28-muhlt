import numpy as np, csv
ROOT="/ceph/users/yagil/muhlt/blind-2026-12-17-three-stations"
OUT=ROOT+"/check/out/"
def files(s):
    return [l.split()[1] for l in open(ROOT+"/inputs/files.txt") if l.split() and l.split()[0]==s]
def key(l,e): return np.asarray(l,dtype=np.int64)*1000000+np.asarray(e,dtype=np.int64)
def dphi(a,b):
    d=np.abs(np.asarray(a,float)-np.asarray(b,float))%(2*np.pi)
    return np.where(d>np.pi,2*np.pi-d,d)
def pairs(kt,ko):
    """all (i,j) with kt[i]==ko[j]"""
    o=np.argsort(ko,kind="stable"); s=ko[o]
    lo=np.searchsorted(s,kt,"left"); n=np.searchsorted(s,kt,"right")-lo
    i=np.repeat(np.arange(len(kt)),n)
    off=np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n)
    return i,o[np.repeat(lo,n)+off]
def cone(t,o,dr):
    """t,o dicts with key eta phi (o also pt). returns found, highest pt in cone (nan if none)"""
    i,j=pairs(t["key"],o["key"])
    d=np.hypot(t["eta"][i]-o["eta"][j],dphi(t["phi"][i],o["phi"][j]))
    m=d<dr; best=np.full(len(t["key"]),-np.inf)
    np.maximum.at(best,i[m],o["pt"][j[m]])
    f=np.isfinite(best)|(best==np.inf)
    return f,np.where(f,best,np.nan)
def write(name,rows):
    with open(OUT+name,"w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader()
        for r in rows: w.writerow({k:(f"{v:.5g}" if isinstance(v,float) else v) for k,v in r.items()})
