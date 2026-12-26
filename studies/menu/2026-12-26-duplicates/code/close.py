import pickle,math,glob
def dr(a,b): return math.hypot(a['eta']-b['eta'],(a['phi']-b['phi']+math.pi)%(2*math.pi)-math.pi)
for f in sorted(glob.glob('/home/users/yagil/csa28/hltmenu/muon-mu50trimu-2026-12-26/dumps/*-S7-plus-*.pkl')):
    d=pickle.load(open(f,'rb')); n=0; np_=0; h=[0]*5
    for k in ('mh','rel'):
        P=[]; nm=0
        for e in d['events']:
            M=e[k] or []; nm+=len(M)
            for i in range(len(M)):
                for j in range(i):
                    r=dr(M[i],M[j])
                    if r<0.3: P.append((r,e,M[i],M[j]))
        print(f.split('/')[-1],k,'events',len(d['events']),'muons',nm,'pairs dR<0.02,0.05,0.1,0.3:',[sum(p[0]<c for p in P) for c in (.02,.05,.1,.3)])
        for r,e,a,b in sorted(P,key=lambda p:p[0]):
            if r<0.1:
                g=[(round(x['pt'],1),x['cls'],round(dr(x,a),4),round(dr(x,b),4)) for x in e['gmu'] if min(dr(x,a),dr(x,b))<.1]
                l=[(round(x[0],1),round(math.hypot(x[1]-a['eta'],(x[2]-a['phi']+math.pi)%(2*math.pi)-math.pi),4),round(math.hypot(x[1]-b['eta'],(x[2]-b['phi']+math.pi)%(2*math.pi)-math.pi),4)) for x in (e['l1'] or [])]
                l=[x for x in l if min(x[1:])<.1]
                s=lambda m:(round(m['pt'],1),m['q'],round(m['eta'],3),'nst',m['nst'],'type',m.get('type'),'mask',m.get('stations'),'chi2',round(m['inner']['chi2'],2),'hits',m['inner']['ntrk'],'vz',round(m['inner']['vz'],3))
                print('   ev',e['id'][2],'dR %.4f'%r,s(a),s(b),'| gen (pt,cls,dRa,dRb)',g,'| L1 (pt,dRa,dRb)',l)
