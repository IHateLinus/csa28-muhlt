"""why does the fit change when odd events are removed from the input? compare the true pairs of the even events, file by file, both ways"""
import sys, numpy as np, uproot, awkward as ak
B='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-light-standalone-build/'; sys.path.insert(0,B+'code'); sys.dont_write_bytecode=True
import light_sa as ls
flat=ls.flat
def rows(a, even):
    S=ls.segments(a); used,tp,_,n=ls.track_segments(a)
    tpt,teta=flat(a.tp_pt),flat(a.tp_eta); prompt=(tpt>2.5)&(np.abs(teta)<2.4)&(np.hypot(flat(a.tp_vx),flat(a.tp_vy))<1)
    k=np.where(S['ok']&(tp>=0)&even[S['ev']])[0]; k=k[prompt[tp[k]]]; o=np.lexsort((-S['nhit'][k],S['st'][k],tp[k])); k=k[o]
    k=k[np.unique(tp[k]*9+S['st'][k],return_index=True)[1]]
    evt=ak.to_numpy(a.evt)[S['ev'][k]]; loc=k-ls.start(a.ms_id)[S['ev'][k]]; tloc=tp[k]-ls.start(a.tp_pt)[S['ev'][k]]
    return set(zip(evt.tolist(),loc.tolist(),tloc.tolist())), (tp>=0).sum(), tp, S
nd=0
for n,l in enumerate(open(B+'out/full-list.txt')):
    lab,p=l.split()[:2]
    if lab=='MinBias': continue
    a=ls.read(p); ev=ak.to_numpy(a.evt)%2==0; r1,n1,tp1,S1=rows(a,ev); b=a[ev]; r2,n2,tp2,S2=rows(b,np.ones(len(b),bool))
    if r1!=r2:
        nd+=1
        if nd<=3:
            print(n,lab,'segments chosen full input',len(r1),'even-only input',len(r2),'only in full',sorted(r1-r2)[:5],'only in even-only',sorted(r2-r1)[:5])
            # number of truth-linked ms rows in the even events, both ways
            print('   linked ms rows in even events: full',int((tp1>=0)[ev[S1['ev']]].sum()),'even-only',int((tp2>=0).sum()))
print('files with a different choice of true segments:',nd)
