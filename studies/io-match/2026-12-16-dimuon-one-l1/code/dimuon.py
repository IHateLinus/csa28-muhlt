"""Two muons, L1 match asked of one or both. Muons and fakes after charge, dz and mass cuts. NOT CHECKED. usage: dimuon.py <processes>
Our tracks: new z table, scale 0.95. Leg 1 = station rule (1 station barrel and overlap, 2 endcap) and L1 match (fixed L1 > 2 GeV, 0.025). Leg 2: both L1 = same as leg 1. one L1 = leg 1, or 2 stations without L1. loose = station rule, no L1 asked.
Release = its final muons on the fixed L1 (all start from an L1 muon), pT > 3, dz from the vertex and momentum of the muon.
Window: segments outside +-12.5 ns dropped (offsets and rule of 2026-12-16-phi-table/code/count.py), options with 'T'. Ntuple v15.
Signal: BsToMuMu and ZMM events with exactly two true muons (prompt, pT > 3, |eta| < 2.4, r < 1 cm) of opposite charge. Both found within dR 0.05 by two different muons, then the cuts on these two.
MinBias: an event counts if ANY pair of muons of the option passes. Cuts: opposite charge, |dz1 - dz2| < Z, mass. Z = 99.5% of the true pairs of both samples, EVEN events, our tracks, option loose. Mass windows fixed by hand before looking: above 1 GeV, 4.5 to 6.5 (Bs), above 12.
No vertex fit: the ntuple has no track covariance, dz is the only vertex cut."""
import sys; from multiprocessing import Pool; import os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../2026-12-16-z-table/code')
import importlib.util; s=importlib.util.spec_from_file_location('cnt',H+'/../../2026-12-16-z-table/code/count.py'); cnt=importlib.util.module_from_spec(s); s.loader.exec_module(cnt)
import numpy as np,uproot,awkward as ak,csv; mn,T=cnt.ST['new 0.95']; f=cnt.f; wrap=cnt.wrap; OP=['release','both L1','one L1','loose','both L1 T','one L1 T','loose T']; MM=.1056583755
def release(path):
    import ROOT; ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
    from DataFormats.FWLite import Events,Handle
    h=Handle('vector<reco::io_v1::Muon>'); o={}
    for e in Events(path): i=e.eventAuxiliary().id(); e.getByLabel(('hltPhase2L3Muons','','MURELFIX'),h); o[int(i.run()),int(i.luminosityBlock()),int(i.event())]=[(m.eta(),m.phi(),m.pt(),m.charge(),m.vz()-(m.vx()*m.px()+m.vy()*m.py())/m.pt()*m.pz()/m.pt()) for m in h.product() if m.pt()>3]
    return o
def mass(a,b): return np.sqrt(np.maximum(2*a[2]*b[2]*(np.cosh(a[0]-b[0])-np.cos(a[1]-b[1])),0)+4*MM**2)
def one(job):
    lab,path,par=job; a=uproot.open(path.replace('probe-v14-prod-v1','probe-v15-prod-v1'))['probe/t'].arrays(sorted(set(mn.BR+cnt.EX+['tp_q','ms_time'])),cut=f'evt%2=={par}'); n=len(a); off=mn.off(a.trk_pt); p=mn.pairs(a,T); q_=mn.passes(p,float(T['scale']),T['D']); gg=np.searchsorted(mn.gid,f(a.ms_id,np.int64)); dt=mn.gs[gg]<4; tm=f(a.ms_time); okt=(dt&((tm==0)|(tm<=-998)))|(np.abs(tm+np.where(dt,.014,.174))<=12.5); NS=[mn.nst(mn.mask(p,q_)),mn.nst(mn.mask(p,q_&okt[p['m']]))]
    t=np.c_[tuple(f(a['trk_'+x]) for x in('eta','phi','pt','q','dz'))]; UU=[(ns>=np.where(cnt.region(t[:,0])==2,2,1))&(t[:,2]>3) for ns in NS]; VV=[(ns>=2)&(t[:,2]>3) for ns in NS]; R=release(path.replace('probe-v14-prod-v1','release-fixed-l1-v1/prod')) if par else None; out=[]
    for i in range(n):
        s=slice(off[i],off[i]+len(a.trk_pt[i])); x=t[s]; u,v=UU[0][s],VV[0][s]; l=ak.to_numpy(a.l1tkfix_pt[i])>2; le,lp=ak.to_numpy(a.l1tkfix_eta[i])[l],ak.to_numpy(a.l1tkfix_phi[i])[l]; k=np.where(u|v)[0]; L=np.zeros(len(x),bool)
        for j in k: L[j]=len(le)>0 and np.hypot(le-x[j,0],wrap(lp-x[j,1])).min()<.025
        S={'both L1':(x[u&L],L[u&L]),'one L1':(x[(u&L)|v],L[(u&L)|v]),'loose':(x[u],L[u])}; u,v=UU[1][s],VV[1][s]; S.update({'both L1 T':(x[u&L],L[u&L]),'one L1 T':(x[(u&L)|v],L[(u&L)|v]),'loose T':(x[u],L[u])})
        r=np.array(R[int(a.run[i]),int(a.lumi[i]),int(a.evt[i])]).reshape(-1,5) if par else np.zeros((0,5)); S['release']=(r,np.ones(len(r),bool))
        if lab=='MinBias':
            for o in OP:
                m,q=S[o]
                for g in range(len(m)):
                    for h in range(g+1,len(m)):
                        if q[g]|q[h]: out.append((lab,par,i,OP.index(o),m[g,3]*m[h,3],abs(m[g,4]-m[h,4]),mass(m[g],m[h]),min(m[g,2],m[h,2])))
            continue
        te,tp,tt,tq=[ak.to_numpy(a['tp_'+c][i]).astype(float) for c in('eta','phi','pt','q')]; w=np.where((tt>3)&(np.abs(te)<2.4)&(np.hypot(ak.to_numpy(a.tp_vx[i]),ak.to_numpy(a.tp_vy[i]))<1))[0]
        if len(w)!=2 or tq[w[0]]*tq[w[1]]>0: continue
        for o in OP:
            m,q=S[o]; row=(lab,par,i,OP.index(o),0,99.,0.,0.)
            if len(m)>1:
                d=np.hypot(m[:,0][:,None]-te[w],wrap(m[:,1][:,None]-tp[w])); g,h=d.argmin(0)
                if g!=h and d[g,0]<.05 and d[h,1]<.05 and (q[g]|q[h]): row=(lab,par,i,OP.index(o),m[g,3]*m[h,3],abs(m[g,4]-m[h,4]),mass(m[g],m[h]),min(m[g,2],m[h,2]))
            out.append(row)
    return lab,par,n,[(x[1:]) for x in out]
if __name__=='__main__':
    J=[(l,p,par) for l,p in cnt.mo.files() if l in('BsToMuMu','ZMM','MinBias') for par in(1,0)]
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    D={}; N={}
    for fi,(l,par,n,r) in enumerate(Q): N[l,par]=N.get((l,par),0)+n; D.setdefault((l,par),[]).append(np.array([(fi*1000+x[1],*x[2:]) for x in r],float).reshape(-1,6))
    D={k:np.concatenate(v) for k,v in D.items()}; np.savez(H+'/../out/pairs.npz',**{f'{k[0]}_{k[1]}':v for k,v in D.items()})   # event, option, charge product, |ddz|, mass, lower pT
    dz=np.concatenate([x[(x[:,1]==3)&(x[:,2]<0),3] for x in(D['BsToMuMu',0],D['ZMM',0])]); Z=np.percentile(dz,99.5); print('true pairs, even, |dz1 - dz2| 50, 90, 99, 99.5, 99.9%',np.percentile(dz,[50,90,99,99.5,99.9]).round(3),'n',len(dz),'cut',round(float(Z),3))
    CU=[('both muons, no cut',lambda x:x[:,2]!=0),('opposite charge',lambda x:x[:,2]<0),('+ dz',lambda x:(x[:,2]<0)&(x[:,3]<Z)),('+ mass > 1',lambda x:(x[:,2]<0)&(x[:,3]<Z)&(x[:,4]>1)),('+ mass 4.5-6.5',lambda x:(x[:,2]<0)&(x[:,3]<Z)&(x[:,4]>4.5)&(x[:,4]<6.5)),('+ mass > 12',lambda x:(x[:,2]<0)&(x[:,3]<Z)&(x[:,4]>12)),('dz only, same charge',lambda x:(x[:,2]>0)&(x[:,3]<Z))]
    w=csv.writer(open(H+'/../out/dimuon.csv','w')); hd=['half','cut','option','Bs pairs','Bs found','Z pairs','Z found','MinBias events','MinBias events with a pair','same, lower pT > 4','error of MinBias events']; w.writerow(hd); print(*hd,sep=' | ')
    for par,pn in((1,'odd'),(0,'even')):
        for nm,c in CU:
            for o,on in enumerate(OP):
                if on=='release' and not par: continue
                b,z,m=[D[l,par][D[l,par][:,1]==o] for l in('BsToMuMu','ZMM','MinBias')]; row=[pn,nm,on,len(b),int(c(b).sum()),len(z),int(c(z).sum()),N['MinBias',par],len(set(m[c(m),0])),len(set(m[c(m)&(m[:,5]>4),0])),'%.1f'%np.sqrt(len(set(m[c(m),0])))]; w.writerow(row); print(*row,sep=' | ')
    print('END ok')
