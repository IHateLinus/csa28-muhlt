"""Events with the generator muons each muon path asks for (26 Dec 2026). usage: count_gen.py <sample> <files...>
Prompt = status 1, isPromptFinalState or isDirectPromptTauDecayProductFinalState. 'any' = every status 1 muon. |eta| < 2.4."""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
h = Handle("std::vector<reco::io_v1::GenParticle>"); SETS = {'Iso24': {'thr': (24,), '+10%': (26.4,), '+5': (29,)}, 'Mu50': {'thr': (50,), '+10%': (55,), '+5': (55,)}, 'Mu37_27': {'thr': (37, 27), '+10%': (40.7, 29.7), '+5': (42, 32)},
     'Mu17_8': {'thr': (17, 8), '+10%': (18.7, 8.8), '+5': (22, 13)}, 'Tri10_5_5': {'thr': (10, 5, 5), '+10%': (11, 5.5, 5.5), '+5': (15, 10, 10)}}
c = {}; n = 0
for e in Events(sys.argv[2:]):
    n += 1; e.getByLabel("genParticles", h)
    mu = [(x.pt(), x.isPromptFinalState() or x.isDirectPromptTauDecayProductFinalState()) for x in h.product() if x.status() == 1 and abs(x.pdgId()) == 13 and abs(x.eta()) < 2.4 and x.pt() > 4]
    for kind in ('prompt', 'any'):
        p = sorted((q[0] for q in mu if q[1] or kind == 'any'), reverse=True)
        for s, d in SETS.items():
            for t, cut in d.items(): c[s, t, kind] = c.get((s, t, kind), 0) + (len(p) >= len(cut) and all(a > b for a, b in zip(p, cut)))
print('%s files %d events %d' % (sys.argv[1], len(sys.argv) - 2, n))
for s, d in SETS.items(): print('   %-10s prompt %s | any %s' % (s, ' '.join('%s %d' % (t, c.get((s, t, 'prompt'), 0)) for t in d), ' '.join('%s %d' % (t, c.get((s, t, 'any'), 0)) for t in d)))
