# Blind recompute, grey2 check, 2026-12-19. Own code from DEFINITIONS.md.
import numpy as np, pandas as pd, uproot, awkward as ak
D='/ceph/users/yagil/muhlt/check-final-2026-12-17/'
I='/ceph/users/yagil/muhlt/check-id-iso-2026-12-18/'
lines=[l.split() for l in open(D+'files.txt') if l.strip()]
def dphi(a,b):
    d=np.mod(a-b+np.pi,2*np.pi)-np.pi
    d=np.where(d==-np.pi,np.pi,d); return d
def dR(e1,p1,e2,p2): return np.hypot(e1-e2,dphi(p1,p2))
def berr(k,n):
    if n==0: return 'n/a'
    p=k/n; return f"{k} / {n} = {100*p:.1f} +- {100*np.sqrt(p*(1-p)/n):.1f} %"
def read(sample):
    ev=[]
    for s,p in lines:
        if s!=sample: continue
        t=uproot.open(p)['probe/t']
        br=['run','lumi','evt','l1sa_eta','l1sa_phi']+(['tp_pt','tp_eta','tp_phi','tp_vx','tp_vy'] if sample=='gun' else [])
        a=t.arrays(br)
        for i in range(len(a)):
            ev.append({k:(a[k][i].to_numpy() if k.startswith(('l1sa','tp')) else int(a[k][i])) for k in br})
    return ev
# ---------- Part A
print('==== Part A')
mb=read('MinBias')
keys=[(e['lumi'],e['evt']) for e in mb]
print('MinBias events',len(mb),'unique (lumi,evt)',len(set(keys)),'runs',set(e['run'] for e in mb))
l1={(e['lumi'],e['evt']):e for e in mb}
c=np.load(D+'displaced_MinBias.npz')['cand_both_halves']
ck=set(zip(c[:,0].astype(int),c[:,1].astype(int)))
print('cand rows',len(c),'cand events',len(ck),'cand events not in ntuples',len(ck-set(keys)))
print('kpt==0 rows',(c[:,4]==0).sum(),'ok values',np.unique(c[:,5]))
for thr in (20,10):
    e1=set(); e2=set()
    for r in c:
        if r[5]==1 and r[4]>thr:
            k=(int(r[0]),int(r[1])); e1.add(k)
            ev=l1.get(k)
            if ev is not None and len(ev['l1sa_eta']) and (dR(r[2],r[3],ev['l1sa_eta'],ev['l1sa_phi'])<0.6).any(): e2.add(k)
    N=len(mb)
    print(f'kpt>{thr}: QA1 events {berr(len(e1),N)}  QA2 events {berr(len(e2),N)}  QA2/QA1 {berr(len(e2),len(e1))}')
# ---------- Part B
print('==== Part B')
gun=read('gun')
gk=[(e['lumi'],e['evt']) for e in gun]
print('gun events',len(gun),'unique',len(set(gk)),'odd',sum(1 for e in gun if e['evt']%2==1))
z=np.load(D+'gun.npz'); dis=z['displaced']; off=z['offline']
from collections import defaultdict
dg=defaultdict(list); og=defaultdict(list)
for r in dis: dg[(int(r[0]),int(r[1]))].append(r)
for r in off: og[(int(r[0]),int(r[1]))].append(r)
print('displaced rows',len(dis),'offline rows',len(off),'offline kinds',np.unique(off[:,2],return_counts=True))
rows=[]
for e in gun:
    if e['evt']%2!=1: continue
    k=(e['lumi'],e['evt'])
    C=np.array(dg.get(k,[])).reshape(-1,9); O=np.array(og.get(k,[])).reshape(-1,11)
    for j in range(len(e['tp_pt'])):
        pt,eta,phi=e['tp_pt'][j],e['tp_eta'][j],e['tp_phi'][j]
        if not (pt>10 and abs(eta)<2.4 and np.hypot(e['tp_vx'][j],e['tp_vy'][j])<50): continue
        rec=dict(lumi=k[0],evt=k[1],pt=pt,eta=eta,aeta=abs(eta))
        sel=np.zeros(len(C),bool)
        if len(C):
            sel=(dR(eta,phi,C[:,2],C[:,3])<1.0)&(C[:,5]==1)&(C[:,4]>3)
            if len(e['l1sa_eta']):
                hasl1=np.array([(dR(cc[2],cc[3],e['l1sa_eta'],e['l1sa_phi'])<0.6).any() for cc in C])
            else: hasl1=np.zeros(len(C),bool)
            sel&=hasl1
        S=C[sel]
        rec['ours']=len(S)>0
        if len(S):
            rec['sa']=S[:,4].max()
            T=S[S[:,6]>0]
            rec['trk']=len(T)>0
            if len(T):
                o=np.lexsort((T[:,8],-T[:,7])); rec['tpt']=T[o[0],6]
                rec['tif']=rec['tpt']
            else: rec['tif']=rec['sa']
        if len(O):
            m=dR(eta,phi,O[:,4],O[:,5])<1.0
            Osa=O[m&(O[:,2]==2)]
            Otk=O[m&np.isin(O[:,2],[0,1])&((O[:,8]==1)|(O[:,9]==1))&(O[:,3]>3)]
        else: Osa=Otk=np.zeros((0,11))
        rec['off']=len(Osa)+len(Otk)>0
        if len(Otk): rec['opt']=Otk[:,3].max()
        elif len(Osa): rec['opt']=Osa[:,3].max()
        rows.append(rec)
T=pd.DataFrame(rows); T.to_csv('/ceph/users/yagil/muhlt/blind-2026-12-19-grey2/partB_truemuons.csv',index=False)
print('QB2 true muons',len(T),' found by ours',berr(int(T.ours.sum()),len(T)),' found by offline',berr(int(T.off.sum()),len(T)),' both',int((T.ours&T.off).sum()))
U=T[T.ours&T.off]
def spread(r):
    p84,p16=np.percentile(r,[84,16]); return 100*(p84-p16)/2
def boot(r,n=1000,seed=1):
    rng=np.random.default_rng(seed); return np.std([spread(rng.choice(r,len(r))) for _ in range(n)])
for name,m in [('barrel',U.aeta<0.83),('overlap',(U.aeta>=0.83)&(U.aeta<1.24)),('endcap',U.aeta>=1.24),('all',U.aeta>=0)]:
    V=U[m]; n=len(V)
    out=f'{name:8s} N {n:4d}  has track {berr(int(V.trk.sum()),n)}'
    for c_ in ['sa','tif','opt']:
        r=(V[c_]/V.pt).to_numpy(); out+=f'  {c_} {spread(r):.1f}+-{boot(r):.1f}%'
    print(out)
# ---------- Part C
print('==== Part C')
iso=pd.read_csv(I+'iso_odd.csv'); idc=pd.read_csv(I+'id_cands.csv')
idc=idc[idc.parity==1].copy()
def lab(r):
    s,c=r['sample'],r['class']
    if s in('WToMuNu','ZMM') and c=='prompt': return 'W/Z'
    if s=='TTbar' and c=='W': return 'ttbar W'
    if s=='TTbar' and c=='b': return 'ttbar b'
    if s=='TTbar' and c=='c':
        return None if (abs(int(r['tp_motherId']))%1000)//10==44 else 'ttbar c'
    if c in('pileup','fake') and s in('TTbar','MinBias'):
        k='pileup muons' if abs(r['trk_any_pdg'])==13 else 'fakes'
        return ('ttbar ' if s=='TTbar' else 'MinBias ')+k
    if s=='BsToMuMu' and c=='bdecay': return 'BsToMuMu b decay'
    return None
iso['L']=iso.apply(lab,axis=1)
print('excluded rows by sample/class',iso[iso.L.isna()].groupby(['sample','class']).size().to_dict())
iso['k']=iso.pt.round(4); idc['k']=idc.pt.round(4)
print('dup keys iso',iso.duplicated(['sample','file','evt','k']).sum(),'dup keys id odd',idc.duplicated(['sample','file','evt','k']).sum())
J=iso[iso.L.notna()].merge(idc[['sample','file','evt','k','sdxy_bs']],on=['sample','file','evt','k'],how='left',indicator=True)
order=['W/Z','ttbar W','ttbar b','ttbar c','ttbar fakes','MinBias fakes','ttbar pileup muons','MinBias pileup muons','BsToMuMu b decay']
for L in order:
    A=J[J.L==L]; n0=len(A); B=A[A._merge=='both']; n=len(B)
    iso_ok=B.reliso_dz005<0.25; ip_ok=B.sdxy_bs<3
    print(f'{L:22s} iso rows {n0:5d} joined {n:5d} sdxy NaN {int(B.sdxy_bs.isna().sum())} | iso<0.25 {berr(int(iso_ok.sum()),n)} | sdxy<3 {berr(int(ip_ok.sum()),n)} | both {berr(int((iso_ok&ip_ok).sum()),n)} | iso NaN {int(B.reliso_dz005.isna().sum())}')
