"""Does the tower rho need the exclusion of tiles near the trigger objects? (20 Dec 2026, question of the HLT menu session). NOT CHECKED.
Tower rho (all four TOPCLUS depths summed, median per abs(eta) band, 12 phi tiles, both endcaps) with and without leaving out tiles
within 0.4 of our L3 muons, on ZMM (stored rerun outputs). Shows the relative difference per band, and for the band of each endcap muon
above 24 GeV the difference of rho x pi 0.3^2 in GeV. usage: rho_noexclude.py [n events] -> ../out/rho_noexclude.txt"""
import glob, math, sys
import numpy as np
from DataFormats.FWLite import Events, Handle
NEV = int(sys.argv[1]) if len(sys.argv) > 1 else 400
D = ['EM1', 'EM2', 'HAD1', 'HAD2']; EB = np.arange(1.5, 2.91, 0.2); NB = len(EB) - 1; NPHI = 12; AREA = 0.2 * 2 * math.pi / NPHI
hk, hc = Handle('std::vector<reco::io_v1::PFCluster>'), Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
rel = []; dmu = []; n = 0
for f in sorted(glob.glob('/ceph/users/yagil/muhlt/menu-v1/depthiso-l8/RelValZMM_14/*/out.root')):
    for e in Events(f):
        e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
        if not hk.isValid():
            continue
        e.getByLabel('muhltL3Muons', hc); mus = [(c.pt(), c.eta(), c.phi()) for c in hc.product()]
        t = np.zeros((2, NB, NPHI))
        for d in D:
            e.getByLabel('hltTopclusPFClusters', d, hk)
            for k in hk.product():
                a = abs(k.eta()); b = int((a - 1.5) // 0.2)
                if a < 1.5 or b >= NB:
                    continue
                t[0 if k.eta() > 0 else 1, b, min(int((k.phi() + math.pi) // (2 * math.pi / NPHI)), NPHI - 1)] += k.energy() / math.cosh(k.eta())
        tc = [(s * (EB[b] + 0.1), -math.pi + (p + 0.5) * 2 * math.pi / NPHI) for s in (1, -1) for b in range(NB) for p in range(NPHI)]
        keep = np.array([all(math.hypot(te - me, math.remainder(tp - mp, 2 * math.pi)) > 0.4 for _, me, mp in mus) for te, tp in tc]).reshape(2, NB, NPHI)
        wi = [np.median(t[:, b, :][keep[:, b, :]] / AREA) for b in range(NB)]; wo = [np.median(t[:, b, :] / AREA) for b in range(NB)]
        rel.append([(o - w) / w if w > 0 else 0. for o, w in zip(wo, wi)])
        for pt, eta, phi in mus:
            if pt > 24 and 1.5 < abs(eta) < 2.4:
                b = int((abs(eta) - 1.5) // 0.2); dmu.append((wo[b] - wi[b]) * math.pi * 0.09)
        n += 1
        if n >= NEV:
            break
    if n >= NEV:
        break
rel = np.array(rel); dmu = np.array(dmu)
print(f'ZMM, {n} events. Tower rho without exclusion minus with exclusion, relative, per band: mean, and 16-84% range')
for b in range(NB):
    q = np.percentile(rel[:, b], [16, 84]); print(f'  {EB[b]:.1f}-{EB[b + 1]:.1f}: mean {rel[:, b].mean():+.3f}, 16-84% [{q[0]:+.3f}, {q[1]:+.3f}]')
q = np.percentile(dmu, [16, 50, 84])
print(f'In the band of each endcap muon above 24 GeV ({len(dmu)} muons), difference of rho x pi 0.3^2 summed over depths: mean {dmu.mean():+.3f} GeV, '
      f'16/50/84% {q[0]:+.3f} / {q[1]:+.3f} / {q[2]:+.3f} GeV, largest {np.abs(dmu).max():.3f} GeV')
