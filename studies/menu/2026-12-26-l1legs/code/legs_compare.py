"""Decisions of legs_cfg.py: as it was, after l1Matched, and the stored ones (26 Dec 2026). NOT CHECKED. usage: legs_compare.py <sample> <legs.root>
IsoMu20+tau: stored decision AND the remade muon leg, since the tau legs are not remade."""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
P = {'IsoMu24': 'HLT_IsoMu24_FromL1TkMuon', 'Mu50': 'HLT_Mu50_FromL1TkMuon', 'Mu37Mu27': 'HLT_Mu37_Mu27_FromL1TkMuon', 'Mu17Mu8': 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon',
     'TriMu': 'HLT_TriMu_10_5_5_DZ_FromL1TkMuon', 'IsoMu20leg': 'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1'}
h = Handle("edm::TriggerResults"); R = {k: [0, 0, 0, 0, [], []] for k in P}; n = 0
for e in Events(sys.argv[2]):
    n += 1; ev = e.eventAuxiliary().event(); a = {}
    for pr in ('HLTX', 'LEG'):
        e.getByLabel(("TriggerResults", "", pr), h); t = h.product(); nm = e.object().triggerNames(t); a.update({str(nm.triggerName(i)): bool(t.accept(i)) for i in range(t.size())})
    for k, p in P.items():
        st, was, new = a[p], a[k + 'was'], a[k + 'new']
        if k == 'IsoMu20leg':
            if st and not was: R[k][3] += 1
            was, new = was and st, new and st
        elif st != was: R[k][3] += 1
        r = R[k]; r[0] += st; r[1] += was; r[2] += new
        if was and not new: r[4].append(ev)
        if new and not was: r[5].append(ev)
print(sys.argv[1], 'events', n)
for k, r in R.items():
    if r[0] or r[1] or r[2]: print('  %-11s stored %4d remade %4d l1Matched %4d | remade not as stored %d | lost %s gained %s' % (k, *r))
