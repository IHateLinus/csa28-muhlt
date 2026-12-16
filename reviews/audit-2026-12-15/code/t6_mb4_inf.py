"""Audit test 6. Effect of the MB4 cells whose pull cut is 'inf' (3-4 GeV, no derivation entries): any MB4 segment within 50 cm passes.
Own short implementation of the pull cut T f=0.99 on the extracted v13 tables. Odd events, track pT > 3, >= 2 stations."""
import pandas as pd,numpy as np
R='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-pull-direction-scan/'
C=pd.read_csv(R+'recompute-blind/out/cuts_T_f0.99_all.csv')
cut={(r.ptbin,r.region,r.det,r.st):(r.Cs,r.Ct) for r in C.itertuples()}
for which in ('minbias','signal'):
    S=pd.read_csv(R+f'out/run-20261215-1320/{which}/segments_pd.csv.gz')
    if which=='signal': S=S[S['sample']=='BsToMuMu']
    S=S[(S.evt%2==1)&(S.trk_pt>3)].copy()
    pt=S.trk_pt.values; ae=S.trk_eta.abs().values
    S['b']=np.select([pt<4,pt<5,pt<10,pt<200],['3-4','4-5','5-10','10-200'],'>200'); S['r']=np.select([ae<.83,ae<1.24],['barrel','overlap'],'endcap')
    c=np.array([cut[k] for k in zip(S.b,S.r,S.det,S.st)])
    px=np.where(S.pullx<=-998,999,S.pullx.abs()); py=np.where(S.pully<=-998,999,S.pully.abs())
    ok=(px<c[:,0])&((S.measy.values==0)|(py<c[:,1]))
    S['key']=S['sample']+'|'+S['file']+'|'+S.ev.astype(str)+'|'+S.trk.astype(str); S['si']=(S.det-1)*4+S.st
    def nfound(mask):
        u=S[mask][['key','si','b','r']].drop_duplicates(['key','si']); n=u.groupby('key').si.nunique(); return set(n[n>=2].index)
    allf=nfound(ok); free=np.isinf(c[:,0]); nof=nfound(ok&~free)
    trk=S.drop_duplicates('key').set_index('key')
    lost=allf-nof
    print(which,'tracks found',len(allf),'| found without the stations that have an infinite x cut',len(nof),'| difference',len(lost),
          '| rows passing through an infinite x cut',int((ok&free).sum()))
    print('   lost by cell',trk.loc[list(lost)].groupby(['b','r']).size().to_dict() if lost else {})
    if which=='signal':
        own=S[(S.cls==1)]; print('   of the difference, prompt-muon tracks',len(lost & set(own.key)))
