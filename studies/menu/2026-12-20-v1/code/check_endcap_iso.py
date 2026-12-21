"""Check of the endcap isolation rule of MuhltTrackIso (21 Dec 2026): the decision map of muhltIso025 must equal, muon by muon,
barrel (|eta| < 1.5): value < 0.25; endcap: value < 0.15 and muhltHgcalIso sumSub / candidate pT < 0.738. usage: check_endcap_iso.py out.root"""
import sys
from DataFormats.FWLite import Events, Handle
from amap import values

T = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hc, hb, hv, hm = Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('edm::ValueMap<bool>'), Handle('edm::ValueMap<float>'), Handle(T)
n = {'barrel': [0, 0, 0], 'endcap': [0, 0, 0]}   # muons, isolated, disagree
for e in Events(sys.argv[1]):
    e.getByLabel('muhltIso025', hb)
    if not hb.isValid():
        continue
    e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
    e.getByLabel('muhltIso025', 'value', hv); e.getByLabel('muhltHgcalIso', 'sumSub', hm); sub = values(hm.product(), cands)
    for i, c in enumerate(cands):
        r = hv.product().get(i); d = bool(hb.product().get(i))
        reg = 'endcap' if abs(c.eta()) >= 1.5 else 'barrel'
        exp = (r < 0.15 and sub[i] / c.pt() < 0.738) if reg == 'endcap' else r < 0.25
        n[reg][0] += 1; n[reg][1] += d; n[reg][2] += d != exp
print('region: muons, isolated by the module, disagree with the rule:', n)
