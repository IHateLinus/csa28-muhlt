"""Checker's G1 and M1 against my compare-*.npz and minbias-kf.csv."""
import csv,numpy as np; M='/home/users/yagil/csa28/exchange/muhlt/'; O=M+'studies/io-match/2026-12-17-kalman-on-ours/out/'; C=M+'reviews/check-kalman-2026-12-17/check/out/'; g=lambda p:list(csv.DictReader(open(p)))
D={k:np.load(O+f'compare-{s}.npz') for k,s in(('GUN1','gun50'),('GUN2','prompt'))}; RG=['barrel','overlap','endcap']; NM={'A':'ours','B':'KF slots-kf1','D':'offline'}; tot=bad=0
for r in g(C+'G1.csv'):
    z=D[r['sample']]; R=z['R']; w=list(z['names']).index(NM[r['method']]); h=R[:,4]==(r['half']=='odd'); e=abs(R[:,1])
    if r['region'] in RG: h&=np.where(e<.83,0,np.where(e<1.24,1,2))==RG.index(r['region'])
    if r['dxy'][:1].isdigit(): lo,hi=map(float,r['dxy'].split('-')); h&=(R[:,3]>=lo)&(R[:,3]<hi)
    if r['tp_pt'][:1].isdigit(): lo,hi=map(float,r['tp_pt'].split('-')); h&=(R[:,0]>=lo)&(R[:,0]<hi)
    p=R[h,5+2*w]; v=[h.sum(),(p>0).sum(),(p>10).sum(),(p>20).sum(),(p>30).sum()]; q=[int(r[k]) for k in('muons','found','gt10','gt20','gt30')]
    for a,b in zip(v,q):
        tot+=1; bad+=a!=b
        if a!=b and bad<8: print('differs',r['sample'],r['half'],r['dxy'],r['tp_pt'],r['region'],r['method'],a,b)
print('G1 numbers',tot,'different',bad); tot=bad=0; m={(r['form'],r['pass'],r['selection'],r['pt_above'],r['method']):int(r['n_events_pass']) for r in g(C+'M1.csv')}
for r in g(O+'minbias-kf.csv'):
    f=str(int(r['segments']!='all'))
    for x,c in(('A','ours'),('B','kalman')):
        for sel,col in((('l1sa' if r['L1']=='yes' else 'any'),c),(('l1sa_notreal' if r['L1']=='yes' else 'notreal'),c+'_not_real')):
            tot+=1; d=m[f,r['pass'],sel,r['cut'],x]!=int(r[col]); bad+=d
            if d and bad<8: print('differs',r,x,sel,m[f,r['pass'],sel,r['cut'],x])
print('M1 numbers',tot,'different',bad)
