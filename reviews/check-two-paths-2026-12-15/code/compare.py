"""Compare own tables with the study's out/*.csv (run after own numbers were saved)."""
import csv,numpy as np,collections
S='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/out/'; O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-two-paths-2026-12-15/out/'
P={'R':'A','N all':'B1','N trigger':'B2'}; RG={'barrel':'barrel <0.83','overlap':'overlap 0.83-1.24','endcap':'endcap >1.24','all':'all'}
mine={}
for r in csv.DictReader(open(O+'my_found.csv')):
    for m in('A','B1','B2'): mine[(m,r['sample'],r['region'],r['ptbin'])]=(int(r[m]),int(r['n_true']))
rows=list(csv.DictReader(open(S+'found.csv'))); print('found.csv rows',len(rows),'paths',sorted({r['path'] for r in rows}),'samples',sorted({r['sample'] for r in rows}))
n=bad=0
for r in rows:
    if r['path'] in P and r['sample'] in('BsToMuMu','ZMM'):
        n+=1; k=(P[r['path']],r['sample'],RG[r['region']],r['pt'])
        if mine[k]!=(int(r['found']),int(r['muons'])): bad+=1; print('DIFF',k,mine[k],r)
print('found.csv cells compared',n,'different',bad)
o=np.loadtxt(O+'my_objects_MinBias.csv',delimiter=',',skiprows=1); key=(o[:,0]*10**7+o[:,1]).astype(np.int64)
reg=lambda e:np.where(np.abs(e)<0.83,'barrel',np.where(np.abs(e)<1.24,'overlap','endcap')); pb=lambda p:np.where(p<4,'3-4',np.where(p<5,'4-5',np.where(p<10,'5-10','>10')))
c=collections.Counter(zip(o[:,2].astype(int),o[:,6].astype(int),reg(o[:,4]),pb(o[:,3])))
n=bad=0; seen=set()
for r in csv.DictReader(open(S+'minbias_cells.csv')):
    if r['path'] in P:
        k=('A B1 B2'.split().index(P[r['path']]),int(r['kind']=='real'),r['region'],r['pt']); n+=1; seen.add(k)
        if c[k]!=int(r['objects']): bad+=1; print('DIFF',k,c[k],r)
print('minbias_cells compared',n,'different',bad,'my nonzero cells missing in theirs',[k for k in c if k not in seen])
w=csv.writer(open(O+'my_event_fractions.csv','w')); w.writerow(['method','pt_above','events_with_object','of_them_with_real_object_above','events'])
th={(r['path'],r['pt_above']):(int(r['events_with_muon']),int(r['of_them_with_real_muon_above'])) for r in csv.DictReader(open(S+'event_fractions.csv'))}
for im,m in enumerate(('R','N all','N trigger')):
    for t in(3,5,10,20):
        k=(o[:,2]==im)&(o[:,3]>t); a=len(np.unique(key[k])); b=len(np.unique(key[k&(o[:,6]==1)])); w.writerow([m,t,a,b,2750]); print(m,t,'mine',(a,b),'theirs',th[(m,str(t))],'OK' if (a,b)==th[(m,str(t))] else 'DIFF')
# distinct true muons matched in MinBias is not recomputed
