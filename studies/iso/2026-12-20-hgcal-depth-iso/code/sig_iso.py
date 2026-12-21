"""Prompt muons of the signal rerun with rho on (21 Dec 2026, go messages/to-cc/go-depthiso-sig-rho.txt). NOT CHECKED.
Same selection and variables as qcd_iso.py, for prompt muons: events where our IsoMu24 pT filter passed, muhltL3Muons pT > 24,
1.5 < abs(eta) < 2.4, matched dR < 0.05 to a status-1 generator muon with isPromptFinalState. Per muon: our track isolation
(muhltIso025), raw HGCAL isolation (kept TOPCLUS clusters, four depths, dR < 0.3, over pT) and the menu's rho-subtracted sum (sumSub / pT).
Writes ../out/sig_rho_muons.csv. usage: sig_iso.py <run dir>"""
import glob, math, sys
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from amap import values

OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
T = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hv = Handle('edm::ValueMap<float>')
hc, hg, hk, hm = (Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('std::vector<reco::io_v1::GenParticle>'),
                  Handle('std::vector<reco::io_v1::PFCluster>'), Handle(T))


def dr(a, b, c, d):
    return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))


with open(f'{OUT}/sig_rho_muons.csv', 'w') as o:
    o.write('sample,event,odd,pt,eta,iso_raw,iso_sub_menu,trkiso\n')
    for f in sorted(glob.glob(f'{sys.argv[1]}/*/*/out.root')):
        smp = f.split('/')[-3]
        for e in Events(f):
            e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
            if not hk.isValid():
                continue
            cl = []
            for d in D:
                e.getByLabel('hltTopclusPFClusters', d, hk)
                cl += [(k.eta(), k.phi(), k.energy() / math.cosh(k.eta())) for k in hk.product()]
            e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
            e.getByLabel('muhltHgcalIso', 'sumSub', hm); sub = values(hm.product(), cands)
            e.getByLabel('muhltIso025', 'value', hv)
            e.getByLabel('genParticles', hg)
            gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState()]
            ev = e.eventAuxiliary().event()
            for i, c in enumerate(cands):
                if not (c.pt() > 24 and 1.5 < abs(c.eta()) < 2.4):
                    continue
                if not any(dr(g.eta(), g.phi(), c.eta(), c.phi()) < 0.05 for g in gm):
                    continue
                iso = sum(et for eta, phi, et in cl if dr(eta, phi, c.eta(), c.phi()) < 0.3) / c.pt()
                o.write(f'{smp},{ev},{ev % 2},{c.pt():.5g},{c.eta():.5g},{iso:.5g},{sub[i] / c.pt():.5g},{hv.product().get(i):.5g}\n')
