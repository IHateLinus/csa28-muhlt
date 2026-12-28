# Reads the files of iso_cfg.py, one pickle per file. usage: python3 -B read_iso.py OUT.pkl FILE
# Per event: menu decisions, rerun decisions with the option off and on, generator muons, the muon candidates, and the count of value maps that differ from the stored ones.
import sys, math, pickle, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True)
P = {'Mu17Mu8': 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon', 'IsoMu24': 'HLT_IsoMu24_FromL1TkMuon', 'IsoMu20Tau': 'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1'}
R = {'Mu17Mu8': 'pMu17Mu8_', 'IsoMu24': 'pIsoMu24_', 'IsoMu20Tau': 'pIsoMu20leg_'}
L1P = {'Mu17Mu8': 'pDoubleTkMuon15_7', 'IsoMu24': 'pSingleTkMuon22', 'IsoMu20Tau': 'pPuppiTauTkMuon42_18'}
LAST = {'Mu17Mu8': 'muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2', 'IsoMu24': 'muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25', 'IsoMu20Tau': 'muhltL3crIsoL1TkSingleMu18f20TrkIso0p25'}
def anc(g):      # as extract.py of the master: J/psi, b or c hadron, Z, W, tau
    out, m, n = [], g, 0
    while m.numberOfMothers() > 0 and n < 30: m = m.mother(0); n += 1; out.append(abs(m.pdgId()))
    if 443 in out: return 443
    if any(i % 10000 // 1000 in (4, 5) or i % 1000 // 100 in (4, 5) for i in out if i > 100): return 5
    for k in (23, 24, 15):
        if k in out: return k
    return out[0] if out else 0
hT, hS, hG = Handle('edm::TriggerResults'), Handle('trigger::TriggerEvent'), Handle('vector<reco::io_v1::GenParticle>')
hC, hF, hB, hTau = Handle('vector<reco::io_v1::RecoChargedCandidate>'), Handle('edm::ValueMap<float>'), Handle('edm::ValueMap<bool>'), Handle('vector<reco::io_v1::PFTau>')
hQ = Handle('io_v1::GenEventInfoProduct')
D, cmp_ = {}, {'iso040': [0, 0, 0], 'iso025': [0, 0, 0]}        # muons compared, value not identical, decision not identical
for e in Events('file:' + sys.argv[2]):
    a = e.eventAuxiliary(); r = {}
    bit = {}
    for pr in ('HLTX', 'ISOT'):
        e.getByLabel(('TriggerResults', '', pr), hT); t = hT.product(); nm = e.object().triggerNames(t); bit.update({nm.triggerName(i): bool(t.accept(i)) for i in range(t.size())})
    e.getByLabel(('hltTriggerSummaryAOD', '', 'HLTX'), hS); s = hS.product(); ob = s.getObjects()
    def fil(f):
        i = s.filterIndex(ROOT.edm.InputTag(f, '', 'HLTX')); return [(ob[k].pt(), ob[k].eta(), ob[k].phi()) for k in s.filterKeys(i)] if i < s.sizeFilters() else []
    f17 = len(fil('muhltL3fL1DoubleMu155fFiltered17')) >= 1
    for k in P:
        r['L1' + k] = bit['loose_' + P[k]] if 'loose_' + P[k] in bit else bit[L1P[k]]; r[k] = bit[P[k]]
        for v in ('off', 'on'): r[k + v] = bit[R[k] + v] and (k != 'Mu17Mu8' or f17)
        r['leg' + k] = len(fil(LAST[k])) >= 1      # stored muon part of the path passed
    e.getByLabel(('genParticles', '', 'HLT'), hG)
    r['gen'] = [(g.pt(), g.eta(), g.phi(), g.vz(), g.charge(), anc(g)) for g in hG.product() if g.status() == 1 and abs(g.pdgId()) == 13 and g.pt() > 2]
    r['mu'] = []; r['tau'] = []
    if e.getByLabel(('muhltL3Muons', 'l1Matched', 'HLTX'), hC) and hC.isValid():
        n = hC.product().size(); r['mu'] = [dict(pt=c.pt(), eta=c.eta(), phi=c.phi(), key=c.track().key()) for c in hC.product()]
        for new, old in (('iso040', 'muhltIso040'), ('iso025', 'muhltIso025')):
            if not (n and e.getByLabel((new + 'off', 'value', 'ISOT'), hF) and hF.isValid()): continue
            x = [hF.product().begin()[i] for i in range(n)]; e.getByLabel((new + 'on', 'value', 'ISOT'), hF); y = [hF.product().begin()[i] for i in range(n)]
            e.getByLabel((new + 'off', '', 'ISOT'), hB); xb = [bool(hB.product().begin()[i]) for i in range(n)]
            for i in range(n): r['mu'][i][new + 'off'] = x[i]; r['mu'][i][new + 'on'] = y[i]
            if not (e.getByLabel((old, 'value', 'HLTX'), hF) and hF.isValid()): cmp_[new][0] += 0; r['nostored'] = r.get('nostored', []) + [new]; continue
            z = [hF.product().begin()[i] for i in range(n)]; e.getByLabel((old, '', 'HLTX'), hB); zb = [bool(hB.product().begin()[i]) for i in range(n)]
            cmp_[new][0] += n; cmp_[new][1] += sum(p != q for p, q in zip(x, z)); cmp_[new][2] += sum(p != q for p, q in zip(xb, zb))
    if r['IsoMu20Tauon'] and e.getByLabel(('hltHpsPFTauProducerTauL1', '', 'HLTX'), hTau) and hTau.isValid(): r['tau'] = [(t.pt(), t.eta(), t.phi()) for t in hTau.product() if t.pt() > 20]
    r['tauL1'] = fil('hltPuppiTauTkMuon4218L1TkFilter'); r['tauFil'] = fil('hltHpsPFTau27LooseTauWPDeepTauTauL1')
    e.getByLabel('generator', hQ); r['qscale'] = hQ.product().qScale(); k = (a.run(), a.luminosityBlock(), a.event(), r['qscale']);   # qscale keeps QCD samples of one job apart
    assert k not in D or D[k]['mu'] == r['mu'], k; D[k] = r
pickle.dump((D, cmp_), open(sys.argv[1], 'wb'), 4); print(sys.argv[2].split('/')[-1], 'events', len(D), 'compared', cmp_)
