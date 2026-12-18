import pandas as pd, numpy as np
D='/ceph/users/yagil/muhlt/check-id-iso-2026-12-18/'
idc=pd.read_csv(D+'id_cands.csv'); ie=pd.read_csv(D+'iso_even.csv'); io=pd.read_csv(D+'iso_odd.csv')
print('### impossible / missing values')
for n,d in [('iso_even',ie),('iso_odd',io)]:
    r=d.reliso_dz005
    print(n,'reliso nan',r.isna().sum(),'neg',(r<0).sum(),'inf',np.isinf(r).sum(),'max',r.max(),'pt<=0',(d.pt<=0).sum(),'pt min',d.pt.min(),'pt<3',(d.pt<3).sum(),'|eta| max',d.eta.abs().max())
for c in ['score_selected','chi2ndof','fit_dxy','fit_dxyerr','pt','phi','eta']:
    v=idc[c]; print('id',c,'nan',v.isna().sum(),'inf',np.isinf(v).sum(),'min',v.min(),'max',v.max())
print('id fit_dxyerr<=0',(idc.fit_dxyerr<=0).sum(),' chi2ndof<0',(idc.chi2ndof<0).sum(), ' pt<3',(idc.pt<3).sum())
print('id cls NaN by sample/parity'); print(pd.crosstab(idc[idc.cls.isna()]['sample'],idc[idc.cls.isna()].parity))
print('id pumu values by cls'); print(pd.crosstab(idc.cls.fillna('NaN'),idc.pumu.astype(str)))
print('id strict by cls'); print(pd.crosstab(idc.cls.fillna('NaN'),idc.strict.astype(str)))
print('### duplicates on candidate key')
k_id=['sample','file','evt','pt','eta','phi']; k_iso=['sample','file','evt','pt','eta','phi']
for n,d,k in [('id',idc,k_id),('iso_even',ie,k_iso),('iso_odd',io,k_iso)]:
    dup=d[d.duplicated(k,keep=False)]
    print(n,'rows sharing key',len(dup),'; of which with different class', dup.groupby(k)[('cls' if n=='id' else 'class')].nunique().gt(1).sum())
    # near duplicates: same event, same charge-less track within 1e-4 in pt eta phi
    d2=d.assign(ptr=d.pt.round(3),etar=d.eta.round(3),phir=d.phi.round(3))
    print(n,' near-dups (pt,eta,phi rounded 1e-3):',d2.duplicated(['sample','file','evt','ptr','etar','phir'],keep=False).sum())
print('### events in both halves / across even-odd')
for s in idc['sample'].unique():
    e=set(map(tuple,idc[(idc['sample']==s)&(idc.parity==0)][['file','evt']].values)); o=set(map(tuple,idc[(idc['sample']==s)&(idc.parity==1)][['file','evt']].values))
    print(' id',s,'events even',len(e),'odd',len(o),'overlap',len(e&o))
e=set(map(tuple,ie[['sample','file','evt']].values)); o=set(map(tuple,io[['sample','file','evt']].values)); print(' iso event overlap even/odd',len(e&o))
print('### cross-table: id rows vs iso rows by (sample,file,evt,pt rounded 1e-4)')
def key(d): return d.assign(k=d['sample']+'|'+d.file+'|'+d.evt.astype(str)+'|'+d.pt.round(4).astype(str))
I=key(idc); S=key(pd.concat([ie.assign(parity=0),io.assign(parity=1)]))
m=I.merge(S[['k','class','reliso_dz005']],on='k',how='outer',indicator=True)
print(m._merge.value_counts())
print(pd.crosstab(m['cls'].fillna('NaN'),m['class'].fillna('NaN')))
mm=m[m._merge=='both']
odd=mm[(mm.cls.isin(['fakepu','ttfakepu']))]
odd=odd.assign(pumu_s=odd.pumu.astype(str))
print('fakepu/ttfakepu: pumu vs iso class'); print(pd.crosstab([odd.cls,odd.pumu_s],odd['class']))
bad=odd[((odd.pumu_s=='True')&(odd['class']!='pileup'))|((odd.pumu_s=='False')&(odd['class']!='fake'))]
print('disagreeing rows',len(bad)); print(bad[['sample','parity','evt','pt','eta','cls','pumu','class','any_pdg','any_evt','trk_tp','motherId']].to_string())
print('### pT spectra per class (quantiles 0,10,50,90,100), odd')
for n,d,c in [('id',idc[idc.parity==1],'cls'),('iso_odd',io,'class'),('iso_even',ie,'class')]:
    g=d.groupby(['sample',c]).pt.describe(percentiles=[.1,.5,.9])[['count','min','10%','50%','90%','max']]
    print(n); print(g.round(2).to_string())
print('### even vs odd class fractions (id), counts')
print(pd.crosstab(idc.cls.fillna('NaN'),idc.parity))
print('### iso reliso==0 fraction and ntrk_pt08 per class, odd')
print(io.groupby(['sample','class']).agg(N=('pt','size'),f0=('reliso_dz005',lambda x:(x==0).mean()),ntrk=('ntrk_pt08','median')).round(3).to_string())
print('### ntrk_pt08 constant per event?', (io.groupby(['sample','file','evt']).ntrk_pt08.nunique()>1).sum(), (ie.groupby(['sample','file','evt']).ntrk_pt08.nunique()>1).sum())
