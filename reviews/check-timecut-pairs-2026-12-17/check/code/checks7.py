"""event level gate on A? odd events with a real M1 muon pt 3-4: is it found by A, as a function of the other L1 muons of the event (dR>0.1 from it)"""
from lib2 import *
def near(a,b,c=0.05): return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<c).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
def l1(s):
    L={}
    for f in glob.glob(W+f'check/work/fast/{s}_*.npz'):
        d=np.load(f); o=np.r_[0,np.cumsum(d['n_l1tkfix'])]; a=np.stack([d['l1tkfix_'+k] for k in('pt','eta','phi')],1)
        for i in range(len(d['evt'])): L[int(d['run'][i]),int(d['lumi'][i]),int(d['evt'][i])]=a[o[i]:o[i+1]]
    return L
for s in('BsToMuMu','MinBias'):
    L=l1(s); R=[]; H=[]
    for e in load(s)[0]:
        if not e['odd']: continue
        l=L[e['key']]; 
        for m in e['M1'][(e['M1'][:,0]<4)]:
            m=m[None]; own=near(l,m,0.1) if len(l) else []; oth=l[~own][:,0] if len(l) else np.zeros(0); me=l[own][:,0].max()
            R.append((me,oth.max() if len(oth) else 0,near(m,e['A'])[0],e['nA']>0))
        if len(e['M1']): q=np.sort(l[:,0])[::-1]; H.append((q[0],q[1] if len(q)>1 else 0,e['nA']>0))
    R=np.array(R,float);H=np.array(H,float); print('==',s,'M1 muons with track pt 3-4, own L1 pt in rows, highest other L1 pt in columns, found by A / all')
    E=[0,2,2.5,3,3.5,4,5,7,1e3]; print('            ',E)
    for a,b in((2,3),(3,3.5),(3.5,4),(4,99)):
        print('  own %g-%g'%(a,b),[f"{int(R[k,2].sum())}/{k.sum()}" for c,d in zip(E[:-1],E[1:]) for k in[(R[:,0]>=a)&(R[:,0]<b)&(R[:,1]>=c)&(R[:,1]<d)]])
    print(' events with an M1 muon: A has a row / all, leading L1 pt in rows, second in columns',E)
    F=[2,3,3.2,3.4,3.6,3.8,4,4.5,5,6,8,1e3]
    for a,b in zip(F[:-1],F[1:]): print('  lead %g-%g'%(a,b),[f"{int(H[k,2].sum())}/{k.sum()}" for c,d in zip(E[:-1],E[1:]) for k in[(H[:,0]>=a)&(H[:,0]<b)&(H[:,1]>=c)&(H[:,1]<d)]])
