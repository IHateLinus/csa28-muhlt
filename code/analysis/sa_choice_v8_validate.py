#!/usr/bin/env python3
"""muhlt sa-match v8-choice validation (13 Dec 2026): the v8 tables (sa_choice_v8.py, surface me2only) must reproduce,
truth muon by truth muon, the per_muon.csv of sa_match.py in studies/sa-match/2026-12-13-v6 (rel), v6-bypass (byp) and
v7-bypass-dedup (dedup): SA found by the truth rule, number of SA passing it, true track inside (step 5), tracks inside,
and true track inside for the phi-only association (step 5b).
usage: sa_choice_v8_validate.py <v8 data dir>"""
import sys, os
import numpy as np
import pandas as pd

REPO = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match')
OLD = {'rel': '2026-12-13-v6', 'byp': '2026-12-13-v6-bypass', 'dedup': '2026-12-13-v7-bypass-dedup'}
bad = 0
for s in ['singlemupt10', 'singlemupt100', 'zmm', 'ttbar', 'bstomumu']:
    M = pd.read_csv(os.path.join(sys.argv[1], s, 'muons.csv'))
    for ln, d in OLD.items():
        o = pd.read_csv(os.path.join(REPO, d, s, 'per_muon.csv'))
        n = M[(M.list == ln) & (M.surf == 'me2only')].reset_index(drop=True)
        assert len(o) == len(n), (s, ln, len(o), len(n))
        res = {}
        res['tp_pt'] = int(np.sum(~np.isclose(o.tp_pt.values, n.tp_pt.values)))
        res['has SA'] = int(np.sum((o.t_sa >= 0).values != (n.r1_tf >= 0).values))
        res['n SA rule'] = int(np.sum(o.t_nsa.values != n.r1_n.values))
        w = ~o.w_true_in.isna()
        res['step5 rows'] = int(w.sum())
        res['true inside'] = int(np.sum(o.w_true_in[w].values != n.r1_found[w].values))
        res['tracks inside'] = int(np.sum(o.w_ntrk[w].values != n.r1_ntrk[w].values))
        p = ~o.p_true_in.isna()
        res['step5b rows'] = int(p.sum())
        res['5b inside'] = int(np.sum(o.p_true_in[p].values != n.pa_found[p].values))
        nb = sum(v for k, v in res.items() if 'rows' not in k)
        bad += nb
        print(f'{s:14s} {ln:6s} rows {len(o)}: ' + ', '.join(f'{k} {v}' for k, v in res.items()) + ('  OK' if nb == 0 else '  DIFFER'))
print('ALL IDENTICAL' if bad == 0 else f'{bad} differences')
