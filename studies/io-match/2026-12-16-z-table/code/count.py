"""Old and new z table, station rule of A. Yagil (one station in barrel and overlap, two in the endcap, by the eta of the track), fixed L1. NOT CHECKED. usage: count.py <processes>
Definitions of reviews/check-station-rule-2026-12-16/DEFINITIONS.md. Release only on odd events. Setups: old = table of 15 Dec, scale 0.95. new 0.90 = new table, scale by the rule of derive.py. new 0.95 = new table, scale as before.
Found dR < 0.05. Fake = MinBias muon with no crossing-0 true muon above 2 GeV within 0.05."""
import sys,os,csv,importlib.util; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); OLD=H+'/../../../timing/2026-12-15-two-paths-consistent/'; sys.path.insert(0,OLD+'code')
def mod(n,p): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
mo=mod('m_old',OLD+'code/match.py'); mn=mod('m_new',H+'/match.py')
import numpy as np,uproot,awkward as ak
f,off,wrap,region,nst=mo.f,mo.off,mo.wrap,mo.region,mo.nst
ld=lambda p:(lambda z:{k:z[k] for k in z.files})(np.load(p))
ST={'old':(mo,ld(OLD+'out/tables.npz')),'new 0.90':(mn,ld(H+'/../out/tables.npz')),'new 0.95':(mn,ld(H+'/../out/tables-scale0.95.npz'))}; RG=['barrel','overlap','endcap']; NM=['release']+list(ST)
EX='run lumi tp_pt tp_eta tp_phi tp_vx tp_vy l1tkfix_pt l1tkfix_eta l1tkfix_phi pumu_pt pumu_eta pumu_phi pumu_bx'.split()
def release(path):
    import ROOT; ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
    from DataFormats.FWLite import Events,Handle
    h=Handle('vector<reco::io_v1::Muon>'); o={}
    for e in Events(path): i=e.eventAuxiliary().id(); e.getByLabel(('hltPhase2L3Muons','','MURELFIX'),h); o[int(i.run()),int(i.luminosityBlock()),int(i.event())]=[(m.eta(),m.phi(),m.pt()) for m in h.product() if m.pt()>3]
    return o
def near(ea,E,eb,Q,d):  # for rows (event, eta, phi) E: is there a row of Q in the same event within d
    if not len(E) or not len(Q): return np.zeros(len(E),bool)
    r=np.zeros(len(E),bool)
    for v in np.unique(ea): i=np.where(ea==v)[0]; j=np.where(eb==v)[0]; r[i]=(np.hypot(E[i,None,0]-Q[None,j,0],wrap(E[i,None,1]-Q[None,j,1]))<d).any(1) if len(j) else False
    return r
def one(job):
    lab,path,par=job; a=uproot.open(path)['probe/t'].arrays(mo.BR+EX,cut=f'evt%2=={par}'); n=len(a); rp=lambda b:np.repeat(np.arange(n),ak.to_numpy(ak.num(a[b]))); C=lambda p:np.c_[f(a[p+'_eta']),f(a[p+'_phi']),f(a[p+'_pt'])]
    tk,te=C('trk'),rp('trk_pt'); l1,le=C('l1tkfix'),rp('l1tkfix_pt'); k=l1[:,2]>2; lk=near(te,tk,le[k],l1[k],.025); need=np.where(region(tk[:,0])==2,2,1); mu={}
    for nm,(m,T) in ST.items(): p=m.pairs(a,T); ok=(nst(m.mask(p,m.passes(p,float(T['scale']),T['D'])))>=need)&lk&(tk[:,2]>3); mu[nm]=(te[ok],tk[ok])
    if par:
        R=release(path.replace('probe-v14-prod-v1','release-fixed-l1-v1/prod')); L=[(i,*z) for i,q in enumerate(zip(a.run,a.lumi,a.evt)) for z in R[tuple(int(x) for x in q)]]; L=np.array(L).reshape(-1,4); mu['release']=(L[:,0].astype(int),L[:,1:])
    else: mu['release']=(np.zeros(0,int),np.zeros((0,3)))
    tp,pe=C('tp'),rp('tp_pt')
    if lab!='MinBias': s=(tp[:,2]>3)&(np.abs(tp[:,0])<2.4)&(np.hypot(f(a.tp_vx),f(a.tp_vy))<1); return lab,par,n,np.c_[region(tp[s,0]),tp[s,2],*[near(pe[s],tp[s],*mu[x],.05) for x in NM]]
    pu,ue=C('pumu'),rp('pumu_pt'); h=(pu[:,2]>2)&(f(a.pumu_bx)==0); g=tp[:,2]>2; TQ=np.r_[tp[g],pu[h]]; tq=np.r_[pe[g],ue[h]]
    out=np.zeros((n,len(NM),3,2),int)
    for i,x in enumerate(NM): np.add.at(out,(mu[x][0],i,region(mu[x][1][:,0]),near(*mu[x],tq,TQ,.05).astype(int)),1)
    return lab,par,n,out
if __name__=='__main__':
    J=[(l,p,par) for l,p in mo.files() if l in('BsToMuMu','ZMM','MinBias') for par in(1,0)]
    with Pool(int(sys.argv[1])) as P: Q=P.map(one,J,chunksize=1)
    w=csv.writer(open(H+'/../out/count.csv','w')); hd='half sample region setup muons found gained_vs_old lost_vs_old fakes fake_diff_vs_old err real'.split(); w.writerow(hd); print(*hd,sep=' | ')
    for par,pn in((1,'odd'),(0,'even')):
        B=np.concatenate([q[3] for q in Q if q[0]=='MinBias' and q[1]==par])
        for l in('BsToMuMu','ZMM'):
            M=np.concatenate([q[3] for q in Q if q[0]==l and q[1]==par])
            for g in range(-1,3):
                h=(M[:,0]==g)|(g<0); b=B.sum(2) if g<0 else B[:,:,g]
                for i,x in enumerate(NM):
                    if x=='release' and not par: continue
                    F=M[h][:,2+i]>0; O=M[h][:,3]>0; d=b[:,i,0]-b[:,1,0]; r=[pn,l,RG[g] if g>=0 else 'all',x,len(F),F.sum(),(F&~O).sum(),(O&~F).sum(),b[:,i,0].sum(),d.sum(),'%.1f'%np.sqrt((d**2).sum()-d.sum()**2/len(d)),b[:,i,1].sum()]; w.writerow(r); print(*r,sep=' | ')
        M=np.concatenate([q[3] for q in Q if q[0]=='BsToMuMu' and q[1]==par])
        for lo,hi in((3,4),(4,5),(5,10),(10,1e9)): h=(M[:,1]>=lo)&(M[:,1]<hi); print(pn,'BsToMuMu true pT',lo,hi,int(h.sum()),dict(zip(NM,M[h][:,2:].sum(0).astype(int).tolist())))
    print('END ok')
