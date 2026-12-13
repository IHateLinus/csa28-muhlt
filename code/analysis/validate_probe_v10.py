#!/usr/bin/env python3
"""muhlt probe-v10 validation (13 Dec 2026).

Check A: probe-v10 with bypassInterStubDPhiMax=-1 must give l1sb_* identical to probe-v9 (default bypass) on the same
         events: per event multiset of (kind, tf, hwPt, hwEta, hwPhi, hwQual, charge, pt, eta, phi).
Check B: probe-v10 default (interStubDPhiMax = 0.001 rad) prompt l1sb must match the r120bzd1 list of the gmt-dedup study
         (studies/sa-loss/2026-12-13-v3-dedup/tables/dedup-singlemu-500.csv) on the same events, same rule as
         validate_probe_v9.py check B (tf, hwQual, pt equal, eta and phi within TOL).
Check C: duplicates. Pairs of prompt l1sb muons that both pass the sa_match.py step 4 truth rule for the same prompt
         truth muon (pT > 2), by track-finder pair, with -1 and with 0.001. Also the number of SA muons per track finder.
usage: validate_probe_v10.py <v9 ntuple> <v10 ntuple at -1> <v10 ntuple at 0.001> <dedup table csv>
"""
import sys, csv
from collections import Counter, defaultdict
import numpy as np
import uproot
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from validate_probe_v9 import match, TOL

F = ('kind', 'tf', 'hwpt', 'hweta', 'hwphi', 'qual', 'q', 'pt', 'eta', 'phi')


def load(fn):
    return uproot.open(fn)['probe/t'].arrays(library='np')


def check_a(f9, f10):
    a, b = load(f9), load(f10)
    ka = {(int(a['run'][i]), int(a['evt'][i])): i for i in range(len(a['evt']))}
    n, ok, na, nb, bad = 0, 0, 0, 0, []
    for j in range(len(b['evt'])):
        k = (int(b['run'][j]), int(b['evt'][j]))
        if k not in ka:
            continue
        i = ka[k]; n += 1
        A = Counter(zip(*[a[f'l1sb_{c}'][i] for c in F])); B = Counter(zip(*[b[f'l1sb_{c}'][j] for c in F]))
        na += sum(A.values()); nb += sum(B.values())
        ok += A == B
        if A != B:
            bad.append(k)
    return f'Check A: v9 {f9} vs v10 at -1 {f10}: {n} common events, l1sb muons {na} vs {nb}, identical events {ok}/{n} {bad[:10]}'


def check_b(fn, table, coll='r120bzd1'):
    a = load(fn)
    ref, events = defaultdict(list), set()
    for r in csv.DictReader(open(table)):
        k = (int(r['run']), int(r['evt'])); events.add(k)
        if r['coll'] == coll:
            ref[k].append((int(r['tf']), int(r['hwQual']), float(r['pt']), float(r['eta']), float(r['phi'])))
    n, ok, no, nr, bad = 0, 0, 0, 0, []
    for i in range(len(a['evt'])):
        k = (int(a['run'][i]), int(a['evt'][i]))
        if k not in events:
            continue
        n += 1
        m = a['l1sb_kind'][i] == 0
        ours = list(zip(a['l1sb_tf'][i][m].astype(int), a['l1sb_qual'][i][m].astype(int), a['l1sb_pt'][i][m],
                        a['l1sb_eta'][i][m], a['l1sb_phi'][i][m]))
        no += len(ours); nr += len(ref[k])
        r = match(ours, ref[k]) if len(ours) == len(ref[k]) else None
        ok += r is not None
        if r is None:
            bad.append((k, ours, ref[k]))
    out = [f'Check B: v10 default {fn} prompt l1sb vs table {coll}: {n} events in the table, prompt muons ours {no}, '
           f'table {nr}; events with all muons matched one to one (tf, hwQual, pt equal, |deta|, |dphi| < {TOL}) {ok}/{n}']
    out += [f'  differs {b}' for b in bad[:5]]
    return '\n'.join(out)


REF_OF_TF = {0: ['dt1'], 1: ['dt1', 'dt2', 'csc1', 'csc2'], 2: ['dt1', 'dt2', 'csc1', 'csc2'], 3: ['csc2'], 4: ['csc2']}
TFN = {0: 'KMTF', 1: 'OMTF', 2: 'OMTF', 3: 'EMTF', 4: 'EMTF'}


def check_c(fn, tag):
    """truth muons (prompt, pT > 2) with SA muons of two track finders both passing the sa_match.py step 4 truth rule
    (dR(SA, truth at the SA station) < 0.1, deta against the truth eta at the vertex; KMTF at DT st1, or DT st2 when the
    muon has no DT st1 position)"""
    a = load(fn)
    ntf, pairs, nmu = Counter(), Counter(), 0
    for i in range(len(a['evt'])):
        m = a['l1sb_kind'][i] == 0
        tf, eta, phi = a['l1sb_tf'][i][m], a['l1sb_eta'][i][m], a['l1sb_phi'][i][m]
        ntf.update(TFN[int(t)] for t in tf)
        for t in range(len(a['tp_pt'][i])):
            if a['tp_pt'][i][t] <= 2 or np.hypot(a['tp_vx'][i][t], a['tp_vy'][i][t]) >= 1:
                continue
            nmu += 1
            got = []
            for j in range(len(tf)):
                st = REF_OF_TF[int(tf[j])]
                if st == ['dt1'] and a['tp_dt1_eta'][i][t] < -900:
                    st = ['dt2']
                d = [np.hypot(eta[j] - a['tp_eta'][i][t], (phi[j] - a[f'tp_{s}_phi'][i][t] + np.pi) % (2 * np.pi) - np.pi)
                     for s in st if a[f'tp_{s}_eta'][i][t] > -900]
                if d and min(d) < 0.1:
                    got.append(TFN[int(tf[j])])
            for x in range(len(got)):
                for y in range(x + 1, len(got)):
                    pairs['-'.join(sorted((got[x], got[y])))] += 1
    return (f'Check C ({tag}, {fn}): {len(a["evt"])} events, prompt l1sb per track finder {dict(sorted(ntf.items()))}; '
            f'prompt truth muons pT > 2: {nmu}; pairs of SA muons on the same truth muon by track finders: {dict(sorted(pairs.items()))}')


if __name__ == '__main__':
    f9, fm1, fd1, table = sys.argv[1:5]
    print('\n'.join([check_a(f9, fm1), check_b(fd1, table), check_c(fm1, 'interStubDPhiMax -1'),
                     check_c(fd1, 'interStubDPhiMax 0.001')]))
