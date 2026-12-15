"""Report table from out/groups.csv (repeats) and out/per_event.csv.gz (event-to-event spread). Writes out/table.csv.
Per row and chain: repeat 1, repeat 2, mean (CPU ms per event, 299 events, first left out), and the statistical error of
the mean over events (from repeat 1). Sums are formed event by event for the error.
"""
import csv, gzip, math
from collections import defaultdict
H = '/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/out/'
G = {(r['chain'], r['group']): (float(r['cpu_ms_bs300-r1']), float(r['cpu_ms_bs300-r2'])) for r in csv.DictReader(open(H + 'groups.csv'))}
P = defaultdict(lambda: defaultdict(float))
for r in csv.DictReader(gzip.open(H + 'per_event.csv.gz', 'rt')):
    if r['repeat'] == 'bs300-r1' and r['order'] != '0': P[r['chain'], r['group']][r['order']] += float(r['cpu_ms'])
g = lambda c, *k: [(c, x) for cc, x in G if cc == c and x.split('.')[0] in k]
ROWS = [
    ('muon local reco (7 modules)', g('today', 'b'), g('new', 'b')),
    ('L2', g('today', 'c'), []),
    ('L3 inside-out, private tracking', g('today', 'd'), []),
    ('L3 outside-in', g('today', 'e'), []),
    ('merge, global fit, ID', g('today', 'f'), []),
    ('match global tracks pT>3 to segments', [], g('new', 'c3')),
    ('match global tracks pT>2 to segments (probe setting)', [], g('new', 'c')),
    ('standalone muon (stand-in)', [], g('new', 'd')),
    ('SUM muon reconstruction, new with pT>3', g('today', 'b', 'c', 'd', 'e', 'f'), g('new', 'b', 'c3', 'd')),
    ('SUM muon reconstruction, new with pT>2', g('today', 'b', 'c', 'd', 'e', 'f'), g('new', 'b', 'c', 'd')),
    ('track isolation', g('today', 'g'), []),
    ('SUM with track isolation, new with pT>3, cone sums not timed', g('today', 'b', 'c', 'd', 'e', 'f', 'g'), g('new', 'b', 'c3', 'd')),
    ('SUM with track isolation, new with pT>2, cone sums not timed', g('today', 'b', 'c', 'd', 'e', 'f', 'g'), g('new', 'b', 'c', 'd')),
    ('muon raw to digi (runs, output not used)', g('today', 'a'), []),
    ('also run: tracker local reco', g('today', 'x1'), []),
    ('also run: calorimeter raw to digi and local reco', g('today', 'x2'), []),
    ('also run: layer clusters and PF clustering', g('today', 'x3'), []),
    ('also run: calorimeter isolation', g('today', 'x4'), []),
    ('also run: total', g('today', 'x1', 'x2', 'x3', 'x4'), []),
]
w = csv.writer(open(H + 'table.csv', 'w')); w.writerow(['step'] + [f'{c}_{x}' for c in ('today', 'new') for x in ('r1', 'r2', 'mean', 'stat')])


def cell(keys):
    if not keys: return ['', '', '', '']
    r1, r2 = (sum(G[k][i] for k in keys) for i in (0, 1))
    ev = [sum(P[k][o] for k in keys) for o in P[keys[0]]]; n = len(ev); m = sum(ev) / n
    return [f'{r1:.1f}', f'{r2:.1f}', f'{(r1 + r2) / 2:.1f}', f'{math.sqrt(sum((x - m) ** 2 for x in ev) / (n - 1) / n):.1f}']


for name, a, b in ROWS:
    row = [name] + cell(a) + cell(b); w.writerow(row); print(f'{name:64s}', ' '.join(f'{x:>7s}' for x in row[1:]))
