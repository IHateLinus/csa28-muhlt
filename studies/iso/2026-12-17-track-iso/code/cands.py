"""Muon candidates and their track isolation, one row per candidate. PU200, CMSSW_20_1_0_pre5, ntuple tree probe/t.
A. Yagil, 17 Dec 2026: "ISO: sum of track pT within dR < 0.3 of the muon, tracks with pT > 0.8 GeV, within |dz0| of the muon's z0,
muon track excluded. Report the sum divided by the muon track pT. Scan |dz0| at 0.05, 0.1, 0.2 cm."
Candidates = HLT tracks pT > 3, |eta| < 2.4, with muon segments: stations >= 1 for |eta| < 1.24, >= 2 above (one() of nol1.py, 2026-12-17-prompt-no-l1).
usage: cands.py <processes> <parity>   writes out/cands_<parity>.csv"""
import sys,os,csv,types; from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); NP=int(sys.argv[1]); PAR=int(sys.argv[2])
NL=os.path.expanduser('~/csa28/exchange/muhlt/studies/io-match/2026-12-17-prompt-no-l1/code'); sys.path.insert(0,NL); sys.argv=['x']
import nol1, numpy as np, uproot, awkward as ak
SAMPLES=tuple(os.environ.get('SAMPLES','WToMuNu ZMM BsToMuMu MinBias').split());   # even events: only the prompt samples, to derive the 99% cut
DZ=(0.05,0.1,0.2); R=0.3
class _np:   # FIXME: WToMuNu has no trackfit file, one() needs it only for the chi2/ndof column, which is not used here. Missing file -> chi2 = nan.
    def __getattr__(s,k): return getattr(np,k)
    def load(s,p,*a,**k):
        if p.endswith('.npz') and '/trackfit/' in p and not os.path.exists(p): print('WARNING no trackfit file, chi2 = nan:',p,flush=True); return {'T':np.zeros((0,7))}
        return np.load(p,*a,**k)
one=types.FunctionType(nol1.one.__code__,dict(nol1.one.__globals__,np=_np()))
def isb(i): i=abs(int(i)); return (i//100)%10==5 or (i//1000)%10==5   # b mesons 5xx, b baryons 5xxx
def work(j):
    l,p=j; _,par,n,T,_=one((l,p,PAR))
    a=uproot.open(p)['probe/t'].arrays('evt trk_pt trk_eta trk_phi trk_dz trk_tp trk_any_evt trk_any_bx tp_motherId tp_vx tp_vy tp_vz pumu_eta pumu_phi pumu_bx'.split(),cut=f'evt%2=={PAR}'); assert len(a)==n
    ae=np.abs(T[:,1]); k=(ae<2.4)&(((ae<1.24)&(T[:,7]>=1))|((ae>=1.24)&(T[:,7]>=2))); T=T[k]; rows=[]; nodup=0
    for x in T:
        e=int(x[0]); pt=np.asarray(a.trk_pt[e]); own=np.where(pt.astype(np.float32)==np.float32(x[3]))[0]
        if len(own)!=1: nodup+=1; continue   # FIXME: own track not unique by float32 pT, candidate dropped, counted in the log
        i=own[0]; eta=np.asarray(a.trk_eta[e]); phi=np.asarray(a.trk_phi[e]); dz=np.asarray(a.trk_dz[e])
        dp=np.mod(phi-phi[i]+np.pi,2*np.pi)-np.pi; d=np.hypot(eta-eta[i],dp); c=(d<R)&(pt>0.8); c[i]=False
        iso=[pt[c&(np.abs(dz-dz[i])<z)].sum()/pt[i] for z in DZ]
        near=c&(d<0.01)&(np.abs(pt/pt[i]-1)<0.1)   # possible duplicate of the muon track inside the cone
        tpi=int(a.trk_tp[e][i]); mo=int(a.tp_motherId[e][tpi]) if tpi>=0 else -999999
        tv=(float(a.tp_vx[e][tpi]),float(a.tp_vy[e][tpi]),float(a.tp_vz[e][tpi])) if tpi>=0 else (np.nan,)*3
        pe=np.asarray(a.pumu_eta[e]); pp=np.asarray(a.pumu_phi[e]); pb=np.asarray(a.pumu_bx[e])
        pu=bool(((np.hypot(pe-eta[i],np.mod(pp-phi[i]+np.pi,2*np.pi)-np.pi)<0.05)&(pb==0)).any()) if len(pe) else False
        if l in('WToMuNu','ZMM'): cl='prompt' if tpi>=0 and abs(mo) in(23,24) else 'none'
        elif l=='BsToMuMu': cl='bdecay' if tpi>=0 and isb(mo) else 'none'
        else: cl='pileup' if (tpi<0 and pu) else ('fake' if tpi<0 else 'none')   # MinBias
        ae_=np.asarray(a.trk_any_evt[e]); ab=np.asarray(a.trk_any_bx[e]); nint=len(np.unique(ae_[(ab==0)&(ae_>=0)]))
        rows.append([l,os.path.basename(p)[:-5],int(a.evt[e]),e,cl,mo,tpi,int(pu),float(pt[i]),float(eta[i]),float(phi[i]),float(dz[i]),int(x[7]),len(pt),nint,int(near.sum()),*tv,*iso])
    print(l,os.path.basename(p),'events',n,'candidates',len(T),'own track not unique',nodup,flush=True)
    return rows
HD='sample file evt ievt class tp_motherId trk_tp pileup_mu_dR005 pt eta phi z0 stations ntrk_pt08 n_interactions_with_tracks n_dup_in_cone tp_vx tp_vy tp_vz reliso_dz005 reliso_dz010 reliso_dz020'.split()
if __name__=='__main__':
    J=[(l,p) for l,p in nol1.sa.cc.paths() if l in SAMPLES]
    if len(sys.argv)>1 and os.environ.get('PILOT'): J=[[q for q in J if q[0]==s][0] for s in SAMPLES]
    with Pool(NP) as P: R_=P.map(work,J,chunksize=1)
    out=f'{H}/../out/cands_{PAR}{"_pilot" if os.environ.get("PILOT") else ""}.csv'; w=csv.writer(open(out,'w')); w.writerow(HD); [w.writerows(r) for r in R_]; print('wrote',out,sum(map(len,R_)),'END ok')
