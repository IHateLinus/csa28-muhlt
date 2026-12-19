# Blind recompute, Part 2 (Q3): isolation classes, reliso_dz005 < 0.25.
import pandas as pd, numpy as np
I='/ceph/users/yagil/muhlt/check-id-iso-2026-12-18/'
def classes(df):
    s=df['sample']; c=df['class']; pdg=df['trk_any_pdg'].abs()
    mid=(df['tp_motherId'].abs()%1000)//10
    pumu=pdg==13
    return {
     'W/Z sample muons': ((s=='WToMuNu')|(s=='ZMM'))&(c=='prompt'),
     'ttbar W': (s=='TTbar')&(c=='W'),
     'ttbar b': (s=='TTbar')&(c=='b'),
     'ttbar c': (s=='TTbar')&(c=='c')&~(mid==44),
     'ttbar fakes': (s=='TTbar')&((c=='pileup')|(c=='fake'))&~pumu,
     'MinBias fakes': (s=='MinBias')&((c=='pileup')|(c=='fake'))&~pumu,
     'ttbar pileup muons': (s=='TTbar')&((c=='pileup')|(c=='fake'))&pumu,
     'MinBias pileup muons': (s=='MinBias')&((c=='pileup')|(c=='fake'))&pumu,
    }
for f in ['iso_odd.csv','iso_even.csv']:
    df=pd.read_csv(I+f)
    print('==',f,'rows',len(df))
    print(pd.crosstab(df['sample'],df['class']))
    print('evt odd fraction',(df['evt']%2==1).mean(),' reliso nan',df['reliso_dz005'].isna().sum(),' trk_any_pdg nan',df['trk_any_pdg'].isna().sum())
    for name,m in classes(df).items():
        n=int(m.sum()); k=int((m&(df['reliso_dz005']<0.25)).sum())
        p=k/n if n else np.nan; e=np.sqrt(p*(1-p)/n) if n else np.nan
        print(f'{name:22s} N {n:6d} pass {k:6d}  {100*p:6.2f} +- {100*e:5.2f} %')
    tc=df[(df['sample']=='TTbar')&(df['class']=='c')]
    print('ttbar c rows removed by motherId rule',int((((tc['tp_motherId'].abs()%1000)//10)==44).sum()), 'motherIds removed',sorted(tc.loc[((tc['tp_motherId'].abs()%1000)//10)==44,'tp_motherId'].unique()))
