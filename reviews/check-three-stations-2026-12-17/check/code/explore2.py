"""paired H3 differences (out/H3_diff.csv), NaN reading, l1sa distance"""
from guns import *; import minbias as mb, csv
rows=[]; rng=np.random.default_rng(2)
for s in ["GUN1","GUN2"]:
    t=truth(s); o=objs(s); r=match(t,o,CONE[s]); both=r["A_all_Q"][0]&r["D_all"][0]&(t["pt"]>10)
    for par,rg,dx,m in cells(s,t):
        for cl,mc in {"all":m&both,"with_D1":m&both&r["D1"][0],"without_D1":m&both&~r["D1"][0]}.items():
            n=int(mc.sum())
            if n<30: continue
            a=r["A_all_Q"][1][mc]/t["pt"][mc]; d=r["D_all"][1][mc]/t["pt"][mc]; ix=rng.integers(0,n,(500,n))
            def q(x): p=np.percentile(x,[16,50,84],axis=-1); return p[1],(p[2]-p[0])/2
            A,D=q(a),q(d); bA,bD=q(a[ix]),q(d[ix])
            rows.append(dict(sample=s,events=par,region=rg,dxy=dx,muons=cl,n=n,median_A=float(A[0]),median_D=float(D[0]),median_A_minus_D=float(A[0]-D[0]),median_diff_err=float((bA[0]-bD[0]).std()),width_A=float(A[1]),width_D=float(D[1]),width_A_minus_D=float(A[1]-D[1]),width_diff_err=float((bA[1]-bD[1]).std())))
    a=np.load(ROOT+"/inputs/objects_"+s.lower()+".npz")["A2"]
    al=dict(key=key(a[:,0],a[:,1]),eta=a[:,2],phi=a[:,3],pt=np.ones(len(a)))
    f=cone(t,al,CONE[s])[0]; st=dict(al); m3=(a[:,5]==1)|(a[:,6]>=3); fq=cone(t,{k:v[m3] for k,v in al.items()},CONE[s])[0]
    print(s,"NaN counted as found: P +",int((t["odd"]&f&~r["A2_P"][0]).sum()),"Q +",int((t["odd"]&fq&~r["A2_Q"][0]).sum()))
    L=[]
    for fn in files(s):
        x=uproot.open(fn+":probe/t").arrays(["lumi","evt","l1sa_eta","l1sa_phi","l1sa_pt"]); L.append(np.stack([np.repeat(key(x.lumi,x.evt),ak.to_numpy(ak.num(x.l1sa_eta)))]+[ak.to_numpy(ak.flatten(x[b])).astype(float) for b in("l1sa_eta","l1sa_phi","l1sa_pt")]))
    L=np.concatenate(L,1); l=dict(key=L[0].astype(np.int64),eta=L[1],phi=L[2],pt=L[3])
    for nm,ob in(("A2_Q",o["A2_Q"]),("D2",o["D2"]),("truth",t)):
        i,j=pairs(ob["key"],l["key"]); de=ob["eta"][i]-l["eta"][j]; dp=dphi(ob["phi"][i],l["phi"][j]); dd=np.hypot(de,dp); b=np.full(len(ob["key"]),99.); np.minimum.at(b,i,dd)
        h=b<99; pt=ob["pt"]; w=dd<1
        print(s,nm,"objects",len(b),"nearest l1sa within .1 .2 .3 .5 1.0:",[int((b<x).sum()) for x in(.1,.2,.3,.5,1.)],"median |deta|,|dphi| (dR<1)",np.median(abs(de[w])).round(3),np.median(dp[w]).round(3))
write("H3_diff.csv",rows)
for r in rows:
    if r["events"]=="odd" and (r["region"]=="all" or r["dxy"] in("0-50","all")): print(*[f"{v:.4g}" if isinstance(v,float) else v for v in r.values()])
h=[r for r in csv.DictReader(open(OUT+"H2.csv")) if r["events"]=="even" and r["region"]=="all" and r["dxy"] in("0-50","all") and r["diff"] in("A2_Q - A2_P","A2_R - A2_P","A_all_Q - D_all","A2_Q - D2")]
for r in h: print("EVEN",r["sample"],r["count"],r["tp_pt"],r["diff"],r["muons"],r["difference"],"+-",r["err"])
