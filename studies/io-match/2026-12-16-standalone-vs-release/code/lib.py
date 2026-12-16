"""Loading, cones and bins for the standalone comparison. NOT CHECKED. Reads the per-file npz of ours.py and, where asked, the L2 npz of the pilot.
Event key = file number * 1000 + row. Rules: cone dR < 0.2, muon pT > 3 GeV, window of the time cut -6.8 to 6.8 ns."""
import os, glob, csv, numpy as np
D = '/ceph/users/yagil/muhlt/standalone-vs-release-v1/'; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../out/'
CONE, WIN = .2, (-6.845, 6.778); RG = ['barrel', 'overlap', 'endcap']; PB = [3, 4, 5, 10, 1e9]; PN = ['3-4', '4-5', '5-10', '>10']; DS = {'BsToMuMu': 'RelValBsToMuMu_14TeV'}
wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
reg = lambda e: np.select([np.abs(e) < .83, np.abs(e) < 1.24], [0, 1], 2); pbin = lambda p: np.searchsorted(PB, p, 'right') - 1


def load(sample, pilot=None, keys=None):
    """concatenated arrays of a sample. pilot = folder with L2 npz: only its files are read and l2, l2v, seed, hit are added"""
    C = {}; n = 0; ev = []
    for fi, f in enumerate(sorted(glob.glob(D + f'ours/{sample}__*.npz'))):
        idf = os.path.basename(f).split('__')[1][:-4]; z = dict(np.load(f))
        if pilot is not None:
            g = f'{pilot}/{idf}.npz'
            if not os.path.exists(g): continue
            l = dict(np.load(g)); row = {tuple(e): k for k, e in enumerate(z['ev'])}; assert len(row) == len(l['ev']) == len(z['ev']); M = np.array([row[tuple(e)] for e in l['ev']])
            for k in ('l2', 'l2v', 'seed', 'fix', 'hit'): v = l[k]; v[:, 0] = M[v[:, 0].astype(int)] if len(v) else v[:, 0]; z['fixjob' if k == 'fix' else k] = v
        so = len(z['seg'])
        base = {k: sum(len(x) for x in C.get(k, [])) for k in z}
        for k, v in z.items():
            v = v.astype(float) if k != 'ev' else v
            if k in ('cs_all', 'cs_free'): v[:, 0] += base['c_' + k[3:]]; v[:, 1] += base['seg']
            elif k == 'pair': v[:, 0] += 1e6 * fi; v[:, 1:3] += base['seg']
            elif k == 'ev': pass
            else: v[:, 0] += 1000 * fi
            if k == 'mu': v = np.c_[v, v[:, 16] + 1e6 * fi]                       # last column (17) = key of the muon in pair and seg
            if k == 'seg': v[:, 9] = np.where(v[:, 9] >= 0, v[:, 9] + 1e6 * fi, -1)
            if k == 'hit': v[:, 1] += base['l2']
            C.setdefault(k, []).append(v)
        n += len(z['ev'])
    C = {k: np.concatenate(v) for k, v in C.items()}; C['n'] = n; return C


def join(ea, eb):
    """all index pairs of rows with the same event"""
    o = np.argsort(eb, kind='stable'); s = eb[o]; a = np.searchsorted(s, ea, 'left'); n = np.searchsorted(s, ea, 'right') - a
    return np.repeat(np.arange(len(ea)), n), o[np.repeat(a, n) + np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)]


def nearest(a, b, sel=None, rot=0.):
    """a, b = event, eta, phi. for each a the nearest selected b (index, dR), -1 and 9 without one"""
    i, j = join(a[:, 0], b[:, 0]); d = np.hypot(a[i, 1] - b[j, 1], wrap(a[i, 2] - b[j, 2] - rot)); h = np.ones(len(i), bool) if sel is None else sel[j]; i, j, d = i[h], j[h], d[h]
    o = np.argsort(-d, kind='stable'); r = np.full(len(a), -1); dr = np.full(len(a), 9.); r[i[o]] = j[o]; dr[i[o]] = d[o]; return r, dr


own = lambda C, form='all': np.c_[C['c_' + form][:, [0, 4, 5]], 1 / np.abs(C['c_' + form][:, 1]), np.sign(C['c_' + form][:, 1]), C['c_' + form][:, 10]]   # event, eta, phi, pt, q, time
rel = lambda C, k='l2v': np.c_[C[k][:, [0, 2, 3, 1, 4]]]                                                                                                     # event, eta, phi, pt, q
mu = lambda C: C['mu'][:, [0, 2, 3]]
tin = lambda t: np.isnan(t) | ((t >= WIN[0]) & (t <= WIN[1]))


def write(name, head, rows, show=True):
    w = csv.writer(open(OUT + name + '.csv', 'w')); w.writerow(head); w.writerows(rows)
    if show: print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]
