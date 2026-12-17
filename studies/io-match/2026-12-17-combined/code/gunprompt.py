"""What the prompt design does with displaced muons. Displaced gun, no pileup, odd events. usage: gunprompt.py <processes>
Prompt design = objects.py and cone.pick of 2026-12-17-sa-with-track on the gun ntuples. L1 tracker muon with HLT track and segments, or L1 standalone muon with the beam spot fit, then with a track or kept alone. HLT tracks without L1 (two stations) as in nol1.py. chi2 of the HLT tracks is not applied here (not stored for the gun).
Muons = gun.py of 2026-12-17-displaced-track, true pT > 3, |eta| < 2.4, start < 50 cm. A prompt muon belongs to it within 1.0 (no pileup, two muons back to back)."""
import sys,os,glob; H0=os.path.dirname(os.path.abspath(__file__)); NP=int(sys.argv[1]); sys.argv=['x','odd']; I=H0+'/../../'; sys.path.insert(0,I+'2026-12-17-sa-with-track/code'); from multiprocessing import Pool
import derive, cone as N; from derive import wrap; import objects as O; import numpy as np,uproot; from objects import m,mn,TN,BR,f,OFF,WT,reg
OUT='/ceph/users/yagil/muhlt/combined-v1/'; GUN='/ceph/users/yagil/muhlt/displaced-gun-50cm/'
def one(nm):
    p=f'{GUN}{nm}/probe.root'; os.makedirs(OUT+nm,exist_ok=True); O.one(('gun',p,1,OUT+nm)); c=dict(np.load(f'{OUT}{nm}/gun__1__probe.npz')); c['sa'],c['pair']=c['sa|free'],c['pair|free']; R=[np.c_[c['io'],np.zeros(len(c['io']))]]; s=c['sa']
    if len(s):
        ok,b=N.pick(c,'box',2); i=np.where(ok&(b>=0))[0]; t=c['pair'][b[i]]; R.append(np.c_[s[i,0],t[:,6],t[:,7],t[:,5],np.ones(len(i))]); i=np.where(ok&(b<0))[0]; R.append(np.c_[s[i][:,[0,4,5]],1/np.abs(s[i,1]),np.full(len(i),2)])
    a=uproot.open(p)['probe/t'].arrays(sorted(set(BR)|set('lumi evt'.split())),cut='evt%2==1'); n=len(a); sg=m.segments(a); dt=sg['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); okt=~good|(np.abs(tm-np.where(dt,OFF[1],OFF[0]))<WT); q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&okt[q['m']]; ns=mn.nst(mn.mask(q,k)); t=np.c_[np.repeat(np.arange(n),m.num(a.trk_pt)),f(a.trk_eta),f(a.trk_phi),f(a.trk_pt)]; h=(ns>=2)&(t[:,3]>3); R.append(np.c_[t[h],np.full(h.sum(),3)])
    R=np.concatenate(R); return nm,np.c_[np.asarray(a.lumi)[R[:,0].astype(int)],np.asarray(a.evt)[R[:,0].astype(int)],R[:,1:]]
if __name__=='__main__':
    nms=sorted(os.path.basename(x) for x in glob.glob(GUN+'pt*') if os.path.isdir(x))
    with Pool(NP) as P: Q=P.map(one,nms)
    G=np.load(I+'2026-12-17-displaced-track/out/gun.npz')['R']; X=[]
    for nm,R in Q:   # same loop order as gun.py
        by={}
        for r in R: by.setdefault((int(r[0]),int(r[1])),[]).append(r)
        a=uproot.open(f'{GUN}{nm}/probe.root')['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_vx tp_vy'.split())
        for e in np.where(np.asarray(a.evt)%2==1)[0]:
            w=np.array(by.get((int(a.lumi[e]),int(a.evt[e])),[])).reshape(-1,6)
            for q,et,ph,x,y in zip(*[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','vx','vy')]):
                if not(q>3 and abs(et)<2.4 and np.hypot(x,y)<50): continue
                v=w[np.hypot(w[:,2]-et,wrap(w[:,3]-ph))<1]; pr=v[np.argsort(v[:,5])][0] if len(v) else None; X.append((q,et,-1 if pr is None else pr[5],0 if pr is None else pr[4]))
    X=np.array(X); assert len(X)==len(G) and np.allclose(X[:,:2],G[:,:2]); np.savez_compressed(H0+'/../out/gunprompt.npz',X=X); D_=G[:,4]>0; T=G[:,5]>0; dx=G[:,2]; sp=lambda v:'median %.2f spread %.2f'%(np.median(v),np.diff(np.percentile(v,[16,84]))[0]/2) if len(v)>5 else len(v)
    K=['L1 tracker muon','L1 standalone with HLT track','L1 standalone, no track','HLT track without L1']
    for lo,hi in((0,1),(1,5),(5,20),(20,50),(0,50)):
        h=(dx>=lo)&(dx<hi); print('dxy',lo,hi,'muons',h.sum(),'| displaced path with L1',(h&D_).sum(),'| prompt path',(h&(X[:,2]>=0)).sum(),{K[k]:int((h&(X[:,2]==k)).sum()) for k in range(4)},'| both',(h&D_&(X[:,2]>=0)).sum(),'| either',(h&(D_|(X[:,2]>=0))).sum())
    for k in range(4):
        h=(X[:,2]==k)&(G[:,0]>10); print(K[k],'true pT > 10, prompt pT over true',h.sum(),sp(X[h,3]/X[h,0])); g=h&D_; print('    the same muons in the displaced path',g.sum(),sp(np.where(G[g,5]>0,G[g,5],G[g,4])/G[g,0]))
    h=X[:,2]==2; print('prompt without track: true pT 3-20, above 20 GeV by the prompt pT',(h&(X[:,0]<20)&(X[:,3]>20)).sum(),'of',(h&(X[:,0]<20)).sum(),'by the displaced pT',(h&D_&(X[:,0]<20)&(np.where(G[:,5]>0,G[:,5],G[:,4])>20)).sum()); print('true pT > 30, prompt pT below 20',(h&(X[:,0]>30)&(X[:,3]<20)).sum(),'of',(h&(X[:,0]>30)).sum(),'displaced pT below 20',(h&D_&(X[:,0]>30)&(np.where(G[:,5]>0,G[:,5],G[:,4])<20)).sum())
    print('END ok')
