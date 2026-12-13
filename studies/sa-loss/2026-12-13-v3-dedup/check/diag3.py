# removed BMTF candidates with no truth station position within dR<0.3: where are they relative to the OMTF candidate
# whose stubs removed theirs, and relative to the nearest truth muon
import pickle, math, collections
POS=["csc2","dt2","csc1","dt1"]
def dphi(a,b):
    d=a-b
    while d>math.pi: d-=2*math.pi
    while d<-math.pi: d+=2*math.pi
    return d
has=lambda p: p[0]>-998 and p[1]>-998
key=lambda m:(m["tf"],m["hwpt"],round(m["eta"],6),round(m["phi"],6))
for s,t in [("singlemu-500","singlemu"),("zmm-260","zmm"),("ttbar-200","ttbar")]:
    edm=pickle.load(open("edm-%s.pkl"%s,"rb")); tr=pickle.load(open("truth-%s.pkl"%t,"rb"))
    stat=collections.Counter(); n=0
    for r in edm:
        tps=[tp for tp in tr[r["id"]]["tps"] if tp["pt"]>=0.5]
        onk=collections.Counter(key(m) for m in r["col"]["sar120bzd1"])
        omtf=[m for m in r["col"]["sar120bzoff"] if m["tf"] in (1,2)]
        for m in r["col"]["sar120bzoff"]:
            if onk[key(m)]>0: onk[key(m)]-=1; continue
            d=min([math.hypot(m["eta"]-tp[p][0],dphi(m["phi"],tp[p][1])) for tp in tps for p in POS if has(tp[p])] or [9])
            if d<0.3: continue
            o=[x for x in omtf if any(all(a[k]==b[k] for k in ("type","etaR","phiR","depth","bx")) for a in m["stubs"] for b in x["stubs"])]
            # nearest truth in phi only, with its eta
            near=min(((abs(dphi(m["phi"],tp[p][1])),tp[p][0],tp["pt"]) for tp in tps for p in POS if has(tp[p])),default=None)
            n+=1
            if n<=12:
                print(s,r["id"],"BMTF pt %.1f eta %.3f phi %.3f nstub %d"%(m["pt"],m["eta"],m["phi"],len(m["stubs"])),
                      "| OMTF sharing chambers:",[("pt %.1f eta %.3f phi %.3f"%(x["pt"],x["eta"],x["phi"])) for x in o],
                      "| truth nearest in phi: |dphi| %.3f eta %.3f pt %.1f"%near if near else "| no truth")
            if near:
                stat["truth within |dphi|<0.1"]+= near[0]<0.1
                stat["same eta sign as that truth"]+= near[0]<0.1 and (near[1]*m["eta"]>0)
            stat["has OMTF sharing chamber"]+= bool(o)
            stat["OMTF partner dR<0.3 to truth"]+= any(min([math.hypot(x["eta"]-tp[p][0],dphi(x["phi"],tp[p][1])) for tp in tps for p in POS if has(tp[p])] or [9])<0.3 for x in o)
    print("==",s,"removed BMTF with no truth within dR<0.3:",n,dict(stat))
