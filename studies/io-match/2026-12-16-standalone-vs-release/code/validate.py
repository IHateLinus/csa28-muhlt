"""fixL1=0: L2 of our job against the stored l2_* (pt, eta, phi, q, hits), event by event, odd events. Both: fixed L1 of our job against l1tkfix_*. usage: validate.py <npz dir> <l2: 0|1>"""
import sys, glob, os, numpy as np, uproot
for f in sorted(glob.glob(sys.argv[1] + '/*.npz')):
    i = os.path.basename(f)[:-4]; z = np.load(f); a = uproot.open(f'/ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValBsToMuMu_14TeV/{i}.root')['probe/t'].arrays(['run', 'lumi', 'evt'] + [f'l2_{v}' for v in ('pt', 'eta', 'phi', 'q', 'nhits')] + [f'l1tkfix_{v}' for v in ('pt', 'eta', 'phi')], library='np')
    row = {(r, l, e): k for k, (r, l, e) in enumerate(zip(a['run'], a['lumi'], a['evt'])) if e % 2 == 1}; assert {tuple(e) for e in z['ev']} == set(row), 'event lists differ'
    for nm, key, pre, vs, c in (('L2', 'l2', 'l2', ('pt', 'eta', 'phi', 'q', 'nhits'), [1, 2, 3, 4, 5]), ('fixed L1', 'fix', 'l1tkfix', ('pt', 'eta', 'phi'), [1, 2, 3])):
        if nm == 'L2' and sys.argv[2] == '0': continue
        same = n1 = n2 = close = 0
        for n, e in enumerate(z['ev']):
            o = z[key][z[key][:, 0] == n][:, c].astype('f4'); s = np.stack([a[f'{pre}_{v}'][row[tuple(e)]] for v in vs], 1).astype('f4').reshape(-1, len(vs)); o, s = o[np.lexsort(o.T)], s[np.lexsort(s.T)]; n1 += len(o); n2 += len(s); same += np.array_equal(o, s); close += o.shape == s.shape and np.allclose(o, s, rtol=1e-4, atol=1e-4)
        print(i[:8], nm, '| events', len(row), 'identical', same, 'equal within 1e-4', int(close), '| ours', n1, 'stored', n2)
