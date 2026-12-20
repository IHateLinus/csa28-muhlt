"""Test of MuhltHgcalDepthIso (20 Dec 2026): run on the release ECAL PF clusters with the release ECAL cone (testDepthIso=1 of menu_cfg.py),
its sum must equal the release ECAL isolation (hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000) muon by muon. usage: check_depthiso.py out.root"""
import sys
from DataFormats.FWLite import Events, Handle
T = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
a, b = Handle(T), Handle(T)
n = bad = 0; mx = 0.
for e in Events(sys.argv[1]):
    e.getByLabel('muhltDepthIsoTest', a); e.getByLabel('hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000', b)
    if not a.isValid() or not b.isValid(): continue
    ya = {k.key.key(): k.val for k in b.product()}
    for k in a.product():
        x, y = k.val, ya[k.key.key()]; n += 1; mx = max(mx, abs(x - y)); bad += abs(x - y) > 1e-3 * max(1., y)
print('muons', n, 'differ (1e-3 relative)', bad, 'largest difference GeV', mx)
