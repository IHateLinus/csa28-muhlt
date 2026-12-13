#!/usr/bin/env python3
"""muhlt: side-by-side table of the sa_match.py window study for two SA lists (13 Dec 2026, v6).

Reads per_muon.csv of sa_match.py for list A (stored l1sa) and list B (GMT bypass l1sb) of the same sample and ntuple,
and gives per truth |eta| region (barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4, > 2.4), prompt truth muons
(production r < 1 cm, pT > 2):
  N        truth muons
  SA       with a truth-matched SA (step 4 rule, dR < 0.1 at the SA station)
  >1SA     with more than one SA passing the step 4 rule (duplicates)
  in/N5    true track inside the windows, over muons with a truth-matched SA and a truth-matched track (step 5)
  trk mean mean number of tracks (pT > 2) inside the windows; >1 the number of muons with more than one
  nearest  true track nearest inside the windows, over true inside
  5b in/N  true track inside the windows for the SA associated by phi only (step 5b)
usage: sa_match_compare.py <per_muon.csv A> <per_muon.csv B> <label> [<out txt>] [<name of A>] [<name of B>]
"""
import sys, csv
import numpy as np

REG = [('barrel |eta|<0.83', 0, 0.83), ('overlap 0.83-1.24', 0.83, 1.24), ('endcap 1.24-2.4', 1.24, 2.4),
       ('|eta|>2.4', 2.4, 99.)]


def load(fn):
    rows = list(csv.DictReader(open(fn)))
    return {k: np.array([float(r[k]) for r in rows]) for k in ('tp_pt', 'tp_eta', 'tp_r', 't_sa', 'w_true_in', 'w_ntrk',
                                                               'w_true_nearest', 'p_true_in', 't_nsa')}


def stats(R, m):
    n = int(m.sum())
    sa = int((m & (R['t_sa'] >= 0)).sum())
    multi = int((m & (R['t_nsa'] > 1)).sum())
    w = m & ~np.isnan(R['w_true_in'])
    n5, tin = int(w.sum()), int(np.nansum(R['w_true_in'][w]))
    mean = R['w_ntrk'][w].mean() if n5 else np.nan
    gt1 = int((R['w_ntrk'][w] > 1).sum())
    tn = R['w_true_nearest'][w]
    near, nnear = int(np.nansum(tn)), int(np.sum(~np.isnan(tn)))
    p = m & ~np.isnan(R['p_true_in'])
    pin, pn = int(np.nansum(R['p_true_in'][p])), int(p.sum())
    return [f'{n}', f'{sa}', f'{multi}', f'{tin}/{n5}', f'{mean:.2f}' if n5 else '-', f'{gt1}', f'{near}/{nnear}', f'{pin}/{pn}']


def main(fa, fb, label, fout=None, na='stored l1sa', nb='bypass l1sb (rels >= 120, barrel stub eta from z)'):
    A, B = load(fa), load(fb)
    assert len(A['tp_pt']) == len(B['tp_pt']) and np.array_equal(A['tp_pt'], B['tp_pt']), 'not the same truth muons'
    head = ['N', 'SA', '>1SA', 'in/N5', 'trk mean', '>1', 'nearest', '5b in/N']
    out = [f'{label}. Prompt truth muons (r < 1 cm, pT > 2). A = {na}, B = {nb}. Columns: ' + ', '.join(head)]
    w = 18
    out.append(f'{"region":<20}{"list":<5}' + ''.join(f'{h:>{w // 2 + 3}}' for h in head))
    for name, lo, hi in REG:
        for tag, R in (('A', A), ('B', B)):
            ae = np.abs(R['tp_eta'])
            m = (R['tp_r'] < 1.0) & (R['tp_pt'] > 2.0) & (ae >= lo) & (ae < hi)
            out.append(f'{name:<20}{tag:<5}' + ''.join(f'{x:>{w // 2 + 3}}' for x in stats(R, m)))
    txt = '\n'.join(out)
    print(txt)
    if fout:
        open(fout, 'w').write(txt + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:7])
