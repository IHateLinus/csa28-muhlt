#!/usr/bin/env python3
"""Question B: is the same pileup interaction mixed into several events? (14 Dec 2026)

Request: A. Yagil 14 Dec 2026 about 15:08 PT, "do all as suggested" (two small questions, this is the second).
Method. All general tracks with pT > 2 GeV of all events of all input files are compared pairwise. Two tracks in two
different events are called identical when
  |ln(pT1/pT2)| < 0.001 (pT within 0.1%), |deta| < 0.001, |dphi| < 0.001 (with 2 pi wrap), same charge,
  and |dz1 - dz2| < DZ_TOL (cm). DZ_TOL is a choice (default 0.01 cm). Pairs are also kept without the dz test.
Pairs of tracks are found with a k-d tree (Chebyshev metric) in the scaled space (eta, phi, ln pT) / 0.001.
Accidental matches are estimated by the same search with the phi of the second copy shifted by +0.5 rad (control).
Within one event, pairs of identical tracks are counted separately (track duplicates of the reconstruction).
usage: pileup_reuse.py <outdir> <label>=<file> ...
Outputs (out/): tracks_<tag>.csv is not written (size); pairs.csv one row per identical track pair (with or without dz),
event_pairs.csv one row per event pair sharing >= 1 identical track, track_dup.csv one row per track pT>2 with the
number of other events holding an identical track (minbias, signal, any).
"""
import sys, os
import numpy as np, uproot, pandas as pd
from scipy.spatial import cKDTree

TOL = 0.001
DZ_TOL = 0.02  # A. Yagil 14 Dec ~15:30 PT: "6. 0.02"
SHIFT = 0.5


def load(args):
    rows = []
    for x in args:
        lab, f = x.split('=', 1)
        a = uproot.open(f)['probe/t'].arrays(['run', 'lumi', 'evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_dz'], library='np')
        for ie in range(len(a['evt'])):
            pt = a['trk_pt'][ie]; k = np.flatnonzero(pt > 2)
            rows.append(pd.DataFrame({'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'run': int(a['run'][ie]),
                                      'lumi': int(a['lumi'][ie]), 'evt': int(a['evt'][ie]), 'trk': k, 'pt': pt[k],
                                      'eta': a['trk_eta'][ie][k], 'phi': a['trk_phi'][ie][k], 'q': a['trk_q'][ie][k],
                                      'dz': a['trk_dz'][ie][k]}))
        print(f'{lab} {os.path.basename(f)}: {len(a["evt"])} events', flush=True)
    T = pd.concat(rows, ignore_index=True)
    T['gev'] = T.groupby(['file', 'ev']).ngroup()   # global event id
    T['minbias'] = T['sample'].eq('MinBias')
    return T


def coords(T, shift=0.0):
    phi = np.mod(T.phi.values + shift + np.pi, 2 * np.pi) - np.pi
    return np.column_stack([T.eta.values / TOL, phi / TOL, np.log(T.pt.values) / TOL]), phi


def find_pairs(T, shift=0.0):
    """Index pairs (i, j), i < j, within TOL in eta, phi (wrapped) and ln pT. shift != 0: pairs between T and T with phi+shift."""
    X, phi = coords(T)
    n = len(T)
    # phi wrap: copies of tracks near +-pi shifted by 2 pi
    near = np.flatnonzero(np.abs(phi) > np.pi - 2 * TOL)
    Xw = X[near].copy(); Xw[:, 1] -= np.sign(phi[near]) * 2 * np.pi / TOL
    if shift == 0.0:
        XA = np.vstack([X, Xw]); idx = np.concatenate([np.arange(n), near])
        P = cKDTree(XA).query_pairs(r=1.0, p=np.inf, output_type='ndarray')
        i, j = idx[P[:, 0]], idx[P[:, 1]]
    else:
        Y, phiy = coords(T, shift)
        neary = np.flatnonzero(np.abs(phiy) > np.pi - 2 * TOL)
        Yw = Y[neary].copy(); Yw[:, 1] -= np.sign(phiy[neary]) * 2 * np.pi / TOL
        YA = np.vstack([Y, Yw]); idy = np.concatenate([np.arange(n), neary])
        S = cKDTree(X).sparse_distance_matrix(cKDTree(YA), 1.0, p=np.inf, output_type='ndarray')
        i, j = S['i'], idy[S['j']]
    keep = i != j
    i, j = np.minimum(i[keep], j[keep]), np.maximum(i[keep], j[keep])
    u = np.unique(np.column_stack([i, j]), axis=0)
    return u[:, 0], u[:, 1]


def kind(T, i, j):
    s1, s2 = T['sample'].values[i], T['sample'].values[j]
    f1, f2 = T.file.values[i], T.file.values[j]
    e1, e2 = T.gev.values[i], T.gev.values[j]
    k = np.where(e1 == e2, 'same_event', np.where(f1 == f2, 'same_file', np.where(s1 == s2, 'same_sample_other_file',
                 'other_sample')))
    mb = np.where((s1 == 'MinBias') & (s2 == 'MinBias'), 'MinBias-MinBias',
                  np.where((s1 == 'MinBias') | (s2 == 'MinBias'), 'MinBias-signal', 'signal-signal'))
    return k, mb


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    T = load(sys.argv[2:])
    print(f'tracks pT>2: {len(T)}, events: {T.gev.nunique()}', flush=True)
    # event identity check
    E = T.drop_duplicates('gev')[['sample', 'file', 'ev', 'run', 'lumi', 'evt', 'gev']]
    E.to_csv(f'{out}/events.csv', index=False)
    rep = open(f'{out}/pileup_reuse_summary.txt', 'w')
    def P(*x):
        print(*x, flush=True); print(*x, file=rep)
    dupid = E.duplicated(['run', 'lumi', 'evt'], keep=False)
    P(f'events {len(E)}; events whose (run, lumi, evt) appears twice: {int(dupid.sum())}')

    res = {}
    for tag, sh in (('nominal', 0.0), ('control_phi_shift', SHIFT)):
        i, j = find_pairs(T, sh)
        q = T.q.values[i] == T.q.values[j]
        ddz = np.abs(T.dz.values[i] - T.dz.values[j])
        k, mb = kind(T, i, j)
        D = pd.DataFrame({'i': i, 'j': j, 'kind': k, 'samples': mb, 'same_q': q, 'ddz': ddz,
                          'gev1': T.gev.values[i], 'gev2': T.gev.values[j],
                          'rel_dpt': np.abs(np.log(T.pt.values[i] / T.pt.values[j])),
                          'deta': np.abs(T.eta.values[i] - T.eta.values[j]), 'pt1': T.pt.values[i], 'eta1': T.eta.values[i],
                          'dz1': T.dz.values[i], 'dz2': T.dz.values[j]})
        D['ident'] = D.same_q & (D.ddz < DZ_TOL)
        res[tag] = D
        if tag == 'nominal':
            D.to_csv(f'{out}/pairs.csv', index=False, float_format='%.6g')
        P(f'\n[{tag}] track pairs within (eta, phi, pT) tolerance, by kind: all / same charge / same charge and |ddz| < {DZ_TOL} cm')
        P(D.groupby(['samples', 'kind']).agg(pairs=('i', 'size'), same_q=('same_q', 'sum'), identical=('ident', 'sum')).to_string())

    D = res['nominal']
    # dz difference distribution for same-charge cross-event pairs (to judge DZ_TOL)
    X = D[D.same_q & (D.kind != 'same_event')]
    P('\nSame-charge cross-event pairs: |ddz| quantiles (cm):')
    P(X.ddz.quantile([.1, .25, .5, .75, .9, .95, .99]).round(5).to_string())
    for t in (0.001, 0.005, 0.01, 0.05, 0.1, 1.0):
        P(f'  |ddz| < {t}: {int((X.ddz < t).sum())} of {len(X)}')
    C = res['control_phi_shift']; Xc = C[C.same_q & (C.kind != 'same_event')]
    P(f'Control (phi shifted {SHIFT}): same-charge cross-event pairs {len(Xc)}, of them |ddz| < {DZ_TOL}: {int((Xc.ddz < DZ_TOL).sum())}')

    # event pairs
    I = D[D.ident & (D.kind != 'same_event')]
    EP = I.groupby(['gev1', 'gev2']).agg(shared=('i', 'size'), kind=('kind', 'first'), samples=('samples', 'first'),
                                         dz_list=('dz1', lambda v: ' '.join(f'{x:.3f}' for x in sorted(v)))).reset_index()
    # number of distinct shared vertices: cluster dz of shared tracks with a 0.1 cm gap
    def nclu(s):
        v = np.array(sorted(float(x) for x in s.split()))
        return int(1 + (np.diff(v) > 0.1).sum()) if len(v) else 0
    EP['shared_vertices'] = EP.dz_list.map(nclu)
    ev_s = E.set_index('gev')['sample']
    EP['sample1'] = EP.gev1.map(ev_s); EP['sample2'] = EP.gev2.map(ev_s)
    EP.to_csv(f'{out}/event_pairs.csv', index=False)
    nev = E.groupby('sample').size()
    nf = E.groupby('file').size()
    P('\nEvents per sample:'); P(nev.to_string())
    # possible pairs per category
    def possible(samples, kind_):
        if samples == 'MinBias-MinBias':
            fs = E[E['sample'] == 'MinBias'].groupby('file').size().values
            within = int((fs * (fs - 1) // 2).sum()); tot = int(fs.sum() * (fs.sum() - 1) // 2)
            return within if kind_ == 'same_file' else tot - within
        if samples == 'signal-signal':
            fs = E[E['sample'] != 'MinBias'].groupby('file').size().values
            within = int((fs * (fs - 1) // 2).sum()); tot = int(fs.sum() * (fs.sum() - 1) // 2)
            return within if kind_ == 'same_file' else tot - within
        a = int((E['sample'] == 'MinBias').sum()); b = int((E['sample'] != 'MinBias').sum())
        return a * b
    P('\nEvent pairs sharing >= N identical tracks (pT > 2, same charge, |ddz| < %.3g cm)' % DZ_TOL)
    rows = []
    for smp in ('MinBias-MinBias', 'signal-signal', 'MinBias-signal'):
        for kk in (('same_file',), ('same_sample_other_file', 'other_sample')):
            if smp == 'MinBias-signal' and kk == ('same_file',):
                continue
            sel = EP[(EP.samples == smp) & EP.kind.isin(kk)]
            tot = possible(smp, kk[0])
            r = {'samples': smp, 'files': 'same file' if kk == ('same_file',) else 'different files', 'event_pairs': tot}
            for N in (1, 2, 3, 5, 10, 20):
                r[f'ge{N}'] = int((sel.shared >= N).sum())
            r['ge1_frac'] = r['ge1'] / tot if tot else np.nan
            r['mean_shared_vertices_if_ge1'] = sel.shared_vertices.mean() if len(sel) else np.nan
            r['max_shared'] = int(sel.shared.max()) if len(sel) else 0
            rows.append(r)
    R = pd.DataFrame(rows); R.to_csv(f'{out}/event_pairs_ge_N.csv', index=False, float_format='%.5g')
    P(R.to_string(index=False))

    # per-track duplication
    for c in ('mb', 'sig', 'any'):
        T[f'n_other_ev_{c}'] = 0
    for a_, b_ in ((I.i.values, I.j.values), (I.j.values, I.i.values)):
        other_mb = T['minbias'].values[b_]
        for c, m in (('mb', other_mb), ('sig', ~other_mb), ('any', np.ones(len(b_), bool))):
            # count distinct other events per track
            df = pd.DataFrame({'t': a_[m], 'g': T.gev.values[b_][m]}).drop_duplicates()
            cnt = df.groupby('t').size()
            T.loc[cnt.index, f'n_other_ev_{c}'] = T.loc[cnt.index, f'n_other_ev_{c}'].values + cnt.values
    # (a track can be matched from both sides only once per pair, so the sum over the two orientations is exact)
    T['n_same_event_twins'] = 0
    S = D[D.ident & (D.kind == 'same_event')]
    for col in ('i', 'j'):
        c = S[col].value_counts(); T.loc[c.index, 'n_same_event_twins'] += c.values
    T[['sample', 'file', 'ev', 'evt', 'trk', 'pt', 'eta', 'phi', 'q', 'dz', 'n_other_ev_mb', 'n_other_ev_sig', 'n_other_ev_any',
       'n_same_event_twins']].to_csv(f'{out}/track_dup.csv', index=False, float_format='%.6g')
    P('\nFraction of tracks (pT > 2) with an identical track in at least one other event')
    rows = []
    for smp, g in T.groupby('sample'):
        n = len(g)
        rows.append({'sample': smp, 'events': int(nev[smp]), 'tracks': n,
                     'dup_in_MinBias_event': int((g.n_other_ev_mb > 0).sum()),
                     'dup_in_signal_event': int((g.n_other_ev_sig > 0).sum()),
                     'dup_anywhere': int((g.n_other_ev_any > 0).sum()),
                     'frac_anywhere': (g.n_other_ev_any > 0).mean(),
                     'same_event_twins': int((g.n_same_event_twins > 0).sum())})
    F = pd.DataFrame(rows); F.to_csv(f'{out}/track_dup_fraction.csv', index=False, float_format='%.5g')
    P(F.to_string(index=False))
    rep.close()
    print('RUN END ok')


if __name__ == '__main__':
    main()
