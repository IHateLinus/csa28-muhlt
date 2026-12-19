# Blind recompute, Part 1 (Q1, Q2), following DEFINITIONS.md of check-grey-2026-12-19.
import pickle, numpy as np, awkward as ak, json
P='/ceph/users/yagil/muhlt/check-final-2026-12-17/'
res,nf=pickle.load(open('/ceph/users/yagil/muhlt/blind-2026-12-19-grey/ntuples.pkl','rb'))
def dphi(a,b):
    d=np.mod(a-b+np.pi,2*np.pi)-np.pi   # in [-pi,pi)
    d=np.where(d==-np.pi,np.pi,d)        # wrap to (-pi,pi]
    return d
def dR(e1,p1,e2,p2): return np.hypot(e1-e2,dphi(p1,p2))
def ekey(l,e): return (int(l),int(e))
BINS=[(3,4),(4,5),(5,10),(10,np.inf)]
diag={}
def build(s):
    d=np.load(P+f'prompt_{s}.npz'); c=np.load(P+f'displaced_{s}.npz')['cand']
    nt=res[s]
    ev={}
    lumi=np.array(nt.lumi); evt=np.array(nt.evt)
    for i in np.where(evt%2==1)[0]:
        ev[ekey(lumi[i],evt[i])]=dict(i=i,objs={k:[] for k in ('rel','l1','nol1','disp')})
    # release: obj = (eta,phi,pt,q,dz,type)
    for r in d['release']:
        ev[ekey(r[0],r[1])]['objs']['rel'].append(dict(eta=r[2],phi=r[3],pt=r[4],q=r[5],dz=r[6],l1=True,trk=True,disp=False))
    # tracks per event
    trk={}
    for t in d['tracks']: trk.setdefault(ekey(t[0],t[1]),[]).append(t)
    # L1 muons
    l1=d['l1muons']; ndup=0; nchi=0; nnomatch=0; nmulti=0; nchi_mismatch=0
    seen={}
    l1pts={}
    for r in l1:
        k=ekey(r[0],r[1]); kind=int(r[6])
        if kind==2: continue
        if not (kind==0 or kind==1): raise RuntimeError('kind')
        if not (not (r[5]>=2.04) or r[4]>200): nchi+=1; continue
        if kind==1:
            sig=(r[2],r[3],r[4])
            if sig in seen.setdefault(k,set()): ndup+=1; continue
            seen[k].add(sig)
        ts=[t for t in trk.get(k,[]) if np.float32(t[4])==np.float32(r[4])]
        if len(ts)==0: nnomatch+=1; continue   # FIXME-like: counted and reported
        if len(ts)>1: nmulti+=1
        t=ts[0]
        if not (t[7]==r[5] or (np.isnan(t[7]) and np.isnan(r[5]))): nchi_mismatch+=1
        ev[k]['objs']['l1'].append(dict(eta=r[2],phi=r[3],pt=r[4],q=t[5],dz=t[6],l1=True,trk=True,disp=False,kind=kind))
        l1pts.setdefault(k,set()).add(np.float32(r[4]))
    # raw (unselected) kind 0/1 pts for the alternative reading
    rawpts={}
    for r in l1:
        if int(r[6]) in (0,1): rawpts.setdefault(ekey(r[0],r[1]),set()).add(np.float32(r[4]))
    nalt=0
    for k,ts in trk.items():
        for t in ts:
            if not (t[8]>=2): continue
            if not (not (t[7]>=2.04) or t[4]>200): continue
            isl1=np.float32(t[4]) in l1pts.get(k,set())
            if isl1 != (np.float32(t[4]) in rawpts.get(k,set())): nalt+=1
            if isl1: continue
            ev[k]['objs']['nol1'].append(dict(eta=t[2],phi=t[3],pt=t[4],q=t[5],dz=t[6],l1=False,trk=True,disp=False))
    # displaced
    nd=dict(cand=0,ok_kpt=0,l1sa=0,final=0)
    for r in c:
        k=ekey(r[0],r[1]); nd['cand']+=1
        if not (r[5]==1 and r[4]>3): continue
        nd['ok_kpt']+=1
        i=ev[k]['i']; se=np.array(nt.l1sa_eta[i]); sp=np.array(nt.l1sa_phi[i])
        if not np.any(dR(r[2],r[3],se,sp)<0.6): continue
        nd['l1sa']+=1
        wt=ev[k]['objs']['l1']+ev[k]['objs']['nol1']
        if any(dR(r[2],r[3],o['eta'],o['phi'])<0.3 for o in wt): continue
        nd['final']+=1
        ev[k]['objs']['disp'].append(dict(eta=r[2],phi=r[3],pt=r[4],q=np.nan,dz=np.nan,l1=False,trk=False,disp=True))
    for k,e in ev.items():
        e['l35']=bool(np.any(np.array(nt.l1tkfix_pt[e['i']])>=3.5))
    diag[s]=dict(l1_failchi2=nchi,l1_kind1_dup_dropped=ndup,l1_no_track_match=nnomatch,l1_multi_track_match=nmulti,l1_chi2_differs_from_track=nchi_mismatch,
                 nol1_reading_difference=nalt,displaced=nd,
                 n_objects={t:sum(len(e['objs'][t]) for e in ev.values()) for t in ('rel','l1','nol1','disp')},
                 n_events=len(ev), n_events_l35=sum(e['l35'] for e in ev.values()))
    return ev
def objset(e,name):
    o=e['objs']
    if name in ('L35','All35') and not e['l35']: return []
    if name=='R': return o['rel']
    if name in ('L','L35'): return o['l1']+o['disp']
    if name in ('All','All35'): return o['l1']+o['nol1']+o['disp']
SETS=['R','L','All','L35','All35']
def near(o,eta,phi): return dR(o['eta'],o['phi'],eta,phi) < (0.3 if o['disp'] else 0.05)
def binof(pt):
    for j,(a,b) in enumerate(BINS):
        if a<=pt<b: return j
    return -1
out={}
for s in ['BsToMuMu','ZMM']:
    ev=build(s); nt=res[s]
    tab={S:dict(N=[0]*5,found=[0]*5) for S in SETS}
    pairs={S:dict(N=0,found=0) for S in SETS}
    ntrue_hist={}
    for k,e in ev.items():
        i=e['i']
        pt=np.array(nt.tp_pt[i]); eta=np.array(nt.tp_eta[i]); phi=np.array(nt.tp_phi[i]); q=np.array(nt.tp_q[i])
        vx=np.array(nt.tp_vx[i]); vy=np.array(nt.tp_vy[i])
        sel=np.where((pt>3)&(np.abs(eta)<2.4)&(np.hypot(vx,vy)<1))[0]
        ntrue_hist[len(sel)]=ntrue_hist.get(len(sel),0)+1
        for S in SETS:
            objs=objset(e,S)
            for j in sel:
                f=any(near(o,eta[j],phi[j]) for o in objs)
                for b in (binof(pt[j]),4):
                    if b<0: continue
                    tab[S]['N'][b]+=1; tab[S]['found'][b]+=f
        if len(sel)==2 and q[sel[0]]*q[sel[1]]<0:
            j1,j2=sel
            for S in SETS:
                pairs[S]['N']+=1
                objs=[o for o in objset(e,S) if o['trk']]
                c1=[a for a,o in enumerate(objs) if dR(o['eta'],o['phi'],eta[j1],phi[j1])<0.05]
                c2=[b for b,o in enumerate(objs) if dR(o['eta'],o['phi'],eta[j2],phi[j2])<0.05]
                ok=False
                for a in c1:
                    for b in c2:
                        if a==b: continue
                        A,B=objs[a],objs[b]
                        if A['q']*B['q']<0 and abs(A['dz']-B['dz'])<0.71 and (A['l1'] or B['l1']): ok=True
                pairs[S]['found']+=ok
    out[s]=dict(true=tab,pairs=pairs,n_true_per_event=ntrue_hist,n_events=len(ev))
# MinBias fakes
s='MinBias'; ev=build(s); nt=res[s]
fk={S:dict(fakes=[0]*6,objects=0) for S in SETS}  # bins 3-4,4-5,5-10,>10, all, below 3
for k,e in ev.items():
    i=e['i']
    tp=np.array(nt.tp_pt[i]); te=np.array(nt.tp_eta[i]); tf=np.array(nt.tp_phi[i])
    pp=np.array(nt.pumu_pt[i]); pe=np.array(nt.pumu_eta[i]); pf=np.array(nt.pumu_phi[i]); pb=np.array(nt.pumu_bx[i])
    m1=tp>2; m2=(pp>2)&(pb==0)
    re=np.concatenate([te[m1],pe[m2]]); rf=np.concatenate([tf[m1],pf[m2]])
    for S in SETS:
        for o in objset(e,S):
            fk[S]['objects']+=1
            real=np.any(dR(o['eta'],o['phi'],re,rf) < (0.3 if o['disp'] else 0.05)) if len(re) else False
            if real: continue
            b=binof(o['pt'])
            fk[S]['fakes'][4]+=1
            fk[S]['fakes'][b if b>=0 else 5]+=1
out['MinBias']=dict(n_events=len(ev),fakes=fk)
out['diag']=diag
json.dump(out,open('/ceph/users/yagil/muhlt/blind-2026-12-19-grey/part1.json','w'),indent=1,default=int)
print(json.dumps(out,indent=1,default=int))
