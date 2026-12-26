import pickle,math,os
R='/ceph/users/yagil/hltmenu/muon-default-2026-12-23-v1/ana/'; Q='/home/users/yagil/csa28/hltmenu/muon-mu50trimu-2026-12-26/dumps/'
L=lambda f:pickle.load(open(f,'rb'))
def D(a,b,c,d): return math.hypot(a-c,(b-d+math.pi)%(2*math.pi)-math.pi)
P=['HLT_IsoMu24_FromL1TkMuon','HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1','HLT_Mu50_FromL1TkMuon','HLT_TriMu_10_5_5_DZ_FromL1TkMuon','HLT_Mu37_Mu27_FromL1TkMuon','HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon']
def acc(d,p): i=d['pathnames'].index(p); return {e['id']:e['acc'][i] for e in d['events']}
for a,b in (('zmm','zmm-S7-plus-1288'),('ttbar_p1','ttbar-S7-plus-400')):
    x=L(R+'events_ours-fixL1_%s.pkl'%a); y=L(Q+b+'.pkl')
    for p in P:
        r,s=acc(x,p),acc(y,p); c=set(r)&set(s)
        print(a,p[:20],'common',len(c),'S7 today',sum(s[i] for i in c),'23Dec full ours (R03)',sum(r[i] for i in c),'both',sum(r[i]&s[i] for i in c))
ev=x['events']; k=next(e for e in ev if any(isinstance(v,list) and v for q,v in e.items() if q not in('acc','fran')) and len(e)>5 and sum(e['acc'])>12)
print({q:(str(v)[:260]) for q,v in k.items()})
