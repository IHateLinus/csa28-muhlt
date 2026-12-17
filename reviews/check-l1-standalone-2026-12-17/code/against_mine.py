"""Checker's C1 and C2 against studies/io-match/2026-12-17-sa-with-track/out/bybin_odd.csv, all regions and pT bins."""
import csv; M='/home/users/yagil/csa28/exchange/muhlt/'; O=M+'reviews/check-l1-standalone-2026-12-17/check/out/'; g=lambda p:list(csv.DictReader(open(p))); pb={'all':'>3','3-4':'3-4','4-5':'4-5','5-10':'5-10','10-1e+09':'>10'}; cl=[('M1','release'),('M2','same_start'),('M3','track_start'),('M4','both_starts')]
A={(r['sample'],r['region'],r['tp_pt']):r for r in g(O+'C1.csv')}; B={(r['region'],r['pt']):r for r in g(O+'C2.csv')}; n=bad=0
for r in g(M+'studies/io-match/2026-12-17-sa-with-track/out/bybin_odd.csv'):
    k=pb[r['pT']]; q=A[r['sample'],r['region'],k] if r['sample']!='MinBias' else B[r['region'],k]
    for a,b in cl:
        x=int(q[a if r['sample']!='MinBias' else a+'_fake']); n+=1; bad+=x!=int(r[b])
        if x!=int(r[b]): print('differs',r['sample'],r['region'],k,a,x,r[b])
print('numbers compared',n,'different',bad)
