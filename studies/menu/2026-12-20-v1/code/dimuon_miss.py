"""Item 7 (21 Dec 2026): the odd ZMM events of check 2 where the release dimuon path fires and ours stops at the first muon filter
(muhltL3fL1DoubleMu155fPreFiltered27 / 8, HLTMuonTrkL1TkMuFilter: minN 2, per muon dR < 0.3 to a GMTTkMuon object of the L1 seed
pDoubleTkMuon15_7, numberOfMatchedStations >= 1, pT >= 27 / 8). For each event: prompt generator muons, the L1 seed objects, release L3 muons
(hltPhase2L3Muons) and ours (muhltL3Muons), each muon with the three filter tests. NOT CHECKED. usage: dimuon_miss.py > ../out/dimuon_miss.txt"""
import glob, math
from DataFormats.FWLite import Events, Handle

O = '/ceph/users/yagil/muhlt/menu-v1/check2/RelValZMM_14'
PATHS = [('Mu37_Mu27', 'HLT_Mu37_Mu27_FromL1TkMuon', 27.), ('Mu17_Mu8', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon', 8.)]
FIRST = {'Mu37_Mu27': 'muhltL3fL1DoubleMu155fPreFiltered27', 'Mu17_Mu8': 'muhltL3fL1DoubleMu155fPreFiltered8'}
ht, hg, hb, hr, ho = (Handle('edm::TriggerResults'), Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::map<std::string,l1t::io_v1::P2GTAlgoBlock>'),
                      Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<reco::io_v1::Muon>'))
hl = Handle('std::vector<l1t::io_v1::TrackerMuon>')


def dr(a, b, c, d):
    dp = abs(b - d); dp = 2 * math.pi - dp if dp > math.pi else dp
    return math.hypot(a - c, dp)


def tests(m, l1, ptmin):
    d = min([dr(m.eta(), m.phi(), o.eta(), o.phi()) for o in l1] or [9.])
    ok = d < 0.3 and m.numberOfMatchedStations() >= 1 and m.pt() >= ptmin
    return f'pT {m.pt():6.1f} eta {m.eta():+5.2f} phi {m.phi():+5.2f} dR(L1) {d:4.2f} stations {m.numberOfMatchedStations()} {"PASS" if ok else "fail"}'


n = 0
for f in sorted(glob.glob(f'{O}/*/out.root')):
    for e in Events(f):
        ev = e.eventAuxiliary().event()
        if ev % 2 == 0:
            continue
        e.getByLabel(('TriggerResults', '', 'MUHLT'), ht); tr = ht.product(); nm = e.object().triggerNames(tr)
        idx = {nm.triggerName(i): i for i in range(tr.size())}
        for pn, pp, ptmin in PATHS:
            if not (tr.accept(idx[pp]) and not tr.accept(idx['MUHLT_' + pp])):
                continue
            n += 1
            e.getByLabel('genParticles', hg); e.getByLabel('l1tGTAlgoBlockProducer', hb)
            e.getByLabel('hltPhase2L3Muons', hr); e.getByLabel('muhltL3Muons', ho)
            # FIXME: the GT candidates the seed objects point to are not stored in the check 2 outputs. Stand-in: the L1 tracker muons the GT read
            # (muhltTkMuonsGmtFix, check 2 ran with fixL1=1) with pT > 7 GeV, the lower leg of pDoubleTkMuon15_7. The seed quality and eta cuts are not applied.
            e.getByLabel('muhltTkMuonsGmtFix', hl); l1 = [o for o in hl.product() if o.phPt() > 7]
            print(f'  L1 seed fired: {hb.product().at("pDoubleTkMuon15_7").decisionBeforeBxMaskAndPrescale()}')
            print(f'\n== {pn} event {ev} ({f.split("/")[-2][:8]}), release fires, ours fails')
            for g in hg.product():
                if abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 5:
                    print(f'  gen      pT {g.pt():6.1f} eta {g.eta():+5.2f} phi {g.phi():+5.2f}')
            for o in l1:
                print(f'  L1 tkmu  pT {o.pt():6.1f} eta {o.eta():+5.2f} phi {o.phi():+5.2f}')
            for m in hr.product():
                print('  release  ' + tests(m, l1, ptmin))
            for m in ho.product():
                print('  ours     ' + tests(m, l1, ptmin))
print(f'\n{n} path decisions')
