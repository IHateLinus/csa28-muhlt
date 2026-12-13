# barrel-loss-v2: categories with denominators, from out/all/<sample>_permuon.csv (analyse.py on all events) and _sa.csv.
# Categories, per prompt barrel truth muon (|eta| < 0.83, the first-look selection), in this order:
#   C1 fewer than 2 chambers with an in-time GMT stub of the muon  (KMTF needs >= 2 stubs: KMTF.cc:367,387,407 and the masks)
#   C2 >= 2 such chambers, but no KMTF prompt track carries a stub of the muon
#   C3 a KMTF prompt track (and final SA) carries a stub of the muon
# found = released SA within dR 0.1 of the truth position at MB2 (else MB1), first-look rule.
import sys, numpy as np, pandas as pd
pd.set_option('display.width', 250)
for p in sys.argv[1:]:
    P = pd.read_csv(p + '_permuon.csv')
    P['cat'] = np.where(P.n_ch_stub < 2, 'C1_lt2stubs', np.where(P.n_kmtf_prompt == 0, 'C2_noPromptTrack', 'C3_ownSA'))
    print('=====', p, 'muons', len(P), 'found', int(P.found.sum()), 'lost', int((~P.found).sum()))
    print(pd.crosstab(P.cat, P.found, margins=True).to_string())
    # SA cleaner: KMTF prompt with own stubs but no final SA with own stubs?
    print('own KMTF prompt but no own final SA (rerun):', int(((P.n_kmtf_prompt > 0) & (P.n_sa_prompt == 0)).sum()),
          ' stored:', int(((P.n_kmtf_prompt > 0) & (P.n_sa_prompt_stored == 0)).sum()))
    P['aeta'] = P.eta.abs()
    P['ebin'] = pd.cut(P.aeta, [0, 0.15, 0.22, 0.4, 0.7, 0.83])
    P['noMB34sim'] = ~P.sim_stations.astype(str).str.contains('3') & ~P.sim_stations.astype(str).str.contains('4')
    print(P.groupby('ebin', observed=True).agg(n=('found', 'size'), lost=('found', lambda x: int((~x).sum())),
          C1=('cat', lambda x: int((x == 'C1_lt2stubs').sum())), C2=('cat', lambda x: int((x == 'C2_noPromptTrack').sum())),
          C3lost=('cat', lambda x: int(((x == 'C3_ownSA') & ~P.loc[x.index, 'found']).sum())),
          no_MB3_MB4_simhits=('noMB34sim', 'sum')).to_string())
    # stubs only in MB1 and MB2 (two chambers): prompt track efficiency
    two = P[(P.n_ch_stub == 2)]
    print('muons with exactly 2 stub chambers:', len(two), ' with own KMTF prompt:', int((two.n_kmtf_prompt > 0).sum()),
          ' with own KMTF displaced:', int((two.n_kmtf_displaced > 0).sum()))
    print('  of them stations from sim set "12" only:', int((two.sim_stations.astype(str) == '12').sum()),
          ' with own prompt:', int(((two.sim_stations.astype(str) == '12') & (two.n_kmtf_prompt > 0)).sum()))
    P.to_csv(p + '_permuon_cat.csv', index=False)
    # rerun reproduces stored SA prompt?
    s = pd.read_csv(p + '_sa.csv')
    a = s[s.coll == 'sa_prompt_KTHETA'][['run', 'lumi', 'evt', 'pt', 'eta', 'phi']].round(3).sort_values(['run', 'lumi', 'evt', 'pt', 'eta', 'phi']).reset_index(drop=True)
    b = s[s.coll == 'sa_prompt_HLT'][['run', 'lumi', 'evt', 'pt', 'eta', 'phi']].round(3).sort_values(['run', 'lumi', 'evt', 'pt', 'eta', 'phi']).reset_index(drop=True)
    print('rerun SA prompt', len(a), 'stored', len(b), 'identical (pt, eta, phi):', a.equals(b))
