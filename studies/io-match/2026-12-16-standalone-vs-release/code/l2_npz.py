"""Standalone muons of the release from the small EDM file. NOT CHECKED. usage: l2_npz.py <in.root> <out.npz>
l2  = hltL2MuonsFromL1TkMuon, as made by the fit. l2v = the same, UpdatedAtVtx (constrained to the beam line, the one the next HLT step reads).
columns: event row, pt, eta, phi, q, valid hits, DT stations, CSC stations, RPC hits, GEM hits, stations with DT or CSC, chi2, ndof
hit = recHits of l2: event row, l2 row, DetId, local x, local y, dimension. fix = fixed L1 tracker muons: event row, pt, eta, phi
seed = seeds: event row, segments in the seed, pt, eta, phi of its L1 tracker muon"""
import sys, numpy as np, ROOT
ROOT.gROOT.SetBatch(True); ROOT.gSystem.Load('libFWCoreFWLite'); ROOT.FWLiteEnabler.enable()
from DataFormats.FWLite import Events, Handle
P = 'MURELFIX'; L = 'hltL2MuonsFromL1TkMuon'; f = ROOT.TFile.Open(sys.argv[1])
print([(b.GetName(), b.GetClassName()) for b in f.Get('Events').GetListOfBranches() if 'hlt' in b.GetName()])
typ = {b.GetName().split('_')[1] + ':' + b.GetName().split('_')[2]: b.GetClassName() for b in f.Get('Events').GetListOfBranches() if b.GetName().count('_') >= 3 and b.GetName().split('_')[0] in ('recoTracks', 'L2MuonTrajectorySeeds')}
inner = lambda k: typ[k].replace('edm::Wrapper<', '', 1).rsplit('>', 1)[0].strip()
TT = inner(L + ':')
ht = Handle(TT); hl = Handle('vector<l1t::io_v1::TrackerMuon>'); hs = Handle(inner('hltL2MuonSeedsFromL1TkMuon:'))
ev, T, hit, fix, seed, bad = [], {'l2': [], 'l2v': []}, [], [], [], 0
for e in Events(sys.argv[1]):
    i = e.eventAuxiliary().id(); n = len(ev); ev.append((i.run(), i.luminosityBlock(), i.event()))
    for k, inst in (('l2', ''), ('l2v', 'UpdatedAtVtx')):
        e.getByLabel((L, inst, P), ht)
        for j, t in enumerate(ht.product()):
            h = t.hitPattern()
            T[k].append((n, t.pt(), t.eta(), t.phi(), t.charge(), t.numberOfValidHits(), h.dtStationsWithValidHits(), h.cscStationsWithValidHits(), h.numberOfValidMuonRPCHits(), h.numberOfValidMuonGEMHits(), h.muonStationsWithValidHits(), t.chi2(), t.ndof()))
            if k == 'l2v': continue
            try:
                for m in range(t.recHitsSize()):
                    r = t.recHit(m)
                    if r.isValid(): p = r.localPosition(); hit.append((n, len(T['l2']) - 1, r.geographicalId().rawId(), p.x(), p.y(), r.dimension()))
            except Exception as x:
                bad += 1
                if bad == 1: print('FIXME hits not readable', x)
    e.getByLabel(('muhltTkMuonsGmtFix', '', P), hl); fix += [(n, m.phPt(), m.phEta(), m.phPhi()) for m in hl.product()]
    e.getByLabel(('hltL2MuonSeedsFromL1TkMuon', '', P), hs)
    for s in hs.product():
        try: m = s.l1tTkMuon(); seed.append((n, s.nHits(), m.phPt(), m.phEta(), m.phPhi()))
        except Exception: seed.append((n, s.nHits(), -1, 0, 0))  # L1 as released is not kept in the output
a = lambda x, c: np.array(x, 'f8').reshape(-1, c)
np.savez_compressed(sys.argv[2], ev=np.array(ev, 'i8').reshape(-1, 3), l2=a(T['l2'], 13), l2v=a(T['l2v'], 13), hit=a(hit, 6), fix=a(fix, 4), seed=a(seed, 5))
print('events', len(ev), 'L2', len(T['l2']), 'updated', len(T['l2v']), 'hits', len(hit), 'fixed L1', len(fix), 'seeds', len(seed), 'tracks with unreadable hits', bad)
