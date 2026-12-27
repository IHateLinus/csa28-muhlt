"""One menu output to a small table for the signature efficiencies (27 Dec 2026). Reads only. usage: dump_sig.py out.root out.pkl
Per event: id; decision of the five muon paths; objects (pt, eta, phi, id) of every saved filter with 'Mu' in its name; for the three muon seeds
the decision and the L1 tracker muons that fired it (pt, eta, phi, z0); every L1 tracker muon in the L1 trigger; status 1 generator muons with
pt, eta, phi, charge and origin: prompt (isPromptFinalState or from a prompt tau) and jpsi (mother chain through muons ends in a J/psi)."""
import sys, pickle, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite")
PATHS = ['HLT_IsoMu24_FromL1TkMuon', 'HLT_Mu50_FromL1TkMuon', 'HLT_Mu37_Mu27_FromL1TkMuon', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon', 'HLT_TriMu_10_5_5_DZ_FromL1TkMuon']
SEEDS = ['pSingleTkMuon22', 'pDoubleTkMuon15_7', 'pTripleTkMuon5_3_3']
hT = Handle("edm::TriggerResults"); hE = Handle("trigger::TriggerEvent"); hG = Handle("std::vector<reco::io_v1::GenParticle>")
hA = Handle("std::map<std::string,l1t::io_v1::P2GTAlgoBlock>"); hC = Handle("std::vector<l1t::io_v1::P2GTCandidate>")
def product(e, lab, h):
    e.getByLabel(lab, h)
    if not h.isValid(): raise RuntimeError('missing %s in %s' % (lab, sys.argv[1]))
    return h.product()
def jpsi(g):
    for _ in range(50):
        if g.numberOfMothers() == 0: return False
        g = g.mother(0)
        if abs(g.pdgId()) == 443: return True
        if abs(g.pdgId()) != 13: return False
    return False
out = dict(file=sys.argv[1], paths=PATHS, seeds=SEEDS, events=[])
for e in Events(sys.argv[1]):
    a = e.eventAuxiliary(); d = dict(id=(a.run(), a.luminosityBlock(), a.event()))
    t = product(e, ("TriggerResults", "", "HLTX"), hT); nm = e.object().triggerNames(t)
    idx = [nm.triggerIndex(p) for p in PATHS]
    if any(i >= t.size() for i in idx): raise RuntimeError('path missing')
    if any(t.error(i) for i in range(t.size())): raise RuntimeError('path error')
    d['acc'] = [bool(t.accept(i)) for i in idx]
    s = product(e, ("hltTriggerSummaryAOD", "", "HLTX"), hE); ob = s.getObjects(); d['f'] = {}
    for i in range(s.sizeFilters()):
        l = str(s.filterTag(i).label())
        if 'Mu' not in l: continue
        k = s.filterKeys(i); ids = s.filterIds(i)
        d['f'][l] = [(ob[k[j]].pt(), ob[k[j]].eta(), ob[k[j]].phi(), int(ids[j])) for j in range(k.size())]
    ab = product(e, ("l1tGTAlgoBlockProducer", "", "HLTX"), hA); d['seed'] = []
    for n in SEEDS:
        if ab.count(n) == 0: raise RuntimeError('seed %s missing' % n)
        b = ab.at(n); d['seed'].append((bool(b.decisionBeforeBxMaskAndPrescale()), [(o.pt(), o.eta(), o.phi(), o.vz()) for o in b.trigObjects() if o.objectType() == ROOT.l1t.P2GTCandidate.ObjectType.GMTTkMuons]))
    d['l1'] = [(o.pt(), o.eta(), o.phi(), o.vz()) for o in product(e, ("l1tGTProducer", "GMTTkMuons", "HLTX"), hC)]
    d['gen'] = [(g.pt(), g.eta(), g.phi(), g.charge(), bool(g.isPromptFinalState() or g.isDirectPromptTauDecayProductFinalState()), jpsi(g))
                for g in product(e, ("genParticles", "", ""), hG) if g.status() == 1 and abs(g.pdgId()) == 13 and g.pt() > 1.]
    out['events'].append(d)
pickle.dump(out, open(sys.argv[2], 'wb')); print('dumped %s events %d' % (sys.argv[1], len(out['events'])))
