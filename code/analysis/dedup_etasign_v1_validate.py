#!/usr/bin/env python3
"""Validation of dedup_etasign_v1.py: lists byp (B) and dedup (C), both surfaces, must reproduce sa_choice_v8.py
muons.csv (r1_found, r2_found, r1_ntf, r2_ntf, r1_tf) muon by muon and the per-SA counts (ntrk_in, r1_matched, r2_matched)
summed per event and list. usage: dedup_etasign_v1_validate.py <new data dir> <v8 data dir> [samples...]"""
import sys, os
import pandas as pd
SAMPLES = sys.argv[3:] or ['singlemupt10', 'singlemupt100', 'zmm', 'ttbar', 'bstomumu']
nd, vd = sys.argv[1], sys.argv[2]
bad = 0
for s in SAMPLES:
    N = pd.read_csv(os.path.join(nd, s, 'muons.csv')); V = pd.read_csv(os.path.join(vd, s, 'muons.csv'))
    NS = pd.read_csv(os.path.join(nd, s, 'sas.csv')); VS = pd.read_csv(os.path.join(vd, s, 'sas.csv'))
    for ln in ('byp', 'dedup'):
        for sf in ('me2only', 'fallback'):
            a = N[(N.list == ln) & (N.surf == sf)].set_index(['ievt', 'tp']).sort_index()
            b = V[(V.list == ln) & (V.surf == sf)].set_index(['ievt', 'tp']).sort_index()
            assert a.index.equals(b.index), (s, ln, sf, 'muon index differs')
            for c in ('r1_found', 'r2_found', 'r1_ntf', 'r2_ntf', 'r1_tf'):
                n = int((a[c] != b[c]).sum()); bad += n
                print(f'{s} {ln} {sf} {c}: {len(a)} muons, {n} differences')
            ga = NS[(NS.list == ln) & (NS.surf == sf)].groupby('ievt')[['ntrk_in', 'r1_matched', 'r2_matched']].sum()
            gb = VS[(VS.list == ln) & (VS.surf == sf)].groupby('ievt')[['ntrk_in', 'r1_matched', 'r2_matched']].sum()
            ga, gb = ga.align(gb, fill_value=0)
            n = int((ga != gb).any(axis=1).sum()); bad += n
            print(f'{s} {ln} {sf} SA sums per event: {len(ga)} events, {n} with differences; n SA {len(NS[(NS.list == ln) & (NS.surf == sf)])} vs {len(VS[(VS.list == ln) & (VS.surf == sf)])}')
print('TOTAL differences', bad)
