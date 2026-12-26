import pickle,math,glob
def D(a,b,c,d): return math.hypot(a-c,(b-d+math.pi)%(2*math.pi)-math.pi)
for f in sorted(glob.glob('/home/users/yagil/csa28/hltmenu/muon-mu50trimu-2026-12-26/dumps/*-S7-plus-*.pkl')):
    d=pickle.load(open(f,'rb')); print(f.split('/')[-1]); ps=[i for i,n in enumerate(d['pathnames']) if 'TriMu' in n]
    for e in d['events']:
        by={}
        for m in e['mh'] or []:
            if m.get('type')!=1: continue
            L=[(D(m['eta'],m['phi'],l[1],l[2]),i) for i,l in enumerate(e['l1'] or []) if l[0]>2]
            if L and min(L)[0]<.025: by.setdefault(min(L)[1],[]).append((min(L)[0],m))
        for i,v in by.items():
            if len(v)>1: print('  SAME L1 ev',e['id'][2],'L1 pt %.1f'%e['l1'][i][0],[(round(m['pt'],1),'dRL1 %.4f'%r,'hits',m['inner']['ntrk'],'npix',m['inner']['npix'],'chi2 %.2f'%m['inner']['chi2']) for r,m in v],'gen',[(round(g['pt'],1),[round(D(g['eta'],g['phi'],m['eta'],m['phi']),4) for r,m in v]) for g in e['gmu'] if min(D(g['eta'],g['phi'],m['eta'],m['phi']) for r,m in v)<.1])
        o=e['fobj'].get('muhltL3fL1TkTripleMu533PreFiltered555') or []
        if len(o)>=3:
            leg=[]
            for x in o:
                m=min(e['mh'],key=lambda m:D(m['eta'],m['phi'],x[1],x[2])); g=[round(D(q['eta'],q['phi'],x[1],x[2]),3) for q in e['gmu']]
                leg.append((round(x[0],1),'type',m.get('type'),'gen dR',min(g) if g else None))
            print('  TRIMU prefilter ev',e['id'][2],'acc',[(d['pathnames'][i],e['acc'][i]) for i in ps],leg,'n rel prefilter',len(e['fobj'].get('hltL3fL1TkTripleMu533PreFiltered555') or []))
