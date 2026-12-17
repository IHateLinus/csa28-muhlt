"""Tables for the slides, odd events, by pT and region. usage: bybin.py    ours from the aug files (total.py rules, window 2, no chi2 cut), release and same-start from 2026-12-17-l1-threshold/out/count.csv"""
import sys; sys.argv=['x','odd']; import total as t,csv; from derive import *; N=t.N
PB=[(3,4),(4,5),(5,10),(10,1e9)]; LB=['3-4','4-5','5-10','10-1e+09']; RGN=['all','barrel','overlap','endcap']; Z={(r['sample'],r['region'],r['pT'],r['method']):(int(r['total']),int(r['found_or_fakes'])) for r in csv.DictReader(open(H+'/../../2026-12-17-l1-threshold/out/count.csv')) if r['half']=='odd'}
w=csv.writer(open(H+'/../out/bybin_odd.csv','w')); hd='sample region pT total release same_start track_start both_starts'.split(); w.writerow(hd); print(*hd,sep=' | ')
for l in('BsToMuMu','ZMM','MinBias'):
    a=t.run(l,False,1,False,False); b=t.run(l,False,2,False); R=N.C[l]['mu']
    for gi,g in enumerate(RGN):
        for lb,(lo,hi) in zip(['all']+LB,[(3,1e9)]+PB):
            if l!='MinBias': h=(R[:,3]>=lo)&(R[:,3]<hi)&((gi==0)|(reg(R[:,1])==gi-1)); u=[int((a[0]&h).sum()),int((b[0]&h).sum())]
            else: u=[int(((m[:,4]>0)&(m[:,3]>=lo)&(m[:,3]<hi)&((gi==0)|(reg(m[:,1])==gi-1))).sum()) for m in(a,b)]
            z=lambda q:Z[l,g,lb,q]; r=[l,g,lb,z('release')[0],z('release')[1],z('same start')[1],*u]; assert z('2 GeV')[1]==u[0],(r,z('2 GeV')); w.writerow(r); print(*r,sep=' | ')
