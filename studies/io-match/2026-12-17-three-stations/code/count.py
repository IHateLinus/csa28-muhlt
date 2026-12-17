"""Displaced standalone with three stations asked. usage: count.py
A. Yagil, 17 Dec, "use cone of 1 for displaced, wait with timing until we settle the missing oarts. thr three stations. check performance of both prompt and displaced".
Candidates of cands.py and mb_cands.py (2026-12-17-kalman-on-ours), pT = one Kalman pass started from our fit. Stations = stations in the fit (ME1/1 and ME1 are one).
  now      2 stations in both passes        p2>=3   pass 2 needs 3 stations        all>=3  both passes need 3
  offline  displacedStandAloneMuons as produced
Guns, odd events (nothing set on them), true pT > 3 for found, |eta| < 2.4. Cone to the true muon 1.0 in the displaced gun (start < 50 cm), 0.5 in the prompt gun (start < 1 cm). pT given = highest in the cone.
L1 = the object has an L1 standalone muon of the release within 0.3.
MinBias, 5500 events, all. Events with a candidate above the cut, segments left by our tracks (and all segments in the csv). Not real = no true muon of crossing 0 above 2 GeV within 0.5 (the definition checked before). Paired errors against now."""
import sys,os,glob,csv,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); W='/ceph/users/yagil/muhlt/kfseg-v1/runs/'; IO=H+'/../../'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi; reg=lambda e:np.where(abs(e)<.83,0,np.where(abs(e)<1.24,1,2)); NM=['now','p2>=3','all>=3','offline']
def lines(p): return {(int(l[0]),int(l[1]),int(l[2])):int(l[4]) for l in (x.split() for x in open(p)) if l}
def kal(p): return {(int(r[0]),int(r[1]),int(r[2])):(1/max(abs(r[4]),1e-4) if r[3]==0 else 0.) for r in np.loadtxt(p)}
def opts(ps,ns): return [np.ones(len(ps),bool),(ps==1)|(ns>=3),ns>=3]
w=csv.writer(open(H+'/../out/count.csv','w')); w.writerow('sample what L1 region dxy pT muons'.split()+[x for n in NM for x in((n,) if n=='now' else (n,n+' diff',n+' err'))]); SAVE={}
for s,G,off,rmax,cone in(('displaced','displaced-gun-50cm','displaced',50,1.),('prompt','prompt-gun-2to40','prompt',1,.5)):
    d={'displaced':'gun50','prompt':'prompt'}[s]; K=kal(W+d+'/v2/slots-kf1.txt'); O=np.load(IO+f'2026-12-16-displaced-kf/out/offline-{off}.npz')['T']; O=O[O[:,2]==2]; rows=[]
    for p in sorted(glob.glob(f'/ceph/users/yagil/muhlt/{G}/pt*/probe.root')):
        nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}{d}/{nm}.npz')['T']; N=lines(f'{W}{d}/{nm}-slots.txt'); k3=[tuple(int(v) for v in r[:3]) for r in T]; ns=np.array([N.get(q,0) for q in k3]); pt=np.array([K.get(q,0.) for q in k3]); C=np.c_[T[:,4:6],pt]; op=opts(T[:,3],ns); a=uproot.open(p)['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_vx tp_vy l1sa_eta l1sa_phi'.split()); by={}; bo={}
        for x,r in enumerate(k3): by.setdefault(r[:2],[]).append(x)
        for x,r in enumerate(O): bo.setdefault((int(r[0]),int(r[1])),[]).append(x)
        for e in np.where(np.asarray(a.evt)%2==1)[0]:
            key=(int(a.lumi[e]),int(a.evt[e])); i=np.array(by.get(key,[]),int); o=O[bo.get(key,[])]; t=[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','vx','vy')]; l=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]; near=lambda E,F:np.array([(np.hypot(l[:,0]-x,wrap(l[:,1]-y))<.3).any() for x,y in zip(E,F)],bool)
            ob=[(C[i,0],C[i,1],C[i,2]*(op[q][i]),near(C[i,0],C[i,1])) for q in range(3)]+[(o[:,4],o[:,5],o[:,3],near(o[:,4],o[:,5]))]
            for u in np.where((t[0]>2)&(abs(t[1])<2.4)&(np.hypot(t[3],t[4])<rmax))[0]:
                r=[t[0][u],t[1][u],abs(-t[3][u]*np.sin(t[2][u])+t[4][u]*np.cos(t[2][u]))]
                for E,F,P,L in ob: h=np.hypot(E-t[1][u],wrap(F-t[2][u]))<cone; r+=[max(P[h],default=0),max(P[h&L],default=0)]
                rows.append(r)
    R=np.array(rows); SAVE[s]=R; rg=reg(R[:,1]); print('\n',s,'odd muons',len(R),'cone',cone)
    for wh,cut in(('found',0),('above 10',10),('above 20',20)):
        for L in(0,1):
            for g in(-1,0,1,2):
                for dl,dh in([(0,5),(5,20),(20,50),(0,50)] if s=='displaced' else [(0,99)]):
                    for lo,hi in([(3,100)] if not cut else [(5,10),(10,20),(20,30),(30,100)]):
                        h=((rg==g)|(g<0))&(R[:,2]>=dl)&(R[:,2]<dh)&(R[:,0]>=lo)&(R[:,0]<hi); V=[R[h,3+2*q+L]>cut for q in range(4)]; r=[s,wh,['no','yes'][L],['all','barrel','overlap','endcap'][g+1],f'{dl}-{dh}',f'{lo}-{hi}',int(h.sum()),int(V[0].sum())]
                        for q in(1,2,3): r+=[int(V[q].sum()),int(V[q].sum())-int(V[0].sum()),'%.1f'%np.sqrt((V[q]!=V[0]).sum())]
                        w.writerow(r)
                        if wh!='above 10' and (s=='prompt' or dl==20 or (dl,dh)==(0,50) and g<0) and (lo in(3,10,30)) and (L==0 or g<0): print(*r[1:7],'| now',r[7],'| p2>=3',r[8],r[9],'+-',r[10],'| all>=3',r[11],r[12],'+-',r[13],'| offline',r[14],r[15],'+-',r[16])
T=np.load(W+'minbias/minbias.npz')['T']; K={}; N={}
for i in range(5): K.update(kal(f'{W}minbias/minbias-{i}-kf1.txt')); N.update(lines(f'{W}minbias/minbias-{i}.txt'))
k3=[tuple(int(v) for v in r[:3]) for r in T]; ns=np.array([N.get(q,0) for q in k3]); pt=np.array([K.get(q,0.) for q in k3]); ev=T[:,0]*1e7+T[:,1]; op=opts(T[:,4],ns); f=csv.writer(open(H+'/../out/minbias.csv','w')); hd='segments L1 cut now p2>=3 diff err all>=3 diff err not_real_now not_real_p2>=3 not_real_all>=3'.split(); f.writerow(hd); print('\nMinBias 5500 events\n',*hd,sep=' | '); print('stations in the fit against stations of the candidate, same',int((ns==T[:,5]).sum()),'of',len(T))
for fr in(1,0):
    for l in(0,1):
        for c in(3,5,10,20,30):
            h=(T[:,3]==fr)&(T[:,9]>=l)&(pt>c); S=[set(ev[h&q]) for q in op]; X=[len(set(ev[h&q&(T[:,10]==0)])) for q in op]; r=[['all','left by tracks'][fr],['no','yes'][l],c,len(S[0])]
            for q in(1,2): r+=[len(S[q]),len(S[q])-len(S[0]),'%.1f'%np.sqrt(len(S[q]^S[0]))]
            r+=X; f.writerow(r); print(*r,sep=' | ')
np.savez_compressed(H+'/../out/muons.npz',**SAVE,names=NM,minbias=np.c_[T,ns,pt])
