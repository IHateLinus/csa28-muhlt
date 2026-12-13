# gmt-dedup: option off must reproduce the existing sa-loss r120bz output exactly.
# Compares, event by event and in collection order, all columns of the SA dump (pt, eta, phi, tf, q, hwQual, nstub,
# stub_layers, nbarrelstub) of the existing r120bz (sa-loss tables-bypass) with the new r120bz (no new parameters) and r120bzoff.
# usage: python3 equal_check.py <old sa-loss csv> <new dedup csv>
import sys, pandas as pd
old = pd.read_csv(sys.argv[1], dtype=str); new = pd.read_csv(sys.argv[2], dtype=str)
cols = ['run', 'lumi', 'evt', 'pt', 'eta', 'phi', 'tf', 'q', 'hwQual', 'nstub', 'stub_layers', 'nbarrelstub']
evo = old[old.coll == '_event_'][['run', 'lumi', 'evt']].values.tolist(); evn = new[new.coll == '_event_'][['run', 'lumi', 'evt']].values.tolist()
print('events old', len(evo), 'new', len(evn), 'same event list and order:', evo == evn)
A = old[old.coll == 'r120bz'][cols].fillna('').values.tolist()
for c in ['r120bz', 'r120bzoff']:
    B = new[new.coll == c][cols].fillna('').values.tolist()
    nd = sum(1 for x, y in zip(A, B) if x != y)
    print(f'existing r120bz vs new {c}: rows {len(A)} vs {len(B)}, differing rows {nd + abs(len(A) - len(B))}, identical: {A == B}')
