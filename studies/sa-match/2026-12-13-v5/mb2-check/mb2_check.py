# Barrel SA (prompt, tf 0) associated to prompt truth muons by phi only (as step 5b of sa_match.py): |dphi(SA, track)| at
# MB1 and at MB2, split by whether the truth muon has DT station 1 sim hits. probe-v8 ntuples (track at MB2 added).
import sys, numpy as np, uproot
d = lambda a, b: (a - b + np.pi) % (2 * np.pi) - np.pi
for fl in sys.argv[1:]:
    rows = []
    for fn in fl.split(','):
        t = uproot.open(fn)['probe/t'].arrays(library='np')
        for i in range(len(t['tp_pt'])):
            k = (t['l1sa_kind'][i] == 0) & (t['l1sa_pt'][i] > 0) & (t['l1sa_tf'][i] == 0)
            se, sp = t['l1sa_eta'][i][k], t['l1sa_phi'][i][k]
            for m in range(len(t['tp_pt'][i])):
                if t['tp_pt'][i][m] <= 2 or np.hypot(t['tp_vx'][i][m], t['tp_vy'][i][m]) >= 1: continue
                has1 = t['tp_dt1_eta'][i][m] > -900
                ref = t['tp_dt1_phi'][i][m] if has1 else t['tp_dt2_phi'][i][m]
                if not has1 and t['tp_dt2_eta'][i][m] < -900: continue
                c = [(abs(d(sp[j], ref)), j) for j in range(len(se)) if abs(se[j] - t['tp_eta'][i][m]) < 0.5]
                c = [x for x in c if x[0] < 0.05]
                jt = t['tp_trk'][i][m]
                if not c or jt < 0 or t['trk_pt'][i][jt] <= 2: continue
                j = min(c)[1]
                p1, p2 = t['trk_mb1_phi'][i][jt], t['trk_mb2_phi'][i][jt]
                if p1 < -900 or p2 < -900: continue
                rows.append((has1, abs(d(sp[j], p1)), abs(d(sp[j], p2)), t['tp_pt'][i][m]))
    r = np.array(rows, dtype=float)
    print('==', fl.split('/')[-2], 'barrel SA phi-associated, N', len(r))
    for lab, m in (('with DT st1 hits', r[:, 0] == 1), ('without DT st1 hits', r[:, 0] == 0)):
        if m.sum() == 0: print(f'  {lab}: 0'); continue
        for s, col in (('MB1', 1), ('MB2', 2)):
            q = np.quantile(r[m, col], [0.68, 0.95, 1.0])
            print(f'  {lab}, N {int(m.sum())}, |dphi(SA, track at {s})|: 68% {q[0]:.4f} 95% {q[1]:.4f} max {q[2]:.4f}; > 0.08: {int((r[m, col] > 0.08).sum())}')
        if (~(r[:, 0] == 1) & m).any():
            for x in r[m]: print(f'    pT {x[3]:.1f} MB1 {x[1]:.4f} MB2 {x[2]:.4f}')
