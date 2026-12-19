"""Isolation and impact parameter together, per class, odd half. NOT CHECKED until the blind check.
A. Yagil, 19 Dec 2026, read 12:33 PT: "chedk iso+IP".
Isolation: reliso_dz005 < 0.25 (decided 19 Dec 12:02 PT), from the relabelled table of 2026-12-19-iso-cut-0.25 (one pileup rule, J/psi out of c).
Impact parameter: |dxy|/error' < 3, error' = track dxy error with the beam width added in quadrature (sdxy_bs of the ID study, studies/id/2026-12-18-bdt-ttbar).
Join of the two tables by sample, file, evt, pT rounded to 1e-4, as joincheck.py of 2026-12-19-iso-cut-0.25 (all 2703 rows join, same class).
usage: isoip.py > ../out/isoip.log. Output out/isoip_odd.csv."""
import os,sys,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../'
src=open(S+'iso/2026-12-19-iso-cut-0.25/code/recount.py').read().split('rows=[]')[0]
sys.argv=['x']; __file__=S+'iso/2026-12-19-iso-cut-0.25/code/recount.py'; exec(src)   # gives o (odd, relabelled), ROWS, CUT
sys.path.insert(0,S+'id/2026-12-18-bdt-ttbar/code'); import lib
d=lib.load(verbose=False); d=d[d.parity==1].copy(); ek='evt' if 'evt' in d.columns else 'ev'
d['k']=d['sample']+'|'+d.file.astype(str)+'|'+d[ek].astype(str)+'|'+d.pt.round(4).astype(str)
o['k']=o['sample']+'|'+o.file.astype(str)+'|'+o.evt.astype(str)+'|'+o.pt.round(4).astype(str)
assert not d.k.duplicated().any(), 'ID key not unique'
j=o.merge(d[['k','sdxy_bs']],on='k',how='left')
assert len(j)==len(o)
def err(k,n): p=k/n; return 100*p,100*np.sqrt(p*(1-p)/n)
rows=[]
print(f'{"class":28s} {"N":>5s} | iso < {CUT} | IP < 3 | both | removed by IP after iso')
for lab,h in ROWS:
    h=h.values; x=j[h]; n=len(x)
    assert x.sdxy_bs.notna().all(), lab+' has rows without an ID match'
    iso=(x.reliso_dz005<CUT).values; ip=(x.sdxy_bs<3).values; b=iso&ip
    r=[lab,n,int(iso.sum()),int(ip.sum()),int(b.sum())]; rows.append(r)
    f=lambda k:'%5d %5.1f +- %.1f%%'%(k,*err(k,n))
    print(f'{lab:28s} {n:5d} | {f(r[2])} | {f(r[3])} | {f(r[4])} | {int(iso.sum()-b.sum())} of {int(iso.sum())}')
T=pd.DataFrame(rows,columns=['class','N','pass_iso','pass_ip','pass_both']); T.to_csv(H+'/../out/isoip_odd.csv',index=False)
print('END ok')
