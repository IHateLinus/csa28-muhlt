#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Consistency of the parsed TPS log with the emulator output. NOT CHECKED.
Per event and collection: premuons with valid = 1 in _tracks.csv == premuons entering cleanAll (_clean.csv), and
kept in cleanAll == tracker muons in the output (rerun a, b in _tkmu.csv; the sort keeps at most 12, TPS.cc line 91),
and every kept premuon (hw pt, eta, phi) is in the output.
usage: check_parse.py <outdir>
"""
import sys
import pandas as pd

out = sys.argv[1]
bad = 0
for j in ['lost', 'miss']:
    tr = pd.read_csv(f'{out}/{j}/{j}_tracks.csv'); cl = pd.read_csv(f'{out}/{j}/{j}_clean.csv'); tk = pd.read_csv(f'{out}/{j}/{j}_tkmu.csv')
    for (evt, coll), g in tr.groupby(['evt', 'coll']):
        nv = int((g.premu_valid == 1).sum())
        c = cl[(cl.evt == evt) & (cl.coll == coll)]
        nk = int((c.decision == 'kept').sum())
        t = tk[(tk.evt == evt) & (tk.coll == {'rel': 'a', 'fix': 'b'}[coll])]
        kept = set(zip(c[c.decision == 'kept'].hwpt, c[c.decision == 'kept'].hweta, c[c.decision == 'kept'].hwphi))
        outs = set(zip(t.hwPt, t.hwEta, t.hwPhi))
        ok = nv == len(c) and min(nk, 12) == len(t) and (outs <= kept)
        bad += int(not ok)
        print(f'{j} evt {evt} {coll}: valid premuons {nv}, in cleanAll {len(c)}, kept {nk}, output tk muons {len(t)}, '
              f'output subset of kept {outs <= kept} -> {"OK" if ok else "MISMATCH"}')
print('mismatches', bad)
