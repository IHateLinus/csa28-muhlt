"""Pilot of the lost-muon fixes (21 Dec 2026, his "go, run the QCD and MinBias side by side"). NOT CHECKED. Input: the 24 diagnostic events rerun
with the 8 side-by-side versions of muhltL3Muons (diag_cfg.py with FIXVAR=1). For each lost muon of out/diag_lost.txt (cause given there): which
versions find a muon within dR 0.01 of the generator muon. Expected: none in fxBase, wheel-gap ones in fxGap*, chi2 ones in fxChi*, one-station in fxOne*.
usage: fix_pilot.py > ../out/fix_pilot.txt"""
import math, re
from DataFormats.FWLite import Events, Handle
D = '/ceph/users/yagil/muhlt/menu-v1-v3rho/fix-variants-pilot-diag24/out.root'
V = ['fxBase', 'fxGap125', 'fxGap150', 'fxChi26', 'fxChi30', 'fxOne124', 'fxOne21', 'fxAll']
lost = {}
for blk in open('../out/diag_lost.txt').read().split('\n== ')[1:]:
    m = re.match(r'(\S+) event (\d+): gen pT ([\d.]+) eta ([-+\d.]+)', blk); c = re.search(r'cause: (.*)', blk)
    if m: lost[(int(m.group(2)), round(float(m.group(4)), 2))] = c.group(1).strip() if c else '?'
hg = Handle('std::vector<reco::io_v1::GenParticle>'); H = {v: Handle('std::vector<reco::io_v1::Muon>') for v in V}
def dr(a, b, c, d): return math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
seen = set(); tab = {}
for e in Events(D):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg)
    for g in hg.product():
        if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4): continue
        k = (ev, round(g.eta(), 2))
        if k not in lost or k in seen: continue
        seen.add(k); f = []
        for v in V:
            e.getByLabel(v, H[v]); f.append(v if H[v].isValid() and any(dr(g.eta(), g.phi(), m.eta(), m.phi()) < 0.01 for m in H[v].product()) else '-')
        print(f'event {ev} eta {g.eta():+.3f} pT {g.pt():.1f} | {lost[k]} | found by: {" ".join(x for x in f if x != "-") or "none"}')
        for v, x in zip(V, f): tab.setdefault((lost[k], v), 0); tab[(lost[k], v)] += x != '-'
print(f'lost muons seen {len(seen)} of {len(lost)}')
for c in sorted({c for c, _ in tab}):
    print(f'{c}: ' + ' '.join(f'{v} {tab[(c, v)]}' for v in V))
