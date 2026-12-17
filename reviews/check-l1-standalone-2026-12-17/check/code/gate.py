"""How many M3/M4 counts sit in events with no L1 muon of either kind."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
from collections import Counter
for s in ['BsToMuMu','ZMM','MinBias']:
    ev=read(s); c=Counter()
    for e in ev.values():
        M,_=build(e,Counter()); tp,pu=e['tp'],e['pumu']
        L=(e['l1tkfix']['pt']>=3.5).any(); SA=len(e['l1sa']['eta'])>0; g='l1tkfix' if L else 'l1sa only' if SA else 'no L1 muon'
        for m in('M3','M4'):
            o=M[m]
            if s=='MinBias':
                a=tp['pt']>2;b=(pu['pt']>2)&(pu['bx']==0);r=(dr(o['eta'],o['phi'],np.r_[tp['eta'][a],pu['eta'][b]],np.r_[tp['phi'][a],pu['phi'][b]])<o['rad'][:,None]).any(1)
                c[m,g,'fake']+=int((~r).sum());c[m,g,'real']+=int(r.sum())
            else:
                t=(tp['pt']>3)&(np.abs(tp['eta'])<2.4)&(np.hypot(tp['vx'],tp['vy'])<1);c[m,g,'found']+=int((dr(tp['eta'][t],tp['phi'][t],o['eta'],o['phi'])<o['rad']).any(1).sum())
    for k in sorted(c): print('  ',k,c[k])
