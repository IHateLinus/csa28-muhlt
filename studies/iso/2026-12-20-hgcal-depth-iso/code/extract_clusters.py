"""HGCAL depth isolation, step 2 (20 Dec 2026). Go: messages/to-cc/go-depthiso-keepclusters.txt. NOT CHECKED.
Input: /ceph/users/yagil/muhlt/menu-v1/depthiso-l8 (menu_cfg.py with keepTopclus=1, fixed L1, TOPCLUS hadronic 2 from CE-H layer 8 as the
menu). Clusters exist in events where our IsoMu24 copy passed its muon pT filter.
Writes two tables:
  ../out/l8_muons.csv   one row per muon of muhltL3Muons: sample, event, parity, pT, eta, phi, our track isolation, generator match
                        (1 prompt, 2 from a tau decay, 0 other matched, -1 none), muon index.
  ../out/l8_clusters.csv one row per (muon, TOPCLUS cluster within dR < 0.5 of it): muon key, depth, dR, ET, energy.
  ../out/l8_rc.csv      pileup estimate: per muon and depth, the ET sum in a cone of 0.3 at the same eta and phi + pi/2 and phi - pi/2
                        (random cones), skipped (empty) when such a cone is within 0.6 of any muon of the event.
usage: extract_clusters.py"""
import glob, math, csv, sys
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
O = '/ceph/users/yagil/muhlt/menu-v1/depthiso-l8'  # local files (55 jobs, 15:01 PT)
O2 = '/ceph/users/yagil/muhlt/menu-v1/depthiso-l8-grid'  # 15 ZMM + 10 W more files read from the grid (17:02-17:25 PT)
OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
S = [('ZMM', 'RelValZMM_14'), ('WToMuNu', 'RelValWToMuNu_14TeV'), ('TTbar', 'RelValTTbar_14TeV')]
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
hc, hv, hg, hk = (Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('edm::ValueMap<float>'),
                  Handle('std::vector<reco::io_v1::GenParticle>'), Handle('std::vector<reco::io_v1::PFCluster>'))
wm = csv.writer(open(f'{OUT}/l8_muons.csv', 'w')); wc = csv.writer(open(f'{OUT}/l8_clusters.csv', 'w')); wr = csv.writer(open(f'{OUT}/l8_rc.csv', 'w'))
wm.writerow(['mu', 'sample', 'run', 'lumi', 'evt', 'odd', 'pt', 'eta', 'phi', 'trkiso', 'gen'])
wc.writerow(['mu', 'depth', 'dr', 'et', 'e'])
wr.writerow(['mu', 'depth', 'rc1', 'rc2'])


def dr(a, b, c, d):
    return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))


key = 0; n = {}
for sn, sd in S:
    n[sn] = [0, 0]
    for f in sorted(glob.glob(f'{O}/{sd}/*/out.root')) + sorted(glob.glob(f'{O2}/{sd}/*/out.root')):
        for e in Events(f):
            e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
            if not hk.isValid():
                continue
            cl = {}
            for d in D:
                e.getByLabel('hltTopclusPFClusters', d, hk)
                cl[d] = [(k.eta(), k.phi(), k.energy() / math.cosh(k.eta()), k.energy()) for k in hk.product()]
            e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
            e.getByLabel('muhltIso025', 'value', hv); e.getByLabel('genParticles', hg)
            gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1]
            x = e.eventAuxiliary(); n[sn][0] += 1
            for i, c in enumerate(cands):
                best = None
                for g in gm:
                    dd = dr(g.eta(), g.phi(), c.eta(), c.phi())
                    if dd < 0.05 and (best is None or dd < best[0]):
                        best = (dd, g)
                gen = -1 if best is None else (1 if best[1].isPromptFinalState() else 2 if best[1].isDirectPromptTauDecayProductFinalState() else 0)
                wm.writerow([key, sn, x.run(), x.luminosityBlock(), x.event(), x.event() % 2, round(c.pt(), 3), round(c.eta(), 4),
                             round(c.phi(), 4), round(hv.product().get(i), 5), gen])
                if abs(c.eta()) > 1.3:
                    rcs = [c.phi() + math.pi / 2, c.phi() - math.pi / 2]
                    ok = [all(dr(c.eta(), p, m.eta(), m.phi()) > 0.6 for m in cands) for p in rcs]
                    for d in D:
                        for (eta, phi, et, en) in cl[d]:
                            dd = dr(eta, phi, c.eta(), c.phi())
                            if dd < 0.5:
                                wc.writerow([key, d, round(dd, 4), round(et, 4), round(en, 4)])
                        s = [round(sum(et for (eta, phi, et, en) in cl[d] if dr(eta, phi, c.eta(), p) < 0.3), 4) if ok[j] else ''
                             for j, p in enumerate(rcs)]
                        wr.writerow([key, d] + s)
                key += 1; n[sn][1] += 1
print('events with clusters and muons written:', n)
