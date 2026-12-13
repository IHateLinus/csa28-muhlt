# clamp-test: the per-bin table counted per truth muon (nearest associated SA per truth muon), beside the per-SA table of
# compare_clamp.py (section 4, which counts every associated SA, so a truth muon with two barrel SA counts twice).
# Reads matched_sa.csv only (written by compare_clamp.py; one row per SA associated by phi). Bins [lo, hi) in truth |eta|.
# usage: python3 per_truth_table.py <dir>   -> <dir>/per_truth_table.txt
import sys, os, csv
import numpy as np
D = sys.argv[1]
EB = [0.0, 0.8, 0.9, 1.0, 1.3, 99.]
EL = ['0-0.8', '0.8-0.9', '0.9-1.0', '1.0-1.3', '>=1.3']
rows = list(csv.DictReader(open(os.path.join(D, 'matched_sa.csv'))))
out = open(os.path.join(D, 'per_truth_table.txt'), 'w')
def P(s=''):
    print(s); out.write(s + '\n')
P('Per truth muon (nearest associated SA in phi), columns N, opposite sign, |deta| < 0.5, |hwEta| >= 1180, median |deta|')
P('and per SA (every associated SA, as compare_clamp.txt section 4), N and the number of truth muons with more than one SA')
for v in ['released', 'clamped']:
    best, nper = {}, {}
    for r in rows:
        if r['variant'] != v:
            continue
        k = (r['run'], r['lumi'], r['evt'], r['tp_idx'])
        nper[k] = nper.get(k, 0) + 1
        if k not in best or float(r['dphi']) < float(best[k]['dphi']):
            best[k] = r
    P('%s: SA rows %d, truth muons %d' % (v, sum(nper.values()), len(best)))
    for b in range(len(EB) - 1):
        sel = [r for r in best.values() if EB[b] <= abs(float(r['tp_eta'])) < EB[b + 1]]
        a = np.array([(float(r['sa_eta']), float(r['tp_eta']), int(r['sa_hweta'])) for r in sel]).reshape(-1, 3)
        nsa = sum(nper[k] for k, r in best.items() if EB[b] <= abs(float(r['tp_eta'])) < EB[b + 1])
        nmulti = sum(1 for k, r in best.items() if EB[b] <= abs(float(r['tp_eta'])) < EB[b + 1] and nper[k] > 1)
        med = np.median(np.abs(a[:, 0] - a[:, 1])) if len(a) else float('nan')
        P('  %-8s per truth: %4d %4d %4d %3d %7.3f   per SA: %4d, truth muons with >1 SA: %d' % (
            EL[b], len(a), int((a[:, 0] * a[:, 1] < 0).sum()), int((np.abs(a[:, 0] - a[:, 1]) < 0.5).sum()),
            int((np.abs(a[:, 2]) >= 1180).sum()), med, nsa, nmulti))
out.close()
