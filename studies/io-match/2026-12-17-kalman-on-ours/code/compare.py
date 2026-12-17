"""Same candidates, same segments, two fits. NOT CHECKED. usage: compare.py <gun50|prompt>
True muon, cone, pT given to a muon and regions as in 2026-12-16-displaced-kf/code/count.py (tp_pt > 2, |eta| < 2.4, start r < 50 cm or < 1 cm, dR 0.5, highest pT in the cone, q/pT of the nearest).
ours = our fit of all stations. KF = Kalman fit of the release on the hits of the same segments: slots = one segment per station as in ours, all = all segments of the candidate, 1 or 3 passes. start0 = from our fit, start20 = +20 GeV for every candidate. err0.2 = start error of q/pT 0.2 /GeV in every pass, else 100% in the first pass and x 100 after. Position of the candidate = ours for every fit, so the fits differ only in q/pT. A failed Kalman fit counts as no muon.
offline = displacedStandAloneMuons as produced (own seeds and pattern recognition, RPC and GEM hits as configured).  Odd events, the half where nothing of ours was set. Even events printed for the choice of passes."""
import sys,os,glob; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-displaced-kf/code')
import uproot,csv; from allfit import *
H=os.path.dirname(os.path.abspath(__file__)); sm=sys.argv[1]; W=f'/ceph/users/yagil/muhlt/kfseg-v1/runs/{sm}'; G={'gun50':'/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root','prompt':'/ceph/users/yagil/muhlt/prompt-gun-2to40/pt*/probe.root'}[sm]; rmax={'gun50':50,'prompt':1}[sm]
KF=['slots-kf1','slots-kf3','all-kf3','slots-kf1-start0-err0.2','slots-kf3-start0-err0.2','slots-kf3-start20-err0.2']; NM=['ours']+['KF '+x for x in KF]+['offline']
def kf(x):
    R=np.loadtxt(f'{W}/v2/{x}.txt'); print(x,'candidates',len(R),'status ok, few hits, failed, no beam line',np.bincount(R[:,3].astype(int),minlength=4)); return {(int(r[0]),int(r[1]),int(r[2])):(r[4] if r[3]==0 else np.nan) for r in R}
Q=[kf(x) for x in KF]; O=np.load(H+'/../../2026-12-16-displaced-kf/out/offline-%s.npz'%('displaced' if sm=='gun50' else 'prompt'))['T']; O=O[O[:,2]==2]; rows=[]
for p in sorted(glob.glob(G)):
    T_=np.load(f'{W}/{os.path.basename(os.path.dirname(p))}.npz')['T']; a=uproot.open(p)['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_q tp_vx tp_vy'.split()); K=np.array([[q.get((int(r[0]),int(r[1]),int(r[2])),np.nan) for q in Q] for r in T_]); E=np.c_[T_[:,4:6],T_[:,8],K]
    by={}; bo={}
    for x,r in enumerate(T_): by.setdefault((int(r[0]),int(r[1])),[]).append(x)
    for x,r in enumerate(O): bo.setdefault((int(r[0]),int(r[1])),[]).append(x)
    for e in range(len(a)):
        key=(int(a.lumi[e]),int(a.evt[e])); c=E[by.get(key,[])]; o=O[bo.get(key,[])]; t=[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','q','vx','vy')]
        for u in np.where((t[0]>2)&(np.abs(t[1])<2.4)&(np.hypot(t[4],t[5])<rmax))[0]:
            r=[t[0][u],t[1][u],t[3][u],abs(-t[4][u]*np.sin(t[2][u])+t[5][u]*np.cos(t[2][u])),key[1]%2]; d=np.hypot(c[:,0]-t[1][u],m.wrap(c[:,1]-t[2][u])) if len(c) else np.zeros(0)
            for w in range(1+len(KF)):
                h=(d<.5)&np.isfinite(c[:,2+w]) if len(c) else np.zeros(0,bool); r+=[1/max(np.abs(c[h,2+w]).min(),1e-4),c[h,2+w][d[h].argmin()]] if h.any() else [0,0]
            d=np.hypot(o[:,4]-t[1][u],m.wrap(o[:,5]-t[2][u])) if len(o) else np.zeros(0); h=d<.5; k=o[:,6]/o[:,3] if len(o) else d; r+=[o[h,3].max(),k[h][d[h].argmin()]] if h.any() else [0,0]; rows.append(r)
R=np.array(rows); np.savez_compressed(f'{H}/../out/compare-{sm}.npz',R=R,names=NM); rg=reg(R[:,1]); w=csv.writer(open(f'{H}/../out/compare-{sm}.csv','w')); hd=['half','what','region','dxy','pT','muons']+NM; w.writerow(hd); print(' | '.join(hd)); DB=[(0,99)] if sm=='prompt' else [(0,5),(5,20),(20,50)]
PB=[(10,20),(20,30),(30,40)] if sm=='prompt' else [(10,20),(20,30),(30,100)]
for par in(1,0):
    for g in(-1,0,1,2):
        for dl,dh in DB:
            for lo,hi in PB:
                b=(R[:,4]==par)&((rg==g)|(g<0))&(R[:,3]>=dl)&(R[:,3]<dh)&(R[:,0]>=lo)&(R[:,0]<hi); V=R[b]
                if len(V)<20: continue
                base=[['even','odd'][par],None,['all','barrel','overlap','endcap'][g+1],f'{dl}-{dh}',f'{lo}-{hi}',len(V)]
                for wh in('found','above 10','above 20','median','half width','right charge'):
                    z=[]
                    for q in range(len(NM)):
                        pt=V[:,5+2*q]; v=(V[:,6+2*q]*V[:,2]*V[:,0])[pt>0]; z.append({'found':int((pt>0).sum()),'above 10':int((pt>10).sum()),'above 20':int((pt>20).sum())}.get(wh,'%.2f'%(np.median(v) if wh=='median' else np.diff(np.percentile(v,[16,84]))[0]/2 if wh=='half width' else (v>0).mean()) if len(v) else '-'))
                    base[1]=wh; w.writerow(base+z)
                    if wh!='above 10' and (par or g>=0): print(*(base+z),sep=' | ')
