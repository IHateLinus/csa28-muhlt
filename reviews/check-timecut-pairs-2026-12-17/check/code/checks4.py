"""why M1 finds more muons than A but fewer pairs: split by number of true muons; double and single found counts"""
from lib2 import *
from math import sqrt
def near(a,b): return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<0.05).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
for s in SAMP[:2]:
    ev=[e for e in load(s)[0] if e['odd']]
    for nt in (1,2,3):
        x=[(truemu(e),e) for e in ev]; x=[(t,e) for t,e in x if len(t)==nt]
        if not x: continue
        f={m:[near(t,e[m]) for t,e in x] for m in('A','M1','M3W')}; n=sum(len(t) for t,_ in x)
        a,b=np.concatenate(f['A']),np.concatenate(f['M1']); pt=np.concatenate([t[:,0] for t,_ in x]); g,l=(b&~a),(a&~b)
        print(s,'true muons in event',nt,'events',len(x),'muons',n,'A',a.sum(),'M1',b.sum(),'M1-A gained',g.sum(),'lost',l.sum(),'diff %.2f +- %.2f %%'%(100*(g.sum()-l.sum())/n,100*sqrt(g.sum()+l.sum())/n),'events without any A row',sum(e['nA']==0 for _,e in x),'no M1 muon',sum(len(e['M1'])==0 for _,e in x),'no M3W',sum(len(e['M3W'])==0 for _,e in x))
        if nt<3: print('   by pT 3-4 4-5 5-10 10+: gained',np.histogram(pt[g],[3,4,5,10,1e4])[0],'lost',np.histogram(pt[l],[3,4,5,10,1e4])[0],'of',np.histogram(pt,[3,4,5,10,1e4])[0])
        if nt==2:
            for m in f: k=np.array([q.sum() for q in f[m]]); print('   ',m,'events with 0,1,2 found',np.bincount(k,minlength=3), 'independent expectation for 2: %.0f'%(len(k)*(k.sum()/2/len(k))**2))
    print('  odd one-true events: rate of events where M1 finds it but A has no row at all',sum(len(truemu(e))==1 and near(truemu(e),e['M1']).any() and e['nA']==0 for e in ev))
    k=[e for e in ev if len(e['M1'])]
    for q in (1,2,3): 
        z=[e for e in k if len(e['M1'])==q]
        print('  events with',q,'M1 muons',len(z),'of them no A row',sum(e['nA']==0 for e in z))
