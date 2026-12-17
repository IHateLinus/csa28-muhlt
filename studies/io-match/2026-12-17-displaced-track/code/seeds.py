"""Where the tracker tracks of displaced muons are lost. Gun, all candidates near a true muon > 3 GeV. usage: seeds.py"""
import glob,os,numpy as np; W='/ceph/users/yagil/muhlt/kfseg-v1/runs/gun50/'; G='/ceph/users/yagil/muhlt/displaced-track-v1/gun/'; C={}
for p in sorted(glob.glob(G+'*-kf.txt')):
    nm=os.path.basename(p)[:-7]; sd={}
    for r in np.loadtxt(G+nm+'-tracks.txt.seeds',ndmin=2): sd.setdefault(tuple(int(v) for v in r[:3]),[]).append(r)
    tr={tuple(int(v) for v in r[:3]) for r in np.loadtxt(G+nm+'-tracks.txt',ndmin=2)}
    for r in np.loadtxt(p):
        if r[3]!=0 or r[5]<3: continue
        k=tuple(int(v) for v in r[:3]); s=np.array(sd.get(k,[])).reshape(-1,9); C.setdefault(int(np.digitize(abs(r[6]),[.4,.83,1.24,1.6,2.])),[]).append((len(s),len(s) and s[:,8].max(),k in tr,np.median(s[:,6]) if len(s) else np.nan,np.median(s[:,7]) if len(s) else np.nan,len(set(s[:,4])),abs(r[10])))
for g in sorted(C): v=np.array(C[g],float); print(['<0.4','0.4-0.83','0.83-1.24','1.24-1.6','1.6-2','>2'][g],'candidates',len(v),'with seed %.2f'%(v[:,0]>0).mean(),'with track candidate %.2f'%(v[:,1]>0).mean(),'with track %.2f'%v[:,2].mean(),'| seeds per cand',v[:,0].mean().round(1),'| error x y cm',np.nanmedian(v[:,3]).round(3),np.nanmedian(v[:,4]).round(2),'| hits of cand',np.bincount(v[v[:,1]>0,1].astype(int)).tolist())
