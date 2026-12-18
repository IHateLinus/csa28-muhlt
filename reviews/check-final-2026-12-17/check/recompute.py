# Independent recompute of P1, G1, G2, G3, J1, J2 from DEFINITIONS.md (check-final-2026-12-17).
# Reads the npz lists and the ntuple branches cached by read_ntuples.py (nt_<sample>.pkl).
import numpy as np, awkward as ak, pickle, collections

D = '/ceph/users/yagil/muhlt/check-final-2026-12-17/'
C = '/home/users/yagil/csa28/exchange/muhlt/reviews/check-final-2026-12-17/check/'
PI = np.pi
out = open(C + 'results.txt', 'w')


def P(*x):
    s = ' '.join(str(y) for y in x)
    print(s, flush=True)
    out.write(s + '\n')


def dphi(a, b):
    d = np.mod(np.asarray(a, float) - np.asarray(b, float) + PI, 2 * PI) - PI
    return np.where(d == -PI, PI, d)


def dR(e1, p1, e2, p2):
    return np.hypot(np.asarray(e1, float) - np.asarray(e2, float), dphi(p1, p2))


def binom(k, n):
    if n == 0:
        return 'n/a'
    p = k / n
    return f'{100*p:.2f} +- {100*np.sqrt(p*(1-p)/n):.2f} %'


def group(arr):
    g = collections.defaultdict(list)
    for r in arr:
        g[(int(r[0]), int(r[1]))].append(r)
    return {k: np.array(v) for k, v in g.items()}


def sortrows(a):
    a = np.nan_to_num(a, nan=-999.)
    return a[np.lexsort(a.T[::-1])]


def load_nt(s):
    a = pickle.load(open(C + f'nt_{s}.pkl', 'rb'))
    keys = list(zip(ak.to_numpy(a.lumi).astype(int), ak.to_numpy(a.evt).astype(int)))
    cnt = collections.Counter(keys)
    dup = [k for k, v in cnt.items() if v > 1]
    P(f'[{s}] ntuple events {len(a)}, odd evt {sum(1 for k in keys if k[1] % 2 == 1)}, '
      f'duplicate (lumi,evt) keys {len(dup)} {dup[:5]}, runs {np.unique(ak.to_numpy(a.run))}')
    ev = {}
    for i, k in enumerate(keys):
        ev.setdefault(k, i)
    A = {}
    for b in a.fields:
        if b in ('run', 'lumi', 'evt'):
            continue
        A[b] = [np.asarray(x) for x in ak.to_list(a[b])]
    return A, keys, ev


def check_keys(s, name, arr, ev, odd_only=True):
    ks = set((int(r[0]), int(r[1])) for r in arr)
    miss = [k for k in ks if k not in ev]
    even = [k for k in ks if k[1] % 2 == 0]
    P(f'   [{s}] list {name}: rows {len(arr)}, events {len(ks)}, events not in ntuples {len(miss)}, '
      f'events with even evt {len(even)}')
    if odd_only and even:
        P('   ** even events present in a list described as odd only')


# ---------------- prompt design ----------------
def chi_ok(chi, pt):
    return ~(chi >= 2.04) | (pt > 200)


def rows(a, kind, rad):
    return [(float(r[2]), float(r[3]), float(r[4]), kind, rad) for r in a]


def prompt_objects(l1, trk, ref_before_cut=False):
    """Objects of the prompt design in one event, rows (eta, phi, pt, kind, match radius)."""
    if l1 is None:
        l1 = np.zeros((0, 7))
    if trk is None:
        trk = np.zeros((0, 9))
    sel = l1[chi_ok(l1[:, 5], l1[:, 4])]
    k0 = sel[sel[:, 6] == 0]
    k1 = sel[sel[:, 6] == 1]
    k2 = sel[sel[:, 6] == 2]
    if len(k2) and len(k0):
        keep = np.array([not np.any(dR(r[2], r[3], k0[:, 2], k0[:, 3]) < 0.2) for r in k2], bool)
        k2 = k2[keep]
    k1c, seen = [], set()
    for r in k1:
        key = (r[2], r[3], r[4])
        if key in seen:
            continue
        seen.add(key)
        k1c.append(r)
    k1 = np.array(k1c).reshape(-1, 7)
    ref = l1[l1[:, 6] != 2] if ref_before_cut else np.vstack([k0, k1])
    refpt = set(np.float32(ref[:, 4]).tolist())
    t = trk[(trk[:, 8] >= 2) & (trk[:, 4] > 3) & chi_ok(trk[:, 7], trk[:, 4])]
    if len(t):
        t = t[np.array([np.float32(x) not in refpt for x in t[:, 4]], bool)]
    k2a = k2
    if len(k2a) and len(t):
        keep = np.array([not np.any(dR(r[2], r[3], t[:, 2], t[:, 3]) < 0.2) for r in k2a], bool)
        k2a = k2a[keep]
    o = {}
    o['L1'] = rows(k0, 0, 0.05) + rows(k1, 1, 0.05) + rows(k2, 2, 0.2)
    o['trk'] = rows(k0, 0, 0.05) + rows(k1, 1, 0.05) + rows(t, 3, 0.05)
    o['sa'] = rows(k2a, 2, 0.2)
    o['all'] = o['trk'] + o['sa']
    return o


def found(te, tp_, objs, rad=None):
    for (e, p, pt, k, r) in objs:
        if dR(te, tp_, e, p) < (rad if rad is not None else r):
            return True
    return False


def is_real(A, i, e, p, r):
    m = A['tp_pt'][i] > 2
    if np.any(dR(e, p, A['tp_eta'][i][m], A['tp_phi'][i][m]) < r):
        return True
    m = (A['pumu_pt'][i] > 2) & (A['pumu_bx'][i] == 0)
    return bool(np.any(dR(e, p, A['pumu_eta'][i][m], A['pumu_phi'][i][m]) < r))


def has_l1sa(A, i, e, p):
    return bool(np.any(dR(e, p, A['l1sa_eta'][i], A['l1sa_phi'][i]) < 0.6))


def disp_rows(A, i, cands, thr=3.0):
    o = []
    if cands is None:
        return o
    for r in cands:
        if r[5] == 1 and r[4] > thr and has_l1sa(A, i, r[2], r[3]):
            o.append((float(r[2]), float(r[3]), float(r[4]), 4, 0.3, r))
    return o


def rules(o_trk, o_sa, disp):
    """Rule A and B object lists. disp rows have a 6th element (raw cand)."""
    dA = [d[:5] for d in disp if not found(d[0], d[1], o_trk + o_sa, 0.3)]
    dB = [d[:5] for d in disp if not found(d[0], d[1], o_trk, 0.3)]
    return o_trk + o_sa + dA, o_trk + dB


PB = [(3, 4), (4, 5), (5, 10), (10, 1e9)]
LAB = ['3-4', '4-5', '5-10', '>10', 'all', '<3']


def pbin(x):
    for j, (lo, hi) in enumerate(PB):
        if lo <= x < hi:
            return j
    return 5


SETS = ['release', 'L1 muons', 'all muons', 'L1 muons & rel.L1 cond', 'all muons & rel.L1 cond']

NT = {s: load_nt(s) for s in ['BsToMuMu', 'ZMM', 'MinBias', 'gun']}
JRES = {}

P('\n==== Input checks, P1, J1 prompt samples ====')
for s in ['BsToMuMu', 'ZMM', 'MinBias']:
    A, keys, ev = NT[s]
    z = np.load(D + f'prompt_{s}.npz')
    zd = np.load(D + f'displaced_{s}.npz')
    for nm in ['l1muons', 'tracks', 'release']:
        check_keys(s, nm, z[nm], ev)
    check_keys(s, 'displaced cand', zd['cand'], ev)
    l1 = z['l1muons']
    kinds = collections.Counter(l1[:, 6].astype(int).tolist())
    P(f'   [{s}] l1muons kinds {dict(kinds)}; kind2 with chi2 nan {int(np.sum(np.isnan(l1[l1[:,6]==2][:,5])))}/{kinds.get(2,0)}; '
      f'kind0/1 with chi2 nan {int(np.sum(np.isnan(l1[l1[:,6]!=2][:,5])))}; pt>200 {int(np.sum(l1[:,4]>200))}; '
      f'exact duplicate rows {len(l1)-len(np.unique(l1,axis=0))}')
    t = z['tracks']
    P(f'   [{s}] tracks: min pt {t[:,4].min():.3f}, stations values {sorted(set(t[:,8].astype(int).tolist()))}, '
      f'chi2 nan {int(np.sum(np.isnan(t[:,7])))}, exact duplicate rows {len(t)-len(np.unique(t,axis=0))}')
    GL, GT, GR, GD = group(l1), group(t), group(z['release']), group(zd['cand'])
    nomatch = 0
    for k, l in GL.items():
        tt = GT.get(k)
        tp = set(np.float32(tt[:, 4]).tolist()) if tt is not None else set()
        nomatch += sum(1 for r in l if r[6] != 2 and np.float32(r[4]) not in tp)
    P(f'   [{s}] kind 0/1 l1muons with no track of equal float32 pt in the event: {nomatch}')
    oddk = [k for k in ev if k[1] % 2 == 1]
    alt_diff = 0
    if s != 'MinBias':
        Nt = np.zeros((5, 6), int)
        Nf = np.zeros((5, 6), int)
        NJ = {'N': 0, 'A': 0, 'B': 0}
        JD = []
        for k in oddk:
            i = ev[k]
            pt, eta, phi = A['tp_pt'][i], A['tp_eta'][i], A['tp_phi'][i]
            m = (pt > 3) & (np.abs(eta) < 2.4) & (np.hypot(A['tp_vx'][i], A['tp_vy'][i]) < 1)
            pt, eta, phi = pt[m], eta[m], phi[m]
            o = prompt_objects(GL.get(k), GT.get(k))
            o2 = prompt_objects(GL.get(k), GT.get(k), True)
            alt_diff += len(o['all']) != len(o2['all'])
            if len(pt) == 0:
                continue
            cond = bool(np.any(A['l1tkfix_pt'][i] >= 3.5))
            rel = [] if GR.get(k) is None else rows(GR[k], 5, 0.05)
            RA, RB = rules(o['trk'], o['sa'], disp_rows(A, i, GD.get(k)))
            for j in range(len(pt)):
                b = pbin(pt[j])
                f = [found(eta[j], phi[j], rel), found(eta[j], phi[j], o['L1']), found(eta[j], phi[j], o['all'])]
                f += [f[1] and cond, f[2] and cond]
                for si in range(5):
                    Nt[si, b] += 1; Nt[si, 4] += 1
                    Nf[si, b] += f[si]; Nf[si, 4] += f[si]
                fa, fb = found(eta[j], phi[j], RA), found(eta[j], phi[j], RB)
                NJ['N'] += 1; NJ['A'] += fa; NJ['B'] += fb
                if fa != fb:
                    JD.append(('A only' if fa else 'B only', k, round(float(pt[j]), 2), round(float(eta[j]), 3), round(float(phi[j]), 3)))
        P(f'\n[{s}] P1. Odd events {len(oddk)}. True muons found / true muons.')
        bins = [0, 1, 2, 3, 4] if s == 'BsToMuMu' else [4]
        for si, sn in enumerate(SETS):
            P(f'  {sn:26s} ' + ' | '.join(f'{LAB[b]}: {Nf[si,b]}/{Nt[si,b]} = {binom(Nf[si,b],Nt[si,b])}' for b in bins))
        P(f'  (other reading, muons without L1 vetoed against kind 0/1 l1muons before the chi2 cut: events whose all-muons list changes {alt_diff})')
        JRES[s] = (NJ, JD)
    else:
        NF = np.zeros((5, 6), int)
        FJ = {'A': 0, 'B': 0}
        FJk = {'A': collections.Counter(), 'B': collections.Counter()}
        for k in oddk:
            i = ev[k]
            o = prompt_objects(GL.get(k), GT.get(k))
            o2 = prompt_objects(GL.get(k), GT.get(k), True)
            alt_diff += len(o['all']) != len(o2['all'])
            cond = bool(np.any(A['l1tkfix_pt'][i] >= 3.5))
            rel = [] if GR.get(k) is None else rows(GR[k], 5, 0.05)
            lists = [rel, o['L1'], o['all'], o['L1'] if cond else [], o['all'] if cond else []]
            for si, L in enumerate(lists):
                for (e, p, ptx, kd, r) in L:
                    if not is_real(A, i, e, p, r):
                        NF[si, pbin(ptx)] += 1; NF[si, 4] += 1
            RA, RB = rules(o['trk'], o['sa'], disp_rows(A, i, GD.get(k)))
            for tag, L in [('A', RA), ('B', RB)]:
                for (e, p, ptx, kd, r) in L:
                    if not is_real(A, i, e, p, r):
                        FJ[tag] += 1; FJk[tag][kd] += 1
        P(f'\n[MinBias] P1. Odd events {len(oddk)}. Fake objects by object pT (and fakes per event).')
        for si, sn in enumerate(SETS):
            P(f'  {sn:26s} ' + ' | '.join(f'{LAB[b]}: {NF[si,b]}' for b in [5, 0, 1, 2, 3, 4]) + f'  | per event {NF[si,4]/len(oddk):.4f}')
        P(f'  (other reading of the veto: events whose all-muons list changes {alt_diff})')
        JRES[s] = (FJ, FJk, len(oddk))

# ---------------- displaced gun ----------------
P('\n==== Gun ====')
A, keys, ev = NT['gun']
g = np.load(D + 'gun.npz')
P('   gun.npz arrays:', g.files, '(offline is not described in DEFINITIONS.md, not used)')
check_keys('gun', 'displaced', g['displaced'], ev)
check_keys('gun', 'prompt', g['prompt'], ev)
P('   gun prompt kinds', dict(collections.Counter(g['prompt'][:, 5].astype(int).tolist())))
GD, GP = group(g['displaced']), group(g['prompt'])
DB = [(0, 5), (5, 20), (20, 50)]
DL = ['0-5', '5-20', '20-50', 'all']
G1 = np.zeros((3, 4), int)   # rows: true, release, displaced
J = np.zeros((3, 4), int)    # rows: true, A, B
JDg = []
G2 = []
oddk = [k for k in ev if k[1] % 2 == 1]
ntrue_ev = collections.Counter()
nodxy = 0
for k in oddk:
    i = ev[k]
    pt, eta, phi, vx, vy = A['tp_pt'][i], A['tp_eta'][i], A['tp_phi'][i], A['tp_vx'][i], A['tp_vy'][i]
    m = (pt > 3) & (np.abs(eta) < 2.4) & (np.hypot(vx, vy) < 50)
    pt, eta, phi, vx, vy = pt[m], eta[m], phi[m], vx[m], vy[m]
    ntrue_ev[len(pt)] += 1
    dxy = np.abs(-vx * np.sin(phi) + vy * np.cos(phi))
    l3m = A['l3_pt'][i] > 3
    l3e, l3p = A['l3_eta'][i][l3m], A['l3_phi'][i][l3m]
    disp = disp_rows(A, i, GD.get(k))
    pr = GP.get(k)
    pr = np.zeros((0, 6)) if pr is None else pr
    o_trk = [(float(r[2]), float(r[3]), float(r[4]), int(r[5]), 1.0) for r in pr if r[5] in (0, 1, 3)]
    o_sa = [(float(r[2]), float(r[3]), float(r[4]), 2, 1.0) for r in pr if r[5] == 2]
    RA, RB = rules(o_trk, o_sa, disp)
    for j in range(len(pt)):
        b = next((n for n, (lo, hi) in enumerate(DB) if lo <= dxy[j] < hi), None)
        if b is None:
            nodxy += 1
            continue
        fr = bool(np.any(dR(eta[j], phi[j], l3e, l3p) < 1.0))
        dd = [d for d in disp if dR(eta[j], phi[j], d[0], d[1]) < 1.0]
        fd = len(dd) > 0
        fa, fb = found(eta[j], phi[j], RA, 1.0), found(eta[j], phi[j], RB, 1.0)
        for bb in (b, 3):
            G1[0, bb] += 1; G1[1, bb] += fr; G1[2, bb] += fd
            J[0, bb] += 1; J[1, bb] += fa; J[2, bb] += fb
        if fa != fb:
            JDg.append(('A only' if fa else 'B only', k, round(float(pt[j]), 2), round(float(dxy[j]), 2), round(float(eta[j]), 3)))
        if pt[j] > 10 and fd:
            dr_ = [dR(eta[j], phi[j], d[0], d[1]) for d in dd]
            n = int(np.argmin(dr_))
            raw = dd[n][5]
            hik = max(dd, key=lambda d: d[2])[5]
            G2.append((pt[j], raw[4], raw[6], len(dd), hik[4], hik[6]))
P('   true muons per odd gun event:', dict(ntrue_ev), '; true muons outside the dxy bins:', nodxy)
P(f'\n[gun] G1. Odd events {len(oddk)}. Found / true muons per dxy bin (cm).')
for r, nm in [(1, 'release (l3 pt>3, dR<1.0)'), (2, 'displaced muon (dR<1.0)')]:
    P(f'  {nm:28s} ' + ' | '.join(f'{DL[b]}: {G1[r,b]}/{G1[0,b]} = {binom(G1[r,b],G1[0,b])}' for b in range(4)))

G2 = np.array(G2)


def spread(x):
    q16, q50, q84 = np.percentile(x, [16, 50, 84])
    return (q84 - q16) / 2 / q50, q50


P(f'\n[gun] G2. True pT>10 found by a displaced muon: {len(G2)} (with more than one displaced muon within 1.0: {int(np.sum(G2[:,3]>1))})')
for lab, kc, tc in [('nearest displaced muon', 1, 2), ('highest-kpt displaced muon (other reading)', 4, 5)]:
    rk = G2[:, kc] / G2[:, 0]
    rt = np.where(G2[:, tc] > 0, G2[:, tc], G2[:, kc]) / G2[:, 0]
    sk, mk = spread(rk); st, mt = spread(rt)
    nt = int(np.sum(G2[:, tc] > 0))
    P(f'  {lab}: kpt spread {sk:.4f} (median {mk:.4f}); tpt-else-kpt spread {st:.4f} (median {mt:.4f}); '
      f'tpt>0 {nt}/{len(G2)} = {binom(nt,len(G2))}')
    rng = np.random.default_rng(1)
    bs = np.array([[spread(r[idx])[0] for r in (rk, rt)] for idx in (rng.integers(0, len(G2), len(G2)) for _ in range(500))])
    P(f'     bootstrap sd of spread: kpt {bs[:,0].std():.4f}, tpt-else-kpt {bs[:,1].std():.4f}')

# ---------------- G3 ----------------
A, keys, ev = NT['MinBias']
zd = np.load(D + 'displaced_MinBias.npz')
check_keys('MinBias', 'cand_both_halves', zd['cand_both_halves'], ev, odd_only=False)
cb = zd['cand_both_halves']
odd_part = cb[cb[:, 1] % 2 == 1]
same = len(odd_part) == len(zd['cand']) and np.allclose(sortrows(odd_part), sortrows(zd['cand']))
P(f'   cand_both_halves odd part equals cand: {same} (rows {len(odd_part)} vs {len(zd["cand"])})')
GB = group(cb)
P(f'\n[MinBias] G3. All events of the MinBias ntuples (both halves): {len(ev)}')
for thr in (3, 5, 10, 20):
    n = sum(1 for k, c in GB.items() if k in ev and disp_rows(A, ev[k], c, thr))
    nraw = sum(1 for k, c in GB.items() if np.any((c[:, 5] == 1) & (c[:, 4] > thr)))
    P(f'  events with a displaced muon kpt>{thr}: {n}/{len(ev)} = {binom(n,len(ev))}   (without the l1sa requirement: {nraw})')

# ---------------- J1, J2 ----------------
P('\n==== J1 ====')
P('[gun] true muons found, per dxy bin:')
for r, nm in [(1, 'rule A'), (2, 'rule B')]:
    P(f'  {nm} ' + ' | '.join(f'{DL[b]}: {J[r,b]}/{J[0,b]} = {binom(J[r,b],J[0,b])}' for b in range(4)))
for s in ['BsToMuMu', 'ZMM']:
    NJ, JD = JRES[s]
    P(f'[{s}] rule A {NJ["A"]}/{NJ["N"]} = {binom(NJ["A"],NJ["N"])} | rule B {NJ["B"]}/{NJ["N"]} = {binom(NJ["B"],NJ["N"])}')
FJ, FJk, nev = JRES['MinBias']
kn = {0: 'L1 tk mu', 1: 'L1 sa+trk', 2: 'standalone', 3: 'trk no L1', 4: 'displaced'}
for t in 'AB':
    P(f'[MinBias] rule {t} fakes {FJ[t]} in {nev} odd events ({FJ[t]/nev:.4f}/event); by kind ' +
      ', '.join(f'{kn[kk]} {v}' for kk, v in sorted(FJk[t].items())))
P('\n==== J2 ====')
P('[gun] (which, (lumi,evt), true pT, dxy, eta):')
for x in JDg:
    P('  ', x)
for s in ['BsToMuMu', 'ZMM']:
    P(f'[{s}] (which, (lumi,evt), true pT, eta, phi):')
    for x in JRES[s][1]:
        P('  ', x)
out.close()
