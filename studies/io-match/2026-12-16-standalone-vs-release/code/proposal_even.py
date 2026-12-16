"""EVEN events only. What two changes of our standalone would do, as a proposal. NOT CHECKED. usage: proposal_even.py <processes>
base = as built, all segments. time first = segments outside +-12.5 ns are dropped before pairing (a segment without time is kept). chi2 20 = chi2 cut 20 in place of 10.
In every row the candidate must also pass the time window of the time cut study. found: pT > 3, dR < 0.2. fake: no true muon of crossing 0 above 2 GeV within 0.2, MinBias. Nothing of the odd events is read."""
import sys, os; from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../2026-12-15-standalone-time-cut/code')
import time_cut as tc, uproot; from time_cut import m; from lib import *; from ours import OFF, BR
VAR = [('base', False, 10.), ('time first', True, 10.), ('chi2 20', False, 20.), ('time first, chi2 20', True, 20.)]


def one(job):
    lab, p = job; a = uproot.open(p)['probe/t'].arrays(BR, cut='evt%2==0'); n = len(a); f = m.flat; rep = lambda x: np.repeat(np.arange(n), m.num(x)); S = m.segments(a); dt = S['st'] < 4; tm = f(a.ms_time); good = ~dt | ((tm > -998) & (tm != 0)); t = tm - np.where(dt, OFF[1], OFF[0])
    tp = np.c_[rep(a.tp_pt), f(a.tp_eta), f(a.tp_phi), f(a.tp_pt)]; pu = np.c_[rep(a.pumu_pt), f(a.pumu_eta), f(a.pumu_phi), f(a.pumu_pt), f(a.pumu_bx)]; real = np.r_[tp[tp[:, 3] > 2][:, :3], pu[(pu[:, 3] > 2) & (pu[:, 4] == 0)][:, :3]]
    s = (tp[:, 3] > 3) & (np.abs(tp[:, 1]) < 2.4) & (np.hypot(f(a.tp_vx), f(a.tp_vy)) < 1); tp = tp[s]; out = {}
    for nm, first, c2 in VAR:
        m.CHI2 = c2; c, seg, ci = tc.candidates(S, np.where(S['ok'] & (~first | ~good | (np.abs(t) < 12.5)))[0]); g = good[seg]; z = np.zeros(len(c)); ct = tc.ctime(dict(x=z, seg=np.c_[ci, dt[seg], t[seg]][g]), (0., 0.)); k = (np.abs(c[:, 1]) < 1 / 3) & tin(ct); x = c[k][:, [0, 4, 5]]
        if lab == 'MinBias': r = nearest(x, real)[1] < CONE; out[nm] = (n, r.sum(), (~r).sum())
        else: d = nearest(tp[:, :3], x)[1] < CONE; out[nm] = (np.histogram(reg(tp[:, 1]), np.arange(4))[0], np.bincount(reg(tp[d, 1]), minlength=3))
    return lab, out


if __name__ == '__main__':
    J = [(l, p.replace('probe-v14-prod-v1', 'probe-v15-prod-v1')) for l, p in tc.own.files() if l in ('BsToMuMu', 'ZMM', 'MinBias')]
    with Pool(int(sys.argv[1])) as P: Q = P.map(one, J, chunksize=1)
    rows = []
    for nm, *_ in VAR:
        row = [nm]
        for l in ('BsToMuMu', 'ZMM'): N = sum(o[nm][0] for q, o in Q if q == l); F = sum(o[nm][1] for q, o in Q if q == l); row += [f'{a} of {b}' for a, b in zip(F, N)] + [f'{F.sum()} of {N.sum()}']
        z = np.array([o[nm] for q, o in Q if q == 'MinBias']).sum(0); rows.append(row + [int(z[0]), int(z[1]), int(z[2]), '%.4f+-%.4f' % (z[2] / z[0], np.sqrt(z[2]) / z[0])])
    write('proposal_even', ['variant'] + [f'{l} {g}' for l in ('BsToMuMu', 'ZMM') for g in RG + ['all']] + ['MinBias events', 'real', 'fake', 'fake per event'], rows); print('END ok')
