"""Fake cost of the lost-muon fixes (21 Dec 2026, his "go, run the QCD and MinBias side by side"). NOT CHECKED. Input: fix-variants-fakes jobs
(menu_cfg.py fixVariants=1, 8 versions of muhltL3Muons side by side in every event). Per sample and version: muons of today's rule (fxBase) and the
extra muons a loosened version adds (same general track, by track key, not in fxBase), above 3 and above 20 GeV. Each extra muon is classed by the
generator particle nearest within dR 0.05 (status 1, charged, pT > 1): prompt muon (isPromptFinalState), muon from a hadron decay, charged hadron
(decay in flight or punch-through), or nothing. usage: fix_fakes.py <job dir> [csv out] > ../out/fix_fakes.txt"""
import sys, glob, math, os, csv
from collections import Counter
from DataFormats.FWLite import Events, Handle
V = ['fxBase', 'fxGap125', 'fxGap150', 'fxChi26', 'fxChi30', 'fxOne124', 'fxOne21', 'fxAll']
K = ['prompt muon', 'muon from hadron decay', 'charged hadron', 'nothing']
hg = Handle('std::vector<reco::io_v1::GenParticle>'); H = {v: Handle('std::vector<reco::io_v1::Muon>') for v in V}


def dr(a, b, c, d):
    return math.hypot(a - c, (b - d + math.pi) % (2 * math.pi) - math.pi)


def kind(m, gens):
    best = None
    for g in gens:
        d = dr(m.eta(), m.phi(), g.eta(), g.phi())
        if d < 0.05 and (best is None or d < best[0]):
            best = (d, g)
    if best is None:
        return 'nothing'
    g = best[1]
    if abs(g.pdgId()) == 13:
        return 'prompt muon' if g.isPromptFinalState() else 'muon from hadron decay'
    return 'charged hadron'


rows = []; nev = Counter(); cnt = Counter()
for f in sorted(glob.glob(sys.argv[1] + '/*/*/out.root')):
    s = f.split('/')[-3]; log = f.replace('out.root', 'job.log')
    if not os.path.exists(log) or 'rc=0' not in open(log).read():
        print('SKIP not finished', f); continue
    for e in Events(f):
        nev[s] += 1; e.getByLabel('genParticles', hg)
        gens = [g for g in hg.product() if g.status() == 1 and g.charge() != 0 and g.pt() > 1]
        mus = {}
        for v in V:
            e.getByLabel(v, H[v]); mus[v] = {m.innerTrack().key(): m for m in H[v].product()} if H[v].isValid() else {}
        base = mus['fxBase']
        for v in V:
            for k, m in mus[v].items():
                if v != 'fxBase' and k in base:
                    continue
                c = kind(m, gens) if v != 'fxBase' else None
                for pt in (3, 20):
                    if m.pt() > pt:
                        cnt[(s, v, pt)] += 1
                        if c: cnt[(s, v, pt, c)] += 1
                if c:
                    rows.append([s, e.eventAuxiliary().event(), v, f'{m.pt():.1f}', f'{m.eta():.3f}', c])
out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__)) + '/../out/fix_fakes_muons.csv'
with open(out, 'w') as o:
    w = csv.writer(o); w.writerow(['sample', 'event', 'version', 'pt', 'eta', 'nearest generator']); w.writerows(rows)
for s in sorted(nev):
    print(f'\n== {s}, {nev[s]} events. fxBase = muons of today\'s rule; other rows = extra muons the version adds, by nearest generator particle')
    for pt in (3, 20):
        for v in V:
            x = f'{v} pT > {pt}: {cnt[(s, v, pt)]}'
            if v != 'fxBase':
                x += ' (' + ', '.join(f'{k} {cnt[(s, v, pt, k)]}' for k in K) + ')'
            print(x)
