"""MinBias displaced candidates that repeat at the same eta, phi in different events. A. Yagil 19 Dec 12:55 PT "check hotspots".
Candidates: ok == 1, kpt > 10, cand_both_halves of /ceph/users/yagil/muhlt/check-final-2026-12-17/displaced_MinBias.npz (39 rows, point 3 of reviews/check-grey2-2026-12-19).
Groups: candidates of different events within dR 0.05. For each pair of events in a group, count muon segments (ms_*) that are identical
(same DetId, local x, y to 1e-4) and pileup muons (pumu_*) that are identical (pt, eta, phi to 1e-4). Identical content in two events means the
same pileup collision was mixed into both. Also the segment time and the pileup muons near each candidate. usage: hot.py > ../out/hot.log"""
import numpy as np,uproot,glob,itertools
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
C=np.load('/ceph/users/yagil/muhlt/check-final-2026-12-17/displaced_MinBias.npz')['cand_both_halves']; C=C[(C[:,5]==1)&(C[:,4]>10)]
F=[l.split()[1] for l in open('/ceph/users/yagil/muhlt/check-final-2026-12-17/files.txt') if l.startswith('MinBias')]
need={(int(r[0]),int(r[1])) for r in C}; EV={}
B='lumi evt ms_id ms_x ms_y ms_time ms_st ms_det pumu_pt pumu_eta pumu_phi pumu_bx pumu_evt pumu_mother tp_pt tp_eta tp_phi'.split()
for f in F:
    t=uproot.open(f)['probe/t']; k=t.arrays(['lumi','evt'],library='np'); idx=[i for i,(a,b) in enumerate(zip(k['lumi'],k['evt'])) if (int(a),int(b)) in need]
    if not idx: continue
    a=t.arrays(B,library='np')
    for i in idx: EV[(int(a['lumi'][i]),int(a['evt'][i]))]={b:np.asarray(a[b][i]) for b in B}
print('candidates',len(C),'events found',len(EV),'of',len(need))
grp=[];used=set()
for i in range(len(C)):
    if i in used: continue
    g=[j for j in range(len(C)) if np.hypot(C[j,2]-C[i,2],wrap(C[j,3]-C[i,3]))<.05]; used|=set(g)
    if len({(int(C[j,0]),int(C[j,1])) for j in g})>1: grp.append(g)
print('groups of more than one event within dR 0.05:',len(grp),'candidates in them',sum(len(g) for g in grp))
def segs(e): return {(int(i),round(float(x),4),round(float(y),4)) for i,x,y in zip(e['ms_id'],e['ms_x'],e['ms_y'])}
def pus(e): return {(round(float(p),4),round(float(h),4),round(float(f),4)) for p,h,f in zip(e['pumu_pt'],e['pumu_eta'],e['pumu_phi'])}
for g in grp:
    print('\ngroup at eta %.3f phi %.3f'%(C[g[0],2],C[g[0],3]))
    for j in g:
        e=EV[(int(C[j,0]),int(C[j,1]))]; near=[(p,b,m) for p,h,f,b,m in zip(e['pumu_pt'],e['pumu_eta'],e['pumu_phi'],e['pumu_bx'],e['pumu_mother']) if np.hypot(h-C[j,2],wrap(f-C[j,3]))<.3]
        tpn=[p for p,h,f in zip(e['tp_pt'],e['tp_eta'],e['tp_phi']) if np.hypot(h-C[j,2],wrap(f-C[j,3]))<.3]
        print('  lumi %d evt %d kpt %.1f tpt %.1f | segments %d | pileup muons within 0.3 (pt,bx,mother) %s | tp within 0.3 %s'%(C[j,0],C[j,1],C[j,4],C[j,6],len(e['ms_id']),[(round(float(p),1),int(b),int(m)) for p,b,m in near],[round(float(p),1) for p in tpn]))
    for a,b in itertools.combinations(sorted({(int(C[j,0]),int(C[j,1])) for j in g}),2):
        sa,sb=segs(EV[a]),segs(EV[b]); pa,pb=pus(EV[a]),pus(EV[b])
        print('  pair %s %s: identical segments %d of %d and %d, identical pileup muons %d of %d and %d'%(a,b,len(sa&sb),len(sa),len(sb),len(pa&pb),len(pa),len(pb)))
# control: random pairs of candidate events not in a group
rng=np.random.default_rng(1); keys=sorted(EV); c=[]
for _ in range(30):
    a,b=rng.choice(len(keys),2,replace=False); c.append((len(segs(EV[keys[a]])&segs(EV[keys[b]])),len(pus(EV[keys[a]])&pus(EV[keys[b]]))))
c=np.array(c); print('\ncontrol, 30 random pairs of these events. identical segments median',np.median(c[:,0]),'max',c[:,0].max(),'| identical pileup muons median',np.median(c[:,1]),'max',c[:,1].max())
n0=0
for r in C:
    e=EV[(int(r[0]),int(r[1]))]; d=np.hypot(e['pumu_eta']-r[2],wrap(e['pumu_phi']-r[3])); m=(d<.3)&(e['pumu_bx']==0)&(e['pumu_pt']>1)
    n0+=m.any()
print('all 39 candidates: with an in-time (bx 0) pileup muon above 1 GeV within 0.3:',n0)
print('END ok')
