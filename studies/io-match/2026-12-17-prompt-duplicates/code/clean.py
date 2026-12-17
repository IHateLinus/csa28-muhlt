"""Prompt design with chi2 and duplicates removed, ODD events. usage: clean.py
Rules. chi2/ndof < 2.04 for every track (A. Yagil, 17 Dec, "ok"). A standalone muon without a track is dropped within 0.2 of a muon from L1 tracker (0.2 from look.py, even events, no true muon lost there). Two L1 standalone muons with the same track count once.
Same L1 = the release condition, one L1 tracker muon >= 3.5 GeV in the event. Counting as in bybin.py. Errors paired."""
import sys,os,csv; H0=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','odd']; sys.path.insert(0,H0+'/../../2026-12-17-sa-with-track/code')
import cone as N; from derive import *; Z=np.load(H0+'/../../2026-12-17-prompt-id/out/muons.npz'); dr=lambda a,b:np.hypot(a[1]-b[:,1],wrap(a[2]-b[:,2])); REL={(r['sample'],r['pT']):int(r['release']) for r in csv.DictReader(open(H0+'/../../2026-12-17-sa-with-track/out/bybin_odd.csv')) if r['region']=='all'}
def clean(R):
    k=np.ones(len(R),bool)
    for e in np.unique(R[R[:,7]>0,0]):
        i=np.where(R[:,0]==e)[0]; q=R[i]; t=q[q[:,7]==0]
        for x in i:
            if R[x,7]==2 and len(t) and dr(R[x],t).min()<.2: k[x]=False
            if R[x,7]==1 and any(y<x and R[y,7]==1 and (R[y,1:4]==R[x,1:4]).all() for y in i): k[x]=False
    return R[k]
def found(R,mu):
    n=np.zeros(len(mu),int)
    for d in(.05,.2):
        for x,t in enumerate(mu): q=R[(R[:,0]==t[0])&(R[:,8]==d)]; n[x]+=(dr(t,q)<d).sum()
    return n
w=csv.writer(open(H0+'/../out/clean_odd.csv','w')); hd='sample pT N release no_id chi2 chi2_clean chi2_clean_same_L1'.split(); w.writerow(hd); PB=[('all',3,1e9),('3-4',3,4),('4-5',4,5),('5-10',5,10),('10-1e+09',10,1e9)]
for l in('BsToMuMu','ZMM','MinBias'):
    A=Z[f'{l}_1']; B=A[~(A[:,4]>=2.04)]; C=clean(B); lead=load(l,1)['lead']; D=C[lead[C[:,0].astype(int)]>=3.5]; V=[A,B,C,D]
    if l!='MinBias':
        mu=N.LD(1)[l]['mu']; F=[found(v,mu) for v in V]
        for nm,a,b in PB: h=(mu[:,3]>=a)&(mu[:,3]<b); r=[l,nm,h.sum(),REL[l,nm]]+[int((f[h]>0).sum()) for f in F]; w.writerow(r); print(*r,'|',' '.join('%.1f%%'%(100*x/r[2]) for x in r[3:]))
        print('   with more than one of ours',[int((f>1).sum()) for f in F],'lost by cleaning',int(((F[1]>0)&(F[2]==0)).sum()),'objects',[len(v) for v in V])
    else:
        n=int(N.LD(1)[l]['n'])
        for nm,a,b in PB: r=[l,nm,n,REL[l,nm]]+[int(((v[:,9]==0)&(v[:,3]>=a)&(v[:,3]<b)).sum()) for v in V]; w.writerow(r); print(*r,'|',' '.join('%.1f%%'%(100*x/n) for x in r[3:]))
        print('   real',[int((v[:,9]>0).sum()) for v in V])
print('END ok')
