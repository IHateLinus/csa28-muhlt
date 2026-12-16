"""Build the A2 job configuration (release_cfg.py) with fixL1=0 and 1 and the untouched menu, and compare them module by module.
usage: cfgdump.py <fixL1>  (writes out/cfg_fix<N>.py and a json of the per-module dumps) ; cfgdump.py cmp"""
import sys, json, os, runpy
W='/home/users/yagil/csa28/exchange/muhlt/reviews/check-fixed-l1-2026-12-15/out/'
CFG='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-release-fixed-l1/code/release_cfg.py'
IN='/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/RelValZMM_14/GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000/040171cf-52cb-4f99-9b27-bb6bc15ba501.root'
def allmods(p):
    d={}
    for kind in ('producers_','filters_','analyzers_','es_producers_','es_sources_','outputModules_','services_','psets_'):
        for k,v in getattr(p,kind)().items(): d[kind+k]=v.dumpPython()
    return d
if sys.argv[1] in '01':
    fx=sys.argv[1]; sys.argv=[CFG,'inputFiles=file:'+IN,'maxEvents=-1','fixL1='+fx,'rootOut=x.root']
    g=runpy.run_path(CFG); p=g['process']
    open(W+f'cfg_fix{fx}.py','w').write(p.dumpPython())
    json.dump(dict(mods=allmods(p),path=[str(x) for x in p.muonChain.moduleNames()],order=g['labels'],sched=str(p.schedule),src=p.source.dumpPython()),open(W+f'cfg_fix{fx}.json','w'))
elif sys.argv[1]=='menu':
    import FWCore.ParameterSet.Config as cms
    from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
    p=cms.Process('X',Phase2C26I13M9)
    p.load('Configuration.StandardSequences.Services_cff'); p.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff'); p.load('Configuration.StandardSequences.MagneticField_cff')
    p.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
    from Configuration.AlCa.GlobalTag import GlobalTag
    p.GlobalTag=GlobalTag(p.GlobalTag,'auto:phase2_realistic_T35','')
    p.load('HLTrigger.Configuration.HLT_75e33_cff')
    from FWCore.ParameterSet.SequenceVisitors import ModuleNodeVisitor
    nodes=[]; p.HLT_IsoMu24_FromL1TkMuon.visit(ModuleNodeVisitor(nodes))
    from L1Trigger.Phase2L1GMT.gmt_cfi import gmtStubs, gmtTkMuons
    extra={}
    for n in ('l1tStubsGmt','l1tTkMuonsGmt'):
        extra[n]=getattr(p,n).dumpPython() if hasattr(p,n) else None
    json.dump(dict(mods=allmods(p),pathorder=[m.label_() for m in nodes],types=[type(m).__name__ for m in nodes],gmtStubs=gmtStubs.dumpPython(),gmtTkMuons=gmtTkMuons.dumpPython(),extra=extra),open(W+'cfg_menu.json','w'))
else:
    a,b,m=[json.load(open(W+f)) for f in('cfg_fix0.json','cfg_fix1.json','cfg_menu.json')]
    print('modules in path fix0',len(a['path']),'fix1',len(b['path']),'same order',a['order']==b['order'])
    print('all process objects fix0',len(a['mods']),'fix1',len(b['mods']),'same keys',set(a['mods'])==set(b['mods']))
    dif=[k for k in a['mods'] if a['mods'][k]!=b['mods'].get(k)]
    print('objects that differ between fix0 and fix1:',dif)
    import difflib
    for k in dif:
        for l in difflib.unified_diff(a['mods'][k].splitlines(),b['mods'][k].splitlines(),lineterm='',n=0): print('   ',l)
    print('source same',a['src']==b['src'])
    # fix0 against the untouched menu
    d0=[k for k in a['mods'] if k in m['mods'] and a['mods'][k]!=m['mods'][k]]; new=[k for k in a['mods'] if k not in m['mods']]
    print('objects of fix0 that differ from the untouched menu:',d0); print('objects of fix0 not in the untouched menu:',new)
    for k in d0:
        for l in difflib.unified_diff(m['mods'][k].splitlines(),a['mods'][k].splitlines(),lineterm='',n=0): print('   ',l)
    # menu path modules up to hltPhase2L3Muons, which are left out
    po=m['pathorder']; ty=m['types']; i=po.index('hltPhase2L3Muons'); seen=[]
    for l,t in zip(po[:i+1],ty[:i+1]):
        if l not in seen: seen.append((l,t)) if (l,t) not in seen else None
    filt=[l for l,t in seen if t=='EDFilter']; kept=[l for l,t in seen if t!='EDFilter']
    print('menu path up to hltPhase2L3Muons:',len(seen),'modules, filters left out:',filt)
    print('kept equals job order:',kept==a['order'], len(kept))
    print('after hltPhase2L3Muons in the menu path (not run):',[l for l in dict.fromkeys(po[i+1:]) if l not in dict(seen)])
    # who reads l1tTkMuonsGmt, anywhere in the job
    for tag,c in(('fix0',a),('fix1',b)):
        print(tag,'objects whose text names l1tTkMuonsGmt:',[k for k,v in c['mods'].items() if 'l1tTkMuonsGmt' in v])
        print(tag,'objects whose text names muhltTkMuonsGmtFix:',[k for k,v in c['mods'].items() if 'muhltTkMuonsGmtFix' in v])
        print(tag,'objects naming l1tStubsGmt / gmtStubs / muhltStubsGmtFix:',[k for k,v in c['mods'].items() if 'StubsGmt' in v or 'gmtStubs' in v])
    print('--- muhltStubsGmtFix'); print(b['mods']['producers_muhltStubsGmtFix']); print('--- muhltTkMuonsGmtFix'); print(b['mods']['producers_muhltTkMuonsGmtFix'])
    print('gmtStubs default vs fix:'); [print('   ',l) for l in difflib.unified_diff(m['gmtStubs'].splitlines(),b['mods']['producers_muhltStubsGmtFix'].splitlines(),lineterm='',n=0)]
    print('gmtTkMuons default vs fix:'); [print('   ',l) for l in difflib.unified_diff(m['gmtTkMuons'].splitlines(),b['mods']['producers_muhltTkMuonsGmtFix'].splitlines(),lineterm='',n=0)]
    print('menu has l1tStubsGmt / l1tTkMuonsGmt module:',{k:(v is not None) for k,v in m['extra'].items()})
    for n in('l1tStubsGmt','l1tTkMuonsGmt'):
        if m['extra'][n]:
            ref=m['gmtStubs'] if 'Stubs' in n else m['gmtTkMuons']; print(n,'in the menu equals the gmt_cfi default:',m['extra'][n]==ref)
            [print('   ',l) for l in difflib.unified_diff(ref.splitlines(),m['extra'][n].splitlines(),lineterm='',n=0)]
