# Independent recompute of P1, G1, G2, G3, J1, J2 from DEFINITIONS.md (check-final-2026-12-17).
import numpy as np, awkward as ak, pickle, collections, sys
D='/ceph/users/yagil/muhlt/check-final-2026-12-17/'
C='/home/users/yagil/csa28/exchange/muhlt/reviews/check-final-2026-12-17/check/'
PI=np.pi
def dphi(a,b):
    d=np.mod(np.asarray(a)-np.asarray(b)+PI,2*PI)-PI
    return np.where(d==-PI,PI,d)
def dR(e1,p1,e2,p2): return np.hypot(np.asarray(e1)-np.asarray(e2),dphi(p1,p2))
def binom(k,n):
    if n==0: return 'n/a'
    p=k/n; return f'{100*p:.2f} +- {100*np.sqrt(p*(1-p)/n):.2f} %'
def group(arr):
    g=collections.defaultdict(list)
    for r in arr: g[(int(r[0]),int(r[1]))].append(r)
    return {k:np.array(v) for k,v in g.items()}
def load_nt(s):
    a=pickle.load(open(C+f'nt_{s}.pkl','rb'))
    keys=list(zip(ak.to_numpy(a.lumi).astype(int),ak.to_numpy(a.evt).astype(int)))
    cnt=collections.Counter(keys); dup=[k for k,v in cnt.items() if v>1]
    print(f'[{s}] ntuple events {len(a)}, odd {sum(1 for k in keys if k[1]%2==1)}, duplicate (lumi,evt) keys {len(dup)} {dup[:5]}')
    runs=np.unique(ak.to_numpy(a.run)); print(f'[{s}] runs {runs}')
    ev={}
    for i,k in enumerate(keys): ev.setdefault(k,i)
    return a,keys,ev
def check_keys(name,arr,ev,odd_only=True):
    ks=set((int(r[0]),int(r[1])) for r in arr)
    miss=[k for k in ks if k not in ev]; even=[k for k in ks if k[1]%2==0]
    print(f'   list {name}: rows {len(arr)}, events {len(ks)}, not in ntuple {len(miss)}, even-evt events {len(even)}')
    if odd_only and even: print('   ** even events present in a list said to be odd')

out=open(C+'results.txt','w')
def P(*x):
    s=' '.join(str(y) for y in x); print(s); out.write(s+'\n')

NT={s:load_nt(s) for s in ['BsToMuMu','ZMM','MinBias','gun']}

# ---------------- prompt design ----------------
def chi_ok(chi,pt): return ~(chi>=2.04) | (pt>200)
def prompt_objects(l1, trk, l0_from_all=False):
    """Per event. Returns dict of object lists, each row (eta,phi,pt,kind,radius)."""
    o={'L1':[], 'all':[], 'trk':[], 'sa':[]}
    if l1 is None: l1=np.zeros((0,7))
    if trk is None: trk=np.zeros((0,9))
    sel=l1[chi_ok(l1[:,5],l1[:,4])]
    k0=sel[sel[:,6]==0]; k1=sel[sel[:,6]==1]; k2=sel[sel[:,6]==2]
    # kind 2 within 0.2 of kind 0 dropped
    if len(k2) and len(k0):
        keep=np.array([not np.any(dR(r[2],r[3],k0[:,2],k0[:,3])<0.2) for r in k2]); k2=k2[keep]
    # kind 1 duplicates
    k1c=[]; seen=set()
    for r in k1:
        key=(r[2],r[3],r[4])
        if key in seen: continue
        seen.add(key); k1c.append(r)
    k1=np.array(k1c).reshape(-1,7)
    L1=np.vstack([k0,k1,k2])
    # muons without L1
    ref=l1 if l0_from_all else np.vstack([k0,k1])
    refpt=set(np.float32(ref[ref[:,6]!=2][:,4]).tolist()) if len(ref) else set()
    t=trk[(trk[:,8]>=2)&(trk[:,4]>3)&chi_ok(trk[:,7],trk[:,4])]
    t=t[np.array([np.float32(x) not in refpt for x in t[:,4]],dtype=bool)] if len(t) else t
    k2a=k2
    if len(k2a) and len(t):
        keep=np.array([not np.any(dR(r[2],r[3],t[:,2],t[:,3])<0.2) for r in k2a]); k2a=k2a[keep]
    def rows(a,kind,rad): return [(r[2],r[3],r[4],kind,rad) for r in a]
    o['L1']=rows(k0,0,0.05)+rows(k1,1,0.05)+rows(k2,2,0.2)
    o['trk']=rows(k0,0,0.05)+rows(k1,1,0.05)+rows(t,3,0.05)
    o['sa']=rows(k2a,2,0.2)
    o['all']=o['trk']+o['sa']
    return o

def found(te,tp_,objs,rad_override=None):
    for (e,p,pt,k,r) in objs:
        rr=rad_override if rad_override is not None else r
        if dR(te,tp_,e,p)<rr: return True
    return False

def true_prompt(a,i):
    pt=ak.to_numpy(a.tp_pt[i]); eta=ak.to_numpy(a.tp_eta[i]); phi=ak.to_numpy(a.tp_phi[i])
    vx=ak.to_numpy(a.tp_vx[i]); vy=ak.to_numpy(a.tp_vy[i])
    m=(pt>3)&(np.abs(eta)<2.4)&(np.hypot(vx,vy)<1)
    return pt[m],eta[m],phi[m]
def is_real(a,i,e,p,r):
    pt=ak.to_numpy(a.tp_pt[i]); m=pt>2
    if np.any(dR(e,p,ak.to_numpy(a.tp_eta[i])[m],ak.to_numpy(a.tp_phi[i])[m])<r): return True
    pp=ak.to_numpy(a.pumu_pt[i]); bx=ak.to_numpy(a.pumu_bx[i]); m=(pp>2)&(bx==0)
    return bool(np.any(dR(e,p,ak.to_numpy(a.pumu_eta[i])[m],ak.to_numpy(a.pumu_phi[i])[m])<r))
def l1cond(a,i): return bool(np.any(ak.to_numpy(a.l1tkfix_pt[i])>=3.5))
def has_l1sa(a,i,e,p):
    return bool(np.any(dR(e,p,ak.to_numpy(a.l1sa_eta[i]),ak.to_numpy(a.l1sa_phi[i]))<0.6))
def disp_objs(a,i,cands,thr=3):
    o=[]
    if cands is None: return o
    for r in cands:
        if r[5]==1 and r[4]>thr and has_l1sa(a,i,r[2],r[3]): o.append((r[2],r[3],r[4],4,0.3))
    return o

PB=[(3,4),(4,5),(5,10),(10,1e9)]
def pbin(x):
    for j,(lo,hi) in enumerate(PB):
        if lo<=x<hi: return j
    return -1  # below 3
SETS=['release','L1','all','L1&cond','all&cond']
def rel_objs(rel): return [] if rel is None else [(r[2],r[3],r[4],5,0.05) for r in rel]

P('==== P1 ====')
JA={}  # J results
for s in ['BsToMuMu','ZMM','MinBias']:
    a,keys,ev=NT[s]
    z=np.load(D+f'prompt_{s}.npz'); zd=np.load(D+f'displaced_{s}.npz')
    for nm in ['l1muons','tracks','release']: check_keys(nm,z[nm],ev)
    check_keys('cand',zd['cand'],ev)
    kinds=collections.Counter(z['l1muons'][:,6].astype(int)); P(f'[{s}] l1muons kinds {dict(kinds)}; kind2 chi2 nan share',
        np.mean(np.isnan(z['l1muons'][z['l1muons'][:,6]==2][:,5])) if kinds[2] else 'n/a',
        '; kind0/1 chi2 nan', int(np.sum(np.isnan(z['l1muons'][z['l1muons'][:,6]!=2][:,5]))))
    # kind 0/1 track pt match check
    G1_,GT,GR,GD=group(z['l1muons']),group(z['tracks']),group(z['release']),group(zd['cand'])
    nomatch=0
    for k,l in G1_.items():
        t=GT.get(k); tp=set(np.float32(t[:,4]).tolist()) if t is not None else set()
        for r in l:
            if r[6]!=2 and np.float32(r[4]) not in tp: nomatch+=1
    P(f'[{s}] kind 0/1 L1 muons with no track of same float32 pt in the event: {nomatch}')
    dupl=collections.Counter(tuple(r) for r in z['tracks']); P(f'[{s}] exact duplicate track rows: {sum(v-1 for v in dupl.values() if v>1)}')
    oddk=[k for k in ev if k[1]%2==1]
    if s!='MinBias':
        Nt=np.zeros((5,5),int); Nf=np.zeros((5,5),int)  # [set][bin(4)=all]
        NJ={'A':0,'B':0,'N':0}; JD=[]
        alt_diff=0
        for k in oddk:
            i=ev[k]; pt,eta,phi=true_prompt(a,i)
            if len(pt)==0: continue
            o=prompt_objects(G1_.get(k),GT.get(k)); o2=prompt_objects(G1_.get(k),GT.get(k),True)
            if len(o['all'])!=len(o2['all']): alt_diff+=1
            cond=l1cond(a,i); rel=rel_objs(GR.get(k))
            dsp=disp_objs(a,i,GD.get(k))
            dA=[d for d in dsp if not found(d[0],d[1],o['all'],0.3)]
            dB=[d for d in dsp if not found(d[0],d[1],o['trk'],0.3)]
            A=o['all']+dA; B=o['trk']+dB
            for j in range(len(pt)):
                b=pbin(pt[j]); f=[found(eta[j],phi[j],rel),found(eta[j],phi[j],o['L1']),found(eta[j],phi[j],o['all'])]
                f+= [f[1] and cond, f[2] and cond]
                for si in range(5):
                    Nt[si,b]+=1; Nt[si,4]+=1; Nf[si,b]+=f[si]; Nf[si,4]+=f[si]
                fa=found(eta[j],phi[j],A); fb=found(eta[j],phi[j],B)
                NJ['N']+=1; NJ['A']+=fa; NJ['B']+=fb
                if fa!=fb: JD.append((k,round(float(pt[j]),2),round(float(eta[j]),3),round(float(phi[j]),3),'A only' if fa else 'B only'))
        P(f'\n[{s}] odd events {len(oddk)}; events where reading "not a kind 0/1 of all l1muons (before chi2 cut)" changes the all-muons list: {alt_diff}')
        lab=['3-4','4-5','5-10','>10','all']
        bins=range(5) if s=='BsToMuMu' else [4]
        for si,sn in enumerate(SETS):
            P(f'  {sn:9s} '+' | '.join(f'{lab[b]}: {Nf[si,b]}/{Nt[si,b]} = {binom(Nf[si,b],Nt[si,b])}' for b in bins))
        JA[s]=(NJ,JD)
    else:
        NF=np.zeros((5,5),int); FJ={'A':0,'B':0}; FD=[]
        for k in oddk:
            i=ev[k]; o=prompt_objects(G1_.get(k),GT.get(k)); cond=l1cond(a,i); rel=rel_objs(GR.get(k))
            lists=[rel,o['L1'],o['all'],o['L1'] if cond else [],o['all'] if cond else []]
            for si,L in enumerate(lists):
                for (e,p,ptx,kd,r) in L:
                    if not is_real(a,i,e,p,r):
                        b=pbin(ptx); NF[si,b if b>=0 else 4]+=0
                        NF[si,b]+=1 if b>=0 else 0
                        NF[si,4]+=1
                        if b<0: NF_under[si]+=1
            dsp=disp_objs(a,i,GD.get(k))
            dA=[d for d in dsp if not found(d[0],d[1],o['all'],0.3)]
            dB=[d for d in dsp if not found(d[0],d[1],o['trk'],0.3)]
            for tag,L in [('A',o['all']+dA),('B',o['trk']+dB)]:
                for (e,p,ptx,kd,r) in L:
                    if not is_real(a,i,e,p,r):
                        FJ[tag]+=1; FD.append((tag,k,kd,round(float(ptx),2)))
        JA[s]=(FJ,FD,len(oddk))
    if s=='MinBias': pass
P1MB=None
