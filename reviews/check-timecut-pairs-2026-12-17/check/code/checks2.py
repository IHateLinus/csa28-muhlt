"""times of matched segments, B ceiling, alternative readings"""
import stage1_match as S1, uproot, sys
from lib2 import *
import stage2_counts as C2
EV=C2.EV; Z=C2.Z
print('\n===== checks2')
src={}
for l in open(W+'inputs/files.txt'): s,f=l.split(); src.setdefault(s,[]).append(f)
E={(s,)+e['key']:e for s in SAMP for e in EV[s]}
res={}; 
for s in SAMP:
    for f in src[s]:
        ar=uproot.open(f)['probe/t'].arrays(['run','lumi','evt']+S1.TK+S1.MS,library='np')
        for i in range(len(ar['evt'])):
            e=E[s,int(ar['run'][i]),int(ar['lumi'][i]),int(ar['evt'][i])]
            g=lambda ks:{k:np.asarray(ar[k][i],dtype=np.int64 if k=='ms_id' else np.float64) for k in ks}
            t=g(S1.TK); k=t['trk_pt']>3; t={a:b[k] for a,b in t.items()}; r=S1.fast(t,g(S1.MS),True)
            if not isinstance(r,tuple): continue
            good,st,tm,val,late,csc=r
            x=e['trk']; tr=truemu(e) if s!='MinBias' else e['tp'][e['tp'][:,0]>2]
            if s=='MinBias': p=e['pu']; p=p[(p[:,0]>2)&(p[:,3]==0)]; tr=np.r_[tr[:,:3],p[:,:3]]
            isr=C2.near(x,tr) if len(x) else np.zeros(0,bool)
            for a,b in zip(*np.where(good)): res.setdefault((s,bool(isr[a]),'CSC' if csc[b] else 'DT'),[]).append((tm[b],val[b],late[b],st[b]))
for k,v in sorted(res.items()):
    v=np.array(v); o=v[v[:,1]==1]; print('matched segments',k,len(v),'no valid time',int((v[:,1]==0).sum()),'late',int(v[:,2].sum()),'pct 1 16 50 84 99',np.percentile(o[:,0],[1,16,50,84,99]).round(1),'by station late/all',[(int(q),int(v[v[:,3]==q,2].sum()),int((v[:,3]==q).sum())) for q in np.unique(v[:,3])])
print('--ceiling: true muons odd with any track pt>3 within 0.05, and A events empty')
for s in SAMP[:2]:
    n=k=em=n2=0
    for e in EV[s]:
        if e['odd']:
            t=truemu(e); n+=len(t); k+=C2.near(t,e['trk']).sum() if len(t) else 0; n2+=len(t)==2; em+=len(t)==2 and e['nA']==0
    print(s,k,'of',n,'; events with 2 true muons',n2,'of them without any stored A muon',em)
print('--alternatives: pairs passed, odd (pair, charge_dz, 4.5-6.5, >12)')
def tab(z):
    out={}
    for o,m in C2.OPT.items():
        out[o]=[np.array([C2.flags(C2.sigpair(e,m),z) for e in C2.SE[s,'odd']]).sum(0).tolist() for s in SAMP[:2]]+[np.array([C2.mbflags(e,m,z) for e in C2.ev_of('MinBias','odd')]).sum(0).tolist()]
    return out
for z in(0.65,Z,0.735,0.2,0.1): print('Z=%.3f'%z,tab(z))
print('--alternative Z: no L1 asked in P3')
d=[]
for s in SAMP[:2]:
    for e in C2.SE[s,'even']:
        m=e['M3'].copy(); m[:,5]=1; q=dict(e); q['M3']=m; p=C2.sigpair(q,'M3')
        if p and p[0]: d.append(p[1])
print(np.percentile(d,99.5),len(d))
print('--real muons in MinBias if truth must have r<1 cm (decays in flight dropped), odd: real strict/real')
for m in['A','M1','M1W','M2','M2W','M3','M3W','M4','M4W']:
    a=b=0
    for e in C2.ev_of('MinBias','odd'):
        x=e[m]; t=e['tp'];t=t[(t[:,0]>2)&(np.hypot(t[:,4],t[:,5])<1)];p=e['pu'];p=p[(p[:,0]>2)&(p[:,3]==0)&(p[:,4]<1)]
        a+=(C2.near(x,t)|C2.near(x,p)).sum(); b+=C2.mbreal(e,x).sum()
    print(m,a,b)
print('--MinBias odd, events after charge and dz: both real / one real / none, all passing pairs')
for o,m in C2.OPT.items():
    c=[0,0,0]; same=0; samepairs=0
    for e in C2.ev_of('MinBias','odd'):
        x=e[m]; r=C2.mbreal(e,x)
        for i in range(len(x)):
            for j in range(i):
                if (x[i][5] or x[j][5]) and x[i][3]*x[j][3]<0 and abs(x[i][4]-x[j][4])<Z: c[2-int(r[i])-int(r[j])]+=1
    print(o,c)
