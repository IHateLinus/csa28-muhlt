"""Checker's H1 (odd) and M1 against my tables. compare.py table for A1, A all, D2, D all, A2 Q; three-stations count.py for P, Q, R and MinBias."""
import csv,numpy as np; M='/home/users/yagil/csa28/exchange/muhlt/'; I=M+'studies/io-match/'; C=M+'reviews/check-three-stations-2026-12-17/check/out/'; g=lambda p:list(csv.DictReader(open(p))); pb=lambda s:'>3' if s=='3-100' else s; tot=bad=0
H={(r['sample'],r['region'],r['dxy'],r['count'],r['tp_pt'],r['object']):int(r['n']) for r in g(C+'H1.csv') if r['events']=='odd'}; S={'displaced':'GUN1','prompt':'GUN2'}
def cmp(k,v):
    global tot,bad
    if k in H:
        tot+=1; bad+=H[k]!=v
        if H[k]!=v and bad<12: print('differs',k,'checker',H[k],'mine',v)
for r in g(I+'2026-12-17-offline-with-inout/out/compare.csv'):
    for o,c in(('A1','ours in-out'),('A2_Q','ours standalone'),('A_all_Q','ours all'),('D2','off standalone'),('D_all','off all'),('D1a','off in-out prompt set')): cmp((S[r['sample']],r['region'],'all' if r['dxy']=='0-99' else r['dxy'],{'found':'found','above 20':'pt>20'}[r['what']],pb(r['pT']),o),int(r[c]))
for r in g(I+'2026-12-17-three-stations/out/count.csv'):
    if r['L1']=='no' and r['what']!='above 10':
        for o,c in(('A2_P','now'),('A2_Q','p2>=3'),('A2_R','all>=3'),('D2','offline')): cmp((S[r['sample']],r['region'],'all' if r['dxy']=='0-99' else r['dxy'],{'found':'found','above 20':'pt>20'}[r['what']],pb(r['pT']),o),int(r[c]))
print('guns, numbers compared',tot,'different',bad); tot=bad=0; K={(r['form'],r['candidates'],r['pt_above'],r['version']):int(r['n']) for r in g(C+'M1.csv')}
for r in g(I+'2026-12-17-three-stations/out/minbias.csv'):
    f='0' if r['segments']=='all' else '1'
    for v,c in(('P','now'),('Q','p2>=3'),('R','all>=3')):
        a=[(K[f,'with_l1sa' if r['L1']=='yes' else 'any',r['cut'],v],int(r[c]))]+([(K[f,'not_real',r['cut'],v],int(r['not_real_'+c]))] if r['L1']=='no' else [])
        for x,y in a: tot+=1; bad+=x!=y
print('MinBias, numbers compared',tot,'different',bad)
