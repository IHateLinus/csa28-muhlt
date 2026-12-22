"""Why do today's L3 muons (hltPhase2L3Muons) match only 25 of 50 barrel generator muons within dR 0.01 in the PF probe, while ours match 49?
(hltmenu 22 Dec 09:07 PT, his "ok, go w muhlt two steps but the 1st one is critical"). NOT CHECKED. Input: the probe job's out.root.
For every prompt generator muon (pT > 20, |eta| < 2.4) where the collection exists: nearest muon by dR of the muon p4, and also by dR of
its inner track, global track and best track; the muon's type, pT, and how many muons lie within dR 0.1 (duplicates).
usage: diag_release_barrel.py <out.root> > ../out/diag_release_barrel.txt"""
import math, sys
from DataFormats.FWLite import Events, Handle
hg = Handle('std::vector<reco::io_v1::GenParticle>')
H = {c: Handle('std::vector<reco::io_v1::Muon>') for c in ['hltPhase2L3Muons', 'muhltL3Muons']}
def dr(a, b, c, d): return math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)
def ref(m, name):
    t = getattr(m, name)()
    return t.get() if t.isNonnull() and t.isAvailable() else None
rows = []
for e in Events(sys.argv[1]):
    ev = e.eventAuxiliary().event(); e.getByLabel('genParticles', hg)
    for c, h in H.items():
        e.getByLabel(c, h)
        if not h.isValid(): continue
        mus = list(h.product())
        for g in hg.product():
            if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4): continue
            best = None
            for m in mus:
                d = dr(g.eta(), g.phi(), m.eta(), m.phi())
                if best is None or d < best[0]: best = (d, m)
            n01 = sum(dr(g.eta(), g.phi(), m.eta(), m.phi()) < 0.1 for m in mus)
            if best is None:
                rows.append((c, ev, g.pt(), g.eta(), None)); continue
            d, m = best
            tk = {n: ref(m, n) for n in ['innerTrack', 'globalTrack', 'outerTrack']}
            dtk = {n: (dr(g.eta(), g.phi(), t.eta(), t.phi()) if t else None) for n, t in tk.items()}
            rows.append((c, ev, g.pt(), g.eta(), dict(dR=d, pt=m.pt(), eta=m.eta(), glb=m.isGlobalMuon(), trk=m.isTrackerMuon(), sa=m.isStandAloneMuon(),
                         n01=n01, nmu=len(mus), dIn=dtk['innerTrack'], dGl=dtk['globalTrack'], dSA=dtk['outerTrack'],
                         ptIn=tk['innerTrack'].pt() if tk['innerTrack'] else None)))
def f(x, p=4): return '-' if x is None else f'{x:.{p}f}'
for c in H:
    for reg, sel in [('barrel |eta|<1.2', lambda a: a < 1.2), ('endcap 1.2-2.4', lambda a: a >= 1.2)]:
        R = [r for r in rows if r[0] == c and sel(abs(r[3]))]
        ok = [r for r in R if r[4] and r[4]['dR'] < 0.01]
        print(f'\n== {c} {reg}: generator muons {len(R)}, nearest muon within dR 0.01 {len(ok)}, within 0.1 {sum(1 for r in R if r[4] and r[4]["dR"] < 0.1)}, '
              f'inner track within 0.01 {sum(1 for r in R if r[4] and r[4]["dIn"] is not None and r[4]["dIn"] < 0.01)}, no muon in event {sum(1 for r in R if not r[4])}')
        print('   event genPt genEta | dR(muon) dR(inner) dR(global) dR(SA) | muon pT inner pT | glb trk sa | muons within 0.1, muons in event')
        for _, ev, pt, eta, x in R:
            if x is None: print(f'   {ev} {pt:.1f} {eta:+.3f} | no muon'); continue
            if x['dR'] < 0.01: continue
            print(f'   {ev} {pt:.1f} {eta:+.3f} | {f(x["dR"])} {f(x["dIn"])} {f(x["dGl"])} {f(x["dSA"])} | {x["pt"]:.1f} {f(x["ptIn"], 1)} | '
                  f'{int(x["glb"])} {int(x["trk"])} {int(x["sa"])} | {x["n01"]} {x["nmu"]}')
