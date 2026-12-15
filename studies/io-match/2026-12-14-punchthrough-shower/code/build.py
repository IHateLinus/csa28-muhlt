#!/usr/bin/env python3
"""Per-candidate table of muon-chamber rechit counts near the track, for the punch-through study (14 Dec 2026).

Question (A. Yagil 14 Dec 2026): "the main BG for these are punch through pions", "these BGs will have a 'shower' of hits
not just a segment..", "so we may use these." Low pT now 3-10 GeV (16:31 PT), L1 tracker muon cone dR < 0.025 (16:24 PT).

Candidate  general track with pT >= 2 GeV (2-3 GeV kept as underflow), |eta| < 2.4, within dR < 0.025 of an L1 tracker
           muon of the fixed-L1 collection (l1tkfix_*) at the origin. The seed is the nearest l1tkfix object.
Station    DT MB1-4 or CSC ME1-4 crossed by the track (has an io_ch row). It passes when a segment passes the provisional
           cuts (overlap.cuts(); track pT < 15: flat 99.5% |dx| and |dy| of y-conditions-v2), same code path as seeded_io.
Selected   candidate with >= 2 passing stations (the inside-out selection).
Rechits    per station, the sum over all io_ch rows of that station for that track (ME1/1a and ME1/1b rows, and neighbouring
           chambers the track crosses, are summed): nrh5, nrh10, nrh20 (|x_hit - x_track| < 5/10/20 cm, local x; DT phi
           superlayers only), nrhz10 (DT theta superlayer, |dy| < 10 cm; -1 for CSC rows, taken as missing), nrh (whole chamber).
Truth      trk_tp >= 0 (track of a muon of the main interaction, the only muons stored in tp_):
             prompt (tp_pt > 2, |tp_eta| < 2.4, production radius < 1 cm, tp_trk == the track) -> 'real'
             otherwise -> 'dif_main' (muon of the main interaction, not prompt: decay in flight in the tracker volume)
           trk_tp < 0: pdg of the truth particle of the seed's L1 track (l1tkfix_tp_pdg, covers pileup too):
             |pdg| 13 -> 'mu_other' (decay in flight, or a pileup muon), 211/321/2212 -> 'hadron', 0 -> 'notruth',
             anything else -> 'other'. FIXME: the general track itself has no truth pdg in the ntuple; the seed's L1
             track truth is a proxy (check of the proxy: l1tkfix_tp vs trk_tp, written to the log).
usage: build.py <outdir> <label>=<file> ...
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(R, 'studies/io-match/2026-12-14-seeded-io/code'))
import seeded_io as sio  # noqa: E402  (imports y_conditions, overlap, compare_ab_v1 unchanged)
v1, ov, cab = sio.v1, sio.ov, sio.cab
A_DR = 0.025          # A. Yagil 14 Dec ~16:24 PT "Dr<0.025 cone."
PTLO = 2.0            # 2-3 GeV kept as underflow of the 3-10 GeV low-pT region (16:31 PT)
SN = {(1, 1): 'MB1', (1, 2): 'MB2', (1, 3): 'MB3', (1, 4): 'MB4', (2, 1): 'ME1', (2, 2): 'ME2', (2, 3): 'ME3', (2, 4): 'ME4'}
HAD = (211, 321, 2212)


def flat(x, t=np.float64):
    return np.asarray(ak.flatten(x)).astype(t)


def one(lab, f, hi, lo):
    s, _, _ = v1.load(lab, f)
    C = np.array([(hi if p > 15 else lo)[(d, t)] for d, t, p in zip(s.det, s.st, s.trk_pt)])
    s['ok'] = (s.dx < C[:, 0]) & ((~s.measy) | (s.dy < C[:, 1]))
    key = ['ev', 'trk', 'det', 'st']
    npass = s[s.ok][key].drop_duplicates().groupby(['ev', 'trk']).size().to_dict()
    passed = set(map(tuple, s[s.ok][key].drop_duplicates().values))
    nseg = s.groupby(key).size().to_dict()

    br = ['evt', 'trk_pt', 'trk_eta', 'trk_phi', 'trk_tp', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy', 'tp_trk', 'tp_motherId',
          'l1tkfix_eta', 'l1tkfix_phi', 'l1tkfix_pt', 'l1tkfix_nst', 'l1tkfix_tp', 'l1tkfix_tp_pdg',
          'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_ch_ring', 'io_ch_nrh', 'io_ch_nrh5', 'io_ch_nrh10', 'io_ch_nrh20',
          'io_ch_nrhz10']
    a = uproot.open(f)['probe/t'].arrays(br)
    nev = len(a)
    # chamber rows -> per (ev, trk, det, st) sums
    nch = np.asarray(ak.num(a.io_ch_trk))
    ch = pd.DataFrame({'ev': np.repeat(np.arange(nev), nch), 'trk': flat(a.io_ch_trk, np.int64),
                       'det': flat(a.io_ch_det, np.int64), 'st': flat(a.io_ch_st, np.int64),
                       'nrh': flat(a.io_ch_nrh, np.int64), 'n5': flat(a.io_ch_nrh5, np.int64),
                       'n10': flat(a.io_ch_nrh10, np.int64), 'n20': flat(a.io_ch_nrh20, np.int64),
                       'nz10': flat(a.io_ch_nrhz10, np.int64)})
    ch = ch[(ch.det == 1) | (ch.det == 2)]
    bad = int((ch[['nrh', 'n5', 'n10', 'n20']] < 0).any(axis=1).sum())
    if bad:
        print(f'WARNING {lab} {os.path.basename(f)}: {bad} DT/CSC chamber rows with a -1 rechit count (missing '
              f'collection); taken as 0. FIXME', flush=True)
    for c in ('nrh', 'n5', 'n10', 'n20'):
        ch[c] = ch[c].clip(lower=0)
    ch['nz10'] = np.where(ch.det == 1, ch.nz10.clip(lower=0), 0)
    ch['nrows'] = 1
    stsum = ch.groupby(key)[['nrh', 'n5', 'n10', 'n20', 'nz10', 'nrows']].sum()
    stsum = {k: v for k, v in zip(stsum.index, stsum.values)}

    rows = []
    nproxy = {'same': 0, 'diff': 0, 'l1_none': 0}
    for ie in range(nev):
        e = a[ie]; evt = int(e.evt)
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta); tphi = np.asarray(e.trk_phi); ttp = np.asarray(e.trk_tp)
        le, lp = np.asarray(e.l1tkfix_eta), np.asarray(e.l1tkfix_phi)
        if len(le) == 0 or len(tpt) == 0:
            continue
        dr = np.hypot(teta[None, :] - le[:, None], cab.dphi(tphi[None, :], lp[:, None]))
        near = dr.argmin(axis=0); drmin = dr.min(axis=0)
        cand = (drmin < A_DR) & (tpt >= PTLO) & (np.abs(teta) < 2.4)
        tpp, tpe = np.asarray(e.tp_pt), np.asarray(e.tp_eta)
        tpr = np.hypot(np.asarray(e.tp_vx), np.asarray(e.tp_vy)); tptrk = np.asarray(e.tp_trk); tpm = np.asarray(e.tp_motherId)
        for k in np.where(cand)[0]:
            k = int(k); j = int(near[k]); tp = int(ttp[k])
            pdg = int(e.l1tkfix_tp_pdg[j]); l1tp = int(e.l1tkfix_tp[j])
            if tp >= 0:
                prompt = tpp[tp] > 2 and abs(tpe[tp]) < 2.4 and tpr[tp] < 1 and int(tptrk[tp]) == k
                cls = 'real' if prompt else 'dif_main'
                nproxy['same' if l1tp == tp else ('l1_none' if l1tp < 0 else 'diff')] += 1
            elif abs(pdg) == 13:
                cls = 'mu_other'
            elif abs(pdg) in HAD:
                cls = 'hadron'
            elif pdg == 0:
                cls = 'notruth'
            else:
                cls = 'other'
            r = {'sample': lab, 'file': os.path.basename(f), 'ev': ie, 'evt': evt, 'parity': 'even' if evt % 2 == 0 else 'odd',
                 'trk': k, 'cls': cls, 'pdg': pdg, 'trk_tp': tp, 'tp_r': float(tpr[tp]) if tp >= 0 else np.nan,
                 'tp_mother': int(tpm[tp]) if tp >= 0 else 0, 'pt': float(tpt[k]), 'eta': float(teta[k]),
                 'region': cab.region(abs(float(teta[k]))), 'dr_l1': float(drmin[k]), 'l1_pt': float(e.l1tkfix_pt[j]),
                 'l1_nst': int(e.l1tkfix_nst[j]), 'npass': int(npass.get((ie, k), 0))}
            ncross = 0
            for (d, t), nm in SN.items():
                v = stsum.get((ie, k, d, t))
                r[f'cross_{nm}'] = int(v is not None)
                r[f'pass_{nm}'] = int((ie, k, d, t) in passed)
                r[f'nseg_{nm}'] = int(nseg.get((ie, k, d, t), 0))
                for i, c in enumerate(('nrh', 'n5', 'n10', 'n20', 'nz10', 'nrows')):
                    r[f'{c}_{nm}'] = float(v[i]) if v is not None else np.nan
                ncross += v is not None
            r['ncross'] = ncross
            rows.append(r)
    print(f'{lab} {os.path.basename(f)}: {nev} events, {len(rows)} candidates, '
          f'{sum(r["npass"] >= 2 for r in rows)} selected; seed-truth proxy on tracks with trk_tp >= 0: {nproxy}', flush=True)
    ev = pd.DataFrame({'sample': lab, 'file': os.path.basename(f), 'ev': np.arange(nev), 'evt': np.asarray(a.evt).astype(int)})
    return pd.DataFrame(rows), ev


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hi, lo = ov.cuts()
    print('provisional cuts below 15 GeV (|dx|, |dy| cm):', {SN[k]: v for k, v in lo.items() if k in SN}, flush=True)
    T, E = zip(*[one(*x.split('=', 1), hi, lo) for x in sys.argv[2:]])
    T = pd.concat(T, ignore_index=True); E = pd.concat(E, ignore_index=True)
    T.to_csv(f'{out}/candidates.csv.gz', index=False, float_format='%.5g')
    E.to_csv(f'{out}/events.csv', index=False)
    S = T[T.npass >= 2]
    print(S.groupby(['sample', 'cls', 'region']).size().to_string())
    print('BUILD END')


if __name__ == '__main__':
    main()
