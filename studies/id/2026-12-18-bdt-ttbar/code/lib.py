"""Copied from 2026-12-17-bdt-quality/code/lib.py. Changed: classes with TTbar and Upsilon muon mothers, beam width in the dxy error.
Shared pieces for bdt.py, dists.py, dxy.py: candidate table with classes and the SA pT pull, counts with Clopper-Pearson errors, bins, plot text check."""
import os,glob,numpy as np,pandas as pd,matplotlib; from scipy.stats import beta
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.abspath(H+'/../out'); FS=20
MU=H+'/../../../io-match/2026-12-17-prompt-id/out/muons.npz'; SAD='/ceph/users/yagil/muhlt/sa-with-track-v1/'
NAME={'chi2ndof':'chi2/ndof','fit_hits':'hits','pixel':'pixel hits','strip':'strip hits','lost':'lost hits','stations':'muon stations','dt_st':'DT stations','csc_st':'CSC stations',
      'inner':'MB1 or ME1 matched','match_chi2':'matching chi2','max_pull':'largest pull','nseg_win':'segments in windows','seg_hits':'segment hits','seg_time':'segment time (ns)','pt_pull':'SA pT pull',
      'sdxy':'|dxy|/error','sdxy_bs':'|dxy|/error with beam width','pt':'pT','aeta':'|eta|'}
PT=[('3-5',3,5),('5-10',5,10),('10-20',10,20),('>20',20,1e9)]; RG=[('barrel <0.83',0,.83),('overlap 0.83-1.24',.83,1.24),('endcap 1.24-2.4',1.24,2.4)]
def pt_pull(d):
    """SA pT pull of muons.npz (kind 1 = L1 standalone with an HLT track), joined by event index and float32 pT. The event index of muons.npz counts events of one half
    over the files of sa-with-track-v1 in sorted order (nol1.py, prompt-id), rebuilt here from out/events_per_file.csv. Returns the pull (NaN when absent) and the join log."""
    ev=pd.read_csv(O+'/events_per_file.csv',header=None,names=['sample','parity','file','n']); z=np.load(MU); out=np.full(len(d),np.nan); kind0=np.full(len(d),np.nan); log=[]
    for (l,par),g in d.groupby(['sample','parity']):
        key=f'{l}_{par}'
        if key not in z.files: log.append(f'{key}: no muons.npz table, SA pT pull missing for {len(g)} candidates'); continue   # FIXME pull exists only for BsToMuMu, ZMM, MinBias
        st=sorted(os.path.basename(q)[:-4].split('__')[2] for q in glob.glob(f'{SAD}{l}__{par}__*.npz')); e=ev[(ev['sample']==l)&(ev.parity==par)].set_index('file').n
        assert sorted(e.index)==st, key
        off=dict(zip(st,np.r_[0,np.cumsum([e[s] for s in st])[:-1]])); gev=g.file.map(off).values+g.ev.values
        R=z[key]; idx={(int(r[0]),np.float32(r[3])):i for i,r in enumerate(R)}; hit=[idx.get((int(a),np.float32(p)),-1) for a,p in zip(gev,g.pt.values)]; hit=np.array(hit)
        ok=hit>=0; k1=ok.copy(); k1[ok]=R[hit[ok],7]==1; de=np.abs(R[hit[ok],1]-g.eta.values[ok]).max() if ok.any() else 0
        out[np.where(d.index.isin(g.index))[0][k1]]=R[hit[k1],5]; k0=ok.copy(); k0[ok]=R[hit[ok],7]==0; kind0[np.where(d.index.isin(g.index))[0][k0]]=R[hit[k0],5]
        log.append(f'{key}: {len(g)} candidates, {ok.sum()} found in muons.npz (kind 0: {int(k0.sum())}, kind 1: {int(k1.sum())}), muons.npz kind-1 rows {int((R[:,7]==1).sum())}, max |eta difference| of joined {de:.2g}')
    return out,kind0,log
def hadron(am):
    """b hadron and open-charm hadron from |pdg id|. Meson: thousands digit 0, quarks in the hundreds and tens digits. Baryon: heaviest quark in the thousands digit.
    b = b meson (hundreds 5, tens not 5) or b baryon (thousands 5). c = charm meson (hundreds 4, tens not 4) or charm baryon (thousands 4).
    Quarkonia (bb: 553..., cc: 443...) are neither, they are counted under 'other'."""
    am=np.asarray(am); th=(am//1000)%10; hu=(am//100)%10; te=(am//10)%10; mes=(th==0)&(am<100000)
    b=(mes&(hu==5)&(te!=5))|(th==5); c=(mes&(hu==4)&(te!=4))|(th==4); return b,c
CLS_DOC="""classes (column cls):
  prompt    WToMuNu or ZMM, matched (trk_tp) to a signal muon with mother |id| 23, 24, or 13 with production radius < 1 cm   [trained, prompt]
  ups       Upsilon1S, mother |id| 553, or 13 with production radius < 1 cm   [trained, prompt]
  ttW       TTbar, mother |id| 24   [trained, prompt]
  ttb       TTbar, b-hadron mother   [trained, non-prompt]
  ttc       TTbar, open-charm mother   [trained, non-prompt]
  fakepu    MinBias, no signal-event muon (trk_tp < 0)   [trained, non-prompt]. pileup muon if |trk_any_pdg| = 13, fake otherwise
  ttfakepu  TTbar, no signal-event muon (trk_tp < 0)   [trained, non-prompt]. pileup muon / fake as MinBias
  b         BsToMuMu, b-hadron mother (rule of the second pass)   [shown only]
  tt13      TTbar, mother |id| 13   [left out, counted]
  ttother   TTbar, signal-event muon with any other mother (0 = no generator mother, e.g. decay in flight; 15; quarkonia; light hadrons)   [left out, counted]
strict = W/Z with mother 23, 24 only. pumu = pileup muon (fakepu or ttfakepu with |trk_any_pdg| 13)."""
def load(verbose=True,src='cands_build.csv'):
    d=pd.read_csv(O+'/'+src); d['file']=d.file.astype(str)
    am=d.motherId.abs(); isb=(((am//100)%10==5)&(am<1000))|((am//1000)==5); WZ=d['sample'].isin(['WToMuNu','ZMM']); hs=d.trk_tp>=0; TT=d['sample']=='TTbar'; hb,hc=hadron(am.values)
    d['cls']=''; d.loc[WZ&hs&((am==23)|(am==24)|((am==13)&(d.tp_r<1))),'cls']='prompt'; d['strict']=WZ&hs&((am==23)|(am==24))
    d.loc[(d['sample']=='Upsilon1S')&hs&((am==553)|((am==13)&(d.tp_r<1))),'cls']='ups'; d.loc[(d['sample']=='BsToMuMu')&hs&isb,'cls']='b'; d.loc[(d['sample']=='MinBias')&~hs,'cls']='fakepu'
    d.loc[TT&hs&(am==24),'cls']='ttW'; d.loc[TT&hs&hb,'cls']='ttb'; d.loc[TT&hs&hc,'cls']='ttc'; d.loc[TT&~hs,'cls']='ttfakepu'; d.loc[TT&hs&(am==13),'cls']='tt13'
    d.loc[TT&hs&~((am==24)|(am==13)|hb|hc),'cls']='ttother'
    d['pumu']=d.cls.isin(['fakepu','ttfakepu'])&(d.any_pdg.abs()==13); d['aeta']=d.eta.abs(); d['strip']=d.fit_hits-d.pixel; d['sdxy']=d.fit_dxy.abs()/d.fit_dxyerr
    # beam width added to the dxy error, per event, from offlineBeamSpot of the raw files (beamspot.py)
    bs=pd.read_csv(O+'/beamspot.csv').drop_duplicates(['sample','lumi','evt']); n0=len(d); d=d.merge(bs[['sample','lumi','evt','wx_cm','wy_cm','x0_cm','y0_cm']],on=['sample','lumi','evt'],how='left'); assert len(d)==n0
    nb=int(d.wx_cm.isna().sum()); assert nb==0,f'{nb} candidates without beam spot'
    d['dxyerr_bs']=np.sqrt(d.fit_dxyerr**2+(d.wx_cm*np.sin(d.phi))**2+(d.wy_cm*np.cos(d.phi))**2); d['sdxy_bs']=d.fit_dxy.abs()/d.dxyerr_bs
    d['pt_pull'],d['pt_pull_kind0'],log=pt_pull(d)
    if verbose: print('\n'.join(log)); print(CLS_DOC); print('candidates per sample, parity, class:'); print(d.groupby(['sample','parity','cls']).size().to_string())
    return d
def cp(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    lo=beta.ppf(.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(.84,k+1,n-k) if k<n else 1.; return k/n,lo,hi
def fmt(k,n):
    p,lo,hi=cp(k,n); return f'{k}/{n} = {100*p:.1f}% (+{100*(hi-p):.1f} -{100*(p-lo):.1f})' if n else '0/0'
def cnt(passed,m): m=np.asarray(m,bool); return int(np.asarray(passed)[m].sum()),int(m.sum())
def check_text(f):
    for tx in f.findobj(matplotlib.text.Text):
        if tx.get_text(): assert tx.get_fontsize()*96/72>=24,(tx.get_text(),tx.get_fontsize())   # >= 24 px with the 960 px wide plot at half a 1920 px slide
