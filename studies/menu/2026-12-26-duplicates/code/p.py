import pickle,math,glob
def D(a,b,c,d): return math.hypot(a-c,(b-d+math.pi)%(2*math.pi)-math.pi)
for f in sorted(glob.glob('/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/ana/events_ours-fixL1_*.pkl')):
    d=pickle.load(open(f,'rb')); n=0; o=[]
    for e in d['events']:
        M=[m for m in (e.get('mu') or []) if m['type']==1]; n+=len(M)
        for i in range(len(M)):
            for j in range(i):
                r=D(M[i]['eta'],M[i]['phi'],M[j]['eta'],M[j]['phi'])
                if r<.05: o.append((e['id'][2],round(r,4),round(M[i]['pt'],1),round(M[j]['pt'],1),'gen',[(round(g['pt'],1),round(D(g['eta'],g['phi'],M[i]['eta'],M[i]['phi']),4),round(D(g['eta'],g['phi'],M[j]['eta'],M[j]['phi']),4)) for g in e['gmu'] if min(D(g['eta'],g['phi'],m['eta'],m['phi']) for m in (M[i],M[j]))<.05]))
    print(f.split('fixL1_')[1],'events',len(d['events']),'type1 muons',n,'type1 pairs dR<0.05',len(o)); [print('   ',x) for x in o]
