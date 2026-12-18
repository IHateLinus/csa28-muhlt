"""Muon candidates for the ID BDT, one row per candidate. usage: build.py <processes>
Candidates = HLT tracks pT > 3, |eta| < 2.4, matched to muon segments, stations >= 1 for |eta| < 1.24 and >= 2 above (nol1.one of io-match/2026-12-17-prompt-no-l1).
Joined to the ntuple track by event and equal float32 pT (trk_tp, trk_dxy, trk_nhits, trk_any_pdg, trk_any_evt) and to the HLT track fit file by lumi, evt and float32 pT (hits, lost, pixel, dxy, dxyerr).
Samples WToMuNu, ZMM, BsToMuMu, MinBias, both halves. Output out/cands.csv."""
import sys,os,glob,csv,numpy as np; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out')
NP=int(sys.argv[1]); sys.argv=['x']; sys.path.insert(0,H+'/../../../io-match/2026-12-17-prompt-no-l1/code'); import nol1; nol1.D=O+'/'   # trackfit files read from out/trackfit (links + WToMuNu)
import uproot,awkward as ak; from nol1 import sa
BR='lumi evt trk_pt trk_eta trk_tp trk_dxy trk_nhits trk_any_pdg trk_any_evt trk_any_bx tp_motherId tp_vx tp_vy pumu_pt pumu_eta pumu_phi pumu_mother'.split()
COL='sample parity file ev lumi evt eta phi pt q dz chi2ndof stations nhits dxy nfit_hits lost pixel fit_dxy fit_dxyerr trk_tp motherId tp_r any_pdg any_evt any_bx pumu_mother pumu_dr'.split()
def job(j):
    l,p,par=j; _,_,n,T,_=nol1.one(j); a=uproot.open(p)['probe/t'].arrays(BR,cut=f'evt%2=={par}'); assert len(a)==n
    F=np.load(f'{O}/trackfit/{l}__{os.path.basename(p)[:-5]}.npz')['T']; fit={(int(u[0]),int(u[1]),np.float32(u[2])):u for u in F}
    ae=np.abs(T[:,1]); k=(ae<2.4)&(((ae<1.24)&(T[:,7]>=1))|((ae>=1.24)&(T[:,7]>=2))); R=[]
    for x in T[k]:
        e=int(x[0]); pt=np.asarray(a.trk_pt[e],np.float32); i=np.where(pt==np.float32(x[3]))[0]
        if len(i)!=1: print('WARN join',l,os.path.basename(p),e,x[3],len(i)); continue   # FIXME a candidate without a unique ntuple track is dropped, counted in log
        i=i[0]; L,E=int(a.lumi[e]),int(a.evt[e]); u=fit.get((L,E,np.float32(x[3])))
        if u is None: print('WARN nofit',l,e); u=np.full(13,np.nan)
        tp=int(a.trk_tp[e][i]); mo=int(a.tp_motherId[e][tp]) if tp>=0 else 0; r=float(np.hypot(a.tp_vx[e][tp],a.tp_vy[e][tp])) if tp>=0 else -1
        pe,pp=np.asarray(a.pumu_eta[e]),np.asarray(a.pumu_phi[e]); pm,dr=0,9.
        if len(pe): d=np.hypot(pe-x[1],(pp-x[2]+np.pi)%(2*np.pi)-np.pi); j_=d.argmin(); pm,dr=int(a.pumu_mother[e][j_]),float(d[j_])
        R.append([l,par,os.path.basename(p)[:8],e,L,E,*x[1:8],int(a.trk_nhits[e][i]),float(a.trk_dxy[e][i]),u[7],u[8],u[9],u[10],u[11],tp,mo,r,int(a.trk_any_pdg[e][i]),int(a.trk_any_evt[e][i]),int(a.trk_any_bx[e][i]),pm,dr])
    return n,R,(l,par)
if __name__=='__main__':
    J=[(l,p,par) for l,p in sa.cc.paths() if l in('WToMuNu','ZMM','BsToMuMu','MinBias') for par in(0,1)]
    with Pool(NP) as P: Q=P.map(job,J,chunksize=1)
    w=csv.writer(open(O+'/cands.csv','w')); w.writerow(COL); N={}
    for n,R,key in Q: w.writerows(R); N[key]=N.get(key,0)+n
    for k in sorted(N): print('events',*k,N[k])
    print('candidates',sum(len(q[1]) for q in Q),'END ok')
