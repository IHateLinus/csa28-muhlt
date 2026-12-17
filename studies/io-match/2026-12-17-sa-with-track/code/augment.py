"""Adds truth and fit quality of the track to the SA-track pairs and to the in-out muons. usage: augment.py <processes>
Writes <label>__<half>__aug.npz: mu, sa, pair, io, real with event numbers unique over files, pair and io with extra columns
kind (1 muon, 2 hadron that decays to a muon (trk_any_mudec_r >= 0), 3 other particle, 0 no truth), decay or production radius, chi2/ndof, hits, lost hits, pixel hits, dxy/error. kind is the particle that shares most hits with the track."""
import sys,os,glob; from derive import *; import uproot,awkward as ak; from multiprocessing import Pool
sys.path.insert(0,H+'/../../2026-12-16-standalone-redesign/code')
f=lambda x:ak.to_numpy(ak.flatten(x)).astype(float)
def one(job):
    q,ntp=job; z=dict(np.load(q)); par=int(os.path.basename(q).split('__')[1]); lab=os.path.basename(q).split('__')[0]; a=uproot.open(ntp)['probe/t'].arrays('lumi evt trk_pt trk_eta trk_phi trk_any_pdg trk_any_r trk_any_mudec_r trk_any_qual'.split(),cut=f'evt%2=={par}'); n=len(a); ev=np.repeat(np.arange(n),ak.to_numpy(ak.num(a.trk_pt))); t=np.c_[ev,f(a.trk_eta),f(a.trk_phi),f(a.trk_pt)]; pdg,r,d=f(a.trk_any_pdg),f(a.trk_any_r),f(a.trk_any_mudec_r)
    kind=np.where(pdg==0,0,np.where(np.abs(pdg)==13,1,np.where(d>=0,2,3))); rad=np.where(kind==2,d,r); F=np.load(f'{D}trackfit/{lab}__{os.path.basename(ntp)[:-5]}.npz')['T']; by={}
    for x,(l,e,p) in enumerate(zip(F[:,0],F[:,1],F[:,2])): by.setdefault((int(l),int(e)),{})[np.float32(p)]=x
    L,E=np.asarray(a.lumi),np.asarray(a.evt)
    def info(i):
        o=np.full((len(i),7),np.nan)
        for y,j in enumerate(i):
            v=int(t[j,0]); x=by[int(L[v]),int(E[v])].get(np.float32(t[j,3])); o[y,:2]=kind[j],rad[j]
            if x is not None and abs(F[x,3]-t[j,1])<1e-4: c=F[x]; o[y,2:]=c[5]/max(c[6],1),c[7],c[8],c[9],c[10]/c[11]
        return o
    p=z['pair|free']; io=z['io']; key={(int(v),np.float32(w)):j for j,(v,w) in enumerate(zip(t[:,0],t[:,3])) if w>3}; ji=[key[int(v),np.float32(w)] for v,w in zip(io[:,0],io[:,3])]
    return lab,par,n,z['mu'],z['sa|free'],np.c_[p,info(p[:,1].astype(int))],np.c_[io,info(ji)],z['real']
if __name__=='__main__':
    import sa; N={os.path.basename(p)[:-5]:p for l,p in sa.cc.paths()}; J=[(q,N[os.path.basename(q)[:-4].split('__')[2]]) for q in sorted(glob.glob(D+'*__*__*.npz')) if os.path.basename(q).split('__')[0] in('BsToMuMu','ZMM','MinBias') and 'aug' not in q]
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    os.makedirs(D+'aug',exist_ok=True)
    for l in('BsToMuMu','ZMM','MinBias'):
        for par in(0,1):
            n=ns=0; A=[[] for _ in range(5)]
            for q in Q:
                if q[0]!=l or q[1]!=par: continue
                v=[x.copy() for x in q[3:]]
                for y in(0,1,3,4): v[y][:,0]+=n
                v[2][:,0]+=ns; ns+=len(v[1]); n+=q[2]
                for y in range(5): A[y].append(v[y])
            mu,s,p,io,re=[np.concatenate(x) for x in A]; np.savez_compressed(f'{D}aug/{l}__{par}.npz',mu=mu,sa=s,pair=p,io=io,real=re,n=n); print(l,par,n,'sa',len(s),'pairs',len(p),'without fit info',int(np.isnan(p[:,12]).sum()),'io',len(io),int(np.isnan(io[:,6]).sum()))
