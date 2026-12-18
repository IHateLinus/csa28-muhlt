"""Inputs of the blind check of the final muon design, 17 Dec 2026. usage: make_inputs.py <outdir>    odd events only
Everything the checker needs that cannot be redone from the ntuples in 30 minutes: segment station counts, standalone candidates and their track search, Kalman pT, tracker tracks of displaced candidates, offline muons. No count of mine is written."""
import sys,os,glob,shutil; o=sys.argv[1]; os.makedirs(o,exist_ok=True); M='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/'; sys.argv=['x']; sys.path.insert(0,M+'2026-12-17-prompt-no-l1/code')
from nol1 import *; import importlib.util as iu
def mod(n,p): s=iu.spec_from_file_location(n,p); x=iu.module_from_spec(s); s.loader.exec_module(x); return x
dm=mod('dm',M+'2026-12-16-dimuon-one-l1/code/dimuon.py'); fl=open(o+'/files.txt','w'); P_={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}
# prompt samples
for l in('BsToMuMu','ZMM','MinBias'):
    par=1; R=MU[f'{l}_{par}']; T=[];off=0;ids=[];REL=[]
    for q in sorted(glob.glob(f'{D}{l}__{par}__*.npz')):
        p=P_[os.path.basename(q)[:-4].split('__')[2]]; fl.write(f'{l} {p}\n'); _,_,k,t,_=one((l,p,par)); t=t.copy(); t[:,0]+=off; off+=k; T.append(t); a=uproot.open(p)['probe/t'].arrays(['run','lumi','evt'],cut=f'evt%2=={par}')
        ids+=list(zip(np.asarray(a.lumi).tolist(),np.asarray(a.evt).tolist())); r=dm.release(p.replace(p.split('/muhlt/')[1].split('/')[0],'release-fixed-l1-v1/prod'))
        REL+=[(int(a.lumi[i]),int(a.evt[i]),*x) for i in range(len(a)) for x in r[int(a.run[i]),int(a.lumi[i]),int(a.evt[i])]]
    T=np.concatenate(T); ID=np.array(ids); E=lambda v:ID[v[:,0].astype(int)]
    TR=np.c_[E(T),T[:,1:8]]                     # lumi evt eta phi pt q dz chi2ndof stations
    LM=np.c_[E(R),R[:,1:5],R[:,7]]              # lumi evt eta phi pt chi2ndof kind, all L1 muons before the chi2 cut and cleaning
    np.savez_compressed(f'{o}/prompt_{l}.npz',tracks=TR,l1muons=LM,release=np.array(REL,float))
    if l!='MinBias':
        z=np.load(f'/ceph/users/yagil/muhlt/combined-v1/sig/{l}.npz')['T']; K={};Ns={}
        for i in range(4):
            for r in np.loadtxt(f'/ceph/users/yagil/muhlt/combined-v1/sig/{l}-{i}-kf1.txt',ndmin=2): K[tuple(int(v) for v in r[:3])]=1/max(abs(r[4]),1e-4) if r[3]==0 else 0.
            for x in open(f'/ceph/users/yagil/muhlt/combined-v1/sig/{l}-{i}.txt'):
                y=x.split()
                if y: Ns[tuple(int(v) for v in y[:3])]=int(y[4])
        DC=[(r[0],r[1],r[6],r[7],K.get(tuple(int(v) for v in r[:3]),0.),int(r[4]==1 or Ns.get(tuple(int(v) for v in r[:3]),0)>=3)) for r in z if r[3]==1 and int(r[1])%2==1]
        np.savez_compressed(f'{o}/displaced_{l}.npz',cand=np.array(DC,float))
# MinBias displaced candidates, with tracker track
W='/ceph/users/yagil/muhlt/kfseg-v1/runs/minbias/'; Tm=np.load(W+'minbias.npz')['T']; K={};Ns={}
for i in range(5):
    for r in np.loadtxt(f'{W}minbias-{i}-kf1.txt'): K[tuple(int(v) for v in r[:3])]=1/max(abs(r[4]),1e-4) if r[3]==0 else 0.
    for x in open(f'{W}minbias-{i}.txt'): y=x.split(); Ns[tuple(int(v) for v in y[:3])]=int(y[4])
sys.path.insert(0,M+'2026-12-17-displaced-track/code'); from gun import tracks; TT={}
for i in range(5): TT.update(tracks(f'/ceph/users/yagil/muhlt/displaced-track-v1/mb/mb{i}-tracks.txt'))
DC=[]
for r in Tm:
    k=tuple(int(v) for v in r[:3])
    if r[3]==1: t=TT.get(k); DC.append((r[0],r[1],r[6],r[7],K.get(k,0.),int(r[4]==1 or Ns.get(k,0)>=3),t[3] if t is not None else 0,t[11] if t is not None else 0,t[9]/max(t[10],1) if t is not None else 0))
DC=np.array(DC,float); np.savez_compressed(f'{o}/displaced_MinBias.npz',cand=DC[DC[:,1]%2==1],cand_both_halves=DC)
# displaced gun
G='/ceph/users/yagil/muhlt/displaced-track-v1/gun/'; GW='/ceph/users/yagil/muhlt/kfseg-v1/runs/gun50/'; sys.path.insert(0,M+'2026-12-17-combined/code'); import importlib; sys.argv=['x','1']; gp=mod('gp',M+'2026-12-17-combined/code/gunprompt.py'); C=[];PR=[]
for x in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')):
    nm=os.path.basename(os.path.dirname(x)); fl.write(f'gun {x}\n'); T=np.load(f'{GW}{nm}.npz')['T']; Ns={tuple(int(v) for v in l.split()[:3]):int(l.split()[4]) for l in open(f'{GW}{nm}-slots.txt')}; K={tuple(int(v) for v in r[:3]):1/max(abs(r[4]),1e-4) for r in np.loadtxt(f'{G}{nm}-kf.txt') if r[3]==0}; TT=tracks(f'{G}{nm}-tracks.txt')
    for r in T:
        k=tuple(int(v) for v in r[:3]); t=TT.get(k)
        if k in K and int(r[1])%2==1: C.append((r[0],r[1],r[4],r[5],K[k],int(r[3]==1 or Ns.get(k,0)>=3),t[3] if t is not None else 0,t[11] if t is not None else 0,t[9]/max(t[10],1) if t is not None else 0))
    _,pr=gp.one(nm); PR.append(pr[:,[0,1,2,3,4,5]])
np.savez_compressed(f'{o}/gun.npz',displaced=np.array(C,float),prompt=np.concatenate(PR),offline=np.load(M+'2026-12-17-offline-with-inout/out/offline-displaced.npz')['T'])
fl.close(); print('END ok')
