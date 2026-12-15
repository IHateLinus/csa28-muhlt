#!/usr/bin/env python3
"""l1-fix-misses (muhlt, 14 Dec 2026). Select the truth muons to look at event by event. NOT CHECKED.

Request. A. Yagil, 14 Dec 2026 about 17:30 PT, "yes to look at the events missed".
Input. studies/io-seed/2026-12-14-l1-fix-signal-samples/out/truth.csv.gz (per truth muon, released and fixed L1 found flags)
       and its files_used.txt (file index -> ntuple path; ntuple name = RAW file id).
Groups.
  lost   : rel_found == 1 and fix_found == 0 (any sample, any region; signal truth muons as that study).
  miss2st: BsToMuMu, prompt, truth |eta| < 0.83, 3 < pT <= 5, nst_dt >= 2, fix_found == 0.
Writes out/selected.csv (one row per muon with the RAW file id) and prints the per-file counts.
usage: select_muons.py <signal-samples out dir> <outdir>
"""
import sys, os
import pandas as pd

src, outdir = sys.argv[1], sys.argv[2]
t = pd.read_csv(os.path.join(src, 'truth.csv.gz'))
files = {}
per_sample = {}
# build.py (line 108) numbers the files globally, in files_used.txt order (enumerate over all lines)
for i, line in enumerate(l for l in open(os.path.join(src, 'files_used.txt')) if l.strip()):
    s, p = line.split()
    files[i] = (s, p)
    per_sample[s] = per_sample.get(s, 0) + 1
bad = [(s, f) for s, f in zip(t['sample'], t['file']) if files[f][0] != s]
assert not bad, 'file index does not match sample: %s' % bad[:3]
t['ntuple'] = [files[f][1] for f in t['file']]
t['rawid'] = [os.path.basename(p).replace('.root', '') for p in t['ntuple']]

lost = t[(t.rel_found == 1) & (t.fix_found == 0)].copy()
lost['group'] = 'lost'
m = t[(t['sample'] == 'BsToMuMu') & (t.prompt == 1) & (t.eta.abs() < 0.83) & (t.pt > 3) & (t.pt <= 5)
      & (t.nst_dt >= 2) & (t.fix_found == 0)].copy()
m['group'] = 'miss2st'
sel = pd.concat([lost, m])
sel['region'] = pd.cut(sel.eta.abs(), [0, 0.83, 1.24, 2.4, 99], labels=['barrel', 'overlap', 'endcap', 'fwd'], right=False)
cols = ['group', 'sample', 'file', 'rawid', 'ie', 'evt', 'itp', 'pt', 'eta', 'phi', 'q', 'prompt', 'rprod', 'region', 'nst_dt',
        'nst_csc', 'dtseg_st', 'nl1trk', 'rel_found', 'rel_mindr', 'rel_l1pt', 'rel_l1nst', 'rel_l1tp', 'fix_mindr', 'fix_nown',
        'fix_owndr']
sel[cols].to_csv(os.path.join(outdir, 'selected.csv'), index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 200)
print(sel[cols].to_string())
print(sel.groupby(['group', 'sample', 'rawid']).size())
print('file index per sample:', per_sample)
