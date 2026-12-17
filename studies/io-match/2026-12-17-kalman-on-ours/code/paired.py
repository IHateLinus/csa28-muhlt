"""Same muons, above 20 GeV, odd events. Counts and paired differences to our fit. From out/compare-*.npz."""
import numpy as np,os; H=os.path.dirname(os.path.abspath(__file__))
for s in('gun50','prompt'):
    z=np.load(f'{H}/../out/compare-{s}.npz'); R=z['R']; n=list(z['names']); rg=np.where(abs(R[:,1])<.83,0,np.where(abs(R[:,1])<1.24,1,2)); c=R[:,4]==1; c&=(R[:,3]>=20)&(R[:,3]<50) if s=='gun50' else c
    for lo,hi in((10,20),(30,100)):
        for g in(-1,0,1,2):
            h=c&((rg==g)|(g<0))&(R[:,0]>=lo)&(R[:,0]<hi); x=R[h,5]>20; o=[]
            for a in('KF slots-kf1','KF slots-kf3-start0-err0.2','KF slots-kf3-start20-err0.2','offline'):
                y=R[h,5+2*n.index(a)]>20; u,v=int((y&~x).sum()),int((x&~y).sum()); o.append(f'{a} {int(y.sum())} ({u-v:+d} +- {np.sqrt(u+v):.0f})')
            print(s,f'true {lo}-{hi}',['all','barrel','overlap','endcap'][g+1],'muons',int(h.sum()),'ours',int(x.sum()),'|',' | '.join(o))
