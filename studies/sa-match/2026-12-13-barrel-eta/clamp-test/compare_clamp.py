# clamp-test: compare the released and the clamped (ktheta) GMT rerun on the 500 RelValSingleMuPt10 PU200 D128 events.
# Inputs: <dir>/released_{sa,stubs,dtk}.csv and <dir>/clamped_{sa,stubs,dtk}.csv from dump_clamp.py, and the probe-v7
# SingleMuPt10 truth (f1 and f2to5 ntuples, the same 500 events).
# Truth association as in ../check/check_eta.py part (a): truth = muon TP with pT > 2 GeV, r_vtx < 1 cm, with a DT station 1 or 2
# sim-hit phi; an SA (prompt, tfType 0 = barrel KMTF) is associated to the truth whose DT st1 or st2 sim-hit phi is nearest,
# if |dphi| < 0.05. Phi only, no eta condition. SA eta = phEta (hwEta * LSB), as in the probe ntuple.
# usage: python3 compare_clamp.py <dump dir> <outdir>
import sys, os, csv
from collections import defaultdict
import numpy as np
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

D, OUT = sys.argv[1], sys.argv[2]
V7 = '/ceph/users/yagil/muhlt/probe-v7/'
TRUTH = [V7 + 'singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root', V7 + 'singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root']
BR = ['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_dt1_phi', 'tp_dt2_phi']
EB = [0.0, 0.8, 0.9, 1.0, 1.3, 99.]
EL = ['0-0.8', '0.8-0.9', '0.9-1.0', '1.0-1.3', '>=1.3']
DPHI = 0.05
HWETA_MAX = 1180  # |hwEta| >= 1180 is the KMTF maximum: round(0.03602*32767+0.6684)=1181, round(0.03602*(-32768)+0.6684)=-1180
VARS = ['released', 'clamped']
out = open(os.path.join(OUT, 'compare_clamp.txt'), 'w')
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.write(s + '\n')

def read(fn):
    with open(fn) as f:
        return list(csv.DictReader(f))

def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi

sa = {v: read(os.path.join(D, v + '_sa.csv')) for v in VARS}
st = {v: read(os.path.join(D, v + '_stubs.csv')) for v in VARS}
dtk = read(os.path.join(D, 'released_dtk.csv'))

def rows_by(rows, coll, keycols):
    out_ = defaultdict(list)
    for r in rows:
        if r['coll'] == coll:
            out_[(r['run'], r['lumi'], r['evt'])].append(tuple(r[c] for c in keycols))
    return out_

SACOLS = ['pt', 'eta', 'phi', 'hwPt', 'hwEta', 'hwPhi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers']
STCOLS = ['type', 'etaRegion', 'phiRegion', 'depth', 'tfLayer', 'bx', 'quality', 'etaQuality', 'coord1', 'coord2', 'eta1', 'eta2']
events = sorted({(r['run'], r['lumi'], r['evt']) for r in dtk} | {(r['run'], r['lumi'], r['evt']) for v in VARS for r in sa[v]},
                key=lambda k: (int(k[0]), int(k[1]), int(k[2])))
nev_dump = len({(r['run'], r['lumi'], r['evt']) for r in dtk})

def compare(A, B, evs):
    nd_ev, nA, nB = 0, 0, 0
    for k in evs:
        a, b = A.get(k, []), B.get(k, [])
        nA += len(a); nB += len(b)
        if a != b:
            nd_ev += 1
    return nd_ev, nA, nB

P('clamp-test, RelValSingleMuPt10 PU200 D128, CMSSW_20_1_0_pre5, events in the dump (DT pair digis):', nev_dump)
P()
P('1. Validation: released rerun (process KTHETA, plain release) against the stored HLT products, all columns, in order')
for c, cols, R in [('stub_kmtf', STCOLS, st), ('stub_tps', STCOLS, st), ('sa_prompt', SACOLS, sa), ('sa_displaced', SACOLS, sa)]:
    nd, nA, nB = compare(rows_by(R['released'], c + '_KTHETA', cols), rows_by(R['released'], c + '_HLT', cols), events)
    P('  %-13s rerun %5d objects, stored %5d objects, events that differ %d' % (c, nA, nB, nd))
P()
P('2. Clamped against released, all columns, in order (events that differ)')
for c, cols, R in [('stub_kmtf', STCOLS, st), ('stub_tps', STCOLS, st), ('kmtf_prompt', SACOLS, sa), ('kmtf_displaced', SACOLS, sa),
                   ('fwd_prompt', SACOLS, sa), ('fwd_displaced', SACOLS, sa), ('sa_prompt', SACOLS, sa), ('sa_displaced', SACOLS, sa)]:
    nd, nA, nB = compare(rows_by(R['released'], c + '_KTHETA', cols), rows_by(R['clamped'], c + '_KTHETA', cols), events)
    P('  %-15s released %5d objects, clamped %5d objects, events that differ %d' % (c, nA, nB, nd))
# which stub columns change
A = rows_by(st['released'], 'stub_kmtf_KTHETA', STCOLS); B = rows_by(st['clamped'], 'stub_kmtf_KTHETA', STCOLS)
chg = defaultdict(int); nchg = 0; eta2pairs = []
for k in events:
    a, b = A.get(k, []), B.get(k, [])
    if len(a) != len(b):
        chg['count'] += 1; continue
    for x, y in zip(a, b):
        if x != y:
            nchg += 1
            for i, cname in enumerate(STCOLS):
                if x[i] != y[i]:
                    chg[cname] += 1
            eta2pairs.append((int(x[STCOLS.index('eta2')]), int(y[STCOLS.index('eta2')])))
P('  kmtf stubs changed: %d. Columns that change (number of stubs): %s' % (nchg, dict(chg)))
if eta2pairs:
    e2 = np.array(eta2pairs)
    P('  eta2 (= k after the cast) of the changed stubs: released range [%d, %d], clamped values %s' % (
        e2[:, 0].min(), e2[:, 0].max(), sorted(set(e2[:, 1].tolist()))))
kk = np.array([int(r['th_k']) for r in dtk if int(r['th_quality']) >= 0])
P('  raw DT theta k (stored pair digis, theta quality >= 0): %d; |k| > 32767 or k < -32768: %d (k > 32767: %d, k < -32768: %d)' % (
    len(kk), ((kk > 32767) | (kk < -32768)).sum(), (kk > 32767).sum(), (kk < -32768).sum()))
P('  (pair digis also feed stubs outside the bx window and without phi quality, so this count can exceed the changed-stub count)')
P()

# truth
T = [uproot.open(f)['probe/t'].arrays(BR, library='np') for f in TRUTH]
T = {k: np.concatenate([t[k] for t in T]) for k in BR}
tidx = {(str(int(T['run'][i])), str(int(T['lumi'][i])), str(int(T['evt'][i]))): i for i in range(len(T['evt']))}
P('3. Truth (probe-v7 SingleMuPt10): %d events; events with any dumped object: %d, of them found in the truth: %d' % (
    len(tidx), len(events), sum(k in tidx for k in events)))

def associate(v):
    res = []  # (evt key, sa idx, truth idx, sa eta, sa hwEta, sa phi, sa pt, truth eta, dphi)
    nsa = 0
    for r in sa[v]:
        if r['coll'] != 'sa_prompt_KTHETA' or r['tf'] != '0':
            continue
        nsa += 1
        k = (r['run'], r['lumi'], r['evt'])
        if k not in tidx:
            continue
        i = tidx[k]
        pt, eta, vx, vy = T['tp_pt'][i], T['tp_eta'][i], T['tp_vx'][i], T['tp_vy'][i]
        p1, p2 = T['tp_dt1_phi'][i], T['tp_dt2_phi'][i]
        good = (pt > 2) & (np.hypot(vx, vy) < 1.0) & ((p1 > -900) | (p2 > -900))
        sphi = float(r['phPhi'])
        best, bk = 9., -1
        for j in np.nonzero(good)[0]:
            for ref in (p1[j], p2[j]):
                if ref > -900:
                    d = abs(dphi(sphi, ref))
                    if d < best:
                        best, bk = d, j
        if bk >= 0 and best < DPHI:
            res.append((k, int(r['idx']), int(bk), float(r['phEta']), int(r['hwEta']), sphi, float(r['phPt']), float(eta[bk]), best))
    return nsa, res

M = {}
for v in VARS:
    nsa, res = associate(v)
    M[v] = res
    P('  %s: barrel KMTF prompt SA (tf 0) %d, associated to a truth muon by phi %d' % (v, nsa, len(res)))
with open(os.path.join(OUT, 'matched_sa.csv'), 'w') as f:
    w = csv.writer(f); w.writerow(['variant', 'run', 'lumi', 'evt', 'sa_idx', 'tp_idx', 'sa_eta', 'sa_hweta', 'sa_phi', 'sa_pt', 'tp_eta', 'dphi'])
    for v in VARS:
        for x in M[v]:
            w.writerow([v] + list(x[0]) + [x[1], x[2], '%.5f' % x[3], x[4], '%.5f' % x[5], '%.4f' % x[6], '%.5f' % x[7], '%.5f' % x[8]])
P()
P('4. Per truth |eta| bin, barrel KMTF prompt SA associated by phi. N, opposite sign (SA eta * truth eta < 0), |deta| < 0.5,')
P('   SA at the maximum |hwEta| >= %d (|eta| 0.905), and median |deta|' % HWETA_MAX)
P('   %-8s | %-38s | %-38s' % ('', 'released', 'clamped'))
P('   %-8s | %5s %5s %7s %5s %7s | %5s %5s %7s %5s %7s' % ('|eta|', 'N', 'opp', 'dEta<.5', 'atMax', 'med|dE|', 'N', 'opp', 'dEta<.5', 'atMax', 'med|dE|'))
for b in range(len(EB) - 1):
    line = '   %-8s' % EL[b]
    for v in VARS:
        a = np.array([(x[3], x[7], x[4]) for x in M[v] if EB[b] <= abs(x[7]) < EB[b + 1]]).reshape(-1, 3)
        n = len(a)
        opp = int((a[:, 0] * a[:, 1] < 0).sum()); ok = int((np.abs(a[:, 0] - a[:, 1]) < 0.5).sum())
        amax = int((np.abs(a[:, 2]) >= HWETA_MAX).sum())
        med = np.median(np.abs(a[:, 0] - a[:, 1])) if n else float('nan')
        line += ' | %5d %5d %7d %5d %7.3f' % (n, opp, ok, amax, med)
    P(line)
P()
# paired, per (event, truth muon)
P('5. Paired per (event, truth muon): SA associated in both variants (nearest in phi if more than one)')
def best_per_truth(res):
    d = {}
    for x in res:
        key = (x[0], x[2])
        if key not in d or x[8] < d[key][8]:
            d[key] = x
    return d
R, C = best_per_truth(M['released']), best_per_truth(M['clamped'])
both = sorted(set(R) & set(C))
P('  truth muons with an SA: released %d, clamped %d, both %d, only released %d, only clamped %d' % (
    len(R), len(C), len(both), len(set(R) - set(C)), len(set(C) - set(R))))
de = np.array([C[k][3] - R[k][3] for k in both]); dp = np.array([dphi(C[k][5], R[k][5]) for k in both]); dpt = np.array([C[k][6] - R[k][6] for k in both])
P('  eta changed: %d, phi changed: %d, pt changed: %d (of %d)' % ((de != 0).sum(), (dp != 0).sum(), (dpt != 0).sum(), len(both)))
if (dp != 0).any():
    P('    |dphi| of changed: max %.4f, median %.4f' % (np.abs(dp[dp != 0]).max(), np.median(np.abs(dp[dp != 0]))))
if (dpt != 0).any():
    rel = np.array([dpt[i] / R[k][6] for i, k in enumerate(both) if dpt[i] != 0])
    P('    pt changed: relative change median %.3f, 16-84%% [%.3f, %.3f], max |rel| %.3f' % (
        np.median(rel), np.percentile(rel, 16), np.percentile(rel, 84), np.abs(rel).max()))
P('  by truth |eta| bin: N both, eta changed, sign flipped back to truth sign (released opposite, clamped same sign)')
for b in range(len(EB) - 1):
    ks = [k for k in both if EB[b] <= abs(R[k][7]) < EB[b + 1]]
    nch = sum(C[k][3] != R[k][3] for k in ks)
    fixed = sum((R[k][3] * R[k][7] < 0) and (C[k][3] * C[k][7] > 0) for k in ks)
    broke = sum((R[k][3] * R[k][7] > 0) and (C[k][3] * C[k][7] < 0) for k in ks)
    P('    %-8s N %4d, eta changed %4d, fixed sign %4d, newly wrong sign %4d' % (EL[b], len(ks), nch, fixed, broke))
# changed or lost, listed
Ck = rows_by(st['clamped'], 'stub_kmtf_KTHETA', STCOLS); Rk = rows_by(st['released'], 'stub_kmtf_KTHETA', STCOLS)
def nsat(k):
    a, b = Rk.get(k[0], []), Ck.get(k[0], [])
    return sum(1 for x, y in zip(a, b) if x != y), len(b)
P('  listed: truth muons whose SA changed or was lost (evt, truth eta, released SA eta and pt, clamped SA eta and pt, kmtf stubs changed by the clamp / all kmtf stubs in the event)')
for k in sorted(set(R) | set(C), key=lambda q: (int(q[0][2]), q[1])):
    r = R.get(k); c = C.get(k)
    if c is not None and r is not None and (r[3], r[5], r[6]) == (c[3], c[5], c[6]):
        continue
    ns, nt = nsat(k)
    P('    evt %5s truth eta %+.3f | released %s | clamped %s | stubs clamped %d/%d' % (
        k[0][2], (r or c)[7], ('eta %+.3f pt %6.2f' % (r[3], r[6])) if r else 'none',
        ('eta %+.3f pt %6.2f' % (c[3], c[6])) if c else 'LOST', ns, nt))
# number of SA per event
for coll in ['sa_prompt_KTHETA', 'sa_displaced_KTHETA']:
    na = defaultdict(int); nb = defaultdict(int)
    for r in sa['released']:
        if r['coll'] == coll: na[(r['run'], r['lumi'], r['evt'], r['tf'])] += 1
    for r in sa['clamped']:
        if r['coll'] == coll: nb[(r['run'], r['lumi'], r['evt'], r['tf'])] += 1
    diff = [k for k in set(na) | set(nb) if na.get(k, 0) != nb.get(k, 0)]
    P('  %s: number of SA per event and tf type differs in %d (event, tf) cells; totals released %d, clamped %d' % (
        coll, len(diff), sum(na.values()), sum(nb.values())))
out.close()

# plot
fig, axs = plt.subplots(1, 2, figsize=(13, 6), sharex=True, sharey=True)
for ax, v in zip(axs, VARS):
    a = np.array([(x[7], x[3]) for x in M[v]]).reshape(-1, 2)
    ax.scatter(a[:, 0], a[:, 1], s=9, alpha=0.7, color='#1f5fa8', label='SA associated by phi (N=%d)' % len(a))
    xx = np.linspace(-1.5, 1.5, 100)
    ax.plot(xx, xx, color='grey', lw=0.8, ls='--', label='SA eta = truth eta')
    ax.axhline(0.906, color='#c0392b', lw=0.8, ls=':', label='KMTF max |eta| 0.906')
    ax.axhline(-0.905, color='#c0392b', lw=0.8, ls=':')
    for e in [0.8, 0.9, 1.0, 1.3]:
        ax.axvline(e, color='#dddddd', lw=0.6); ax.axvline(-e, color='#dddddd', lw=0.6)
    if v == 'clamped':
        lost = [R[k][7] for k in set(R) - set(C)]
        ax.scatter(lost, [-1.05] * len(lost), marker='x', s=30, color='#c0392b',
                   label='truth muon whose SA is lost with the clamp (N=%d), at its truth eta' % len(lost))
    ax.set_title('%s GMT stub conversion (%s)' % (v, 'k wraps in 16 bits' if v == 'released' else 'k saturated at +-32767'), fontsize=10)
    ax.set_xlabel('truth muon eta'); ax.grid(alpha=0.2)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.12, 1.1)
    ax.legend(fontsize=8, loc='upper left')
axs[0].set_ylabel('barrel KMTF prompt SA eta')
fig.suptitle('RelValSingleMuPt10 PU200 D128, CMSSW_20_1_0_pre5, 500 events, GMT stubs+KMTF+SA rerun\n'
             'truth muon pT>2, r_vtx<1 cm, DT st1/st2 sim hits; SA (tf 0, prompt) associated by |dphi|<0.05 to DT st1/st2 sim-hit phi, no eta cut',
             fontsize=9)
fig.tight_layout(rect=(0, 0, 1, 0.92))
for ext in ['png', 'pdf']:
    fig.savefig(os.path.join(OUT, 'sa_eta_vs_truth_released_clamped.' + ext), dpi=130)
print('wrote', OUT)
