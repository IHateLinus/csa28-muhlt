"""How many outer tracker layers a displaced muon crosses after its start. Straight line in r-z, circle in x-y (3.8 T). usage: layers.py
Layers of the D128 outer tracker taken as barrel cylinders r = 23, 36, 51, 69, 86, 108 cm to |z| < 118 (two sensors each, so 2 hits per layer), endcap disks |z| = 131, 155, 185, 221, 265 cm, r 23 to 110. Pixel layers ignored. Approximate, module gaps and the tilted barrel part ignored.
Muons as gun.py, all odd true muons that ours finds without L1."""
import numpy as np,glob,os,uproot; G='/ceph/users/yagil/muhlt/displaced-track-v1/gun/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi; RB=[23,36,51,69,86,108]; ZD=[131,155,185,221,265]
def cross(x,y,z,pt,et,ph,q):
    s=np.arange(0,400,.5); k=-q*.003*3.8/pt; f=ph+k*s; X=x+np.cumsum(np.cos(f))*.5; Y=y+np.cumsum(np.sin(f))*.5; Z=z+s*np.sinh(et); r=np.hypot(X,Y); n=m=0
    for R in RB:
        i=np.where((r[:-1]<R)&(r[1:]>=R))[0]; n+=any(abs(Z[j])<118 for j in i)
    for D in ZD:
        i=np.where((abs(Z[:-1])<D)&(abs(Z[1:])>=D))[0]; m+=any(23<r[j]<110 for j in i)
    return n,m
if __name__=='__main__':
    A=[]
    for k in sorted(glob.glob(G+'*-kf.txt')):
        nm=os.path.basename(k)[:-7]; a=uproot.open(f'/ceph/users/yagil/muhlt/displaced-gun-50cm/{nm}/probe.root')['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_q tp_vx tp_vy tp_vz'.split()); ix={(int(l),int(e)):i for i,(l,e) in enumerate(zip(a.lumi,a.evt))}; tr={tuple(int(v) for v in r[:3]):r[11] for r in np.loadtxt(G+nm+'-tracks.txt',ndmin=2)}; sd={tuple(int(v) for v in r[:3]) for r in np.loadtxt(G+nm+'-tracks.txt.seeds',ndmin=2)}
        for r in np.loadtxt(k):
            if r[3]!=0: continue
            i=ix[int(r[0]),int(r[1])]; t=np.c_[[np.asarray(a['tp_'+v][i],float) for v in('pt','eta','phi','q','vx','vy','vz')]].T.reshape(-1,7)
            if not len(t): continue
            d=np.hypot(t[:,1]-r[6],wrap(t[:,2]-r[7])); j=d.argmin(); p,e,f,q,x,y,z=t[j]; c=tuple(int(v) for v in r[:3])
            if d[j]<.5 and p>3 and abs(e)<2.4: A.append((e,p,np.hypot(x,y),abs(z),*cross(x,y,z,p,e,f,q),c in sd,tr.get(c,0)))
    A=np.array(A); np.savez_compressed(os.path.dirname(os.path.abspath(__file__))+'/../out/layers.npz',A=A); g=np.where(abs(A[:,0])<.83,0,np.where(abs(A[:,0])<1.24,1,2)); print('|z| of the start, 5 25 50 75 95%',np.percentile(A[:,3],[5,25,50,75,95]).round())
    for i in range(3):
        B=A[g==i]; n=B[:,4]+B[:,5]; print(['barrel','overlap','endcap'][i],'layers crossed: muons, first hit %, track %, median hits')
        for l in range(0,8): h=n==l; h.sum() and print('  ',l,h.sum(),'%.0f'%(100*B[h,6].mean()),'%.0f'%(100*(B[h,7]>0).mean()),np.median(B[h&(B[:,7]>0),7]) if (h&(B[:,7]>0)).any() else '-')
        h=n>=3; print('   3 or more',h.sum(),'of',len(B),'with track %.0f%%'%(100*(B[h,7]>0).mean()))
