"""Are the outer tracker hits of barrel muons there. Clusters of clusters_cfg.py against the true path. usage: hits.py
True path: circle in x-y (3.8 T), straight in r-z, no material. Barrel layers r about 23 36 51 69 86 108. For every layer crossed after the start (|z| < 115) the clusters within 2 cm in r-phi and 6 cm in z of the path, for the radius of the cluster. Muons pT > 10, |eta| < 0.83, whether or not we find them."""
import numpy as np,uproot,os; C='/ceph/users/yagil/muhlt/displaced-track-v1/clusters/'; wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi; RB=[23,36,51,69,86,108]
for tag,f in(('displaced','displaced-gun-50cm/pt30-100-1'),('prompt','prompt-gun-2to40/pt2-40-1')):
    T=np.loadtxt(C+tag+'-clusters.txt'); by={}; print(tag,'clusters by subdetector',np.bincount(T[:,2].astype(int)))
    for x,r in enumerate(T[:,:2].astype(int)): by.setdefault((r[0],r[1]),[]).append(x)
    a=uproot.open(f'/ceph/users/yagil/muhlt/{f}/probe.root')['probe/t'].arrays('evt lumi tp_pt tp_eta tp_phi tp_q tp_vx tp_vy tp_vz'.split()); N=np.zeros((6,3),int); ds=[]; W=[]; tot=[]
    for i in range(len(a)):
        c=T[by.get((int(a.lumi[i]),int(a.evt[i])),[])].reshape(-1,8)
        for p,e,ph,q,x,y,z in zip(*[np.asarray(a['tp_'+v][i],float) for v in('pt','eta','phi','q','vx','vy','vz')]):
            if p<10 or abs(e)>.83: continue
            s=np.arange(0,250,.1); t=ph-q*.003*3.8/p*s; X=x+np.cumsum(np.cos(t))*.1; Y=y+np.cumsum(np.sin(t))*.1; Z=z+s*np.sinh(e); r=np.hypot(X,Y); F=np.arctan2(Y,X); n2=nl=0; o=np.arange(len(r))>=r.argmin(); ri,fi,zi=r[o],np.unwrap(F[o]),Z[o]
            for l,R in enumerate(RB):
                j=np.where((r[:-1]<R)&(r[1:]>=R))[0]
                if not len(j) or abs(Z[j[-1]])>115 or np.hypot(x,y)>R-4: continue
                k=c[abs(c[:,4]-R)<6]; m=0; N[l,0]+=1; nl+=1
                if len(k): ii=np.clip(np.searchsorted(ri,k[:,4]),0,len(ri)-1); d=wrap(k[:,5]-fi[ii])*k[:,4]; g=(abs(d)<2)&(abs(k[:,6]-zi[ii])<6); m=len(set(k[g,3])); ds+=d[g].tolist(); W+=k[g,7].tolist()
                N[l,1]+=m>=1; N[l,2]+=m>=2; n2+=m
            tot.append((nl,n2))
    print(tag,'muons',len(tot),'| layer radius, crossed, with a hit, with both sensors',[(RB[l],*N[l].tolist()) for l in range(6)]); print('   distance to the path cm, 16 50 84%',np.percentile(ds,[16,50,84]).round(3),'cluster size',np.bincount(np.array(W,int))[:8]); t=np.array(tot)
    for n in range(1,7):
        h=t[:,0]==n
        if h.sum(): print('   layers crossed',n,'muons',h.sum(),'sensors hit, mean %.2f'%t[h,1].mean())
