"""MinBias, pileup 200, 5500 events. Events with a displaced candidate above a pT cut, our fit against one Kalman pass started from it. NOT CHECKED. usage: mb_count.py <minbias-*-kf1.txt> ...
Candidates of mb_cands.py. The pT is the only difference, position, L1 match (an L1 standalone muon within 0.3) and real (true muon of crossing 0 above 2 GeV within 0.5) are those of the candidate. A failed Kalman fit counts as no candidate. Paired errors on events."""
import sys,os,csv,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); z=np.load('/ceph/users/yagil/muhlt/kfseg-v1/runs/minbias/minbias.npz'); T=z['T']; K={}
for p in sys.argv[1:]:
    for r in np.loadtxt(p): K[int(r[0]),int(r[1]),int(r[2])]=r[4] if r[3]==0 else np.nan
k=np.array([K.get((int(r[0]),int(r[1]),int(r[2])),np.nan) for r in T]); key=T[:,0]*1e7+T[:,1]; pt=[1/np.maximum(np.abs(T[:,8]),1e-4),np.where(np.isfinite(k),1/np.maximum(np.abs(k),1e-4),0)]
print('events',len(z['ev']),'candidates',len(T),'in the Kalman output',len(K),'failed',int(np.isnan(k).sum())); np.savez_compressed(H+'/../out/minbias-kf.npz',T=T,k_kalman=k); w=csv.writer(open(H+'/../out/minbias-kf.csv','w')); hd='segments L1 pass cut ours kalman diff err ours_not_real kalman_not_real'.split(); w.writerow(hd); print(*hd,sep=' | ')
for fr in(0,1):
    for l in(0,1):
        for ps in(0,1,2):
            for c in(3,5,10,20,30):
                h=(T[:,3]==fr)&(T[:,9]>=l)&((T[:,4]==ps)|(ps==0)); a,b=[set(key[h&(x>c)]) for x in pt]; u,v=[len(set(key[h&(x>c)&(T[:,10]==0)])) for x in pt]
                r=[['all','left by tracks'][fr],['no','yes'][l],['either','1','2'][ps],c,len(a),len(b),len(b)-len(a),'%.1f'%np.sqrt(len(a^b)),u,v]; w.writerow(r); print(*r,sep=' | ')
