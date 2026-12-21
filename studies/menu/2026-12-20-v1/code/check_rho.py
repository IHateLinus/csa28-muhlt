"""Check of the C++ rho producer and of the rho-subtracted depth isolation against an independent Python recomputation (20 Dec 2026).
Input: output of menu_cfg.py with rho=1 keepTopclus=1 (full TOPCLUS collections, hltHgcalTowerRho products, muhltHgcalIso maps).
Python recomputes: tiles abs(eta) bands from the producer's etaEdges, 12 phi tiles, tower ET = sum of cluster ET over the four depths, tiles
whose centre is within 0.4 of any muhltL3Muons candidate left out, median of tower ET / area per band; depth rho = tower x share
(shares read from the cfi); raw depth isolation (cone 0.3, ET) and subtracted = raw - scale x depth rho(band of the muon) x pi 0.3^2.
usage: check_rho.py <out.root> -> prints the largest differences"""
import math, sys
import numpy as np
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/HLTPileup/TowerRho/python')
import amap
from hgcalTowerRho_cfi import hgcalTowerRho as cfg
D = ['EM1', 'EM2', 'HAD1', 'HAD2']; N = ['em1', 'em2', 'had1', 'had2']; SCALE = [1.05, 1.03, 1.11, 1.11]
SH = np.array(cfg.shares.value()).reshape(-1, 4); NPHI = cfg.nPhi.value()
hk, hc, hv = Handle('std::vector<reco::io_v1::PFCluster>'), Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('std::vector<double>')
hm = Handle('edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >')


def dr2(a, b, c, d):
    return (a - c) ** 2 + math.remainder(b - d, 2 * math.pi) ** 2


worst = {'tower': 0., 'depth rho': 0., 'raw': 0., 'sub': 0., 'sumSub': 0.}; nev = nmu = 0
for e in Events(sys.argv[1]):
    e.getByLabel('hltHgcalTowerRho', 'tower', hv)
    if not hv.isValid():
        continue
    tower_cpp = list(hv.product()); e.getByLabel('hltHgcalTowerRho', 'etaEdges', hv); E = list(hv.product()); NB = len(E) - 1
    e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
    cl = {}
    for d in D:
        e.getByLabel('hltTopclusPFClusters', d, hk); cl[d] = [(k.eta(), k.phi(), k.energy() / math.cosh(k.eta())) for k in hk.product()]
    t = np.zeros((2, NB, NPHI)); dphi = 2 * math.pi / NPHI
    for d in D:
        for eta, phi, et in cl[d]:
            a = abs(eta)
            if a < E[0] or a >= E[-1]:
                continue
            b = int(np.searchsorted(E, a, side='right')) - 1
            t[0 if eta > 0 else 1, b, min(int((phi + math.pi) / dphi), NPHI - 1)] += et
    tower = []
    for b in range(NB):
        v = [t[s, b, p] / ((E[b + 1] - E[b]) * dphi) for s in (0, 1) for p in range(NPHI)
             if all(dr2((1 if s == 0 else -1) * 0.5 * (E[b] + E[b + 1]), -math.pi + (p + 0.5) * dphi, c.eta(), c.phi()) > 0.16 for c in cands)]
        tower.append(float(np.median(v)) if v else 0.)
    worst['tower'] = max(worst['tower'], max(abs(x - y) / max(y, 1e-3) for x, y in zip(tower_cpp, tower)))
    for j, d in enumerate(D):
        e.getByLabel('hltHgcalTowerRho', d, hv)
        worst['depth rho'] = max(worst['depth rho'], max(abs(x - tower[b] * SH[b, j]) / max(tower[b] * SH[b, j], 1e-3) for b, x in enumerate(hv.product())))
    tot = [0.] * len(cands)
    for j, n in enumerate(N):
        e.getByLabel('muhltHgcalIso', n, hm); raw = amap.values(hm.product(), cands)
        e.getByLabel('muhltHgcalIso', n + 'Sub', hm); sub = amap.values(hm.product(), cands)
        for i, c in enumerate(cands):
            r = sum(et for eta, phi, et in cl[D[j]] if dr2(eta, phi, c.eta(), c.phi()) < 0.09)
            a = abs(c.eta()); b = int(np.searchsorted(E, a, side='right')) - 1
            s = r - (SCALE[j] * tower[b] * SH[b, j] * math.pi * 0.09 if E[0] <= a < E[-1] else 0.)
            tot[i] += s
            worst['raw'] = max(worst['raw'], abs(raw[i] - r)); worst['sub'] = max(worst['sub'], abs(sub[i] - s))
    e.getByLabel('muhltHgcalIso', 'sumSub', hm); ss = amap.values(hm.product(), cands)
    for i in range(len(cands)):
        worst['sumSub'] = max(worst['sumSub'], abs(ss[i] - tot[i]))
    nev += 1; nmu += len(cands)
print(f'events {nev}, muons {nmu}. Largest difference C++ against Python: tower rho and depth rho relative, isolation values in GeV')
print({k: f'{v:.2e}' for k, v in worst.items()})
