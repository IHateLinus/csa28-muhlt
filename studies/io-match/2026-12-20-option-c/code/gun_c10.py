"""Option C above 10 GeV (A. Yagil 20 Dec about 10:25 PT, "yes to the >10GeV", "careful w track pT it can differ a little.."). Copy of gun_c.py.
Modes: C = gun_c.py. C10 = the tracker track required at |eta| >= 1.5 only when Kalman pT > 10, no cut on the track pT (only Kalman pT > 3).
C10t = C10 and the pT used (track when found) also > 3. Columns per mode: L1 found, pT, no L1 found, pT.
Option C rerun of the displaced numbers of DESIGN.md (A. Yagil 19 Dec, read 14:23 PT, "c"; rerun 20 Dec ~10:08 PT, "rerun"). NOT CHECKED.
Same inputs and true-muon selection as gun.py and count2.py of 2026-12-17-displaced-track, decided per candidate:
  candidate = displaced standalone (three stations in step 2), Kalman fit ok, Kalman pT > 3 (the track search starts only from it).
  OPTION C: pT = pT of its tracker track when found, else Kalman pT. At |eta| >= 1.5 (candidate eta) a tracker track is required. pT > 3.
Gun (no pileup, odd, true pT > 3, |eta| < 2.4, start < 50 cm): found = a candidate passing within 1.0, with an L1 standalone muon within 0.6 (L1 column) or any (no L1 column).
  Before option C, the same code with no C reproduces the DESIGN.md table (check printed).
Spread: true pT > 10, muons found by ours with L1 and by offline, pT over true, half the 16-84% width (as count2.py), ours pT of the chosen candidate
  (the one with the best track, most hits then lowest chi2/ndof, else the highest Kalman pT).
MinBias (PU200, 5500 events, sel.npz of mbev.py): events with a displaced muon with L1 within 0.6 above 3, 5, 10, 20 GeV.
usage: gun_c10.py > ../out/gun_c10.log"""
import os,sys,glob,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); M=H+'/../../2026-12-17-displaced-track/'
sys.path.insert(0,M+'code'); from gun import tracks
W='/ceph/users/yagil/muhlt/kfseg-v1/runs/gun50/'; G='/ceph/users/yagil/muhlt/displaced-track-v1/gun/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
OF=np.load(M+'../2026-12-17-offline-with-inout/out/offline-displaced.npz')['T']; bo={}
for x,r in enumerate(OF): bo.setdefault((int(r[0]),int(r[1])),[]).append(x)
R=[]   # true pt, eta, dxy, then for (old L1, old noL1, C L1, C noL1): found, pT ; offline pT
for p in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')):
    nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}{nm}.npz')['T']; N={tuple(int(v) for v in l.split()[:3]):int(l.split()[4]) for l in open(f'{W}{nm}-slots.txt')}
    K={tuple(int(v) for v in r[:3]):1/max(abs(r[4]),1e-4) for r in np.loadtxt(f'{G}{nm}-kf.txt') if r[3]==0}; TR=tracks(f'{G}{nm}-tracks.txt'); by={}
    for r in T:
        k=tuple(int(v) for v in r[:3])
        if k in K and (r[3]==1 or N.get(k,0)>=3): by.setdefault(k[:2],[]).append((k,r[4],r[5]))
    a=uproot.open(p)['probe/t'].arrays('evt lumi l1sa_eta l1sa_phi tp_pt tp_eta tp_phi tp_vx tp_vy'.split())
    for e in np.where(np.asarray(a.evt)%2==1)[0]:
        ky=(int(a.lumi[e]),int(a.evt[e])); l=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]; o=OF[bo.get(ky,[])].reshape(-1,OF.shape[1])
        for q,et,ph,x,y in zip(*[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','vx','vy')]):
            if not(q>3 and abs(et)<2.4 and np.hypot(x,y)<50): continue
            c=[(k,E,len(l)>0 and np.hypot(l[:,0]-E,wrap(l[:,1]-P)).min()<.6) for k,E,P in by.get(ky,[]) if np.hypot(E-et,wrap(P-ph))<1]
            def pick(cs,mode):
                pu=lambda z:TR[z[0]][3] if z[0] in TR else K[z[0]]
                if mode=='C': cs=[z for z in cs if K[z[0]]>3 and (z[0] in TR or abs(z[1])<1.5) and pu(z)>3]
                if mode in('C10','C10t'): cs=[z for z in cs if K[z[0]]>3 and (z[0] in TR or abs(z[1])<1.5 or K[z[0]]<=10)]
                if mode=='C10t': cs=[z for z in cs if pu(z)>3]
                if not cs: return 0,0.
                t=[z for z in cs if z[0] in TR]
                if t: b=max(t,key=lambda z:(TR[z[0]][11],-TR[z[0]][9]/max(TR[z[0]][10],1))); return 1,(TR[b[0]][3] if mode!='old' else max(K[z[0]] for z in cs))
                return 1,max(K[z[0]] for z in cs)
            row=[q,et,abs(-x*np.sin(ph)+y*np.cos(ph))]
            for mode in ('old','C','C10','C10t'):
                for L in (1,0): row+=list(pick([z for z in c if z[2] or not L],mode))
            nr=np.hypot(o[:,4]-et,wrap(o[:,5]-ph))<1; os_=o[nr&(o[:,2]==2),3]; ot=o[nr&(o[:,2]<2)&((o[:,8]>0)|(o[:,9]>0))&(o[:,3]>3),3]
            row+=[max(ot,default=0) or max(os_,default=0)]; R.append(row)
R=np.array(R); np.savez_compressed(H+'/../out/gun_c10.npz',R=R)
cols={'L1 old':3,'L1 C':7,'L1 C10':11,'L1 C10t':15,'no L1 old':5,'no L1 C':9,'no L1 C10':13,'no L1 C10t':17}
print('Displaced gun, odd, true pT > 3, start < 50 cm. Found / N, %. old = as DESIGN.md (no Kalman pT cut, no C), C = option C.')
for lo,hi in ((0,5),(5,20),(20,50),(0,50)):
    h=(R[:,2]>=lo)&(R[:,2]<hi); n=int(h.sum()); print(f'  dxy {lo}-{hi} cm N {n}'+''.join(f' | {k} {int((R[h,v]>0).sum())} {100*(R[h,v]>0).mean():.1f}' for k,v in cols.items()))
for nm,lo,hi in (('barrel',0,.83),('overlap',.83,1.24),('endcap',1.24,1.5),('|eta| >= 1.5',1.5,9)):
    h=(abs(R[:,1])>=lo)&(abs(R[:,1])<hi); print(f'  true {nm} N {int(h.sum())}'+''.join(f' | {k} {int((R[h,v]>0).sum())}' for k,v in cols.items()))
sp=lambda v:'n %d median %.3f spread %.3f'%(len(v),np.median(v),np.diff(np.percentile(v,[16,84]))[0]/2)
h=(R[:,0]>10)&(R[:,11]>0)&(R[:,19]>0); print('\ntrue pT > 10, found by ours with L1 under C10 and by offline, pT over true')
print('  ours C10 |',sp(R[h,12]/R[h,0])); print('  offline |',sp(R[h,19]/R[h,0]))
# MinBias
O='/ceph/users/yagil/muhlt/displaced-track-v1/mb/'; S=np.load(O+'sel.npz')['R']; TR={}
for i in range(5): TR.update(tracks(f'{O}mb{i}-tracks.txt'))
k=[tuple(int(v) for v in r[:3]) for r in S]; t=np.array([TR[x][3] if x in TR else 0 for x in k]); L=S[:,6]<.6; pt2=np.where(t>0,t,S[:,3]); C=L&~((abs(S[:,4])>=1.5)&(t==0))&(pt2>3); C10=L&~((abs(S[:,4])>=1.5)&(t==0)&(S[:,3]>10)); C10t=C10&(pt2>3)
n=lambda m:len({x[:2] for x,y in zip(k,m) if y})
print('\nMinBias PU200, 5500 events, with L1. Events above 3, 5, 10, 20 GeV. old (Kalman pT, as DESIGN.md) | C | C10 | C10t')
print(' ',[n(L&(S[:,3]>c)) for c in (3,5,10,20)],'|',[n(C&(pt2>c)) for c in (3,5,10,20)],'|',[n(C10&(pt2>c)) for c in (3,5,10,20)],'|',[n(C10t&(pt2>c)) for c in (3,5,10,20)])
print('END ok')
