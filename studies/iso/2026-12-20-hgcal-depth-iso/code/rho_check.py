"""Rho, step 2 (20 Dec 2026). NOT CHECKED.
Does rho times the cone area predict the pileup ET in a 0.3 cone at a muon's eta, depth by depth?
Design (A. Yagil 17:33 PT, "the 2nd is better I suspect", towers with all four depths summed):
  tower rho  = median over tiles of the tile ET summed over EM1+EM2+HAD1+HAD2, per abs(eta) band of 0.2 (both endcaps), 12 phi tiles,
               tiles within dR 0.4 of any of our L3 muons left out
  depth rho  = tower rho x share of the depth in that band (share = mean depth density / mean tower density, from even events)
  prediction = depth rho x pi 0.3^2
Compared with: the pileup cones (cone 0.3 at the muon eta, phi +- pi/2, only if no muon within 0.6), per depth.
Also shown: the per-depth mean over tiles (no tower) as a second estimator.
Metric, on odd events, per depth: average cone ET and average prediction (scale), and the event-to-event spread of the cone ET
(RMS around its band average) against the RMS of cone ET minus the prediction (after one overall scale per depth from even events).
If rho helps, the second RMS is smaller.
Muons: our L3 muons, pT > 24, 1.5 < abs(eta) < 2.4, ZMM and WToMuNu (local and grid outputs). usage: rho_check.py -> ../out/rho_check.txt"""
import glob, math
import numpy as np
from DataFormats.FWLite import Events, Handle
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
EB = np.arange(1.5, 2.91, 0.2); NB = len(EB) - 1; NPHI = 12; AREA = 0.2 * 2 * math.pi / NPHI; CONE = math.pi * 0.3 ** 2
hk, hc = Handle('std::vector<reco::io_v1::PFCluster>'), Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
files = []
for o in ('/ceph/users/yagil/muhlt/menu-v1/depthiso-l8', '/ceph/users/yagil/muhlt/menu-v1/depthiso-l8-grid'):
    for s in ('RelValZMM_14', 'RelValWToMuNu_14TeV'):
        files += sorted(glob.glob(f'{o}/{s}/*/out.root'))


def dr(a, b, c, d):
    return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))


rows = []   # per pileup cone: odd, band, depth -> cone ET, tower median, depth mean density
bandmeans = {0: [], 1: []}   # per event parity: [band][depth mean density..., tower mean density]
for f in files:
    for e in Events(f):
        e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
        if not hk.isValid():
            continue
        e.getByLabel('muhltL3Muons', hc); mus = [(c.pt(), c.eta(), c.phi()) for c in hc.product()]
        odd = e.eventAuxiliary().event() % 2
        tc = [(s * (EB[b] + 0.1), -math.pi + (p + 0.5) * 2 * math.pi / NPHI) for s in (1, -1) for b in range(NB) for p in range(NPHI)]
        keep = np.array([all(dr(te, tp, me, mp) > 0.4 for _, me, mp in mus) for te, tp in tc]).reshape(2, NB, NPHI)
        T = {}; cl = {}
        for d in D:
            e.getByLabel('hltTopclusPFClusters', d, hk)
            t = np.zeros((2, NB, NPHI)); cl[d] = []
            for k in hk.product():
                et = k.energy() / math.cosh(k.eta()); cl[d].append((k.eta(), k.phi(), et))
                a = abs(k.eta()); b = int((a - 1.5) // 0.2)
                if a < 1.5 or b >= NB:
                    continue
                t[0 if k.eta() > 0 else 1, b, min(int((k.phi() + math.pi) // (2 * math.pi / NPHI)), NPHI - 1)] += et
            T[d] = t
        tow = sum(T[d] for d in D)
        dens = {d: [(T[d][:, b, :][keep[:, b, :]] / AREA).mean() for b in range(NB)] for d in D}
        tmed = [np.median(tow[:, b, :][keep[:, b, :]] / AREA) for b in range(NB)]
        bandmeans[odd].append([[dens[d][b] for d in D] + [(tow[:, b, :][keep[:, b, :]] / AREA).mean()] for b in range(NB)])
        for pt, eta, phi in mus:
            if pt < 24 or not 1.5 < abs(eta) < 2.4:
                continue
            b = int((abs(eta) - 1.5) // 0.2)
            for p in (phi + math.pi / 2, phi - math.pi / 2):
                if any(dr(eta, p, me, mp) < 0.6 for _, me, mp in mus):
                    continue
                for j, d in enumerate(D):
                    c = sum(et for (ke, kp, et) in cl[d] if dr(ke, kp, eta, p) < 0.3)
                    rows.append((odd, b, j, c, tmed[b], dens[d][b]))
r = np.array(rows)
bm = np.array(bandmeans[0])   # even events: [event, band, depth+tower]
share = bm[:, :, :4].mean(axis=0) / bm[:, :, 4].mean(axis=0)[:, None]   # [band, depth]
print(f'pileup cones: {len(r) // 4} (odd {int(r[r[:, 0] == 1].shape[0] / 4)}), events used for shares (even): {len(bm)}')
print('\nDepth shares of the tower density per band (even events)')
print('| abs(eta) band | ' + ' | '.join(D) + ' |\n|---|---|---|---|---|')
for b in range(NB):
    print(f'| {EB[b]:.1f}-{EB[b + 1]:.1f} | ' + ' | '.join(f'{share[b, j]:.3f}' for j in range(4)) + ' |')
print('\nOdd-event pileup cones, per depth. Scale = average cone ET / average prediction, set on even cones and applied to odd ones.')
print('RMS (GeV): of the cone ET around its band average (no correction) | of cone ET minus scaled prediction')
print('| depth | N cones (odd) | average cone ET | tower-median prediction, scale | RMS no correction | RMS minus tower prediction | per-depth mean prediction, scale | RMS minus per-depth mean prediction |')
print('|---|---|---|---|---|---|---|---|')
for j, d in enumerate(D):
    x = r[r[:, 2] == j]; ev, od = x[x[:, 0] == 0], x[x[:, 0] == 1]
    pt = lambda y: y[:, 4] * share[y[:, 1].astype(int), j] * CONE
    pm = lambda y: y[:, 5] * CONE
    st = ev[:, 3].mean() / pt(ev).mean(); sm = ev[:, 3].mean() / pm(ev).mean()
    bavg = np.array([ev[ev[:, 1] == b, 3].mean() for b in range(NB) if (ev[:, 1] == b).any()] + [0] * NB)
    rms0 = np.sqrt(np.mean((od[:, 3] - bavg[od[:, 1].astype(int)]) ** 2))
    rmst = np.sqrt(np.mean((od[:, 3] - st * pt(od)) ** 2)); rmsm = np.sqrt(np.mean((od[:, 3] - sm * pm(od)) ** 2))
    print(f'| {d} | {len(od)} | {od[:, 3].mean():.2f} | {st:.2f} | {rms0:.2f} | {rmst:.2f} | {sm:.2f} | {rmsm:.2f} |')
print('\nFor the producer configuration (shares band-major, depth order EM1 EM2 HAD1 HAD2; scales tower-median, even events):')
print('shares = [' + ', '.join(f'{share[b, j]:.4f}' for b in range(NB) for j in range(4)) + ']')
