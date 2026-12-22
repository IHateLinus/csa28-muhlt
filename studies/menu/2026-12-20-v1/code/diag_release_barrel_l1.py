"""For every barrel prompt generator muon (pT > 20, |eta| < 1.2) of the PF probe events: is there a today's L3 muon within dR 0.01, and the
nearest L1 GMT tracker muon, as stored in the input (l1tTkMuonsGmt, read by the menu with fixL1=0) and as remade with the barrel stub eta fix
(muhltTkMuonsGmtFix). Distance dR and |delta eta| of the L1 muon to the generator muon. NOT CHECKED. (hltmenu 22 Dec 09:07 PT, step 1.)
usage: diag_release_barrel_l1.py <probe out.root> <input RAW file> > ../out/diag_release_barrel_l1.txt"""
import math, sys
from DataFormats.FWLite import Events, Handle
def dr(a, b, c, d): return math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
def sel(g): return abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 1.2
hg, hm, hf, hs = Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<l1t::io_v1::TrackerMuon>'), Handle('std::vector<l1t::io_v1::TrackerMuon>')
probe = {}
for e in Events(sys.argv[1]):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg); e.getByLabel('hltPhase2L3Muons', hm); e.getByLabel('muhltTkMuonsGmtFix', hf)
    if not hm.isValid(): continue
    for g in hg.product():
        if not sel(g): continue
        found = any(dr(g.eta(), g.phi(), m.eta(), m.phi()) < 0.01 for m in hm.product())
        fix = min(((dr(g.eta(), g.phi(), t.eta(), t.phi()), abs(g.eta() - t.eta())) for t in hf.product()), default=None) if hf.isValid() else None
        probe[(ev, round(g.eta(), 3))] = (g.pt(), g.eta(), found, fix)
stored = {}
for e in Events(sys.argv[2]):
    ev = e.eventAuxiliary().event()
    if not any(k[0] == ev for k in probe): continue
    e.getByLabel('l1tTkMuonsGmt', hs); e.getByLabel('genParticles', hg)
    for g in hg.product():
        k = (ev, round(g.eta(), 3))
        if k in probe and sel(g):
            stored[k] = min(((dr(g.eta(), g.phi(), t.eta(), t.phi()), abs(g.eta() - t.eta())) for t in hs.product()), default=None) if hs.isValid() else None
def f(x): return 'none' if x is None else f'dR {x[0]:.3f} deta {x[1]:.3f}'
for found in (False, True):
    K = [k for k in probe if probe[k][2] == found]
    print(f'\n== barrel generator muons {"WITH" if found else "WITHOUT"} a today L3 muon within dR 0.01: {len(K)}')
    for lab, D in [('stored L1 (menu, fixL1=0)', stored), ('fixed L1', {k: probe[k][3] for k in probe})]:
        n = sum(1 for k in K if D.get(k) is not None and D[k][1] < 0.1)
        print(f'   {lab}: nearest L1 tracker muon with |deta| < 0.1: {n} of {len(K)}')
    for k in sorted(K):
        pt, eta, _, fx = probe[k]
        print(f'   event {k[0]} pT {pt:.1f} eta {eta:+.3f} | stored L1 {f(stored.get(k))} | fixed L1 {f(fx)}')
