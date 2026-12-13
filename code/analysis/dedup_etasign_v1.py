#!/usr/bin/env python3
"""muhlt sa-loss v4-dedup-etasign (13 Dec 2026): can the sign of eta(KMTF SA) against eta(OMTF partner) decide which member
of a dedup pair to keep, so the barrel-edge muons lost by the dedup come back and the duplicates stay removed?

OFFLINE EMULATION on the probe-v9 (B = l1sb bypass, no dedup) and probe-v10 (C = l1sb bypass + dedup 0.001 rad) ntuples.
Rules were written before any result was seen: studies/sa-loss/2026-12-13-v4-dedup-etasign/RULES-written-first.md (15:10 PT).

Pair = a KMTF SA removed by the dedup (in B, not in C, compared by tf, hwPt, hwEta, hwPhi) and its OMTF partner, the prompt
OMTF SA of B in the same event nearest in |dphi| of the two SA phi values (v8 choice 6). No cut on the partner dphi.
No partner (no prompt OMTF SA in the event): the KMTF SA is removed, as in plain dedup.
Lists (all built as subsets of B; the OMTF SA of B and C are the same, the dedup removes only KMTF SA, asserted):
  byp      B
  dedup    C (B minus the removed KMTF SA; SA count checked against probe-v10)
  ra       same sign: keep KMTF, remove OMTF partner; else plain dedup
  rb       same sign: keep both; else plain dedup
  rc_T     same sign and |eta K - eta O| > T: keep both; else plain dedup
  rd_T     same sign and |eta K - eta O| > T: keep KMTF, remove OMTF partner; else plain dedup
Same sign means (eta K > 0) == (eta O > 0).
Truth, windows, R1, R2, surfaces as sa_choice_v8.py (imported constants, same code logic):
  surfaces me2only (omtf at ME2) and fallback (omtf at ME2, MB1 when the track has no ME2 position; adopted).

usage: dedup_etasign_v1.py <sample> <outdir>
Writes <outdir>/<sample>/muons.csv, sas.csv, events.csv, pairs.csv. Reads only; deletes nothing.
"""
import sys, os, csv
from collections import Counter
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sa_choice_v8 import (P9, P10, TP_PT_MIN, TRK_PT_MIN, SA_TRUTH_DR, WIN_DETA, WIN_DPHI, FAM, REF_OF_TF, dphi, load)

TS = [round(0.05 * k, 2) for k in range(1, 13)]
LISTS = ['byp', 'dedup', 'ra', 'rb'] + [f'rc_{t:.2f}' for t in TS] + [f'rd_{t:.2f}' for t in TS]
SURFS = ['me2only', 'fallback']
COLS = ('pt', 'eta', 'phi', 'tf', 'hwpt', 'hweta', 'hwphi', 'kind', 'qual')


def sa_dict(e, pre):
    k = (np.asarray(e[f'{pre}_kind']) == 0) & (np.asarray(e[f'{pre}_pt']) > 0)
    return {c: np.asarray(e[f'{pre}_{c}'])[k] for c in COLS}


def main(s, outdir):
    od = os.path.join(outdir, s)
    os.makedirs(od, exist_ok=True)
    a9, f9 = load(P9, s)
    a10, f10 = load(P10, s)
    assert np.array_equal(np.asarray(a9.evt), np.asarray(a10.evt)) and np.array_equal(np.asarray(a9.run), np.asarray(a10.run))
    print(f'{s}: {len(a9)} events, probe-v9 {f9}, probe-v10 {f10}')
    mrows, srows, erows, prows = [], [], [], []
    for ie in range(len(a9)):
        e, e10 = a9[ie], a10[ie]
        key = (int(e.run), int(e.lumi), int(e.evt))
        par = key[2] % 2
        erows.append(dict(sample=s, ievt=ie, run=key[0], lumi=key[1], evt=key[2], parity=par))
        b, d = sa_dict(e, 'l1sb'), sa_dict(e10, 'l1sb')
        nb = len(b['pt'])
        kb = [(int(b['tf'][i]), int(b['hwpt'][i]), int(b['hweta'][i]), int(b['hwphi'][i])) for i in range(nb)]
        kd = [(int(d['tf'][i]), int(d['hwpt'][i]), int(d['hweta'][i]), int(d['hwphi'][i])) for i in range(len(d['pt']))]
        rem = Counter(kb) - Counter(kd)
        assert not (Counter(kd) - Counter(kb)), 'dedup list has SA not in the bypass list'
        assert all(x[0] == 0 for x in rem.elements()), f'dedup removed a non-KMTF SA {rem}'
        rem_idx, used = [], Counter()
        for i, x in enumerate(kb):
            if used[x] < rem[x]:
                rem_idx.append(i); used[x] += 1
        assert nb - len(rem_idx) == len(d['pt'])
        omb = [j for j in range(nb) if int(b['tf'][j]) in (1, 2)]
        partner = {}
        for i in rem_idx:
            if omb:
                dd = np.array([abs(float(dphi(b['phi'][i], b['phi'][j]))) for j in omb])
                partner[i] = (omb[int(np.argmin(dd))], float(dd.min()), int((dd < 0.1).sum()))
            else:
                partner[i] = (-1, np.nan, 0)
        pcount = Counter(p[0] for p in partner.values() if p[0] >= 0)

        def build(rule, T=None):
            drop = set()
            for i in rem_idx:
                p = partner[i][0]
                if p < 0:
                    drop.add(i); continue
                same = (b['eta'][i] > 0) == (b['eta'][p] > 0)
                de = abs(float(b['eta'][i] - b['eta'][p]))
                if rule == 'dedup':
                    drop.add(i)
                elif rule == 'ra':
                    drop.add(p if same else i)
                elif rule == 'rb':
                    if not same:
                        drop.add(i)
                elif rule == 'rc':
                    if not (same and de > T):
                        drop.add(i)
                elif rule == 'rd':
                    drop.add(p if (same and de > T) else i)
            return np.array([j not in drop for j in range(nb)], dtype=bool)

        M = {'byp': np.ones(nb, bool), 'dedup': build('dedup'), 'ra': build('ra'), 'rb': build('rb')}
        for t in TS:
            M[f'rc_{t:.2f}'] = build('rc', t)
            M[f'rd_{t:.2f}'] = build('rd', t)
        assert M['dedup'].sum() == len(d['pt'])
        # tracks
        tpt = np.asarray(e.trk_pt); teta = np.asarray(e.trk_eta)
        tmb1 = np.asarray(e.trk_mb1_phi); tme2 = np.asarray(e.trk_me2_phi)
        # truth (all signal TPs with pT > 2, as v8)
        tps = []
        for t in range(len(e.tp_pt)):
            pt = float(e.tp_pt[t])
            if pt <= TP_PT_MIN:
                continue
            ref = {'vtx': (float(e.tp_eta[t]), float(e.tp_phi[t]))}
            for st in ('dt1', 'dt2', 'csc1', 'csc2'):
                ref[st] = (float(e[f'tp_{st}_eta'][t]), float(e[f'tp_{st}_phi'][t]))
            r = float(np.hypot(e.tp_vx[t], e.tp_vy[t]))
            jt = int(e.tp_trk[t])
            den = int(r < 1.0 and jt >= 0 and abs(ref['vtx'][0]) < 2.4)
            tps.append((t, pt, ref, jt, r, den))

        def truth_dr(j, ref):
            stations = REF_OF_TF[int(b['tf'][j])]
            if stations == ['dt1'] and ref['dt1'][0] < -900:
                stations = ['dt2']
            best = np.inf
            for st in stations:
                if ref[st][0] > -900:
                    best = min(best, float(np.hypot(b['eta'][j] - ref['vtx'][0], dphi(b['phi'][j], ref[st][1]))))
            return best
        TD = {t: np.array([truth_dr(j, ref) for j in range(nb)]) for (t, pt, ref, jt, r, den) in tps}
        # windows per surface, on the SA of B
        INW = {}
        for sf in SURFS:
            inw = np.zeros((nb, len(tpt)), dtype=bool)
            for j in range(nb):
                tf = int(b['tf'][j])
                if FAM[tf] == 'bmtf':
                    sp = tmb1
                elif FAM[tf] == 'emtf' or sf == 'me2only':
                    sp = tme2
                else:
                    sp = np.where(tme2 > -900, tme2, tmb1)
                ok = (tpt > TRK_PT_MIN) & (sp > -900)
                inw[j] = ok & (np.abs(b['eta'][j] - teta) < WIN_DETA[tf]) & (np.abs(dphi(b['phi'][j], sp)) < WIN_DPHI)
            INW[sf] = inw
        # pair rows (truth only for description, never used by a rule)
        for i in rem_idx:
            p, pd_, n01 = partner[i]
            row = dict(sample=s, ievt=ie, run=key[0], lumi=key[1], evt=key[2], parity=par, k_idx=i,
                       k_eta=float(b['eta'][i]), k_phi=float(b['phi'][i]), k_pt=float(b['pt'][i]), k_qual=int(b['qual'][i]),
                       o_idx=p, o_tf=int(b['tf'][p]) if p >= 0 else -1,
                       o_eta=float(b['eta'][p]) if p >= 0 else np.nan, o_phi=float(b['phi'][p]) if p >= 0 else np.nan,
                       o_pt=float(b['pt'][p]) if p >= 0 else np.nan, o_qual=int(b['qual'][p]) if p >= 0 else -1,
                       dphi_pair=pd_, n_omtf_within_0p1=n01, o_shared=int(p >= 0 and pcount[p] > 1),
                       same_sign=int(p >= 0 and (b['eta'][i] > 0) == (b['eta'][p] > 0)),
                       abs_deta=abs(float(b['eta'][i] - b['eta'][p])) if p >= 0 else np.nan)
            # pair muon: denominator truth muon nearest to either member
            best = (np.inf, None)
            for (t, pt, ref, jt, r, den) in tps:
                if not den:
                    continue
                m_ = min(TD[t][i], TD[t][p] if p >= 0 else np.inf)
                if m_ < best[0]:
                    best = (m_, (t, pt, ref, jt))
            if best[1] is None:
                row.update(mu_tp=-1, mu_pt=np.nan, mu_eta=np.nan, k_dr=np.nan, o_dr=np.nan)
                for sf in SURFS:
                    row[f'k_trk_in_{sf}'] = -1; row[f'o_trk_in_{sf}'] = -1
            else:
                t, pt, ref, jt = best[1]
                row.update(mu_tp=t, mu_pt=pt, mu_eta=ref['vtx'][0], k_dr=float(TD[t][i]), o_dr=float(TD[t][p]) if p >= 0 else np.nan)
                for sf in SURFS:
                    row[f'k_trk_in_{sf}'] = int(INW[sf][i, jt])
                    row[f'o_trk_in_{sf}'] = int(INW[sf][p, jt]) if p >= 0 else -1
            prows.append(row)
        # per list
        for ln in LISTS:
            m = M[ln]
            idx = np.nonzero(m)[0]
            for sf in SURFS:
                inw = INW[sf]
                for j in idx:
                    r1m = any(TD[t][j] < SA_TRUTH_DR for (t, *_r) in tps)
                    r2m = any(jt >= 0 and inw[j, jt] for (t, pt, ref, jt, r, den) in tps)
                    srows.append(dict(sample=s, ievt=ie, list=ln, surf=sf, sa=int(j), tf=int(b['tf'][j]), fam=FAM[int(b['tf'][j])],
                                      eta=float(b['eta'][j]), ntrk_in=int(inw[j].sum()), r1_matched=int(r1m), r2_matched=int(r2m)))
                for (t, pt, ref, jt, r, den) in tps:
                    pas = [j for j in idx if TD[t][j] < SA_TRUTH_DR]
                    jb = min(pas, key=lambda j: TD[t][j]) if pas else -1
                    ins = [j for j in idx if jt >= 0 and inw[j, jt]]
                    mrows.append(dict(sample=s, ievt=ie, run=key[0], lumi=key[1], evt=key[2], parity=par, tp=t, tp_pt=pt,
                                      tp_eta=ref['vtx'][0], tp_phi=ref['vtx'][1], tp_r=r, prompt=int(r < 1.0), has_trk=int(jt >= 0),
                                      list=ln, surf=sf, r1_sa=int(jb), r1_tf=int(b['tf'][jb]) if jb >= 0 else -1,
                                      r1_sa_eta=float(b['eta'][jb]) if jb >= 0 else np.nan,
                                      r1_found=int(jb >= 0 and jt >= 0 and bool(inw[jb, jt])),
                                      r1_ntf=len({FAM[int(b['tf'][j])] for j in pas}),
                                      r2_found=int(len(ins) > 0), r2_ntf=len({FAM[int(b['tf'][j])] for j in ins})))
    for name, rows in (('muons', mrows), ('sas', srows), ('events', erows), ('pairs', prows)):
        with open(os.path.join(od, f'{name}.csv'), 'w', newline='') as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader(); w.writerows(rows)
    print(f'{s}: wrote {len(mrows)} muon rows, {len(srows)} SA rows, {len(erows)} events, {len(prows)} pairs')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
