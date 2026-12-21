"""Why MuhltPromptMuons loses good muons (21 Dec 2026). NOT CHECKED. Reads the diagnostic run (diag_cfg.py) and, for each prompt generator muon
of out/l3_loss_muons.csv that the release finds and ours does not: the nearest HLT general track (dR to the generator muon), its pT, chi2/ndof and
valid hits; the station bit mask our producer stored for that track ("stations", bits 0-3 MB1-4, 4-7 ME1-4); the nearest L1 tracker muon; the release
L3 muon. The producer's rule: track pT > 3, chi2/ndof < 2.04 when pT <= 200, stations passing >= 1 in |eta| < 1.24 with an L1 tracker muon
(pT > 2 within dR 0.025 of the track), else >= 2. usage: diag_lost.py > ../out/diag_lost.txt"""
import csv, math
from DataFormats.FWLite import Events, Handle

D = '/ceph/users/yagil/muhlt/menu-v1-v3rho/diag-lost-muons-1fa6cd3/out.root'
lost = {(r['sample'], int(r['event'])): r for r in csv.DictReader(open('../out/l3_loss_muons.csv')) if r['release'] == '1' and r['ours'] == '0'}
hg, ht, hs, hl, hr, ho = (Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<reco::io_v1::Track>'), Handle('std::vector<int>'),
                          Handle('std::vector<l1t::io_v1::TrackerMuon>'), Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<reco::io_v1::Muon>'))


def dr(a, b, c, d):
    dp = abs(b - d); dp = 2 * math.pi - dp if dp > math.pi else dp
    return math.hypot(a - c, dp)


def bits(m):
    return ' '.join([f'MB{i + 1}' for i in range(4) if m >> i & 1] + [f'ME{i + 1}' for i in range(4) if m >> (i + 4) & 1]) or 'none'


seen = set(); cause = []
for e in Events(D):
    ev = e.eventAuxiliary().event()
    e.getByLabel('genParticles', hg)
    for g in hg.product():
        if not (abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState() and g.pt() > 20 and abs(g.eta()) < 2.4):
            continue
        key = [k for k in lost if k[1] == ev and abs(float(lost[k]['pt']) - g.pt()) < 0.01 * g.pt() and abs(float(lost[k]['eta']) - g.eta()) < 0.01]
        if not key:
            continue
        seen.add(key[0])
        e.getByLabel('hltGeneralTracks', ht); e.getByLabel(('muhltL3Muons', 'stations'), hs); e.getByLabel('muhltTkMuonsGmtFix', hl)
        e.getByLabel('hltPhase2L3Muons', hr); e.getByLabel('muhltL3Muons', ho)
        trk = list(ht.product()); st = list(hs.product())
        print(f'\n== {key[0][0]} event {ev}: gen pT {g.pt():.1f} eta {g.eta():+.3f} phi {g.phi():+.3f}   (tracks {len(trk)}, station masks {len(st)})')
        near = sorted(((dr(g.eta(), g.phi(), t.eta(), t.phi()), j) for j, t in enumerate(trk)))[:2]
        for d, j in near:
            t = trk[j]; ndof = t.ndof()
            l1 = min([(dr(t.eta(), t.phi(), o.eta(), o.phi()), o.phPt()) for o in hl.product()] or [(9., 0.)])
            print(f'  track {j:4d} dR {d:.4f} pT {t.pt():6.1f} chi2/ndof {t.chi2() / ndof if ndof else -1:5.2f} hits {t.numberOfValidHits():2d} '
                  f'stations {bits(st[j]) if j < len(st) else "n/a"} | nearest L1 dR {l1[0]:.3f} pT {l1[1]:.1f}')
        d0, j0 = near[0]; t0 = trk[j0]; c0 = t0.chi2() / t0.ndof() if t0.ndof() else 99.
        nst = bin(st[j0]).count('1') if j0 < len(st) else 0
        why = ('no general track within dR 0.01' if d0 > 0.01 else 'chi2/ndof above 2.04' if c0 >= 2.04 and t0.pt() <= 200 else
               f'segment stations {nst}, need {1 if abs(t0.eta()) < 1.24 else 2}')
        cause.append((why, g.eta(), g.pt())); print(f'  cause: {why}')
        r = min(((dr(g.eta(), g.phi(), m.eta(), m.phi()), m) for m in hr.product()), key=lambda x: x[0])
        m = r[1]
        print(f'  release L3 dR {r[0]:.4f} pT {m.pt():.1f} matched stations {m.numberOfMatchedStations()}')   # its track collection is not stored
import collections
print('\ncauses (first failing step):')
for k, v in sorted(collections.Counter(c[0].split(',')[0] if c[0].startswith('segment') else c[0] for c in cause).items()):
    print(f'  {v:3d}  {k}  |eta| ' + ' '.join(f'{abs(c[1]):.2f}' for c in cause if (c[0].split(',')[0] if c[0].startswith('segment') else c[0]) == k))
print(f'\nlost muons found in the diagnostic output: {len(seen)} of {len(lost)}; missing: {sorted(set(lost) - seen)}')
