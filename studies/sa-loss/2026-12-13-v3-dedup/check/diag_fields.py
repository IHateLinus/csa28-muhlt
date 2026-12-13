# Which MuonStub fields differ for same-chamber stubs shared by BMTF (kmtf stubs) and OMTF/EMTF (tps stubs) candidates
import pickle, sys, collections, itertools
F=("etaR","phiR","depth","id","c1","c2","q","bx","e1","e2","eq","type","oc1","oe1","tfl","prod")
for s in ["singlemu-500","zmm-260","ttbar-200"]:
    edm=pickle.load(open("edm-%s.pkl"%s,"rb"))
    diff=collections.Counter(); n=0; ex=None
    prods=collections.Counter()
    for r in edm:
        b=[st for m in r["col"]["l1tKMTFMuonsGmt"] for st in m["stubs"]]
        o=[st for m in r["col"]["fwdr120bz"] if m["tf"] in (1,2) for st in m["stubs"]]
        for st in b: prods["kmtf-SA stubs prod",st["prod"]]+=1
        for st in o: prods["omtf-SA stubs prod",st["prod"]]+=1
        for x in b:
            for y in o:
                if all(x[k]==y[k] for k in ("type","etaR","phiR","depth","bx")) and x["oc1"]==y["oc1"]:
                    n+=1; d=tuple(k for k in F if x[k]!=y[k]); diff[d]+=1
                    if ex is None: ex=(x,y)
    print(s,"BMTF-OMTF same chamber, same bx, identical offline_coord1 stub pairs:",n)
    for d,c in diff.items(): print("   differing fields",d,c)
    print("  ",dict(prods)); print("   example",ex)
