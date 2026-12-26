"""Legs whose own L1 muon did not fire the path's seed (26 Dec 2026, his "yes to all three muon points", point 3). NOT CHECKED. Reads only.
usage: seed_legs.py <sample> <out.root of the 23 Dec ours-fixL1 run>
Own L1 muon = muhltL3Muons "l1" index into muhltTkMuonsGmtFix (nearest within dR 0.025, L1 pT > 2). Fired the seed = that L1 muon is one of the GMTTkMuons
objects the Global Trigger algorithm of the filter lists (key in l1tGTProducer:GMTTkMuons = index in muhltTkMuonsGmtFix, checked here on pT, eta, phi).
For every accepted path, each filter's objects are matched to our muons, legs that break a rule are removed and the filter count (minN) is asked again:
 R1 type 4 out; R2 types 4 and 2 out; R3 own L1 muon fired the seed (types 4 and 2 out too)."""
import sys, math, collections, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable()
for l in ("DataFormatsFWLite", "DataFormatsMuonReco", "DataFormatsL1TMuonPhase2", "DataFormatsL1Trigger"): ROOT.gSystem.Load("lib" + l)
A1, A2, A3, AT = 'pSingleTkMuon22', 'pDoubleTkMuon15_7', 'pTripleTkMuon5_3_3', 'pPuppiTauTkMuon42_18'
P = {'HLT_IsoMu24_FromL1TkMuon': (A1, {'muhltL3fL1TkSingleMu22L3Filtered24Q': 1, 'muhltL3crIsoL1TkSingleMu22L3f24QTrkIso0p25': 1}),
     'HLT_Mu50_FromL1TkMuon': (A1, {'muhltL3fL1TkSingleMu22L3Filtered50Q': 1}),
     'HLT_Mu37_Mu27_FromL1TkMuon': (A2, {'muhltL3fL1DoubleMu155fPreFiltered27': 2, 'muhltL3fL1DoubleMu155fFiltered37': 1}),
     'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon': (A2, {'muhltL3fL1DoubleMu155fPreFiltered8': 2, 'muhltL3fL1DoubleMu155fFiltered17': 1, 'muhltDiMuon178RelTrkIsoFiltered0p4': 2, 'muhltDiMuon178RelTrkIsoFiltered0p4DzFiltered0p2': 2}),
     'HLT_TriMu_10_5_5_DZ_FromL1TkMuon': (A3, {'muhltL3fL1TkTripleMu533PreFiltered555': 3, 'muhltL3fL1TkTripleMu533L3Filtered1055': 1, 'muhltL3fL1TkTripleMu533L31055DZFiltered0p2': 3}),
     'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1': (AT, {'muhltL3fL1TkSingleMu18Filtered20': 1, 'muhltL3crIsoL1TkSingleMu18f20TrkIso0p25': 1})}
hTR = Handle("edm::TriggerResults"); hTE = Handle("trigger::TriggerEvent"); hC = Handle("std::vector<reco::io_v1::RecoChargedCandidate>"); hI = Handle("std::vector<int>")
hL = Handle("std::vector<l1t::io_v1::TrackerMuon>"); hG = Handle("std::vector<reco::io_v1::GenParticle>"); hA = Handle("std::map<std::string,l1t::io_v1::P2GTAlgoBlock>")
D = lambda a, b, c, d: math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
name = sys.argv[1]; N = collections.Counter(); det = []; nchk = nbad = nev = 0; same = collections.Counter()
for e in Events(sys.argv[2]):
    nev += 1; e.getByLabel(("TriggerResults", "", "HLTX"), hTR); tr = hTR.product(); nm = e.object().triggerNames(tr)
    acc = [p for p in P if tr.accept(nm.triggerIndex(p))]
    if not acc: continue
    e.getByLabel(("hltTriggerSummaryAOD", "", "HLTX"), hTE); te = hTE.product(); ob = te.getObjects(); F = {}
    for i in range(te.sizeFilters()):
        lab = str(te.filterTag(i).label())
        if lab.startswith('muhlt'): F[lab] = sorted({(ob[k].pt(), ob[k].eta(), ob[k].phi()) for k in te.filterKeys(i)})
    e.getByLabel(("muhltL3Muons", "", "HLTX"), hC); c = hC.product(); mu = [(x.pt(), x.eta(), x.phi()) for x in c]
    e.getByLabel(("muhltL3Muons", "type", "HLTX"), hI); ty = list(hI.product()); e.getByLabel(("muhltL3Muons", "l1", "HLTX"), hI); l1 = list(hI.product())
    e.getByLabel(("muhltTkMuonsGmtFix", "", "HLTX"), hL); L = hL.product(); e.getByLabel(("l1tGTAlgoBlockProducer", "", "HLTX"), hA); al = hA.product()
    e.getByLabel(("genParticles", "", ""), hG); g = [(x.pt(), x.eta(), x.phi()) for x in hG.product() if x.status() == 1 and abs(x.pdgId()) == 13]
    for p in acc:
        an, flt = P[p]; N[p, 'acc'] += 1; blk = al.at(an); keys = set()
        for o in blk.trigObjects():
            if int(o.objectType()) != 9: continue   # 9 = GMTTkMuons in P2GTCandidate::ObjectType
            k = int(o.key()); keys.add(k); nchk += 1; nbad += not (D(o.eta(), o.phi(), L[k].phEta(), L[k].phPhi()) < 0.003 and abs(o.pt() - L[k].phPt()) < 0.05)
        bad = [False] * 3; why = []
        for f, need in flt.items():
            idx = []
            for q in F.get(f, []):
                m = [i for i, x in enumerate(mu) if D(x[1], x[2], q[1], q[2]) < 1e-3 and abs(x[0] / q[0] - 1) < 1e-3]
                if len(m) != 1: raise SystemExit('leg without a unique muon %s %s' % (f, q))
                idx.append(m[0])
            if len(idx) < need: raise SystemExit('fewer legs than minN %s' % f)
            ok = [[i for i in idx if ty[i] != 4], [i for i in idx if ty[i] == 1], [i for i in idx if ty[i] == 1 and l1[i] in keys]]
            for r in range(3): bad[r] |= len(ok[r]) < need
            why += [i for i in idx if i not in ok[2]]
            if need > 1 and len({l1[i] for i in ok[2]}) < need <= len(ok[2]): same[p] += 1
        for r in range(3): N[p, r] += bad[r]
        if bad[2]:
            t = []
            for i in sorted(set(why)):
                q = min(g, key=lambda x: D(x[1], x[2], mu[i][1], mu[i][2]), default=None)
                t.append('type %d pT %.1f eta %.2f L1 pT %s gen %s' % (ty[i], mu[i][0], mu[i][1], '%.1f' % L[l1[i]].phPt() if l1[i] >= 0 else '-', 'pT %.1f' % q[0] if q and D(q[1], q[2], mu[i][1], mu[i][2]) < .05 else 'none'))
            det.append('  %s event %d %s: %s' % (name, e.eventAuxiliary().event(), p[4:16], ' | '.join(t)))
print('%s events %d, seed objects checked against the L1 muon with their key %d, not agreeing %d' % (name, nev, nchk, nbad))
for p in P:
    if N[p, 'acc']: print('  %-14s accepts %4d lost: type 4 out %d, types 4 and 2 out %d, own L1 muon fired the seed %d | filters with two legs on one L1 muon %d' % (p[4:18], N[p, 'acc'], N[p, 0], N[p, 1], N[p, 2], same[p]))
print('\n'.join(det))
