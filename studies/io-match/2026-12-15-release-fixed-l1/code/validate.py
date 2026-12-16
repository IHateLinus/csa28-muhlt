"""Validation A: HLT muons of the rerun with the released L1 equal the stored l3_* of the v14 ntuple, event by event (pt, eta, phi).
Validation B: fixed L1 tracker muons of our job equal l1tkfix_* of the v14 ntuple. Odd events. usage: validate.py <npz dir>, with <dataset>/<id>.npz"""
import sys, glob, os, numpy as np, uproot
V = '/ceph/users/yagil/muhlt/probe-v14-prod-v1'
for f in sorted(glob.glob(sys.argv[1] + '/*/*.npz')):
    ds, i = f.split('/')[-2], os.path.basename(f)[:-4]; z = np.load(f)
    a = uproot.open(f'{V}/{ds}/{i}.root')['probe/t'].arrays(library='np', filter_name=['run', 'lumi', 'evt', 'l3_pt', 'l3_eta', 'l3_phi', 'l1tk_pt', 'l1tkfix_pt', 'l1tkfix_eta', 'l1tkfix_phi'])
    row = {(r, l, e): k for k, (r, l, e) in enumerate(zip(a['run'], a['lumi'], a['evt'])) if e % 2 == 1}
    assert {tuple(e) for e in z['ev']} == set(row), 'event lists differ'
    for name, key, pre in (('A HLT muons', 'l3', 'l3'), ('B fixed L1', 'fix', 'l1tkfix')):
        same = n1 = n2 = 0; worst = 0.
        for n, e in enumerate(z['ev']):
            k = row[tuple(e)]; o = z[key][z[key][:, 0] == n][:, 1:].astype('f4'); s = np.stack([a[f'{pre}_{v}'][k] for v in ('pt', 'eta', 'phi')], 1).astype('f4')
            o, s = o[np.lexsort(o.T)], s[np.lexsort(s.T)]; n1 += len(o); n2 += len(s); same += np.array_equal(o, s)
            if o.shape == s.shape and len(o): worst = max(worst, float(abs(o - s).max()))
        print(ds, i[:8], name, '| events', len(row), 'identical', same, '| ours', n1, 'stored', n2, '| largest difference where counts agree', worst)
