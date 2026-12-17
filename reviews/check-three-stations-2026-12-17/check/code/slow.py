"""slow one by one version, plain python loops, shares no code with guns.py or minbias.py. Compares with the csv."""
import uproot,math,csv,numpy as np
R="/ceph/users/yagil/muhlt/blind-2026-12-17-three-stations"
fl={}
for l in open(R+"/inputs/files.txt"):
    w=l.split()
    if w: fl.setdefault(w[0],[]).append(w[1])
def dr(e1,p1,e2,p2):
    d=p1-p2
    while d>math.pi: d-=2*math.pi
    while d<-math.pi: d+=2*math.pi
    return math.sqrt((e1-e2)**2+d*d)
def group(a):
    g={}
    for r in a.tolist(): g.setdefault((int(r[0]),int(r[1])),[]).append(r[2:])
    return g
def reg(e): e=abs(e); return "barrel" if e<.83 else "overlap" if e<=1.24 else "endcap"
bad=0;tot=0;cnt={};res={}
for s,cone,rmax in(("GUN1",1.0,50),("GUN2",0.5,1)):
    z=np.load(f"{R}/inputs/objects_{s.lower()}.npz"); G={k:group(z[k]) for k in z.files}
    for f in fl[s]:
        for e in uproot.open(f+":probe/t").iterate(["lumi","evt","tp_pt","tp_eta","tp_phi","tp_vx","tp_vy"],library="np",step_size=1000):
            for i in range(len(e["evt"])):
                ky=(int(e["lumi"][i]),int(e["evt"][i])); par="odd" if ky[1]%2==1 else "even"
                for pt,eta,phi,vx,vy in zip(*[e[b][i].tolist() for b in("tp_pt","tp_eta","tp_phi","tp_vx","tp_vy")]):
                    if not(pt>3 and abs(eta)<2.4 and math.sqrt(vx*vx+vy*vy)<rmax): continue
                    d=abs(-vx*math.sin(phi)+vy*math.cos(phi)); best={}
                    def put(n,p):
                        if n not in best or p>best[n]: best[n]=p
                    for k in("A1","D1a","D1b","D2"):
                        for o in G[k].get(ky,[]):
                            if dr(eta,phi,o[0],o[1])<cone: put(k,o[2])
                    for o in G["A2"].get(ky,[]):
                        if o[2]!=o[2] or dr(eta,phi,o[0],o[1])>=cone: continue
                        p=1/abs(o[2]) if o[2] else math.inf
                        put("A2_P",p)
                        if o[3]==1 or o[4]>=3: put("A2_Q",p)
                        if o[4]>=3: put("A2_R",p)
                    for v in "PQR":
                        if "A1" in best: best["A_all_"+v]=best["A1"]
                        elif "A2_"+v in best: best["A_all_"+v]=best["A2_"+v]
                    dd=[best[k] for k in("D1a","D1b") if k in best]
                    if dd: best["D_all"]=max(dd)
                    elif "D2" in best: best["D_all"]=best["D2"]
                    dx=["all"] if s=="GUN2" else ["0-50"]+[n for n,a,b in(("0-1",0,1),("1-5",1,5),("5-20",5,20),("20-50",20,50)) if a<=d<b]
                    bins=[("found",">3")]
                    if s=="GUN2": bins.append(("found","3-4" if pt<4 else "4-5" if pt<5 else "5-10" if pt<10 else "10-100"))
                    if pt>=10: bins.append(("pt>20","10-20" if pt<20 else "20-30" if pt<30 else "30-100"))
                    for rg in("all",reg(eta)):
                        for x in dx:
                            for c,b in bins:
                                kk=(s,par,rg,x,c,b); cnt[kk]=cnt.get(kk,0)+1
                                fl_={o:(o in best and (c=="found" or best[o]>20)) for o in("A1","A2_P","A2_Q","A2_R","A_all_Q","D1a","D1b","D2","D_all","A_all_P","A_all_R")}
                                for o,v in fl_.items(): res[kk+(o,)]=res.get(kk+(o,),0)+v
                                for a,b2 in(("A2_Q","A2_P"),("A2_R","A2_P"),("A_all_Q","D_all"),("A2_Q","D2")):
                                    for sg,t in(("g",fl_[a] and not fl_[b2]),("l",fl_[b2] and not fl_[a])):
                                        q=kk+(a+" - "+b2,sg); res[q]=res.get(q,0)+t
for r in csv.DictReader(open(R+"/check/out/H1.csv")):
    k=(r["sample"],r["events"],r["region"],r["dxy"],r["count"],r["tp_pt"])
    for a,b in((int(r["muons"]),cnt.get(k,0)),(int(r["n"]),res.get(k+(r["object"],),0))):
        tot+=1
        if a!=b: bad+=1; print("H1",k,r["object"],a,b)
print("H1 numbers compared",tot,"different",bad); tot=bad=0
for r in csv.DictReader(open(R+"/check/out/H2.csv")):
    k=(r["sample"],r["events"],r["region"],r["dxy"],r["count"],r["tp_pt"],r["diff"])
    if r["diff"] not in("A2_Q - A2_P","A2_R - A2_P","A_all_Q - D_all","A2_Q - D2"): continue
    for n,sg in(("gained","g"),("lost","l")):
        tot+=1
        if int(r[n])!=res.get(k+(sg,),0): bad+=1; print("H2",k,r[n],res.get(k+(sg,),0))
print("H2 numbers compared",tot,"different",bad)
# minbias, all files
G=group(np.load(R+"/inputs/candidates_minbias.npz")["C"]); M={}; nev=0
for f in fl["MinBias"]:
    b=["lumi","evt","tp_pt","tp_eta","tp_phi","pumu_pt","pumu_eta","pumu_phi","pumu_bx","l1sa_eta","l1sa_phi"]
    e=uproot.open(f+":probe/t").arrays(b,library="np")
    for i in range(len(e["evt"])):
        nev+=1; cs=G.get((int(e["lumi"][i]),int(e["evt"][i])),[])
        if not cs: continue
        tr=[(a,p) for q,a,p in zip(e["tp_pt"][i].tolist(),e["tp_eta"][i].tolist(),e["tp_phi"][i].tolist()) if q>2]
        tr+=[(a,p) for q,a,p,x in zip(e["pumu_pt"][i].tolist(),e["pumu_eta"][i].tolist(),e["pumu_phi"][i].tolist(),e["pumu_bx"][i].tolist()) if q>2 and x==0]
        l1=list(zip(e["l1sa_eta"][i].tolist(),e["l1sa_phi"][i].tolist())); hit=set()
        for eta,phi,k,ps,st,fm in cs:
            if k!=k: continue
            p=1/abs(k); cl=["any"]
            if any(dr(eta,phi,a,b)<.3 for a,b in l1): cl.append("with_l1sa")
            if not any(dr(eta,phi,a,b)<.5 for a,b in tr): cl.append("not_real")
            for v in ["P"]+(["Q"] if ps==1 or st>=3 else [])+(["R"] if st>=3 else []):
                for t in(3,5,10,20,30):
                    if p>t:
                        for c in cl: hit.add((int(fm),c,t,v))
        for h in hit: M[h]=M.get(h,0)+1
tot=bad=0
for r in csv.DictReader(open(R+"/check/out/M1.csv")):
    if "extra" in r["candidates"]: continue
    h=(int(r["form"]),r["candidates"],int(r["pt_above"]),r["version"]); tot+=1
    if M.get(h,0)!=int(r["n"]): bad+=1; print("M1",h,r["n"],M.get(h,0))
print("minbias events",nev,"M1 numbers compared",tot,"different",bad)
