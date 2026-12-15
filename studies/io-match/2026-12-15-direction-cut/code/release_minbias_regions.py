"""Release L3 candidates (l3_pt > 3) per region and pT on the same 2750 odd MinBias events as the pull cut totals. NOT CHECKED."""
import uproot,numpy as np
from collections import Counter
c=Counter(); n=0
for l in open('studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt'):
    s,f=l.split()[:2]
    if s!='MinBias': continue
    a=uproot.open(f)['probe/t'].arrays(['evt','l3_pt','l3_eta'],library='np')
    for i in np.where(a['evt']%2==1)[0]:
        n+=1
        for p,e in zip(a['l3_pt'][i],abs(a['l3_eta'][i])):
            if p>3: c['barrel' if e<.83 else 'overlap' if e<1.24 else 'endcap','3-4' if p<4 else '4-5' if p<5 else '>5']+=1
print(n,sum(c.values()))
for r in('barrel','overlap','endcap'): print(r,sum(v for k,v in c.items() if k[0]==r),{k[1]:v for k,v in sorted(c.items()) if k[0]==r})
