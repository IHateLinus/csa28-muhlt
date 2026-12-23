"""L3 gaps M1 check (22 Dec 2026): path decisions, ours (MUHLT_) against the release, same events, fixed L1, menu_cfg morePaths=1.
Per sample and path: events, release pass, ours pass, both, release only, ours only. All events (no tuning on these files). NOT CHECKED.
usage: ana_morepaths.py <job dir> [<job dir> ...]"""
import sys
from DataFormats.FWLite import Events, Handle
PAIRS = [('HLT_IsoMu24_FromL1TkMuon', 'MUHLT_HLT_IsoMu24_FromL1TkMuon'), ('HLT_Mu37_Mu27_FromL1TkMuon', 'MUHLT_HLT_Mu37_Mu27_FromL1TkMuon'),
         ('HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon', 'MUHLT_HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon'),
         ('HLT_Mu50_FromL1TkMuon', 'MUHLT_HLT_Mu50_FromL1TkMuon'), ('HLT_TriMu_10_5_5_DZ_FromL1TkMuon', 'MUHLT_HLT_TriMu_10_5_5_DZ_FromL1TkMuon'),
         ('HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1', 'MUHLT_HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1'),
         ('LEG_HLT_IsoMu20', 'MUHLT_LEG_HLT_IsoMu20')]
h = Handle('edm::TriggerResults')
print('| sample | path | events | release | ours | both | release only | ours only |')
print('|---|---|---|---|---|---|---|---|')
for d in sys.argv[1:]:
    T = {p: [0, 0, 0, 0] for p in PAIRS}; n = 0
    for e in Events(d + '/out.root'):
        e.getByLabel('TriggerResults', '', 'MUHLT', h); r = h.product(); nm = e.object().triggerNames(r); n += 1
        acc = lambda x: r.accept(nm.triggerIndex(x))
        for p in PAIRS:
            a, b = acc(p[0]), acc(p[1]); T[p][0] += a; T[p][1] += b; T[p][2] += a and b; T[p][3] += a and not b
    for p in PAIRS:
        rel, our, both, ro = T[p]
        print(f'| {d.rstrip("/").split("/")[-1]} | {p[0].replace("HLT_", "")} | {n} | {rel} | {our} | {both} | {ro} | {our - both} |')
