"""Copied from 2026-12-17-bdt-quality/code/build.py, only change: TTbar jobs added.
Muon candidates for the quality ID BDT, one row per candidate. usage: build.py <processes>
Candidates as 2026-12-17-bdt/code/build.py: HLT tracks pT > 3, |eta| < 2.4, matched to muon segments (z table scale 0.95, direction cut, segment time cut),
stations >= 1 for |eta| < 1.24 and >= 2 above. The matching is the same calls as one() of io-match/2026-12-17-prompt-no-l1/code/nol1.py (copied lines marked SAME),
extended here to keep, per track, the pulls of its matched segments.
Samples WToMuNu, ZMM, BsToMuMu, MinBias, Upsilon1S, TTbar (2026-12-18-bdt-ttbar), both halves. Output out/cands_build.csv (bdt.py adds classes, beam spot and scores and writes out/cands.csv).
Matching quantities, from the segments that pass the windows and the time cut (k of nol1.one):
  stations      number of stations with a matched segment (= ns of nol1.one)
  dt_st, csc_st number of DT and CSC stations among them
  inner         1 if MB1 or ME1 has a matched segment, else 0
  best segment  per matched station, the segment with the smallest px^2+py^2+ax^2+ay^2 (py, ay only where the segment measures y, else 0 in match.py)
  match_chi2    sum of squared pulls over the best segments / number of pulls used (2 per segment, 4 if it measures y)
  max_pull      largest single pull among the best segments
  nseg_win      number of segments of the event inside this track's windows (all passing segments, more than one per station counted)
  seg_hits      mean number of hits (ms_nhit) of the best segments   [found in the ntuple, added]
  seg_time      largest |segment time - offset| (ns) among the best segments with a time (DT time > -998 and != 0, CSC any), NaN if none   [found in the ntuple, added]
Track fit (HLT hltGeneralTracks, trackfit files, joined by lumi, evt, float32 pT): chi2/ndof, valid hits, lost hits, valid pixel hits, dxy, dxy error, q/p error.
Truth: trk_tp -> tp_motherId, tp production radius; trk_any_pdg for candidates without a signal-event particle."""
import sys,os,glob,csv,numpy as np; from multiprocessing import Pool; H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out')
NP=int(sys.argv[1]); sys.argv=['x']; sys.path.insert(0,H+'/../../../io-match/2026-12-17-prompt-no-l1/code'); import nol1; nol1.D=O+'/'
import uproot,awkward as ak; from nol1 import sa,m,mn,TN,OFF,WT,f,BR,BX
TB='lumi evt trk_pt trk_tp trk_dxy trk_nhits trk_any_pdg trk_any_evt tp_motherId tp_vx tp_vy ms_nhit'.split()
COL=('sample parity file ev lumi evt eta phi pt q dz chi2ndof stations dt_st csc_st inner match_chi2 max_pull nseg_win seg_hits seg_time '
     'nhits fit_hits lost pixel fit_dxy fit_dxyerr qoverp_err trk_tp motherId tp_r any_pdg any_evt').split()
def job(j):
    l,p,par=j; a=uproot.open(p)['probe/t'].arrays(sorted(set(BR)|set(BX)|set(TB)),cut=f'evt%2=={par}'); n=len(a)
    # SAME as nol1.one
    S=m.segments(a); dt=S['st']<4; tm=f(a.ms_time); good=~dt|((tm>-998)&(tm!=0)); ok=~good|(np.abs(tm-np.where(dt,OFF[1],OFF[0]))<WT); rp=lambda b:np.repeat(np.arange(n),m.num(a[b]))
    t=np.c_[rp('trk_pt'),f(a.trk_eta),f(a.trk_phi),f(a.trk_pt),f(a.trk_q),f(a.trk_dz)]; q=mn.pairs(a,TN); k=mn.passes(q,float(TN['scale']),TN['D'])&ok[q['m']]; ns=mn.nst(mn.mask(q,k))
    F=np.load(f'{O}/trackfit/{l}__{os.path.basename(p)[:-5]}.npz')['T']; fit={(int(u[0]),int(u[1]),np.float32(u[2])):u for u in F}
    # matched segments of each track
    T_,M_,S_=q['t'][k],q['m'][k],q['s'][k]; my=q['my'][k]; P4=np.c_[q['px'][k],q['py'][k],q['ax'][k],q['ay'][k]]; s2=(P4**2).sum(1); npl=np.where(my,4,2)
    nh=f(a.ms_nhit); tsel=np.where(dt,OFF[1],OFF[0]); dtm=np.where((~dt)|((tm>-998)&(tm!=0)),np.abs(tm-tsel),np.nan)
    o=np.lexsort((s2,S_,T_)); T_,M_,S_,P4,s2,npl=[x[o] for x in(T_,M_,S_,P4,s2,npl)]
    nwin=np.bincount(T_,minlength=len(t))
    first=np.r_[True,(T_[1:]!=T_[:-1])|(S_[1:]!=S_[:-1])]; bT,bM,bS,bP,b2,bn=[x[first] for x in(T_,M_,S_,P4,s2,npl)]   # best segment per track and station
    L=len(t); chi=np.bincount(bT,b2,L)/np.maximum(np.bincount(bT,bn,L),1); mx=np.zeros(L); np.maximum.at(mx,bT,bP.max(1))
    dts=np.bincount(bT,bS<4,L); css=np.bincount(bT,bS>=4,L); inn=np.zeros(L,int); inn[bT[(bS==0)|(bS==4)]]=1
    sh=np.bincount(bT,nh[bM],L)/np.maximum(np.bincount(bT,minlength=L),1); st_=np.full(L,np.nan); v=np.isfinite(dtm[bM]); st_[:]=-1; np.maximum.at(st_,bT[v],dtm[bM][v]); st_[st_<0]=np.nan
    assert (dts+css==ns).all()
    ae=np.abs(t[:,1]); sel=np.where((t[:,3]>3)&(ae<2.4)&(((ae<1.24)&(ns>=1))|((ae>=1.24)&(ns>=2))))[0]; R=[]
    for i_ in sel:
        x=t[i_]; e=int(x[0]); pt=np.asarray(a.trk_pt[e],np.float32); i=np.where(pt==np.float32(x[3]))[0]
        if len(i)!=1: print('WARN join',l,os.path.basename(p),e,x[3],len(i)); continue   # FIXME a candidate without a unique ntuple track is dropped, counted in log
        i=i[0]; Lu,E=int(a.lumi[e]),int(a.evt[e]); u=fit.get((Lu,E,np.float32(x[3])))
        if u is None: print('WARN nofit',l,e); u=np.full(13,np.nan)
        tp=int(a.trk_tp[e][i]); mo=int(a.tp_motherId[e][tp]) if tp>=0 else 0; r=float(np.hypot(a.tp_vx[e][tp],a.tp_vy[e][tp])) if tp>=0 else -1
        R.append([l,par,os.path.basename(p)[:-5],e,Lu,E,*x[1:6],u[5]/max(u[6],1),int(ns[i_]),int(dts[i_]),int(css[i_]),int(inn[i_]),chi[i_],mx[i_],int(nwin[i_]),sh[i_],st_[i_],
                  int(a.trk_nhits[e][i]),u[7],u[8],u[9],u[10],u[11],u[12],tp,mo,r,int(a.trk_any_pdg[e][i]),int(a.trk_any_evt[e][i])])
    return n,R,(l,par,os.path.basename(p)[:-5])
if __name__=='__main__':
    J=[(l,p,par) for l,p in sa.cc.paths() if l in('WToMuNu','ZMM','BsToMuMu','MinBias','Upsilon1S') for par in(0,1)]
    J+=[('TTbar',p,par) for p in sorted(glob.glob('/ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValTTbar_14TeV/*.root')) for par in(0,1)]   # TTbar is not in sa.cc.paths(), passed here (as asked)
    if os.environ.get('PILOT'): J=[x for x in J if x[0]=='TTbar' and os.path.exists(f'{O}/trackfit/TTbar__{os.path.basename(x[1])[:-5]}.npz')][:2]
    with Pool(NP) as P: Q=P.map(job,J,chunksize=1)
    w=csv.writer(open(O+('/cands_pilot.csv' if os.environ.get('PILOT') else '/cands_build.csv'),'w')); w.writerow(COL); N={}
    for n,R,key in Q: w.writerows(R); N[key[:2]]=N.get(key[:2],0)+n
    csv.writer(open(O+'/events_per_file.csv','w')).writerows([q[2]+(q[0],) for q in Q])   # sample parity file events, for the join to muons.npz
    for k_ in sorted(N): print('events',*k_,N[k_])
    print('candidates',sum(len(q[1]) for q in Q),'END ok')
