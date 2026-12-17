"""A has no row below a leading L1 pT. Find the edge, then redo the main comparisons, same gate on A and B"""
import sys
import stage2_counts as C
from lib2 import *
from checks7 import l1
from math import sqrt
print('##GATE')
LL={s:l1(s) for s in SAMP}; lead=lambda s,e: (lambda q: q[:,0].max() if len(q) else 0.)(LL[s][e['key']])
for s in SAMP:
    ev=[e for e in C.EV[s] if e['odd']]
    w=np.sort([lead(s,e) for e in ev if e['nA']]); n=np.sort([lead(s,e) for e in ev if not e['nA'] and len(e['M1'])])
    print(s,'lowest leading L1 pT of events with an A row',w[:6].round(4),'| events below 3.49',sum(lead(s,e)<3.49 for e in ev),'with M1',sum(lead(s,e)<3.49 and len(e['M1'])>0 for e in ev),'with A row',(w<3.49).sum())
G=3.5 if len(sys.argv)<2 else float(sys.argv[1]); rows=[]; tl=lambda a,b: (int((a&~b).sum()),int((b&~a).sum()))
def res(q,s,m,n,a,b): g,l=tl(a,b); d=g-l; rows.append(dict(quantity=q,sample=s,option=m,total=n,A=int(b.sum()),option_count=int(a.sum()),gained=g,lost=l,diff=d,err=round(sqrt(max(g+l-d*d/n,0)),2)))
for s in SAMP[:2]:
    ev=[e for e in C.EV[s] if e['odd'] and lead(s,e)>G]; t=[truemu(e) for e in ev]
    f={m:np.concatenate([C.near(x,e[m]) for x,e in zip(t,ev)]) for m in C.MET}
    for m in C.MET[1:]: res('true muons found',s,m,len(f['A']),f[m],f['A'])
    se=[e for e in C.SE[s,'odd'] if lead(s,e)>G]; c=2 if s=='BsToMuMu' else 3
    p={o:np.array([C.flags(C.sigpair(e,C.OPT[o]),C.Z)[c] for e in se])>0 for o in C.OPT}
    for o in list(C.OPT)[1:]: res('pairs '+C.CUT[c],s,o,len(se),p[o],p['PA'])
ev=[e for e in C.ev_of('MinBias','odd') if lead('MinBias',e)>G]
F={m:np.array([(~C.mbreal(e,e[m])).sum() for e in ev]) for m in C.MET}; R={m:np.array([C.mbreal(e,e[m]).sum() for e in ev]) for m in C.MET}
for m in C.MET[1:]:
    for q,X in(('fakes',F),('real',R)): d=X[m]-X['A']; rows.append(dict(quantity=q,sample='MinBias',option=m,total=len(ev),A=int(X['A'].sum()),option_count=int(X[m].sum()),gained='',lost='',diff=int(d.sum()),err=round(sqrt((d**2).sum()),2)))
for c in(0,1):
    p={o:np.array([C.mbflags(e,C.OPT[o],C.Z)[c] for e in ev])>0 for o in C.OPT}
    for o in list(C.OPT)[1:]: res('events '+C.CUT[c],'MinBias',o,len(ev),p[o],p['PA'])
C.write('same_event_gate_odd.csv',rows)
for r in rows: print(*r.values())
