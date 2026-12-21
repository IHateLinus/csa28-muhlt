"""Rho prototype, step 1 (20 Dec 2026). NOT CHECKED.
Question (A. Yagil 17:3x PT, "zero suppress and take median of ecal ?"): in the sparse depths most tiles are empty, so the plain median
of tile ET is 0. Compare per depth and eta band:
  occupancy   fraction of tiles with at least one cluster
  median      median tile ET over all tiles (the FastJet-style fixed-grid rho)
  median_nz   median over non-empty tiles only (zero suppressed)
  median_nz*f median_nz times the occupancy
  mean        mean tile ET over all tiles (reference: unbiased for pileup when the hard event is small, as in ZMM)
All as ET per unit eta-phi area (GeV). Event-by-event spread as the 16-84% half width over the median of each estimator.
Tiles: eta bands of 0.2 in 1.5-2.9 (both endcaps together), 12 phi tiles per band (area 0.2 x 0.52 = 0.105 per tile); tiles within
dR 0.4 of any of our L3 muons (centre) are left out. Input: ZMM outputs of the depth isolation rerun (full TOPCLUS collections kept).
usage: rho_proto.py [n events]  -> ../out/rho_proto.txt"""
import glob, math, sys
import numpy as np
from DataFormats.FWLite import Events, Handle
NEV = int(sys.argv[1]) if len(sys.argv) > 1 else 400
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
EB = np.arange(1.5, 2.91, 0.2); NPHI = 12
AREA = 0.2 * 2 * math.pi / NPHI
hk, hc = Handle('std::vector<reco::io_v1::PFCluster>'), Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
files = sorted(glob.glob('/ceph/users/yagil/muhlt/menu-v1/depthiso-l8/RelValZMM_14/*/out.root'))
res = {d: [] for d in D}   # per event: array [band, estimator]
tow = {'EM1+EM2': [], 'all four': []}   # towers: tile ET summed over depths, median over tiles; and per-depth mean for correlation
means = []
n = 0
for f in files:
    for e in Events(f):
        e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
        if not hk.isValid():
            continue
        e.getByLabel('muhltL3Muons', hc); mus = [(c.eta(), c.phi()) for c in hc.product()]
        tc = [(s * (EB[b] + 0.1), -math.pi + (p + 0.5) * 2 * math.pi / NPHI) for s in (1, -1) for b in range(len(EB) - 1) for p in range(NPHI)]
        keep = np.array([all(math.hypot(te - me, math.remainder(tp - mp, 2 * math.pi)) > 0.4 for me, mp in mus) for te, tp in tc]).reshape(2, len(EB) - 1, NPHI)
        T = {}
        for d in D:
            e.getByLabel('hltTopclusPFClusters', d, hk)
            t = np.zeros((2, len(EB) - 1, NPHI)); T[d] = t
            for k in hk.product():
                a = abs(k.eta()); b = int((a - 1.5) // 0.2)
                if a < 1.5 or b >= len(EB) - 1:
                    continue
                p = min(int((k.phi() + math.pi) // (2 * math.pi / NPHI)), NPHI - 1)
                t[0 if k.eta() > 0 else 1, b, p] += k.energy() / math.cosh(k.eta())
            out = []
            for b in range(len(EB) - 1):
                v = t[:, b, :][keep[:, b, :]] / AREA
                nz = v[v > 0]; occ = len(nz) / len(v) if len(v) else np.nan
                mnz = np.median(nz) if len(nz) else 0.
                out.append([occ, np.median(v), mnz, mnz * occ, v.mean()])
            res[d].append(out)
        for nm, dd in (('EM1+EM2', ['EM1', 'EM2']), ('all four', D)):
            tt = sum(T[d] for d in dd)
            tow[nm].append([np.median(tt[:, b, :][keep[:, b, :]] / AREA) for b in range(len(EB) - 1)])
        means.append({d: [(T[d][:, b, :][keep[:, b, :]] / AREA).mean() for b in range(len(EB) - 1)] for d in D})
        n += 1
        if n >= NEV:
            break
    if n >= NEV:
        break
names = ['occupancy', 'median', 'median_nz', 'median_nz*f', 'mean']
print(f'ZMM, {n} events, tiles 0.2 x 0.52, ET density GeV per unit area: average over events | event-to-event spread (16-84% half width / median)')
for d in D:
    r = np.array(res[d])
    print(f'\n{d}\n| abs(eta) band | ' + ' | '.join(names) + ' |\n|' + '---|' * (len(names) + 1))
    for b in range(len(EB) - 1):
        cells = []
        for j in range(len(names)):
            x = r[:, b, j]
            if j == 0:
                cells.append(f'{np.nanmean(x):.2f}')
            else:
                q = np.percentile(x, [16, 50, 84]); sp = (q[2] - q[0]) / 2 / q[1] if q[1] > 0 else float('nan')
                cells.append(f'{x.mean():.2f} ({sp:.2f})')
        print(f'| {EB[b]:.1f}-{EB[b + 1]:.1f} | ' + ' | '.join(cells) + ' |')

print('\nTowers: tile ET summed over depths, median over tiles (no empty tiles), average (spread); and how well it follows each depth event by event:')
print('correlation over events of the tower median with the mean density of each depth, same band')
print('| abs(eta) band | EM1+EM2 tower median | all-four tower median | all-four mean | corr with EM1 | corr with EM2 | corr with HAD1 | corr with HAD2 |')
print('|---|---|---|---|---|---|---|---|')
te, ta = np.array(tow['EM1+EM2']), np.array(tow['all four'])
for b in range(len(EB) - 1):
    def f(x):
        q = np.percentile(x, [16, 50, 84]); return f'{x.mean():.2f} ({(q[2] - q[0]) / 2 / q[1]:.2f})' if q[1] > 0 else f'{x.mean():.2f} (nan)'
    tot = np.array([sum(m[d][b] for d in D) for m in means])
    cc = [np.corrcoef(ta[:, b], [m[d][b] for m in means])[0, 1] for d in D]
    print(f'| {EB[b]:.1f}-{EB[b + 1]:.1f} | {f(te[:, b])} | {f(ta[:, b])} | {f(tot)} | ' + ' | '.join(f'{c:.2f}' for c in cc) + ' |')
