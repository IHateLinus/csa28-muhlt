# Counts, efficiencies and rates of ours with the isolation option off and on, release beside it on the same events. usage (env.sh): python3 -B result.py > out/result.txt
# Rates: cross sections, stitching in the largest pT-hat and weights of rate-budget-2026-12-28/budget.py, imported. Events of jobs that release and ours both finished.
import sys, os, io, glob, math, pickle, contextlib, collections, numpy as np
sys.path.insert(0, '/home/users/yagil/csa28/hltmenu/rate-budget-2026-12-28'); import budget as b
W = '/ceph/users/yagil/muhlt/muon-iso-2026-12-28'
PATHS = ('Mu17Mu8', 'IsoMu24', 'IsoMu20Tau'); NAME = {'Mu17Mu8': 'Mu17_Mu8', 'IsoMu24': 'IsoMu24', 'IsoMu20Tau': 'IsoMu20+tau27'}
RANGE = {'qcd20': (20, 30), 'qcd30': (30, 50), 'qcd50': (50, 80), 'qcd80': (80, 120), 'qcd120': (120, 170), 'qcd170': (170, 300), 'qcd300': (300, 470), 'qcd470': (470, 600)}
JOB = {'minbias': 'minbias', 'tt': 'tt', 'etab': 'etab', 'qcd20': 'qcdA', 'qcd30': 'qcdA', 'qcd50': 'qcdA', 'qcd80': 'qcdA', 'qcd120': 'qcdB', 'qcd300': 'qcdB', 'qcd470': 'qcdB', 'qcd170': 'qcdC', 'zmm': 'zmm'}
def wil(k, n):
    if not n: return '-'
    p = k / n; d = 1 + 1 / n; c = (p + .5 / n) / d; h = math.sqrt(p * (1 - p) / n + .25 / n / n) / d; return '%5.1f [%.1f, %.1f]' % (100 * p, 100 * (c - h), 100 * (c + h))
_c = {}
def job(j):
    if j not in _c: _c[j] = pickle.load(open('%s/iso/%s.pkl' % (W, j), 'rb'))
    return _c[j]
def pick(s):      # events of one sample out of its job
    D = job(JOB[s])[0]; r = RANGE.get(s); return {k[:3]: v for k, v in D.items() if r is None or JOB[s] == 'qcdC' or r[0] <= k[3] < r[1]}
def dphi(a, c): return math.remainder(a - c, 2 * math.pi)
def tauleg(r):    # upper limit: another object than the isolated muon, tau candidate above 27 GeV near an L1 object of the path, no DeepTau cut
    return any(t[0] >= 27 and abs(t[1]) <= 2.1 and any(math.hypot(t[1] - x[1], dphi(t[2], x[2])) < .3 for x in r['tauL1']) for t in r['tau'])
def dec(r, p, v):  # decision of the whole path
    if p != 'IsoMu20Tau': return r[p + v]
    if r[p]: return True
    return v == 'on' and r[p + 'on'] and not r[p + 'off'] and tauleg(r)
print('1. Option off against the stored menu. Muons compared, isolation values that differ, decisions that differ, path decisions that differ')
for j in ('etab', 'zmm', 'tt', 'minbias', 'qcdA', 'qcdB', 'qcdC'):
    D, c = job(j); print('  %-8s iso 0.4 %7d %d %d | iso R03 %7d %d %d | Mu17_Mu8 %d IsoMu24 %d muon leg of IsoMu20+tau %d | lost with the option on: %s' % ((j,) + tuple(c['iso040']) + tuple(c['iso025']) + tuple(sum(r[x] != r[p + 'off'] for r in D.values()) for p, x in (('Mu17Mu8', 'Mu17Mu8'), ('IsoMu24', 'IsoMu24'), ('IsoMu20Tau', 'legIsoMu20Tau'))) + ([sum(r[p + 'off'] and not r[p + 'on'] for r in D.values()) for p in PATHS],)))
with contextlib.redirect_stdout(io.StringIO()):
    T = {m: {s: b.load(s, ['%s/evt/%s/%s' % (W, m, s)]) for s in list(RANGE) + ['minbias', 'tt', 'etab']} for m in ('rel', 'ours')}
PB = {'Mu17Mu8': 'Mu17_Mu8', 'IsoMu24': 'IsoMu24', 'IsoMu20Tau': 'IsoMu20+tau27'}
OFF, ON, REL = {}, {}, {}
for s in T['ours']:
    r, o = T['rel'][s], T['ours'][s]; c = np.intersect1d(r['key'], o['key'])
    for m in T: k = np.isin(T[m][s]['key'], c); T[m][s] = {q: (v[k] if isinstance(v, np.ndarray) else v) for q, v in T[m][s].items()}
    r, o = T['rel'][s], T['ours'][s]; assert (r['key'] == o['key']).all() and np.allclose(r['pt'], o['pt']); D = pick(s); K = {int(b.key(*[[x] for x in k])[0]): v for k, v in D.items()}
    assert len(K) == len(D); ix = {int(k): i for i, k in enumerate(o['key'])}
    for p in PATHS:
        f, n = np.zeros(len(o['key']), bool), np.zeros(len(o['key']), bool)
        for k, v in K.items():
            if k in ix: f[ix[k]] = dec(v, p, 'off'); n[ix[k]] = dec(v, p, 'on')
        m = (o['ou'] & b.bit(PB[p])) != 0; assert (m == f).all(), ('stored decision differs', s, p, int((m != f).sum()), int(m.sum()), int(f.sum()))
        OFF[s, p], ON[s, p], REL[s, p] = f, n, (r['ou'] & b.bit(PB[p])) != 0
print('\n2. Accepted events, same events in both menus. release, ours today, ours with the option, gained, lost')
for s in T['ours']:
    print('  %-8s %7d events ' % (s, len(T['ours'][s]['key'])) + ' | '.join('%s %d %d %d (+%d -%d)' % (NAME[p], REL[s, p].sum(), OFF[s, p].sum(), ON[s, p].sum(), (ON[s, p] & ~OFF[s, p]).sum(), (OFF[s, p] & ~ON[s, p]).sum()) for p in PATHS))
print('\n3. Efficiency in percent, 68 % interval. Signature: generator muons from Z, W, tau or J/psi, |eta| < 2.4, above 17 and 8 GeV, or one above 24 GeV. IsoMu20+tau is not listed, no tau signal here.')
print('   Given that the L1 seed of the path fired in both menus, so that the L1 difference between the menus is left out.')
SEEDP = {'Mu17Mu8': 'pDoubleTkMuon15_7', 'IsoMu24': 'pSingleTkMuon22'}
def relseed(s, p):   # events whose seed fired in the release run
    out = set()
    for f in glob.glob('%s/evt/rel/%s/*.npz' % (W, s)):
        z = np.load(f); i = [str(x) for x in z['names_ours']].index(SEEDP[p]); q = z['bits_ours'][:, i] == 1; out |= set(b.key(z['run'][q], z['lumi'][q], z['event'][q]).tolist())
    return out
for s in ('etab', 'tt', 'zmm'):
    D = pick(s); KEY = {int(b.key(*[[x] for x in k])[0]): k for k in D}
    for p in ('Mu17Mu8', 'IsoMu24'):
        def sig(r):
            g = [x for x in r['gen'] if x[5] in (23, 24, 15, 443) and abs(x[1]) < 2.4]
            return sum(x[0] > 8 for x in g) >= 2 and any(x[0] > 17 for x in g) if p == 'Mu17Mu8' else any(x[0] > 24 for x in g)
        if s != 'zmm': ks = {k: i for i, k in enumerate(T['ours'][s]['key'])}; rs = relseed(s, p); E = [(r, REL[s, p][ks[k]]) for k, q in KEY.items() if k in ks and k in rs for r in (D[q],)]
        else: E = [(r, None) for r in D.values()]
        # zmm: 400 pre5 events of 26 Dec, seed fired in ours only, no release number on this file
        d = [(r, x) for r, x in E if sig(r) and r['L1' + p]]; n = len(d)
        print('  %-5s %-8s N %6d with the seed | release %-22s | ours %-22s | option %-22s | gained %d' % (s, NAME[p], n, wil(sum(x for r, x in d), n) if s != 'zmm' else 'see text', wil(sum(r[p + 'off'] for r, x in d), n), wil(sum(r[p + 'on'] for r, x in d), n), sum(r[p + 'on'] and not r[p + 'off'] for r, x in d)))
print('\n4. Rate in Hz from QCD and MinBias, PU200, 7.85e34, 30.98 MHz'); Q = [s for s in b.QCD if s in T['ours']]
with contextlib.redirect_stdout(io.StringIO()): w = b.stitch({s: T['ours'][s] for s in Q} | {s: {'bin': np.zeros(0, int), 'npu': np.zeros(0)} for s in b.QCD if s not in Q})
bn = np.concatenate([T['ours'][s]['bin'] for s in Q]); N = np.bincount(bn, minlength=10); R = ['0-20', '20-30', '30-50', '50-80', '80-120', '120-170', '170-300', '300-470', '470-600', '600-inf']
print('   events per range of the largest pT-hat, and Hz per event: ' + ', '.join('%s %d %.3g' % (R[k], N[k], w[k]) for k in range(10)))
cat = lambda A, p: np.concatenate([A[s, p] for s in Q])
def hz(m): c = np.bincount(bn[m], minlength=10); return (c * w).sum(), math.sqrt((c * w * w).sum()), c
for p in PATHS:
    a, f, n = cat(REL, p), cat(OFF, p), cat(ON, p); g = n & ~f; x = [hz(m) for m in (a, f, n, g)]
    print('  %-14s release %7.1f +- %5.1f | ours %7.1f +- %5.1f | option %7.1f +- %5.1f | gained %6.1f +- %5.1f' % ((NAME[p],) + tuple(v for y in x for v in y[:2])))
    for lab, y in zip(('release', 'ours', 'option', 'gained'), x): print('       %-8s events per range %s' % (lab, y[2].tolist()))
import gzip   # the accepted events of every sample, to remake tables 2 and 4 without the files
with gzip.open(W + '/out/accepted.csv.gz', 'wt') as fo:
    fo.write('sample,key,pthat_range,' + ','.join('%s_%s' % (p, v) for p in PATHS for v in ('release', 'ours', 'option')) + '\n')
    for s in T['ours']:
        A = [X[s, p] for p in PATHS for X in (REL, OFF, ON)]; t = T['ours'][s]
        for i in np.flatnonzero(np.any(A, axis=0)): fo.write('%s,%d,%s,%s\n' % (s, t['key'][i], R[t['bin'][i]] if s in Q else '-', ','.join(str(int(x[i])) for x in A)))
