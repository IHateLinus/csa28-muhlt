"""Displaced muons with the tracker track added when found. Displaced gun, no pileup, odd events. usage: gun.py
True muon pT > 3, |eta| < 2.4, start < 50 cm. Ours = displaced standalone (three stations in step 2, Kalman pT) within 1.0 of the true muon, with an L1 standalone muon within 0.6 of ours.
Track = the tracker track found from that candidate, most valid hits, then lowest chi2/ndof. pT of the track when there is one, else of the standalone.
Offline = displacedStandAloneMuons within 1.0, and its track = displacedMuons tracker or global muon within 1.0, as in 2026-12-17-offline-with-inout, no L1 asked."""
import os,glob,csv,numpy as np,uproot; H=os.path.dirname(os.path.abspath(__file__)); W='/ceph/users/yagil/muhlt/kfseg-v1/runs/gun50/'; G='/ceph/users/yagil/muhlt/displaced-track-v1/gun/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
OF=np.load(H+'/../../2026-12-17-offline-with-inout/out/offline-displaced.npz')['T']; bo={}
for x,r in enumerate(OF): bo.setdefault((int(r[0]),int(r[1])),[]).append(x)
def tracks(p):
    b={}
    for r in np.loadtxt(p,ndmin=2):
        k=tuple(int(v) for v in r[:3]); q=(r[11],-r[9]/max(r[10],1))
        if k not in b or q>b[k][0]: b[k]=(q,r)
    return {k:v[1] for k,v in b.items()}
if __name__=='__main__':
    R=[]
    for p in sorted(glob.glob('/ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root')):
        nm=os.path.basename(os.path.dirname(p)); T=np.load(f'{W}{nm}.npz')['T']; N={tuple(int(v) for v in l.split()[:3]):int(l.split()[4]) for l in open(f'{W}{nm}-slots.txt')}; K={tuple(int(v) for v in r[:3]):1/max(abs(r[4]),1e-4) for r in np.loadtxt(f'{G}{nm}-kf.txt') if r[3]==0}; TR=tracks(f'{G}{nm}-tracks.txt'); by={}
        for r in T:
            k=tuple(int(v) for v in r[:3])
            if k in K and (r[3]==1 or N.get(k,0)>=3): by.setdefault(k[:2],[]).append((k,r[4],r[5]))
        a=uproot.open(p)['probe/t'].arrays('evt lumi l1sa_eta l1sa_phi tp_pt tp_eta tp_phi tp_vx tp_vy'.split())
        for e in np.where(np.asarray(a.evt)%2==1)[0]:
            ky=(int(a.lumi[e]),int(a.evt[e])); l=np.c_[np.asarray(a.l1sa_eta[e],float),np.asarray(a.l1sa_phi[e],float)]; o=OF[bo.get(ky,[])].reshape(-1,OF.shape[1])
            for q,et,ph,x,y in zip(*[np.asarray(a['tp_'+v][e],float) for v in('pt','eta','phi','vx','vy')]):
                if not(q>3 and abs(et)<2.4 and np.hypot(x,y)<50): continue
                c=[(k,E,P,len(l)>0 and np.hypot(l[:,0]-E,wrap(l[:,1]-P)).min()<.6) for k,E,P in by.get(ky,[]) if np.hypot(E-et,wrap(P-ph))<1]
                def best(c):
                    if not c: return 0,0,0,0
                    t=[TR[k[0]] for k in c if k[0] in TR]; s=max(K[k[0]] for k in c)
                    if t: t=max(t,key=lambda r:(r[11],-r[9]/max(r[10],1))); return s,t[3],t[11],t[9]/max(t[10],1)
                    return s,0,0,0
                nr=np.hypot(o[:,4]-et,wrap(o[:,5]-ph))<1; os_=o[nr&(o[:,2]==2),3]; ot=o[nr&(o[:,2]<2)&((o[:,8]>0)|(o[:,9]>0))&(o[:,3]>3),3]
                R.append([q,et,abs(-x*np.sin(ph)+y*np.cos(ph)),np.hypot(x,y),*best([k for k in c if k[3]]),*best(c),max(os_,default=0),max(ot,default=0)])
    R=np.array(R); np.savez_compressed(H+'/../out/gun.npz',R=R); w=csv.writer(open(H+'/../out/gun.csv','w')); hd='region dxy pT N found_L1 with_track found_no_L1 with_track_no_L1 offline offline_with_track'.split(); w.writerow(hd); print(*hd,sep=' | '); rg=np.where(abs(R[:,1])<.83,0,np.where(abs(R[:,1])<1.24,1,2))
    for g in(-1,0,1,2):
        for lo,hi in((0,50),(0,5),(5,20),(20,50)):
            for a,b in((3,1e9),(3,10),(10,30),(30,1e9)):
                h=((g<0)|(rg==g))&(R[:,2]>=lo)&(R[:,2]<hi)&(R[:,0]>=a)&(R[:,0]<b); V=R[h]; r=[['all','barrel','overlap','endcap'][g+1],f'{lo}-{hi}',f'{a}-{b:g}',len(V)]+[int(v) for v in((V[:,4]>0).sum(),(V[:,5]>0).sum(),(V[:,8]>0).sum(),(V[:,9]>0).sum(),((V[:,12]>0)|(V[:,13]>0)).sum(),(V[:,13]>0).sum())]; w.writerow(r)
                if b>1e8 and a==3 or (g<0 and lo==0 and hi==50): print(*r,sep=' | ')
    sp=lambda v:'n %d median %.3f spread %.3f outside 0.5-2 %d'%(len(v),np.median(v),np.diff(np.percentile(v,[16,84]))[0]/2,((v<.5)|(v>2)).sum()) if len(v)>5 else len(v)
    for nm,h in(('true above 10',R[:,0]>10),('true 3-10',R[:,0]<10)):
        f_=h&(R[:,4]>0); t=f_&(R[:,5]>0); q=R[:,0]; print('\n'+nm,'pT over true'); print('ours all, standalone pT |',sp(R[f_,4]/q[f_])); print('ours all, track pT when found |',sp(np.where(R[f_,5]>0,R[f_,5],R[f_,4])/q[f_])); print('ours with a track, standalone pT |',sp(R[t,4]/q[t])); print('ours with a track, track pT |',sp(R[t,5]/q[t]))
        o=h&((R[:,12]>0)|(R[:,13]>0)); print('offline all |',sp(np.where(R[o,13]>0,R[o,13],R[o,12])/q[o])); ot=h&(R[:,13]>0); print('offline with a track |',sp(R[ot,13]/q[ot])); 
        for lo,hi in((5,6),(7,8),(9,10),(11,99)): k=t&(R[:,6]>=lo)&(R[:,6]<=hi); print('   hits',lo,hi,sp(R[k,5]/q[k]))
    for lo,hi in((0,1),(1,5),(5,10),(10,20),(20,30),(30,40),(40,50)): h=(R[:,3]>=lo)&(R[:,3]<hi)&(R[:,4]>0); o=(R[:,3]>=lo)&(R[:,3]<hi)&(R[:,12]>0); print('start radius',lo,hi,'ours',h.sum(),'with track',(R[h,5]>0).sum(),'offline',o.sum(),'with track',(R[o,13]>0).sum())
    for a,b in((3,10),(10,20),(20,30),(30,1e9)):
        h=(R[:,0]>=a)&(R[:,0]<b); print('above 20 GeV, true',a,b,h.sum(),'ours standalone pT',(R[h,4]>20).sum(),'ours track when found',(np.where(R[h,5]>0,R[h,5],R[h,4])>20).sum(),'offline no L1',(np.where(R[h,13]>0,R[h,13],R[h,12])>20).sum())
    print('END ok')
