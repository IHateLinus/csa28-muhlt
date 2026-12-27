"""Saved filters of the muon paths and what is stored. usage: list_filters.py out.root"""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
h=Handle("trigger::TriggerEvent"); ht=Handle("edm::TriggerResults"); f={}; P=None; n=0
for e in Events(sys.argv[1]):
    n+=1; e.getByLabel(("hltTriggerSummaryAOD","","HLTX"),h); t=h.product()
    for i in range(t.sizeFilters()): l=str(t.filterTag(i).label()); f[l]=f.get(l,0)+1
    if P is None: e.getByLabel(("TriggerResults","","HLTX"),ht); nm=e.object().triggerNames(ht.product()); P=[str(nm.triggerName(i)) for i in range(ht.product().size())]
    if n>=200: break
print([p for p in P if 'Mu' in p and p.startswith('HLT')])
print('\n'.join('%5d %s'%(v,k) for k,v in sorted(f.items()) if 'Mu' in k or 'mu' in k))
