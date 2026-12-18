"""Muon candidates and their track isolation, one row per candidate. PU200, CMSSW_20_1_0_pre5, ntuple tree probe/t. Second pass, with ttbar.
Copied from iso/2026-12-17-track-iso/code/cands.py. Changes: TTbar sample added, ttbar classes, prompt in W/Z includes tp_motherId +-13 produced within
r < 1 cm (A. Yagil 17 Dec 2026, "yes to all"), only |dz0| < 0.05 cm (fixed), extra columns on the truth of the own track.
Relative isolation = sum pT of tracks pT > 0.8, dR < 0.3, |dz - z0(mu)| < 0.05, muon track excluded, / muon track pT.
Candidates = HLT tracks pT > 3, |eta| < 2.4, with muon segments: stations >= 1 for |eta| < 1.24, >= 2 above (one() of nol1.py, 2026-12-17-prompt-no-l1).
usage: cands.py <processes> <parity>   writes out/cands_<parity>.csv"""
import sys,os,csv,types,glob; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); NP=int(sys.argv[1]); PAR=int(sys.argv[2])
NL=os.path.expanduser('~/csa28/exchange/muhlt/studies/io-match/2026-12-17-prompt-no-l1/code'); sys.path.insert(0,NL); sys.argv=['x']
import nol1, numpy as np, uproot, awkward as ak
SAMPLES=tuple(os.environ.get('SAMPLES','WToMuNu ZMM TTbar BsToMuMu MinBias').split())
TT='/ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValTTbar_14TeV/*.root'   # not in sa.cc.paths()
DZ=0.05; R=0.3
class _np:   # FIXME: WToMuNu and TTbar have no trackfit file, one() needs it only for the chi2/ndof column, which is not used here. Missing file -> chi2 = nan.
    def __getattr__(s,k): return getattr(np,k)
    def load(s,p,*a,**k):
        if p.endswith('.npz') and '/trackfit/' in p and not os.path.exists(p): print('WARNING no trackfit file, chi2 = nan:',p,flush=True); return {'T':np.zeros((0,7))}
        return np.load(p,*a,**k)
one=types.FunctionType(nol1.one.__code__,dict(nol1.one.__globals__,np=_np()))
def isb(i): i=abs(int(i)); return (i//100)%10==5 or (i//1000)%10==5   # b hadrons 5xx, 5xxx (as first pass)
def isc(i): i=abs(int(i)); return (i//100)%10==4 or (i//1000)%10==4   # charm hadrons 4xx, 4xxx (charmonium 44x included, counted in the report)
BR='evt trk_pt trk_eta trk_phi trk_dz trk_tp trk_any_evt trk_any_bx trk_any_pdg tp_motherId tp_vx tp_vy tp_vz pumu_eta pumu_phi pumu_bx pumu_evt pumu_mother'.split()
def work(j):
    l,p=j; _,par,n,T,_=one((l,p,PAR))
    a=uproot.open(p)['probe/t'].arrays(BR,cut=f'evt%2=={PAR}'); assert len(a)==n
    ae=np.abs(T[:,1]); k=(ae<2.4)&(((ae<1.24)&(T[:,7]>=1))|((ae>=1.24)&(T[:,7]>=2))); T=T[k]; rows=[]; nodup=0
    for x in T:
        e=int(x[0]); pt=np.asarray(a.trk_pt[e]); own=np.where(pt.astype(np.float32)==np.float32(x[3]))[0]
        if len(own)!=1: nodup+=1; continue   # FIXME: own track not unique by float32 pT, candidate dropped, counted in the log
        i=own[0]; eta=np.asarray(a.trk_eta[e]); phi=np.asarray(a.trk_phi[e]); dz=np.asarray(a.trk_dz[e])
        dp=np.mod(phi-phi[i]+np.pi,2*np.pi)-np.pi; d=np.hypot(eta-eta[i],dp); c=(d<R)&(pt>0.8); c[i]=False
        iso=pt[c&(np.abs(dz-dz[i])<DZ)].sum()/pt[i]
        tpi=int(a.trk_tp[e][i]); mo=int(a.tp_motherId[e][tpi]) if tpi>=0 else -999999
        tv=(float(a.tp_vx[e][tpi]),float(a.tp_vy[e][tpi]),float(a.tp_vz[e][tpi])) if tpi>=0 else (np.nan,)*3; r=np.hypot(tv[0],tv[1])
        pe=np.asarray(a.pumu_eta[e]); pp=np.asarray(a.pumu_phi[e]); pb=np.asarray(a.pumu_bx[e]); pev=np.asarray(a.pumu_evt[e]); pmo=np.asarray(a.pumu_mother[e])
        if len(pe):
            dpu=np.hypot(pe-eta[i],np.mod(pp-phi[i]+np.pi,2*np.pi)-np.pi); dpu[pb!=0]=9; jp=int(np.argmin(dpu)); pu=bool(dpu[jp]<0.05)
        else: pu=False
        puev,pumo=(int(pev[jp]),int(pmo[jp])) if pu else (-1,0)
        anyev,anybx,anypdg=int(a.trk_any_evt[e][i]),int(a.trk_any_bx[e][i]),int(a.trk_any_pdg[e][i])
        am=abs(mo)
        if l in('WToMuNu','ZMM'): cl='prompt' if tpi>=0 and (am==23 or am==24 or (am==13 and r<1)) else 'none'
        elif l=='TTbar':
            if tpi>=0: cl='W' if am==24 else 'b' if isb(mo) else 'c' if isc(mo) else 'mu13' if am==13 else 'tau' if am==15 else 'other'
            else: cl='pileup' if pu else 'fake'
        elif l=='BsToMuMu': cl='bdecay' if tpi>=0 and isb(mo) else 'none'
        else: cl='pileup' if (tpi<0 and pu) else ('fake' if tpi<0 else 'none')   # MinBias
        rows.append([l,os.path.basename(p)[:-5],int(a.evt[e]),e,cl,mo,tpi,*tv,r,int(pu),puev,pumo,anyev,anybx,anypdg,float(pt[i]),float(eta[i]),float(phi[i]),float(dz[i]),int(x[7]),len(pt),iso])
    print(l,os.path.basename(p),'events',n,'candidates',len(T),'own track not unique',nodup,flush=True)
    return rows
HD='sample file evt ievt class tp_motherId trk_tp tp_vx tp_vy tp_vz tp_r pileup_mu_dR005 pumu_evt pumu_mother trk_any_evt trk_any_bx trk_any_pdg pt eta phi z0 stations ntrk_pt08 reliso_dz005'.split()
if __name__=='__main__':
    J=[(l,p) for l,p in nol1.sa.cc.paths() if l in SAMPLES]+([('TTbar',p) for p in sorted(glob.glob(TT))] if 'TTbar' in SAMPLES else [])
    if os.environ.get('PILOT'): J=[[q for q in J if q[0]==s][0] for s in SAMPLES]
    with Pool(NP) as P: R_=P.map(work,J,chunksize=1)
    out=f'{H}/../out/cands_{PAR}{"_pilot" if os.environ.get("PILOT") else ""}.csv'; w=csv.writer(open(out,'w')); w.writerow(HD); [w.writerows(r) for r in R_]; print('wrote',out,sum(map(len,R_)),'END ok')
