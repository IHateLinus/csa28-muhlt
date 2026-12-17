"""Does the bending table miss at high pT? EVEN prompt events. Median of (measured - table) / table slope x u, for b of each station and for phi between stations, per |eta| region. usage: shift.py"""
from allfit import *
with Pool(8) as P: Q=P.map(true_rows,[(l,p) for l,p in sa.cc.paths() if l!='MinBias'],chunksize=1)
TA=np.load(TF); o=0; R=[]
for q in Q:
    if len(q): q[:,0]+=o; o=q[:,0].max()+1; R.append(q)
R=np.concatenate(R); s,e=R[:,1].astype(int),R[:,2].astype(int); u=R[:,3]; U=cub(u); pb=(U*TA['B'][s,e]).sum(1); pp=(U*TA['P'][s,e]).sum(1)
for nm,y,p in(('b',R[:,4],pb),('phi',R[:,5],pp)):
    for x in range(9):
        t=[]
        for lo,hi in((0,.012),(.012,.02),(.02,.033),(.033,.1),(.1,.2),(.2,.34)):
            h=(s==x)&(u>=lo)&(u<hi)&np.isfinite(p); t.append('   -   ' if h.sum()<30 else '%5.2f+-%.2f n%d'%(np.median(y[h]/p[h]),1.25*np.std(np.clip(y[h]/p[h],-3,5))/np.sqrt(h.sum()),h.sum()))
        print('%-4s %-6s measured/table, 1/pT 0-.012 .012-.02 .02-.033 .033-.1 .1-.2 .2-.34:'%(nm,m.ST[x]),' | '.join(t))
