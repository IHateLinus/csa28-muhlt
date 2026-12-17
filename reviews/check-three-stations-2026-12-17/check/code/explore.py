"""alternative readings and data quality"""
from guns import *; import minbias as mb
for s in ["GUN1","GUN2"]:
    t=truth(s); o=objs(s); odd=t["odd"]; print("=====",s,"muons odd",odd.sum(),"even",(~odd).sum())
    z=np.load(ROOT+"/inputs/objects_"+s.lower()+".npz")
    for k in z.files:
        a=z[k]; kk=key(a[:,0],a[:,1]); print(k,"rows",len(a),"dup rows",len(a)-len(np.unique(a,axis=0)),"odd",(kk%2==1).sum(),"max|eta|",abs(a[:,2]).max(),"outside 2.4:",(abs(a[:,2])>2.4).sum())
    a=z["A2"]; 
    for p in (1,2): print("A2 pass",p,"stations",{int(x):int((a[a[:,5]==p][:,6]==x).sum()) for x in (1,2,3,4)},"nan k",int(np.isnan(a[a[:,5]==p][:,4]).sum()))
    r0=match(t,o,CONE[s])
    for d in (1.0,.7,.5,.3,.2,.1):
        r=match(t,o,d); print("cone",d,{k:int((odd&r[k][0]).sum()) for k in ORDER})
    for nm,df in (("phi+90deg",np.pi/2),("phi-90deg",-np.pi/2)):
        t2=dict(t); t2["phi"]=t["phi"]+df; r=match(t2,o,CONE[s]); print("accidental",nm,{k:int((odd&r[k][0]).sum()) for k in ORDER})
    r=match(t,o,CONE[s])
    for k in ["A1","A2_P","A2_Q","D1a","D1b","D2"]:
        i,j=pairs(t["key"],o[k]["key"]); dd=np.hypot(t["eta"][i]-o[k]["eta"][j],dphi(t["phi"][i],o[k]["phi"][j])); m=(dd<CONE[s])&odd[i]
        n=np.bincount(i[m],minlength=len(odd))[odd]; print(k,"objects per muon",np.bincount(n).tolist(), "odd objects in no cone",int(((o[k]["key"]%2==1)).sum()-len(np.unique(j[m]))))
    # nearest pt
    def near(k):
        i,j=pairs(t["key"],o[k]["key"]); dd=np.hypot(t["eta"][i]-o[k]["eta"][j],dphi(t["phi"][i],o[k]["phi"][j])); m=dd<CONE[s]; i,j,dd=i[m],j[m],dd[m]
        q=np.lexsort((dd,i)); i,j=i[q],j[q]; u,f=np.unique(i,return_index=True); v=np.full(len(odd),np.nan); v[u]=o[k]["pt"][j[f]]; return v
    for k in("A2_Q","D2"):
        v=near(k); b=[(10,20),(20,30),(30,100)]; print(k,"pt>20 nearest",[int((odd&(v>20)&(t["pt"]>=l)&(t["pt"]<h)).sum()) for l,h in b],"highest",[int((odd&(r[k][1]>20)&(t["pt"]>=l)&(t["pt"]<h)).sum()) for l,h in b])
    e=abs(t["eta"])
    for l,h in((1.24,1.6),(1.6,2.1),(2.1,2.3),(2.3,2.4)):
        m=odd&(e>=l)&(e<h); print("eta",l,h,int(m.sum()),{k:int((m&r[k][0]).sum()) for k in("A2_P","A2_Q","A_all_Q","D2","D_all")})
    d=(~r["A_all_Q"][0])&r["D_all"][0]&odd; print("D only: pt quantiles",np.percentile(t["pt"][d],[0,25,50,75,100]).round(1),"tp_pt<5:",int((t["pt"][d]<5).sum()),"of",int(d.sum()),"A2 in P",int((d&r["A2_P"][0]).sum()))
    if s=="GUN1":
        tr=d; print("D-only by D1:",int((d&r["D1"][0]).sum()),"D2 only",int((d&~r["D1"][0]).sum()))
        print("denominator, muon with vxy vs dxy"); rv=np.hypot(t["vx"],t["vy"]); print("dxy>vxy",int((t["dxy"]>rv+1e-3).sum()),"dxy<1 & vxy>1:",int((odd&(t["dxy"]<1)&(rv>1)).sum()),"of",int((odd&(t["dxy"]<1)).sum()))
    big={k:int((odd&(r[k][1]>3*t["pt"])&(t["pt"]>10)).sum()) for k in ORDER}; print("pt given>3x true, true>10:",big)
    print("pt given>1000:",{k:int((o[k]["pt"]>1000).sum()) for k in o})
print("===== MINBIAS"); ev,T,L=mb.load(); c=mb.cands()
C=np.load(ROOT+"/inputs/candidates_minbias.npz")["C"]
for f in (0,1):
    a=C[C[:,7]==f]; print("form",f,"rows",len(a),"nan",np.isnan(a[:,4]).sum(),"dup",len(a)-len(np.unique(a,axis=0)),"pass/st",{(p,x):int(((a[:,5]==p)&(a[:,6]==x)).sum()) for p in(1,2) for x in(1,2,3,4)})
s0={tuple(x) for x in C[C[:,7]==0][:,:7].tolist() if x[4]==x[4]}; s1={tuple(x) for x in C[C[:,7]==1][:,:7].tolist() if x[4]==x[4]}; print("form1 in form0",len(s1&s0),"of",len(s1),"; form0",len(s0))
def ct(m,thr=THR if 0 else (3,5,10,20,30)): return [len(np.unique(c["key"][m&(c["pt"]>t)])) for t in thr]
def tab(nm,m): print(nm,{(f,v):ct(m&mb.vmask(c,v)&(c["form"]==f)) for f in(0,1) for v in "PQR"})
for d in(.3,.5,.2): tab(f"not real dR {d}",~cone(c,T,d)[0])
T4={k:v+(np.pi/2 if k=="phi" else 0) for k,v in T.items()}; acc=cone(c,T4,.5)[0]; print("accidental real share (truth rotated 90 deg)",acc.mean(),"real share",cone(c,T,.5)[0].mean())
for kd in(0,1):
    m=L["x"]==kd; tab(f"with l1sa kind {kd}",cone(c,{k:v[m] for k,v in L.items()},.3)[0])
tab("with l1sa dR .5",cone(c,L,.5)[0])
f,bp=cone(c,T,.5); 
for th in(10,20,30):
    m=f&(c["pt"]>th)&(c["form"]==0); print("form0 'real' cands pt>",th,int(m.sum()),"true pt median",np.median(bp[m]).round(2),"true pt<5:",int((bp[m]<5).sum()),"true>half th:",int((bp[m]>th/2).sum()))
    m=m&mb.vmask(c,"Q"); print("   Q",int(m.sum()),"true<5",int((bp[m]<5).sum()),"true>half",int((bp[m]>th/2).sum()))
print("minbias l1sa per event",len(L["key"])/5500,"pt>2 truth per event",len(T["key"])/5500, "with |eta|<2.4",(abs(T["eta"])<2.4).sum()/5500)
