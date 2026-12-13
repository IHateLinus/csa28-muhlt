# (1) SA candidates present in off and absent in d1: truth match status; (2) TF composition of duplicates per region;
# (3) the zmm lost muon in detail
import pickle, math, collections, itertools
TFN={0:"B",1:"O",2:"O",3:"E",4:"E"}; POS=["csc2","dt2","csc1","dt1"]
def dphi(a,b):
    d=a-b
    while d>math.pi: d-=2*math.pi
    while d<-math.pi: d+=2*math.pi
    return d
def dr(e1,p1,e2,p2): return math.hypot(e1-e2,dphi(p1,p2))
has=lambda p: p[0]>-998 and p[1]>-998
def reg(a): return "barrel" if a<0.83 else ("overlap" if a<1.24 else "endcap")
key=lambda m:(m["tf"],m["hwpt"],round(m["eta"],6),round(m["phi"],6))
for s,t in [("singlemu-500","singlemu"),("zmm-260","zmm"),("ttbar-200","ttbar")]:
    edm=pickle.load(open("edm-%s.pkl"%s,"rb")); tr=pickle.load(open("truth-%s.pkl"%t,"rb"))
    rem=collections.Counter(); comp=collections.defaultdict(collections.Counter)
    for r in edm:
        tps=tr[r["id"]]["tps"]
        off=r["col"]["sar120bzoff"]; on=r["col"]["sar120bzd1"]
        onk=collections.Counter(key(m) for m in on)
        for m in off:
            k=key(m)
            if onk[k]>0: onk[k]-=1; continue
            # removed candidate: nearest truth station position, and does a prompt pT>2 truth muon have it within dR<0.1
            best=min([(dr(m["eta"],m["phi"],tp[p][0],tp[p][1]),tp["pt"]) for tp in tps for p in POS if has(tp[p]) and tp["pt"]>=0.5] or [(9,0)])
            # is there another SA in the off output from a different TF within dR<0.1 of it
            near=[TFN[o["tf"]] for o in off if o is not m and dr(o["eta"],o["phi"],m["eta"],m["phi"])<0.1]
            cls=("truth<0.1" if best[0]<0.1 else "truth0.1-0.3" if best[0]<0.3 else "unmatched(>0.3)")
            rem[(TFN[m["tf"]], cls, "other SA within 0.1: "+"".join(sorted(near)) if near else "no other SA within 0.1")]+=1
        for i,tp in enumerate(tps):
            if math.hypot(tp["vx"],tp["vy"])>=1 or tp["pt"]<=2 or abs(tp["eta"])>=2.4: continue
            ref=next((tp[p] for p in POS if has(tp[p])),None)
            if ref is None: continue
            for v in ("sar120bzoff","sar120bzd1"):
                ms=[TFN[m["tf"]] for m in r["col"][v] if dr(m["eta"],m["phi"],ref[0],ref[1])<0.1]
                if len(ms)>=2: comp[v,reg(abs(tp["eta"]))]["".join(sorted(ms))]+=1
            if t=="zmm" and r["id"]==(1,114,11356) and i==1:
                print("LOST muon detail: tp",{k:(round(v,3) if isinstance(v,float) else v) for k,v in tp.items()},"ref",ref)
                for v in ("l1tKMTFMuonsGmt","fwdr120bz","sar120bzoff","sar120bzd1"):
                    for m in r["col"][v]:
                        d=dr(m["eta"],m["phi"],ref[0],ref[1])
                        if d<0.5: print("   ",v,TFN[m["tf"]],"pt %.1f eta %.3f phi %.3f qual %d dR_ref %.3f stubs"%(m["pt"],m["eta"],m["phi"],m["qual"],d),
                                        [(st["prod"][1],st["key"],st["type"],st["etaR"],st["phiR"],st["depth"],round(st["oc1"],4)) for st in m["stubs"]])
    print("==",s,"SA candidates in sar120bzoff not in sar120bzd1 (TF, nearest truth station position, other SA nearby):")
    for k,c in sorted(rem.items()): print("   ",k,c)
    print("  duplicates by TF composition of the SA within dR<0.1:")
    for k in sorted(comp): print("   ",k,dict(comp[k]))
