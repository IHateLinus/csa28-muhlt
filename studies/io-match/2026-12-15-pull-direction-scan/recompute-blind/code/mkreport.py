import pandas as pd, numpy as np
O='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/check/out/'
rd=lambda f:pd.read_csv(O+f); sets=['K','M','R','T f=1','T f=0.99','T f=0.98','T f=0.95']
def md(h,rows): return '\n'.join(['| '+' | '.join(h)+' |','|'+'---|'*len(h)]+['| '+' | '.join(map(str,r))+' |' for r in rows])+'\n'
o=[]
t=rd('table1.csv')
for g,l in ((0,'All tracks'),(1,'Tagged tracks (in_tag = 1)')):
    o+=[f'### 1. {l}. BsToMuMu odd events, tp_pt > 3. MinBias 2750 odd events, track pT > 3\n',md(['set','muons k of n','efficiency','68% CP','background tracks','per event','68% bootstrap'],
     [(r.set,f'{r.k} of {r.n}',f'{r.eff:.4f}',f'{r.eff_lo:.4f} to {r.eff_hi:.4f}',r.bkg,f'{r.bkg_per_ev:.4f}',f'{r.b_lo:.4f} to {r.b_hi:.4f}') for r in t[t.tagged==g].itertuples()])]
t=rd('table2.csv')
def piv(fmt,nm):
    R=[]
    for (p,r),g in t.groupby(['ptbin','region'],sort=False):
        g=g.set_index('set').loc[sets]
        if p=='>200': continue
        R.append([p,r]+([int(g.n.iloc[0])] if nm=='mu' else [])+[fmt(z) for z in g.itertuples()])
    return md(['pT','region']+(['n'] if nm=='mu' else [])+sets,R)
o+=['### 2a. BsToMuMu muons found, k (efficiency, 68% CP interval, in %), true pT and true region\n',piv(lambda z:f'{z.k} ({100*z.eff:.1f}, {100*z.eff_lo:.1f} to {100*z.eff_hi:.1f})','mu'),
 '### 2b. MinBias background tracks found (per event times 1000, 68% bootstrap), track pT and track region\n',piv(lambda z:f'{z.bkg} ({1e3*z.bkg_per_ev:.1f}, {1e3*z.b_lo:.1f} to {1e3*z.b_hi:.1f})','b'),
 'The bin above 200 GeV has 0 BsToMuMu muons and 0 background tracks for every set, in all three regions. For 0 counts in 2750 events the bootstrap gives 0 to 0, which is no real interval. The 84% Poisson upper limit is 1.84 tracks, or 0.00067 per event.\n']
t=rd('table3.csv'); R=[]
for s,g in t.groupby('sample'): g=g.set_index('set').loc[sets]; R.append([s,int(g.n.iloc[0])]+[f'{z.k} ({100*z.eff:.1f}, {100*z.eff_lo:.1f} to {100*z.eff_hi:.1f})' for z in g.itertuples()])
o+=['### 3. Other signal samples, all tracks, odd events, tp_pt > 3, k (efficiency, 68% CP, in %)\n',md(['sample','n']+sets,R)]
t=rd('table4.csv'); o+=['### 4. Endcap own segments, all signal events, track pT < 5, track |eta| >= 1.24\n',md(['station','p bin (GeV)','entries','99.5% quantile of u','99% quantile of s'],[(r.st,r.pbin,int(r.entries),f'{r.q995_u:.3f}',f'{r.q99_s:.3f}') for r in t.itertuples()])]
for f,l in (('all','all tracks'),('tagged','tagged tracks')):
    t=rd(f'chosen_q_{f}.csv'); o+=[f'### Chosen q, {l}. Even reference muons, k at the chosen q in brackets\n',md(['pT','region','n even','k of R']+[f'f={x}' for x in ('1','0.99','0.98','0.95')],[[r['ptbin'],r['region'],r['n_even'],r['k_R']]+[f"{r['q f='+x]:g} ({r['k f='+x]})" for x in ('1','0.99','0.98','0.95')] for _,r in t.iterrows()])]
print('\n'.join(o))
