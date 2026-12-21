"""HGCAL depth isolation at PU140 and PU200, with and without tower rho (20 Dec 2026). A. Yagil 17:4x PT "do the PU140 test". NOT CHECKED.
Input: finished chunks of /ceph/users/yagil/muhlt/menu-v1/depthiso-l8-pu-chunks (DYToLL_M-50 Phase2Fall26 PU140 and PU200, menu_cfg.py
keepTopclus=1, layer 8). Prompt muons: our L3 muons pT > 24, 1.5 < abs(eta) < 2.4, matched (dR < 0.05) to a status-1 prompt generator muon.
Per muon and depth: ET of TOPCLUS clusters within dR < 0.3 (no veto, no threshold), over pT. Rho: tower rho as HgcalTowerRhoProducer
(all four depths summed, median per abs(eta) band of 0.2 from 1.5, 12 phi tiles, tiles within 0.4 of any L3 muon left out), depth rho =
tower x share (cfi), subtracted = sum - scale x depth rho x pi 0.3^2 (scales 1.05, 1.03, 1.11, 1.11 as menu_cfg rho=1).
Cuts at the 99% point of PU200 even-event muons; efficiency on PU200 odd events and on all PU140 muons, with 68% intervals.
usage: ana_pu.py -> ../out/ana_pu.txt"""
import glob, math, os, sys
import numpy as np
from scipy.stats import beta
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/HLTPileup/TowerRho/python')
from hgcalTowerRho_cfi import hgcalTowerRho as cfg
D = ['EM1', 'EM2', 'HAD1', 'HAD2']; SCALE = np.array([1.05, 1.03, 1.11, 1.11])
E = list(cfg.etaEdges.value()); NB = len(E) - 1; NPHI = cfg.nPhi.value(); SH = np.array(cfg.shares.value()).reshape(NB, 4)
DPHI = 2 * math.pi / NPHI
hk, hc, hg = (Handle('std::vector<reco::io_v1::PFCluster>'), Handle('std::vector<reco::io_v1::RecoChargedCandidate>'),
              Handle('std::vector<reco::io_v1::GenParticle>'))
O = '/ceph/users/yagil/muhlt/menu-v1/depthiso-l8-pu-chunks'


def dr2(a, b, c, d):
    return (a - c) ** 2 + math.remainder(b - d, 2 * math.pi) ** 2


rows = []; nev = {}; rhos = {}
for pu in ('PU140', 'PU200'):
    nev[pu] = 0; rhos[pu] = []
    for ch in sorted(glob.glob(f'{O}/DYToLL_M-50_{pu}/*/chunk*/')):
        if not os.path.exists(ch + 'done'):
            continue
        for e in Events(ch + 'out.root'):
            nev[pu] += 1
            e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
            if not hk.isValid():
                continue
            e.getByLabel('muhltL3Muons', hc); mus = list(hc.product())
            e.getByLabel('genParticles', hg); gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1 and g.isPromptFinalState()]
            cl = {}; t = np.zeros((2, NB, NPHI))
            for d in D:
                e.getByLabel('hltTopclusPFClusters', d, hk)
                cl[d] = [(k.eta(), k.phi(), k.energy() / math.cosh(k.eta())) for k in hk.product()]
                for eta, phi, et in cl[d]:
                    a = abs(eta)
                    if E[0] <= a < E[-1]:
                        t[0 if eta > 0 else 1, int(np.searchsorted(E, a, side='right')) - 1, min(int((phi + math.pi) / DPHI), NPHI - 1)] += et
            tower = []
            for b in range(NB):
                v = [t[s, b, p] / ((E[b + 1] - E[b]) * DPHI) for s in (0, 1) for p in range(NPHI)
                     if all(dr2((1 if s == 0 else -1) * 0.5 * (E[b] + E[b + 1]), -math.pi + (p + 0.5) * DPHI, c.eta(), c.phi()) > 0.16 for c in mus)]
                tower.append(float(np.median(v)) if v else 0.)
            rhos[pu].append(tower)
            odd = e.eventAuxiliary().event() % 2
            for c in mus:
                if c.pt() < 24 or not 1.5 < abs(c.eta()) < 2.4:
                    continue
                if not any(dr2(g.eta(), g.phi(), c.eta(), c.phi()) < 0.0025 for g in gm):
                    continue
                b = int(np.searchsorted(E, abs(c.eta()), side='right')) - 1
                raw = np.array([sum(et for eta, phi, et in cl[d] if dr2(eta, phi, c.eta(), c.phi()) < 0.09) for d in D])
                sub = raw - SCALE * tower[b] * SH[b] * math.pi * 0.09
                rows.append((pu == 'PU140', odd, c.pt(), *raw, *sub))
r = np.array(rows)
# per-muon table for the plots (21 Dec 2026): pu140 flag, odd event, pT, raw ET per depth, rho-subtracted ET per depth (GeV, cone 0.3)
np.savetxt('/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out/pu_muons.csv', r, delimiter=',', fmt='%.5g',
           header='pu140,odd,pt,' + ','.join(f'raw_{d}' for d in D) + ',' + ','.join(f'sub_{d}' for d in D), comments='')


def cp(k, n):
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{k} of {n}, {100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


print(f'events read: {nev}; prompt endcap muons above 24 GeV: PU140 {int((r[:, 0] == 1).sum())}, PU200 {int((r[:, 0] == 0).sum())}')
for pu in ('PU140', 'PU200'):
    x = np.array(rhos[pu])
    if len(x) == 0:
        print(f'{pu}: no events yet'); continue
    print(f'{pu}: mean tower rho per band (GeV per unit area), {len(x)} events: ' + ', '.join(f'{E[b]:.1f}-{E[b + 1]:.1f} {x[:, b].mean():.1f}' for b in range(NB)))
pt = r[:, 2]; raw = r[:, 3:7] / pt[:, None]; sub = r[:, 7:11] / pt[:, None]
sets = [('all four, raw', raw.sum(1)), ('all four, rho subtracted', sub.sum(1)), ('EM1+EM2+HAD2, raw', raw[:, [0, 1, 3]].sum(1)),
        ('EM1+EM2+HAD2, rho subtracted', sub[:, [0, 1, 3]].sum(1)), ('EM1+EM2, raw', raw[:, :2].sum(1)), ('EM1+EM2, rho subtracted', sub[:, :2].sum(1))]
tr = (r[:, 0] == 0) & (r[:, 1] == 0); t200 = (r[:, 0] == 0) & (r[:, 1] == 1); t140 = r[:, 0] == 1
print('\nCut at the 99% point of PU200 even-event prompt muons. Kept: PU200 odd events, PU140 all events.')
print('| isolation variable (ET / pT, cone 0.3) | cut | PU200 kept | PU140 kept |\n|---|---|---|---|')
for name, v in sets:
    c = np.quantile(v[tr], 0.99)
    print(f'| {name} | {c:.3f} | {cp(int((v[t200] <= c).sum()), int(t200.sum()))} | {cp(int((v[t140] <= c).sum()), int(t140.sum()))} |')

# The 99% point rests on a few muons here, so also compare the distributions: quantiles at PU140 and PU200 (all events), and their
# difference. If rho removes the pileup dependence, the rho-subtracted quantiles agree between the two pileup levels.
a200 = r[:, 0] == 0; a140 = r[:, 0] == 1
print('\nQuantiles of each variable (ET / pT) at PU200 and PU140, all events; difference PU140 - PU200 with its bootstrap 68% half width')
print('| isolation variable | median PU200 / PU140 / diff | 90% PU200 / PU140 / diff | 95% PU200 / PU140 / diff |\n|---|---|---|---|')
rng = np.random.default_rng(1)
for name, v in sets:
    cells = []
    for q in (0.5, 0.9, 0.95):
        x2, x1 = v[a200], v[a140]
        bs = [np.quantile(rng.choice(x1, len(x1)), q) - np.quantile(rng.choice(x2, len(x2)), q) for _ in range(300)]
        lo, hi = np.percentile(bs, [16, 84])
        cells.append(f'{np.quantile(x2, q):.3f} / {np.quantile(x1, q):.3f} / {np.quantile(x1, q) - np.quantile(x2, q):+.3f} +- {(hi - lo) / 2:.3f}')
    print(f'| {name} | ' + ' | '.join(cells) + ' |')
