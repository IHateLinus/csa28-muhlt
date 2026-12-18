"""b-decay efficiency at fixed prompt efficiency with prompt and b both at pT > 10 GeV (where the spectra overlap), odd half, for both input sets. usage: pt10.py"""
import pandas as pd,numpy as np; from scipy.stats import beta; O=__file__.rsplit('/code',1)[0]+'/out/'
def cp(k,n): lo=beta.ppf(.16,k,n-k+1) if k>0 else 0.; hi=beta.ppf(.84,k+1,n-k) if k<n else 1.; return f'{k}/{n} = {100*k/n:.1f}% (+{100*(hi-k/n):.1f} -{100*(k/n-lo):.1f})'
for X in('','_noadxy'):
    t=pd.read_csv(O+f'test_scores{X}.csv'); h=t.pt>10; p=t[h&(t.cls=='prompt')]; b=t[h&(t.cls=='b')]
    for c in [c for c in t.columns if c.startswith('score')]:
        sp=np.sort(p[c].values); n=len(sp)
        for tg in(.95,.98,.99):
            k=int(np.ceil(tg*n)); th=sp[n-k]; print(X or '_main',c[6:],f'{int(tg*100)}%','prompt',cp(int((p[c]>=th).sum()),n),' b',cp(int((b[c]>=th).sum()),len(b)))
    print(X or '_main','chi2/ndof<2.04 cut','prompt',cp(int((p.chi2ndof<2.04).sum()),len(p)),' b',cp(int((b.chi2ndof<2.04).sum()),len(b)))
