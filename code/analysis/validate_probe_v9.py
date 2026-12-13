#!/usr/bin/env python3
"""muhlt probe-v9 validation (13 Dec 2026).

Check A: a probe-v9 ntuple run with the bypass at release settings (bypassRelsMin=127 bypassEtaFromZ=0
         bypassOmtfMinStubs=2) must give l1sb_* identical to the stored l1sa_* in every event: same muons, prompt and
         displaced, compared on (kind, tf, hwPt, hwEta, hwPhi, hwQual, charge) as multisets per event, and on
         (pt, eta, phi) exactly.
Check B: the prompt l1sb muons of a probe-v9 ntuple with the default bypass (rels >= 120, barrel stub eta from z) must
         match the r120bz list of the sa-loss bypass study (studies/sa-loss/2026-12-13-v2-bypass/tables/<x>.csv,
         dumped with pt, eta, phi to 4 decimals) on the same events: per event, one-to-one match with equal tf, hwQual,
         pt and eta, phi within TOL (see below). The stored l1sa prompt muons are compared with that table's hlt list
         the same way.
usage: validate_probe_v9.py <probe ntuple, release settings> <probe ntuple, default bypass> <sa-loss table csv>
"""
import sys, csv
from collections import Counter, defaultdict
import numpy as np
import uproot

F = ('kind', 'tf', 'hwpt', 'hweta', 'hwphi', 'qual', 'q')


def lists(fn):
    a = uproot.open(fn)['probe/t'].arrays(library='np')
    return a


def check_a(fn):
    a = lists(fn)
    n_ev, n_ok, n_sa, n_sb, bad = len(a['evt']), 0, 0, 0, []
    for i in range(n_ev):
        ka = Counter(zip(*[a[f'l1sa_{c}'][i] for c in F], a['l1sa_pt'][i], a['l1sa_eta'][i], a['l1sa_phi'][i]))
        kb = Counter(zip(*[a[f'l1sb_{c}'][i] for c in F], a['l1sb_pt'][i], a['l1sb_eta'][i], a['l1sb_phi'][i]))
        n_sa += sum(ka.values()); n_sb += sum(kb.values())
        if ka == kb:
            n_ok += 1
        else:
            bad.append((int(a['run'][i]), int(a['lumi'][i]) if 'lumi' in a else -1, int(a['evt'][i])))
    return (f'Check A ({fn}): {n_ev} events, l1sa muons {n_sa}, l1sb muons {n_sb}; events with identical lists '
            f'{n_ok}/{n_ev}' + (f'; differing events {bad[:10]}' if bad else ''))


TOL = 2e-3  # eta, phi tolerance: the table holds the p4 eta(), phi(), the ntuple phEta(), phPhi() (EMTF++ muons differ
            # in the 4th decimal between the two, seen for the stored list too); pt, tf, hwQual must be equal


def match(ours, theirs):
    """greedy one-to-one match within TOL; returns (n matched, max |deta|, max |dphi|) or None if not all matched"""
    left = list(theirs)
    mde = mdp = 0.
    for o in ours:
        best = None
        for j, t in enumerate(left):
            if o[0] == t[0] and o[1] == t[1] and abs(o[2] - t[2]) < 1e-3:
                de, dp = abs(o[3] - t[3]), abs((o[4] - t[4] + np.pi) % (2 * np.pi) - np.pi)
                if de < TOL and dp < TOL and (best is None or de + dp < best[1]):
                    best = (j, de + dp, de, dp)
        if best is None:
            return None
        mde, mdp = max(mde, best[2]), max(mdp, best[3])
        left.pop(best[0])
    return (len(ours), mde, mdp) if not left else None


def check_b(fn, table):
    a = lists(fn)
    ref = defaultdict(lambda: defaultdict(list))
    events = set()
    for r in csv.DictReader(open(table)):
        k = (int(r['run']), int(r['evt']))
        events.add(k)
        if r['coll'] == 'r120bz' or r['coll'] == 'hlt':
            ref[r['coll']][k].append((int(r['tf']), int(r['hwQual']), float(r['pt']), float(r['eta']), float(r['phi'])))
    out = []
    for pre, coll in (('l1sb', 'r120bz'), ('l1sa', 'hlt')):
        n, n_in, n_ok, nm_ours, nm_ref, bad, mde, mdp = len(a['evt']), 0, 0, 0, 0, [], 0., 0.
        for i in range(n):
            k = (int(a['run'][i]), int(a['evt'][i]))
            if k not in events:
                continue
            n_in += 1
            m = a[f'{pre}_kind'][i] == 0
            ours = list(zip(a[f'{pre}_tf'][i][m].astype(int), a[f'{pre}_qual'][i][m].astype(int), a[f'{pre}_pt'][i][m],
                            a[f'{pre}_eta'][i][m], a[f'{pre}_phi'][i][m]))
            theirs = ref[coll][k]
            nm_ours += len(ours); nm_ref += len(theirs)
            r = match(ours, theirs) if len(ours) == len(theirs) else None
            if r is not None:
                n_ok += 1; mde = max(mde, r[1]); mdp = max(mdp, r[2])
            else:
                bad.append((k, ours, theirs))
        out.append(f'Check B ({fn}): {pre} prompt vs sa-loss table {coll}: {n} ntuple events, {n_in} of them in the table; '
                   f'prompt muons ours {nm_ours}, table {nm_ref}; events with all muons matched one to one (same tf, hwQual, '
                   f'pt, |deta|, |dphi| < {TOL}) {n_ok}/{n_in}; largest |deta| {mde:.4f}, |dphi| {mdp:.4f} among matched')
        for b in bad[:5]:
            out.append(f'  differs {b}')
    return '\n'.join(out)


if __name__ == '__main__':
    txt = check_a(sys.argv[1]) + '\n' + check_b(sys.argv[2], sys.argv[3])
    print(txt)
