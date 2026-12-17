"""Checker's T1, T2, T5, T6 against my tables, row by row."""
import csv,numpy as np; M='/home/users/yagil/csa28/exchange/muhlt/'; C=M+'reviews/check-displaced-2026-12-17/check/out/'; O=M+'studies/io-match/2026-12-16-displaced-kf/out/'; g=lambda p:list(csv.DictReader(open(p)))
mp={'ours beam':'B1','pair free + pass 2':'B2','all free + pass 2':'B3','kf beam':'S1','kf':'S0','kfd':'S2'}; RG=['barrel','overlap','endcap']
for lab,G in(('displaced','GUN1'),('prompt','GUN2')):
    z=np.load(O+f'count-{lab}.npz'); R=z['R']; n=list(z['names']); rg=np.where(abs(R[:,1])<.83,0,np.where(abs(R[:,1])<1.24,1,2)); bad=tot=0; D={}
    for t,k in(('T1','found'),('T2','passing')):
        for r in g(C+t+'.csv'):
            if r['sample']!=G or r['method'] not in mp.values(): continue
            w=n.index([a for a,b in mp.items() if b==r['method']][0]); h=R[:,6]==(r['half']=='odd')
            if r['region'] in RG: h&=rg==RG.index(r['region'])
            if '-' in r['dxy']: lo,hi=map(float,r['dxy'].split('-')); h&=(abs(R[:,3])>=lo)&(abs(R[:,3])<hi)
            if t=='T1': h&=R[:,0]>3; v=(R[h,8+2*w]>0).sum()
            else: lo,hi=map(float,r['tp_pt'].split('-')); h&=(R[:,0]>=lo)&(R[:,0]<hi); v=(R[h,8+2*w]>float(r['above'])).sum()
            d=(v!=int(r[k]))or(h.sum()!=int(r['muons'])); tot+=1; bad+=d; D.setdefault(r['method'],[]).append(abs(int(v)-int(r[k])))
            if d and bad<6: print('differs',r,'mine',v,h.sum())
    print(G,'T1 T2 rows compared',tot,'different',bad,{a:(sum(x>0 for x in b),max(b)) for a,b in D.items()})
T5={(r['method'],r['segments'],r['pass'],r['L1'],int(r['above'])):(int(r['events']),int(r['events_with_not_real'])) for r in g(C+'T5.csv')}; bad=tot=0; print(sorted({k[1:4] for k in T5}))
for m,f in(('B2','rate2-cap30.csv'),('B3','rate-all-cap30.csv')):
    for r in g(O+f):
        if r['min_stations']!='2': continue
        for p in('first','second','either'):
            k=[x for x in T5 if x[0]==m and x[1][:3]==('all' if r['segments']=='all' else [y for y in {q[1] for q in T5} if y!='any' and not y.startswith('all')][0])[:3] and x[2]==p and (x[3]=='L1')==(r['L1']=='yes') and x[4]==int(r['cut'])]
            v=int(r[{'first':'pass1','second':'pass2','either':'either'}[p]]); tot+=1; bad+=T5[k[0]][0]!=v
            if T5[k[0]][0]!=v: print('T5 differs',k[0],T5[k[0]][0],'mine',v)
            if p=='either': tot+=1; bad+=T5[k[0]][1]!=int(r['either_not_real'])
print('T5 compared',tot,'different',bad)
