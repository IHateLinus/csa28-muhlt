"""Release HLT muons with the L1 as released and with the L1 barrel eta fix, next to ours. 15 Dec 2026. NOT CHECKED.
Rules copied from studies/io-match/2026-12-15-proper-comparison/code/compare.py, odd events:
  object = pT > 3. Muon = prompt, tp_pt > 3, |eta| < 2.4, r < 1 cm. Found = an object within dR 0.05 of the true muon at the vertex.
  MinBias object is real if within dR 0.05 of any true muon (signal or pileup in time, pT > 2, decays in flight included), else fake.
release, L1 released = stored l3_*. release, L1 fixed = npz files of our jobs. Ours = cells.csv and summary.csv of proper-comparison.
usage: count.py <outdir>"""
import sys, os, csv, glob, numpy as np, uproot
from collections import Counter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
V = '/ceph/users/yagil/muhlt/probe-v14-prod-v1'; P = '/ceph/users/yagil/muhlt/release-fixed-l1-v1/prod'
C = '/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-proper-comparison/out'
DS = {'BsToMuMu': ('RelValBsToMuMu_14TeV', 45), 'ZMM': ('RelValZMM_14', 10), 'MinBias': ('RelValMinBias_14TeV', 55)}
BR = 'run lumi evt tp_pt tp_eta tp_phi tp_vx tp_vy l3_pt l3_eta l3_phi l1tkfix_pt l1tkfix_eta l1tkfix_phi pumu_pt pumu_eta pumu_phi pumu_bx'.split()
dR = lambda e1, p1, e2, p2: np.hypot(np.subtract.outer(e1, e2), (np.subtract.outer(p1, p2) + np.pi) % (2 * np.pi) - np.pi)
near = lambda e1, p1, e2, p2, c: (dR(e1, p1, e2, p2) < c).any(1) if len(e2) and len(e1) else np.zeros(len(e1), bool)
PB = [3, 4, 5, 10, 1e9]; PN = ['3-4', '4-5', '5-10', '>10']; RN = ['barrel', 'overlap', 'endcap']
reg = lambda e: np.where(abs(e) < .83, 0, np.where(abs(e) < 1.24, 1, 2))
REL, FIX = 'release, L1 released', 'release, L1 fixed'
N = Counter(); K = Counter(); M = Counter(); pair = Counter(); per = {REL: [], FIX: []}; l1bad = nev = 0
for lab, (ds, nf) in DS.items():
    files = sorted(glob.glob(f'{V}/{ds}/*.root')); assert len(files) == nf, (ds, len(files))
    for f in files:
        a = uproot.open(f)['probe/t'].arrays(BR, library='np'); z = np.load(f'{P}/{ds}/{os.path.basename(f)[:-5]}.npz')
        idx = {tuple(e): n for n, e in enumerate(z['ev'])}; l3, fx = z['l3'].astype('f4'), z['fix'].astype('f4')
        assert len(idx) == sum(e % 2 == 1 for e in a['evt']), f
        for i in range(len(a['evt'])):
            x = {b: np.asarray(a[b][i]) for b in BR}
            if x['evt'] % 2 == 0: continue
            n = idx[(int(x['run']), int(x['lumi']), int(x['evt']))]; nev += 1
            q = l3[l3[:, 0] == n][:, 1:]; l = fx[fx[:, 0] == n][:, 1:]; s = np.stack([x['l1tkfix_pt'], x['l1tkfix_eta'], x['l1tkfix_phi']], 1).astype('f4')
            l1bad += not np.array_equal(l[np.lexsort(l.T)], s[np.lexsort(s.T)])
            k = x['l3_pt'] > 3; S = {REL: (x['l3_eta'][k], x['l3_phi'][k])}; k = q[:, 0] > 3; S[FIX] = (q[k, 1], q[k, 2])
            if lab == 'MinBias':
                t1 = x['tp_pt'] > 2; t2 = (x['pumu_pt'] > 2) & (x['pumu_bx'] == 0)
                te = np.r_[x['tp_eta'][t1], x['pumu_eta'][t2]]; tp = np.r_[x['tp_phi'][t1], x['pumu_phi'][t2]]
                for m, (e, p) in S.items():
                    r = near(e, p, te, tp, .05); per[m].append((int(r.sum()), int((~r).sum())))
                    for g in range(3):
                        M[m, 'real', RN[g]] += int((r & (reg(e) == g)).sum()); M[m, 'fake', RN[g]] += int((~r & (reg(e) == g)).sum())
                continue
            t = (x['tp_pt'] > 3) & (abs(x['tp_eta']) < 2.4) & (np.hypot(x['tp_vx'], x['tp_vy']) < 1)
            e0, p0, pt = x['tp_eta'][t], x['tp_phi'][t], x['tp_pt'][t]; b = np.searchsorted(PB, pt, 'right') - 1; g = reg(e0)
            h = {m: near(e0, p0, e, p, .05) for m, (e, p) in S.items()}
            for j in range(len(pt)):
                N[lab, RN[g[j]], PN[b[j]]] += 1; pair[lab, bool(h[REL][j]), bool(h[FIX][j])] += 1
                for m in S: K[m, lab, RN[g[j]], PN[b[j]]] += bool(h[m][j])
print('odd events', nev, '| events where the fixed L1 of our job differs from l1tkfix_*:', l1bad)

OURS = {'ours, L1 fixed': 'new l1tkfix dir', 'ours, no L1': 'new noL1 dir'}; old = {}
for r in csv.DictReader(open(C + '/cells.csv')):
    if r['sample'] in ('BsToMuMu', 'ZMM'):
        assert int(r['muons']) == N[r['sample'], r['region'], r['pt']], r
        old[r['setup'], r['sample'], r['region'], r['pt']] = int(r['found'])
for k in [k for k in old if k[0] == 'today']: assert old[k] == K[(REL,) + k[1:]], k
for m, o in OURS.items():
    for k, v in old.items():
        if k[0] == o: K[(m,) + k[1:]] = v
print('release, L1 released: every cell equals "today" of proper-comparison')
ALL = [REL, FIX] + list(OURS); w = csv.writer(open(out + '/found.csv', 'w')); w.writerow(['setup', 'sample', 'region', 'pt', 'found', 'muons', 'eff', 'err'])
for lab in ('BsToMuMu', 'ZMM'):
    print('\n' + lab, 'muons found |', ' | '.join(ALL))
    for g in RN + ['all']:
        for b in PN + ['all']:
            c = [(x, y) for x in RN for y in PN if g in (x, 'all') and b in (y, 'all')]; n = sum(N[(lab,) + q] for q in c); f = [sum(K[(m, lab) + q] for q in c) for m in ALL]
            for m, v in zip(ALL, f): w.writerow([m, lab, g, b, v, n] + ([round(v / n, 4), round((v / n * (1 - v / n) / n) ** .5, 4)] if n else ['', '']))
            if n: print(f'  {g:8s}{b:5s}{n:5d} muons |', ' | '.join(f'{v} {v / n:.3f}' for v in f))
    print('  same muons, L1 released / L1 fixed: both', pair[lab, True, True], 'only released', pair[lab, True, False], 'only fixed', pair[lab, False, True], 'none', pair[lab, False, False])
w = csv.writer(open(out + '/minbias.csv', 'w')); w.writerow(['setup', 'events', 'fake', 'fake_per_event', 'err', 'fake_barrel', 'fake_overlap', 'fake_endcap', 'real', 'real_per_event', 'err', 'real_barrel', 'real_overlap', 'real_endcap'])
sm = {r['setup']: r for r in csv.DictReader(open(C + '/summary.csv'))}; print('\nMinBias, pT > 3')
for m in ALL:
    if m in per:
        p = np.array(per[m]); n = len(p); r = [m, n]
        for j, c in ((1, 'fake'), (0, 'real')): r += [int(p[:, j].sum()), round(p[:, j].mean(), 4), round(p[:, j].std() / n ** .5, 4)] + [M[m, c, g] for g in RN]
    else:  # proper-comparison has no real muons per region and no error for them, the error here is sqrt(count)
        s = sm[OURS[m]]; n = int(s['mb_events']); R = int(s['mb_real'])
        r = [m, n, int(s['mb_fake']), float(s['fake_per_event']), float(s['err']), s['fake_barrel'], s['fake_overlap'], s['fake_endcap'], R, round(R / n, 4), round(R ** .5 / n, 4), '', '', '']
    w.writerow(r); print(' ', r)
d = np.array(per[FIX])[:, 1] - np.array(per[REL])[:, 1]
print('fakes per event, L1 fixed minus released, same events: %.4f +- %.4f' % (d.mean(), d.std() / len(d) ** .5))
print('END ok')
