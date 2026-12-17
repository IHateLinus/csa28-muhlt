"""Sections 2 and 3 in full. Writes csv in check/out. usage: stage2_counts.py"""
from lib2 import *
import csv, math, json
OUT=W+'check/out/'; MU=0.10566
EV={s:load(s)[0] for s in SAMP}
MET=['A']+[m+w for m in('M1','M2','M3','M4') for w in('','W')]
def halves(m): return ['odd'] if m=='A' else ['odd','even']
def ev_of(s,h): return [e for e in EV[s] if e['odd']==(h=='odd')]
def near(a,b,c=0.05): # for each row of a: any row of b within c
    return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<c).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
def write(n,rows):
    with open(OUT+n,'w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
    print(n,len(rows))
def beff(k,n): e=k/n; return round(e,5),round(math.sqrt(e*(1-e)/n),5)
# ---- section 2 found
FND={}
for s in SAMP[:2]:
    for h in('odd','even'):
        ee=ev_of(s,h); t=[truemu(e) for e in ee]; reg=region(np.concatenate(t)[:,1])
        for m in MET:
            if h in halves(m): FND[s,h,m]=(reg,np.concatenate([near(x,e[m]) for x,e in zip(t,ee)]))
rows=[];prs=[]
CMP=[(m+'W',m) for m in('M1','M2','M3','M4')]+[(m,'A') for m in MET[1:]]+[('M2','M1'),('M2W','M1W'),('M3','M1'),('M3W','M1W'),('M4','M3'),('M4W','M3W')]
def rsel(reg,r): return np.ones(len(reg),bool) if r==3 else reg==r
for s in SAMP[:2]+['both']:
    for h in('odd','even'):
        def get(m):
            if s!='both': return FND[s,h,m]
            a,b=FND[SAMP[0],h,m],FND[SAMP[1],h,m]; return np.r_[a[0],b[0]],np.r_[a[1],b[1]]
        for r in range(4):
            for m in MET:
                if h in halves(m):
                    g,f=get(m); k=rsel(g,r); e,de=beff(f[k].sum(),k.sum())
                    rows.append(dict(sample=s,half=h,region=RN[r],method=m,true=int(k.sum()),found=int(f[k].sum()),eff=e,eff_err=de))
            for x,y in CMP:
                if h in halves(x) and h in halves(y):
                    g,f=get(x); _,f2=get(y); k=rsel(g,r); n=k.sum(); ga=int((f&~f2&k).sum()); lo=int((f2&~f&k).sum()); d=(ga-lo)/n
                    prs.append(dict(sample=s,half=h,region=RN[r],option=x,minus=y,true=int(n),gained=ga,lost=lo,eff_diff=round(d,5),paired_err=round(math.sqrt(max((ga+lo)/n-d*d,0)/n),5)))
write('found.csv',rows); write('found_differences.csv',prs)
# ---- section 2 fakes
rows=[];prs=[]
def mbreal(e,m): 
    t=e['tp'];p=e['pu']; a=near(m,t[t[:,0]>2]); b=near(m,p[(p[:,0]>2)&(p[:,3]==0)]); return a|b
for h in('odd','even'):
    ee=ev_of('MinBias',h); N=len(ee); F={};R={}
    for m in MET:
        if h not in halves(m): continue
        F[m]=np.zeros((N,4),int);R[m]=np.zeros((N,4),int)
        for i,e in enumerate(ee):
            x=e[m]; re=mbreal(e,x); g=region(x[:,1])
            for r in range(4): k=rsel(g,r); F[m][i,r]=(k&~re).sum();R[m][i,r]=(k&re).sum()
    for r in range(4):
        for m in F:
            f=F[m][:,r];q=R[m][:,r]
            rows.append(dict(half=h,region=RN[r],method=m,events=N,muons=int((f+q).sum()),real=int(q.sum()),fakes=int(f.sum()),fakes_err=round(math.sqrt((f**2).sum()),2),events_with_fake=int((f>0).sum()),fakes_per_1000ev=round(1e3*f.sum()/N,2),per_1000ev_err=round(1e3*math.sqrt((f**2).sum())/N,2)))
        for x,y in CMP:
            if x in F and y in F:
                d=F[x][:,r]-F[y][:,r]; dq=R[x][:,r]-R[y][:,r]
                prs.append(dict(half=h,region=RN[r],option=x,minus=y,fakes_diff=int(d.sum()),fakes_paired_err=round(math.sqrt((d**2).sum()),2),real_diff=int(dq.sum()),real_paired_err=round(math.sqrt((dq**2).sum()),2)))
write('fakes_minbias.csv',rows); write('fakes_minbias_differences.csv',prs)
# ---- section 3
OPT={'PA':'A','P1':'M1','P1W':'M1W','P2':'M2','P2W':'M2W','P3':'M3','P3W':'M3W'}
def mass(a,b):
    E=lambda m:math.sqrt((m[0]*math.cosh(m[1]))**2+MU**2)
    v=lambda m:np.array([m[0]*math.cos(m[2]),m[0]*math.sin(m[2]),m[0]*math.sinh(m[1])])
    p=v(a)+v(b); return math.sqrt(max((E(a)+E(b))**2-p@p,0))
def sigpair(e,o):
    """None if no found allowed pair, else (os, |dz|, mass)"""
    m=e[o]; t=truemu(e)
    if not len(m): return None
    r=dR(t[:,1],t[:,2],m[:,1],m[:,2]); j=r.argmin(1)
    if r.min(1).max()>=0.05 or j[0]==j[1]: return None
    a,b=m[j[0]],m[j[1]]
    if not(a[5] or b[5]): return None
    return (a[3]*b[3]<0,abs(a[4]-b[4]),mass(a,b))
def den(e): t=truemu(e); return len(t)==2 and t[0,3]*t[1,3]<0
SE={(s,h):[e for e in ev_of(s,h) if den(e)] for s in SAMP[:2] for h in('odd','even')}
dz=[p[1] for s in SAMP[:2] for e in SE[s,'even'] if (p:=sigpair(e,'M3')) and p[0]]
Z=float(np.percentile(dz,99.5)); srt=np.sort(dz)
rng=np.random.default_rng(1); bs=[np.percentile(rng.choice(dz,len(dz)),99.5) for _ in range(2000)]
zi=dict(Z_cm=Z,pairs=len(dz),largest_dz=srt[-12:].round(4).tolist(),bootstrap_16_84=np.percentile(bs,[16,84]).round(4).tolist(),
  by_sample={s:float(np.percentile([p[1] for e in SE[s,'even'] if (p:=sigpair(e,'M3')) and p[0]],99.5)) for s in SAMP[:2]})
zi['interp_higher']=float(np.percentile(dz,99.5,method='higher')); zi['interp_lower']=float(np.percentile(dz,99.5,method='lower'))
json.dump(zi,open(OUT+'Z.json','w'),indent=1); print(zi)
CUT=['pair','charge_dz','mass_4.5_6.5','mass_gt12']
def flags(p,z): 
    if p is None: return (0,0,0,0)
    c=p[0] and p[1]<z; return (1,int(c),int(c and 4.5<p[2]<6.5),int(c and p[2]>12))
def mbflags(e,o,z):
    m=e[o]; f=[0,0,0,0]
    for i in range(len(m)):
        for j in range(i):
            if m[i][5] or m[j][5]: f=[max(x,y) for x,y in zip(f,flags((m[i][3]*m[j][3]<0,abs(m[i][4]-m[j][4]),mass(m[i],m[j])),z))]
    return f
def pairs(z,tag=''):
    X={}
    for h in('odd','even'):
        for o,m in OPT.items():
            if h in halves(m):
                for s in SAMP[:2]: X[s,h,o]=np.array([flags(sigpair(e,m),z) for e in SE[s,h]])
                X['both',h,o]=np.r_[X[SAMP[0],h,o],X[SAMP[1],h,o]]
                X['MinBias',h,o]=np.array([mbflags(e,m,z) for e in ev_of('MinBias',h)])
    rows=[];prs=[]
    for (s,h,o),x in X.items():
        for c in range(4):
            e,de=beff(x[:,c].sum(),len(x)); rows.append(dict(sample=s,half=h,option=o,cut=CUT[c],events=len(x),passed=int(x[:,c].sum()),fraction=e,err=de))
        for b in {'P1W':['P1','PA'],'P2W':['P2','PA','P1W'],'P3W':['P3','PA','P1W'],'P1':['PA'],'P2':['PA','P1'],'P3':['PA','P1']}.get(o,[]):
            if (s,h,b) in X:
                for c in range(4):
                    y=X[s,h,b]; ga=int(((x[:,c]==1)&(y[:,c]==0)).sum()); lo=int(((x[:,c]==0)&(y[:,c]==1)).sum()); n=len(x); d=(ga-lo)/n
                    prs.append(dict(sample=s,half=h,option=o,minus=b,cut=CUT[c],events=n,gained=ga,lost=lo,diff=ga-lo,diff_err=round(math.sqrt(max(ga+lo-(ga-lo)**2/n,0)),2),fraction_diff=round(d,5),fraction_err=round(math.sqrt(max((ga+lo)/n-d*d,0)/n),5)))
    if tag is not None: write('pairs.csv',rows); write('pairs_differences.csv',prs)
    return rows
if __name__=='__main__':
    R=pairs(Z)
    D=SE['BsToMuMu','odd']; print({k:len(v) for k,v in SE.items()})
