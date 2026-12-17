"""is A empty in a class of events? events with at least one M1 muon, odd: A row present or not, by L1 content, and lists per file position"""
from lib2 import *
import collections
def near(a,b): return (dR(a[:,1],a[:,2],b[:,1],b[:,2])<0.05).any(1) if len(a) and len(b) else np.zeros(len(a),bool)
for s in SAMP:
    ev=load(s)[0]; L={}
    for f in sorted({e['file'] for e in ev}):
        d=np.load(f); o=np.r_[0,np.cumsum(d['n_l1tkfix'])]
        for i in range(len(d['evt'])): L[int(d['run'][i]),int(d['lumi'][i]),int(d['evt'][i])]=np.sort(d['l1tkfix_pt'][o[i]:o[i+1]])[::-1]
    print('==',s,'smallest stored L1 pt',min(l.min() for l in L.values() if len(l)))
    for cut in (0,2,3,4):
        T=collections.OrderedDict()
        for e in ev:
            if not e['odd'] or not len(e['M1']): continue
            l=L[e['key']]; n=min((l>cut).sum(),4); t=T.setdefault(n,[0,0,0,0]); t[0]+=1; t[1]+=e['nA']==0
            m=near(e['M1'],e['A']); t[2]+=len(m); t[3]+=m.sum()
        print(' L1 muons with pt>%d: {n: [events with M1, of them no A row, M1 muons, M1 muons matched to an A muon]}'%cut,{int(k):[int(q) for q in T[k]] for k in sorted(T)})
    r=[e for e in ev if e['odd'] and len(e['M1']) and e['nA']==0]
    # leading L1 pt for empty and not empty, single L1>2 only
    for nm,c in(('no A row',True),('A row',False)):
        if s=='ZMM' and c: continue
        q=[L[e['key']] for e in ev if e['odd'] and len(e['M1']) and (e['nA']==0)==c]
        print('  ',nm,len(q),'leading L1 pt pct 5 50 95',np.percentile([x[0] for x in q],[5,50,95]).round(2),'2nd L1 pt',np.percentile([x[1] if len(x)>1 else 0 for x in q],[5,50,95]).round(2),'max',round(max(x[0] for x in q),1))
    # A rows below pt 3 alone
    print('   odd events with A rows but none above 3:',sum(e['odd'] and e['nA']>0 and not len(e['A']) for e in ev),' A events by number of rows',np.bincount([e['nA'] for e in ev if e['odd']]))
    # restricted to events with at least one A row
    if s!='MinBias':
        for nm,sel in(('events with an A row',lambda e:e['nA']>0),('events with >=2 L1 pt>2',lambda e:(L[e['key']]>2).sum()>=2),('events with <2 L1 pt>2',lambda e:(L[e['key']]>2).sum()<2)):
            x=[e for e in ev if e['odd'] and sel(e)]; n=0;c=collections.Counter()
            for e in x:
                t=truemu(e); n+=len(t)
                for m in('A','M1','M3W'): c[m]+=near(t,e[m]).sum() if len(t) else 0
            print('   ',nm,len(x),'true',n,{k:int(v) for k,v in c.items()})
    else:
        for nm,sel in(('>=2 L1',lambda e:(L[e['key']]>2).sum()>=2),('<2 L1',lambda e:(L[e['key']]>2).sum()<2)):
            x=[e for e in ev if e['odd'] and sel(e)]; print('   ',nm,len(x),{m:sum(len(e[m]) for e in x) for m in('A','M1','M3W')})
