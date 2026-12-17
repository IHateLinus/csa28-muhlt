"""Barrel, where the tracker tracks of our displaced muons are lost. usage: barrel.py"""
import numpy as np,os,glob,uproot; H=os.path.dirname(os.path.abspath(__file__)); R=np.load(H+'/../out/gun.npz')['R']; G='/ceph/users/yagil/muhlt/displaced-track-v1/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
b=(abs(R[:,1])<.83)&(R[:,8]>0); print('barrel, found without L1: start radius, muons, with track, offline with track')
for lo,hi in((0,10),(10,20),(20,30),(30,40),(40,50)): h=b&(R[:,3]>=lo)&(R[:,3]<hi); print(lo,hi,h.sum(),(R[h,9]>0).sum(),(R[h,13]>0).sum())
for a_,c in((3,5),(5,10),(10,30),(30,100)): h=b&(R[:,0]>=a_)&(R[:,0]<c); print('true pT',a_,c,h.sum(),(R[h,9]>0).sum())
def residuals(tag,probe,G_):
    X=[]
    for k in sorted(glob.glob(G_+'*-kf.txt')):
        nm=os.path.basename(k)[:-7]; a=uproot.open(f'/ceph/users/yagil/muhlt/{probe}/{nm}/probe.root')['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_q tp_vx tp_vy tp_vz'.split()); ix={(int(l),int(e)):i for i,(l,e) in enumerate(zip(a.lumi,a.evt))}; tr={}; sd={}
        for r in np.loadtxt(G_+nm+'-tracks.txt',ndmin=2): tr.setdefault(tuple(int(v) for v in r[:3]),[]).append(r)
        for r in np.loadtxt(G_+nm+'-tracks.txt.seeds',ndmin=2): sd.setdefault(tuple(int(v) for v in r[:3]),[]).append(r)
        for r in np.loadtxt(k):
            if r[3]!=0: continue
            i=ix[int(r[0]),int(r[1])]; t=np.c_[[np.asarray(a['tp_'+v][i],float) for v in('pt','eta','phi','q','vx','vy','vz')]].T.reshape(-1,7); d=np.hypot(t[:,1]-r[6],wrap(t[:,2]-r[7])); j=d.argmin() if len(t) else -1
            if j<0 or d[j]>.5 or t[j,0]<3 or abs(t[j,1])>2.4: continue
            q=tuple(int(v) for v in r[:3]); p,e,f,c,x,y,z=t[j]; dxy=-x*np.sin(f)+y*np.cos(f); X.append((e,p,np.hypot(x,y),q in tr,len(sd.get(q,[])),len({v[4] for v in sd.get(q,[])}),wrap(r[7]-f),r[6]-e,r[9]-dxy,r[4]*p*c,max([v[11] for v in tr.get(q,[])],default=0),abs(z)))
    X=np.array(X); g=np.where(abs(X[:,0])<.83,0,np.where(abs(X[:,0])<1.24,1,2))
    for i in range(3): v=X[g==i]; pc=lambda y:(np.diff(np.percentile(y,[16,84]))[0]/2).round(4); print(tag,['barrel','overlap','endcap'][i],len(v),'with seed %.2f with track %.2f'%((v[:,4]>0).mean(),v[:,3].mean()),'| spread of dphi',pc(v[:,6]),'deta',pc(v[:,7]),'dxy cm',pc(v[:,8]),'| hits of tracks',np.bincount(v[v[:,3]>0,10].astype(int)).tolist())
    return X
residuals('displaced','displaced-gun-50cm',G+'gun/'); residuals('prompt','prompt-gun-2to40',G+'prompt/')
