"""Segment time in the v15 pilot (15 Dec 2026). NOT CHECKED. 100 BsToMuMu and 100 MinBias events, SMALL NUMBERS.
Candidates of the light standalone muon (light_sa.py, constants unchanged), all segments for parts 1 and 2, unclaimed segments for part 3.
Muon of a crossing: candidate with pT > 3 GeV and a true muon pT > 2 GeV within dR < 0.2. If true muons of several crossings are in the cone the
  candidate is left out (counted). Crossing 0 = signal or in-time pileup.
Segment time: ms_time (CSC: CSCSegment::time(), DT: t0 of the phi view, not usable when the fit failed, value -999 or 0).
Candidate time: median of the usable segment times of the candidate, after subtracting the median in-time value of DT and of CSC.
usage: seg_time.py <outdir> <label:root> ..."""
import sys, os, csv, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../2026-12-15-light-standalone-build/code'); import light_sa as m
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]; T = dict(np.load(H + '/../../2026-12-15-light-standalone-build/out/constants.npz')); m.BR += ['ms_time', 'ms_nhitphi']; BX = [-3, -2, -1, 0, 1, 2, 3]


def candidates(S, idx):
    """as light_sa.build, returns also the list of segments of each candidate"""
    c, cnt = m.build(S, idx, T); i, j = m.same_event_pairs(S, idx); P, e, eta, y, w, D = m.pair_values(S, i, j); h = (np.abs(w) <= T['W'][P, e]).all(1) & np.isfinite(T['A'][P, e, 0, 0]); i, j, P, e, y, D = [x[h] for x in (i, j, P, e, y, D)]
    k, sk, chi2 = m.curvature(y, D, T, P, e); h = (chi2 < m.CHI2) & T['use'][P]; i, j, sk = i[h], j[h], sk[h]; n = len(S['ev'])
    lab = m.connected_components(m.coo_matrix((np.ones(len(i)), (i, j)), shape=(n, n)), directed=False)[1]; o = np.lexsort((sk, lab[i])); u = np.unique(lab[i][o], return_index=True)[0]; assert len(u) == len(c)
    seg = np.unique(np.r_[i, j]); return c, [seg[lab[seg] == x] for x in u]


R = []; SEG = []; fails = np.zeros(2, int); mixed = 0
for a_ in sys.argv[2:]:
    lab, p = a_.split(':'); a = m.read(p); S = m.segments(a); used = m.track_segments(a)[0]; tm = m.flat(a.ms_time); dt = S['st'] < 4; ok = ~dt | ((tm > -998) & (tm != 0)); fails += [(S['ok'] & dt).sum(), (S['ok'] & dt & ~ok).sum()]
    rep = lambda x: np.repeat(np.arange(len(a)), m.num(x)); t = np.r_[np.c_[rep(a.tp_pt), m.flat(a.tp_pt), m.flat(a.tp_eta), m.flat(a.tp_phi), np.zeros(len(m.flat(a.tp_pt)))], np.c_[rep(a.pumu_pt), *[m.flat(a['pumu_' + x]) for x in ('pt', 'eta', 'phi', 'bx')]]]; t = t[t[:, 1] > 2]
    for form in (0, 1):
        c, segs = candidates(S, np.where(S['ok'] & ~(used & (form == 1)))[0])
        for x, s in zip(c, segs):
            q = t[(t[:, 0] == x[0])]; b = np.unique(q[np.hypot(q[:, 2] - x[4], m.wrap(q[:, 3] - x[5])) < .2][:, 4]); bx = int(b[0]) if len(b) == 1 else 99 if len(b) == 0 else 98; pt = 1 / abs(x[1])
            if pt > 3: R.append([lab, form, pt, x[4], bx, [(bool(dt[z]), float(tm[z])) for z in s if ok[z]], len(s)])
A = [r for r in R if r[1] == 0]; print('DT segments with a phi view', fails[0], 'without usable time', fails[1]); print('candidates pT>3, all segments', len(A), 'one crossing', sum(r[4] < 9 for r in A), 'several crossings', sum(r[4] == 98 for r in A), 'no muon', sum(r[4] == 99 for r in A))
tms = {(d, b): np.array([t for r in A if r[4] == b for (dd, t) in r[5] if dd == d]) for d in (True, False) for b in BX}; off = {d: np.median(tms[d, 0]) for d in (True, False)}; rows = []
for d in (True, False):
    for b in BX:
        z = tms[d, b]; q = np.percentile(z, [5, 16, 50, 84, 95]).round(1) if len(z) else [np.nan] * 5; rows.append(['DT' if d else 'CSC', b, sum(r[4] == b and any(dd == d for dd, _ in r[5]) for r in A), len(z), *q])
def table(name, head, rows): w = csv.writer(open(f'{out}/{name}.csv', 'w')); w.writerow(head); w.writerows(rows); print('\n' + name); print(*head, sep=' | '); [print(*r, sep=' | ') for r in rows]
table('segment_time', ['detector', 'crossing', 'muons', 'segments', '5%', '16%', 'median', '84%', '95%'], rows)
ct = lambda r: np.median([t - off[d] for d, t in r[5]]) if r[5] else np.nan; intime = np.array([ct(r) for r in A if r[4] == 0]); n0 = np.isnan(intime).sum(); z = np.sort(intime[~np.isnan(intime)])
lo, hi = np.percentile(z, [.5, 99.5]); print('\nin-time muons (candidates)', len(intime), 'without time', n0, '| candidate time window that holds 99%%: %.1f to %.1f ns, keeps %d of %d' % (lo, hi, ((z >= lo) & (z <= hi)).sum(), len(z)), '| +-12.5 ns keeps %d' % (np.abs(z) <= 12.5).sum(), '| sorted ends', z[:5].round(1), z[-5:].round(1)); rows = []
for nm, sel in (('both samples', ('BsToMuMu', 'MinBias')), ('MinBias', ('MinBias',))):
    for kind, f in (('real, crossing 0', lambda b: b == 0), ('muon of another crossing', lambda b: b in (-3, -2, -1, 1, 2, 3)), ('crossing -1 or +1', lambda b: b in (-1, 1)), ('several crossings in the cone', lambda b: b == 98), ('no muon', lambda b: b == 99)):
        x = [r for r in R if r[1] == 1 and r[2] > 5 and r[0] in sel and f(r[4])]; c = np.array([ct(r) for r in x]); rows.append([nm, kind, len(x), int(((c < lo) | (c > hi)).sum()), int((np.abs(c) > 12.5).sum()), int(np.isnan(c).sum())])
table('window_on_unclaimed_above5', ['sample', 'candidate', 'candidates > 5 GeV', 'removed by the 99% window', 'removed by +-12.5 ns', 'no time (kept)'], rows)
_e = np.arange(-100, 101, 5); _g = {'0': (0,), '-1': (-1,), '+1': (1,), 'other': (-3, -2, 2, 3)}; _r = []
for d in (True, False):
    for k, bs in _g.items():
        v = np.concatenate([tms[d, b] for b in bs]); h = np.histogram(v, _e)[0]
        _r += [['DT' if d else 'CSC', k, 'under', '', int((v < -100).sum())]] + [['DT' if d else 'CSC', k, int(_e[i]), int(_e[i + 1]), int(h[i])] for i in range(len(h))] + [['DT' if d else 'CSC', k, 'over', '', int((v > 100).sum())]]
w = csv.writer(open(f'{out}/segment_hist.csv', 'w')); w.writerow(['detector', 'crossing', 'lo_ns', 'hi_ns', 'segments']); w.writerows(_r)
fig, ax = plt.subplots(2, 1, figsize=(10, 8.4)); L, U, BW = -100, 100, 5; e = np.arange(L, U + 1, BW); COL = {0: '#2a78d6', -1: '#eb6834', 1: '#1baf7a', 9: '#8a8983'}
for a, d in zip(ax, (True, False)):
    g = {0: tms[d, 0], -1: tms[d, -1], 1: tms[d, 1], 9: np.concatenate([tms[d, b] for b in (-3, -2, 2, 3)])}
    for k, nm, ls in ((0, 'crossing 0', '-'), (-1, 'crossing -1', '--'), (1, 'crossing +1', '-.'), (9, 'crossings -3, -2, +2, +3', ':')):
        v = g[k]; h = np.histogram(v, e)[0]; h = np.r_[(v < L).sum(), h, (v >= U).sum()]; a.stairs(h, np.r_[L - 2 * BW, e, U + 2 * BW], color=COL[k], lw=2, ls=ls, label=f'{nm}, {len(v)} segments, under {h[0]}, over {h[-1]}')
    a.axvspan(L - 2 * BW, L, color='#eeeeec', zorder=0); a.axvspan(U, U + 2 * BW, color='#eeeeec', zorder=0); a.set_xlim(L - 2 * BW, U + 2 * BW); a.set_ylabel('segments per 5 ns'); a.legend(frameon=False, fontsize=8, loc='upper right'); a.grid(axis='y', color='#e4e3df', lw=.8); a.set_axisbelow(True); a.set_title(('DT, t0 of the phi view' if d else 'CSC, CSCSegment::time()'), fontsize=10); a.set_ylim(0, a.get_ylim()[1] * 1.25)
ax[1].set_xlabel('segment time [ns]. Grey = underflow and overflow'); fig.suptitle('NOT CHECKED, pilot, small numbers. 100 BsToMuMu and 100 MinBias events, 200 pileup. Segments of standalone candidates\npT > 3 GeV with a true muon pT > 2 GeV of one crossing within dR < 0.2', fontsize=10); fig.tight_layout(); fig.savefig(out + '/segment_time.png', dpi=130); fig.savefig(out + '/segment_time.pdf'); print('END ok')
